# SPEC-PLN v1 — Spec Integration Audit，cycle 1，R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1，`docs/governance/records/outcome-contract.md`；acceptor 接受的版本 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` |
| Subject | 本專用 worktree 的 detached HEAD `ddb92d192c87ab89a2bfaed796c2afe6f87dd637`；BASE `5edf511be9a299fa665b78e2ac33db3da393e7ae` |
| Audit kind | **Spec Integration Audit of SPEC-PLN，R1（full independent audit），cycle 1；不是 Ticket audit** |
| Role | `primary_reviewer`，Codex；依 Bindings m3 O-6 |
| 日期 | 2026-11-21 |
| Accepted scope | SPEC-PLN v1 §1–§10、§12、§13 CL-PLN-1–24，§6.0 E-1–E-9、§7 分配、§8.1 SPLN-AC1–7、§8.2 排除、§9.2 tracked items；所引用的 OC-1、DESIGN、SPEC-001、SPEC-RESOLUTION-001 與 DA decisions |
| 範圍限制 | mock-only；只驗證合成資料與 scripted replies 的程式行為。沒有真實 API、LLM、私有資料、正式實驗或 UI 執行證據 |

## 1. Assurance：independence 與 model 分開陳述

| Independence property | 本次做法與 binding evidence |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，沒有 Executor 的對話或推理；派工 pack 與正式 records 是入口，既有 verdict、worklog 與 self-verification 都視為待核對主張。沒有派 subagent |
| Verifiable binding | O-6 的機制與 qualification 見 `project-bindings.md` §3.3、`binding-verification.md:31`、`:39`、`:40`。**本次全程 rollout 的實際 model／effort／sandbox、存取紀錄及 record 雜湊由 dispatcher 核對及記錄**，本 reviewer 不讀 worktree 外的 rollout。受審 HEAD 的 run record §6 **最後是事件 111**（`run-20261120-oc1-run4.md:220`：六票結案、SPEC-PLN SIA READY），沒有本次 SIA dispatch／binding event；不能把事件 111 或歷次 Ticket binding 冒充本次 binding。由 Orchestrator 在同一 run record 補錄「SPEC-PLN SIA c1 R1，subject ddb92d1」的 dispatch/result event，引用本 record（NV-SPLN-BIND） |
| Autonomous access | 自行讀取本 worktree 的原始碼、契約、原始 audit records、git history/diff，執行指定 tests、AST、isolated imports 及自己設計的 26 個合成整合 probes；沒有以 Executor 挑選的摘要限制範圍 |
| Self-written record | 本檔由本 reviewer 自己撰寫。唯一新增檔案是本檔；沒有修改受審程式、測試、worklog 或契約。派工者採用時須核對 worktree status、原樣複製與 SHA-256，不改寫 reviewer 結論 |

Executor 的實際 model 依 run record：六張票均為 `claude-opus-5-5`／`high`（#33 事件 54/55；#34 63/66；#35 71；#36 81；#37 93；#38 98/102/107，record-only 續接亦見 110）。Primary 是本 Codex assignment；O-6 qualification 的固定 mapping 是 `gpt-6.1-sol`／`high`，**這是有效 mapping，不是本次 runtime model 已核對的證據**。精確 observed model 待 dispatcher 的上述 event。**no model diversity claim**。Binding 完整性在 dispatcher 採用本 record 前仍須完成，不能由本人的自述代替。

## 2. 本次取得的契約與證據

讀取 root `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3、qualification record；治理 v2.2 §2.3、§3.8、§4.1–4.7，impl-default v2 §6/7、orch-default v2.2 §7 P1–P9。核對 OC-1、SPEC-PLN 全部 AC／boundary／clarifications，SPEC-CON 的 DD、固定文字及 CL-CON-1/2，SPEC-VAL 的 consumer contracts、CL-VAL-1–15、L8/L9／TI-VAL-U4，以及既有 CON／VAL／RTE phase acceptance 的分工與排除。

追查的 decisions 包含派工列出的 first-run derivation、high-risk categories §3–5、E1 freeze preparation §1.2、PD-5 model、issue29/30/32/33/34/34-r1/35/36/37/38 QDA；尤其直接核對各 R-*-PLN* 的原文、SPEC-PLN §13 的取代關係、CL-PLN-23/24。DESIGN 的 NFR、架構、Planner／Validator 分工、Algorithm 1、Must／依賴／LLM 支出限制，SPEC-001 的 4.x、5.5、7.1/7.4/7.7/7.8/7.10/7.12，SPEC-RESOLUTION-001 §2.6 與被引用的 S/D cases，用於核對 consumer 行為。沒有將仍標 Draft 的整份 SPEC-001 當作未經 derivation 的新增契約。

程式檢查以 `planner/` 的 17 個 `.py`、六個新 PLN tests 為主，並追到既有 `plan`、`validator`、`sources.fuel`、`routes`、`routing`、`pace` 的公開邊界。讀取六票 worklog 的 AC evidence、最後 disposition／NOT VERIFIED／handoff，並直接核對原始 Ticket audit records，沒有以 worklog 轉述取代 closure record。附錄逐項保存這些交接 ID 與 owner；其未執行部分仍維持未驗證。

## 3. 親自執行的 checks

以下全部在本 worktree，使用 PATH 的 `python`；以 `sys.executable` 確認它在本 worktree。沒有直接呼叫另一個 Python 環境，沒有覆寫 `PYTEST_DEBUG_TEMPROOT`。命令中的路徑均為本 worktree 相對路徑。

| ID | Command／方法 | 實際結果 |
| --- | --- | --- |
| C01 | `git rev-parse HEAD`、`git rev-parse 5edf511`、`git status --short` | SHAs 如開頭；開始時 status 空 |
| C02 | `git log --oneline 5edf511..ddb92d1`；`git diff --stat 5edf511..ddb92d1 -- src/moto_copilot/planner tests/test_planner_pln1.py tests/test_planner_pln2.py tests/test_planner_pln3.py tests/test_planner_pln4.py tests/test_planner_pln5.py tests/test_integration_pln.py`；同範圍 `git diff --unified=0` 搭配原檔閱讀 | PLN 範圍 23 files、16795 insertions；17 個實作 commit 逐一歸屬核對，見 §6 |
| C03 | `python -m pytest -q` | **10143 passed in 337.02s (0:05:37)**，exit 0 |
| C04 | `python -m pytest -q -rxX` | **10143 passed in 328.41s (0:05:28)**，exit 0；沒有 skipped／xfailed／xpassed 摘要 |
| C05 | `rg -n 'pytest\.(mark\.)?(skip\|skipif\|xfail)\|unittest\.skip\|importorskip' tests/`；另以 Python subprocess 執行同搜尋並斷言 exit 1、stdout 空 | **0 matches**。六個新測試檔的 E-4 fixture、網路 guard 的反向證明及 client 計數也直接閱讀 |
| C06 | `$env:PYTHONPATH = 'src'; python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`data contracts v0.3`；derived_segments、route_catalog、pace_table、eta_output **全部 OK** |
| C07 | `python -m pytest -q tests/test_integration_pln.py` | **155 passed in 36.81s**，exit 0 |
| C08 | `python -`：`ast.parse` 全部 `src/`、`app/` 的 `.py`，列出 `SpendAuthorization(...)` 呼叫及 `planner/llm/` 外的 LLM／HTTP imports | `SpendAuthorization` 建構 **0**。外部 HTTP import 只有既有 `routing/http_transport.py:38` 的 `http.client`；它在 BASE 已存在，`git diff 5edf511..HEAD -- src/moto_copilot/routing/http_transport.py` 空。不能宣稱整個 repo 沒有 HTTP；PLN 的隔離成立 |
| C09 | `python -`：17 個 planner 檔的 AST import／IO 檢查；每個模組 `python -I -c "import sys; sys.path.insert(0, <本 worktree/src>); import moto_copilot.planner.<m>; ..."` | **17/17 isolated imports PASS**；非 llm 模組的禁止清單均未進 `sys.modules`；llm 匯入不載入 anthropic/openai/HTTP。`anthropic` 唯一 lazy import 在 `llm/transport.py:102` 的 `_sdk_client`。無 open/print/write_text/write_bytes/logging/dotenv 路徑，環境讀取只有 LM-3 指定的名稱 |
| C10 | `git diff-tree --no-commit-id --name-only -r <各 PLN implementation SHA>`，Python allowlist 檢查；各 final Ticket subject 到 HEAD 的 owned files/test diff；BASE tests index 交集檢查 | **17/17 commit scopes PASS**，六票受審程式到最終 subject 均無後續 delta；pre-PLN tests 修改數 **0** |
| C11 | `git diff d4c0526..HEAD -- src/moto_copilot/planner/__init__.py`；`git diff --check 5edf511..ddb92d1 -- <上述 PLN paths>` | 兩者空、exit 0；CL-PLN-10 成立 |
| C12 | `git ls-files -- 'data/*' '*.gpx' '.env' '**/.env' '*.key' '*.fit'`，只對 git index 路徑計數 | **0**；沒有列出或開啟私有資料目錄 |
| C13 | `python -`：從 SPEC-PLN §6.0＋各 §6.x＋`commit 284e33b` 引用行重建 Issue bodies，UTF-8 SHA-256 | #33–#38 **6/6 與 pack 及 run record §4 的完整 hash 相同**（結尾無額外換行）。這只驗證所提供契約的對應，不查 GitHub 現況 |
| C14 | `python -`：原始 closure records SHA-256／末行；`rg`／UTF-8 原檔讀取與 git history 交叉核對 | 原始 closure 與 worklogs／run §8.1 相符，見 §6；沒有採用未完成的 Codex #35 partial session 作為 audit |
| C15 | `rg` 限定 `src/moto_copilot/planner/` 與六個 PLN tests 檢查 E-7 詞彙；讀三個完整 prompts 與固定 TX/DF consumer | 禁止宣稱未出現；P90／官方警特報／Google Maps 等命中是限制文字或負向案例。E-7 測試在 C03/C04 通過；沒有把 scripted evidence 寫成實際 LLM、AB-1/9 或 E2 |
| P01 | `python -`（UTF-8 PowerShell here-string）：下節 17 個自行設計的整合 probes | **17 PASS**；network attempts 0、Anthropic constructions 0 |
| P02 | `python -`：下節 9 個額外 privacy／error boundary probes | **9 PASS**；只使用 scripted transport，沒有建立 SpendAuthorization |
| C16 | `python -`：檢查本 record 的 concern ID 清冊完整性、authority 欄、末行及 `git status --short` | 六票 C-1–12／15／11／12／20／21 無遺漏；220 列交接；末行 Verdict: PASS；只有本 audit record 未追蹤，沒有其他變更 |

C05 的實際搜尋亦包含 `pytest.skip`／`skipif`／`xfail` 呼叫與 `pytest.mark` 的形式。測試只以合成的座標、路線、時間、Profile、站點、營業時間與 rule-3 stub 執行。P01/P02 用 `tempfile.TemporaryDirectory(dir='.venv/tmp', ...)` 放合成 SnapshotStore，其他注入與替換只在記憶體；socket 的 connect／create_connection 均設為拒絕，假的 `anthropic` 建構函式也直接拒絕。

檢查工具的失敗也如實記錄：第一次 AST checker 錯把 lazy import 行號寫死為 100，實際為 102；已改為檢查 AST enclosing function，並完成全部檔案掃描。第一次 P01 的 PowerShell stdin 編碼讓中文字串失真，答案被 CQ-8 拒絕；指定 UTF-8 後上述 17 項全部通過。一次 `rg tests/test_planner_pln*.py` 因 PowerShell 不展開該參數而報 glob 錯誤，改為明確檔案／限定目錄檢查。一次原始 record 的 Python 列印因 cp950 無法編碼字元中止，以 UTF-8 stdout 重讀。這些是 reviewer harness 錯誤，沒有算成產品失敗，也沒有隱藏未通過的產品測試。

## 4. 自行設計的整合 probes 與失敗路徑

