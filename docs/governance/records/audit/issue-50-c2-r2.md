# Issue #50 — cycle 2 R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`，含 §4 boundary、§5 DA 決定 OR-1～OR-9／OF-1～OF-7／EA-\*／BK-\*／AP2-3／DD-E2-4／DD-E2-5、§6.0 共通規則、§6.4 E2-4 範圍與 AC(1)–(9)、§14 clarifications CL-E2-1～CL-E2-11）→ GitHub Issue #50；以及五份契約決策紀錄 `decision-20261127-e2-number-consistency-qda.md`（CL-E2-2、AC(10)）、`decision-20261127-e2-obs-nc-qda.md`（CL-E2-3～5）、`decision-20261127-issue48-qda.md`（CL-E2-6～8、AC(11)）、`decision-20261127-issue50-qda.md`（CL-E2-9、CL-E2-10）、`decision-20261127-issue50-rs-qda.md`（commit `49047c3`，CL-E2-11、AC(12)、K-1 與 K-2） |
| Subject BASE | `9625b9d`（DA 裁決 RS-50-01 與派工紀錄之後；R1 受審版本為 `b8fb07b`＋`9b292d9`，見 `docs/governance/records/audit/issue-50-c1-r1.md`） |
| Subject HEAD | detached HEAD `c152814`（本 worktree `ag50r2`） |
| 實質受審 commit | `edfbffa`（cycle 2 correction：僅變更 `experiments/e2/oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json`、`tests/test_e2_oracle.py`）；`1088a03` 僅更新 `docs/governance/records/worklog/issue-50.md`（§14）；`c152814` 為 Orchestrator record-only commit（`docs/governance/records/run/run-20261127-oc1-run7.md`） |
| Audit kind | **R2 closure review, cycle 2（不是全新全面審查，也不是 Spec Integration Audit）** |
| Role | `primary_reviewer`（agy，Bindings m8 首選，見 run record 事件 30） |
| 日期 | 2026-11-27 |
| 高風險類別 | **H-3**（E2 的 Oracle，判定 3.3 第 2 項；策略的陳述與獨立性的宣稱，判定 3.3 第 4 項） |
| 派工事件 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 **46** |

## 1. Assurance：independence 與 model diversity 分開陳述

