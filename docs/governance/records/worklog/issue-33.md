# Worklog — Issue #33（SPEC-PLN PLN-1）表單檢查與行程描述的輸入保護（`src/moto_copilot/planner/guard.py`、`form.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #33（SPEC-PLN PLN-1），OC-1 第四個 Formal run `run-20261120-oc1-run4` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(6) 與 R-29-PLN1-1 的 AC 都有測試證據（第 7 節 E-2），full pytest 全數通過（E-1），62 項 mutation 全部 KILLED。Concerns 都不阻擋（第 8 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run4-pln`；Ticket BASE `1dc2c91`（派工時的 HEAD）。派工之後 Orchestrator 另有 record-only commit `82a0aee`（run record）；實作 commit `d4c0526` 在它之後。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-21 |

## 1. Contract reference

- **Ticket**：Issue #33 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue4-pln-1-body.md`）以 `sha256sum` 重算為 `be995f12efea8fa615b3fd6f880f563acb5e97192d7ec90c3dde113f8c955b74`，等於派工內容的值；內文是 `derivation-spec-pln.md` 第 6.0、6.1 節（Issue 引用 commit `284e33b`）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-PLN v1（`docs/governance/records/decisions/derivation-spec-pln.md`），特別是 DD-PLN-1～DD-PLN-5、第 4.2 節（SB-6 的審查、GD-1～GD-4、FM-1、FM-2）、LM-6（`has_high_precision_decimal` 的使用者）、RN-2、第 4.10 節（FM-6）、第 6.0、6.1 節、第 8 節、第 13 節 CL-PLN-1～CL-PLN-4（本 Ticket 涉及 CL-PLN-1）。
- **Issue 建立之後追加的要求（TI-CON-PLN-R29，派工內容帶入）**：
  - **R-29-PLN1-1**（`decision-20261120-issue29-qda.md` 第 80 行，commit `9370ce0`；CL-PLN-1）：GD-5（`free_text_has_file_name`、`TX_GUARD_FILE`）；GD-3 呼叫 `plan.has_coordinate_pair`、`guard.py` 不另寫座標對的判斷；`has_high_precision_decimal` 仍在 `guard.py`；擋下與不擋下的 AC；與 V-9 一致（以 FM-2、GD 的全部合格案例證明）。同一 record 第 2.2 節（QDA-29-02）的「GD-5 的範圍」與「C-4：一份實作」。
  - **QDA-29-03 第 4 點**（同一 record 第 7 節）：本 Ticket 沒有在 `plan/texts.py` 新增任何公開常數，也沒有修改 `plan/`（E-5）。
- **SPEC-CON**（`derivation-spec-con.md`）：第 4.4 節 TX（U-2 的「行程描述的輸入保護」）、DD-CON-2、第 6.0 節的 E-7、第 13 節 CL-CON-2（三個公開判斷式與 `TX_GUARD_FILE`）。
- **上位文字**：SPEC-001 §2「對語言模型的隱私」、4.1 `free_text`、5.5「行程描述的輸入保護」、**7.12 全部**與驗收案例表、§9 的 S26；`docs/cr/CR-01-appendix/ui0_decision_table.md` 的 U-1、U-2、U-3；DESIGN §4.2（出發油量必填、不以滿油代替）。
- **既有程式與紀錄**（只讀、只匯入）：`src/moto_copilot/plan/`（`has_coordinate_pair`、`has_gpx_name`、`starts_like_path`、`texts.TX_INPUT_GUARD`、`texts.TX_GUARD_FILE`、`validate_plan_response`）；`tests/test_plan_con1.py`、`tests/test_plan_con2.py` 的輔助函式（`plan_result()`、`_wording_violations`、`DECISION_QDA`、`SPEC_001`）；`validator/`、`sources/` 的 E-9 測試做法。Phase acceptance：`decision-20261121-spec-con-phase-acceptance.md`、`decision-20261121-spec-val-phase-acceptance.md`。
- **讀過的教訓**：`worklog/issue-28.md`、`issue-29.md`（C-2、C-4、第 11、12 節）、`issue-31.md` 第 11、12 節、`issue-32.md` 第 13～16 節；`audit/issue-29-c1-r1.md`（R1-29-03：畸形輸入逃出公開介面）、`audit/issue-31-c1-r1.md`（R1-31-01：畸形輸入得到 PASS）。採用：錯誤訊息、例外 `args` 與結果物件不回顯輸入值，尤其不回顯行程描述；不留例外鏈（DD-CON-2）；公開函式對畸形輸入 fail closed、以固定訊息報錯（含 `int()` 的位數上限、`math.isfinite` 的 `OverflowError`）；NFKC 一致地套用；照契約重用 `plan` 的判斷式；「所有輸入」的宣稱只限於實際測過的範圍。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.4、3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節（本 Ticket 是 H-2、H-3、H-4）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261120-oc1-run4`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a5f5305d4d969c0c7.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: PLN-1 (#33)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- Executor 自行觀測：agentId `a5f5305d4d969c0c7`，worklog 撰寫時的觀測：assistant 訊息 (`claude-opus-5-5`, `high`) 109 則，集合有 1 個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. 範圍與排除

- **範圍（Ticket 6.1＋R-29-PLN1-1）**：新增 `src/moto_copilot/planner/__init__.py`、`planner/guard.py`（GD-1～GD-5、`has_high_precision_decimal`）、`planner/form.py`（FM-1、FM-2）。新測試檔 `tests/test_planner_pln1.py`；本 worklog。沒有建立 `tests/pln_synthetic.py`（本 Ticket 不需要）。
- **排除（Ticket 6.1，未做）**：介面上的錯誤文字與 U-3 的欄位說明（G-APP）；E2 題目的檢查（G-E2，7.12 第 7 項）；期末報告的限制說明（G-DOC）；「擋下時沒有呼叫 Planner」以計數的假 `PlannerSteps` 證明的部分（PLN-6；本 Ticket 只證明 `check_form` 不需要 Planner）；LM-6 的接線（PLN-5，只提供 `has_high_precision_decimal`）；UN-2a（PLN-2）。
- **沒有修改** `plan/`、`validator/`、`sources/`、`contracts/`、`ingest/`、`pace/`、`routing/`、`routes/`、`experiments/`（含 `e1_lite/`、`freeze/`）、`app/`、`ANALYSIS_PLAN.md`、既有測試與 `tests/conftest.py`（新測試只匯入 `test_plan_con1`、`test_plan_con2` 的輔助函式，與 `test_plan_con2` 匯入 `test_plan_con1` 的做法相同）、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`prototype/`、`pyproject.toml`、其他 records。沒有在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`。FM-6 的 16 個檔與分析計畫檔沒有變更（E-5）。