P01/P02 只重用 tests 的合成資料 builder；情境、patch、斷言與計數由本 reviewer 寫在 `python -` 的記憶體腳本，不寫入測試。P01 明確斷言每個 PlanResult／ClarificationRequest 的 `validate_plan_response == []`；兩組皆經產品 AS-7，錯誤以合成 sentinel 檢查。以下 spy 數量指 run／evaluate／assemble 各自使用的呼叫點 alias，不冒稱是同名函式所有傳遞呼叫的全域次數。

| Probe | 路徑與結果 |
| --- | --- |
| P01-01 | 一小時候選窗，`LlmPlanner(ScriptedTransport)` → `start_plan` → `run.Clarification`／`PendingRun` → `continue_plan({0: '回程'})` → CONDITIONAL plan。休息 1200s、origin clarification 保留；三筆 rule5_log 是 PASS/FAIL/PASS；UNDERSTAND/EXPLAIN 各一次 |
| P01-01 計數 | check_form 2、interpret 1、apply_answers 1、build_catalog 1、map_rider_breaks 1、arrange_round0 1、plan_rounds 1；check_category_scheme＝compute_eta＝5（AR-2 1＋候選 4）；judge_rule1/2/4、plan_status 各 4；check_traceability 3。沒有以 spy 自己的假輸出代替實際函式 |
| P01-02–05 | UNDERSTAND refusal、非 JSON、增加偽造 distance_m 欄位、未知地點代號：全部 PlannerUnavailable，沒有路線或可推薦結果 |
| P01-06 | 被 GD 擋下的描述 → FormBlocked，transport **0 次** |
| P01-07 | 追問後不回答休息方向 → BreakBlocked；未默默省略休息 |
| P01-08/09 | 分別經 start／continue，在真正 ETA 前讓 check_category_scheme 拋出含 sentinel 的例外 → evaluation_failed，候選空、recommended_plan_id null，compute_eta **0 次** |
| P01-10 | 注入 rule3.evaluate 拋出 sentinel → evaluation_failed；total 4、evaluated 0、completed false；失敗是固定 TX-STEP，沒有 sentinel |
| P01-11 | 固定模板注入無法追溯的里程 → output_validation_error，explanation null，沒有 EXPLAIN 呼叫 |
| P01-12–14 | EXPLAIN 宣稱 FEASIBLE／INFEASIBLE／帶固定狀態句的 FEASIBLE → 原本的 CONDITIONAL 與 `status_origin = validator` 不變。文字是否 attached 不影響結構判定 |
| P01-15 | 規則 5 可過但帶 GPX 檔名／路徑的 Planner 文字 → AS-7 PlanResultInvalid(V-9)，不回傳部分結果；沿用 #38 C-14 的已裁決行為 |
| P01-16 | 注入 resolver 拋出 sentinel → route_error/routing_unavailable，route null、無候選；例外或 Planner 文字未成為路線 |
| P01-17 | 真正合成 resolver 將途經點放在路線起點；追問回答去程 → BreakBlocked。未 patch map_rider_breaks，也未把休息搬到其他點 |
| P02-01 | 詞彙表名稱含合成 GPX 檔名 → UNDERSTAND privacy_block／PlannerUnavailable，transport 0 次 |
| P02-02 | 合成站名含高精度小數、低油量觸發 REPLAN → no_valid_change／infeasible；只送出 UNDERSTAND，未送出有問題的工具名稱 |
| P02-03 | 合成道路名稱含高精度小數 → EXPLAIN not_generated，只顯示通過規則 5 的固定模板；transport 只有 UNDERSTAND |
| P02-04 | 合法型別但 subnormal reserve_pct → evaluation_failed，沒有 recommendable plan；符合 TI-VAL-RSV-1 現行處置，未自行收緊來源契約 |
| P02-05–09 | caller 正在處理 sentinel 例外時：start unknown keyword、continue 非 PendingRun、continue unknown keyword、continue 不合格答案、start 的 pace built_at 格式錯誤；TypeError／ValueError 的 str、repr、args、預設 formatted traceback 均無 sentinel，cause/context 均 None |

既有 C07 的 AC(1) 比 P01 的短窗更完整：`test_ac1_spln_ac2_clarification_then_answer_then_a_conditional_plan`（`tests/test_integration_pln.py:458`）真的走 44 個候選，guard/ETA 都是 45 次；逐筆檢查 ETA 的休息投影，首候選 eta_typ 與無休息 ETA 相差恰 1200s；回程 waypoint 在 turnaround 之後；ridden_share 等於 `compute_ridden_share`。直接閱讀 spies（`:423`）確認它們先記錄再呼叫 real function。AC(2) 則以獨立 cases 覆蓋合法 replan found、兩次仍不可行、代表失敗候選、全部六種 route_error（GPX not-round-trip 兩 case）、PreparationFailed、evaluation_failed、FormBlocked、PlannerUnavailable、RefuelUnsupported、BreakBlocked、template／final rule5 failure。

EXPLAIN 失敗時仍可提供通過關卡的確定性模板，是 LM-8 明定的 not_generated；被規則 5 拒絕的 Planner 附註也可留下合法模板。這與 SPLN-AC3 一致：失敗的內容不成為建議，沒有把契約改成任何選用附註失敗就必須丟棄模板。

## 5. 治理 §4.7 的五個範圍

### 5.1 跨 Ticket invariants

**PASS（本 Spec 的合成範圍）。** PLN-2 → PLN-3 → PLN-4 → PLN-6 沒有新的整合遺失：

| 交界 | 獨立核對 |
| --- | --- |
| PLN-2 的語義輸出 | `understand.py:358` 驗證型別、代號、引文，依 UN/CL 的優先序處理；BreakRequest 保留 place_kind、place、direction、duration_s、source_text、origin；`apply_answers:500` 保留 via／turnaround 類別，不以同名字串猜測 |
| 休息 → ETA | `breaks.py:127` 依方向映射、BR-2 拒絕端點、BR-3 加總；`run.py:499` 之後依序 mapping／guarded ETA／arrange_round0；`evaluate.py:557` 只投影 ETA 需要的 checkpoint/duration，purpose/origin 在原安排保留。P01/C07 證明回程休息進 ETA |
| PLN-3 → PLN-4 | `evaluate.py:293` 的 frozen catalog、`:390` 的同份 records guard、`:642` 的工具結果填值、`:706` 的每候選評估；`replan.py:434` 先判 failure，再 recommend，不以失敗輪的 best_status 判 found。RoundEvaluation 保留完整候選、failure 與數量 |
| PLN-4 → PLN-6 | `replan.py:200` 的 ReplanInput 使用 types.py，保留 FAIL/UNKNOWN codes、ETA、checkpoint leg／label、break origin/changeable、refuel origin；`:288` 拒絕非法整份提案，`:336` 保留 rider parts；`:361` 回傳所有輪候選、最後安排、stop_reason。`run.py:536` 之後分別組裝四種結果，AS-1 採最後安排，不將 add_refuel 的 null to_duration_s 誤當實際休息長度 |
| PLN-5 的唯一接點 | 非 llm 模組不匯入 LlmPlanner/AnthropicTransport；只經 ctx.planner。LM-9 payload 白名單與 schema、LM-6 逐欄＋序列化檢查在每次 send 前；tests 用 LlmPlanner(ScriptedTransport)，P02 含詞彙及工具名稱 |
| CL-PLN-10/11 | package init 保持 PLN-1；公開名稱在各 module.__all__；17 個隔離匯入通過。傳遞載入的 routing.valhalla／ingest 依已裁決 #35 C-4/#36 C-11，不等於 planner 直接匯入 HTTP client |
| CL-PLN-23 | 對外是 run.Clarification＋opaque PendingRun，非 types.Clarification。只經 continue_plan 續接，拒絕錯型別；沒有第二次 UNDERSTAND。G-APP 的持有／原樣交回仍是外部交接 |
| CL-PLN-24 | run 轉匯出的 BreakBlocked／RefuelUnsupported／PreparationFailed 保持原 class identity。入口產生的結果乾淨；直接錯誤建構的已知限制 TI-PLN-ERR-1 保留，不重新開啟已結 Ticket finding |

### 5.2 Spec-level AC 與分配到的 acceptance boundary

| AC | 判定 | Evidence |
| --- | --- | --- |
| SPLN-AC1 | **PASS** | §6：原始六票 closure records、P1–P9、worklog closure、owned-subject delta 與 Issue-body hashes 相符 |
| SPLN-AC2 | **PASS** | C07 155 passed；實際閱讀 AC(1)/(2) spies、計數與資料斷言；P01 獨立入口計數。不是只測接頭存在 |
| SPLN-AC3 | **PASS（有限合成 evidence＋程式閱讀）** | P01/P02 與 fail-closed tests；guard／eval／rule5 的錯誤不能產生有效建議；沒有 LLM 路線或數值 fallback。全稱保證不由有限測試宣稱 |
| SPLN-AC4 | **PASS** | C08 src/app auth 建構 0；E-4 六模組 guard/counter；P01 無網路與 client；沒有自動授權或可達的支出入口。既有 routing HTTP owner 的事實另列，未誤稱全 repo 無 HTTP |
| SPLN-AC5 | **PASS** | C03/C04 包含 B1/R1/E1/RTE/CON/VAL；C09 E-9；C10/C11 無禁止路徑 delta，FM-6 與分析計畫未觸及 |
| SPLN-AC6 | **PASS** | 下表逐項 code/test evidence |
| SPLN-AC7 | **PASS** | C15、三個 prompts、固定文字／DF consumers、新檔中的限制說明與 C03/C04 的 E-7 tests |

§9.2 納入或以 v1 設計處置的 inherited items：

| ID | 接線 evidence／限制 |
| --- | --- |
| TI-RTE-PLN-1 | EV-1 resolved.route＋waypoints；EV-3 每次 guard；RT-1 名稱與 AS-2 ridden_share／距離分工；`evaluate.py:293`、`:390`、`assemble.py:270`、`:303`；C07 AC1、S20、RT1 tests |
| TI-RTE-PLN-2 | `breaks.py:127` 的 BR-2；PLN-2 AC7 test；P01-17 端點實際整合 |
| C-27-3 | v1 只由本次 ResolvedRoute 建 catalog，無外來 catalog 參數。不是已驗證 G-E2 的凍結 catalog 內容比對；殘餘 owner DA（G-E2） |
| C-27-4、CL-B1-5／RI-1–3 | `evaluate.py:390` guard/catalog 取得同份紀錄才計 ETA；C07 45＝45、P01 5＝5，拒絕時 ETA 0。沒有聲稱 v1 執行 RI-2 rebuild |
| C-27-5 | `_freeze/_thaw`（`:163`、`:168`）與 `_build:293`；PLN-3 的 catalog mutation／fresh records 測試；之後每次取新 copy |
| TI-RTE-SIA-01 | 只經 build_catalog，不直接呼叫 segment_route；prepare_route/failure 固定文字；P01 resolver/tool exception 與 P02 error boundary。RTE-1 不需修改 |
| C-24-2 | geometry 只在 prepared/tool input，固定摘要 repr、不送完整 catalog；LM-6 阻擋；P01/P02 transport 檢查。不是已驗證私有位置上的效果 |
| C-25-1 | `types.py:767` StationInputs 深拷貝；fresh_stations 回傳新 list of dict；`evaluate.py:293` 使用新站點與 waypoint copy |

### 5.3 整合行為與 H-1–H-4

**PASS（本次宣告的 operating scope）。**

