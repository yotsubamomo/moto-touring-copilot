# Issue #29 — cycle 1 R1 independent audit

| 項目 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37a`）→ SPEC-CON v1（`derivation-spec-con.md` §3、§4、§6.0、§6.2、§7、§8；Issue 引用版本 `284e33b`），連同 SPEC-PLN 共用 boundary（`derivation-spec-pln.md` §3、§4.10、§5、§9.2、§12）→ Issue #29（本次 dispatch pack 內文；宣告 SHA-256 `cc7c08a634d04160e48f0902ee55b7f84a2fceb9fcffab4b971359911c09d9df`） |
| Subject | 本 worktree 的 detached HEAD `854707a38af5c9de3bf6eb8b233e9559f80dfc1d`；BASE `482e11abc00caf0823c0723a9fd40e01475f0ffc`。實作 `fe7cddd`，`854707a` 只新增 worklog |
| Audit kind | **Ticket independent audit，R1，cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex；Bindings m3 O-6） |
| 日期 | 2026-11-20 |
| 高風險 | H-2、H-3、H-4，依 `decision-20261117-high-risk-categories.md` §5 核對 |

## 1. Assurance、independence 與 binding 證據限制

| Assurance | 核對與滿足方式 |
| --- | --- |
| (a) Independent context | 本次由 fresh Codex thread 接收 bounded pack；沒有 Executor 對話、推理或前一 reviewer 的 context。自行讀契約、原始碼、全部新增測試、歷史及 diff，worklog 的 PASS、決定與 concerns 都當作待驗證主張。沒有派 subagent，也沒有以 code-review skill 的 self-verification 代替本 audit |
| (a) Verifiable binding | 機制依 Bindings §3.3：派工者核對本次 rollout 的全部 `turn_context`、model／effort／sandbox、存取範圍及 record hash，再記入 **`docs/governance/records/run/run-20261120-oc1-run4.md` §6 本次「派 #29 R1（Codex，fresh，cycle 1）」事件**。但在本受審 HEAD，§6 最後一筆是事件 **9（#28 completion check，line 94）**，尚沒有 #29 實作或本次 dispatch 事件，因此本 record 不能引用不存在的事件編號或宣稱核對已完成。事件 5、7 是 #28 的 binding，不能當成本次證據。此項須由 dispatcher 完成後才可正式採用本 record；見 NV-29-01 |
| (a) Autonomous access | 在本 worktree 自行讀取所需 tracked files、執行 git 檢查與兩次完整 pytest，並執行自己的 sentinel、型別、精度與 malformed-input probes。未讀主 checkout、外部 rollout、私有資料或憑證；沒有網路、API 或直接執行 `experiments/` 腳本 |
| (a) Self-written record | 本檔由本 reviewer 自行寫入指定位置；唯一新增交付檔為本檔。未修改實作、測試、契約、worklog、run record 或 gates；未 stage／commit。派工者依 Bindings §3.3 原樣搬移並核對 SHA-256，不改寫本結論 |
| (b) Models | 本 reviewer 是 **Codex**；有效 mapping 的既有 qualification 為 `gpt-6.1-sol`／`high`，但本次精確 runtime model、effort 與 sandbox 的可採用證據仍須 dispatcher 的 rollout 核對，不能由 reviewer 自述代替。#29 worklog §2 自述 Executor agent `a61fe625e5a03b45b` 為 `claude-opus-5-5`／`high`（138 則的自我觀測）；本 subject 的 Run 4 record **沒有 #29 Executor 的全程核對事件**。Run 4 事件 4、7 的 Opus 證據屬 #28，不挪用。**no model diversity claim**；不是以兩個產品名稱推定本次 model diversity 已被證明 |

依治理 §2.3、§4.6，此處明確區分 reviewer 親自執行的內容證據與 dispatcher 應補的 binding 證據；不讀 worktree 外路徑來補足後者，也不據此虛構合格 binding。

## 2. Findings

### R1-29-01 — SC-1 允許的高精度時間被截斷，V-12／V-15／V-16 判斷失真

- **Severity：Medium；blocking。** 直接違反 SPEC-CON §4.6 SC-1 及 §4.7 V-12、V-15、V-16 的既定比較／floor 語義，不是要求更高的時間精度新功能。
- **證據：** `src/moto_copilot/plan/validate.py:155` 的 `_dt` 以 `datetime.fromisoformat` 轉換；line 515 的排名使用它，line 612–613 的差值／floor 使用它，line 651 的期限比較也使用它。SC-1 的 `\.[0-9]+` 接受任意位小數；Python 在第六位之後截斷。`tests/test_plan_con2.py:482` 與 V-15 的合格案例只驗到微秒內／0.5 秒，沒有辨別此邊界。
- **Reviewer 實測（以合成 `plan_result()` 為基準，其他欄位不變）：**

| Probe | 契約結果 | 實際結果 |
| --- | --- | --- |
| 候選的 `time_limit = 2026-11-21T17:00:00.0000001+08:00`，`eta_safe_end = 2026-11-21T17:00:00.0000002+08:00`，`time_margin_s = -1` | 差值為負，floor 為 −1，應通過 V-15 | 回傳 `V-15: candidates/0/time_margin_s: must be floor(time_limit - eta_safe_end) in seconds` |
| 同上，但 `time_margin_s = 0` | 應以 V-15 拒絕 | `[]`，錯誤值通過 |
| 兩個同狀態、同輪候選分別於 `08:00:00.0000001`／`08:00:00.0000002`（皆 `+08:00`）出發，推薦前者 | 後者較晚，應以 V-12 拒絕 | `[]` |
| `earliest_departure = 08:00:00.0000001`，`latest_arrival = 08:00:00.0000002`（同日、`+08:00`） | 後者嚴格較晚，應通過 V-16 | 回傳 `V-16: adopted_conditions/latest_arrival: must be later than earliest_departure` |

- **Required fix／owner：Executor。** 在 SC-1 已接受的語法範圍內保留足以正確比較與取 floor 的小數秒資訊，修正三處受影響判斷，並新增以上合格與違反的 regression tests。不能自行將 SC-1 收窄成最多六位；若要改接受範圍，須先 route Design Authority。更正 worklog D-20／C-8 的「不影響整數秒」陳述，附實際 evidence。

### R1-29-02 — `Evaluation.step_min` 只檢查數值常數，沒有檢查 `int`

- **Severity：Medium；blocking。** SPEC-CON SC-2 要求型別依原表；SPEC-001 §4.4（line 263）明列 `step_min` 為 `int`，SC-6 另固定值為 15；Issue AC(1) 要拒絕型別錯誤。
- **證據：** `src/moto_copilot/plan/schema.py:202` 只有 `{"const": CANDIDATE_STEP_MIN}`，沒有 `type: integer`，因此自訂的嚴格 integer type checker 沒有被呼叫。`tests/test_plan_con2.py:798` 也將只有 `const` 的形狀寫成斷言，並未驗證這個欄位的整數型別。
- **Reviewer 實測：** `r = plan_result(); r['evaluation']['step_min'] = 15.0`，直接驗證及 `json.loads(json.dumps(r))` round-trip 後驗證都得到 `[]`。這是一般 JSON number，不依賴自訂 Python 類別。15（`int`）也通過；字串 `"15"` 與 `True` 被拒，不能證明 15.0 已被拒。
- **Required fix／owner：Executor。** 同時約束整數型別與固定值 15，於本 Ticket 新測試檔加上 15 通過、15.0／其他錯誤型別被拒的案例，調整目前只斷言裸 `const` 的測試。不要放寬既有整數 type checker。

### R1-29-03 — malformed 大整數可讓三個公開 validator 直接拋出例外

- **Severity：Medium；blocking。** SPEC-CON §4.7 的公開介面應回傳違反清單；SCON-AC3 要求不合格結構都有訊息。派工也明定核對 never raising on malformed input。這裡沒有提供違反清單。
- **證據：** `src/moto_copilot/plan/validate.py:680` 的 `_PLAN_RESPONSE.is_valid` 及 line 149 的 `validator.iter_errors` 沒有處理 jsonschema 在建立錯誤訊息時自身失敗的情況；line 693、702 分別走相同 Schema 路徑。雖然 `_schema_messages` 不採用 jsonschema 的 `message`，第三方 validator 仍先建立含 instance 表示的內部訊息。現有 `test_no_function_raises_for_odd_input`（line 1375）與數值測試（line 1452）未涵蓋此情況。
- **Reviewer 實測（沒有調整 Python 的整數字串長度限制）：**

```python
# sys.path[:0] = ['src', 'tests']；在本 worktree 的 python - stdin 執行
import test_plan_con2 as T
from moto_copilot.plan import (
    validate_plan_response, validate_rule_result, validate_evidence,
)
cases = [
    (validate_plan_response, T.plan_result(), 'created_at'),
    (validate_rule_result, T.rr('R4_NO_EVENT'), 'rule_id'),
    (validate_evidence, T._evidence()[0], 'source'),
]
for fn, obj, key in cases:
    obj[key] = 10 ** 5000
    try:
        print(fn.__name__, fn(obj))
    except Exception as exc:
        print(fn.__name__, type(exc).__name__, exc.args)