## 4. Work performed

1. 讀第 1 節列出的契約、治理文件與教訓；以 `sha256sum` 核對 Issue 內文。
2. 讀 `plan/validate.py` 的三個判斷式（`has_coordinate_pair` 的 `_DECIMAL`、相鄰兩數、`_PAIR_SEPARATORS`；`has_gpx_name`；`starts_like_path` 的 `lstrip` 與 `[A-Za-z]:\\`）、V-9 的 `_privacy_problems` 與 `_v9`；`plan/texts.py` 的 `TX_INPUT_GUARD`、`TX_GUARD_FILE`；`plan/__init__.py` 的匯出；`test_plan_con2.py` 的合成 PlanResult；VAL-1、VAL-2 的 E-9 測試（AST 與 `python -I` 子行程）。
3. 實作三個新模組（第 5、6 節）。
4. 寫 `tests/test_planner_pln1.py`（第 7 節 E-2）。
5. 暫時性的 mutation checks（第 7 節），每一項以原始位元組還原，結束後以 SHA-256 核對。第一輪 61 項中 M31 存活（等價：見第 7 節）；刪掉 `form.py` 中那一行多餘的檢查並換成三項新的 mutation 後，對最終程式重跑全部 62 項。
6. 實作 commit `d4c0526`（只在本機，沒有 push）；在該 subject 上跑 full pytest；本 worklog。

## 5. Decisions and assumptions