- **H-1**：C08 無 SpendAuthorization 建構；transport.py:106/123 在 factory 前及 client 後核對官方 scheme/host/port；`:134` 只送五個指定參數，max_retries 0、timeout 120；`:197` 無重試，budget.py:226 在鎖內預留、finally release/settle；費用只在記憶體。由 code reading 與全套假 factory tests 證明，沒有為本 audit 建立授權或真 client。UTF-8 上界與 256 reserve 的真實有效性仍 NOT VERIFIED，費率不是帳單。
- **H-2**：GD 在 UNDERSTAND 前；所有 transport payload 逐欄及 serialized number checks；P02 含未經 GD 的 vocabulary／tool names；結果不攜帶 geometry，入口例外無 echo／chain。已知 `rule5_log.untraceable_values` 可留下模型生成的分開數字片段，依 OBS-ALT38-5 保留；**不把這個限制寫成「結果中絕不可能有任何座標樣式片段」**。UI 不顯示／記錄片段的責任仍交 G-APP。
- **H-3**：固定 TX/DF 消費、NFR5 evidence 深拷貝保留 simulated；提示與模組說明保留 pattern matching、未驗證啟發式及 mock-only 限制。沒有新增 Must、恢復 Scope Reduction，或以合成結果替代 E1/E2／真實 LLM evidence。
- **H-4**：規則 1/2/4、status、recommend、representative_failure 只使用已接受 consumer；rule3 是必填注入；缺少 Profile 值／來源與 ETA unknown 不補 PASS。RI 與評估失敗先於 found，最多兩次 replan，rider constraints 保留。template/planner/final rule5 三個關卡由 validator 判定，AS-7 再檢查；P01 的狀態文字完全不改候選狀態。UI 在非 plan 結果不顯示狀態仍需 G-APP 驗收。

### 5.4 最終 subject 的 verification／audit coverage

**PASS。** 六票各自 owned code/test 從最後有效 audit subject 至 ddb92d1 沒有 delta。其後三票對應的前票 package／tests 沒被改動；新整合程式由本次完整 R1、C03/C04/C07 與 P01/P02 覆蓋。其餘 BASE..HEAD changes 分屬 CON／VAL 或 records，不能拿全 run 的 plan/validator/sources additions 誤判為 PLN 越界。既有 pre-PLN tests 全部未改，測試全部通過；FM-6 路徑與分析計畫 diff 空。未重算私有 frozen artifacts 或執行 E1，本次僅證明未修改凍結 code／plan。

### 5.5 Traceability 與 boundary 符合性

**PASS（僅 SPEC-PLN §7 的 allocation）。** OC-1 → SPEC-PLN（含 DA §3/§13）→ 六票對應清楚；重建 Issue hashes 6/6 相符。沒有新的分配歧義或跨 Spec 語義矛盾。

| 分配 | 實際 evidence 與尚未涵蓋的部分 |
| --- | --- |
| AB-1 | ①–⑧ 中 deterministic orchestration／LLM interface 的合成證據；沒有實際 Streamlit／Planner／sources end-to-end evidence |
| AB-2 | 表單／代號／引文／衝突／一次追問／來回與單向／期限／休息；真正 gazetteer 內容與提示正確率排除 |
| AB-3 | 只填入 RouteSummary.ridden_share_pct；GPX 上傳、Profile 更新、涵蓋度顯示仍屬 G-ING/G-APP |
| AB-4 | guard wiring 與每候選 ETA；數學由 frozen pace，沒有替代或改寫 SPEC-B1/E1 |
| AB-6 | 安排、重新規劃 refuel 與 rule2 接線；sources.fuel 是 SPEC-VAL owner，真實站點取得與第一次加油策略未完成 |
| AB-7 | 候選／停止／infeasibility／evaluation_failed／rule5 gate／status authority；規則實作由 SPEC-VAL、結構與 TX/DF 由 SPEC-CON 提供，不另造一份 |
| AB-10 | 數值來源／privacy guards／UNKNOWN／simulated wiring；私有資料實測、UI、實際來源與 release 全範圍排除 |
| AB-13 | 本次 pytest 與 reviewer 技術判定；dispatcher binding 採用、DA phase acceptance 及 OC-1 其他 Specs 的 completion 不是本 reviewer 的宣告 |

不分配的 AB-5/8/9/11/12 維持原 owner。SPEC-PLN 是本 run 最後的 Spec，**不是 OC-1 最後一份未結 Spec**；G-APP、G-SRC、G-KB、G-ING、G-E2、G-DOC、W-PLN-LIVE、W-VAL-R3、W-CON-WX、W-PLN-KB、W-PLN-ACQ、W-PLN-RREQ 等仍 open/BLOCKED。治理 §4.7 第五範圍的全 OC-1 allocation coverage check 此時尚未到期，沒有以不存在的要求補出缺陷，也沒有將上述缺口記為已涵蓋。**沒有任何整項 AB 因本 record 被宣告 PASS。**

## 6. 六票 closure 與最終版本的獨立交叉核對

| Ticket | 最後有效原始 record／subject | 原始結論與本次核對 |
| --- | --- | --- |
| #33 PLN-1 | `audit/issue-33-c1-r2.md`，059185f | PASS；N-R2-33-01 已更正、QDA-R2-33-01 → CL-PLN-9。SHA-256 `0e3f542645341494cca04b8cfb73d836b2bc2fd9d39b474ea187dc6ce994f8ec` |
| #34 PLN-2 | `audit/issue-34-c1-r2.md`，05ce69b | PASS；R1-34-01–03、N-34-01 RESOLVED。SHA-256 `4d59f96b89863b82942c06da0561b142967e444f805786ebb4b6f81af49bf781` |
| #35 PLN-3 | `audit/issue-35-c1-r1.md`，005c141 | PASS；R-PR Claude substitution 的原始 record，非中途 usage limit 的 Codex session；N-35-01 → R-35-PLN6-4 已有最終整合測試。SHA-256 `bb7bebed078ca69b416e1bf051e223c86142196370db578f7f93dc1ee972de59` |
| #36 PLN-4 | `audit/issue-36-c1-r2.md`，af455a1 | PASS；R1-36-01 RESOLVED，CL-PLN-17/18。SHA-256 `45657d9546d162fc77ffdf73b6321b525305cf5d9039192d62efc8a04396bfbc` |
| #37 PLN-5 | `audit/issue-37-c1-alt.md`，46eca36 | 唯一 Alternate CLOSURE；R1-37-01/02、R2-37-01 RESOLVED；OBS-ALT-1–5 保留。SHA-256 `601d60c5943a8eff5f9fc3191538e1b99011ee648f8cb18aaf04ef1e130ce478` |
| #38 PLN-6 | `audit/issue-38-c1-alt.md`，d253a75 | 唯一 Alternate CLOSURE；R1-38-01/02、R2-38-01 RESOLVED；CL-PLN-23/24 與 OBS-ALT38-1–5 保留。SHA-256 `a31301353f3e4cdd3df6a1f2613e520888c1a4abbf4aba92fd5b4a91bdc8ae35` |

P1：依賴票與 CON/VAL/RTE phase acceptance 均已存在。P2：OC-1 授權及 derivation／Issue 引用鏈有效。P3：六票 E-1–E-9 AC mapping 存在，本次 C03/C04/C07 重跑實際產物。P4/P5：上表原始 records 已 closure，沒有剩餘 blocking。P6：QDA/RS/BLOCKED signals 均有 DA record，沒有尚待猜測的本 Spec 語義。P7：各 owned subject 無 delta，本次覆蓋最終整合。P8：六票 worklog 最後結案節與 run §8.1 相符。P9：本次整合驗證涵蓋 phase 層，不能只以單票 PASS 代替。

實作 commit scope（逐一 `git diff-tree` 檢查；**共 17 個**）：#33 d4c0526/11713de/1cdaddb；#34 694b2d1/70f22ef/8312b94；#35 286f084；#36 9a8a637/17c126c；#37 d2ee35b/d6b34ff/dd5f1fa/86fad88/911622a；#38 1f938f2/29464ea/99ed2d4。每筆只有該票 planner 範圍及自己的新 test；沒有觸及 contracts/ingest/pace/experiments/routes/routing/plan/validator/sources、既有 tests 或 UI/docs baselines。

run §5 的 audit 欄部分仍僅列早期 R1 或空白（#34/36/37），本次使用 §6 事件、§8.1 與上表原始 closure records 核對，不以該摘要欄冒稱未結案；屬索引同步，owner Orchestrator，required authority Orchestrator（record-only），不影響已存在的 closure evidence。#36 NV-36-C-01 的舊雜湊縮寫亦已由 run event 80／`30ea774` 更正，沒有重新開啟 Ticket。

## 7. Findings、既有 observations 與交接處置

**新的 blocking finding：0；新的 implementation non-blocking finding：0。** 沒有新 integration-level evidence 要重開任何已 closure 的 Ticket finding。下列是保留的已知限制／外部責任，沒有被本 SIA 消除或重新分類；附錄逐項列出六票其餘 concerns、NOT VERIFIED 與 tracked IDs。

| ID | 本次 disposition／owner／required authority |
| --- | --- |
| TI-VAL-U4 | 依 SPEC-VAL 已定 trigger 維持 tracked；沒有改 rule5。Owner DA；required authority DA（trigger 成立時 derive），trigger 前單獨執行需 acceptor。G-KB/G-SRC 的 U4′ 來源限制未驗證 |
| TI-VAL-RSV-1 | P02-04 確認目前 product fail closed。Owner DA、Orchestrator 傳遞；required authority DA（既定 trigger），提前新工作需 acceptor；不把 subnormal 規則邊界寫成修好 |
| TI-PLN-TL3-1 | run 的 pre-UNDERSTAND 檢查已接上；型別層收緊未做。Owner DA（G-SRC）；required authority DA |
| TI-PLN-BR5-1、Q-PLN-FUEL-1 | 第一次規劃仍無初始 refuel stops，UN-7 擋騎士文字加油；沒有擴充 origin enum。Owner DA（W-PLN-ACQ）；required authority DA，取消 UN-7／新增範圍需 acceptor 指示 |
| TI-PLN-UX-1 | 空 unresolved 的固定文字照契約；owner DA（G-APP/G-DOC），required authority DA，既有 acceptor 確認文字的變更依提案流程 |
| TI-PLN-ERR-1 | CL-PLN-24 的直接錯誤建構仍是已知限制；owner DA；required authority acceptor（直接指示新 Lightweight item），之後 DA 判範圍 |
| Q-ACC-37-1、R-37-LIVE-1 | 同一授權物件／同一行程的估計累計；跨次支出、估計差額與用途未授權。Owner acceptor／W-PLN-LIVE Executor，Orchestrator 原樣傳達；required authority acceptor（RB-3/4），之後 DA derive |
| R-37-APP-1 | 真 UI 的油量元件只接受整數或一位小數尚未整合；owner G-APP Executor，required authority DA（G-APP contract） |
| R-38-APP-1 | opaque PendingRun 在同一行程 session state 原樣續接，UI 尚未驗證；owner G-APP Executor，required authority DA |
| OBS-ALT-1/2 | 非 Exception 的 BaseException 與物件層級操作不在公開 callable 錯誤邊界內；owner Orchestrator 轉達 G-APP／後續 Executor；required authority DA（若擴大） |
| OBS-ALT-3 | capture_locals 可揭露參數；owner G-APP Executor；required authority DA（介面／記錄設計），目前不開啟 locals 擷取 |
| OBS-ALT-4/5 | BaseException 已送出呼叫的入帳、極端 token 數造成保守的在途預留仍是 Low 限制；owner W-PLN-LIVE／後續獲授權 budget.py Executor，Orchestrator 傳達；required authority DA，真實路徑先需 acceptor 支出授權 |
| OBS-ALT38-1 | 直接以錯型別建構的 repr；owner DA，required authority DA 決定已知限制或併入後續；不是產品入口資料路徑 |
| OBS-ALT38-2 | property getters／delattr 的既有邊界；owner DA、G-APP Executor 知悉；required authority DA（擴大／硬化） |
| OBS-ALT38-3 | caller 刻意改寫 PlanResultInvalid.args；owner Orchestrator 傳達，本 reviewer 已知悉；disposition 無需動作；required authority DA（若將來擴大） |
| OBS-ALT38-4 | G-APP 直接建構前票 input class 的 caller context；owner DA、G-APP Executor；required authority DA（是否擴 TI-PLN-ERR-1），需新工作時 acceptor |
| OBS-ALT38-5 | rejected 數字片段留在內部 rule5_log；owner G-APP Executor（不顯示／記錄），Orchestrator 傳達；required authority DA（更動 SPEC-VAL/CON 的留存契約） |
| NC-34-1 | 原 worklog/run event 67 已記錄並告知 acceptor 的存取事故；本次未重做、未存取相關路徑。Owner Orchestrator，required authority acceptor（RB-7 的後續）；不宣稱本 audit 能追認或消除事故 |

