# Issue #37 — SPEC-PLN PLN-5：R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37a`）→ SPEC-PLN v1（`derivation-spec-pln.md` §3、§4、§6.0、§6.5、§7、§8、§13；共享 Run 4 boundary §4.10、§5、§9.2、§12）→ Issue #37；適用派工附的 follow-ups 與 `decision-20261121-issue37-qda.md` 全文，尤其 §8 CL-PLN-22 |
| Subject | 本 dedicated worktree，detached HEAD；BASE `94725127aed3d0e9904231123d02a76922f1c651`；HEAD `39f01cbec20d319eb69e0294023fdb77a9e24804` |
| Audit kind | **Ticket independent audit，R2 closure review，cycle 1；不是 R1 重審，也不是 Spec Integration Audit**。起始 R1：`audit/issue-37-c1-r1.md` |
| Role | `primary_reviewer`，Codex，依 Bindings m3 §3.3 O-6 與本次 fresh independent dispatch |
| 日期 | 2026-11-21 |
| 結論範圍 | R1-37-02 RESOLVED；R1-37-01 部分修正但仍 blocking；新增 R2-37-01（Medium，blocking）：共用 ledger 未涵蓋尚未完成的呼叫，兩個 transport 並行可超過 cap。沒有宣告 Ticket completion、phase acceptance、release 或真實 API 驗證 |

## 1. Independence 與實際 model evidence

| Governance §2.3 property | 本次滿足方式／證據邊界 |
| --- | --- |
| Independent context | 本次為 fresh Codex thread，沒有繼承 Executor 或前次 Reviewer 的對話／推理。首先從磁碟完整重讀 R1，再完整讀 DA record（含 §8），把 worklog 的 closure 主張當成待驗證輸入；自行判讀 diff、程式與測試，執行兩輪全套 pytest 及下列 probes |
| Verifiable binding | 使用 Bindings §3.3 宣告的 dedicated worktree／fresh Codex／self-written record 機制。當次 runtime binding、全部 turn、record 原樣轉錄與 SHA-256 的核對由 dispatcher 記入 `run/run-20261120-oc1-run4.md` 的 **「派 #37 R2（fresh，cycle 1）」事件**。**本 HEAD 尚無該事件**：run record 最後是事件 90，仍寫 correction「進行中」。不能虛構事件編號、thread ID 或 runtime 核對結果；見 NV-R2-37-BIND。dispatcher 補齊前，本檔不單獨證明 formal binding gate 已成立 |
| Autonomous access | 自行取得本 worktree 的原始檔、Git history／blobs、完整 diff 與測試；不限於 Executor 挑選的 assertions。沒有讀取 worktree 外的路徑、私有資料或憑證，也沒有使用網路 |
| Self-written record | 本 Reviewer 自行撰寫本檔與 findings／verdict，沒有派 subagent，沒有讓 Executor 代寫、篩選或改寫；唯一新增交付檔案就是本檔。dispatcher 應依 Bindings §3.3 核對狀態及原樣轉錄雜湊 |

| Assignment | 可見的實際 model evidence |
| --- | --- |
| Executor | run record 事件 85、86：`gov-executor`，agentId `a82b61a5cf5253ec0`，實測集合只有 (`claude-opus-5-5`, `high`)，166 則，dispatcher 核對符合。事件 88、90 為同一 Executor 續派；correction 的 237／276 則是 worklog §15.1／§16.1 自我觀測，尚不能代替 dispatcher 的完整核對 |
| Primary | 本次為 **Codex**。Bindings qualification／既有 dispatch 使用 `gpt-6.1-sol`／`high`；它們不證明本次 runtime 的精確 model／effort。本次證據須由上述 #37 R2 dispatch 事件承載，Reviewer 不讀取外部 rollout 或設定 |

**no model diversity claim**。Context independence 與 model assurance 分別陳述，不由角色名稱推論 model diversity。

## 2. 審查範圍與契約讀取

已讀 root `CLAUDE.md`、Bindings m3 適用條文與 qualification 記載、`.claude/agents/gov-primary-reviewer.md`；有效治理 v2.2 §2.3、§3.8、§4.1–§4.7，impl-default v2 §6／§7，orch-default v2.2 §6／§7。依明確派工，最後一行使用 `Verdict:`。本次種類依主要任務為 R2 closure review；不把輸出模板括號中的「R1」用來重新開一輪 full audit。