都在 accepted contract 內的 HOW；沒有改變 requirement、AC、invariant 或 gate。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **`guard` 的介面**：`check_free_text(text) -> tuple[str, ...]` 回傳擋下的代碼（依 `free_text_blocked`、`free_text_has_file_name` 的順序，沒有擋下時是空的）；`GUARD_MESSAGES`（唯讀的對應）：`free_text_blocked` → `plan.texts.TX_INPUT_GUARD`（U-2），`free_text_has_file_name` → `plan.texts.TX_GUARD_FILE`。另公開各條的判斷式：`has_street_number`（GD-1）、`has_floor_number`（GD-2）、`has_file_name_or_path`（GD-5）、`has_high_precision_decimal`（LM-6）。GD-3 直接是 `plan.has_coordinate_pair`。`check_free_text` 不保存文字 | GD-1～GD-5；CL-PLN-1 |
| D-2 | **GD-1 的正規表示式**（NFKC 之後）：`(?:路\|街\|大道\|巷\|弄\|段)[\s0-9一二三四五六七八九十百段巷弄之\-]{0,16}?[0-9]++\s*+號`。解讀：(a)「16 個字元以內」是街道用語與最後那段數字之間的字元，不含最後的數字；因為允許的字元含數字，任何長度的數字串都能完成門牌；(b)「接著是數字與號」：數字與「號」之間可以有空白，否則 GD-1 自己的例子「中正路 123 號」擋不下；(c)「數字」是 NFKC 之後的 ASCII 0～9（全形數字經 NFKC 變成 ASCII），中文數字只能出現在中間的 16 個字元內；(d)「道」本身不是街道用語，「大道」是，所以「國道 3 號」不擋下。「段」「巷」「弄」既是街道用語也是允許的中間字元。數字與其後的空白用 possessive 量詞：較短的數字串之後一定是數字、較少的空白之後一定是空白，都不可能接「號」，所以不會漏掉任何符合的寫法，也避免長數字串被重複掃描 | GD-1；U-1；SPEC-001 7.12 第 2 項與驗收案例表 |
| D-3 | **GD-2**：`(?<![0-9])[0-9]++\s*+號\s*+[0-9]++\s*+樓`（NFKC 之後）。只從數字串的開頭比對（中間開始的符合必然也從開頭符合），每段數字只讀一次 | GD-2 |
| D-4 | **GD-3 不另寫一份**：`guard.py` 從 `..plan` 匯入 `has_coordinate_pair` 並直接呼叫；測試以身分（`G.has_coordinate_pair is plan.has_coordinate_pair`）、AST（`guard.py` 沒有名稱含 `coord`／`pair` 的函式）與替換（把 `guard` 內的名稱換成永遠 False／True 的函式，結果跟著改變）證明。`has_high_precision_decimal` 留在 `guard.py` | R-29-PLN1-1；QDA-29-02「C-4：一份實作」 |
| D-5 | **GD-5**：NFKC 之後 `plan.has_gpx_name(text)`，或 `text.split()`（不帶參數，依 `str.isspace` 的 Unicode 空白切開）的任何一段 `plan.starts_like_path` 成立。`str.split()` 與 `starts_like_path` 內的 `lstrip()` 用同一個空白定義，所以整段文字開頭像路徑時，第一段必然也像路徑（V-9 一致性的論證，第 7 節另以案例與 5000 個合成字串實測） | R-29-PLN1-1；CL-PLN-1 |
| D-6 | **`has_high_precision_decimal`**（NFKC 之後）：`(?<![0-9])([0-9]*+)\.([0-9]{5,})` 的每一個符合，整數部分取完整的一段（「1000.12345」是 1000.12345，不是 0.12345），可以沒有整數部分（「.12345」算）；正負號不影響絕對值。絕對值 ≤ 180 以字串精確判斷（去掉前導 0 後超過 3 位就大於 180；等於 180 時小數必須全是 0），不經 `float`，也不對超長的數字串呼叫 `int()`（Python 的 4300 位上限，R1-29-03 的教訓） | GD-3 末句；LM-6 |
| D-7 | **`PlanForm`**（FM-1）：凍結、`slots`、`kw_only` 的 dataclass，**每個欄位都必填、沒有預設值**（出發油量沒有預設，H-4）。建立時只檢查型別與兩個封閉集合：`plan_date` 必須正好是 `date`（不接受 `datetime`）；兩個時間必須正好是 `datetime`；`start_fuel_pct`、`target_gpx_turnaround_km` 是 `int`、`float` 或 `None`（Python 型別慣例中 `float` 也接受 `int`；不接受 `bool` 與子類別）；`free_text`、`target_gpx_ref` 是正好的 `str` 或 `None`（不接受 `str` 子類別，避免改寫 `split` 等方法繞過檢查）；`trip_type` ∈ {`None`, `one_way`, `round_trip`}、`data_mode` ∈ {`live`, `snapshot`}，其他值是 `ValueError`（FM-2 沒有這兩者的代碼，所以是呼叫者的程式錯誤）。有時區的時間在建立時換成 `+08:00`（FM-1）；沒有時區的保留原樣，由 `check_form` 回報 `naive_datetime`。tzinfo 本身失敗、`utcoffset()` 回傳不合法的值，或換成 `+08:00` 時溢位（`datetime.max`／`min` 附近）：固定訊息的 `ValueError`，在 `except` 區塊之外拋出，沒有例外鏈。值（範圍、樣式）不在建立時檢查，留給 `check_form` 以代碼回報。`free_text` 的 `repr=False`：表單的 `repr` 不含行程描述 | FM-1；DD-CON-2；H-4 |
| D-8 | **`check_form`**（FM-2）：參數必須正好是 `PlanForm`（否則 `TypeError`）；再檢查一次型別（以 `object.__setattr__` 改過的表單也 fail closed），時間在檢查時再換成 `+08:00` 一次。回傳 `FormCheck(errors)`：`FormError(code, message)` 依 `FORM_ERROR_CODES`（FM-2 的順序，GD-5 的代碼排在 `free_text_blocked` 之後）排列、每個代碼最多一次；只有兩個輸入保護的代碼有 `message`，其他是 `None`（FM-2「其他代碼的介面文字屬 G-APP」）。`FormCheck` 只有 `errors` 一個欄位（另有 `ok`、`codes` 兩個 property），`slots`，不保存表單或行程描述 | FM-2；GD-4 |
| D-9 | **FM-2 各代碼的細節**：`start_fuel_missing` ⇔ `None`；`start_fuel_out_of_range` ⇔ 不在 0～100（含兩端；NaN、±inf 都不滿足比較；任意大的 `int` 精確比較，不轉 `float`）。`no_route_input` ⇔ (`free_text` 是 `None`，或 NFKC 後 `strip()` 為空) 而且 `target_gpx_ref` 是 `None`（不合格的 `target_gpx_ref` 字串仍算「有」，由 `target_gpx_ref_invalid` 回報）。`free_text_too_long` ⇔ `len(free_text) > 1000`，以原文（送給語言模型的就是原文）的字元數計，不是 NFKC 之後的長度（NFKC 會把「㍿」變成 4 個字）。輸入保護對任何非 `None` 的行程描述都執行（有目標 GPX、太長時也執行）。`target_gpx_ref_invalid` ⇔ 非 `None` 而且不是 `[0-9a-f]{64}` 的 `fullmatch`（大寫、全形、結尾換行都不合格）。`turnaround_without_gpx` ⇔ 公里數非 `None` 而 `target_gpx_ref` 是 `None`；`turnaround_invalid` ⇔ 公里數 ≤ 0 或非有限；兩者可以同時出現。`departure_not_on_plan_date` 只在 `earliest_departure` 有時區時判斷；`deadline_not_after_departure`（`latest ≤ earliest`）與 `window_over_24h`（差距 ＞ 24 小時；正好 24 小時合法）只在兩者都有時區時判斷；`naive_datetime` 在任一個沒有時區時回報一次 | FM-2 |
| D-10 | **E-4**：每個測試以 autouse fixture 把 `socket.socket.connect` 與 `socket.create_connection` 換成拋出例外的函式；同一個 fixture 把 `sys.modules["anthropic"]` 換成假的模組，它的 `Anthropic` 每建立一次就計數，fixture 結束時要求計數是 0。PLN-1 沒有 `client_factory`（那是 PLN-5 的 `AnthropicTransport`），所以以這個假模組計數。兩個測試證明兩者都生效 | E-4 |
| D-11 | **E-8**：PLN-1 不產生 PlanResult 或 ClarificationRequest。V-9 一致性測試中放入行程描述的合成 PlanResult（`test_plan_con2.plan_result()`）每一個都通過 `plan.validate_plan_response`（整份結果沒有任何違反，不只 V-9） | E-8；R-29-PLN1-1 |
| D-12 | **E-9**：AST 測試證明 PLN-1 的三個模組只匯入標準函式庫（不含 `os`、`logging`、`sys`、`socket`、`urllib`、`http`、`io`、`pathlib` 等）、`moto_copilot.plan` 與 `moto_copilot.planner.form`／`guard`，沒有 `open`、`print`、`environ`、`getenv`、`getLogger` 等；另一個 AST 測試對 `planner/` 中 `llm/` 以外的全部模組（目前只有 PLN-1 的三個）檢查不匯入 `anthropic`、`moto_copilot.planner.llm` 與 HTTP client。子行程以 `sys.executable -I -c` 執行，程式碼自己把 `src` 放進 `sys.path`（**本 package 沒有安裝**，`-I` 不把目前目錄或腳本目錄放進 `sys.path`；手動執行 `python -I -c "import moto_copilot.planner"`，在 repo 根目錄與 `src/` 下都是 `ModuleNotFoundError`，exit 1；`importlib.metadata` 中沒有 `moto-copilot` 的 distribution），核對 `sys.flags.isolated == 1`：只 `import moto_copilot.planner` 之後 `sys.modules` 沒有 `anthropic` 與 `moto_copilot.planner.llm*`；再 `import *`、建立表單、執行 `check_form` 與 `has_high_precision_decimal` 之後，也沒有 `anthropic`、`openai`、`http`、`urllib.request`、`socket`、`ssl`、`moto_copilot.validator`、`sources`、`routing`、`routes`、`pace`、`ingest`、`experiments`。`anthropic` 在本 venv 是已安裝的（`find_spec` 不是 `None`），所以這個檢查是有意義的 | E-9；DD-PLN-2、DD-PLN-3、DD-PLN-4 |
| D-13 | **E-7 與 AC(5)**：`guard.py` 的模組說明寫明 7.12 第 5 項的限制（是樣式比對、只擋下常見的寫法、「我家巷口的超商」這類敘述擋不住、本模組與產品都不宣稱通過檢查的行程描述一定不含私人地址）；`form.py` 與 `planner/__init__.py` 的說明也寫出同一限制並指向 `guard`。三個檔都不宣稱檔案只留在使用者的電腦上；測試以 CON-1 的 `_wording_violations` 與另一組英文片語掃描 | AC(5)；H-3；E-7 |

