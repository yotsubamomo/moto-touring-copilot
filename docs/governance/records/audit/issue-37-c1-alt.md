# Issue #37 — SPEC-PLN PLN-5：Alternate Independent Review（cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-PLN v1（`docs/governance/records/decisions/derivation-spec-pln.md`：LM-1～LM-11、DD-PLN-*、§6.0、§6.5、§13 CL-PLN-1～22）→ Issue #37。Issue 內文使用派工所附檔案，SHA-256 `e83608533e6bb8bc7a39c107ceaefc0dbe11f77d0170fa52230736af85b4f8a8`（本 Reviewer 重算相同）。Design Authority 的裁決 `decision-20261121-issue37-qda.md` 全文（CL-PLN-19～22、R-37-1～R-37-8）是契約的一部分 |
| Subject | Branch `oc1-run4-pln`，commit `46eca36`。R1 之後的程式與測試變更在 `dd5f1fa`、`86fad88`、`911622a`。審查時的 HEAD 是 `ce52b7f`；`git diff 46eca36..HEAD --stat` 只有 `docs/governance/records/run/run-20261120-oc1-run4.md`（record-only）。`git diff 46eca36 --name-only -- src tests` 為空，工作目錄的程式與測試就是 subject |
| Audit kind | Ticket independent audit，**Alternate Independent Review，cycle 1，本 cycle 唯一的一次**（治理 §4.4）。不是 R1 重審，不是 R3，不是 Final Adjudication，不是 Spec Integration Audit |
| Role | `alternate_reviewer`（`gov-alternate-reviewer`，Bindings m3 O-5） |
| 起始紀錄 | R1 `audit/issue-37-c1-r1.md`（BLOCKING：R1-37-01、R1-37-02）；R2 `audit/issue-37-c1-r2.md`（BLOCKING：R1-37-01 UNRESOLVED、新增 R2-37-01；R1-37-02 RESOLVED） |
| 日期 | 2026-11-21 |
| 結論範圍 | R1-37-01：RESOLVED。R2-37-01：RESOLVED。修正沒有引入 H-1、H-2、H-3 的回歸。範圍符合。C-17～C-20 都在契約內。另記 5 項 non-blocking observations（OBS-ALT-1～5）。沒有宣告 Ticket completion、phase acceptance、release 或任何真實 API 驗證 |

## 1. Assurance

### (a) Context independence（治理 §2.3 四項 properties）

| Property | 滿足方式 |
| --- | --- |
| Independent context | Fresh subagent context，沒有繼承 Executor、Primary Reviewer 或派工者的對話。R1、R2 record、worklog §15～§17 與 run record 事件 85～94 都當成待驗證的主張；下列每一項判斷都以本 Reviewer 自己讀的原始檔、diff、自己跑的測試與自己寫的 probes 為依據 |
| Verifiable binding | 以 `gov-alternate-reviewer` 派工，有效 mapping 是 Fable 5.2／`high`（Bindings 第 3.1 節 O-5；E-AR 不採用）。本 context 的執行環境自述 model id 為 `claude-fable-5-2`。依 Bindings 第 3.6 節，全程 binding 由派工者以 transcript 核對並記入 run record；本檔不自行證明該 gate 已成立（見 NV-ALT-BIND） |
| Autonomous access | 自行讀取 `src/moto_copilot/planner/llm/` 全部模組、`tests/test_planner_pln5.py`、Git 歷史與 diff、契約與裁決原文；自行執行全套 pytest 與第 3 節的 probes。沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或 holdout；沒有網路請求；沒有建立真的 `anthropic.Anthropic` |
| Self-written record | 本檔由本 Reviewer 以自己的 Write 寫入；沒有派 subagent；Executor 與派工者沒有代寫、篩選或改寫 |

### (b) 各 assignment 的實際 model

| Assignment | 實際 model／effort 與證據 |
| --- | --- |
| Executor | `claude-opus-5-5`／`high`，agentId `a82b61a5cf5253ec0`，335 則，集合只有一個元素（run record 事件 93；派工者以完整 transcript 核對） |
| Primary Reviewer（R1、R2） | Codex `gpt-6.1-sol`／`high`，thread `01a1fc72-8ec8-77c0-a5ea-daa173f369e7`（R1，事件 86）與 `01a1fc9b-c95d-7ca0-8927-df05cd069a11`（R2，事件 91），`turn_context` 集合 {(`gpt-6.1-sol`, `high`, `workspace-write`)} |
| Alternate Reviewer（本 review） | `claude-fable-5-2`／`high`（事件 94；派工者事後核對） |

三個 assignment 的 model 互不相同，所以這裡不適用「無 model diversity」的記載。Bindings 第 5 節沒有宣告任何 diversity 關係，本檔只陳述實際 model，不據此主張任何額外的 assurance。Independence 的判定只依 (a)。

Capability escalation：沒有提出。E-AR 不採用；證據與分析足以判定每一項。

## 2. 讀過的契約與紀錄