契約核對包括 OC-1 的 scope、AB、授權／接受紀錄，SPEC-PLN 的 LM-1～LM-11、共通規則、PLN-5 表、共享 boundary／tracked items、CL-PLN-19～22；DD-CON-2／E-7、SPEC-VAL 的隔離／boundary；PD-5、高風險類別 §5、E1 freeze preparation §1.2，以及 #29、#33、#34、#36 decision records 的相關共用判斷式、兩種看法、已知限制、型別與匯入限制。另查 `DESIGN.md` §9.1／§9.2、SPEC-001 的隱私／S22 與相關形狀、SPEC-RESOLUTION-001 §2.6。Issue #37 使用派工附原文及其 hash，沒有查 GitHub。

本次核對原 findings、R-37-1～8、修正引入／暴露的缺口及 R1 已接受行為的回歸；沒有重開 PLN-1～PLN-4、CON／VAL 的既有結案裁決，沒有驗收 PLN-6 或整份 Spec 的整合。

## 3. 實際執行的命令與結果

所有命令均在本 worktree 執行，Python 均以 PATH 的 **`python`** 呼叫；沒有指定另一個 Python 或變更 `PYTEST_DEBUG_TEMPROOT`。獨立 probes 以 PowerShell here-string 傳給 `python -`，沒有建立腳本檔。probes 先把 `socket.socket.connect`／`socket.create_connection` 換成拋錯函式；SDK 為假的 module，全部 client 為 fake factory；transport 的 `os` 換成只含合成 `ANTHROPIC_BASE_URL` 的物件，不取用其他環境內容。測試 helper 只用來建立合成輸入與 fake SDK；斷言及額外 probes 由本 Reviewer 撰寫。

