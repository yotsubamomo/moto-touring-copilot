# Issue #37 — PLN-5：R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37a`）→ SPEC-PLN v1（`derivation-spec-pln.md` §3、§4、§6.0、§6.5、§7、§8、§13，及共享 Run 4 boundary §4.10、§5、§9.2、§12）→ Issue #37；派工附的全部 follow-up requirements 一併適用 |
| Subject | dedicated worktree，detached HEAD；BASE `dc4cc0dbe3fda019567f816242d0a78c66055c39`；HEAD `94725127aed3d0e9904231123d02a76922f1c651` |
| Implementation | `d2ee35b`；test-only correction `d6b34ff`；`9472512` 只新增 worklog |
| Audit kind | **Ticket independent audit，R1，cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`，Codex；依 Bindings m3 O-6 與本次獨立派工 |
| 日期 | 2026-11-21 |
| 結論範圍 | 兩項 Medium／blocking implementation findings；三項交 Design Authority 的 routing signals。測試通過不等於全部契約通過；不作 Ticket completion、phase acceptance 或 release 決定 |

## 1. Independence 與 model assurance

| Governance §2.3 property | 本次滿足方式與證據邊界 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，未繼承 Executor 的對話、推理或結論。派工 pack、worklog 與其他正式 records 只作待驗證主張；自行讀取實作、測試、契約、Git history，執行兩輪全套測試及獨立 probes |
| Verifiable binding | 採用 Bindings §3.3 的專用 worktree、fresh Codex 與 self-written record 機制。binding 的 runtime rollout 核對由 **dispatcher／Orchestrator** 執行並記入 `docs/governance/records/run/run-20261120-oc1-run4.md` 的 **#37 R1 dispatch 事件**。本 subject 的 run record 最後只有事件 **85**（#37 Executor dispatch，仍標「進行中」）；**尚無本次 R1 事件或全程 binding 核對**，不能虛構事件編號或宣稱已看到核對結果。見 NV-37-R1-BIND；dispatcher 完成核對前，本 record 不單獨證明 binding gate 成立 |
| Autonomous access | 在本 worktree 自主取得原始檔與 Git blobs，沒有以 Executor 摘要限制 coverage。派工禁止的私有資料、憑證、外部路徑與網路均未存取；不需要這些資料即可查證本次 findings |
| Self-written record | 此檔由本 Reviewer 自行撰寫；未派 subagent，未讓 Executor 選擇、代寫、篩選或修改 findings／verdict。唯一新增的交付檔案即本 record |

Model assurance 與上述 context independence 分開陳述：run record 事件 **85** 記載 Executor `gov-executor`／`claude-opus-5-5`／`high`，agentId `a82b61a5cf5253ec0`；worklog §2 的 155 則觀測是 Executor 自我觀測，subject 中尚無 dispatcher 的全程核對。本 Reviewer 是 **Codex**；精確 model ID、effort、sandbox 與全部 turn 的 binding evidence 由 dispatcher 核對，不從角色名稱推定。**no model diversity claim**。未讀取 worktree 外的 rollout、transcript 或設定。

## 2. 契約與審查範圍

已閱讀 root `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3 的適用條文；治理 v2.2 §2.3、§3.8、§4.1–§4.7；impl-default v2 §6、§7 與 orch-default v2.2 的 audit dispatch／completion predicates。record 的最後一行格式依本次明確派工使用 `Verdict:`。

契約來源另包括：OC-1；SPEC-PLN 的上述段落；`DESIGN.md` §9.1、§9.2；SPEC-001 §2、§7.12、S22 與 LM-9 所引用的形狀；SPEC-RESOLUTION-001 §2.6；SPEC-CON 的 DD-CON-2／E-7；SPEC-VAL 的相關 boundary／分工；PD-5；高風險類別 §5；E1 freeze preparation §1.2；Issue #29、#32、#33、#34、#34 R1、#36 的 DA decision records 中適用的 follow-ups；run record 事件 48、85 與依賴結案資訊；#36 worklog §15.4 C-4／C-5／C-9／C-12。Issue #37 以派工所附原文為準，未查 GitHub。

逐檔讀取六個新模組與新測試全文、worklog；並查閱既有 `plan`、`planner` 的介面／測試 helper 及相關接線。沒有修改已結案的模組或既有測試，沒有重新裁決其 accepted 語義。本次不驗收 PLN-6、整份 SPEC-PLN 或 OC-1 的所有 AB。