## 6. Artifacts

| 檔案 | 內容 |
| --- | --- |
| `src/moto_copilot/planner/__init__.py`（新增） | 匯出 `form`、`guard` 的公開名稱；模組說明（DD-PLN-2、DD-PLN-4、7.12 第 5 項的限制） |
| `src/moto_copilot/planner/guard.py`（新增） | GD-1～GD-5、`check_free_text`、`GUARD_MESSAGES`、`has_high_precision_decimal`；模組說明含 7.12 第 5 項的限制 |
| `src/moto_copilot/planner/form.py`（新增） | `PlanForm`、`check_form`、`FormCheck`、`FormError`、`FORM_ERROR_CODES` 與常數 |
| `tests/test_planner_pln1.py`（新增） | 第 7 節 E-2（413 個測試） |

Commit：`d4c0526`（`[Modify] – Add the form check and the trip description guard to planner (PLN-1)`），只在本機，沒有 push。四個檔 `git ls-files --eol` 都是 `i/lf w/lf`。

## 7. Verification

### E-1 pytest（subject `d4c0526` 的程式與測試；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 與本 worklog 之外乾淨）

指令：`.venv/Scripts/python.exe -m pytest -q`（Git Bash，repo 根目錄）。結果：**8816 passed**，exit 0；沒有新增 xfail／skip。BASE `1dc2c91` 時是 8403 個測試，新增的 `tests/test_planner_pln1.py` 有 413 個（8403 ＋ 413 ＝ 8816）。完整輸出：

```text
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 98%]
........................................................................ [ 99%]
................................                                         [100%]
8816 passed in 137.34s (0:02:17)
```

### E-2 AC 對測試（全部 PASS，於 `d4c0526`；`tests/test_planner_pln1.py`）