| 命令／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse 9472512`、`git log --oneline 9472512..HEAD` | SHAs 與派工一致；correction 為 `dd5f1fa`、`86fad88`，worklog 為 `c8741cb`、`39f01cb`；其餘指定 commits 為 record-only |
| `git diff --stat 9472512..HEAD`、`git diff --name-only 9472512..HEAD` | 11 檔，1466 insertions／78 deletions；其中 5 個 governance records，另外是下列 6 個 code／test 檔 |
| `git diff 9472512..HEAD -- src`、`git diff 9472512..HEAD -- tests`，並取得 `git diff 9472512..HEAD -- src tests` | 57728 bytes；code／test delta 只有下列 6 檔，562 insertions／76 deletions |
| `git diff 9472512..39f01cb`（subprocess 取得完整 bytes，配合逐檔／分段閱讀） | 170652 bytes；SHA-256 `6b87cc50553bc0bf22b7216fd3c1c3103ae00f0bdfb2c40c8f7d5776b49bd1f8` |
| `git diff --check 9472512..HEAD` | exit 0，無輸出 |
| `git diff --name-only 9472512..HEAD -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments`，加明列 PLN-1～PLN-4 檔案的同類檢查 | 空；沒有修改 FM-6、任何 experiments 檔、`planner/__init__.py`、`guard.py` 或其他 PLN-1～PLN-4 模組 |
| `git diff-tree --no-commit-id --name-only -r <commit>`，逐一檢查指定的 9 個 commits | Executor 的兩個 code commits 只動 `planner/llm/` 與 `tests/test_planner_pln5.py`；兩個 worklog commits 只動 worklog；`1ebbc46`、`be05168`、`e3b6a90`、`1481ae8`、`98c7e84` 只動 records。不能把其他角色的 record-only delta 誤算成 Executor 越界 |
| FM-6：對 freeze preparation §1.2 的 16 檔逐一 `git show 9472512:<path>`／`git show HEAD:<path>`，比較 bytes 及規則 T SHA-256；另比分析計畫 | **16／16 相同且符合參考 hash**；`experiments/e1_lite/ANALYSIS_PLAN.md` 相同。沒有執行任何 experiments 程式 |
| `python -m pytest -q` | exit 0；**9910 passed in 165.63s (0:02:45)** |
| `python -m pytest -q -rxX` | exit 0；**9910 passed in 154.56s (0:02:34)**；沒有 skip、xfail 或 xpass 摘要 |
| `rg -n 'pytest\.(mark\.)?(skip\|skipif\|xfail)\|unittest\.skip\|@.*\b(skip\|skipif\|xfail)\b' tests/` 的等義 regex 搜尋，加 AST call 與 decorator 檢查 | rg 無命中（exit 1）；兩項 AST 結果均 `[]`，沒有 skip／xfail markers |
| `python -`：明確遍歷 `src/moto_copilot/planner/llm/` 的 AST | 唯一 env read：`transport.py:103`，`os.environ.get('ANTHROPIC_BASE_URL')`；沒有 open／print／logging／dotenv／檔案寫入呼叫。SDK import 仍只在 `_sdk_client` 內 |
| `python -`：明確遍歷 `src/moto_copilot/`、`app/` 的 AST | `SpendAuthorization(...)` 呼叫 **0**；沒有新增自動授權的產品入口 |
| `python -`：BASE／HEAD 的 privacy AST 比對 | `_views`、`_view_problem`、`_key_problem`、`_problem`、`outgoing_problem` **5／5 完全相同**；逐欄語義未改 |
| `python -`：BASE／中間版／HEAD 測試 AST 比對及 diff 人工核對 | 所有保留同名的既有 test function AST 都相同；改名／取代的集合恰如 §5，沒有額外刪測試 |
| `git status --short`（寫入本檔前） | 空；未修改受審檔案 |
| `python -`：例外、SDK、32 種端點、額度、序列化、819 組 LM-6 probes | 詳見 §4、§6；存在可重現 blocking 反例，不能以全套 pytest 通過取代 closure |

code／test delta 的完整清單：

```text
src/moto_copilot/planner/llm/__init__.py
src/moto_copilot/planner/llm/budget.py
src/moto_copilot/planner/llm/privacy.py
src/moto_copilot/planner/llm/steps.py
src/moto_copilot/planner/llm/transport.py
tests/test_planner_pln5.py
```

檢查工具本身的失敗另行區分：第一次文件輸出使用預設編碼而出現亂碼，已用 UTF-8 完整重讀 R1／DA；第一次自製費用 probe 把等價浮點式以不同運算順序作嚴格 `>=` 比較，因末位差異失敗，尚未執行後續案例。改為與契約相同的除法／乘法順序後完整重跑成功。這兩項不是 pytest 或產品失敗，也不作 blocking evidence。

## 4. Closure、R-37-1～8 與高風險核對

| 項目 | 本次獨立結果 |
| --- | --- |
| R1-37-01 | **部分修正，仍 UNRESOLVED／blocking**。原 R1 七個 probes 全部無 cause／context、args／repr／formatted traceback 無 sentinel；`PUBLIC_ERRORS` 的 21 例也全過。但未涵蓋的公開錯誤仍回顯 caller chain，見 §6.1 |
| R1-37-02 | **RESOLVED**。以假的 `anthropic` module 經真正預設 `_sdk_client` 讓建構拋錯：`StepFailure('explain','api_error')`，factory **1** 次，三個建構參數正確，usage 全零、無 retry／create；原文不在結果／repr。全套測試另涵蓋 injected factory 的三步驟與 SDK import failure。LM-3 非官方環境端點 factory 0／`not_configured`；建構後 client 端點不合格仍 `not_configured` |
| R-37-1／CL-PLN-19 | 公式與停止狀態符合。獨立中文 probe：system 與 JSON 合計 **914 UTF-8 bytes**，另加 **256** input reserve、**4096** output tokens，估計 **0.0433 USD**。synthetic usage 的費用 **20 USD** 大於事前估計時照實累加，`stopped=True`；以同授權新建 transport 仍 `budget`、factory 0。文中價格日期、估計非帳單、上界與保留量 NOT VERIFIED 均保留 |
| R-37-2／CL-PLN-20 | **identity 共用及序列行為成立，但 cap invariant 不完整**。同一授權的第二與重建第三個 transport 在超額前拒絕、factory 0、usage 相同；兩份值相等但 identity 不同的授權各自獨立。並行尚未完成的呼叫沒有預留／互斥，見 R2-37-01 |
| R-37-3／CL-PLN-21，依 CL-PLN-22 更正 | `start_fuel_pct=12.345678` → `privacy_block`、transport 0；`50`、`50.5`、`12.3456` 送出且原值不變，沒有取整。阻擋發生於序列化後的樣式檢查，逐欄 checker 本身不擋 numeric fuel |
| R-37-4 | 要求的中文、序列共用／獨立授權、overrun 停止、fuel 與 regression cases 已實作且通過；這些有限案例不證明「全部公開錯誤」或「同授權所有送出」的全稱主張 |
| R-37-5 | Executor delta 的範圍成立；沒有 FM-6／其他既有測試／產品入口變更；本次及受審測試均 mock-only，沒有真 SDK client／API／網路請求 |
| R-37-6 | worklog §15.8 的 C-1、C-2、C-7 已引用 DA record；需隨 §6 findings 更正「全部公開錯誤出口」與 cap 全稱 closure 主張 |
| R-37-7 | `steps.py:208` 在序列化後呼叫 `serialized_problem`；`privacy.py:70`／82 的數值檢查只用 `has_coordinate_pair`、`has_high_precision_decimal`，共用兩種看法。獨立 9 例確認數值／第二 view 命中，`.gpx`、路徑、JSON 跳脫本身不命中；沒有把完整 `text_problem` 套回 JSON。逐欄 AST 不變 |
| R-37-8 | 引號、換行、空白後換行與一般反斜線的 4 個獨立行程文字原樣送出；全套測試覆蓋規定的 7 例。字串欄位的 `ride.gpx`、`/home/x`、座標、第二 view 變體仍阻擋，兩種 transport 均 0 次送出；fuel 精度仍擋。測試反轉及取代符合 §8 的指定 |

**H-1。** 32 種 adversarial endpoint probe：未設、空字串、官方 URL、大小寫、userinfo、443／0443／空 port、path／query／fragment 的 **12** 例接受；每例 factory 實際參數仍固定 `https://api.anthropic.com`、`max_retries=0`、`timeout=120.0`，create 一次且只有 LM-1 五個鍵。其他 scheme／host／port／尾點／Unicode dot／Cyrillic look-alike／punycode／IPv6／百分比編碼／反斜線／空白或控制字元／缺 scheme 的 **20** 例拒絕，factory 0。已建 client 的 host 改變及下一次環境端點改變皆在再次 create 前拒絕。無非官方 host request、retry、新增 env／檔案讀取或自動授權入口。**額度 invariant 則有 §6.2 反例**。diff 未見憑證值；沒有為本 review 讀取任何憑證或受保護資料。