## 3. 實際執行的檢查

所有命令均在本 worktree 執行，Python 均以 PATH 上的 **`python`** 呼叫；未變更 `PYTEST_DEBUG_TEMPROOT`。獨立 probes 用 PowerShell here-string 經 stdin 交給 `python -`，沒有建立暫存腳本。probes 的網路入口皆換成拋錯函式；SDK 換成假模組，client 全為 fake factory。端點環境測試把 transport 的 `os` 參照換成只含合成 `ANTHROPIC_BASE_URL` 的物件，不讀取其他環境內容。

| 指令／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse dc4cc0d`、`git log -7 --oneline`、`git log --format='%h %s' dc4cc0d..9472512` | SHAs 與派工一致；BASE 之後依序為 `d2ee35b`、`d6b34ff`、`9472512` |
| `git diff --stat dc4cc0d..9472512`、`git diff --name-only dc4cc0d..9472512`、`git diff --name-status dc4cc0d..9472512` | 只有下列 8 個新增檔；3003 insertions，沒有既有檔修改 |
| `git diff dc4cc0d..9472512`（以 subprocess 取得完整 bytes，配合逐檔閱讀） | 185547 bytes；SHA-256 `a3c4ff49cda5078e571d7f1fd7f7cd27e6fe3b8bf37a3a2ccd025bf4ef54fe28` |
| `git diff --check dc4cc0d..9472512` | exit 0，無輸出 |
| `git diff --name-only dc4cc0d..9472512 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` | 空；分析計畫檔也位於此明確範圍，未改 |
| 同一 diff 明列 `planner/__init__.py`、`guard.py`、`types.py`、`understand.py`、`profile.py`、`breaks.py`、`evaluate.py`、`replan.py` | 空；PLN-1～PLN-4 不變 |
| freeze record §1.2 的 16 個路徑：逐一 `git show BASE:<path>`／`git show HEAD:<path>`，比 bytes 並重算規則 T SHA-256；另比 `experiments/e1_lite/ANALYSIS_PLAN.md` | **16／16** blobs 相同且符合 record 的 hash；分析計畫相同。只讀取 Git blobs，沒有執行 experiments 腳本 |
| `git show --format=fuller --stat d6b34ff`、`git show --format= --unified=4 d6b34ff` | 只有新測試中的 6 行刪除；見 §7 |
| `python -m pytest -q` | exit 0；**9850 passed in 165.27s (0:02:45)** |
| `python -m pytest -q -rxX` | exit 0；**9850 passed in 152.58s (0:02:32)**；無 skip、xfail 或 xpass 摘要 |
| `rg -n 'pytest\.(mark\.)?(skip\|skipif\|xfail)\|unittest\.skip\|@.*\b(skip\|skipif\|xfail)\b' tests/` 的等義 regex 搜尋，加上獨立 AST call／decorator 檢查 | 無 pytest／unittest skip 或 xfail markers／calls。最初過寬的 AST 名稱掃描把測試 helper 的區域變數 `skip`（433、439、441 行）誤算成 marker，該自製 checker 的 assertion 失敗；改為識別 call／decorator 後結果為 `[]`。這不是產品或 pytest 失敗 |
| 明確 `src/moto_copilot/planner/` 的 AST 檢查 | 唯一 env use 是 `llm/transport.py:95` 的 `os.environ.get('ANTHROPIC_BASE_URL')`；新模組無 `open`、檔案寫入、`print`、logging、dotenv；唯一 SDK import 在 `transport.py:88` 的函式內 |
| `src/moto_copilot/`、`app/` 的 AST 掃描 `SpendAuthorization(...)` | 0 處自動建立；沒有產品入口建立它 |
| 只查 Git index metadata：`git ls-files -z -- <pattern>`，不讀檔案或列實體目錄 | `.env`、`*.key`、`*.gpx`、`*.fit`、`data/raw/*`、`data/private/*`、`data/bmw/*` 各為 **0**；沒有輸出受保護檔案的內容或檔名 |
| 完整 diff 的 credential prefix 檢查與人工閱讀 | 無 credential 值；合成 sentinels／測試資料有可追溯來源；不把 prefix 掃描當成一般性祕密偵測保證 |
| 獨立 endpoint、privacy、usage、例外與 chain probes | 詳見 §4、§5；其中兩條與契約不符，不能標 PASS |

唯讀文件擷取曾因 Python stdout 的 cp950 編碼發生 `UnicodeEncodeError`；已設定 UTF-8 後重讀相關條文。它不影響受審檔案或測試結果。

Diff 的 8 個檔案為：

```text
docs/governance/records/worklog/issue-37.md
src/moto_copilot/planner/llm/__init__.py
src/moto_copilot/planner/llm/budget.py
src/moto_copilot/planner/llm/privacy.py
src/moto_copilot/planner/llm/prompts.py
src/moto_copilot/planner/llm/steps.py
src/moto_copilot/planner/llm/transport.py
tests/test_planner_pln5.py
```

## 4. Acceptance criteria 與 follow-ups

| 要求 | 獨立判讀與 code／test evidence |
| --- | --- |
| AC(1)、LM-1、PD-5 | 符合。`transport.py:120` 的 request 恰好 `model`、`max_tokens`、`system`、`messages`、`output_config`；值為 `claude-sonnet-5-5`、4096、各步驟常數、單一 user JSON、effort medium。`test_ac1_lm1_messages_create_gets_exactly_the_five_arguments` 三步驟核對；無 thinking／tools／tool_choice／sampling／fallback params |
| AC(2)、LM-3 | 端點與參數符合。`transport.py:92`、109、161、181；fake factory 固定 `base_url=https://api.anthropic.com`、`max_retries=0`、`timeout=120.0`。不合格端點 factory 0；client endpoint 每次重查。只有 BASE_URL 的 env read，無 key／檔案讀取。建構例外的結果分類另見 R1-37-02 |
| AC(3)、LM-4 | 符合明列的運算與單一 ledger 範圍：無授權 TypeError；超過估計額度 factory 0；usage 含 cache 累計，下一次超限停止。`budget.py:62`、80、119、132、138；`transport.py:148`、178。獨立測得低於 worst 之 cap 不建立 client；cache usage 80 input／20 output，下一次 `budget`。**不能宣稱真實支出不可超額或同一授權跨 transport 不能繞過**：RS-37-01／02 待 DA，不以自行更換公式補規格 |
| AC(4)、LM-5 | `.create` 的 refusal／max_tokens／其他 stop、model mismatch、Exception 均依規格；`transport.py:186`、196，`test_ac4_*`。獨立三步驟 RuntimeError → `api_error`，無原文、無 retry。**SDK/client 建構階段未符合「任何 Exception → api_error」**，見 R1-37-02 |
| AC(5)、LM-2 | 符合。`steps.py:208`、237、296；first `{` 至 last `}`，duplicate keys、NaN／Infinity、非有限數、Schema mismatch、extra fields 失敗，無重試。`test_ac5_lm2_*` 有有效前後文、巢狀 duplicate keys、strict integer、額外／缺少欄位、三步驟輸出型別、一次呼叫等反例。lone surrogate 的額外拒絕不擴張功能 |
| AC(6)、LM-6、S22 | 字串／禁止鍵的明列規則符合。`privacy.py:42`、54、60、74、81；`steps.py:193` 在 transport 前完成 whitelist 與遞迴檢查。原測試與獨立 819 cases 均 factory／transport 0。數值欄位語義另 route RS-37-03；不宣稱全稱隱私保證 |
| AC(7)、LM-9、RP-7 | 符合。`steps.py:126`、145、168；UNDERSTAND 只有四個頂層欄位、六個 form 欄位及列出的 vocabulary／anchor 子欄位；REPLAN 使用 PLN-2 定義的候選／檢查點／安排欄位；EXPLAIN 只有列出的工具格式字串與名稱清單。`test_ac7_lm9_*` 比對鍵集合，REPLAN 由 PLN-4 產生，EXPLAIN 由合成 PlanResult 部件組成 |
| AC(8)、LM-10、E-7 | 符合提示內容要求，**效果 NOT VERIFIED**。`prompts.py:194`、210、236、254：繁體中文、角色與數字由工具計算、只使用輸入、不猜測、逐字引文、整分鐘、單一 JSON、完整 output Schema。EXPLAIN 的狀態及用語禁令完整；`test_ac8_*` 核對全文 Schema／關鍵詞／否定句 |
| AC(9)、LM-7、DD-PLN-4 | 新模組無 log／檔案寫入，AST 與閱讀一致。usage 只回傳 caller，未放進輸出型別或 PlanResult；`test_ac3_lm7_the_usage_is_only_given_to_the_caller` |
| AC(10)、LM-11、E-4 | 符合 mock-only。新測試 autouse fixture 阻擋 `socket.socket.connect` 與 `socket.create_connection`，有生效測試；SDK 為 fake module，其他 client 均 fake factory。測試中同名的 fake `Anthropic` 自測與固定參數測試不是真 SDK construction。沒有真實 API、網路或付費執行 |
| R-29-PLN5-1 | 符合。四個檢查函式與 `plan`／`guard` 同一 function object，沒有 regex 複本；獨立 identity assertions 亦成立 |
| R-33-PLN5-1、CL-PLN-8 | 符合。重用 `guard._without_hidden`；獨立以 Cf／Co／Cn／Mn／Mc／Me／Sm／Sc／Sk／So 各一 sentinel，第一 view 不命中、第二 view 全阻擋；沒有重寫類別清單或改 `guard.py` |
| CL-PLN-9 | 符合。NFKC 合成重音字母、其他 writing system 的檔名／磁碟代號是已接受限制；`privacy.py:26` 說明，`test_cl_pln_9_composed_accents_and_other_scripts_are_a_known_limit` 明示通過。不據此新增 blocking requirement |
| R-32-PLN5-1／2、CL-PLN-4(4) | 符合。`prompts.py:262` 至271 含原樣數字、HH:MM、ASCII、無符號／千分位、無新增序號／次數、名稱原樣／括號／標點／清單／不接單位規則。`steps.py:168` 保留 PLN-6 傳入的 road_names／refuel_names 順序與內容，也接受空清單；不自行篩選或重寫 |
| R-34-PLN5-1 | 符合。`prompts.py:215` 至220 明示 vocabulary 代號、turnaround 意義、無重複 via。語義驗證由 PLN-2 interpret 完成；測試已接到它，不把形狀驗證當成全部語義驗證 |
| R-34-PLN45-1 | 符合。`steps.py:42` 匯入 `planner/types.py`，三步驟均回傳既有型別；無第二份 Replan／Explain 類型 |
| R-36-PLN5-1 | 符合。`prompts.py:241` 至244：turnaround 本身 outbound，之後 return；整分鐘；to_duration_min 1..600，其他種類 null。Schema 同步，測試涵蓋 1、600、0、601、float、string 等 |
| #36 C-4／C-5／C-9／C-12 | 符合本 Ticket 分配：真正 PLN-4 → LlmPlanner → LM-6 → scripted transport；合格提案到達 PLN-4，失敗／畸形／例外為 no_valid_change，空 changes 為 not_materially_different；fake client factory 與 create 計數均已測。相關測試 `test_c9_pln4_*`、`test_c4_c5_pln4_*`、`test_ac5_c5_*` |
| R-34-PLN-1、CL-PLN-10／11、DD-PLN-2、E-9 | 符合。`planner/__init__.py` 未改。AST 與六個獨立 `python -I -c` 子行程的測試通過，匯入 llm 及各子模組不載入 anthropic／HTTP client；package 匯入不載入 llm。SDK 唯一 import 在 `_sdk_client` 函式內；確定性模組不反向匯入 llm |
| DD-CON-2、CL-PLN-14 | 一般 StepFailure、輸出／planner／transport repr 無原文；SDK／transport `.send` 例外被轉換且不保留訊息。但新公開介面的參數錯誤會保留 caller exception chain，**不符合**，見 R1-37-01 |
| 共通 E-1～E-9 | 兩輪 pytest 通過；worklog §7 有逐 AC／follow-up 對照與 S22、§11 有 E-1 完整輸出；E-3 合成來源可追溯；E-5 範圍成立；E-6 的全稱支出與例外結論依本 review 限定／修正；E-7 無冒稱；E-8 唯一實際產生的 ClarificationRequest 經 validate_plan_response，本 Ticket 沒有新組裝 PlanResult；E-9 成立 |

## 5. H-1、H-2、H-3 的最低核對與獨立 probes

### H-1：端點、支出、憑證與例外

獨立探測 **32** 種 BASE_URL：scheme、host case、userinfo、`:443`／`:0443`／空 port／0／越界／非數字 port、trailing dot、Unicode dot、Cyrillic look-alike、punycode、IPv6、百分比編碼、反斜線、前置空白、tab／換行、path／query／fragment 與空字串。結果：**20** 例 `not_configured` 且 factory 0；**12** 例通過，全部 factory arguments 仍是固定官方 URL／retries 0／timeout 120.0，fake create 各一次。沒有任何非 Anthropic host request。

通過者為：未設、空字串、官方 URL、大小寫變體、`https://evil.invalid@api.anthropic.com`、`:443`、`:0443`、空 port、`/../../evil.invalid`、`//evil.invalid`、`?host=evil.invalid`、`#@evil.invalid`。環境中的 userinfo／path 不被使用；不能把接受該環境字串寫成會請求其中的路徑或 userinfo。非官方 factory 回傳的 client endpoint 也會在 `.create` 前拒絕，既有測試涵蓋。

無自行讀取 key／其他 env／檔案；無自動 SpendAuthorization；無 retry loop。單 ledger 超額預估及 usage 累計的阻擋成立。相同 authorization 建兩個 transport 的獨立 probe 則各成功一次，合計估計支出超過 cap，對應 C-2 的未決累計語義，見 RS-37-02。真實費用及 C-1 的 token 上限不是本 mock audit 已驗證事實。

SDK `.create` 的例外不回顯；SDK construction 的分類與公開錯誤的 caller chain 有 R1-37-01／02。所有 probes 都是合成訊息，**沒有發現或主張任何真實憑證／私有資料已外洩**。

### H-2：每份輸入送出前阻擋

獨立列舉 LM-9 builders 產生的每個 string leaf：UNDERSTAND **23**、REPLAN **27**、EXPLAIN **13**，包含 free_text、form 字串、vocabulary 的代號／名稱／alias／entry、start_anchor、工具結果代號與標籤、檢查點、道路／加油站名稱、候選與規則文字。

逐欄植入 **13** 個自製 sentinels，合計 **819** cases；每例分別走 scripted transport 與 fake-client AnthropicTransport，均為 `StepFailure(step, privacy_block)`，transport.sent／factory.calls／create.calls 皆 0。植入發生在記憶體中的 builder 回傳 payload，沒有修改來源檔；enum 欄位植入不合法值時也可能先由 whitelist Schema 阻擋，另對全部 payload 直接斷言 LM-6 命中，避免把 schema 拒絕誤算成 pattern 證據。

Sentinels 涵蓋合成座標 `-12.3456, 56.7890`、`audit-ride.gpx`、`prefix /audit/ride`、`prefix C:\audit\ride`、零寬與 ★ 插入的座標／副檔名／磁碟代號、5 位以上小數、combining mark、Co／Cn 插入路徑。另對 **14** 個 forbidden keys 與其插入零寬的變體作巢狀直接檢查，**28／28** 阻擋。

另取 10 個 category sentinels（U+200B、U+E000、U+0378、U+0301、U+0903、U+20DD、`+`、`$`、`^`、`★`）插在 `-12.34…56, 56.7890` 中，第一 view 均不命中，去除指定類別的第二 view 均命中。四個 pattern 函式與 `_without_hidden` 的 **5／5** identity assertions 成立。提示常數也通過 LM-6；沒有外送幾何或原始軌跡。

未宣稱涵蓋所有可能輸入。CL-PLN-9、以名稱透露的位置等已知限制保留；數值型 start_fuel_pct 的不確定語義見 RS-37-03。

### H-3：陳述與提示

逐讀新模組、提示、測試與 worklog：mock／scripted 結果未寫成真實 Planner 表現、AB-1／AB-9 實際執行、E1 Lite 或 E2 結果；相關效果明示 NOT RUN／NOT VERIFIED。提示中的 P90／百分位、警特報、Google Maps 僅出現在契約要求的否定規則。沒有「檔案只留在使用者電腦」、折返 heuristic 已驗證等主張。LM-6 只做樣式檢查的限制有明文。

worklog D-7「沒有例外鏈」的主張被獨立反例推翻，須隨 R1-37-01 更正；不能引用其 self-verification 作為 closure。Executor mutation results 是 self-verification，未由本 Reviewer重做，不算正式實驗結果或獨立 audit evidence。

## 6. Findings

### R1-37-01 — Medium，blocking：新介面的參數錯誤保留 caller 的敏感 exception chain

**契約依據：** DD-CON-2 的不回顯原則、本次派工明列的「model output、inputs、exception messages 不得出現在 args／chains」；`steps.py:29` 與 worklog §5 D-7 也明確承諾固定錯誤訊息且無 chain。這不是要求把程式錯誤改成成功或 Outcome。

**證據：** `steps.py:354`、359、364 直接 raise TypeError；builders 的131、148、173 行與 parse_reply 的258 行同樣；`transport.py:150`、177、`budget.py:84`、`privacy.py:70` 亦無離開公開介面前的清鏈。`tests/test_planner_pln5.py:1178` 與1406 的檢查都在沒有 caller exception 的情況下執行，因而未捕捉問題。

獨立 probe 的七個操作（錯型別 planner.explain、explain_payload、parse_reply step、transport authorization、send 參數、authorization cap、privacy text）各在 `except RuntimeError('AUDIT-SYNTHETIC-CALLER-CONTEXT')` 中呼叫。七例均：

```text
args_echo=False
context_echo=True
cause=None
CHAIN_FORMATTED_TRACEBACK_CONTAINS_CALLER_SENTINEL=True
```

最小重現（沒有網路／client）：

```python
from moto_copilot.planner.llm.steps import LlmPlanner

class FakeTransport:
    def send(self, system, user_text):
        raise AssertionError("must not be called")

try:
    raise RuntimeError("AUDIT-SYNTHETIC-CALLER-CONTEXT")
except RuntimeError:
    try:
        LlmPlanner(FakeTransport()).explain(None)
    except TypeError as exc:
        assert exc.__context__ is not None  # contains the caller's message
```

**影響：** 即使新的 TypeError.args 固定，正常 formatted traceback 仍會顯示原始 caller exception。這是公開錯誤邊界的可重現資訊回顯風險；目前未宣稱曾外送或寫入真實敏感資料。一般 SDK 失敗回傳 StepFailure 的路徑沒有此問題。

**Required fix／owner：#37 Executor。** 對本 Ticket 新增的公開錯誤出口清除 `__context__`／`__cause__`；維持原 TypeError／ValueError 等程式錯誤語義，不將它們轉成 `privacy_block`、成功或 Outcome。僅 `raise ... from None` 不能滿足直接檢查 `__context__` 的要求。補上在 caller 正處理敏感例外時的回歸測試，檢查 args、repr、cause、context 及 formatted traceback；更正 worklog D-7／C-5 的無鏈證據。修正只限本 Ticket 授權路徑。

### R1-37-02 — Medium，blocking：SDK/client 建構例外未依 LM-5 回報 api_error

**契約依據：** SPEC-PLN LM-5（`derivation-spec-pln.md:188`）明寫「SDK 或 client 拋出的任何 Exception → api_error，不保存訊息與 chain」。LM-3 的非官方端點須為 not_configured，不構成把任意 SDK/client exception 也改成該原因的授權。

**證據：** `transport.py:166` 呼叫 factory；167–170 行把任意 Exception 丟棄並回傳 None，`send` 在184–185 行回傳 `not_configured`。`test_ac2_lm3_a_factory_that_raises_is_not_configured_and_keeps_nothing`（`tests/test_planner_pln5.py:382`）固定了這個與 LM-5 不同的結果。

獨立以假的 `anthropic` module 替代 SDK，讓其 `Anthropic(**options)` 拋出合成 RuntimeError，再經真正預設 `_sdk_client` 與 `LlmPlanner.explain`：

```text
SDK_CONSTRUCTION_EXCEPTION result=StepFailure(step='explain', reason='not_configured')
factory_calls=1 usage_calls=0
```

fake SDK 接到的三個建構參數正確，沒有真 client、沒有 create 或網路；訊息沒有回顯，但 reason 不符。這條缺口不因正常 `.create` Exception 的 api_error 測試通過而消失。

**Required fix／owner：#37 Executor。** 區分端點不被允許／client endpoint 不合格與 SDK/client 建構拋出的 Exception；後者依 LM-5 回傳 `api_error`，不留訊息／chain、不 retry、不產生已送出或已計費的 usage 紀錄。修正相應新測試，涵蓋 injected factory 及 fake SDK 的建構例外，維持非官方端點 factory 0／not_configured 的行為。若主張建構階段應有 LM-5 例外，須交 DA 釐清契約，不能以現有測試的相反 assertion 取代契約。

本次沒有另列 non-blocking implementation finding；以下 routing signals 不是 findings，也不是 Reviewer 的設計決定。

## 7. d6b34ff 的刪測試評估

**移除合理，現存 evidence 足夠。** 該測試用 `git diff --quiet 30ea774 -- planner/guard.py planner/__init__.py` 把單張 Ticket 的歷史範圍限制放進永久測試。後續若有合法變更，它會持續失敗；該工作又可能受不得改既有測試約束。刪除只有 6 行，沒有放寬功能性的 LM-6／E-9 檢查。

「#37 沒有改 guard.py」適合用本次 BASE..HEAD diff 證明；本 Reviewer 已自行查驗，兩個檔與全部 PLN-1～PLN-4 模組均不在變更清單。共享函式 identity／無複本測試與既有 PLN-1／PLN-2 E-9 仍通過。不要求恢復歷史 commit pin。

## 8. Executor concerns C-1～C-12 與 DA routing

| Concern | 獨立評估、disposition 與 owner |
| --- | --- |
| C-1：字元數作 input-token 上限 | 實作逐字遵守 LM-4 的公式，**不是 implementation blocking finding**；「真最壞上限」與公式的保證落差屬 **RS-37-01，DA**。不能因 mock 測試通過就證明中文 token 數不超過字元數；在 W-PLN-LIVE 前處理 |
| C-2：每 transport 累計 | LM-4 沒有寫定累計 lifetime／scope；**RS-37-02，DA**。獨立 probe 已證明同一 authorization 的兩個 transport 各送一次、合計超過 cap；不把它寫成單一 ledger 的計算錯誤，也不把「一授權只建一個 transport」默認成已接受的入口契約 |
| C-3：費用讀不到採 worst estimate | 已嘗試但 usage 不可讀時仍入帳，符合 fail-closed 方向與 LM-4 的已知估算方式；不重試，保留。owner DA／SIA 知悉；「不會少算真實費用」仍受 C-1 限制，不能全稱保證 |
| C-4：空 BASE_URL、443、大小寫、path | 在 LM-3 明列 scheme／host／port 範圍內；client 固定 URL，獨立 adversarial probes 支持。保留，owner SIA；不要求額外拒絕不會被採用的 path／userinfo |
| C-5：錯型別請求 TypeError | 程式錯誤維持 TypeError 在契約內；**無 chain 的主張不成立，R1-37-01 必修**。owner #37 Executor；PLN-6 只傳既有型別是接線責任，不能取代錯誤出口證據 |
| C-6：拒絕 lone surrogate | 屬畸形輸出的 fail-closed 處理，沒有擴張 Must、沒有改變有效 Schema 輸出的語義。保留，owner SIA；不需 DA 新裁決 |
| C-7：僅檢查字串 | LM-6 明列檢查字串，LM-9 又允許 numeric fuel；S22 的「沒有座標樣式的數值」是否涵蓋數值精度未寫定，**RS-37-03，DA**。獨立 probe 的 numeric start_fuel_pct=12.345678 確實送達 fake transport；沒有自行新增四捨五入或拒絕規則 |
| C-8：提示效果、凍結 | 真實效果明列排除，提示內容要求已核對。W-PLN-LIVE／RB-4 保留 acceptor；G-E2／TI-PLN-E2-1 由 DA derive。不是本 Ticket 的提示正確率 gate |
| C-9：沒有 free_text 的目標 GPX 接線 | PLN-5 接受空字串的 UnderstandInput，未猜測是否需要呼叫。沒有描述時何時略過／如何建 request 屬 PLN-6；owner PLN-6 Executor。保留，不在本 Ticket 補入口決策 |
| C-10：thinking blocks 與 SDK 行為 | LM-1 的預設 thinking／effort medium 已遵守；略過 thinking、接合 text 有 fake tests；真實 SDK/API 行為 NOT RUN。owner acceptor（W-PLN-LIVE）及後續 Executor；不引用為 live evidence |
| C-11：三個等價 mutations | 未重做 mutation；依程式核對，NaN 仍受其他 schema/type 限制、str subclass 仍遭檢查、authorization subclass 仍受 ledger exact type 限制。未見需因此新增 gate 的缺口。owner SIA 知悉；原 mutation 數字只保留為 Executor self-verification claim |
| C-12：PLN-6 整合 | PLN-6 的 AS-4 名稱清單、RN-3 次數及全部外送的最終整合仍待其 Ticket／SIA。本 Ticket 的兩種 transport、PLN-4 replan 接線與 LM-9 builder 證據足夠；owner PLN-6 Executor／SIA，不宣稱已完成它們 |

### RS-37-01 — required authority = Design Authority

**精確問題：** LM-4 明定的 `len(system)+len(user_text)` 是否只是一個接受其可能低估的估算公式，或必須提供對允許輸入的實際 input tokens 的保守上界？若要求上界，請 DA 指定可在不呼叫付費 API 下執行的計量／預留規則，以及未知 usage 的記帳依據；並說明與 RB-4 cap 的語義如何一致。本 Reviewer 不選擇 UTF-8 bytes、tokenizer 或另一個係數。

### RS-37-02 — required authority = Design Authority

**精確問題：** `SpendAuthorization.cap_usd` 約束的是一個 transport、一份 authorization 物件、一個 reference 所代表的授權，還是跨規劃／入口／重建的總支出？相同 authorization 用在兩個 transport 或重建 transport 時，累計是否必須共用／保留？若 v1 以一授權一 transport 作前提，應由哪個未來入口檢查／維持，且它涵蓋什麼 lifetime？目前契約不足以要求 #37 自創全域 ledger。

### RS-37-03 — required authority = Design Authority

**精確問題：** LM-6 的「任何字串」及 S22「沒有座標樣式的數值」，對 LM-9 合法 numeric 欄位（尤其 start_fuel_pct）是否要求精度／文字投影檢查？若需要，請指明哪些欄位、合法數值範圍與處置方式；若不需要，請明示此為樣式邊界。Reviewer 不將任意合法小數自動視為私有座標，也不自行取整。

上述三項由 Orchestrator route 至 DA；它們不作為 implementation blocking finding，但若影響完成，orch-default P6 仍須有有效 decision record。改變支出授權或 boundary 時由 DA 依 OC-1／RB-4 再判斷是否需 acceptor。

## 9. NOT VERIFIED／NOT RUN

| ID | 項目、原因與 required authority |
| --- | --- |
| NV-37-R1-BIND | Executor 全程 binding、本次 Codex 精確 model／effort／sandbox／fresh dispatch 的 runtime 核對、record 原樣轉錄與 hash。subject 只有 run 事件85，尚未包含此次 R1 dispatch 事件；worklog 自述不替代 dispatcher 核對。**Orchestrator／dispatcher** 依 Bindings §3.3、§3.6 寫入本 run 的 #37 R1 事件後方可作正式 gate 依據；Reviewer 未存取外部路徑 |
| NV-37-R1-PRIVATE | 真實 GPX、住家位置、私有騎乘資料與真實輸入分布的 LM-6 效果：**NOT VERIFIED，acceptor（RB-7）**。沒有讀取、列出或搜尋實體 data 路徑／GPX／holdout；Git index pattern 計數不代表讀過私有資料 |
| NR-37-R1-LIVE | 真實 API、真 SDK construction、三步驟模型行為、拒答率、token 數、實際費用／帳單、提示效果：**NOT RUN／BLOCKED，acceptor（W-PLN-LIVE、RB-3／4）**。fake usage 只證明記帳程式處理該輸入，不是實際支出 |
| NR-37-R1-EXP | E1 Lite、E2、AB-1／AB-9 的實際執行、保留行程分析：**NOT RUN，acceptor**。沒有執行任何 experiments 腳本；FM-6 不變不等於正式實驗結果 PASS |
| NV-37-R1-INTEGRATION | PLN-6、G-APP、G-SRC、G-KB／RREQ 與 SPEC-PLN 全部整合、RN-3 的最終入口上限：未完成／超出本 Ticket。required authority 為相應 Executor、SIA reviewer、DA；不在本 record 驗收或自行建立產品入口 |
| NV-37-R1-MUT | 沒有重跑 Executor 的43項 mutation；原暫存腳本不在本 worktree，不取得它。self-verification 不是 gate，本判斷依原始碼、完整測試及本次獨立 probes |
| NV-37-R1-REMOTE | GitHub Issue #37 的遠端現況與內容重新取回：未查證，**Orchestrator**；以派工原文及其已提供 hash 作契約輸入，未呼叫 GitHub 或任何網路服務 |
| NV-37-R1-UNIVERSAL | 不宣稱全部可能字串、端點、例外、並行／跨 lifetime 支出均被窮舉。明確測過的範圍見上文；C-1／C-2／C-7 依 RS-37-01～03 交 DA |

只新增本 audit record；未 stage、commit、push、開 PR、修改實作／測試／契約／其他 records。兩輪 pytest 都通過，但 R1-37-01、R1-37-02 尚待 targeted correction 與 R2 closure review。

Verdict: BLOCKING