| Independence property | 本次滿足方式與證據邊界 |
| --- | --- |
| Independent context | 本次為以 `--new-project` 啟動的全新 agy 對話，未繼承 Executor、Design Authority 或 R1 對話的推理脈絡；worklog（§14）與 Executor concern（C-9）皆視為待驗證主張，自行從磁碟檔案、`git diff 9625b9d..edfbffa`、契約決策紀錄與測試形成獨立判斷，未派工任何 subagent |
| Verifiable binding | agy 為 Bindings m8 生效後（run record 事件 30）之首選 `primary_reviewer`，本次派工記於 `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 46。**本 Reviewer NOT VERIFIED，pending dispatcher**：本次派工之全程實際 model／effort、工具與存取紀錄及本 record 原樣搬移 SHA-256，依 Bindings §3.3 (3) 與派工說明於本 Reviewer return 後由 dispatcher 核對並寫入 run record；本 Reviewer 未讀取 worktree 以外之 transcript 或外部紀錄 |
| Autonomous access | 在本 worktree 內自行讀取 `experiments/e2/oracle.py`、`tests/test_e2_oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json`、契約與決策紀錄、R1 record、worklog §14、run record 與 git 歷史／diff；自行執行前景目標 pytest、FM-6 指紋、AST 與 `-I` 隔離匯入閉包、確認案例核對、E-7 用語掃描、私有資料閘門，並於 agy scratch 暫存目錄執行 11 項針對新檢查的獨立突變測試；嚴守私有資料與禁網禁令 |
| Self-written record | 本檔由本 Reviewer 自行以寫檔工具建立；為本 worktree 內唯一新增檔案，未修改、stage 或 commit 任何其他檔案 |

**Model diversity：** Executor 的實際 model 依 run record 事件 45 所載 dispatcher 觀測為 `claude-opus-5-5`／`high`（agentId `a6c51bd08055195e3`，共 205 則；本 Reviewer 僅引用已追蹤之 run record，未查驗外部 transcript）。本 Primary 為 agy（Gemini 4 Neon (Medium)），惟本次派工之實測 binding 尚待 dispatcher 於 return 後核對，故本 record 陳述：**no model diversity claim**。

## 2. R2 closure 判定：R1-50-01、K-1、K-2、AC(12) 與 CL-E2-11 (a)–(c)

| 項目 | 狀態 | 核對證據（`file:line` 與指令結果） |
| --- | --- | --- |
| **K-1**（CL-E2-11 (c) 拒絕非空欄位） | **Resolved** | `experiments/e2/oracle.py:328-356`：於 `ea1_violations` 當 `outcome == "no_answer"` 或 `outcome == "refusal" and a.get("no_answer_kind") == "model_refusal"` 時呼叫 `_empty_answer_violations`。逐一核對 `EMPTY_NULL_FIELDS`（`plan_status`、`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at`、`civil_dusk_at`、`explanation` 皆須為 `None`）、`EMPTY_LIST_FIELDS`（`refuel_checkpoint_ids`、`refuel_station_names`、`unknown_items` 皆須為 `[]`）與 `rule_results` 四鍵（`"1"`～`"4"` 值皆須為 `None`）；每一違規欄位獨立產出一則不含原值之訊息（`answer.<欄位> is not empty for a no_answer or model_refusal answer (CL-E2-11 (c))`）。宣告式拒答（`outcome == "refusal"` 且 `no_answer_kind = null`）不受影響。所有判定入口（`fact_violations`、`question_unknown_handling`、`number_consistency` 經 `_check_answer`；`judge` 直接呼叫；`confirmation_violations` 經 `_input_violations`）皆先執行 `ea1_violations`。獨立突變 M01–M07 全部被抓到（`rc=1`） |
| **AC(12)**（CL-E2-11 (a)、(b)、(c)） | **Resolved** | CL-E2-11 (a)（`oracle.py:286-294`：`no_answer_kind` 為非計畫結果共用子類）與 (b)（`oracle.py:308-315`：`rule_results` 恆為恰含 `"1"`～`"4"` 四鍵之物件、不得為 `null`）完整維持，未變更任何已接受行為；CL-E2-11 (d) 屬 E2-7，不在本範圍。`tests/test_e2_oracle.py:1530-1605` 覆蓋：20 組非空欄位參數化測試（`test_ac12_each_non_empty_field_is_refused`）、24 組 `rule_results` 參數化測試（`test_ac12_each_rule_result_value_is_refused`）、空答案接受（含 6 種 `NO_ANSWER_KINDS`）、宣告式拒答不受影響、(a)/(b) 保留、訊息不重複原值、`judge` 拒絕帶內容之 `no_answer`、以及全部 53 個確認案例答案均通過 `ea1_violations`；`test_e2_oracle.py` 測試數由 252 增至 **310**（+58），全數通過 |
| **K-2 與 R1-50-01**（AC(1) 涵蓋檢查） | **Resolved** | `experiments/e2/oracle.py:1229-1250`：`confirmation_coverage_gaps` 新增兩項檢查——(1) 至少一例 `expected_status` 案例之預期違規代碼含 `OR5-DUSK-FAIL`（CL-E2-9 (3)）；(2) 至少一例 `time_invariance` 案例之 `expected.time_invariant` 為 `True` 且 `_has_two_fixed_towns(c["input"])` 為真（CL-E2-10 (iii)，方案 A 範圍內有一路段含兩個鄉鎮各自固定於不同非 `null` PoP 分類）。`tests/test_e2_oracle.py:291-322` 新增三項測試驗證缺任一類（含兩鎮同類、單鎮、預期拒絕、僅 OC52）時皆準確報出缺口。53 個確認案例執行 `confirmation_violations`、`run_confirmation`、`confirmation_coverage_gaps` 皆回傳 `[]`。獨立突變 M08–M11 全部被抓到（`rc=1`） |

## 3. 範圍、無回歸與 H-3 核對

- **變更範圍嚴格符合契約（E-8）：**
  - `git diff --name-only 9625b9d..edfbffa` 恰為 3 個允許檔案：`experiments/e2/oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json`、`tests/test_e2_oracle.py`。
  - `git show --stat 1088a03` 僅修改 `docs/governance/records/worklog/issue-50.md`；`git show --stat c152814` 僅修改 `docs/governance/records/run/run-20261127-oc1-run7.md`。
  - 保護路徑零變更：`git diff --name-only 9625b9d..c152814 -- src app experiments/e1_lite experiments/freeze experiments/e2/ANALYSIS_PLAN.md experiments/e2/bank.py tests/test_e2_bank.py pyproject.toml .gitignore DESIGN.md README.md CLAUDE.md AGENTS.md .claude` 為空，其餘 13 個 fixture 未修改。
- **Fixture 變更與 H-3 人工預期值確認：**
  - 以 Python 比對 `9625b9d` 與 HEAD 之 `tests/fixtures/e2/oracle-confirmation-v1.json`：總數維持 53 例，唯一差異為 `OC29`，僅 `input.answer.explanation` 由 `'合成說明（評分不讀）。'` 改為 `None`（以符合 CL-E2-11 (c)）；`OC29.expected`（`{"violations": null}`）與其餘 52 例完全未變。`oracle.py` 仍無任何寫檔能力，預期值為手寫常值而非由 Oracle 算回。
- **匯入閉包（AB-11、AC(8)、H-3）：**
  - `git diff 9625b9d..edfbffa -- experiments/e2/oracle.py` 零 `import` 變更。
  - AST 核對閉包不變：`oracle` 僅匯入 stdlib 與 `bank`；`bank` 僅匯入 stdlib 與 `moto_copilot.contracts`（含 `freeze_manifest`）。
  - `python -I` 隔離匯入僅載入 `ISO_LOCAL=['bank', 'e2_oracle']` 與 `ISO_PKG=['moto_copilot', 'moto_copilot.contracts', 'moto_copilot.contracts.freeze_manifest', 'moto_copilot.contracts.schemas', 'moto_copilot.contracts.validate']`，無產品模組、無 `anthropic`。
- **FM-6、E-7 用語與私有資料閘門：**
  - FM-6：`code_fingerprint` 16 檔與 `FM-20261120-01.json` 完全一致（`True`），`manifest_violations` 為 `[]`，`E1-AP-v1` 規則 T SHA-256 與清單一致（`True`），清單規則 T SHA-256 為 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`。
  - E-7 用語掃描：`oracle.py` 與 `oracle-confirmation-v1.json` 對禁用詞（`P90`、`percentile`、`百分位`、`警特報`、`Google Maps`）與敏感樣式（`.gpx`、`.fit`、`data/private`、`sk-ant-`）皆為 0 命中。
  - 私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數 **0**。