**H-2。** 獨立列舉 builders 的每個 string leaf（UNDERSTAND **23**、REPLAN **27**、EXPLAIN **13**），逐一植入 13 個合成 sentinels，共 **819** 組。涵蓋座標、5 位小數、`.gpx`、POSIX／Windows 路徑、零寬／combining／Co／Cn／symbol 插入。每組先直接確認 `outgoing_problem=True`，再分別經 ScriptedTransport 與 fake-client AnthropicTransport：均 `privacy_block`，transport／factory／create 0。另有 **28** 個 forbidden-key 變體、**10** 個第二 view 才命中的 category probes 全過；共用四個判斷式及 `_without_hidden` identity **5／5** 成立。沒有因 CL-PLN-22 放寬既有逐欄防線；保留 §7 的已知限制，不宣稱涵蓋所有私人位置。

**H-3。** `prompts.py` 未改；LM-10、E-7 與相關固定用語測試維持通過。新增模組說明及 worklog 有把 mock／scripted、token／費用估計、真實提示效果分開，未把它們寫成 AB-1／AB-9 或 E1 Lite／E2 的實際結果。例外與額度的全稱主張已被本次反例限定，必須更正，不能當作 closure 證據。

## 5. 改動既有 assertions 的核對

| worklog 條目 | diff／AST 核對與依據 |
| --- | --- |
| §15.5 factory 例外測試 | 原 `test_ac2_lm3_a_factory_that_raises_is_not_configured_and_keeps_nothing` 改名、擴成三步驟，reason 反轉為 `api_error`，增加一次 factory／零 usage 斷言；符合 R1-37-02、DA §2.4 |
| §15.5 SDK import failure 測試 | 改名及 reason 反轉為 `api_error`，增加零 usage；符合 R1-37-02、LM-5 |
| §15.5 最壞公式測試 | 字元數 50 改為 UTF-8 bytes 60＋30＋256，另驗證 reserve 256；符合 R-37-1、CL-PLN-19 |
| §15.5 import allowlists | 四個子模組增加同一 `_no_chain`，package 增 `functools`；是 R1-37-01 helper 的依賴，沒有放寬 SDK／HTTP／隔離規則 |
| §16.4 serialized checker spy | 中間版 `test_r37_3_the_serialized_text_check_is_text_problem_on_the_json_text` 改名為 `test_r37_7_the_serialized_text_check_is_serialized_problem_on_the_json_text`；spy 改指向新 checker，改為斷言 steps 不再含 `text_problem`；符合 R-37-7、CL-PLN-22 |
| §16.4 JSON 跳脫誤擋案例 | 只有中間版 `test_r37_3_known_side_effect_a_json_escape_after_white_space_is_refused` 被移除／取代；含引號與空白後換行的原案例在新 7 例內反轉為正常送出，原無空白引號案例也保留；這正是 DA §8、R-37-8 明確反轉的行為 |
| §16.4 PUBLIC_ERRORS | 新增 `serialized_problem`；原 20 例均保留，現為 21；符合新公開函式的 R1-37-01 regression，但清單不完整，見 §6.1 |