| AC | 內容 | 測試（括號內是參數化的案例數） | 結果 |
| --- | --- | --- | --- |
| AC(1) | S26、GD-1～GD-3（SPEC-001 7.12 驗收案例表）：「中正路 123 號」「中正路一段 123 號」「123 號 5 樓」與成對的小數經緯度擋下；「國道 3 號」「台 9 線」不擋下；GD-1～GD-3 列出的其他案例（「中正路100巷5弄3號」「中正路 123-1 號」「120.5678 24.1234」擋下；「從中正路上國道 3 號」「台 9 線 120.5 公里處」「12.5, 30.25」不擋下）；全形版本也擋下 | `test_ac1_blocked_addresses_and_coordinates`（24，每一例也核對是哪一條 GD 擋下）、`test_ac1_full_width_versions_are_blocked_too`（24）、`test_ac1_public_road_descriptions_are_not_blocked`（22）、`test_ac1_full_width_public_road_descriptions_are_not_blocked`（22）、`test_gd1_at_most_16_characters_between_the_street_word_and_the_number`、`test_gd1_each_allowed_character_may_be_between`（27）、`test_gd1_other_characters_end_the_house_number_context`（15）、`test_gd1_the_number_must_be_digits_and_then_hao`、`test_gd2_floor_context`、`test_gd3_uses_the_same_function_as_v9`、`test_gd3_gd5_the_guard_calls_the_plan_predicates`、`test_guard_codes_are_in_order_and_both_can_be_present` | PASS |
| AC(2) | 擋下時不需要 Planner（`check_form` 只收表單；計數的假 `PlannerSteps` 屬 PLN-6）；訊息與 U-2 逐字相同；結果物件與例外訊息不含行程描述 | `test_ac2_the_message_is_u2_word_for_word`（從 `ui0_decision_table.md` 的 U-2 列與 SPEC-001 5.5 的列讀出原文比對）、`test_ac2_check_form_needs_no_planner`、`test_ac2_only_the_guard_codes_carry_a_text`、`test_ac2_the_result_keeps_no_part_of_the_trip_description`（哨兵字串同時觸發 GD-1、GD-3、GD-5；`FormCheck`、`FormError` 的 `repr`、`str`、`asdict` 與 `PlanForm` 的 `repr` 都不含哨兵的任何片段）、`test_ac2_the_result_of_a_passing_text_keeps_nothing_either`、`test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description`（35：九個欄位的錯型別與錯值，行程描述是哨兵；訊息含欄位名、不含哨兵與錯的值，`args` 只有 `str`，`__cause__`／`__context__` 是 `None`）、`test_ac2_other_malformed_calls_raise_fixed_messages`（12）、`test_ac2_a_form_changed_after_construction_is_checked_again`、`test_ac2_unreadable_time_zones_raise_fixed_messages`（4） | PASS |
| AC(3) | FM-2 每一個代碼至少一例；全部錯誤一起回傳；出發油量 0 合法、`None` 是 `start_fuel_missing` | `test_ac3_each_code`（41）、`test_ac3_passing_forms`（20：油量 0、0.0、-0.0、100、100.0；有 GPX 而沒有描述；正好 1000 字；正好 24 小時；`+08:00` 換算後在當天等）、`test_ac3_every_code_has_a_case`（13 個代碼都出現）、`test_ac3_all_errors_are_returned_together`（三份表單各 7、7、2 個錯誤）、`test_ac3_the_errors_follow_the_code_order`、`test_ac3_h4_start_fuel_is_required_and_never_defaulted`、`test_fm1_fields_and_conversion_to_plus_8`、`test_fm1_closed_value_sets`、`test_fm2_the_length_is_counted_on_the_text_as_written` | PASS |
| AC(4) | `has_high_precision_decimal` 的正反例 | `test_ac4_high_precision_decimals`（15，含 180.00000、全形、無整數部分、「1.2.34567」）、`test_ac4_not_high_precision_decimals`（15，含 4 位小數、180.00001、1000.12345、5000 位的整數部分）、`test_ac4_huge_digit_strings_do_not_raise`、`test_ac4_has_high_precision_decimal_is_not_a_form_check` | PASS |
| AC(5) | 模組說明寫明 7.12 第 5 項的限制 | `test_ac5_the_module_docstring_states_the_7_12_item_5_limit`（`guard`、`form`、`planner` 三個說明）、`test_ac5_e7_wording`（3） | PASS |
| AC(6) | E-4、E-9 | E-4：autouse fixture `no_network_no_llm`（每個測試）、`test_e4_the_network_guard_is_in_effect`、`test_e4_the_anthropic_client_counter_is_in_effect`。E-9：`test_e9_the_import_checker_catches_what_it_must`、`test_e9_ast_pln1_modules_import_only_the_standard_library_and_plan`（3）、`test_e9_ast_no_deterministic_planner_module_imports_the_llm_part`、`test_e9_python_isolated_bare_import`、`test_e9_python_isolated_check_form_runs_and_loads_nothing_of_the_llm_part`、`test_package_exports` | PASS |
| R-29-PLN1-1 擋下 | 「ride.gpx」「RIDE.GPX」「/home/x」「去程 /tmp/a 休息」「C:\Users\x」；代碼 `free_text_has_file_name`、訊息 `TX_GUARD_FILE` | `test_r29_pln1_1_file_names_and_paths_are_blocked`（12：五個 AC 案例與另外七個，結果恰為 `FormError("free_text_has_file_name", TX_GUARD_FILE)`）、`test_r29_pln1_1_full_width_file_names_and_paths_are_blocked`（12）、`test_r29_pln1_1_the_message_is_tx_guard_file`（與 decision record 的 R-29-3 列逐字比對） | PASS |
| R-29-PLN1-1 不擋下 | 「台 9 線」「國道 3 號」「11/28 出發」「去/回」 | `test_r29_pln1_1_these_are_not_blocked`（4）；四者也在 `NOT_BLOCKED` 中 | PASS |
| R-29-PLN1-1 GD-3 | GD-3 呼叫 `plan.has_coordinate_pair`，`guard.py` 不另寫 | `test_gd3_uses_the_same_function_as_v9`、`test_gd3_gd5_the_guard_calls_the_plan_predicates`（`has_gpx_name`、`starts_like_path` 同樣以替換證明，並記下 `starts_like_path` 收到的每一段） | PASS |
| R-29-PLN1-1 V-9 | 每一個通過 GD-1～GD-5 的行程描述，原樣放進合成 PlanResult 的 `adopted_conditions.free_text`，V-9 沒有違反（FM-2、GD 的全部合格案例） | `test_r29_pln1_1_the_passing_set_is_what_the_cases_say`（本模組 GD 與 FM-2 案例中的全部行程描述，含全形版本，篩出通過 GD 的 54 個；核對 `NOT_BLOCKED` 與全形版本都在內、擋下的都不在內）、`test_r29_pln1_1_every_passing_text_gives_no_v9_violation`（54：`validate_plan_response` 回傳空清單，整份沒有任何違反）、`test_v9_consistency_the_fixture_passes_unchanged`、`test_v9_consistency_the_check_is_sensitive`（6：同一份合成結果放入被擋下的文字時 V-9 確實出現；「去程 /tmp/a 休息」V-9 不報，因為 V-9 只看字串開頭，GD-5 看每一段，這正是 GD-5 比 V-9 嚴的部分）、`test_v9_consistency_on_generated_texts`（5000 個固定種子的合成字串，通過 GD 的超過 1000 個，每一個整段都沒有三個 V-9 問題，每第 10 個也經過 `validate_plan_response`）。宣稱只限於這些案例與字串 | PASS |