Bindings m3（全文）；治理 v2.2 §2.3、§2.4、§2.5、§4.3～§4.6；R1、R2 record；`decision-20261121-issue37-qda.md` 全文（含 §8）；`derivation-spec-pln.md` 的 LM-1～LM-11、DD-PLN-5、§6.5、CL-PLN-19～22；`derivation-spec-con.md` 的 DD-CON-2；`decision-20261120-issue29-qda.md`、`decision-20261121-issue32-qda.md`、`decision-20261121-issue33-qda.md`、`decision-20261121-issue34-r1-qda.md`、`decision-20261121-issue36-qda.md` 中帶到 #37 的 follow-ups（R-29-PLN5-1、R-32-PLN5-1／2、R-33-PLN5-1、R-34-PLN5-1、R-36-PLN5-1；issue33 §2.3 的已知限制）；worklog `issue-37.md` §17；run record 事件 85～94；Issue #37 內文。

沒有重跑完整的 R1：PLN-1～PLN-4、CON、VAL 的既有結案、PLN-6 的整合、提示內容本身（`prompts.py` 自 R1 起沒有變更）都不在本次範圍。

## 3. 執行的命令與結果

所有 shell 命令都以 `cd /d/nchu/2026/AIoT/git_repository/moto-touring-copilot || exit 1` 開頭。Probes 以 stdin 傳給 `PYTHONPATH="src;tests" .venv/Scripts/python.exe -`，其中一個放在 session 的 scratchpad（repo 之外）執行；repo 內沒有建立任何檔案。每個 probe 先把 `socket.socket.connect`、`socket.create_connection` 換成拋錯函式，把 `sys.modules["anthropic"]` 換成會計數的假模組，並把 `transport` 模組的 `os` 換成只含合成 `environ` 的物件，所以 probe 本身不讀真實環境變數。測試檔的 helper 只用來建立合成輸入與假的 SDK 物件。

| 命令／檢查 | 結果 |
| --- | --- |
| `git rev-parse HEAD`；`git diff 46eca36..HEAD --stat`；`git log --oneline 9472512..46eca36` | HEAD `ce52b7f`；subject 之後只有 run record；13 個 commits 與派工一致 |
| `git diff 9472512..46eca36 --name-only -- src tests`；`git diff 9472512..46eca36 --name-only`（去掉 `docs/governance/records/`）；逐 commit `git diff-tree --no-commit-id --name-only -r` | 恰好 6 個檔：`src/moto_copilot/planner/llm/` 的 `__init__.py`、`budget.py`、`privacy.py`、`steps.py`、`transport.py`，與 `tests/test_planner_pln5.py`（1111 insertions／146 deletions）。`dd5f1fa`、`86fad88`、`911622a` 只動這些檔；`c8741cb`、`39f01cb`、`46eca36` 只動 worklog |
| `git diff 9472512..46eca36 --name-only -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments src/moto_copilot/planner/__init__.py src/moto_copilot/planner/guard.py`＋其餘 PLN-1～PLN-4 模組與 `src/moto_copilot/plan` | 0 個檔 |
| `git diff --check 9472512..46eca36 -- src tests` | exit 0 |
| `git ls-files -- 'data/*' '.env' \| wc -l` | 0 |
| `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` | exit 0；**9988 passed in 154.90s** |
| `.venv/Scripts/python.exe -m pytest -q -rxX -p no:cacheprovider tests/test_planner_pln5.py` | **517 passed in 5.01s**；沒有 xfail／xpass 摘要 |
| Grep `skip\|xfail\|importorskip`（不分大小寫）於 `tests/*.py` | 10 個命中都是測試名稱、docstring 或區域變數（例如 `..._is_not_skipped`、`skip = set()`）；沒有任何 skip／xfail marker |
| Probe A：執行期列舉 `planner.llm` 的公開介面 | 見 4.1 |
| Probe B：101 個 target × 7 種引數形狀＝707 例 | 見 4.1 |
| Probe C：指名的反例、non-`Exception` 的 BaseException、物件層級的操作 | 見 4.1、4.4 |
| Probe D：並行（Barrier、Event、N 個 transport、`ledger_for` 競爭） | 見 4.2 |
| Probe E：每一條結算路徑、超支、邊界輸入、鎖的結構性檢查 | 見 4.2 |
| Probe F：壓力測試（補充，機率性） | 見 4.2 |
| Probe G：H-1 的靜態與動態檢查 | 見 4.3 |
| Probe H：H-2（819 組字串注入、51 個鍵、CL-PLN-22） | 見 4.3 |
| R2 subject 與本 subject 的測試檔頂層定義 AST 比對 | 169 → 192 個；移除 0 個；改動 4 個（`LLM_ALLOWED_PROJECT`、`LLM_ALLOWED_OTHER`、`PUBLIC_ERRORS`、一個測試的 sentinel 檢查改為超集），與 worklog §17.4 一致；新增 12 個測試 |
| `git status --short`（寫本檔之前） | 只有原本就未追蹤的 `docs/review/ui-delta-review-20261120.zip` |