PLN 內部 handoff 已核對：R-29-PLN1-1～PLN6-2、R-30-PLN3/4/6-1、R-32-PLN5-1/2 與 PLN6-1–5、R-33-PLN2/5-1、R-34-PLN-1/PLN6-1/2/PLN45-1/PLN4-1/PLN5-1、R-35-PLN6-1–4/PLN4-1、R-36-PLN5/6-1、R-37-PLN6-1、R-38-1–7：**合成接線 coverage PASS**（§4/§5、對應命名 tests）。Owner 原各票 Executor（已交付）及本 SIA reviewer（本 record 已核對）；required authority DA（若需改變語義），沒有要求 Executor 自行改已結案的前票。

外部 handoff R-33-KB-1／DOC-1、R-34-KB-1（含 aliases 現有邊界）、R-35-SRC-1、R-32-KB/SRC/DOC/RTE 系列、TI-RTE-SRC-1、C-8-1、TI-C13-2/C-13-7、TI-FRZ-1、TI-PLN-SB6-1／DOC-1／E2-1、TI-RTE-DOC-1 均未宣告完成。Owner 為各目標 work item 的 DA／Executor；required authority DA derive，涉及私有資料、憑證、支出、FM-6／reserved baseline 時為 acceptor。

## 8. NOT VERIFIED／NOT RUN 與採用責任

| ID | 原因、狀態 | Owner | Required authority |
| --- | --- | --- | --- |
| NV-SPLN-BIND | 本次 rollout、精確 observed model/effort/sandbox、session id、存取範圍與原樣 record hash 不在本 worktree；不能自證。需在 run 的本次 SIA dispatch/result event 補錄後才能採用；事件 111 僅是 READY 前置 | dispatcher／Orchestrator | Orchestrator 依 O-6 核對；不符 mapping 時依 R-PR 處理 |
| NR-SPLN-LIVE | 真 Planner 三步、提示效果／拒答率／品質、SDK／真 API 行為、token 上界與保留量、實際費用與帳單：**NOT RUN／NOT VERIFIED**，沒有授權 | W-PLN-LIVE | **acceptor**（RB-3/4）；之後 DA |
| NV-SPLN-PRIVATE | 真 GPX、住家位置、保留行程、真騎乘分布與私有凍結產物：**NOT VERIFIED**，未取得逐路徑授權，未讀取 | acceptor | **acceptor**（RB-7） |
| NV-SPLN-SOURCES | 真 sources、預報／暮光終／站點／營業時間／路況、正式 resolver、真 gazetteer/Profile 檔：**NOT VERIFIED**；注入 synthetic input 不等於完成取得或正確率 | G-SRC/G-KB/W-PLN-RREQ/G-APP | DA；憑證、資料／公路選擇與真執行需 **acceptor** |
| NR-SPLN-R3-WX | W-VAL-R3、W-CON-WX：**BLOCKED／NOT RUN**；rule3 stub／weather=[] 不算天氣實作 | DA／G-SRC | **acceptor**（RB-3、C3），之後 DA |
| NV-SPLN-ACQ-KB | PLANNER_ACQUIRE、第一次加油策略、知識庫檢索／citations 與 AB-9：**NOT VERIFIED／NOT RUN**；citations=[] 不算檢索整合 | DA（W-PLN-ACQ、W-PLN-KB） | DA；詞彙選擇／支出與實際 Demo 需 **acceptor** |
| NV-SPLN-APP | Streamlit 顯示狀態、UNKNOWN、sources、內部 log 不顯示、pending 續接、欄位精度：**NOT VERIFIED** | G-APP Executor | DA；UI Delta Review 屬 **acceptor** |
| NR-SPLN-EXPERIMENT | E1 Lite、E2、實際 AB-1／AB-9：**NOT RUN**；沒有執行任何 experiments 腳本或使用正式題庫調整模型 | G-E2／acceptor | **acceptor**（正式實驗、holdout、支出），DA derive |
| NV-SPLN-DOC | DESIGN／SPEC-001／README 文字同步及實際 How to Run：**NOT VERIFIED**（本次未做同步），不是本 Spec 的 AC | G-DOC | DA；reserved baseline 改動需 acceptor |
| NV-SPLN-REMOTE | GitHub Issues 的現況與遠端位元組：**NOT VERIFIED**；只核對本 pack 的原文重建 hash，沒有連網 | Orchestrator | Orchestrator（既有授權內；本派工禁止 network） |
| NV-SPLN-MUT-PLATFORM | Executor 暫存 mutation 腳本未重做；其他平台／Python builds、無 GIL、真 UI 執行緒與跨行程累計未驗證；有限測試不構成全部 Unicode／例外／輸入的全稱證明 | Executor／Orchestrator 保管 evidence；DA 說明限制 | DA；真支出／資料／正式執行先需 acceptor |
| NV-SPLN-PHASE | 本 record 不作 DA phase acceptance、run completion、OC-1 completion 或 release authorization | DA／Orchestrator | phase acceptance＝DA；release／push／merge＝acceptor |

SPEC-PLN §8.2 的所有排除均仍適用。原票 NV 中只屬 PLN-2–6 的合成接線部分，本次由 §4/§5 取代「尚未驗證」；同一 ID 同時包含 UI、真資料、真 LLM 或 phase acceptance 時，**那些部分沒有被一起關閉**。歷次 binding 只依 run 既有記錄核對，不曾讀外部 rollout。NV-ALT-APP 的 src/app 無授權建構搜尋已由 C08 補足；NV-36-C-01 的紀錄縮寫已更正；其餘未重做的 self-verification 仍不宣稱重做。

## 9. 附錄的閱讀與 authority 規則

以下逐項索引自六票最後結案節的 concerns、NOT VERIFIED 及 tracked items，供 phase acceptance 保持 ID 不遺失。它是本 reviewer 核對後保留的交接清冊，**不把 Executor 的「在契約內」敘述新增成 DA ruling，也不把清冊列入本次新 findings**；語義依其引用的原始 audit／DA record。每列另給 required authority。原表沒有 owner（`—`）而且已處置的項目，owner 為原票 Executor（完成），Orchestrator 保管 closure；若未來要改語義則由 DA。目標欄中的 PLN 內部要求以 §7 的接線證據結束；外部目標及真資料保持 §8 的狀態。

以下處置代號：**I**＝PLN 內部的合成接線已由本次 §4/§5 覆蓋；**K**＝保留原裁決／已知限制，沒有新 integration-level evidence；**U**＝外部或未執行部分依 §8 維持 NOT VERIFIED／NOT RUN。每列可同時涉及 I/K/U；不把原文的過去狀態當作本次新判定。

### # 33 PLN-1 的逐項交接