```

三者都拋 `ValueError`，args 都是固定的 Python 診斷：`Exceeds the limit (4300 digits) for integer string conversion; use sys.set_int_max_str_digits() to increase the limit`。另外在 `start_fuel_pct`、`result_kind` 放同一整數，或以此整數為額外鍵，亦重現。這些 probe 沒有發現值外洩；finding 是 malformed input 逃出公開介面，而非聲稱有私有資料外洩。

- **Required fix／owner：Executor。** 在公開邊界安全處理 Schema validation 可能失敗的 malformed input，確保回傳非空且不回顯值的 V-1 訊息，新增三個函式的 regression cases。不得以全域關閉 Python 保護、回傳原始 exception／args／chain，或放寬 Schema 作為修正。

沒有另列 non-blocking implementation finding；以下 design routing 與行政 evidence 限制不冒充 implementation defect，也不自行增加 requirement。

## 3. 範圍、來源與實際執行的檢查

### 3.1 讀取及範圍檢查

以本 worktree 的檔案為準，讀取 root `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3（尤其 O-6、independence、assurance），治理本文 §2.3、§3.8、§4.1–§4.7，Implementation Profile §6–§7、orch-default §6–§7；OC-1；SPEC-CON 全文；SPEC-PLN 共用 boundary、GD-3、AS-7／AS-8 及 tracked items；SPEC-VAL 的 RuleResult、時間、油量與規則 5 的相關段落；高風險 record §3–§5；E1 freeze preparation §1.2；PD-5 decision；Run 3 的狀態與交接、Run 4 全文；worklog #29；DESIGN NFR／規則；SPEC-001 §2、§4.1–§4.13、§6、§7.2／§7.3 與欄位原表；SPEC-RESOLUTION 的休息撤回及涵蓋比例定義；`plan/` 實作、CON-1 的固定表與 AST／I-O／runtime 測試、新增 CON-2 測試、`tests/conftest.py` 與 `pyproject.toml`。沒有以實驗結果代替本 Ticket 證據。