**Probe 工具本身的錯誤（不是產品失敗，不作為任何 finding 的證據）。**

1. Probe H 第一次把 `先到 \ 再走`（空白後單獨一個反斜線的原始文字）列為「應照常送出」，斷言失敗。這是本 Reviewer 的預期寫錯：LM-6 的逐欄檢查本來就把以 `\` 開頭的片段當成路徑，套件自己的測試 `test_r37_8_gpx_paths_and_coordinates_in_a_string_are_still_refused_field_by_field` 也把同類案例列為擋下。R-37-8 的「空白後接引號或反斜線」指的是序列化之後的 JSON 跳脫。更正後重跑通過。
2. 同一個 probe 把 `start_fuel_pct = 0.00001` 列為「應擋下」，斷言失敗。`json.dumps` 把它寫成 `1e-05`，這是 DA 已知悉並維持的 C-14（指數寫法是樣式的邊界）。更正後重跑通過。
3. 一次 heredoc 的反斜線與非 ASCII 字元被 shell 改動而出現 SyntaxError；改為以 scratchpad 的檔案加 `PYTHONUTF8=1` 執行。
4. 一次以 `traceback.TracebackException(..., capture_locals=True)` 檢查時，格式化工具本身拋出例外（見 OBS-ALT-3）；改為攔下後重跑。

## 4. 判斷

### 4.1 R1-37-01 — RESOLVED

**判準。** 契約依據是 DD-CON-2（錯誤訊息不回顯值）與本套件自己承諾的無鏈錯誤出口；R1、R2 的 required fix 與本次派工把範圍定為 #37 新增的公開錯誤出口：公開函式、constructor 與方法（含 dataclass 生成的）、沒有 explicit raise 的函式的參數綁定錯誤、未知 keyword、frozen field 的指派、transport accessor。要求是 `__cause__`、`__context__` 都是 None，args、repr、formatted traceback 不含呼叫端例外或輸入的內容，而且程式錯誤仍是錯誤。

**實作的讀法。** `planner/llm/__init__.py` 的 `_no_chain` 攔下 `Exception`：帶私有標記的固定訊息錯誤以同一物件離開，其他一律換成同一種 builtin 類別的新錯誤，訊息只寫函式名稱；兩者都在自己的 `except` 中重新拋出並清掉 `__cause__`、`__context__`。`_guarded` 對 class `__dict__` 中每一個公開或 dunder 的 `FunctionType` 套用它，在 `@dataclass` 之後執行，所以涵蓋生成的方法。

**公開介面的列舉（Probe A，本 Reviewer 自己寫，不使用測試檔的 `_public_callables`）。**

- 5 個子模組的 `__all__` 中，函式 9 個：`ledger_for`、`worst_case_usd`、`outgoing_problem`、`serialized_problem`、`text_problem`、`explain_payload`、`parse_reply`、`replan_payload`、`understand_payload`。
- 6 個公開 class 的 `__dict__` 中，公開或 dunder 函式 43 個：`SpendAuthorization` 9、`UsageTotals` 8、`SpendLedger` 8、`TransportFailure` 9、`AnthropicTransport` 4、`LlmPlanner` 5。
- 合計 **52**，每一個都帶邊界標記，未受保護的 0 個。
- 沒有漏列的種類：各子模組中沒有「定義在該模組、名稱不以底線開頭、卻不在 `__all__`」的函式或 class；6 個 class 的 `__dict__` 中沒有 property、classmethod、staticmethod；`prompts` 的 `__all__` 沒有 callable；package 的 `__all__` 是空的。
- 不在邊界內的只有以底線開頭的私有函式（`_give_back`、`_client_or_failure`、`_reply`），它們不是公開出口。

所以 52 個的列舉對「公開 callable」而言沒有遺漏。不屬於 callable 的物件層級操作另見 OBS-ALT-2。

**對抗性 probes（都在呼叫端正處理含 sentinel 的 `RuntimeError`、並再巢狀一層 `ValueError` 時呼叫）。**

- Probe B：101 個 target（9 個函式、6 個 class 的呼叫、43 個方法各以 bound 與 unbound 兩種方式）× 7 種引數形狀＝**707 例**。形狀包括未知 keyword（名稱是 sentinel）、6 個多餘的位置引數、`__repr__`／`__str__`／`__eq__`／`__hash__`／`__iter__`／`__bool__`／`__getattr__`／算術與比較全部拋出含 sentinel 例外的物件、`repr` 回傳 sentinel 的物件、sentinel 字串。結果：拋出例外的每一例都是 `Exception`，`__cause__` 與 `__context__` 都是 None，formatted traceback、`repr`、`str`、`args` 都不含任何 sentinel；**不合格 0 例**。正常回傳的 38 例都是合法結果（`__eq__` 回傳 `NotImplemented`、`allows`／`reserve` 對不合格的值回傳 False、`outgoing_problem` 回傳 True 等），回傳值的 `repr` 不含 sentinel。
- Probe C：R2 §6.1 的 6 個反例加上 18 個指名案例（`dataclasses.replace` 帶未知 keyword、`__setstate__(None)`、對 frozen 物件指派或刪除名稱為 sentinel 的屬性、`hash` 不可雜湊的欄位、`parse_reply('{}', [sentinel])`、accessor 拋出含 sentinel 的 `RuntimeError` 等）。其中 23 例拋出例外，全部無鏈、無 sentinel；1 例（`parse_reply(sentinel 字串, 'explain')`）依 LM-2 正常回傳 None。
- 錯誤種類保留：參數綁定與型別錯誤是 `TypeError`，不合格的值是 `ValueError`，frozen field 的指派是 `AttributeError`，`LlmPlanner(accessor 拋出例外的物件)` 是固定訊息的 `TypeError`。對 frozen 物件指派或刪除**不是欄位**的名稱時是 `TypeError`（Python 3.11.2 的 slots dataclass 在這條路徑本來就拋出 `TypeError`，邊界照種類替換）。沒有任何一例變成成功、Outcome 或 `privacy_block`。
- 替換後的訊息只有函式名稱，例如 `SpendAuthorization.__init__ failed (TypeError); the details are not shown`。

**測試。** `test_r1_37_01_public_errors_...`（34 例）、`test_r2_6_1_*`（執行期列舉、52 例未知 keyword、AST 的固定訊息檢查、邊界行為）都通過。worklog §17.2 已更正先前「全部公開錯誤出口」的全稱主張，並寫明驗證範圍。

R2 §6.1 列出的每一項 required fix 都已完成，本 Reviewer 的獨立 probes 在判準範圍內找不到反例。**R1-37-01 已解決。**

### 4.2 R2-37-01 — RESOLVED

**實作的讀法。** `AnthropicTransport.send` 在任何其他動作之前呼叫 `SpendLedger.reserve(worst)`；`reserve` 在 ledger 的 `threading.Lock` 內檢查「累計＋在途預留＋本次 ≤ 上限、且未停止」，成立才預留。之後的端點檢查、client 建立、送出都在 `try/finally` 內：沒有送出時 `release`，送出後 `settle_usage` 或 `settle_unknown`，以 `ended` 旗標確保只結束一次。`ledger_for` 以授權物件的 identity 對應唯一的 ledger，登錄也在鎖內。

不變條件：任何時刻「累計＋在途預留 ≤ 上限」，除非某一筆的實際費用超過它自己的事前估計；那時 ledger 停止，之後不再預留（CL-PLN-19 第 2 點）。已經送出的在途呼叫無法收回，照實結算。

**派工列出的各項。**

| 項目 | 本 Reviewer 的證據 | 結果 |
| --- | --- | --- |
| 並行或在途的呼叫能否在檢查前超過上限 | Probe D-1：R2 的原 probe（兩個 thread、`Barrier(2)`、上限 1.5 × worst、每筆實際費用低於估計）現在只有 1 次 `create`，另一筆是 `budget`，合計 0.041478 ≤ 上限。Probe D-3：N 個 transport、上限恰好容納 k 個 worst，全部停在 `create` 內時，(N, k)＝(8, 3)、(16, 1)、(12, 12) 的送出數與最大同時在途數都恰好是 k，其餘在放行之前就已是 `budget` | 不能 |
| 重建的 transport 共用 ledger | Probe D-2：第一筆在途時（`in_flight == 1`、`calls == 0`），同一授權的第二個與新建的第三個 transport 都是 `budget`，factory 0 次；`allows(worst)` 為 False | 成立 |
| 不同授權各自獨立 | 同一時刻，另一份授權的 transport 正常送出；兩者的 ledger 是不同物件 | 成立 |
| 每個預留恰好一次 settle 或 release，例外時也是；沒有預留洩漏 | Probe E：17 條路徑逐一檢查結束後 `in_flight == 0`，且 `allows(上限 − 累計)` 為 True（沒有殘留的預留）。未送出的 5 條（環境端點不合格、factory 拋出例外、預設 factory 而假 SDK 的建構拋出例外、factory 回傳 None、client 的 `base_url` 是其他主機）；已送出的 11 條（`create` 拋出例外、`usage` accessor 拋出例外、6 種不合格的 `usage`、正常回覆、model 不符、`response.model` accessor 拋出例外）；估計超過上限 1 條 | 成立（兩個邊界輸入見 OBS-ALT-4、OBS-ALT-5） |
| 費用不明時以 worst 入帳 | `create` 拋出 `Exception`、`usage` 讀不到或不合格：`calls == 1`、`unknown_cost_calls == 1`、累計＝worst | 成立 |
| 超支之後拒絕 | Probe E-7：實際費用 120 USD 大於估計，`stopped == True`；同一授權的同一個與新建的 transport 都是 `budget`，factory 次數不增加；新的授權不受影響。超支發生時另有一筆在途：它仍結算一次（`calls == 2`、`in_flight == 0`），之後是 `budget` | 成立 |
| 建構失敗零 usage | factory 拋出例外與假 SDK 建構拋出例外：`api_error`，usage 全為 0，預留已歸還 | 成立（R1-37-02 沒有回歸） |
| `ledger_for` 的競爭 | 32 個 thread 以 Barrier 同時取得新授權的 ledger，得到同一個物件 | 成立 |

Probe F（補充，機率性）：48 個 thread 各送 60 次，上限容納 4 個 worst，`sys.setswitchinterval(1e-6)`。`create` 內觀測到的最大同時在途數是 4，沒有超過；165 筆送出、2715 筆 `budget`，結束時 `in_flight == 0`，累計在上限內。

**C-19：鎖的原子性只有程式閱讀與人工時間差的測試為證，是否足夠。**

- 行為面足夠。本 Reviewer 另做了一個 deterministic 的結構性檢查（Probe E-10）：在 probe 內以 `SpendLedger` 的子類別把 `_spent`、`_reserved`、`_in_flight`、`_stopped`、`_calls`、`_input`、`_output`、`_unknown` 換成會記錄 `self._lock.locked()` 的 property，再依序執行 `reserve`、`allows`、`release`、`settle_usage`（正常、不合格、超支）、`settle_unknown`、`totals`。`__init__` 之後的 114 次讀寫**全部在持有鎖時發生**；`reserve` 的檢查（讀 `_stopped`、`_spent`、`_reserved`）與預留（寫 `_reserved`、`_in_flight`）在同一次持有內。鎖是 `threading.Lock`，互斥由該 primitive 保證。唯一在鎖外的讀取是 `__repr__` 讀 `_calls`，只影響顯示。
- 測試強度有缺口，但不阻擋。套件的測試確實無法殺掉「拿掉 `reserve` 的鎖」這個突變（Q-13）。worklog 寫「沒有 deterministic 測試能抓到」只對「插入另一個 thread」的做法成立；上述結構性檢查是 deterministic 的，而且會在該突變下失敗。這是測試可以加強之處，不是行為缺陷，也不是契約違反。
- Disposition：non-blocking。Owner：Orchestrator 轉達 Spec Integration Audit 的 reviewer 知悉；是否補這個測試由之後獲授權修改 `tests/test_planner_pln5.py` 的工作決定。不延長本 cycle。

`reserve`／`release`／`settle` 的設計在鎖內完成檢查與預留，R2 §6.2 的 required fix（把在途呼叫納入送出前的檢查、補 deterministic regression、保留既有行為）都已完成。**R2-37-01 已解決。**

### 4.3 修正造成或暴露的回歸 — 沒有

**H-1。**

- 靜態（Probe G，對 `src/moto_copilot/planner/llm/` 6 個檔的 AST）：環境的使用只有 `transport.py` 的 `os.environ.get('ANTHROPIC_BASE_URL')`；沒有 `open`、`read_text`、`Path`、`print`、`logging`、`dotenv`、`subprocess`、`sleep`；沒有 `while`；`messages.create` 只有 `transport.py:216` 一處；`SpendAuthorization(...)` 的呼叫 0 處。新增的匯入只有 `types`（`__init__.py`）與 `threading`（`budget.py`）。`anthropic` 仍只在 `_sdk_client` 內匯入。本 Reviewer 的關鍵字掃描在 `budget.py`、`transport.py` 命中 `system`，那是參數名稱（system prompt），不是 `os.system`。
- 動態：8 種官方端點寫法（未設、空字串、大小寫、`:443`、path／query／fragment、userinfo）都送出，factory 的參數固定是 `base_url="https://api.anthropic.com"`、`max_retries=0`、`timeout=120.0`，`create` 一次且只有 LM-1 的五個鍵。20 種其他寫法（其他 scheme／host／port、尾點、Unicode 句點、Cyrillic 形似字、punycode、IPv6、反斜線、前置空白、控制字元、缺 scheme、百分比編碼等）都是 `not_configured`，factory 0 次。已建立的 client 之後端點改變（環境變數或 `client.base_url`）時，下一次 `create` 之前就拒絕。client 拋出例外時 `create` 恰好 1 次，沒有重試。
- `src/` 與 `app/` 不建立 `SpendAuthorization`：`git grep "SpendAuthorization(" 46eca36 -- src` 只有 `budget.py` 的 docstring 與 `__repr__`。`app/` 不在本次派工列出的搜尋路徑內，本 Reviewer 沒有直接搜尋它；依據是 (i) `9472512..46eca36` 的 diff 沒有動到 `app/`，修正不可能在那裡新增，(ii) 套件的 `test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization` 掃描 `src/moto_copilot` 與 `app/*.py`，在本次全套測試中通過。
- 送出前的檢查順序（先額度、再端點）與 R1 subject 相同，沒有改變。

**H-2。**

- `privacy.py` 的 `_views`、`_view_problem`、`_key_problem`、`_problem` 與 R1 subject 逐位元相同（SHA-256 比對）；`outgoing_problem` 只多了 `@_no_chain`，本體不變。五個共用判斷式仍是 `plan`、`guard` 的同一個函式物件。
- 獨立列舉三個 builder 的字串 leaf（UNDERSTAND 23、REPLAN 27、EXPLAIN 13），各注入 13 種合成樣式（座標對、5 位以上小數、`.gpx`、POSIX／Windows／UNC 路徑，以及只有第二種看法才命中的零寬字元、符號、combining mark 變體），共 **819 組**：`outgoing_problem` 全部為 True；經 `ScriptedTransport` 與假 client 的 `AnthropicTransport` 全部是 `privacy_block`，transport、factory、`create` 都是 0 次。另 51 個禁止鍵與其大小寫、全形、零寬變體全部擋下。兩種看法都仍在送出之前生效。
- CL-PLN-22：`start_fuel_pct` 為 `12.345678`、`99.99999` 時 `privacy_block`、0 次送出；`50`、`50.5`、`12.3456` 送出，值與型別不變，沒有取整。含引號、換行、tab、非片段開頭的反斜線的 7 種行程描述照原文送出。字串欄位的 `ride.gpx`、`/home/x`、座標對、零寬變體、片段開頭的 `\`、磁碟代號共 7 種仍由逐欄檢查擋下。把 `privacy` 模組的 `has_gpx_name`、`starts_like_path` 換成會記錄的函式後呼叫 `serialized_problem`：兩者被呼叫 0 次，結果只由兩個數值判斷式決定，第二種看法的 2 個案例命中。

**H-3。** `prompts.py` 自 R1 起沒有變更。新增的模組說明把費用寫成估計而非帳單，把位元組上界與 256 的保留量標為 NOT VERIFIED，把真實呼叫標為 BLOCKED（W-PLN-LIVE），沒有把 scripted 的結果寫成模型的行為或 AB-1、AB-9、E2 的結果。新增行中沒有 P90、百分位、官方、Google 的用語。錯誤邊界的說明限定在「公開函式、方法與 constructor」與「`Exception`」，與 4.1 的實測一致。「在途的呼叫不能一起超過上限」的說法在同一行程、估計成立的前提下與 4.2 的實測一致，模組說明同處寫明了這些前提。

**其他。** 測試檔相對 R2 subject 沒有移除任何定義；改動的 4 項都是新增邊界 helper 所需的匯入白名單、反例清單的擴充與 sentinel 檢查的超集，沒有放寬 SDK、HTTP 或隔離的規則。全套 9988 個測試通過。

### 4.4 Scope — 符合

`git diff 9472512..46eca36 -- src tests` 只動 `src/moto_copilot/planner/llm/` 下 5 個檔與 `tests/test_planner_pln5.py`。沒有動 FM-6 的路徑（`contracts/`、`ingest/`、`pace/`、`experiments/`）、`planner/__init__.py`、`guard.py`、任何 PLN-1～PLN-4 模組或測試、其他既有測試。

### 4.5 Concerns C-17～C-20

| Concern | 判斷 | Authority／owner |
| --- | --- | --- |
| C-17：引號中的路徑（`去 "/home/x" 休息`）會送出 | **在契約內。** LM-6 與 GD-5 以「空白切出的片段以 `/` 或 `\` 開頭」判定；以引號開頭的片段不符合。`decision-20261121-issue33-qda.md` §2.3 已把「與其他文字黏連的路徑、括號中的路徑」列為已知限制並寫明不擴大樣式；引號是同一種情形。CL-PLN-22 明確把路徑檢查留在逐欄，逐欄的檢查自 R1 起沒有改變。先前被擋下是序列化文字上的路徑檢查碰巧命中，不是 accepted requirement | 不需要 DA 新裁決。沿用 R-33-DOC-1，由 G-APP／G-DOC 的 Executor 在限制說明中補上引號的例子，Orchestrator 轉達 |
| C-18：修改了 `planner/llm/__init__.py` | **在契約內。** R-37-5 與 Issue 內文的範圍是 `src/moto_copilot/planner/llm/`，該檔是本 Ticket 自己新增的檔；`src/moto_copilot/planner/__init__.py` 沒有變更（diff 為空） | 無 |
| C-19：鎖的原子性沒有 deterministic 的測試 | **在契約內，non-blocking。** 見 4.2：行為有結構性證據；測試強度的缺口記為後續可加強之處 | Orchestrator 轉達 SIA reviewer 知悉 |
| C-20：外來例外換成 builtin 的父類別 | **在契約內。** 契約對這類錯誤只要求不回顯（DD-CON-2）與程式錯誤仍是錯誤；SPEC-PLN、Issue 與各 decision record 都沒有指定參數綁定錯誤或外來例外的確切子類別。本 Reviewer 在 `derivation-spec-pln.md` 搜尋 `FrozenInstanceError`、`TypeError`、「程式錯誤」：`FrozenInstanceError` 沒有出現；LM-4 寫「沒有 `SpendAuthorization` 就不能建立（`TypeError`）」，那是本套件自己的固定訊息錯誤，種類不變（實測 `AnthropicTransport(None)` 仍是 `TypeError`）；CL-PLN-4 與 CL-PLN-18 的「程式錯誤」說的是 PLN-6 與 PLN-4，與本項無關。本套件自己的錯誤（`_fixed`）種類都不變。實測：frozen field 指派由 `FrozenInstanceError` 變成 `AttributeError`，`KeyError` 變成 `LookupError`；以 builtin 父類別攔截仍然有效。目前沒有任何模組匯入 `planner.llm`（DD-PLN-2），所以沒有既有呼叫者受影響。這是契約內的 HOW，不是設計問題 | PLN-6 Executor 知悉：不要以 `FrozenInstanceError`、`KeyError` 等子類別攔截 `planner.llm` 的錯誤 |

## 5. Non-blocking observations

以下都不主張違反 accepted contract，都不延長本 cycle。它們不是對 Executor 的 rework 要求。

| ID | 觀察與證據 | 為何不阻擋 | Disposition／owner |
| --- | --- | --- | --- |
| OBS-ALT-1 | 呼叫者提供的物件拋出**不是 `Exception` 的 BaseException**（probe 以自訂的 `class Boom(BaseException)`）時，邊界不處理：`LlmPlanner(accessor 拋出 Boom 的物件)` 與「factory 拋出 Boom 的 `send`」都原樣拋出 Boom，保留呼叫端的 `__context__`，文字含 sentinel | LM-5 與 DD-PLN-5 的原文都是「任何 `Exception`」；`KeyboardInterrupt`、`SystemExit` 這一類本來就不應被攔下或替換；模組說明也寫的是 `Exception` | 記為已知邊界。Owner：Orchestrator 轉達 SIA reviewer 與 PLN-6 Executor 知悉。若要把這一類也納入，是契約語義的擴大，required authority = Design Authority |
| OBS-ALT-2 | **物件層級、沒有任何本套件函式執行的操作**仍由直譯器拋出一般的錯誤，帶呼叫端的 `__context__`：`getattr(obj, 名稱)` 於不存在的屬性（6 個 class 都是）、對沒有 frozen 的 `LlmPlanner`／`AnthropicTransport`／`SpendLedger` 做 `setattr`／`delattr` 於不存在的屬性（訊息含呼叫者自己傳入的屬性名稱）、不支援的運算（`auth < auth`、`len(planner)`、`auth()`、`pickle.dumps(ledger)`） | 這些不是 #37 新增的公開 callable 的出口：沒有本套件的程式碼被執行，錯誤來自 `object` 的預設行為，對 repo 內每一個 Python 物件（含已結案的 PLN-1～PLN-4 型別）都相同。DD-CON-2 約束的是本套件的錯誤訊息；R1、R2 的 required fix 與本次派工列出的項目都是對公開 callable 的呼叫。被回顯的是呼叫者自己寫進 `getattr`／`setattr` 的屬性名稱，不是資料 | 記為邊界的範圍說明。Owner：Orchestrator 轉達 SIA reviewer 知悉。若要把「公開出口」擴大到物件層級的操作（例如為每個 class 定義 `__getattr__`／`__setattr__`），是新的設計，required authority = Design Authority；最上層如何格式化未預期的例外屬 G-APP |
| OBS-ALT-3 | 以 opt-in 的 `capture_locals=True` 格式化 traceback 時，邊界 wrapper 的 frame 會顯示它的 `args`／`kwargs`（未知 keyword 的名稱因此出現）。另外在 Python 3.11.2，`SpendAuthorization(1, "s", **{未知 keyword})` 失敗後，wrapper frame 持有尚未初始化的物件，它的 `__repr__` 拋出（固定訊息的）`AttributeError`，使標準函式庫的 `TracebackException(..., capture_locals=True)` 本身失敗 | 判準是 args、repr 與預設的 formatted traceback，三者都乾淨。顯示區域變數是任何 Python 函式在這種模式下的共同行為，而且需要明確開啟。pytest 的 `--showlocals` 使用自己的 safe repr | 知悉即可。Owner：G-APP Executor（若產品要記錄或顯示 traceback，不要開啟 locals 的擷取） |
| OBS-ALT-4 | `messages.create` 拋出不是 `Exception` 的 BaseException 時，`send` 把預留 `release`（入帳 0）後原樣拋出；該次呼叫可能已經送出 | LM-5、CL-PLN-19 的「拋出例外／讀不到」以 `Exception` 為範圍；R1 subject 在這種情況同樣不入帳，不是修正造成的回歸；`KeyboardInterrupt`／`SystemExit` 之後行程通常結束，而上限本來就只在同一個行程內累計（CL-PLN-20） | Low。Owner：W-PLN-LIVE 的 Executor 在接線時留意（R-37-LIVE-1 的每次執行支出紀錄）；Orchestrator 轉達。若要改成以 worst 入帳，由 DA 在 W-PLN-LIVE 的 derivation 決定 |
| OBS-ALT-5 | `usage` 的 token 數大到無法轉成浮點數（probe 用 `10**400`）時，`settle_usage` 在進入鎖之前拋出 `OverflowError`：`send` 拋出固定訊息的 `ArithmeticError`（經 `LlmPlanner` 會成為 `api_error`），該筆預留**留在在途**（`in_flight == 1`，之後一直佔用一個 worst 的額度），沒有入帳，也沒有設為停止。`10**300` 則正常入帳並停止 | 真實 API 不可能回報這種數值（遠超過任何 context window）。失敗的方向是保守的：留下的預留持續計入上限。R1 subject 在同一輸入也拋出例外，而且完全不入帳；修正後反而更保守，不是回歸 | Low。Owner：Orchestrator 轉達 SIA reviewer 知悉；是否把這種輸入歸為「不合格的 usage」並以 worst 入帳，留給之後獲授權修改 `budget.py` 的工作 |

**供 W-PLN-LIVE 參考（不是 finding）。** 上限以授權物件的 identity 界定（CL-PLN-20）。實測 `copy.copy(authorization)` 與 pickle 往返會得到值相等的另一個物件，它有自己的、從 0 開始的 ledger。這是 DA 裁決的直接結果（「兩份授權物件，即使值相同，也有兩份 ledger」），由 R-37-LIVE-1「一個行程只建立一份物件」約束；之後的接線不要複製或序列化授權物件。

## 6. NOT VERIFIED／NOT RUN

| ID | 項目、原因與 required authority／owner |
| --- | --- |
| NV-ALT-BIND | 本次 assignment 的全程 (model, effort) 與 Executor、Primary 的 binding：本 Reviewer 沒有讀取任何 transcript 或 rollout，(b) 欄引用 run record 事件 85～94 與派工內容。本次的核對由**派工者／Orchestrator** 依 Bindings 第 3.6 節完成並記入 run record |
| NR-ALT-LIVE | 真實 SDK 的建構、真實 API、三個步驟的模型行為、提示效果、位元組上界與 256 保留量、實際帳單：**NOT RUN／NOT VERIFIED**。Required authority = **acceptor**（W-PLN-LIVE；RB-3、RB-4）。本次所有 `usage` 與費用都是合成的，只證明程式對合成回應的處理 |
| NV-ALT-PRIVATE | 真實 GPX、住家附近位置與私有騎乘資料上的隱私效果：**NOT VERIFIED**，required authority = **acceptor**（RB-7）。沒有讀取、列出或搜尋任何私有資料 |
| NV-ALT-APP | `app/` 內是否有 `SpendAuthorization`：沒有直接搜尋（不在派工列出的搜尋路徑內）；依據見 4.3 H-1。Owner：SIA reviewer |
| NV-ALT-FM6 | FM-6 的 16 個檔：只以 diff 的路徑清單確認本範圍沒有觸及，沒有重算凍結的 hash（R2 已做）。沒有執行任何 `experiments/` 腳本 |
| NV-ALT-CONC | 多行程之間的累計（CL-PLN-20 明文不由程式保證，Q-ACC-37-1 交 acceptor）；沒有 GIL 的 Python build；Streamlit 的實際執行緒模型下的行為。Owner：W-PLN-LIVE／G-APP 的 Executor 與 acceptor |
| NV-ALT-MUT | Executor 的 mutation scripts 沒有重做，仍只是 self-verification 的主張；本 Reviewer 的判斷不依賴它們 |
| NV-ALT-SCOPE | 完整的 R1 沒有重跑；PLN-6 的整合、Spec 層級與 OC-1 的整合不在本次範圍。Owner：相應的 Executor、SIA reviewer、DA |
| NV-ALT-REMOTE | GitHub 上 Issue #37 的現況沒有查，使用派工所附原文與 hash。Owner：Orchestrator |

## 7. 結論

- **R1-37-01：已解決。** 52 個公開 callable 全部在錯誤邊界內，列舉沒有遺漏；707 例對抗性呼叫與 24 個指名案例中，拋出的例外都無鏈、不回顯，程式錯誤的語義保留。
- **R2-37-01：已解決。** 同一份授權的在途呼叫已納入送出前的檢查；檢查與預留在同一次持鎖內完成；每一條路徑恰好結束一次預留；費用不明以 worst 入帳；超支後拒絕；不同授權獨立；重建的 transport 共用 ledger；建構失敗零 usage。
- **回歸：** H-1、H-2、H-3 都沒有；C-20 不違反任何契約。
- **範圍：** 符合。
- **C-17～C-20：** 都在契約內，沒有需要 Design Authority 裁決才能結案的事項。OBS-ALT-1、OBS-ALT-2 若要擴大涵蓋，才是 Design Authority 的設計問題；它們不是現行契約的違反。
- 沒有未解的 blocking finding。本 Reviewer 沒有修改任何實作、測試、契約或 gate，沒有任何 git 寫入操作；只新增本檔。Audit closure 不豁免治理 §3.8 的其他完成條件，也不代表真實 API 已驗證。

VERDICT: CLOSURE