BASE..HEAD 只有前三個原 test function 名稱消失，均有對應改名；所有同名原 test function 的 AST 都未變。`dd5f1fa`..HEAD 只有上表兩個中間版名稱消失，分別改名／依 DA 取代，其餘同名測試 AST 未變。沒有其他既有測試或 assertions 被刪除來隱藏失敗。

## 6. Blocking findings

### 6.1 R1-37-01 — Medium，blocking，UNRESOLVED：仍有未清鏈的公開錯誤出口

**依據。** 原 R1-37-01 要求本 Ticket 新增的公開錯誤出口不保留 caller 的 `__context__`／`__cause__`，並核對 args／repr／formatted traceback；本次派工明確再次要求「every public exit」。DD-CON-2 不回顯值；worklog §15.2 又宣稱已包住「全部公開錯誤出口」。這是原 finding 的 closure 缺口，不是第二次 full audit 擴張。

**證據。** `budget.py:101` 的 `SpendAuthorization` 只在 `__post_init__`（110）包 `_no_chain`，dataclass 生成的 `__init__` 參數綁定錯誤發生在它之前。`transport.py:83` 的 `TransportFailure` 同樣只有 post-init 被包。`privacy.py:123` 的 `outgoing_problem` 也沒有外層清鏈：函式內的 try 不會捕捉進入函式前的 arity error。

獨立 `python -` 在 caller 正處理 `RuntimeError('AUDIT-SYNTHETIC-CALLER-CONTEXT')` 時呼叫：

| 操作 | args／repr 含 sentinel | context | cause | formatted traceback 含 sentinel |
| --- | --- | --- | --- | --- |
| `SpendAuthorization(1)` | 否 | caller RuntimeError | None | **是** |
| `TransportFailure()` | 否 | caller RuntimeError | None | **是** |
| `UsageTotals()` | 否 | caller RuntimeError | None | **是** |
| `ledger_for(auth).allows()` | 否 | caller RuntimeError | None | **是** |
| `outgoing_problem()` | 否 | caller RuntimeError | None | **是** |
| `SpendAuthorization(1, 'synthetic', **{sentinel: 1})` | **是**（Python 回顯未知 keyword） | caller RuntimeError | None | **是** |

最小重現，沒有 SDK／網路：

```python
import traceback
from moto_copilot.planner.llm.budget import SpendAuthorization

try:
    raise RuntimeError("AUDIT-SYNTHETIC-CALLER-CONTEXT")
except RuntimeError:
    try:
        SpendAuthorization(1)
    except TypeError as error:
        assert error.__context__ is not None
        assert "AUDIT-SYNTHETIC-CALLER-CONTEXT" in "".join(
            traceback.format_exception(error))
```

另外，`LlmPlanner.__init__` 中取 `transport.send` 的 property 若拋出含 sentinel 的 RuntimeError，新的 `_no_chain`（`llm/__init__.py:42`–46）雖清掉鏈，仍原樣 re-raise 該物件，args／repr／formatted traceback 保留 sentinel。這支持「清鏈」不等於「所有公開錯誤皆固定訊息」；不把此 probe 說成真實資料已外洩。

**測試缺口。** `tests/test_planner_pln5.py:1672` 的 PUBLIC_ERRORS 沒有 missing／unexpected arguments；1745 的 AST 檢查只看 source 中含 `raise` 的 function，既看不到 dataclass 生成的方法，也看不到未寫 raise 的函式之參數綁定錯誤。因此原七例與 21 個 regression cases 通過，不足以支持全部出口 closure。