## 4. Executor 新 Concern C-9 判定

| Concern | 分類 | 判定依據 |
| --- | --- | --- |
| **C-9**（K-2 的 `_has_two_fixed_towns` 要求兩鄉鎮各固定於兩種不同且非 `null` 之 PoP 分類，如 OC51；僅一固定加一全 `null` 如 OC52 不算） | **Within contract**（非 defect，不需 route 至 DA） | 依 CL-E2-10 (iii) 與 `decision-20261127-issue50-rs-qda.md` §3 K-2，涵蓋檢查旨在確保確認案例包含「同路段兩鄉鎮各自固定於彼此不同分類且預期接受」之案例，以直接驗證 CL-E2-10 (i) 取代舊版整段合併規則的核心行為。要求兩個不同非 `null` 分類（`low`、`mid`、`high`，即 OC51）最忠實對應此目的，亦嚴於「固定＋全 `null`」之放寬讀法（通過本檢查之案例集必然同時滿足放寬讀法）；且現行 fixture 同時具備 OC51 與 OC52，涵蓋缺口為 `[]`。 |

## 5. Findings

沒有 **blocking** finding，亦沒有新增 **non-blocking** finding。R1-50-01（Low）已由 K-2 關閉。

## 6. 自行執行的檢查、指令與結果

- **環境備註（pytest 暫存目錄與完整套件）：** 依派工 tool-use notes，所有 pytest 指令皆於前景執行並固定加上 `-p no:cacheprovider --basetemp=<agy scratch 獨立子目錄>`，避免 agy sandbox 對 `.venv/tmp` 呼叫 `os.mkdir` 之 `PermissionError`，亦不在 worktree 留下暫存檔。依派工指示**未執行完整 pytest 套件**（記於 §7）。

