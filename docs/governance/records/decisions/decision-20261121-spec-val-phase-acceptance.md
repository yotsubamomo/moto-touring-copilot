# Decision record — SPEC-VAL v1 的 Design Authority phase acceptance

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-spec-val-phase-acceptance`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261120-oc1-run4.md`（第 5 節 frontier 第 13 列；第 6 節事件 45；orch-default v2.2 §6「Spec Integration Audit」、§7 P10） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，HEAD 上的 SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`DESIGN.md`、`docs/spec`、`docs/cr`、`docs/requirement`、`docs/ui`、`prototype` 自 `873e37a` 起沒有變更（`git diff --quiet 873e37a..HEAD -- …`，exit 0） |
| Spec | **SPEC-VAL v1**：`derivation-spec-val.md`（HEAD 上的 SHA-256 `17956acb6e58900c7181bb3145eb3a57d9f08fe11f11ecfc17aa7a7fc0f71672`；`284e33b..HEAD` 只有 48 行新增、0 行刪除，全是第 13 節）＝第 2 節引用的段落＋第 4 節 DD-VAL-1～4、RR-1、R1-1／2、R4-1、TX-REASON、ST-1～6、FU-1～8、R2-1／2、R5-1～6＋第 6 節 VAL-1～VAL-3 與 E-1～E-9＋第 8 節 SVAL-AC1～AC5＋第 13 節 CL-VAL-1～CL-VAL-15、INV-V／R／D／J／T、L1～L9、TI-VAL-U4。CL 的完整依據：`decision-20261121-issue30-qda.md`（CL-VAL-1，SHA-256 `c6b97c47…8cec3`）、`decision-20261121-issue32-qda.md` 第 1～11 節（CL-VAL-2～15、L1～L9、TI-VAL-U4；第 10、11 節是 E-DA/D2 的 escalated mapping；SHA-256 `c7a6e722…10c2ee`）。共用契約：`derivation-spec-con.md`（`b84302fc…4e85b`，CL-CON-1／2）、`derivation-spec-pln.md`（`3d961406…302024`，第 3 節的共用 boundary、CL-PLN-1～4） |
| Tickets | #30（VAL-1）、#31（VAL-2）、#32（VAL-3）。Issue 原文的建立雜湊在 run record 第 4 節；本 DA 沒有 Issue 原文檔、沒有呼叫 GitHub，**沒有重算**（SIA §4 以重建的原文核對三者相同；第 9 節 NV-ISSUE-VAL） |
| 受審狀態 | branch `oc1-run4-pln`，HEAD `b5d78b8195320cdcb519133fd7dbd233077b166b`（`git rev-parse HEAD` 核對；工作目錄只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`，不屬本 run） |
| 依據的條文 | 治理 §1.2、§2.1、§2.4、§2.5、§3.8、§4.4、§4.5、§4.7、§5.1、§5.3；orch-default v2.2 §6、§7（P1～P10）；Bindings m3 第 2.5、2.6、3.2、3.3（O-6）、5、7 節；OC-1 §2.1、§3.1、§3.2、§4.1、§5 |
| **結論** | **接受（ACCEPT）SPEC-VAL v1 的 phase acceptance**，限第 5 節的分配範圍與第 6～9 節的限制；**沒有附加條件**，未結事項都是有 owner 的 tracked items（第 6 節）。引用的 SIA closure 是 `audit/spec-SPEC-VAL-c1-r1.md`（Codex，`Verdict: PASS`）。SVAL-AC1～AC5 PASS（合成資料與程式閱讀的範圍）。**AB-6、AB-7、AB-10 都不是 PASS**（SPEC-VAL 只完成其中分配給它的部分；規則 3 的判定 W-VAL-R3 BLOCKED，acceptor）。R2-31-01 維持 Low／non-blocking，改記為 tracked item TI-VAL-RSV-1（owner DA；Orchestrator 傳遞），**本 record 不授權任何程式或測試的修改**。INV-T 是論證加有限的執行證據，**不是窮舉驗證**。不改變 accepted 語義；在 OC-1 boundary 內；phase acceptance 本身不需要 acceptor；沒有 escalation。不觸及 FM-6。不是 SPEC-CON 的 SIA 或 phase acceptance，不是 run completion、OC-1 completion、release authorization，不是 E1 Lite 或 E2 的結果 |

## 1. 問題

依治理 §3.8、§4.7 與 orch-default §7 P10：SPEC-VAL 的三張 Ticket 都已結案、另外派工的 Spec Integration Audit 判 `Verdict: PASS` 之後，SPEC-VAL 能否作 phase acceptance——跨 Ticket invariants、整合行為、累積 evidence 與未結 follow-ups 是否足以接受；接受的範圍與限制；SIA 要求在本 record 明列的 R2-31-01 如何處置；TI-VAL-U4、L1～L9、INV-T、R-30-\*、R-32-\* 由誰承接；哪些項目仍是 NOT VERIFIED／NOT RUN。

## 2. 裁決

**接受。** 理由：

1. **SIA 已 closure（P10 的前半）。** `audit/spec-SPEC-VAL-c1-r1.md` 是 SPEC-VAL cycle 1 的 R1 Spec Integration Audit，最後一行 `Verdict: PASS`；沒有 blocking finding，R1 PASS 即 Reviewer closure，不需要 R2（治理 §4.4）。執行者是 Codex（O-6 的有效 `primary_reviewer`），fresh thread；派工者在事件 44 核對了 `turn_context` 集合只有 (`gpt-6.1-sol`, `high`, `workspace-write`)、存取紀錄（12 個路徑樣式命中逐一檢視，沒有讀取 `data/` 或 `.env`）、worktree 只多出這一份 record、原樣複製後 SHA-256 相同。SIA 自己列的 NV-SVAL-01（「本次 binding 須由 dispatcher 補證後才可作正式 closure evidence」）就是由事件 44 補上的；本 DA 重算的 SHA-256 等於事件 44 所記（第 3.1 節）。本 record 引用它，不豁免、不取代它，也**不**以任何 Ticket audit record 代替 SIA closure。
2. **三張 Ticket 都依 orch-default §7 P1～P8 結案**（run record §8.1），P9 在 phase 層由 SIA 的整合探測與本 DA 的核對滿足（第 3.2、3.3 節）。
3. **跨 Ticket invariants 與整合行為**在 SIA 與本 DA 的獨立核對中都成立，限於合成資料、離線與本 Spec 寫定的範圍（第 3.3 節）。
4. **SVAL-AC1～AC5 都有 evidence 且判為 PASS**，合起來涵蓋 `derivation-spec-val.md` §7 分配給本 Spec 的 AB 部分（第 5 節）。本 DA 在 HEAD `b5d78b8` 重跑的 gates 與 SIA 的結果一致（第 3.4 節）。
5. **沒有影響完成的未決 design ambiguity。** Ticket 執行中 route 給 DA 的 QDA-30-01、QDA-32-01～05、BLOCKED-32-1 與 C-11～C-14、QDA-R2-32-01／02 與 C-16（E-DA/D2，escalated mapping 裁決）、QDA-ALT-32-01 與 C-18 都有 decision record；#31 沒有 routing signal；SIA 沒有新的 routing signal。
6. **未結 follow-ups 都有 owner 與 required authority，沒有任何一項是 SVAL-AC 的未完成部分**（第 4、6 節）。R2-31-01 是 fail-closed 的拒絕（明確錯誤），不是把缺漏或未知判為 PASS，所以不違反 SVAL-AC3；它也不涉及 RuleResult 的建立或 V-11／V-12，所以不違反 SVAL-AC2。
7. **不需要 escalation。** 本題的後果可由現有 evidence 裁決（E-DA/D1 不成立）。「SPEC-VAL 能否 phase-accept」這一題本 DA 先前沒有作過決定，也沒有 FA ruling 或 Reviewer finding 爭議它（E-DA/D2 不成立）。本 run 中 DA 對規則 5 的先前決定被 #32 R2 推翻的那一題，已依 E-DA/D2 由 escalated mapping 裁決（第 10、11 節），Alternate Review 判 CLOSURE、SIA 判 PASS；本 record 不重新裁決它，也不以它作為本題的 trigger（trigger 以指名的 design question 為單位，治理 §2.5 規則 5）。

## 3. P10 的核對

### 3.1 所引用的 Spec Integration Audit closure record

| 項目 | 內容 |
| --- | --- |
| **Closure record** | `docs/governance/records/audit/spec-SPEC-VAL-c1-r1.md` — Spec Integration Audit of SPEC-VAL，cycle 1，R1；`primary_reviewer`（Codex，O-6）自寫；最後一行 `Verdict: PASS`；245 行 |
| Closure record 的 SHA-256 | `bdd1f8e54e51a304c1d58a2ffa1439f2c2de77acd6f7ac7a529ea47415875f17`（本 DA 以 `git show HEAD:<path> \| sha256sum` 與工作目錄檔案核對，兩者相同，且等於 run record 事件 44 所記；commit `b5d78b8`） |
| **Subject** | BASE `0728af4400e9d91855c2daaeae7076c3d6fdc28b`（VAL-1 實作之前），HEAD **`44183a0bb8a1a9c1c9bf54c3bb6a604602457884`** |
| 範圍 | 治理 §4.7 的五個範圍逐項判定（record §3；第五範圍只核對本 Spec 的分配，全 boundary 核對未到期）；SVAL-AC1～AC5（§5）；§7 分配逐項（§6）；R-32-SIA-1／2 指定的 CL-VAL-1～15、10.8 的取代關係、L1～L9、TI-VAL-U4（§5.2、§7）；R2-31-01（§7） |
| Flow | R1 PASS → closure。沒有 R2、Alternate 或 FA；獨立 audit instance，不是任何 Ticket audit 的 R3；SPEC-VAL 有三張 Ticket，單 Ticket fast path 不適用 |
| Subject 與目前 HEAD 的關係 | `git diff --name-status 44183a0..b5d78b8` 只有 `audit/spec-SPEC-VAL-c1-r1.md`（新增）與 `run/run-20261120-oc1-run4.md`（修改），都是 Bindings 第 7 節的 record-only paths（orch-default §7 P7） |

### 3.2 Ticket closure（SVAL-AC1）

| Ticket | 最後有效 Ticket audit record | 受審 subject | 實作 commits | P8 |
| --- | --- | --- | --- | --- |
| #30 VAL-1 | `audit/issue-30-c1-r1.md`（`Verdict: PASS`；事件 19；SHA-256 `e16c4ee1…a5ded5`） | `5633e86` | `0d8ea9e` | `ab0a747` |
| #31 VAL-2 | `audit/issue-31-c1-r2.md`（`Verdict: PASS`；事件 26；`12c94b60…ce04`）；R1 `issue-31-c1-r1.md` 的 `Verdict: BLOCKING`（`28ad159d…f9f8c`）保留不覆寫 | `f7c46e0` | `7eaa55c`、`2eafb02` | `a9a8b71` |
| #32 VAL-3 | `audit/issue-32-c1-alt.md`（`VERDICT: CLOSURE`；事件 40；`f866154b…11aa`），本 cycle 唯一一次 Alternate；R1 `issue-32-c1-r1.md`（PASS，`df9cc18d…1a74`）與 R2 `issue-32-c1-r2.md`（BLOCKING，`a32ef049…dfc57`）保留不覆寫 | `998bf9a` | `97250a8`、`c7a79ac`、`a5c89c2`、`aa42756` | `88f9fdc` |

- 六份 Ticket audit records 的最後一個非空行本 DA 逐一讀過，SHA-256（git blob 與工作目錄相同）等於 run record 與 worklogs 所記。三份 worklog 在 HEAD 的 SHA-256 等於事件 21、27、42 所記（`43b5f24c…dcadf83`、`4a39d0c5…ae08`、`c4812900…2674`）。
- 三個 subject、SIA 的 BASE 與 HEAD、`284e33b`、`873e37a` 都是 HEAD 的祖先（`git merge-base --is-ancestor`）。`git diff --name-only 998bf9a..HEAD -- src tests experiments` 為空：最後一張 Ticket 的 audit subject 之後沒有非 record delta。VAL-1 的三個模組與測試自 `5633e86`、VAL-2 的 `sources/`、`rule2.py` 與測試自 `f7c46e0` 都沒有 delta；`validator/__init__.py` 在 `5633e86` 之後的 21 行新增、6 行刪除是 VAL-2、VAL-3 授權的延後載入匯出（#30 C-5；R-32-11、R-32-18），SIA 範圍 4 對整合後全檔重新核對。
- `0728af4..HEAD` 的非 record delta 只有 11 個檔：`sources/__init__.py`、`sources/fuel.py`、`validator/results.py`、`rules.py`、`status.py`、`rule2.py`、`rule5.py`（新增）、`validator/__init__.py`（修改）、3 個新測試檔；與 BASE 已有的測試檔沒有交集。
- #32 的 closure 是唯一一次 Alternate Review 對 R2-32-01 與 R-32-1～27 的 closure 判斷；其依賴的契約語義由 escalated DA 的第 10 節寫定。本 DA 不重新分類它。

**SVAL-AC1：PASS。**

### 3.3 跨 Ticket invariants 與整合行為

| # | Invariant | Evidence | 判定與限制 |
| --- | --- | --- | --- |
| I-1 | 四條規則的每一條 RuleResult 回傳路徑都經 `results.make_rule_result`（RR-1），回傳前以 `plan.validate_rule_result` 自我核對（DD-VAL-4）；原因代碼與指引只有 `plan` 的一份表（TB-2） | 本 DA 搜尋：`rules.py:129/149/174/177/179`、`rule2.py:273/280/283/287/292/296`、`rule5.py:711/713` 都呼叫 `make_rule_result`；`results.py:104` 呼叫 `validate_rule_result`。SIA SVAL-AC2 | 成立 |
| I-2 | 計畫狀態與推薦與 CON-2 的 V-11、V-12 一致；出發時間依時刻比較，`rank_key` 只供比較（CL-VAL-1） | SIA P1（48 份完整 PlanResult 通過 `validate_plan_response`，竄改 `plan_status` 的 48 份全被 V-11 拒絕）、P2（六種輸入順序）、P3（小數第 21 位才不同的出發時間；唯一的 `rank_key` 呼叫在 `status.py`） | 成立（合成候選） |
| I-3 | VAL-2 的油量 → 規則 2 → 規則 5 的值集合相容：規則 2 只依未取位的清單判定（FU-7）；規則 5 的公升與百分比取自同一個 FuelPlan 的 DF 字串（R5-1） | SIA P1、P5（producer 的五種缺漏情境，規則 2 都不是 PASS；虛構的 `999.9 公升` FAIL）；R2 的 1,584 組 producer matrix | 成立。例外：R2-31-01（第 4 節），是拒絕，不是 PASS |
| I-4 | Fail closed：缺 Profile、缺營業時間、ETA 未知是 UNKNOWN；FAIL 先於 UNKNOWN；不預設滿油（0% 出發從 0 開始）；規則 4 沒有來源不是 PASS；不合格的輸入是明確錯誤 | SIA SVAL-AC3、P1、P4（63 個 malformed 入口全部拒絕，沒有 PASS）、P5 | 成立（合成輸入與程式路徑範圍） |
| I-5 | 錯誤的衛生：固定訊息、不回顯輸入、沒有例外鏈（DD-VAL-3、DD-CON-2） | SIA P4（每例檢查 synthetic sentinel 不出現、`__cause__`／`__context__` 為 `None`） | 成立 |
| I-6 | 匯入限制與延後載入（DD-VAL-2、E-9、#30 C-5）：`validator` 不載入 `planner`、LLM client、HTTP、`sources`、`routing`、`routes`、`pace`、`ingest`；`sources/fuel.py` 只匯入允許的模組 | SIA §4 的 AST、四個 isolated 子行程、23 個延後名稱的 identity；本 DA 的探測（第 3.4 節） | 成立（受審 source）。E-9 的字面指令在未安裝 package 的環境 exit 1（SIA §4 如實記載），以 `-I` 加上明確 `src` 路徑的等效探測滿足其意圖 |
| I-7 | 規則 5 的不變條件 INV-V、INV-R、INV-D、INV-J、INV-T 與取代關係（10.8） | escalated DA 第 10.4 節的論證；Executor 表 A（47 列、63 例）、表 B（8,640 組）、表 C（2,000 組）；Alternate 的獨立參考實作（60,000 組）與 18,000 組模板；SIA P6（600 組）、P7（11 個定向探測） | **論證＋有限的執行證據，不是窮舉驗證**（L7、NV-ALT-32-04）。依 CL-PLN-4 的正式模板組裝屬 PLN-6，尚未實作 |
| I-8 | 範圍：§6.0 不得修改的路徑（`plan/`、`validator/rule3.py`、`tests/test_rule3.py`、`contracts/`、`ingest/`、`pace/`、`experiments/`、`routing/`、`routes/`）與既有測試都沒有變更；FM-6 不受影響 | 本 DA 的 `git diff --stat 0728af4..HEAD`（空）與 FM-6 雜湊（第 7 節）；SIA §2、§4 | 成立 |
| I-9 | 用語（E-7）：沒有 P90 或百分位、官方警特報、已驗證、優於 Google Maps 等宣稱 | 本 DA 限定在 `src/moto_copilot/validator/`、`sources/` 的搜尋：唯一命中是 `rules.py:4` 的否定句「it is not a percentile」；SIA §4 對 11 個檔與三份 worklog 的掃描 | 成立 |

**整合行為。** SIA P1 以合成的來回路線目錄與真實的 `pace.compute_eta` 產生 ETA，經 `compute_fuel_plan` → 規則 2，與規則 1、4、注入的規則 3（只以 RR-1 結果注入，沒有假裝 W-VAL-R3 已實作）→ ST → TX-EXPL／DF 組成的模板 → 規則 5 → RuleResult／Rule5Attempt → CON-2，48 組全部一致。這是 SPEC-VAL 介面之間的相容性證據；**不是** PLN 的正式組裝、候選迴圈、重新規劃或 ACQUIRE 流程的證據，也不描述產品在真實路線、真實配速行程、真實加油站或真實 Planner 文字上的表現（第 8 節）。

### 3.4 本 DA 在 HEAD `b5d78b8` 親自執行的 gates 與探測

| 指令／檢查 | 結果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q -rxX -p no:cacheprovider` | **8403 passed in 139.22s**，exit 0；沒有 xfailed／xpassed／skipped 的摘要行（Python 3.11.2）。等於 SIA 的兩輪 8403 與事件 39 的 8403 |
| `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`data contracts v0.3`；四項都 OK |
| `git ls-files` 中 `data/` 開頭、`.gpx`、`.fit`、`.key`、`.env`（含變體）的路徑計數（只比對路徑字串，只印數量） | 0 |
| `git diff --stat 0728af4..HEAD` 對 `contracts`、`ingest`、`pace`、`plan`、`validator/rule3.py`、`tests/test_rule3.py`、`experiments`、`routing`、`routes`、`pyproject.toml`、`CLAUDE.md`、`AGENTS.md`、`.claude`、Bindings、`PKG/` | 空 |
| `python -I -c`（只加入 `src`）：匯入 `moto_copilot.validator` 並取用 `__all__` 的 28 個名稱 | `sys.modules` 中的 `moto_copilot` 模組只有 `contracts`（經 `plan`）、`plan`、`validator` 的子模組；沒有 `sources`、`routing`、`routes`、`planner`、`anthropic`、`openai`、HTTP 或 socket／ssl 模組 |
| AST：`validator/*.py`、`sources/*.py` 的非標準函式庫匯入 | `validator` 只匯入 `..plan`（含 `plan.schema`、`plan.texts`、`plan.display`）與自己的模組；`fuel.py` 只匯入 `..contracts.validate` 的 `checkpoint_arrival`、`..plan`、`..plan.schema`（DD-VAL-2） |
| R2-31-01 的重現（`tests/test_sources_fuel_val2.py` 的合成 helper，tank 20、consumption 5、start 100） | `reserve=5e-324`：`reserve_l == 0.0`，`judge_rule2` 拋出固定的 `ValueError: computation plan reserve_l must be a finite number greater than 0`；`1e-320`、`20` 的對照例 PASS（`R2_FUEL_OK`）。與 R2 §3、SIA P5 相同 |
| FM-6 的 16 個檔與 `experiments/e1_lite/ANALYSIS_PLAN.md` 的規則 T SHA-256（`git show HEAD:<path>`，CR LF 換成 LF） | 17 個值都等於 `decision-20261120-e1-freeze-preparation.md` §1.2 的參考值（第 7 節） |

## 4. R2-31-01 與其他 Ticket findings 的處置

SIA 依既有 disposition 保留 R2-31-01，並要求本 record 明列。本 DA 同意 R2 與 SIA 的分類（Low／non-blocking），不重新分類。依治理 §1.2，non-blocking finding 產生的後續事項在 acceptor 接受並授權前只是 tracked items；**本 phase acceptance 不授權任何程式或測試的修改**。

| 項目 | 內容 |
| --- | --- |
| 事實 | FU-8 允許 0 ＜ `reserve_pct` ＜ 100。`reserve_pct` 是極小的正數（subnormal，例如 `5e-324`、`1e-323`）時，`sources/fuel.py` 以精確值算出正的保留油量，匯出成 `float` 時 underflow 成 `0.0`；#31 correction 加入的檢查（`rule2.py:206`～`:207`，`reserve_l > 0`）以固定訊息拒絕這個未經修改的 producer 輸出。該 FuelPlan 本身通過 CON-2 |
| 對 SVAL-AC 的判定 | **不是 SVAL-AC 的未完成部分。** 結果是明確錯誤，不是 PASS、不是預設值、沒有預設滿油（SVAL-AC3 成立）；不涉及 RuleResult 的建立或 V-11／V-12（SVAL-AC2 成立）。它是 FU-8 數值範圍極端邊界上的已知不一致：**不能主張「`compute_fuel_plan` 的每一個合法輸出都被 `judge_rule2` 接受」**（#31 worklog §12.3 的更正維持） |
| 產品路徑上的後果 | SPEC-PLN EV-8：任何候選的任何一步拋出例外，該輪停止，結果是 `evaluation_failed`（CL-PLN-2）。所以騎士的 Profile 寫入這種 `reserve_pct` 時，規劃以評估失敗結束，不會產生錯誤的 PASS。PD-PRO 的範圍（0 ＜ x ＜ 100）與 FU-8 相同，沒有排除這些值。這是 fail-closed 的結果，本 DA 不要求 PLN 另外處理 |
| Disposition | **Tracked item TI-VAL-RSV-1**（取代「owner Orchestrator、修正需另行授權」的開放式敘述，內容如下）；不阻擋 phase acceptance，不開新 cycle，不延長任何 cycle |
| TI-VAL-RSV-1 的內容（寫定，現在不執行） | 修正的方向由本 DA 現在寫定，不留給之後重新設計：**在 producer 端 fail closed**——`compute_fuel_plan` 在匯出的 `reserve_l`（`float`）不是 ＞ 0 的有限數時，依 FU-8「不合格是錯誤（不是 UNKNOWN）」以固定訊息拒絕（與既有的 FU-8 錯誤同一類），使「producer 的每一個成功輸出都被 `judge_rule2` 接受」成立；`rule2.py` 的 `reserve_l > 0` 檢查維持不變，仍以固定訊息拒絕手改的 0／負數 computation；判定仍只依未取位的清單；新增以未修改的 producer 輸出（`reserve_pct = 5e-324`）驗證的回歸測試。理由：consumer 只拿到取位後的 `float`，無法可靠區分「合法的 underflow」與「手改的 0」；producer 握有精確值，在那裡拒絕是唯一不需要放寬 consumer 檢查的做法。這是 FU-8 操作定義的收窄（治理 §5.3 第 2 類，`reserve_pct` 的下限不是 acceptor 的裁決，DESIGN 的安全保留油量語義不變），在 trigger 成立、由 DA 在 SPEC-VAL 內 derive 修訂 Ticket 時才生效 |
| Trigger（任一成立） | (a) 之後有任何 Ticket 修改 `sources/fuel.py` 或 `validator/rule2.py`——併入那張 Ticket；(b) 任何 derivation 要求 `compute_fuel_plan` 與 `judge_rule2` 的「成功輸出必被接受」作為其依賴的性質（例如 E2 Oracle 或 PLN 的整合測試以任意合法 `reserve_pct` 產生輸入）；(c) acceptor 要求 |
| Owner／required authority | **Design Authority**（derive 修訂 Ticket；數值範圍的設計）。**Orchestrator** 保存並在 PLN-3、PLN-4 的派工中傳遞「不得主張 producer 輸出必被接受；這類 `ValueError` 依 EV-8 成為評估失敗」。實作由獲派的 Executor 依該 Ticket 進行，Formal 下有自己的 audit。在 trigger 成立前單獨進行時，屬 non-blocking finding 的後續事項，需 **acceptor** 接受並授權（治理 §1.2） |

其他 Ticket 層級的 findings：R1-31-01、R2-32-01 已 RESOLVED；N-ALT-32-01 已在 #32 worklog §16.2 更正；QDA-ALT-32-01 與 C-18 已由 escalated DA 第 11 節處置（L8、L9、TI-VAL-U4，不改產物）。SIA 沒有新的 finding。

## 5. 分配到的 AB 部分與累積 evidence（`derivation-spec-val.md` §7、§8）

依 OC-1 §3.2，任何一項 AB 的 PASS 須所有分配到它的 derived Spec AC 都結案、證據都存在；SPEC-VAL 單獨不能使任何 AB 整體 PASS。

**Spec 層級 AC（derivation §8.1）：**

| Spec AC | 狀態 | Evidence 與限制 |
| --- | --- | --- |
| SVAL-AC1 | **PASS** | 第 3.2 節；SIA SVAL-AC1、§5.1 |
| SVAL-AC2 | **PASS** | 第 3.3 節 I-1、I-2；SIA SVAL-AC2、P1～P3 |
| SVAL-AC3 | **PASS（合成輸入與程式路徑範圍）** | 第 3.3 節 I-4；SIA SVAL-AC3、P1、P4、P5。R2-31-01 是拒絕，不是 fail open（第 4 節）。規則 5 依其明定的樣式邊界判定（L1～L9），不宣稱擋下說明中的所有錯誤（R5-6） |
| SVAL-AC4 | **PASS（受審 source）** | 第 3.3 節 I-6、I-8；第 3.4 節；SIA SVAL-AC4。E-9 的字面指令在本環境無法執行，以等效探測滿足（I-6） |
| SVAL-AC5 | **PASS** | 第 3.3 節 I-9；SIA SVAL-AC5 |

**分配的 AB 部分（derivation §7）：**

| AB | SPEC-VAL 分配部分 | 分配部分的狀態 |
| --- | --- | --- |
| AB-6 | 依出發油量逐段檢查油量的計算與規則 2 | **自本 record 起完成（合成範圍）**。加油站資料與營業時間的取得（G-SRC，#31 C-11、TI-RTE-SRC-1）、加油安排的提出與重新規劃（SPEC-PLN）、封路情境的來源標示不在本分配。**AB-6 不是 PASS** |
| AB-7 | 規則 1、2、4、5 的判定與原因代碼；計畫狀態；候選排序；代表性失敗候選；評估完整性的紀錄；`validator` 的匯入限制測試 | **自本 record 起完成（合成範圍）**。規則 3 的判定與原因代碼（W-VAL-R3，BLOCKED，acceptor）、重新規劃與無可行解說明的組成（SPEC-PLN）不在本分配。**AB-7 不是 PASS** |
| AB-10 | NFR1：規則 5 的可追溯檢查；NFR4：缺 Profile、缺營業時間、ETA 未知時是 UNKNOWN，不補值 | **程式與合成 evidence 具備**，能主張的範圍是 INV-V、INV-R、INV-D 與 L1～L9；INV-T 不是窮舉。真實道路名稱、加油站名稱、Planner 文字上的表現 **NOT VERIFIED**。NFR2、NFR5 不在本分配。**AB-10 不是 PASS** |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance | **自本 record 起完成。** Release gate、SPEC-CON 與其他 Spec 的同類條件不在本分配 |

## 6. 跨 Ticket 的 tracked items 與承接

下列都**不是已完成的項目**，也不是 SVAL-AC 的未完成部分。依治理 §1.2，follow-up 與 non-blocking finding 的後續事項在 acceptor 接受並授權前只是 tracked items；屬 OC-1 §4.1 授權範圍、由 DA 之後 derive 進某份 derived contract 的，以該 derivation record 的 boundary determination 為據；已寫進 SPEC-PLN Tickets 派工要求的，依既有 derivation 執行。「Required authority」欄寫的是推進該項所需的權限。

| ID | 內容 | 來源 | Owner | Required authority |
| --- | --- | --- | --- | --- |
| TI-VAL-RSV-1 | R2-31-01 的修正方向與 trigger（第 4 節） | 本 record；`audit/issue-31-c1-r2.md` §3 | DA；Orchestrator 傳遞 | DA derivation（trigger 成立時）；單獨進行時 acceptor |
| TI-VAL-U4 | U4′ 的收緊；trigger：R-32-RTE-2 發現可用而不滿足 U4′ 的真實引擎名稱（在以它產生顯示的說明之前）、之後修改 `rule5.py` 步驟 3 的 Ticket，或 acceptor 要求。**現在不執行** | `decision-20261121-issue32-qda.md` §11.1 | DA | DA derivation；trigger (c) 是 acceptor |
| L1～L9 | 規則 5 的已明定限制：L1～L5 已在 `rule5.py` 的模組說明；L6、L7 由 G-DOC 寫入（R-32-DOC-2）；L8、L9 由 G-DOC 寫入，`rule5.py` 的模組說明在下一次修改它的 Ticket 中補上（R-32-DOC-3）。不得寫成「說明中的所有數字或道路都已驗證」 | 同上 §10.4、§11.4 | DA（G-DOC derivation）；Orchestrator 傳遞 | DA derivation |
| INV-T（不是窮舉） | 全稱敘述只由 DA 的論證與有限集合的執行支持；任何文件、報告或之後的 audit 不得記為窮舉驗證或「固定模板一律 PASS 已證明」 | 同上 §10.4；R-32-SIA-1 | DA（G-DOC）；SPEC-PLN SIA 核對 CL-PLN-4 的實作 | DA |
| R-30-PLN3-1、R-30-PLN4-1、R-30-PLN6-1；#30 C-6、C-7 | 推薦與排序只用 `validator` 的函式、`rank_key` 只比較；終點 ETA；完整候選 | `decision-20261121-issue30-qda.md` §3；run record §8.1 #30 | Orchestrator 傳遞；PLN-3／4／6 Executor | 既有 SPEC-PLN derivation；介面變更 DA |
| #30 C-4；#31 C-4 | DF-1 分鐘顯示、負油量與 3.96 顯示為 4.0：判定與顯示分離 | run record §8.1 | DA（文字契約）；G-APP、G-DOC 知悉 | DA |
| #31 C-2、C-10、C-12 | `checkpoint_labels` 的建立；完整的路線／ETA 核對在上游；重新規劃以 `compute_fuel_plan` 重算、不手改 | run record §8.1 #31 | Orchestrator 傳遞；PLN Executor | 既有 derivation；介面 DA |
| #31 C-11 | FU-6 的營業時段由 G-SRC 提供；真實加油站資料 | 同上 | DA（G-SRC derivation） | 真實資料與網路請求 **acceptor** |
| R-32-PLN5-1／2 | EXPLAIN 提示的數字、名稱、分隔要求；效果沒有以真實 API 驗證 | `decision-20261121-issue32-qda.md` §4.2、§10.6 | Orchestrator 傳遞；PLN-5 Executor | 既有 derivation；真實 API **acceptor**（W-PLN-LIVE） |
| R-32-PLN6-1～5（含 CL-PLN-3／4） | 模板只用 TX-EXPL 與 DF；`mask_names` 的來源；S3／S3r、S4 標籤；固定模板 FAIL 是程式錯誤；整合測試的組合 | 同上 §4.2、§8.6、§10.6 | Orchestrator 傳遞；PLN-6 Executor；SPEC-PLN SIA 核對 | 既有 derivation；介面 DA |
| R-32-KB-2、R-32-KB-3（KB-1 已取代） | 詞彙表與出發錨點名稱滿足 U1～U4 與 U4′ | 同上 §10.6、§11.4 | DA（G-KB derivation） | DA；內容的取得依既有 acceptor boundary（A-7） |
| R-32-SRC-2、R-32-SRC-3（SRC-1 已修訂） | 加油站名稱的合格判斷；不滿足 U4′ 的名稱不得原樣保留 | 同上 | DA（G-SRC derivation） | DA；真實資料 **acceptor** |
| R-32-RTE-1、R-32-RTE-2 | 第一次取得真實引擎輸出時記錄名稱分類與「可用而不滿足 U4′」的數量 | 同上 | DA（SPEC-R1 NV-1 的 derivation） | 第一次真實取得 **acceptor** |
| R-32-DOC-1～3 | 規則 5 的說明與限制的文字 | 同上 | DA（G-DOC derivation） | DA |
| R-32-SIA-1、R-32-SIA-2 | SPEC-VAL 部分**已由 SIA 完成**（§5.2、§7）；SPEC-PLN 部分（CL-PLN-4）留給 SPEC-PLN SIA | 同上 §10.6、§11.4 | SPEC-PLN SIA（Orchestrator 派工） | — |
| W-VAL-R3 | 規則 3 的 RuleResult 與 WeatherSegment（SB-3、SB-4、SB-5） | `derivation-spec-val.md` §5 | DA（前提成立後 derive） | **acceptor**（RB-3 授權碼、C3 的執行指示） |
| G-DOC 的已知行為 | 第 4.5 節「起點的加油站」、單一平均油耗、折線距離；R2-31-01 在產品路徑上是評估失敗 | `derivation-spec-val.md` §4.5；本 record 第 4 節 | DA（G-DOC derivation） | DA |

## 7. 對 E1 Lite 與 FM-6 的影響

**沒有影響。** FM-6 的 16 個檔（`ingest/`、`pace/` 下全部 `.py`，`contracts/` 的四個檔，`experiments/e1_lite/` 下全部 `.py`）與分析計畫 `experiments/e1_lite/ANALYSIS_PLAN.md` 在 HEAD 的規則 T SHA-256 都等於 `decision-20261120-e1-freeze-preparation.md` §1.2 的參考值（第 3.4 節）；`git diff --stat 0728af4..HEAD` 對這些路徑為空。SPEC-VAL 的新程式只在 `validator/` 與 `sources/`，不在 FM-6 範圍內；`ingest`、`pace`、`contracts`、`experiments/e1_lite/` 不匯入它們（`validator`、`sources` 的匯入方向是它們匯入 `plan` 與 `contracts.validate`，不是反向）。E1 的凍結（FM-20261120-01）不因本 record 改變。

## 8. Boundary 的事實陳述

- **在 OC-1 boundary 內**（`derivation-spec-val.md` 第 3 節；`derivation-spec-pln.md` 第 3 節）。SIA 第五範圍判定 traceability 與 boundary 符合，沒有 boundary finding；本 run 中所有 CL-VAL 都由 DA 記為治理 §5.3 第 2 類，不改變 accepted 語義。
- **§8.2 的項目都不在本接受內、不記為已涵蓋**：規則 3 的判定（W-VAL-R3）；暮光終、加油站、路況的取得（G-SRC）；候選迴圈、重新規劃與結果組裝（SPEC-PLN）；真實資料上的表現。另外：PLN-6 依 CL-PLN-4 的正式模板組裝與 EXPLAIN 輸入、PLN-5 的提示、規則 5 不通過時不顯示狀態的產品顯示鏈、G-KB／G-SRC 的名稱來源、Streamlit 的呈現。
- **Phase acceptance 不是真實資料上的驗證。** 本 record 的每一項判定都只依合成資料、程式閱讀與離線測試；沒有讀取私有資料，沒有真實 API、真實路線請求或真實加油站資料。任何數字都不是 E1 Lite 或 E2 的結果。
- **全 boundary 的涵蓋核對未到期。** SPEC-VAL 不是 OC-1 最後一份未結 Spec（SPEC-CON 的 SIA 與 phase acceptance 待進行，SPEC-PLN 的 Tickets 未開始，G-SRC、G-KB、G-APP、G-ING、G-E2、G-DOC 等未 derive，W-VAL-R3 等 BLOCKED）。依治理 §4.7，全部 derived Specs 的分配涵蓋核對由同一 OC-1 最後一份未結 Spec 的 SIA 進行；本 record 不作這項核對，也不宣稱 OC-1 的 acceptance boundary 已被涵蓋。
- **與 SPEC-CON 的關係。** SPEC-VAL 依賴 SPEC-CON 的 `plan/`（CON-1、CON-2 已結案）。SIA 與本 record 只證明 SPEC-VAL 與 `plan/` 的介面相容；**SPEC-CON 的 SIA 與 phase acceptance 仍待進行**，本 record 不代為宣告 SPEC-CON 已接受。若 SPEC-CON 的 SIA 之後導致 `plan/` 的修改，影響 SPEC-VAL 的部分依治理 §3.8 由相應 authority 判定審後驗證。

## 9. NOT VERIFIED、NOT RUN

| ID | 事項 | 狀態 | Required authority |
| --- | --- | --- | --- |
| NV-VAL-REAL | 真實 GPX、保留行程、Profile 分布、暮光終、天氣、路況、加油站名稱與營業時間、路線引擎的道路名稱上的表現（NV-30-03、NV-31-02、NV-R2-31-02、NV-32-02、NV-R2-32-02、NV-ALT-32-03 的真實資料部分） | **NOT VERIFIED** | **acceptor**（RB-7 的逐路徑授權、網路請求的指示；RB-3）；之後的來源與介面屬 DA（G-SRC、G-KB、SPEC-R1 NV-1） |
| NR-VAL-API | 真實 Planner 文字與 `claude-sonnet-5-5` 的行為、EXPLAIN 提示的效果、Demo、正式 E1 Lite／E2 | **NOT RUN** | **acceptor**（RB-4 支出；正式實驗的指示）。不以合成模板或 mock 代替 |
| NV-VAL-PLN | PLN-5／PLN-6 的正式組裝、`mask_names` 的來源、規則 5 的顯示鏈、G-APP | **NOT VERIFIED**（尚未實作） | **DA**（既有 SPEC-PLN derivation 與之後的 derivation）；Orchestrator 派工；SPEC-PLN SIA |
| NV-ALT-32-04 | INV-T、INV-J、INV-V、INV-R 的全稱敘述與所有 Unicode A4 情形 | **NOT VERIFIED by exhaustive execution**；有限 evidence 見第 3.3 節 I-7 | **DA**（論證與 assurance 的處置，即本 record：不要求窮舉，限制如實揭露） |
| NV-MUT-VAL | 三張 Ticket 的 Executor 突變腳本與完整輸出只在 Executor 的 scratchpad（NR-30-01、NV-31-03、NV-32-04、NV-R2-32-04、NV-ALT-32-02） | 未由 Reviewer 或本 DA 重做 | Executor／Orchestrator（資訊）。SIA 與本 record 的判斷不依賴它們 |
| NV-ISSUE-VAL | GitHub 上 Issues #30～#32 的現況與原文位元組的雜湊 | **NOT VERIFIED by this DA**（沒有原文檔、沒有呼叫 GitHub）；SIA §4 以重建的原文核對 | **Orchestrator** |
| NV-PY | evidence 只在 Python 3.11.2（Windows）上取得 | 其他版本與平台 **NOT RUN** | Orchestrator 追蹤；DA 在 G-DOC 決定文件寫法（同 SPEC-RTE 的處置） |

## 10. 是否改變 accepted 語義、boundary、authority、escalation

**是否改變 accepted 語義：否。**
- 本 record 只依既有 evidence 判定 SPEC-VAL 的 phase acceptance；沒有修改 OC-1 的 intent、scope、constraints 或 acceptance semantics，沒有修改 SPEC-VAL 的 AC、invariant、gate 或 CL-VAL-1～15。
- TI-VAL-RSV-1 寫定的是 trigger 成立時的修訂方向（FU-8 操作定義的收窄，治理 §5.3 第 2 類），**現在不生效**；目前的 FU-8、`fuel.py` 與 `rule2.py` 都維持原狀。
- 沒有新增 Must 或 Should，沒有恢復已接受的 Scope Reduction，沒有修改 OC-1 的 acceptance boundary。沒有豁免任何 audit 或 gate；沒有 defer 任何 blocking finding；沒有改變高風險類別（VAL-1～VAL-3 的 H-4 標示維持）或 assurance 要求。

**Boundary：在 OC-1 boundary 內**（第 8 節）。

**需要 acceptor：** phase acceptance 本身不需要（治理 §2.1、§3.8 屬 DA）。本 record 沒有需要 acceptor 回答的問題。之後的路徑需要的 acceptor 動作是：W-VAL-R3 的前提（RB-3 授權碼、C3）；真實資料的任何讀取（RB-7）；真實 API 的支出（RB-4）；TI-VAL-U4／TI-VAL-RSV-1 若要在 trigger 之前單獨進行；push 與合併（RB-1）。只供知悉、不需要回覆的事項沿用 `decision-20261121-issue32-qda.md` §10.7 與 §11.5：Planner 的說明會更常被拒絕而只顯示固定模板；道路名稱不能安全顯示時說明不列「主要道路」；L1～L3、L8、L9 的限制。本 record 不代行其中任何一項。

**Escalation：沒有**（第 2 節第 7 點）。

## 11. 狀態（分開陳述，治理 §3.8）

- **SPEC-VAL phase acceptance**：**接受**（本 record）。orch-default §7 P10 的兩個條件（SIA closure、DA phase acceptance record 引用之）自本 record 起都存在。
- **SPEC-VAL 的 Spec completion**：Spec 層級的 completion predicates 由 Orchestrator 依 record 核對；本 record 不代為宣告 run 的狀態更新。
- **SPEC-CON**：SIA 與 phase acceptance **未進行**；本 record 不涵蓋。
- **AB-6、AB-7、AB-10**：**不是 PASS**。**AB-13**：只有 SPEC-VAL 的部分完成。
- **E1 Lite、E2**：**NOT RUN**；E1 的凍結狀態不因本 record 改變。
- **Run completion**（`run-20261120-oc1-run4`）：本 record 不宣告。
- **OC-1 completion**：**未完成**。
- **Release authorization**：沒有。合併進 `main` 由 acceptor 進行（RB-1）。
- **Issues #30～#32**：本 record 不變更。

## 12. 受影響的 work items 與 evidence

- run record §5 frontier 第 13 列（各 Spec 的 SIA → DA phase acceptance）的 SPEC-VAL 部分、事件 45：本 record 是其 phase acceptance。
- PLN-3、PLN-4、PLN-5、PLN-6（#35～#38）：承接第 6 節的 R-30-\*、R-32-PLN\*、#30／#31 的 concerns，以及 TI-VAL-RSV-1 的傳遞事項；PLN-3 依賴的 VAL-1、VAL-2 與 PLN-6 依賴的 VAL-3 自本 record 起都屬已 phase-accepted 的 Spec。
- SPEC-CON 的 SIA：可以照常進行，不受本 record 影響。
- 之後 derive 的 G-SRC、G-KB、G-DOC、SPEC-R1 NV-1 的處理、W-VAL-R3：承接第 6 節的 tracked items。
- **Completion report（交 acceptor）**：第 9 節中 required authority 含 acceptor 的各項；第 10 節的知悉事項。

## 13. 執行紀錄

本 DA 讀了：root `CLAUDE.md`；`.claude/agents/gov-design-authority.md`（派工時載入）；Bindings m3 全文；治理 §1.2、§2.1、§2.4、§2.5、§3.6、§3.8、§4.7、§5.3；orch-default v2.2 §6～§8；OC-1 全文；`derivation-spec-val.md` 全文；`derivation-spec-pln.md` 第 1～3 節、EV-\*、PD-PRO 與第 13 節；`derivation-spec-con.md` 的章節結構與第 13 節；`decision-20261121-issue30-qda.md` 全文；`decision-20261121-issue32-qda.md` 第 1～9 節、第 10.1～10.4 節、10.5 的要求表（R-32-14～27）與表 A 的前 16 列、第 10.6～10.10 節與第 11 節（表 A 其餘列與表 B～E 沒有逐列重讀，依 Alternate Review 與 SIA 的核對）；`decision-20261117-high-risk-categories.md` 的章節結構與 H-4 相關行；`decision-20261120-e1-freeze-preparation.md` §1.2～§1.3；`decision-20261120-pd5-model.md` 開頭；`audit/spec-SPEC-VAL-c1-r1.md` 全文；`audit/issue-31-c1-r2.md` 全文；`audit/issue-32-c1-alt.md` 開頭與章節結構；六份 Ticket audit records 的最後一個非空行；三份 worklog 的結案節（#30 §11、#31 §12、#32 §16）；run record 全文；`decision-20261120-spec-rte-phase-acceptance.md`（格式）。`decision-20261120-issue29-qda.md` 只核對了雜湊，內容依 SIA 與 run record 事件 12、15 的引用。

執行了：`git rev-parse HEAD`、`git status --porcelain`、`git log --oneline 0728af4..HEAD`、`git merge-base --is-ancestor`（第 3.2 節的各 commit）、`git diff --name-status 44183a0..HEAD`、`git diff --name-only`（`998bf9a..HEAD`、`5633e86..HEAD`、`f7c46e0..HEAD` 的對應路徑）、`git diff --stat`（第 3.4 節所列路徑；`validator/__init__.py`）、`git diff --numstat 284e33b..HEAD`（三份 derivation）、`git diff --quiet 873e37a..HEAD`（`DESIGN.md`、`docs/spec`、`docs/cr`、`docs/requirement`、`docs/ui`、`prototype`）；上列 records 的 SHA-256；第 3.4 節的 pytest、contracts CLI、`git ls-files` 路徑字串計數、`python -I` 匯入探測、AST 匯入清單、R2-31-01 的重現（只用 `tests/` 的合成 helper，在記憶體中執行）、FM-6 與分析計畫的規則 T 雜湊（`git show HEAD:<path>` 的位元組，只計算雜湊，不執行）；限定在 `src/moto_copilot/validator/`、`src/moto_copilot/sources/` 的用語搜尋與 `make_rule_result` 呼叫點搜尋；限定在 `docs/governance/records/` 的標題搜尋。

**一項偏離，如實記錄：** 為了確認 E1 的凍結檔是否存在，本 DA 執行了一次 `ls experiments/freeze`（列出一個目錄的檔名，結果只有 `FM-20261120-01.json`），`experiments/` 不在派工指定的搜尋路徑清單內。這次沒有讀取該檔內容，沒有執行任何 `experiments/` 腳本，它不在 `data/` 之下，不含私有資料；本 record 的判定不依賴它（第 7 節只引用 run record §1 的凍結識別）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env`、任何 GPX、保留行程或憑證，沒有執行 `experiments/` 下的任何腳本，沒有呼叫 GitHub，沒有網路或 API 請求；沒有修改程式、測試、FM-6 的檔案、worklog、Issue、`DESIGN.md`、`docs/spec/`、`docs/requirement/`、`docs/ui/`、`prototype/` 或其他 record；沒有派工任何 subagent。依派工指示不由本 DA commit。

Decision: SPEC-VAL v1 phase acceptance — ACCEPT（引用 SIA closure `audit/spec-SPEC-VAL-c1-r1.md`，subject `44183a0`，Codex，`Verdict: PASS`，SHA-256 `bdd1f8e5…5f17`）。SVAL-AC1～AC5 PASS（合成範圍）；沒有附加條件；R2-31-01 維持 Low／non-blocking，記為 TI-VAL-RSV-1（owner DA，Orchestrator 傳遞；producer 端 fail closed 的方向已寫定，trigger 成立時才生效），不授權程式變更；TI-VAL-U4（DA）、L1～L9（G-DOC）、R-30-\*、R-32-\* 有 owner；INV-T 不是窮舉；AB-6、AB-7、AB-10 不是 PASS（W-VAL-R3 BLOCKED，acceptor）；真實資料、真實 API、PLN 整合 NOT VERIFIED／NOT RUN；FM-6 與 E1 無影響；不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不是 SPEC-CON 的 acceptance、run completion、OC-1 completion 或 release authorization。