其他（self-verification）：`test_long_adversarial_texts_finish_quickly`（8 個 20 萬字元左右的對抗字串，例如「路」後 20 萬個數字、5 萬個「1 號 」；最慢的一個 0.11 秒，寬鬆上限 10 秒）、`test_the_check_does_not_change_its_input`、`test_the_guard_patterns_are_the_documented_sets`。

### E-3 合成資料

測試資料全是合成的：「合成路」「合成山莊」「合成出發錨點」等虛構地名；SPEC-001 與 GD 原文中的範例字串（「中正路 123 號」等，是 Spec 寫定的驗收案例，不是任何人的住址）；虛構的座標數字（「24.1234, 120.5678」等 Spec 範例與「24.98765, 121.54321」等哨兵值，不對應任何騎乘資料）；虛構的 64 位十六進位（`0123456789abcdef` 重複四次）；PlanResult 是 `test_plan_con2.plan_result()` 的合成結果。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`、任何 GPX 或保留行程。

### E-4 沒有網路請求，沒有 LLM 呼叫

每個測試的 autouse fixture 把 `socket.socket.connect`、`socket.create_connection` 換成拋出 `_NetworkUsed` 的函式，`test_e4_the_network_guard_is_in_effect` 證明它生效。同一個 fixture 把 `sys.modules["anthropic"]` 換成假的模組，`Anthropic` 每建立一次就計數；**413 個測試的 fixture 結束時計數都是 0**（`test_e4_the_anthropic_client_counter_is_in_effect` 證明計數器本身會計數，並在結束前歸零）。PLN-1 沒有 `client_factory`（那是 PLN-5），所以以假模組計數。兩個 `python -I` 子行程只匯入與執行本 package，不連網。

### E-5 既有檔案與「不得修改」的路徑

```text
$ git diff --stat 1dc2c91..d4c0526
 .../records/run/run-20261120-oc1-run4.md           |    2 +-
 src/moto_copilot/planner/__init__.py               |   54 ++
 src/moto_copilot/planner/form.py                   |  248 +++++
 src/moto_copilot/planner/guard.py                  |  133 +++
 tests/test_planner_pln1.py                         | 1006 ++++++++++++++++++++
 5 files changed, 1442 insertions(+), 1 deletion(-)

$ git diff --name-only 1dc2c91..d4c0526 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite
（空）