| 檢查項目 | 指令／方式 | 實際結果 |
| --- | --- | --- |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pt1 tests/test_e2_oracle.py tests/test_e2_bank.py` | **`957 passed in 11.06s`**（310 + 647），exit 0 |
| 目標測試（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt2 tests/test_e2_oracle.py tests/test_e2_bank.py` | **`957 passed in 11.22s`**，exit 0；無 failed／error／skipped／xfailed／xpassed |
| xfail／skip 掃描 | `Select-String -Path tests/test_e2_oracle.py,tests/test_e2_bank.py -Pattern 'xfail\|skip'` | 空（0 筆命中） |
| Git 歷史與範圍 | `git log --oneline -n 10`、`git diff --name-only 9625b9d..edfbffa`、`git diff --name-only 9625b9d..c152814`、`git show --stat 1088a03`、`git show --stat c152814`、保護路徑 diff | `edfbffa` 僅動 3 個允許檔；保護路徑 0 變更 |
| 完整修正 diff | `git diff 9625b9d..edfbffa` | 全文逐行審閱，與 K-1、K-2、CL-E2-11 (a)–(c) 完全相符 |
| 私有資料閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` | **0** |
| FM-6 與 E1 凍結 | Python 呼叫 `contracts.freeze_manifest`（`code_fingerprint`、`manifest_violations`、`rule_t_file_sha256`） | `FM6_MATCH=True`（16 檔）、`FM_VIOLATIONS=[]`、`E1_AP_MATCH=True`、`FM_SHA256=5fe7160c…829c` |
| AST 與 `-I` 匯入閉包 | Python `ast.parse` 與 `python -I` 隔離載入 `experiments/e2/oracle.py` | 閉包與 R1 完全相同；`ISO_LOCAL=['bank', 'e2_oracle']`、`ISO_PKG=['moto_copilot', 'moto_copilot.contracts', ...]` |
| 確認案例與掃描 | Python 比對 `9625b9d` vs HEAD fixture、執行 `confirmation_violations`／`run_confirmation`／`confirmation_coverage_gaps`、掃描 E-7 禁用詞與敏感樣式 | 53 例僅 `OC29.input.answer.explanation` 改為 `None`；`expected` 不變；三個函式皆回傳 `[]`；掃描 0 命中 |
| 獨立突變測試（M01–M11） | 於 scratch 暫存副本逐一植入 11 項 K-1／K-2 缺陷，執行 `pytest -q -x -p no:cacheprovider`（不改動 worktree） | **11／11 全部被抓到（皆 `rc=1`、`1 failed`）**：M01（略過 `_empty_answer_violations`）、M02（僅檢 `no_answer`）、M03（僅檢 `model_refusal`）、M04（漏檢 `plan_status`）、M05（漏檢 `explanation`）、M06（漏檢 `unknown_items`）、M07（漏檢 `rule_results` 值）、M08（略過 `OR5-DUSK-FAIL` 缺口）、M09（略過兩鎮缺口）、M10（兩鎮檢查接受 `None` 分類）、M11（兩鎮檢查忽略 `expected.time_invariant is True`） |

## 7. NOT VERIFIED／NOT RUN 項目與 required authority

| 項目 | 狀態 | 原因 | Required authority |
| --- | --- | --- | --- |
| 本次派工（事件 46）之 agy binding 實測與存取稽核 | **NOT VERIFIED** | 依 Bindings §3.3 (3) 與派工說明，於本 Reviewer return 後由 dispatcher 核對 agy log、model／effort 與本 record SHA-256 並寫入 run record | Orchestrator（dispatcher） |
| 完整 pytest 測試套件（含其他 Spec 既有測試，E-1／E-5） | **NOT RUN** | 依派工 tool-use notes（Run 6 事件 35 觀測完整套件於 agy shell 會停住），本 Reviewer 僅執行 `tests/test_e2_oracle.py` 與 `tests/test_e2_bank.py`（957 passed）；完整套件結果由 dispatcher 另行於全新 worktree 執行並記錄 | Orchestrator（dispatcher） |
| GitHub Issue #50 線上內文與狀態 | **NOT VERIFIED** | 派工禁止網路與 GitHub 呼叫（離線雜湊已於 R1 核對並與 run record §4 一致） | Orchestrator |
| 真實騎乘資料、私有研究用配速表、真實題庫凍結與 E2 正式執行 | **NOT VERIFIED** | 超出 E2-4 範圍且本 worktree 無 `data/` 與 `.env`（RB-4、RB-7） | acceptor |

Verdict: PASS