**Required fix／owner：#37 Executor。** 在授權範圍內完成對外錯誤邊界，包含 generated constructors、未寫 explicit raise 的公開方法／函式與參數綁定失敗；保留程式錯誤語義，不轉成成功／Outcome／privacy_block，同時不回顯 caller chain 或輸入值。補上上述反例的 args、repr、cause、context、formatted traceback regression，處理未知 keyword 的值回顯及自訂 transport accessor 例外，並更正 worklog §15.2／§16 的全稱主張。只在 post-init 或 explicit-raise 函式加 decorator 不足以關閉原 finding。

### 6.2 R2-37-01 — Medium，blocking：同授權的兩個 in-flight 呼叫可一起通過額度檢查

**依據。** LM-4、CL-PLN-20／R-37-2 約束「一份 SpendAuthorization 物件在一個程式行程中的總支出」，同一物件建立的全部 transport 共用上限；H-1 要在超出前停止。本次派工明確要求 budget 不能經多個 transport 繞過。沒有宣告「同授權最多一個 in-flight 呼叫」的 operating restriction；修正以共用已入帳值替代先前 per-transport 累計，直接暴露此 cap enforcement 缺口。

**證據。** `transport.py:195` 的 `ledger.allows(worst)` 通過後直接建立 client／呼叫 create（204）；到 `_reply`（212，入帳於 218）或 exception 分支才入帳。`budget.py:173`–180 的 allows 只讀 `_spent`，沒有尚未完成呼叫的 reservation，也沒有把 check／send／account 包成同授權的互斥操作。第二個 transport 可在第一個完成前看到相同的 `_spent=0` 而送出。

獨立 deterministic probe：兩個 threads、同一授權、各一個 transport；假的 `messages.create` 用 `threading.Barrier(2)` 保證兩筆都已送出才回傳。每筆回傳合法 fake response，usage 為 input 1、output 4096，**每筆費用都低於自己的事前 worst estimate**，不依靠上界失準：

```text
system='x', user_text='{}'
worst_case_usd = 0.041477999999999994
cap_usd       = 0.062216999999999995  (1.5 * worst)
create calls  = 2
results       = ['{}', '{}']
usage         = UsageTotals(calls=2, input_tokens=2, output_tokens=8192,
                            unknown_cost_calls=0, estimated_usd=0.081924,
                            stopped=False)
```

兩個 transport 的 usage 確實相同，證明不是各自 ledger；問題是共用 ledger 沒有把 in-flight 支出算入送出前的守門。另以 barrier 後拋錯、usage 不可讀的版本重現兩次 worst 入帳，合計 `0.08295599999999999 > cap`。沒有真實 API 呼叫或費用。

重現的核心（`H` 是本 repo `tests/test_planner_pln5.py` 的合成 helpers；前置 socket guard 與合成 endpoint 如 §3）：

```python
import threading
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
import test_planner_pln5 as H

barrier = threading.Barrier(2)
sent = []

class Messages:
    def create(self, **kwargs):
        sent.append(kwargs)
        barrier.wait(timeout=5)
        return H.FakeResponse(usage=H.FakeUsage(input_tokens=1, output_tokens=4096))

def factory(**kwargs):
    return SimpleNamespace(base_url=H.FakeURL(), messages=Messages())

worst = H.B.worst_case_usd('x', '{}')
authorization = H.SpendAuthorization(1.5 * worst, 'synthetic concurrent success')
transports = [H.AnthropicTransport(authorization, factory) for _ in range(2)]
with ThreadPoolExecutor(2) as pool:
    results = list(pool.map(lambda t: t.send('x', '{}'), transports))
assert results == ['{}', '{}'] and len(sent) == 2
assert transports[0].usage().estimated_usd > authorization.cap_usd
```

**Required fix／owner：#37 Executor。** 同授權的送出前檢查必須把其他尚未完成的呼叫納入，或在同 ledger 上保證 check 至入帳的互斥；具體 HOW 由 Executor 決定。補上兩個 transport 並行時第二筆在超額前不送出的 deterministic regression，保留建構失敗零 usage、未知費用記 worst、實際超估後停用、不同授權獨立與重建共享行為。若要改為限制 caller 並行而不在此守門，須先交 DA 正式裁定 operating scope，不能以未記載的 caller 前提當作現行契約已符合。

## 7. C-17 與其他 concerns 的 disposition