來源：[`issue-33.md` 13.3](../worklog/issue-33.md#L1050)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| C-1（GD-1 的 16 個字元） | QDA-33-01 → CL-PLN-5：維持，只計填充字元（第 2.1 節）。BLOCKED-33-1：第 7 列依第 7.1 節更正為擋下（CL-PLN-8）。已有測試 | PLN-1 Executor（已處置）；Orchestrator 保管紀錄 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-2（與門牌同形的道路寫法） | QDA-33-02 → CL-PLN-6：兩例是 7.12 第 4 項容許的誤擋；P1～P6 不擋下（第 2.2 節）。已有測試 | G-KB：R-33-KB-1 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-3（擋不住的寫法） | QDA-33-03 → CL-PLN-7：中文數字、GD-6、GD-7 收緊；其餘列為已知限制（第 2.3 節）。已實作 | G-APP、G-DOC：R-33-DOC-1 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-4（`FormError` 沒有欄位名稱） | 在契約內，不需修正（R1 第 7 節） | G-APP 的 DA（需要時） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-5（FM-1 型別嚴格） | 在契約內（R1 第 7 節） | G-APP 的 Executor／DA（組表單時轉成內建型別） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-6（`trip_type`、`data_mode` 的 `ValueError`） | 在契約內，不新增代碼（R1 第 7 節） | G-APP | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-7（匯入既有測試的輔助函式） | 在契約內（R1 第 7 節） | 之後修改那些輔助函式的 Executor；Orchestrator 傳遞 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-8（GD-6 擋下與位置無關的數字） | 第 7.3 節：在契約內，知悉；R2 第 7 節實測確認 | G-APP、G-DOC：R-33-DOC-1 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-9（中文數字造成的同形誤擋） | 第 7.3 節：在契約內，知悉。例子依第 13.1 節更正 | G-APP、G-DOC：R-33-DOC-1 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-10（GD-7 沒有去掉 `M*`、`S*`） | 第 7.2 節：收緊（CL-PLN-8）。已實作，R2 確認 | PLN-1 Executor（已處置）；Orchestrator 保管紀錄 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-11（去掉 `Sm` 之後多擋的寫法） | R2 第 7 節：CL-PLN-8 的直接結果，在契約內，不需再 route | G-APP、G-DOC：R-33-DOC-1 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-12（`_without_hidden` 是私有函式） | R2 第 7 節：同一 package 內可以直接匯入呼叫（R2 實跑過），不需要改 `__init__.py` 或另做裁決；PLN-5 必須重用同一個函式與類別，照 NFKC 之後的順序，不得複製類別清單 | PLN-5 的 Executor；Orchestrator 傳遞 R-33-PLN5-1；SPEC-PLN 的 SIA 核對接線 | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| BLOCKED-33-1 | 第 7.1 節解除（第 12.1 節） | PLN-1 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| N-R2-33-01 | 第 13.1 節更正 | Orchestrator 把更正一併傳給 G-APP／G-DOC | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| QDA-R2-33-01 | 第 8 節：已知限制，產物不改（第 13.2 節） | G-APP、G-DOC、PLN-5（第 13.5 節） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |

來源：[`issue-33.md` 13.4](../worklog/issue-33.md#L1070)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| NV-33-BIND（R1） | R1 dispatch 的 binding 與 Executor 的全程 binding | dispatcher／Orchestrator。Executor 的全程核對已補齊（run record 事件 54、55，207 則，符合）；R1 dispatch 的核對由 Orchestrator 記在 run record | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-33-ISSUE（R1） | GitHub Issue #33 的遠端現況與原文位元組 hash（沒有連網） | Orchestrator；沿用既有的 Issue 原文 evidence | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-33-REAL（R1） | 在真實 GPX、保留行程、住家位置或真實使用分布上的保護效果 | **acceptor**（RB-7）。維持 NOT VERIFIED | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NR-33-LIVE（R1） | 真實 LLM／HTTP／API、正式 E1 Lite／E2、費用與模型的實際表現 | **acceptor**（RB-3、RB-4、正式實驗的指示）。維持 NOT RUN | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-33-INTEGRATION（R1） | PLN-2 的 UN-2a、PLN-5 的 LM-6、PLN-6 以計數的假 `PlannerSteps` 驗證與正式入口、G-APP／G-E2／G-DOC 的接線 | 之後各 Ticket 的 Executor／DA；Orchestrator 派工；SPEC-PLN 的 SIA。維持 NOT VERIFIED | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| NV-33-MUT（R1） | Executor 的 62 項 mutation checks 沒有重做 | Orchestrator（保管 self-verification evidence）；不是 gate | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-33-ALL（R1） | 涵蓋全部 Unicode、全部輸入的全稱保證 | DA。不宣稱一定擋下私人位置；QDA-R2-33-01 的殘餘情形已列為限制（第 13.2 節） | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-R2-33-BIND（R2） | R2 dispatch 的 binding，與 R1 之後 Executor 的全程 binding | dispatcher／Orchestrator。Executor 的部分已補齊（事件 54、55）；R2 dispatch 的核對由 Orchestrator 記在 run record | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-R2-33-ISSUE（R2） | 遠端 Issue 原文的 hash 與狀態 | Orchestrator | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-R2-33-PRIVATE（R2） | 在私有 GPX、住家位置、保留行程與真實使用分布上的保護效果 | **acceptor**（RB-7）。維持 NOT VERIFIED | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NR-R2-33-LIVE（R2） | 真實 LLM、HTTP／API、正式 E1 Lite／E2、費用與模型表現 | **acceptor**。維持 NOT RUN | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-R2-33-INTEGRATION（R2） | PLN-2 的引文、PLN-5 的 LM-6 重用與送出、PLN-6 的計數 fake 與正式入口、G-APP／G-DOC 的實際文案、尚未選定的詞彙表 | 之後各 Ticket 的 Executor／DA；Orchestrator；SPEC-PLN 的 SIA。維持 NOT VERIFIED | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| NV-R2-33-MUTATION（R2） | worklog 中 80／89 項 mutation checks 沒有重做；暫存腳本不在交付內 | Orchestrator（保管 self-verification evidence）；不是 gate | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-R2-33-UNIVERSAL（R2） | 全部 Unicode 組合與語意上私人位置的保證 | DA：QDA-R2-33-01 已處置為已知限制（CL-PLN-9）。全稱保證維持 NOT VERIFIED，也不宣稱 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |

來源：[`issue-33.md` 13.5](../worklog/issue-33.md#L1089)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| R-33-PLN2-1 | 不變：引文仍以 `plan` 的三個判斷式檢查。另加一例：引文含零寬字元、去掉之後變成路徑開頭時，照 UN-2a 的原定義判定，不另外加 GD-7 的看法（第 4.2 節） | PLN-2（UN-2a） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-33-PLN5-1 | 座標、`.gpx`、路徑與 `has_high_precision_decimal` 的檢查，也要在第二種看法上執行，任一份成立就是 `privacy_block`（第 4.2 節）。類別與 CL-PLN-8 **相同**（第 7.4 節）。重用 `planner.guard._without_hidden`，不另寫類別清單（C-12）。CL-PLN-9 的限制同樣適用：不要求 LM-6 另外處理合成字母（第 8 節）。PLN-5 的派工內容要附上第 8 節 | PLN-5（LM-6） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-33-KB-1 | 詞彙表的公路名稱與別名，要以 CL-PLN-6 的方式證明不被 GD 擋下；不合格就調整名稱或別名，不以 GD 的例外處理（第 4.2 節） | G-KB 的 derivation | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| R-33-DOC-1 | 介面的 U-3 說明與 `DESIGN.md` §12 要寫明：輸入保護是樣式比對；會誤擋與門牌同形的道路寫法，請騎士改寫；擋不住的寫法有：不寫「號」的門牌、與文字黏連或在括號中的路徑、以地名或敘述透露的位置（第 4.2 節），以及街道用語與數字之間有標點或括號的門牌（第 7.2 節）；不得寫成「行程描述一定不含私人位置」。**另加（CL-PLN-9，第 8 節）**：檔名與路徑以 ASCII 的寫法辨識；帶重音的字母或其他文字系統的相似字母寫成的檔名或路徑不會被擋下；不得寫成能擋下所有檔名與路徑。誤擋的例子另有 C-8（GD-6）、C-9（中文數字）、C-11（`Sm` 符號）。**C-9 的例子依 N-R2-33-01 更正（第 13.1 節）**：「合成路十字口三號」不會被擋下，不得當作誤擋的例子 | G-APP、G-DOC | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-7 | 本測試匯入 `plan_result()`、`_wording_violations`、`SPEC_001`、`DECISION_QDA`、`ROOT`、`SRC_DIR`；那些輔助函式改動時，本測試要跟著調整。Orchestrator 傳遞 | 之後修改 `tests/test_plan_con1.py`、`tests/test_plan_con2.py` 輔助函式的 Ticket | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |

### # 34 PLN-2 的逐項交接

來源：[`issue-34.md` 17.3](../worklog/issue-34.md#L1040)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| BLOCKED-34-1 | CL-PLN-10：`planner/__init__.py` 維持 PLN-1 的內容，就是最終形態（第 15.2 節） | PLN-2 Executor（已處置）；Orchestrator 保管紀錄 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-1（UN-5 與 UN-7 的順序） | QDA-34-01 → CL-PLN-13 (1)：維持 UN-5 先於 UN-7 | PLN-2 Executor（已處置）；Orchestrator 保管紀錄 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-2（重複的 `via`） | QDA-34-02 → CL-PLN-13 (2)：一律 `invalid_output`；已實作（R-34-5），R2 符合 | PLN-2 Executor（已處置）；Orchestrator 保管紀錄 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-3（選項名稱重複） | QDA-34-03 → CL-PLN-13 (3)：詞彙表與 Profile 保證唯一，`PlaceVocabulary` 與 `check_vocabulary_for_profile` 檢查；已實作（R-34-6），R2 符合 | PLN-6 的 Executor（R-34-PLN6-2）；G-KB（R-34-KB-1） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-4（`origin = planner` 的加油休息） | R1：在 v1 的邊界內；DA：TI-PLN-BR5-1，PLN-4、PLN-5 不得自行擴充列舉 | DA（W-PLN-ACQ） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-5（位置 0 或 n 的加油） | QDA-34-04：PLN-4 在 RP-3 的合法性階段拒絕（R-34-PLN4-1）；`breaks.py` 的 ValueError 保留為內部斷言 | PLN-4 的 Executor | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-6（UN-5 的空 `unresolved`） | R1：在契約內；文字屬 AS-8 | PLN-6 的 Executor；DA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-7（REPLAN／EXPLAIN 的欄位名稱） | R1：在契約內（HOW）；R-34-PLN45-1 | Orchestrator 傳遞；PLN-4、PLN-5 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-8（UN-3 的 ConflictNotice） | R1：在契約內 | PLN-2 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-9（ETA 未知時的折返點預設休息） | QDA-34-05 → CL-PLN-13 (4)：AC(8) 只限制 AR-2，維持現行行為 | PLN-2 Executor（已處置）；Orchestrator 保管紀錄 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-10（回覆單向時 CQ-5 未答） | R1：在契約內 | G-APP 知悉 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-11（取消之後 CQ-6 仍必答） | R1：在契約內，UX 的已知限制 | G-APP；需要改變時 DA | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-12（規則 3 的證據代號） | R1：在契約內 | W-VAL-R3／DA | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-13（package 匯入與 PLN-3 之後的模組） | CL-PLN-10／11（第 15.2 節）；R1：已裁決 | Orchestrator 傳遞 R-34-PLN-1、R-34-PLN6-1 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-14（`ResolvedRoute` 的快照代號核對） | R1：在契約內 | PLN-2 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-15（題號 0 起算） | R1：在契約內（HOW） | G-APP | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| NC-34-1 | 第 17.2 節 | Orchestrator（已記錄，事件 67）；acceptor（已告知） | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NC-34-2（`aliases` 不檢查） | R2 第 6 節：在契約內，不需新的 DA routing；按現有規則傳遞 | Orchestrator／G-KB | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| NC-34-3（`BreakRequest.place_kind` 必填） | R2 第 6 節：在契約內，屬 R-34-4 的實作方式；之後的 Ticket 必須沿用 | Orchestrator 傳遞；PLN-3～PLN-6 的 Executor | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| NC-34-4（LF 測試需要 Git） | R2 第 6 節：在 operating scope 內 | Dispatcher（維持 Git 環境） | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |

來源：[`issue-34.md` 17.4](../worklog/issue-34.md#L1065)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| NV-34-01（R1） | R1 dispatch 的 binding 與存取 | dispatcher／Orchestrator；R1 的 dispatch 記在 run record（事件 64）。不由本 Executor 核對 | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-34-02（R1） | Executor 的全程 binding；第 10 節的 52 項 mutation 沒有由 reviewer 重做 | Orchestrator。Binding 已核對（事件 63、66，245 則，符合）；mutation 是 self-verification evidence，不是 gate | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-34-03（R1） | 真實騎乘、保留行程、真實詞彙表／Profile、凍結產物內容與實際 LLM 行為 | **acceptor**（RB-3、RB-4、RB-7）。維持 NOT VERIFIED／NOT RUN | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-34-04（R1） | PLN-3 的 ETA 含休息、PLN-4 的保留、PLN-5 的提示與 client、PLN-6 的入口與結果 | 之後各 Ticket 的 Executor；SPEC-PLN 的 SIA。維持 NOT VERIFIED | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| NV-34-05（R1） | QDA-34-01～05 的 DA 裁決 | 已由 `decision-20261121-issue34-r1-qda.md`（`2673206`）裁決 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-R2-34-01（R2） | R2 dispatch 的 binding、存取與 record 原樣保存；correction 的 Executor 全程 binding | dispatcher／Orchestrator。已補齊：R2 dispatch 事件 68（符合；record 原樣複製後 SHA-256 相同），Executor 事件 66（245 則，符合） | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-R2-34-02（R2） | 第 16.5 節 70 項 mutation 與第 16.6 節 CRLF checkout 的 full suite，沒有由 reviewer 在該環境重做 | Orchestrator／本 Executor 保留原 evidence；不是 closure AC。R2 在自己的 subject 上兩次 full pytest `9223 passed` | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-R2-34-03（R2） | 真實騎乘、保留行程、真實詞彙表／Profile、私人位置與凍結產物內容 | **acceptor**（RB-7）。維持 NOT VERIFIED | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-R2-34-04（R2） | 真實 LLM、外部來源 API、E1 Lite／E2；PLN-3～PLN-6 的接線 | 真實資料與支出：**acceptor**；接線：之後各 Ticket 的 Executor、DA、SPEC-PLN 的 SIA。維持 NOT RUN／NOT VERIFIED | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-34-ISSUE | GitHub Issue #34 的遠端現況（沒有連網） | Orchestrator；沿用 dispatch pack 原文的 SHA-256 | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-34-ALL | 「所有輸入」的全稱宣稱 | 不宣稱；只限於第 7、10、16 節實際測過的案例 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |

來源：[`issue-34.md` 17.5](../worklog/issue-34.md#L1081)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| R-34-PLN-1 | 不修改 `planner/__init__.py`、`tests/test_planner_pln1.py`、`tests/test_planner_pln2.py`；公開名稱以各子模組的 `__all__` 提供；E-9 依 CL-PLN-11（`decision-20261121-issue34-qda.md` 第 3.2 節） | PLN-3～PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-34-PLN6-1 | `moto_copilot.planner.run` 是對外的入口；`start_plan`、`continue_plan`、`Outcome` 的各型別（含 `PreparationFailed`）在 `run` 的 `__all__`；整合測試從 `run` 匯入（同上） | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-34-PLN6-2 | `start_plan` 在表單檢查之後、UNDERSTAND 之前呼叫 `check_vocabulary_for_profile`；ValueError 不轉成 `Outcome`；整合測試證明此時 transport 的呼叫次數是 0（`decision-20261121-issue34-r1-qda.md` 第 4.2 節） | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-34-PLN45-1 | REPLAN、EXPLAIN 的輸入輸出一律使用 `planner/types.py` 的名稱與欄位（D-18），不另定一份（`decision-20261121-issue34-qda.md` 第 3.2 節） | PLN-4、PLN-5 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-34-PLN4-1 | RP-3 的 `add_refuel`：目標檢查點的 `after_seg_count` 不是 0 也不是 n，否則 `no_valid_change`；測試各一例（`decision-20261121-issue34-r1-qda.md` 第 4.2 節） | PLN-4 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-34-PLN5-1 | UNDERSTAND 的提示寫明 `turnaround` 只表示折返點、地點一律以詞彙表的代號表示、同一個途經點不重複列出（同上） | PLN-5 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-34-KB-1 | 詞彙表不使用 `turnaround` 為任何代號；地點名稱互不相同、每條道路的入口名稱互不相同、都不等於固定選項的文字；出發錨點的名稱不與地點名稱相同（同上）；NC-34-2 的 `aliases` 依現有規則不受限制 | G-KB | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| TI-PLN-BR5-1 | 第一次規劃的加油休息的 BreakArrangement `origin`（C-4） | W-PLN-ACQ（DA） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| NC-34-3 | 建立 `BreakRequest` 時必須給 `place_kind`（`via` 或 `turnaround`）；`map_rider_breaks` 只依它對應，不以字串推斷類別（R-34-4、CL-PLN-12） | PLN-3～PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |

### # 35 PLN-3 的逐項交接

來源：[`issue-35.md` 14.2](../worklog/issue-35.md#L473)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| C-1（評估在第一個候選之前失敗時的 TX-STEP） | BR-1 的不符：R1 判定在契約內，用 `failed_round(step_text=TX_STEP_CATALOG)`，結果是 `evaluation_failed`（DA record 第 2.1 節第 4 點）。AR-2 的 ETA：**CL-PLN-15**（DA record 第 2.1 節第 1～3 點），見 14.1 | PLN-6 的 Executor（R-35-PLN6-1） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-2（所有 `compute_eta` 都經過本模組） | R1：在契約內，是 PLN-6 的義務。DA 寫成 **R-35-PLN6-3**（AST：`assemble.py`、`run.py` 不匯入 `moto_copilot.pace`） | PLN-6 的 Executor；SPEC-PLN SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-3（規則 4 的證據） | **CL-PLN-16**（DA record 第 2.2 節），見 14.1 | G-SRC（R-35-SRC-1）；PLN-6（R-35-PLN6-2）；DA（TI-PLN-TL3-1） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-4（傳遞載入 `routing.valhalla`、`ingest`） | R1：在契約內。DD-PLN-3 約束的是主程式自己的匯入；CL-PLN-11 的禁止清單都不在 `sys.modules`（R1 K-10） | DA、SPEC-PLN SIA（知悉） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-5（出發時間的小數） | R1：在契約內（SC-1 允許小數；ETA 表頭取到秒是凍結的 `pace` 的行為；R1 probe P9） | DA、G-APP（知悉） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-6（評估前的輸入錯誤直接拋出） | R1：在契約內（評估開始前以固定訊息拋出是 fail closed；缺出發油量由 FM-2 在進入規劃前擋下）。PLN-4、PLN-6 不得把這些例外轉成計畫 | PLN-4、PLN-6 的 Executor | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-7（配速表不合契約 3） | R1：在契約內（CL-PLN-2 只把 EV-1 列為 `PreparationFailed`；R1 probe P2） | PLN-3 Executor（已處置）；Orchestrator 保管紀錄 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-8（TI-VAL-RSV-1） | R1：在契約內（R1 第 4.1 節；probe P3）。producer 端的修正依 TI-VAL-RSV-1 的 trigger | DA（TI-VAL-RSV-1）；Orchestrator 傳遞 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-9（候選數沒有上限） | R1：在契約內（EV-5、D9；FM-2 `window_over_24h`）。PLN-6 必須先通過 `check_form` | PLN-6 的 Executor | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-10（E-8 的替代證據） | R1：在契約內，是合理的讀法；不證明 PLN-6 | PLN-6；SPEC-PLN SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-11（`round_record` 的 `changes`） | R1：在契約內（RP-3 的合法性屬 PLN-4；`round_record` 只檢查 V-13 的有無） | PLN-4 的 Executor | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |

來源：[`issue-35.md` 14.3](../worklog/issue-35.md#L491)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| NV-R1-35-01 | 真實騎乘資料、保留行程、真實路線引擎、真實加油站、暮光終與路況上的行為 | **acceptor**（RB-3、RB-7）；G-SRC。維持 NOT VERIFIED | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-R1-35-02 | 規則 3 的實際判定 | **acceptor**（W-VAL-R3 BLOCKED）。維持 NOT RUN；只以注入的 stub 驗證接線 | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-R1-35-03 | GitHub Issue #35 的遠端現況 | Orchestrator。沒有連網；以 pack 原文的 SHA-256 與 run record §4 比對（同第 12 節 NV-35-05） | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-R1-35-04 | Executor 的 45 個 mutation 結果沒有由 reviewer 重跑 | —（不影響 verdict）。R1 改以自寫的 probes 獨立檢查行為；第 9 節是 self-verification evidence，不是 gate | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-R1-35-05 | R1 review 的 binding | Orchestrator。已核對：事件 74，(`claude-opus-5-5`, `high`) 110 則，符合 | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-R1-35-06 | 「所有輸入」的全稱性質 | 不宣稱；只限於第 6、9 節與 R1 第 3～5 節實際執行的案例 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-35-01～04、06、07（第 12 節） | 真實資料、規則 3、PLN-4／PLN-6 的接線、真實 LLM／E1 Lite／E2、全稱宣稱、Executor binding | 同第 12 節的 owner；NV-35-07 已由事件 71 核對（183 則，符合）；其他維持原狀 | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |

來源：[`issue-35.md` 14.4](../worklog/issue-35.md#L503)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| R-35-PLN6-1 | AR-2 的 ETA 依 CL-PLN-15 經 `guarded_eta` 以 `earliest_departure` 計算；失敗時以 `failed_round(step_text=TX_STEP_ETA.format(time=fmt_time(earliest_departure)))` 組成第 0 輪，結果 `evaluation_failed`；`PreparedRoute.failure` 非 None 時不計算它，沿用涵蓋比例的失敗。整合測試各一例 | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-35-PLN6-2 | `start_plan` 在 UNDERSTAND 之前檢查 CL-PLN-16（有路況來源而沒有 `EV-ROAD` → 固定訊息的 `ValueError`，transport 呼叫次數 0） | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-35-PLN6-3 | 不直接呼叫 `pace.compute_eta`，每一次 ETA 都經 `planner.evaluate`（`evaluate_round` 或 `guarded_eta`）；AST 測試 `assemble.py`、`run.py` 不匯入 `moto_copilot.pace`（本 worklog 的 C-2） | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-35-PLN6-4 | N-35-01：整合測試加入「缺 `tank_capacity_l`」與「缺 `consumption_l_per_100km`」各一例，規則 2 是 `R2_PROFILE_INCOMPLETE`（UNKNOWN），沒有 FEASIBLE 的候選 | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-35-PLN4-1 | `found` 與結束的判定只在該輪 `failure is None` 時進行；評估失敗的一輪不得以 `best_status` 判定 `found` | PLN-4（RP-1） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-35-SRC-1 | 路況工具在 `source_available = True` 時一定附上 `EV-ROAD`；暮光終與加油站的證據依 TL-1、TL-2 | G-SRC | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| TI-PLN-TL3-1 | 是否在型別層收緊 `RoadEventsInput` | DA（G-SRC 的 derivation） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-2（本 worklog） | 所有 ETA 只透過 `guarded_eta`（AR-2）或 `evaluate_round`（候選）計算（與 R-35-PLN6-3 相同） | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-6（本 worklog） | `evaluate_round` 在評估前對不合格的安排（契約 4、V-16）或缺出發油量拋出固定訊息的 TypeError／ValueError；不得把這些例外轉成計畫；RP-3 不合格的提案在套用前拒絕 | PLN-4、PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-9（本 worklog） | 候選數沒有上限；呼叫 `evaluate_round` 之前必須通過 `check_form`（`window_over_24h`） | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-11（本 worklog） | `round_record` 不驗證 `ArrangementChange` 的內容；RP-2、RP-3、TX-CHG 由 PLN-4 負責 | PLN-4 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |

### # 36 PLN-4 的逐項交接

來源：[`issue-36.md` 15.2](../worklog/issue-36.md#L657)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| C-1（折返點的 `leg`） | **CL-PLN-17**（DA record 第 2.1 節），見 15.1；PLN-5 的提示說明 `leg` 的定義 | PLN-5（R-36-PLN5-1） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-2（`remove_refuel` 的 from／to） | R1：在契約內（RP-2：`from` 取自原安排，其他種類的 `to_duration_min` 是 null）。保留；PLN-6 不把 `add_refuel` 的 `to_duration_s` 當成實際休息長度 | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-3（`change_break_duration` 保留 `origin`） | R1：在契約內（RP-4 沒有要求改來源；騎士的兩種來源不可能走到此分支）。保留 | PLN-6、SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-4（步驟拋出例外／畸形輸出） | R1：步驟拋出 `Exception` 在契約內（LM-8、DD-PLN-5）；缺欄位的缺口由 R1-36-01 修正（R2 RESOLVED）。PLN-5 仍回傳 `planner.types` 的既有型別 | PLN-5 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-5（空提案 → `not_materially_different`） | R1：在契約內（沒有 minItems 的明文）。PLN-5 的 JSON Schema 若另行拒絕，屬它的契約核對，不回溯改本 Ticket | PLN-5、SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-6（以前一輪的安排判定合法性） | R1：在契約內（同一檢查點不得兩筆；先在前一輪移除，下一輪才能新增）。保留 | PLN-5（提案時遵守） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-7（不是整分鐘的休息） | **CL-PLN-18**（DA record 第 2.2 節）：入口拒絕（R-36-1）；入口的 `ValueError` 是程式錯誤，不轉成 `Outcome` | PLN-6（R-36-PLN6-1） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-8（給 PLN-6 的介面） | R1：在契約內（最後評估的安排、跨輪候選、`evaluation_failed` 與 `stop_reason` 的對應符合 S12、V-13；AR-2 的失敗依 CL-PLN-15 在前一層處理）。交接；PLN-6 的組裝未驗證 | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-9（測試中的 LM-6 清單） | R1：在契約內，本 Ticket 的證據足夠；不取代 PLN-5 真正的隱私檢查與 PLN-6 對每一份 transport 輸入的整合驗證 | PLN-5、PLN-6、SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-10（E-8 的外殼） | R1：在契約內；不得宣稱已證明 AS-\* | PLN-6、SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-11（傳遞載入） | R1：在契約內（直接匯入符合 DD-PLN-3；禁止清單沒有載入） | SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-12（假的 client 計數） | R1：本 Ticket 可接受；PLN-5 仍須依自己的契約測 `client_factory` 與 transport | PLN-5、SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |

來源：[`issue-36.md` 15.3](../worklog/issue-36.md#L676)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| NV-36-R1-01 | R1 的全程 binding、Codex 的精確 model、rollout 存取、record 原樣轉錄的雜湊 | **Orchestrator**。已核對：事件 79，`turn_context` 集合 {(`gpt-6.1-sol`, `high`, `workspace-write`)}，符合；record SHA-256 見上表 | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-36-R1-02 | 真實騎乘資料、保留行程、真實加油站與營業時段、預報、路況、暮光終、真實路線品質 | **acceptor**（RB-3、RB-7）；G-SRC、W-PLN-RREQ 的 DA derivation。維持 NOT VERIFIED | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-36-R1-03 | 真實 LLM、拒答率、提案品質、AB-1／AB-9 的實際執行、API 支出；規則 3 的真實判定 | **acceptor**（W-PLN-LIVE、RB-4；W-VAL-R3）。維持 NOT RUN | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-36-R1-04 | PLN-5 的 LM-6／transport、PLN-6 的 AS-\*／`Outcome`、SPEC-PLN 的整合與 phase acceptance | 之後各 Ticket 的 Executor、SIA reviewer、DA。維持 NOT VERIFIED | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| NV-36-R1-05 | E1 Lite、E2 | **acceptor**。NOT RUN（本 Ticket 排除；沒有執行 `experiments/`） | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-36-R1-06 | GitHub Issue #36 的遠端現況 | Orchestrator。沒有連網；以 pack 原文的 SHA-256 比對 | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-36-R2-01 | R2 與 correction 的全程 binding、rollout 存取、record 原樣轉錄 | **Orchestrator**。已核對：R2 是事件 82，`turn_context` 集合 {(`gpt-6.1-sol`, `high`, `workspace-write`)}，符合；Executor 全程 188 則，符合（事件 81）；R2 record SHA-256 見上表 | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-36-R2-02 | 私有騎乘資料、保留行程上的效果與真實位置的隱私 | **acceptor**（RB-7）。維持 NOT VERIFIED；不以合成 probes 宣稱已驗證 | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-36-R2-03 | 真實 Planner LLM 與外部 API、AB-1／AB-9、E1 Lite／E2 | **acceptor**。維持 BLOCKED／NOT RUN | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-36-R2-04 | 第 9、14.7 節的 mutation 沒有由 reviewer 重跑；暫存工具不在 tracked evidence 內 | —（不影響 verdict）。R2 以完整測試、原始碼與獨立 probes 判定；mutation 是 self-verification，不是 gate | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-36-01～09（第 12、14.9 節） | 真實資料、真實 LLM、規則 3、PLN-5／PLN-6 的接線、E1 Lite／E2、遠端 Issue、全稱宣稱、Executor binding | 同第 12、14.9 節的 owner；NV-36-08、NV-36-09 已由事件 81 核對（188 則，符合）；其他維持原狀 | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-36-C-01 | run record 事件 80 記載的 DA record SHA-256 尾端（`…3d227f`）與本 Executor 重算值（`…28987f3d`）不同 | **Orchestrator**：核對並視需要以 record-only 的方式更正 run record；本 Executor 不修改它 | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |

來源：[`issue-36.md` 15.4](../worklog/issue-36.md#L693)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| R-36-PLN5-1 | REPLAN 的提示說明 `leg` 的定義（CL-PLN-17：`outbound` 含折返點本身，`return` 從折返點之後開始）與「休息長度以整數分鐘表示」；`to_duration_min` 維持 1～600 的整數（RP-2） | PLN-5（LM-10） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-36-PLN6-1 | 交給 `plan_rounds` 的第 0 輪安排只來自 `arrange_round0` 與 BR-5 的加油休息（滿足 CL-PLN-18）；`plan_rounds` 入口的 `ValueError` 是程式錯誤，不轉成 `Outcome`（與 AS-7 的 `PlanResultInvalid` 同類） | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-4（本 worklog） | REPLAN 步驟回傳 `planner.types` 的 `ReplanOutput`／`StepFailure`；拋出例外或其他物件在 PLN-4 都是 `no_valid_change` | PLN-5 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-5（本 worklog） | 空提案在 PLN-4 是 `not_materially_different`；PLN-5 的 JSON Schema 是否允許空的 `changes` 由它的契約核對 | PLN-5、SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-8（本 worklog） | `ReplanResult.stop_reason` → `result_kind`；`candidates()` 是全部輪次的候選；`breaks()`、`refuel_stops()` 是最後一輪評估所用的安排（S12）；InfeasibilityReport 依 AS-5；AR-2 的失敗以 `failed_round` 在 `plan_rounds` 之前處理（CL-PLN-15）；不把 `add_refuel` 的 `to_duration_s` 當成實際休息長度（C-2） | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-9（本 worklog） | ReplanInput 以真正的 LM-6 再檢查（PLN-6 AC(5)：送給 transport 的每一份輸入都通過 LM-6） | PLN-5、PLN-6、SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-10（本 worklog） | 測試中的 PlanResult 外殼不是 AS-\* 的證明 | PLN-6、SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-11（本 worklog） | `replan` 經由 `evaluate` 傳遞載入 `routes`、`pace`、`validator`、`sources`；`replan.py` 自己的匯入只限 DD-PLN-3 | SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-12（本 worklog） | `client_factory` 與 transport 的計數由 PLN-5 依自己的契約測試 | PLN-5、SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |

### # 37 PLN-5 的逐項交接

來源：[`issue-37.md` 18.2](../worklog/issue-37.md#L1236)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| C-1（字元數不是 token 的上界） | DA 2.1、CL-PLN-19：改為 UTF-8 位元組數＋256，超過估計後停止；已實作（R-37-1）。上界的假設與 256 的保留量 NOT VERIFIED | acceptor（W-PLN-LIVE 以真實 token 數核對） | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| C-2（累計的範圍） | DA 2.2、CL-PLN-20：一份授權物件在一個行程中只有一份累計；已實作（R-37-2）。在途呼叫依 R2-37-01 納入 | acceptor（Q-ACC-37-1）；W-PLN-LIVE 的入口（R-37-LIVE-1） | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| C-3（讀不到的費用記為 worst） | DA 2.1 第 2 點：維持現行 | PLN-5 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-4（端點的讀法） | R1 第 8 節：在 LM-3 的範圍內，保留 | SIA 知悉 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-5（型別錯的請求是 TypeError） | R1：契約內；無鏈的要求由 R1-37-01 修正（第 15.2、17.2 節） | PLN-6 Executor（只傳既有型別） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-6（拒絕 lone surrogate） | R1：fail closed，保留 | SIA 知悉 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-7（數值欄位） | DA 2.3 與第 8 節（CL-PLN-21、CL-PLN-22）：序列化文字以兩個數值判斷式檢查；已實作 | G-APP（R-37-APP-1） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-8（提示的效果與凍結） | R1：真實效果明列排除 | acceptor（W-PLN-LIVE）；DA（G-E2、TI-PLN-E2-1） | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| C-9（沒有行程描述時的 UNDERSTAND） | R1：屬 PLN-6 | PLN-6 Executor | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-10（thinking block 與 SDK 的實際行為） | R1：真實 SDK／API NOT RUN | acceptor（W-PLN-LIVE）；之後的 Executor | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| C-11（等價的 mutation） | R1：知悉 | SIA 知悉 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-12（PLN-6 的接線） | R1：待 PLN-6 與 SIA | PLN-6 Executor；SIA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-13（序列化文字的檢查範圍） | DA 第 8 節（CL-PLN-22）：解決（第 16 節） | PLN-5 Executor（已處置）；Orchestrator 保管紀錄 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-14（指數寫法） | DA 第 8 節：樣式的邊界，維持 | DA 知悉；G-APP（R-37-APP-1） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-15（lone surrogate 的位元組數） | DA 第 8 節：方向保守，維持 | W-PLN-LIVE 知悉 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-16（`ledger_for` 保留授權物件） | DA 第 8 節：CL-PLN-20 的直接結果，維持 | W-PLN-LIVE Executor | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-17（引號中的路徑） | R2 第 7 節、Alternate 第 4.5 節：在既有限制內，沿用 R-33-DOC-1；程式不改 | G-APP、G-DOC（Orchestrator 轉達） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-18（範圍讀法） | Orchestrator 確認正確；Alternate 第 4.5 節：在契約內 | PLN-5 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-19（鎖的原子性沒有 deterministic 測試） | Alternate 第 4.5 節：契約內，non-blocking；行為有結構性證據 | SIA reviewer 知悉（Orchestrator 轉達） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-20（外來例外換成 builtin 的父類別） | Alternate 第 4.5 節：契約內的 HOW | PLN-6 Executor：不要以 `FrozenInstanceError`、`KeyError` 等子類別攔截 `planner.llm` 的錯誤 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| OBS-ALT-1（不是 `Exception` 的 BaseException 不經邊界） | Alternate 第 5 節：已知邊界；擴大涵蓋屬契約語義的擴大 | Orchestrator 轉達 SIA reviewer 與 PLN-6 Executor 知悉；擴大時 required authority = DA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| OBS-ALT-2（物件層級的操作，例如不存在的屬性） | Alternate 第 5 節：不是新增 callable 的出口；邊界的範圍說明 | Orchestrator 轉達 SIA reviewer 知悉；擴大時 DA；最上層的例外格式屬 G-APP | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| OBS-ALT-3（`capture_locals=True` 的 traceback） | Alternate 第 5 節：知悉 | G-APP Executor（記錄或顯示 traceback 時不開啟 locals 的擷取） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| OBS-ALT-4（`create` 拋出 BaseException 時只 release） | Alternate 第 5 節：Low，不是回歸 | W-PLN-LIVE Executor（接線時留意，R-37-LIVE-1）；改為以 worst 入帳由 DA 在 W-PLN-LIVE 的 derivation 決定 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| OBS-ALT-5（極大的 token 數使預留留在在途） | Alternate 第 5 節：Low，方向保守 | Orchestrator 轉達 SIA reviewer 知悉；留給之後獲授權修改 `budget.py` 的工作 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |

來源：[`issue-37.md` 18.3](../worklog/issue-37.md#L1266)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| NV-37-R1-BIND、NV-R2-37-BIND、NV-ALT-BIND | 各次 reviewer dispatch 的 binding；Executor 的全程 binding | **Orchestrator**。Executor 的全程已核對（事件 93，335 則，符合）；各 reviewer 的 dispatch 核對記在 run record | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-37-R1-PRIVATE、NV-R2-37-PRIVATE、NV-ALT-PRIVATE（以及本 worklog 的 NV-37-PRIVATE） | 真實 GPX、住家位置與私有騎乘資料上的隱私效果 | **acceptor**（RB-7）。維持 NOT VERIFIED；沒有讀取、列出或搜尋 `data/` | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NR-37-R1-LIVE、NR-R2-37-LIVE、NR-ALT-LIVE（以及 NR-37-LIVE） | 真實 SDK 的建構與 API、三個步驟的模型行為、拒答率、提示效果、位元組上界與 256 保留量、實際費用與帳單 | **acceptor**（W-PLN-LIVE；RB-3、RB-4）。維持 **BLOCKED／NOT RUN**；本 Ticket 沒有任何真實 API 呼叫 | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NR-37-R1-EXP、NR-R2-37-EXP（以及 NR-37-E2） | E1 Lite、E2、AB-1／AB-9 的實際執行 | **acceptor**。NOT RUN；沒有執行 `experiments/` 下任何腳本 | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-37-R1-INTEGRATION、NV-R2-37-INTEGRATION、NV-ALT-SCOPE | PLN-6、G-APP、G-DOC、G-SRC、G-KB、W-PLN-RREQ 的接線；SPEC-PLN 的 Spec 層級與 OC-1 的整合 | 相應的 Executor、**SIA reviewer**、DA。維持 NOT VERIFIED | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| NV-ALT-APP | `app/` 內沒有 `SpendAuthorization` 的直接搜尋（Alternate 沒有在該路徑搜尋） | **SIA reviewer**。本 Ticket 的 `test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization` 有掃描 `app/*.py`，但那是 Executor 的測試 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| NV-ALT-CONC | 多行程之間的累計（CL-PLN-20 明文不由程式保證）；沒有 GIL 的 Python build；Streamlit 實際執行緒模型下的行為 | W-PLN-LIVE、G-APP 的 Executor；**acceptor**（Q-ACC-37-1） | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-ALT-FM6 | FM-6 的 16 個檔只以 diff 的路徑清單確認沒有觸及，沒有重算凍結的 hash（R2 已做） | —（範圍內已足夠） | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-37-R1-MUT、NV-R2-37-MUTATION、NV-ALT-MUT（以及 NV-37-MUT） | 第 10、15.6、16.6、17.5 節的 mutation 沒有由 reviewer 重做 | —（self-verification evidence，不是 gate） | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-37-R1-REMOTE、NV-R2-37-REMOTE、NV-ALT-REMOTE（以及 NV-37-ISSUE） | GitHub Issue #37 的遠端現況 | **Orchestrator**；沒有連網，以 pack 原文的 SHA-256 比對 | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-37-R1-UNIVERSAL（以及 NV-37-ALL） | 所有字串、端點、例外、並行情形的全稱保證 | 不宣稱；只限各節實際測過的範圍 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |

來源：[`issue-37.md` 18.4](../worklog/issue-37.md#L1282)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| R-37-PLN6-1 | 不建立 `SpendAuthorization`；`ctx.planner` 由呼叫者注入，整合測試只用 `ScriptedTransport`；`privacy_block` 依 LM-8 成為 `PlannerUnavailable`（UNDERSTAND）、`no_valid_change`（REPLAN）或 `not_generated`（EXPLAIN）（DA 第 3.2 節） | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| R-37-APP-1 | 出發油量的輸入元件只接受整數或一位小數（0～100），使 CL-PLN-21／22 不會誤擋（DA 第 3.2 節） | G-APP | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| R-37-LIVE-1 | 建立 `SpendAuthorization` 的入口在一個行程中只建立一份對應於一次授權的物件，不複製也不序列化它（Alternate 第 5 節的參考）；每次執行的估計支出記在 worklog 或 run record；跨次執行的累計由該 work item 的紀錄負責（DA 第 3.2 節） | W-PLN-LIVE（acceptor 授權之後） | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| Q-ACC-37-1 | 上限以估計的費用在同一次程式執行中累計，不讀帳單，重新啟動後不記得先前的支出。授權時要決定：(a) 是否接受以估計值執行上限、是否在授權金額內預留差額；(b) 授權涵蓋一次執行還是多次，以及多次時跨次累計的做法（DA 第 4 節） | **acceptor**（Orchestrator 在之後授權支出時原樣轉達） | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| C-17（R-33-DOC-1） | 輸入保護的限制說明加上引號中的路徑的例子（`去 "/home/x" 休息`）；不得寫成能擋下所有檔名與路徑 | G-APP、G-DOC | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-20 | 不要以 `FrozenInstanceError`、`KeyError` 等子類別攔截 `planner.llm` 的錯誤；以 builtin 父類別或 `StepFailure` 處理 | PLN-6 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| OBS-ALT-1～5 | 依 Alternate 第 5 節的 disposition；擴大涵蓋（OBS-ALT-1、2）或改變入帳方式（OBS-ALT-4、5）都需要 DA 或之後獲授權的工作 | SIA reviewer、PLN-6、G-APP、W-PLN-LIVE（見 18.2） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |

### # 38 PLN-6 的逐項交接

來源：[`issue-38.md` 16.3](../worklog/issue-38.md#L1001)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| C-1（只有目標 GPX 時以空 `free_text` 呼叫 UNDERSTAND） | **DA 已確認在契約內**（DA record 第 2.2 節；R1 第 6 節） | G-APP 知悉 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-2（resolver 異常 → `routing_unavailable`） | **DA 已確認在契約內** | W-PLN-RREQ（正式 resolver 的錯誤映射） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-3（UN-5 的空 `unresolved` 得到空引號） | **DA 已確認在契約內**；是否另訂文字是 TI-PLN-UX-1 | DA（TI-PLN-UX-1） | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-4（模板 FAIL 時不呼叫 EXPLAIN） | R1：在契約內 | PLN-6 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-5（第 0 輪之前失敗時 `adopted_conditions` 的兩個清單是空的） | R1：在契約內 | G-APP（依 `result_kind` 處理，不顯示成騎士的休息被取消） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-6（AR-2 的 ETA 每次都算） | R1：在契約內 | PLN-6 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-7（`Clarification.pending` 的型別） | **QDA-38-01 已裁決**（CL-PLN-23），已實作 | G-APP（R-38-APP-1） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-8（`continue_plan` 要求同一份詞彙表與 Profile） | R1：在契約內；型別邊界依 CL-PLN-23 | G-APP | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-9（`EV-PROFILE` 的 `source` 取 SPEC-001 §6） | R1：在契約內 | PLN-6 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-10（遮蔽名稱不含道路入口的名稱） | R1：在契約內 | G-KB 知悉 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-11（`target_gpx` 里程 half up 取整數） | R1：在契約內 | PLN-6 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-12（route_error 的 `evidence` 是空清單） | R1：在契約內 | PLN-6 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-13（S4 的站名不去重） | R1：在契約內 | PLN-6 Executor（已處置）；Orchestrator 保管紀錄 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-14（Planner 文字通過規則 5 但 V-9 拒絕 → `PlanResultInvalid`） | **DA 已確認在契約內**（不在附加前另外過濾） | G-APP（把 `PlanResultInvalid` 當成程式錯誤） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-15（只有數字的道路名稱的組合不是窮舉） | R1：在契約內 | SIA 知悉 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-16（只捕捉 `Exception`） | R1：在契約內（OBS-ALT-1） | 擴大屬 DA | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| C-17（替換後的錯誤不顯示原因） | R2、Alternate：在契約內 | G-APP、SIA 知悉（除錯以合成資料在本機重現） | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-18（OBS-ALT-1～3 不在邊界內） | R2、Alternate：在契約內；擴大屬 DA | SIA 知悉；G-APP 不開啟 locals 的擷取 | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-19（凍結欄位的賦值是 AttributeError、未知名稱是 TypeError） | R2、Alternate：在契約內 | SIA 知悉 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-20（繼承的方法與 property getter 不包裝） | Alternate：在契約內。**更正**：第 15.4 節寫「它們沒有 #38 的程式」，對繼承的方法正確，對 6 個 property getter 不精確——getter 有 #38 的程式（各一行）；它們不接受呼叫者的參數，讀取屬性是 OBS-ALT-2 所稱的物件層級操作（Alternate 第 7 節、OBS-ALT38-2） | SIA reviewer 知悉；擴大屬 DA | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| C-21（列舉只涵蓋兩個模組自己的 class） | Alternate：在契約內（CL-PLN-24、R-38-6） | SIA reviewer、DA 知悉 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |

來源：[`issue-38.md` 16.4](../worklog/issue-38.md#L1027)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| NV-38-BIND（含 NV-38-R1-BIND、NV-R2-38-BIND、NV-ALT-38-BIND、NV-38-EXEC-BIND） | 各次 reviewer dispatch 與 Executor 的全程 binding | **Orchestrator**。已核對：R1 事件 100、R2 事件 104、Alternate 事件 109、Executor 事件 98／102／107，都符合 | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-38-PRIVATE（含 NV-ALT-38-PRIVATE） | 真實 GPX、住家附近的位置、保留行程、私有凍結產物與真實資料下的隱私效果 | **acceptor**（RB-7）。維持 NOT VERIFIED；沒有讀取、列出或搜尋 `data/` | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NR-38-LIVE（含 NR-ALT-38-LIVE） | 真實 Planner 的三個步驟、拒答率、提示效果、SDK、token 上界與實際費用；AB-1、AB-9 的實際執行 | **acceptor**（W-PLN-LIVE；RB-3、RB-4）。維持 **BLOCKED／NOT RUN**；本 Ticket 沒有任何真實 API 呼叫 | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NR-38-SRC（含 NR-ALT-38-SRC） | 正式的 resolver、真實的路線引擎、加油站、營業時段、暮光終、路況；規則 3 的實際判定 | **DA**（G-SRC、W-PLN-RREQ）；**acceptor**（W-VAL-R3）。NOT RUN；只以合成輸入與 stub 驗證接線 | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NR-38-EXP（含 NR-ALT-38-EXP） | 正式 E1 Lite、E2 | **acceptor**。NOT RUN；沒有執行 `experiments/` 下任何腳本 | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| NV-38-APP | 介面上的顯示、`pending` 的使用、未預期例外的呈現 | G-APP 的 Executor；DA（R-38-APP-1、CL-PLN-23）。NOT VERIFIED | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| NV-38-REMOTE（含 NV-ALT-38-REMOTE） | GitHub Issue #38 的遠端現況 | **Orchestrator**；沒有連網，以 pack 原文的 SHA-256 比對 | K/U；Orchestrator（核對／紀錄）；DA（若變更契約） |
| NV-38-MUT（含 NV-ALT-38-MUT） | 第 9、14.5、15.5 節的 mutation 沒有由 reviewer 重做 | —（self-verification evidence，不是 gate） | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-ALT-38-FULL | Alternate Review 沒有重做完整的 R1 | —（R1 已完整審查；Alternate 以 full suite、diff 與 probes 判定沒有回歸） | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| NV-ALT-38-SCOPE（含 NV-38-UNIVERSAL） | 非 `Exception` 的 BaseException、`capture_locals=True` 的 traceback、並行的呼叫；所有 Unicode、名稱、輸入的全稱性質 | 不在邊界內（OBS-ALT-1、OBS-ALT-3），沒有測；全稱性質不宣稱。擴大屬 **DA** | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |

來源：[`issue-38.md` 16.5](../worklog/issue-38.md#L1042)；原始 audit／DA 的 authority 依該列引用與本 record §6/§7。

| ID | 原始交接事項／處置 | Owner（原責任；完成者不另開工作） | 本次 scope／required authority |
| --- | --- | --- | --- |
| TI-PLN-UX-1 | G-APP、G-DOC；`not_in_gazetteer` 而 `unresolved` 為空時的顯示文字是否另訂（5.5 的文字已由 acceptor 確認，改動需要提案）（DA record 第 3.2 節；C-3） | **DA** | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| TI-PLN-ERR-1 | 新的 Lightweight work item（需要 acceptor 的直接指示）；讓轉匯出的 `BreakBlocked`、`RefuelUnsupported`、`PreparationFailed` 在任何參數綁定錯誤下也只給固定訊息、無例外鏈；須修改已結案的 `types.py`、`evaluate.py`（DA record 第 7 節；CL-PLN-24） | **DA**（需要時由 acceptor 指示） | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| R-38-APP-1 | G-APP；依 CL-PLN-23 使用 `run.Clarification`：只以 `isinstance(outcome, run.Clarification)` 辨認；把 `pending` 存在同一行程的 session state、原樣交回 `continue_plan`；不序列化、不讀取內容；回答以 CQ-8 的題號與選項字串（或整數分鐘）組成（DA record 第 3.2 節；DA 定義） | G-APP 的 Executor | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| OBS-ALT38-1（Low） | 呼叫者直接建構並傳入型別不對的值時，`Rule5Gate` 與 `FormBlocked` 的 `repr` 會顯示那個值（CL-PLN-14 字面上的缺口；產品路徑不會發生）；決定是否併入 TI-PLN-ERR-1 或記為已知限制 | **DA**；Orchestrator 轉達 SIA reviewer | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| OBS-ALT38-2（Low） | 6 個 property getter 不在邊界內；手寫的唯讀 class 沒有 `__delattr__`（`del` 會成功）；`assemble.py` 說明沒有寫出 getter 不在內；若要擴大邊界或補上 `__delattr__`，由 DA 決定（可與 TI-PLN-ERR-1 一起考慮） | Orchestrator 轉達 SIA reviewer 與 G-APP 的 Executor 知悉；決定屬 **DA** | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| OBS-ALT38-3（Low） | 呼叫者自建並改寫 `args` 的 `PlanResultInvalid` 在 run 內被拋出時會被當成自己的錯誤放行；需要刻意這樣做，沒有資料路徑；不需要動作 | Orchestrator 轉達 SIA reviewer 知悉 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |
| OBS-ALT38-4（資訊） | G-APP 建構的前票輸入型別（`DuskInput`、`StationInputs`、`RoadEventsInput`、`RiderProfile` 等）拒絕不合格輸入時訊息固定，但保留呼叫端的 `__context__`；TI-PLN-ERR-1 的範圍是否包含它們；G-APP 不在處理含私有資料的例外的 `except` 區塊內建構這些輸入 | **DA**；G-APP 的 Executor | I/K/U；acceptor（資料／支出／新工作授權）；DA（設計）；Orchestrator（傳達） |
| OBS-ALT38-5（資訊，H-2 相關） | 被規則 5 拒絕的 Planner 文字若含座標樣式，`rule5_log[*].untraceable_values` 會留下分開的數字片段（V-9 不擋；S13、R-32-PLN6-1 的既定設計）；不顯示、不記錄 `untraceable_values`；改變留存內容屬 SPEC-VAL／SPEC-CON 的設計 | G-APP 的 Executor；Orchestrator 轉達 SIA reviewer；設計變更屬 **DA** | I/K/U；DA（目標 work item／語義）；Executor 依有效契約執行 |
| C-17～C-21（本 worklog） | 見 16.3；— | 見 16.3 | K/U；DA（若改語義／擴大範圍）；Orchestrator（保管紀錄） |
| 之前 Ticket 交來的事項 | #37 OBS-ALT-1～5、C-20 與 #35、#36 的 C-\* 依第 1 節的 follow-ups 處理；OBS-ALT-1～3 的邊界沿用（C-16、C-18）；— | SIA、DA 知悉 | I/K；primary_reviewer（本次接線判斷）；DA（語義變更）；Orchestrator（傳遞） |


## 10. 審查結果

本 Spec 的整合 subject 在宣告的 mock-only 範圍符合 SPLN-AC1–7 與治理 §4.7 五個範圍；沒有新的 blocking finding。§7/§8 的已知限制、owner 與 authority 全數保留。由 dispatcher 完成本次 binding／record 採用核對，之後交 DA 作 phase acceptance；本 reviewer 不代為接受或公開發布。

Verdict: PASS