實際命令與結果（讀檔用 `Get-Content -Encoding UTF8`、指定上述檔案的 `rg -n`；Python snippets 透過 PowerShell here-string 管線給 `python -`，未另建腳本）：

| 命令／檢查 | 結果 |
| --- | --- |
| `git rev-parse HEAD`；`git rev-parse 482e11a` | 分別為本 record 頂端 HEAD／BASE，沒有移動 HEAD |
| `git log --oneline 482e11a..854707a` | 只有 `fe7cddd`（實作）、`854707a`（worklog） |
| `git diff 482e11a..854707a` | 2928 行；raw diff SHA-256 `6b7b5e5ae6ecaa5ce09fe0d32669b018e4558fa4cae673bc792bcdfa5aaadfa8`。另讀原檔逐一核對新檔內容，並讀 `__init__.py` 的實際修改 hunk |
| `git diff --stat 482e11a..854707a`；`git diff --name-status 482e11a..854707a` | 五檔、2871 additions／3 deletions；唯一既有檔修改是 `plan/__init__.py`，其餘是新增的 schema、validate、CON-2 tests、worklog（下列清單） |
| `git diff --name-only 482e11a..854707a -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes src/moto_copilot/validator experiments app DESIGN.md README.md docs/spec docs/ui prototype pyproject.toml tests/conftest.py` | 空；禁止修改的路徑未變更 |
| 由 `git ls-tree -r --name-only 482e11a -- tests` 與測試 diff 清單取交集 | changed existing test count = **0**；唯一新測試 `tests/test_plan_con2.py` |
| 依 freeze preparation §1.2，以限定的 git index 路徑取 16 個 FM-6 `.py`，加 `experiments/e1_lite/ANALYSIS_PLAN.md`，執行 `git diff --name-only 482e11a..854707a -- <這 17 個路徑>` | **16 code files＋1 analysis plan，diff 空**。沒有新增受指紋掃描的 `.py`、修改凍結清單或重做凍結；沒有執行其腳本 |
| `git ls-files -z` 的 metadata 以程式在記憶體檢查 release-gate 禁止樣式 | `.env`、`*.key`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/` 的 tracked-path 命中數 **0**。只查 git index metadata，未開啟、列舉或搜尋私有資料目錄 |
| `rg -n 'xfail|pytest\.skip|mark\.skip|importorskip|skipif|unittest\.skip' tests/` | 無命中（exit 1）；另解析 `tests/**/*.py` AST 掃描 skip／skipif／xfail／importorskip／skipUnless／skipIf，**0 markers** |
| 在本 worktree 檢查 `Path(sys.executable).resolve().is_relative_to(Path.cwd().resolve())` | `True`；使用 PATH 的 `python`，未以虛擬環境路徑另啟動 Python，未覆寫 `PYTEST_DEBUG_TEMPROOT` |

```text
A docs/governance/records/worklog/issue-29.md
M src/moto_copilot/plan/__init__.py
A src/moto_copilot/plan/schema.py
A src/moto_copilot/plan/validate.py
A tests/test_plan_con2.py
```

曾嘗試從 Spec §6.0／§6.2 重新組字串計算 Issue body hash：以兩個換行分節、末尾沒有換行的候選是 `c6f316ad28cf4ac3944b03b8961dc4accfdfbc2948225bf64ca26725bd7bcf09`，含末尾換行是 `5151263b7b9bc2f73f87d8bd3aeeb355c624b1b389f35d4abaf6f5c637ab0875`，均未等於 pack 的 hash；改變分節換行數的候選也沒有吻合。這是重組字串，**不是取得 Issue 原始 bytes 的核對**，不據此指控 Issue 被修改。本次按 pack 的完整內文及磁碟 Spec 審查，沒有自行將 reconstruction 當作權威 Issue，也沒有連網查證（NV-29-03）。

### 3.2 親自執行的 pytest

```text
python -m pytest -q
5608 passed in 218.97s (0:03:38)
exit 0