**C-17 在既有樣式限制內，沒有新增 DA routing signal。** 獨立 probe 的 `去 "/home/x" 休息`：`text_problem=False`、GD 無違反、`outgoing_problem=False`，最後確實送出一次。以空白切出的片段為 `"/home/x"`，開頭是引號；依 CL-PLN-1／GD-5 所引用的 `starts_like_path` 不成立。`decision-20261121-issue33-qda.md` §2.3（約第 54 行）的已知限制已明寫切詞與「開頭」以外、與文字黏連或在括號中的路徑不擴大樣式，擴大須另行設計並同步 plan／V-9。引號是相同的非路徑前綴情形。

CL-PLN-22 明確移除序列化層的 path check，且 BASE 的逐欄 checker 與 HEAD 相同；中間版碰巧把 JSON 的 `\"` 視為路徑，不能把那項偶然攔截提升成 accepted requirement。這不表示字串一定沒有私人位置，也不把 CL-PLN-9 的 ASCII／重音字限制誤寫成引號的單獨裁決。

Disposition：沿用 **R-33-DOC-1**，由 **G-APP／G-DOC Executor** 在固定說明與限制中補上引號的例子，Orchestrator 轉達；屬既有 follow-up，不延長本 cycle，不授權修改已結案的 checker。DA 知悉即可。

C-13 已依 CL-PLN-22 解決；C-14～C-16 依 DA §8 維持既有 disposition（指數寫法為樣式邊界、surrogate 位元組處理保守、行程內保留 authorization object）。C-1／C-7 的程式更正及限制如 §4；C-2 的序列共用成立，但不能忽略 R2-37-01。Q-ACC-37-1 保留至之後 W-PLN-LIVE 的支出授權，由 Orchestrator 原樣轉達，**現在沒有任何支出授權，也不需要在本 review 向 acceptor 追問**。

沒有另列 non-blocking implementation finding；本節 dispositions 是既有 concerns 的處置，不是 Reviewer 的新設計決定。

## 8. NOT VERIFIED／NOT RUN 與後續 authority

| ID | 項目、原因與 required authority |
| --- | --- |
| NV-R2-37-BIND | 本次 fresh Codex 的精確 model／effort／sandbox、全程 binding、原樣轉錄／hash；Executor correction 的全部 turn 核對。HEAD 的 run record 事件 90 尚未完成，也無 #37 R2 dispatch 事件。**dispatcher／Orchestrator** 依 Bindings §3.3、§3.6 記入本次事件；Reviewer 未讀取外部 rollout、main checkout 或設定，不推定結果 |
| NV-R2-37-PRIVATE | 真實 GPX、住家位置、私有騎乘分布上的隱私效果：**NOT VERIFIED，required authority = acceptor（RB-7）**。未讀取、列出或搜尋任何私有資料／GPX／holdout |
| NR-R2-37-LIVE | 真實 SDK construction／API、三步驟模型行為、提示效果、token 上界、256 reserve 與實際帳單：**NOT RUN／NOT VERIFIED，acceptor（W-PLN-LIVE、RB-3／RB-4）**。fake usage 與本次 cap 反例只證明程式處理合成回應的行為 |
| NR-R2-37-EXP | E1 Lite、E2、AB-1／AB-9 的實際執行：**NOT RUN，acceptor**。沒有執行 experiments；FM-6 不變不代表正式實驗通過 |
| NV-R2-37-INTEGRATION | PLN-6、G-APP／G-DOC、G-SRC／G-KB、跨行程授權與 Spec-level／OC-1 整合不在此 R2 closure 範圍；由相應 **Executor／DA／SIA reviewer／acceptor** 依既有分工處理 |
| NV-R2-37-MUTATION | 未重做 Executor 的 mutation scripts，不取得 worktree 外的 scratchpad；它們仍只是 self-verification claim，沒有作為本次 finding 或 closure 的獨立證據 |
| NV-R2-37-REMOTE | 遠端 Issue 現況未查；使用派工附原文及 hash。required authority = **Orchestrator**；沒有 GitHub 或任何 network service 呼叫 |

本 Reviewer 只新增本檔，沒有修改、stage、commit、push 任何其他檔案。兩輪 pytest 通過，R1-37-02 resolved；但 R1-37-01 仍有公開出口殘留，且新增 R2-37-01，故不能 audit closure。依治理 §4.4，下一步由 **Orchestrator 派恰好一次 Alternate Independent Review**，處理剩餘 findings 與任何合法的 targeted correction；不加 R3。本 Reviewer 不替 Executor 修正，也不自行裁決 scope 限制或支出授權。

Verdict: BLOCKING