$ git diff --name-only 1dc2c91..d4c0526 -- src/moto_copilot/plan src/moto_copilot/validator src/moto_copilot/sources src/moto_copilot/routing src/moto_copilot/routes experiments app DESIGN.md README.md docs/spec docs/ui prototype pyproject.toml tests/conftest.py ANALYSIS_PLAN.md
（空）
```

`run-20261120-oc1-run4.md` 的那一行是 Orchestrator 在派工之後的 record-only commit `82a0aee`，不是本 Ticket 的變更；本 Ticket 的 commit `d4c0526` 只新增四個檔（`git diff --name-status`：四個 `A`）。`git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/`；diff 中沒有 `sk-ant` 或 `api_key` 字串。四個新檔 `git ls-files --eol` 都是 `i/lf w/lf`。

### E-6 高風險類別的 self-verification（高風險 record §5 的清單；不是 audit）

| 類別 | 核對 | 結果 |
| --- | --- | --- |
| **H-2**（判定 3.2 第 3 項：行程描述的送出前檢查） | `check_form` 在任何外送之前執行、不呼叫外部服務（E-9：不匯入 HTTP client、`anthropic`；子行程中沒有載入 `socket`、`ssl`、`http`）；命中時回傳代碼與固定訊息，沒有「仍然送出」的選項，結果不保存原文（AC(2) 的哨兵測試）；`PlanForm` 的 `repr` 不含行程描述；不寫 log、不開檔、不讀環境變數（AST）。V-9 一致性：通過 GD 的行程描述不會在結果中觸發 V-9（54 個案例與 5000 個合成字串）。測試資料是合成的（E-3），`git ls-files` 沒有私有資料路徑。真正送往語言模型的內容（LM-6）不在本 Ticket；本 Ticket 只提供 `has_high_precision_decimal` | 符合 |
| **H-3**（判定 3.3 第 4 項：隱私限制的說明） | `guard.py` 的說明寫明 7.12 第 5 項：只擋下常見的寫法、以地名或敘述透露的住家位置擋不住、不宣稱通過的行程描述一定不含私人地址；`form.py` 與 `planner/__init__.py` 同樣說明；三個檔都沒有「檔案只留在使用者的電腦上」或同義的宣稱（`test_ac5_e7_wording` 以 CON-1 的禁用詞與另一組英文片語掃描）。本 worklog 的狀態陳述都對應到實際執行的證據；沒有執行的項目寫在第 8 節與第 10 節 | 符合 |
| **H-4**（判定 3.4 第 3 項的同類：出發油量必填、不預設滿油） | `PlanForm` 每個欄位都沒有預設值（`dataclasses.MISSING`）；省略 `start_fuel_pct` 是 `TypeError`；`None` 是 `start_fuel_missing`，表單的值仍是 `None`（沒有被換成 100）；0 合法；NaN、±inf、超出範圍與任意大的 `int` 都是 `start_fuel_out_of_range`；程式中沒有任何把缺值換成滿油的路徑（M26、M27 證明測試會抓到這兩種改法） | 符合 |

### Mutation checks（暫時性；self-verification，不是 audit）

方法：scratchpad 的腳本 `pln1_mutate.py` 對每一項 mutation 以精確字串取代（每個樣式必須正好出現一次），執行 `pytest -q -x -p no:cacheprovider tests/test_planner_pln1.py`，結束後寫回原始位元組；全部結束時三個檔的 SHA-256 與開始時相同（`__init__.py` `9713bad1…`、`form.py` `8b55d440…`、`guard.py` `376bb6e5…`），與 commit `d4c0526` 的內容相同。

第一輪（61 項，最終程式之前）：M31「不檢查出發油量的非有限值」**存活**。分析：它是等價的 mutation：NaN 與 ±inf 本來就不滿足 `0 <= pct <= 100`，那一行 `math.isfinite` 是多餘的。處置：刪掉那一行（以註解說明），M30、M31 改成折返公里數的兩項（那裡的檢查不是多餘的），另加 M62。之後對最終程式重跑**全部 62 項：62 KILLED，0 SURVIVED**。

| # | Mutation | 抓到它的測試（第一個失敗） |
| --- | --- | --- |
| M01 | GD-1／GD-2 不做 NFKC | `test_ac1_full_width_versions_are_blocked_too` |
| M02 | GD-1 的 16 改成 17 | `test_gd1_at_most_16_characters_between_the_street_word_and_the_number` |
| M03 | GD-1 的 16 改成 15 | 同上 |
| M04 | 街道用語去掉「大道」 | `test_ac1_blocked_addresses_and_coordinates`（合成大道 5 號） |
| M05 | 街道用語去掉「街」 | 同上（合成街 8 號） |
| M06 | 數字與「號」之間不允許空白 | 同上（中正路 123 號） |
| M07 | 中間字元去掉「百」 | 同上（合成路一百 3 號） |
| M08 | 中間字元去掉「-」 | 同上（中正路 123-1 號） |
| M09 | 中間字元去掉「之」 | 同上（合成路十二巷之 6 號） |
| M10 | 中間字元加上「上」 | `test_gd1_other_characters_end_the_house_number_context` |
| M11 | 拿掉 GD-2 | `test_ac1_blocked_addresses_and_coordinates`（123 號 5 樓） |
| M12 | 拿掉 GD-3 | 同上（24.1234, 120.5678） |
| M13 | GD-5 只看整段文字的開頭 | `test_gd3_gd5_the_guard_calls_the_plan_predicates` |
| M14 | GD-5 不呼叫 `has_gpx_name` | 同上 |
| M15 | GD-5 只以半形空格切開 | 同上 |
| M16 | 5 位小數改成 4 位 | `test_ac4_not_high_precision_decimals`（24.1234） |
| M17 | ≤ 180 改成 ＜ 180 | `test_ac4_high_precision_decimals`（180.00000） |
| M18 | ≤ 180 改成 ＜ 181 | `test_ac4_not_high_precision_decimals`（180.00001） |
| M19 | 整數部分不取完整的一段 | 同上（1000.12345） |
| M20 | `has_high_precision_decimal` 不做 NFKC | `test_ac4_high_precision_decimals`（全形） |
| M21 | `free_text_blocked` 沒有訊息 | `test_ac2_the_message_is_u2_word_for_word` |
| M22 | 判斷式接受 `str` 子類別 | `test_ac2_other_malformed_calls_raise_fixed_messages` |
| M23 | 判斷式的錯誤訊息回顯值 | 同上 |
| M24 | `guard.py` 自己寫座標對（行為相同） | `test_gd3_uses_the_same_function_as_v9` |
| M25 | `guard.py` 匯入 `anthropic` | `test_e9_ast_pln1_modules_import_only_the_standard_library_and_plan` |
| M26 | 缺出發油量不報錯 | `test_ac2_only_the_guard_codes_carry_a_text` |
| M27 | 出發油量預設 100.0（滿油） | `test_ac3_h4_start_fuel_is_required_and_never_defaulted` |
| M28 | 出發油量 0 不合法 | `test_ac3_passing_forms` |
| M29 | 出發油量 100 不合法 | 同上 |
| M30 | 折返公里數對任何數呼叫 `isfinite` | `test_ac3_each_code`（`-(10**400)`：`OverflowError`） |
| M31 | 折返公里數不檢查非有限 | `test_ac3_each_code`（NaN） |
| M62 | 出發油量以 `float` 比較 | `test_ac3_each_code`（`10**400`：`OverflowError`） |
| M32 | 只有空白不算沒有描述 | `test_ac3_each_code`（三個空格） |
| M33 | `no_route_input` 不看 GPX | `test_ac3_passing_forms` |
| M34 | 1000 字就算太長 | 同上 |
| M35 | 以 NFKC 之後的長度計 | `test_fm2_the_length_is_counted_on_the_text_as_written` |
| M36 | `check_form` 不呼叫輸入保護 | `test_ac1_blocked_addresses_and_coordinates` |
| M37 | GPX 代號接受大寫 | `test_ac3_each_code` |
| M38 | GPX 代號用 `match` 而不是 `fullmatch` | 同上（65 字元） |
| M39 | 拿掉 `turnaround_without_gpx` | `test_ac2_only_the_guard_codes_carry_a_text` |
| M40 | 折返公里數 0 合法 | `test_ac3_each_code` |
| M41 | 出發日期以 UTC 判斷 | `test_ac2_a_form_changed_after_construction_is_checked_again` |
| M42 | `check_form` 不再換算時區 | 同上 |
| M43 | `PlanForm` 不換算成 `+08:00` | `test_fm1_fields_and_conversion_to_plus_8` |
| M44 | 期限等於出發時間算合法 | `test_ac3_each_code` |
| M45 | 正好 24 小時算超過 | `test_ac3_passing_forms` |
| M46 | 拿掉 `naive_datetime` | `test_ac3_each_code` |
| M47 | 只回傳第一個錯誤 | `test_guard_codes_are_in_order_and_both_can_be_present` |
| M48 | `FormCheck` 保存行程描述 | `test_ac2_the_result_keeps_no_part_of_the_trip_description` |
| M49 | `PlanForm` 的 `repr` 含行程描述 | 同上 |
| M50 | 數字欄位接受 `bool` | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M51 | `plan_date` 接受 `datetime` | 同上 |
| M52 | `check_form` 不再檢查型別 | `test_ac2_a_form_changed_after_construction_is_checked_again` |
| M53 | 型別錯誤的訊息回顯值 | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M54 | 保留例外鏈（`raise … from exc`） | `test_ac2_unreadable_time_zones_raise_fixed_messages` |
| M55 | 溢位不攔下 | 同上（`datetime.max`） |
| M56 | 不檢查 `trip_type` 的值 | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M57 | 不檢查 `data_mode` 的值 | 同上 |
| M58 | GD-5 的訊息用 U-2 的文字 | `test_r29_pln1_1_file_names_and_paths_are_blocked` |
| M59 | `check_form` 不檢查參數型別 | `test_ac2_other_malformed_calls_raise_fixed_messages` |
| M60 | `__all__` 少一個名稱 | `test_package_exports` |
| M61 | `planner/__init__.py` 匯入 `http.client` | `test_e9_ast_pln1_modules_import_only_the_standard_library_and_plan` |

### E-7 用語

新增的程式、文字與本 worklog 不把保守估計稱為 P90 或百分位數、不寫官方警特報、不與 Google Maps 比較、不把任何門檻或啟發式寫成已驗證（`free_text_too_long` 的 1000 字寫明是成本控制的 MVP 設定、沒有以真實使用測試）、不宣稱檔案只留在使用者的電腦上、不宣稱行程描述一定不含私人地址。合成資料的結果不寫成產品表現；沒有任何 mock 或 scripted 的結果被寫成 LLM 的實際表現、AB-1／AB-9 或 E2 的結果。

## 8. Concerns（都不阻擋）

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | **GD-1 解讀的邊界**（D-2）：「16 個字元以內」不含最後的數字，數字與「號」之間的空白不限長度。兩者都只會多擋、不會少擋；驗收案例都符合。若 DA 的原意是把最後的數字也算進 16 個字元，或要限制空白長度，屬 GD-1 的 clarification | Design Authority（確認；不需要修改即可結案） |
| C-2 | **GD-1 依樣式會擋下的公開寫法**：街道用語本身出現在道路名稱中時，例如「…快速道路 1 號」「合成路 3 號線」這類寫法會被擋下（7.12 第 4 項「誤擋」的同類）。依 GD-1 的定義照實作，沒有放寬 | Design Authority（知悉）；介面說明屬 G-APP |
| C-3 | **擋不住的寫法**（7.12 第 5 項的具體例子，模組說明已寫明限制）：中文數字的門牌（「中正路一二三號」）、NFKC 不會轉成 ASCII 的其他數字系統、以零寬字元（U+200B，`str.isspace` 為假）黏在前面的路徑（「\u200b/home」；V-9 同樣不報，兩者一致）、句中黏在其他字後面的路徑（「去程/tmp/a」；QDA-29-02 已知的殘餘，PLN-2 的 UN-2a 以 `invalid_output` fail closed） | Design Authority（G-DOC、G-APP 的限制說明） |
| C-4 | `FormError` 只有代碼與訊息，沒有欄位名稱（FM-2 沒有定義）；`naive_datetime` 不分是哪一個時間。介面若要標示到欄位，由 G-APP 依代碼對應 | G-APP 的 Design Authority |
| C-5 | **FM-1 的型別嚴格度**（D-7）：只接受正好的 `int`／`float`／`str`／`date`／`datetime`，不接受子類別（例如 numpy 的數字、pandas 的 `Timestamp`）。Streamlit 的元件回傳內建型別；G-APP 組表單時若用到其他型別，要先轉成內建型別 | G-APP 的 Executor／Design Authority |
| C-6 | `trip_type`、`data_mode` 的值不在封閉集合時是 `ValueError`，不是 FM-2 的代碼（FM-2 沒有這兩者的代碼）；介面以選單提供時不會發生 | Design Authority（知悉） |
| C-7 | 測試匯入 `test_plan_con1`、`test_plan_con2` 的輔助函式（`plan_result()`、`_wording_violations`、`SPEC_001`、`DECISION_QDA`），沿用 `test_plan_con2` 匯入 `test_plan_con1` 的做法；那兩個檔之後若改動輔助函式，本測試要跟著調整 | 之後修改那兩個檔的 Ticket 的 Executor；Orchestrator |

## 9. Audit status

Independent audit（R1）尚未進行，由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 與 mutation checks 不是 audit。

## 10. Remaining work

- R1 audit；之後依 findings 做 targeted correction（若有）。
- 不在本 Ticket、仍待之後的工作：PLN-6 以計數的假 `PlannerSteps` 證明擋下時沒有呼叫 Planner；PLN-5 的 LM-6 接線（呼叫 `has_high_precision_decimal` 與 `plan` 的三個判斷式）；PLN-2 的 UN-2a；G-APP 的介面文字與 U-3；G-E2 的題目檢查；G-DOC 的限制說明。
- NOT RUN：真實的語言模型呼叫（W-PLN-LIVE，本 Ticket 不需要）；Streamlit 介面（G-APP）。