python -m pytest -q -rxX
5608 passed in 113.25s (0:01:53)
exit 0
```

兩輪都跑完整 suite，沒有 skip／xfail／xpass summary，也沒有失敗。這證明既有 suite 在 subject 上通過，**不抹去三個 reviewer probes 揭露、但 suite 沒有涵蓋的缺陷**。沒有直接執行 `experiments/` 腳本、呼叫 GitHub、網路或 LLM API。

### 3.3 獨立 probes 與 DD-CON-2

- 以自己的 sentinel **`R1_AUDIT_PRIVATE_90217`**，走遍五種 PlanResult 與 ClarificationRequest 的 **175 個 dict 位置**，各次只新增一個含 sentinel 的額外鍵／值。每例皆回傳非空違反清單，沒有拋出例外、沒有回顯 sentinel。
- 三個公開 validator 各測額外的字串鍵混合 int／tuple／None 鍵，共 9 例：都回傳固定 V-1，沒有回顯 sentinel，沒有 native KeyError。另測 RuleResult 的 `reason_code`／`reason_class`／`rule_id` 三個 lookup sentinels：都安全拒絕。
- CON-2 匯入後，對 `GUIDANCE`、`REASON_CODES`、`SOURCE_TYPES` 直接以 sentinel 查不存在鍵；三例仍是 CON-1 的固定 `KeyError` 訊息，`str(exc)` 與 `repr(exc.args)` 均不含 sentinel。沒有重開 #28 的 finding；這是本次匯入後的 regression check。
- code review 確認 `_schema_rule` 不使用 jsonschema 的原始 `message`、額外欄位鍵名或被檢查值；交叉檢查只在 V-1 通過後執行，path 來自 Schema 欄位及索引。既有 46 個 PlanResponse sentinel cases、13 個 RuleResult／Evidence cases 與 odd-input tests 兩輪均通過。**此一般 no-echo 檢查成立；「任何 malformed input 都不 raise」不成立，見 R1-29-03。**
- 獨立重跑 `VIOLATIONS` 的 baseline 合格→修改→目標 V-ID 拒絕，以及 `PASSES` 的合格案例：129 個違反、35 個合格變體皆符合現有斷言；V-9 另由 dedicated tests 覆蓋。未改來源碼或 fixture。
- 精度、`step_min` 與大整數的獨立 probes／實際結果已完整列於 findings。`ride.gpx`、`/ride` 放進回顯的 `free_text`，都得到 V-9；含在句中而不位於字串開頭的 `C:\...txt`／反斜線路徑，現行 V-9 不拒絕。後者符合 V-9 明文「以路徑開頭」的界限，不擴充成任意位置的路徑偵測要求。

## 4. SC-*、AC 與每條 V-* 的對照結論

SC-1～SC-7 的 Schema、欄位名稱與 nullability 均對照原表及來源，並核對每個物件的 `required`／`additionalProperties: false`、列舉取自 CON-1／contracts 常數、沒有複製原因表或指引。WeatherSegment、BreakRequest、RouteSnapshot 不納入本 Ticket。

| Issue AC／Schema | 直接證據（`tests/test_plan_con2.py` 的 test 名稱） | 判定 |
| --- | --- | --- |
| AC(1)，SC-1／SC-2／SC-6／SC-7，S1 | `test_each_result_kind_passes` 五種、`test_clarification_request_passes`、`test_other_route_shapes_pass`；缺欄位／extra／wrong type／timezone／impossible date／ID pattern／count／Clarification shape tests；逐項閱讀原表 | 基本案例通過；**完整型別要求 FAIL（R1-29-02）**，時間相關 cross-check 有 R1-29-01 |
| AC(2)，V-2～V-16 | `test_each_cross_check_rejects_its_violation`、`test_every_cross_check_has_violation_cases`、`test_each_cross_check_accepts_its_passing_case`、`test_every_cross_check_has_a_passing_case`、V-9 dedicated tests | 每條都有合格與違反，訊息含 V-ID；**V-12／V-15／V-16 的全域正確性 FAIL（R1-29-01）** |
| AC(3)，SC-3 | `test_sc3_weather_with_any_item_is_rejected`、`test_sc3_weather_is_an_empty_list` | PASS；任何一筆皆拒，含 null／空物件／字串等元素；不是 weather 功能已完成 |
| AC(4)，SC-4，TI-RTE-CON-1／C-26-3 | `test_sc4_ridden_share_pct`、`test_sc4_messages_name_the_broken_bound` | PASS；73／0／100／null 通過；73.5／101／−1／73.0／bool／字串／NaN 被拒；Schema 不輸出 n／N 計數，不改涵蓋比例演算法 |
| AC(5)，SC-5 | `test_sc5_a_field_that_is_not_output_is_rejected`、`test_sc5_list_matches_the_schema` | PASS；六個不輸出欄位逐一拒絕：time_limit_basis、overrun_s、representative.label／basis、explanation.origin、unplaced_breaks |
| AC(6)，V-4，S4／S5 | `test_ac6_messages`、V-4 parameter cases、`test_validate_rule_result` | PASS；R1_DUSK_UNAVAILABLE＋MISSING_INPUT 拒絕，UNKNOWN 指引頭／尾少一字拒絕 |
| AC(7)，V-9，S10 | `test_v9_rejects_coordinates_gpx_and_paths`、`test_v9_accepts_road_names_and_other_text`、`test_v9_scans_clarifications_rule_results_and_evidence`、`test_v9_names_each_problem` | PASS 於規定樣式；指定座標對、C:\x.gpx、/home/x 拒絕；台 9 線、國道 3 號通過 |
| AC(8)，DD-CON-2 | sentinel tests、§3.3 自己的 sentinels／native KeyError checks；逐行檢查訊息構造 | 規定的一般 no-echo cases PASS；malformed-input 不 raise 保證 **FAIL（R1-29-03）**，未主張該 probe 有輸入值外洩 |
| AC(9)，DD-CON-1／DD-CON-2 | CON-1 的 `test_plan_imports_only_what_dd_con_1_allows`、`test_plan_opens_and_writes_no_file_and_logs_nothing` 對六個模組；CON-2 的 static checks、fresh-interpreter import test；原始碼閱讀 | PASS；新檔涵蓋於既有 glob；無越界 project import、HTTP client、open／write／logging；沒有未掃描子套件 |
| SCON-AC2／AC3 的本 Ticket 部分 | 19 張欄位表比對、`test_nested_spec_fields`、`test_enumerations_come_from_the_tables`、Schema 2020-12 validity、公開 Schema dict 修改不影響私有 compiled copy | 欄位集合／封閉物件／表的重用通過；型別與 malformed-input 缺陷分別見 R1-29-02／03；不宣告 Spec-level closure |

| V-ID | 實際核對內容及 code 位置（`plan/validate.py`） | 違反案例數／結論 |
| --- | --- | --- |
| V-1 | line 42–149、677–705：嚴格型別、真實日期、+08:00 樣式、缺欄位／extra、SC-7 union、Schema 先行 | 基本案例通過；R1-29-02／03 未達完整守門要求 |
| V-2 | `_v2`（line 321）：五種 kind 的 route／route_error／evaluation／推薦／explanation／infeasibility_report 組合；route_error 三清單空、route_id null；非錯誤 1–3 輪 | 19；PASS |
| V-3 | `_v3`（line 346）：completed true 的計數／failure，false 與 evaluation_failed 的雙向要求 | 6；PASS |
| V-4 | `_rule_result_violations` 與 `_v4`（line 203）：TB-2 的 rule／code／result／class、TB-3 完全相同指引、非 UNKNOWN 的 null、規則 5、候選規則 1–4 各一筆 | 13＋standalone 全 TB-2 combinations；PASS |
| V-5 | `_v5`（line 373）：所有指定 evidence 參照與重複 id（候選、FuelPlan、station、explanation、route） | 7；PASS |
| V-6 | `_evidence_violations` 與 `_v6_v7`（line 239）：五種來源唯一時間欄位、local_config version、simulated 雙向一致 | 9＋standalone Evidence；PASS |
| V-7 | `_evidence_violations` 與 `_v6_v7`（line 239）：Snapshot Mode 拒 live_api；EV-ETA／EV-PROFILE 在任何模式拒 live_api | 3＋合格 live mode；PASS |
| V-8 | `_v8`（line 405）：CP 順序／路線、拒 waypoint、非站的 NOT_APPLICABLE／false、UNKNOWN 站之後兩個油量皆 null（不含該站本身） | 9；PASS |
| V-9 | line 265–303：遞迴所有字串值，NFKC、GD-3 小數對、大小寫不敏感 .gpx、開頭路徑；Clarification 與 standalone 同樣掃描 | 90 個拒絕＋15 個合格及獨立 probes；在明文範圍 PASS；C-2 route DA |
| V-10 | `_v10`（line 452）：三種 source 的跨欄位表、freeway fail 拒絕、>2 旗標與等於 2、單向／來回的折返欄位 | 21；PASS |
| V-11 | `_status_of`（line 494）、`_v11`（line 504）：FAIL 優先 UNKNOWN，否則 FEASIBLE；候選狀態不能自行改成較好狀態 | 4；PASS |
| V-12 | `_rank`（line 514）、`_v12`（line 518）：推薦存在／最後一輪／可用狀態、同狀態較晚優先、infeasible 不可有可用候選 | 7 個既有案例通過；**FAIL，R1-29-01** |
| V-13 | `_v13`（line 551）：唯一 plan_id、round bounds／連續編號、第零輪空 changes 與 null summary、其他輪 changes 非空、非最後輪 stop_reason 為 null | 8；既定清單的案例通過；最後一輪是否必填屬 C-1 ambiguity，不能視為已決定 |
| V-14 | `_v14`（line 587）：explanation.rule5 為規則 5 PASS，planner_text 有值 iff attached | 5；PASS；不等同實作 UI 的狀態隱藏 |
| V-15 | line 603–616：ETA null 時 margin null，正負差值 floor | 5 個既有案例及 0.5／−0.5 秒通過；**FAIL，R1-29-01** |
| V-16 | `_v16`（line 622）：route id 一致、break／stop 前綴、加油一對一、每點最多一休息、期限、PlaceRef entry | 13 個既有案例通過；**時間比較 FAIL，R1-29-01** |

## 5. 高風險最低核對（decision record §5）

| 類別 | 核對結果與適用邊界 |
| --- | --- |
| **H-2** | Git index 禁止樣式命中 0；新增 tests 的 route／checkpoint／日期／地點均為合成，道路名稱是公開寫法；座標字串可追溯到 AC(7)、GD-3 的例子及測試 sentinel，沒有以私有 GPX 導出 fixture。本次及實作沒有新增第三方請求、裁切、錨點代換、保存路徑或 GPX 上傳，因此那些機制不屬本 Ticket 的新增驗證範圍。V-9 的值掃描與 no-echo 見 §3–§4；只保證指定樣式，不宣稱能抓出全部私人地址或任意位置的路徑。沒有發現已實際外洩的證據 |
| **H-3** | V-6／V-7 的來源、時間、simulated 皆有正反案例；E-7 的新增程式掃描與閱讀未見不當產品宣稱。worklog 的 5608 passed 可由本 reviewer 兩次 suite 重現；其 44 項 mutation claims 未自行重做，列 NOT VERIFIED。C-8 的精度宣稱被實測推翻，要求隨 R1-29-01 更正。沒有把本測試、Spike 或技術檢查寫成 E1 Lite／E2 的結果；沒有開啟保留行程 |
| **H-4** | V-2／V-3 拒不能顯示狀態的結構組合；V-4 及 V-11 拒不一致規則／狀態與 FAIL＋UNKNOWN 標成 CONDITIONAL；V-8 拒 UNKNOWN 後的油量數值；V-15 null 傳遞有正反案例；V-10 拒 routing 的 fail／無法驗證 null；V-14 拒非 PASS rule5 explanation。Schema 缺欄位不補值。這些是結構守門，實際 API 逾時、來源取得、Planner 狀態不可改寫與 UI 顯示屬後續 Ticket，不宣稱已做產品端到端驗證。三個 blocking findings 表示整體 fail-closed／型別／時間守門尚不能宣告完成 |

FM-6 的 16 檔與分析計畫零差異、沒有新增指紋目錄 `.py`，E1 freeze 在本次 diff 的邊界受到遵守；沒有因此重新驗證私有凍結資料或 E1 結果。H-1 的憑證／付費／端點變更未涉入本 Ticket，未擴增高風險分類。

## 6. Executor concerns C-1～C-8 的獨立處置

| Concern | Reviewer 判斷、disposition 與 owner |
| --- | --- |
| **C-1** | **DA routing signal：QDA-29-01。** V-13 與 SPEC-001 §4.9 的「只有最後一輪有值」沒有清楚區分「僅最後一輪允許」與「最後一輪必填」；四個 stop_reason 值又沒有 evaluation_failed 專用值。精確問題：**plan／infeasible／output_validation_error 的最後一筆 stop_reason 是否必填？evaluation_failed 的最後一筆應是 null，還是哪個既有或新增值？** 現實作僅禁止較早輪有值；不憑語義歧義判 blocking。Owner／required authority = **Design Authority**，dispatcher route 並保存 decision，不以 reviewer 偏好填契約 |
| **C-2** | **DA routing signal：QDA-29-02，H-2 boundary。** 現實作掃描原文符合 V-9，不應自行豁免；但 GD-1～GD-3 沒有 .gpx／開頭路徑規則，原文又會回顯於 adopted_conditions／ConflictNotice／追問。實測 `free_text = 'ride.gpx'`／`'/ride'` 分別得到 V-9。AS-7 規定任一違反拋 PlanResultInvalid，故具備可定位的 producer／consumer 邊界問題。**精確問題：對通過 GD-1～GD-3、但回顯後觸發 V-9 的騎士原文，正式行為應是 PLN-1 前置拒絕（需寫定規則與回報）、保留 AS-7 的結果失敗，或修訂原文回顯／V-9 的優先關係？** Owner／required authority = **Design Authority（SPEC-PLN 與 SPEC-CON）**。本 Ticket 不能擅自加 PLN-1 requirement，也不能刪掉或繞過隱私守門；不是現實作違反 V-9 的 blocking finding。應在依賴此邊界的後續實作採用前作成決定 |
| **C-3** | **契約內。** 非 route_error 有 1–3 筆 replan_rounds 是 SC-6／V-2 的明文，沒有因第一候選前失敗就豁免。保留第 0 輪、計數 0 的提醒給 PLN-3／PLN-6，owner = **Orchestrator**；不新增 requirement，不需 DA 才能照現文執行 |
| **C-4** | **契約內。** DD-CON-1 禁止 plan 匯入 planner，兩邊依相同 GD-3 語義實作可行；契約沒有要求共用一個公開 helper。目前不需要為了重用擴範圍或新增 public API。Owner = **Orchestrator** 在 PLN-1 派工帶入相同案例；若將來確實要修改 plan 公開介面，才依那張 Ticket 的範圍 route DA，此處不預設新增工作 |
| **C-5** | **契約內。** 非空文字（原文例外）、原表數值域、非 route_error 的 trip_type、規則 1–4 各一筆、CP 順序與所屬路線、來回折返欄位、infeasible 不得有可用候選、第 0 輪與後續 change_summary 差異，都可回到 SC-2 所引用欄位表、4.3／4.5／4.9／4.12／7.3，不是 Executor 另創驗收。三個 findings 是實作漏檢／比較錯誤，不能被此 concern 的「fail closed」概括豁免。無額外 DA 問題 |
| **C-6** | **契約內的 coverage 限界。** 不把 representative／統計計數的內容、route_error 固定文字、route_request 與 route 的型態一致、RS／SN hash 相同、FuelPlan 首尾等未列入 V-* 的 producer invariants 記成 CON-2 已機器驗證。route_error 固定文字已有 AS-8／S14 的 producer 責任，其餘在後續 Spec／SIA 的適用契約核對；不在本 Ticket 自行追加檢查清單。Owner = **Orchestrator** 傳遞 coverage 限界，需設計新責任時由 **DA** 決定；此處沒有僅因 concern 就要求擴範圍 |
| **C-7** | **契約內。** 測試讀正式欄位表是 SCON-AC2 的 evidence 方法；G-DOC 若改契約欄位須同步適用 Schema／測試與 subject coverage，不應先放寬本 Ticket。Owner = **Orchestrator（G-DOC 排程）**，保留 tracked 提醒；不延長本 audit cycle |
| **C-8** | **不是可接受的無需動作限制。** fromisoformat 截斷的事實正確，但「不影響整數秒結果」已被 §2 的實測反例推翻，並影響排名與嚴格期限比較。併入 **R1-29-01，blocking**；owner = **Executor** |

QDA-29-01／02 是治理 §4.2 的 design routing signals，不是 reviewer 的設計決定，也不以本次 verdict 宣稱已裁決。正式採用 binding 與後續完成條件由 dispatcher 依 orch-default 處理，本 record 不宣告 Issue closure、Spec acceptance 或 OC-1 AB 完成。

## 7. NOT VERIFIED／NOT RUN 與所需 authority

| ID | 項目與原因 | Required authority／owner |
| --- | --- | --- |
| **NV-29-01** | 本次 Codex rollout、精確 model／effort／sandbox、thread id／turn 數、存取審核／record hash，以及 #29 Executor 全程 binding 在本 subject 的 Run 4 record 尚無對應事件；不能以 #28 的事件或 Executor 自我觀測代替。未讀 worktree 外的任何 transcript。正式採用前須由 dispatcher 在 §6 本次 dispatch 事件記錄實證 | **dispatcher／Orchestrator**（Bindings §3.3、§3.6）；若 mapping 不符合有效綁定，依既有修復／替代規則，不能直接採用 |
| **NV-29-02** | 私有 GPX、保留行程、真實騎乘資料與私人凍結清單內容均 **NOT VERIFIED**；未獲逐路徑授權，且不是這張合成資料 Ticket 驗收的必要輸入。E1 Lite／E2 正式執行 **NOT RUN** | **acceptor**（RB-7；正式實驗執行指示）；不自行取得 |
| **NV-29-03** | 未連 GitHub，沒有 Issue 原始 byte artifact；Spec 重組字串 hash 沒有吻合 pack 宣告值，不能主張獨立驗證了 Issue 的 byte identity。內容審查使用 pack 全文＋磁碟契約；Run 4 §4 可確認其記錄的 #29 hash 與 pack 宣告值相同 | **dispatcher／Orchestrator** 若需要 byte-level 核對，提供本 worktree 內合法 artifact 或既有 evidence；本次網路禁令不因這項限制放寬 |
| **NV-29-04** | Executor 宣稱的 44 項 mutation checks 未重做；其腳本在 worktree 外，未存取、未執行。不以 KILLED 宣稱作本 audit 的獨立證據；已有自己的兩次 pytest、原始碼核對與反例 | **Executor** 的 self-verification evidence；非本 audit 額外要求重做的 gate |
| **NV-29-05** | PLN-1 至 PLN-6 的整合尚未在本 subject 產出；QDA-29-02 的 guard／AS-7 行為以已定契約與本 validator probe 定位，沒有冒充已執行完整 Planner。W-CON-WX、真實來源、LLM transport、UI、產品效果皆未驗證 | **Design Authority** 處理 QDA-29-01／02 與後續 Spec；保留的真實 API／資料授權仍屬 **acceptor** |

必要後續為三項 blocking findings 的 targeted correction、對應 regression evidence 與 R2 closure review；QDA-29-01／02 另 route DA。不得以 full suite 通過或 worklog 的 DONE_WITH_CONCERNS 取代這些處置；此 Ticket R1 不取代 SPEC-CON 後續 SIA。

交付前親自執行 `git status --short --untracked-files=all`：只有 `?? docs/governance/records/audit/issue-29-c1-r1.md`；`git diff --exit-code` 與 `git diff --cached --exit-code` 都是 exit 0。受審 tracked files 與 index 保持不變。

Verdict: BLOCKING
