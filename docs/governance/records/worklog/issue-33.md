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

## 11. Targeted correction：DA 裁決 QDA-33-01～03（R-33-1～R-33-6；R1 之後）

本節是追加的紀錄；第 1～10 節的文字不改。

| 欄位 | 內容 |
| --- | --- |
| 依據 | R1 audit `docs/governance/records/audit/issue-33-c1-r1.md`（Codex，commit `0c87cad`，`Verdict: PASS`，沒有 implementation finding；第 7 節把 C-1～C-3 提為 routing signals QDA-33-01～03）；DA 裁決 `docs/governance/records/decisions/decision-20261121-issue33-qda.md` 與 `derivation-spec-pln.md` §13 的 CL-PLN-5～CL-PLN-7（commit `0c702b1`）。全文讀過，以 record 的原文與表格為準 |
| 派工 | Orchestrator 以 `SendMessage` 續派同一個 Executor（agentId `a5f5305d4d969c0c7`），起點 HEAD `0c702b1` |
| 範圍 | 只改 `src/moto_copilot/planner/guard.py`、`tests/test_planner_pln1.py` 與本 worklog（R-33 第 4.1 節）。`form.py`、`__init__.py`、`plan/`、`validator/`、`sources/`、其他既有測試、FM-6 的檔都沒有改（E-5）。沒有新增代碼、文字常數或公開名稱（GD-6、GD-7 的輔助函式是私有的，`guard.__all__` 不變，所以不需要改 `__init__.py`） |
| 狀態 | **R-33-1～R-33-4、R-33-6 完成；R-33-5 除了一列以外完成；回報 `BLOCKED`（只限那一列）**：record 第 2.1 節案例表第 7 列與 GD-1 原文矛盾（第 11.1 節），required authority = Design Authority。其他部分不受影響，照做並驗證 |

### 11.1 BLOCKED-33-1：CL-PLN-5 案例表第 7 列

record 第 2.1 節第 7 列：`合成路一段`＋15 個空白＋`123 號` → 「不擋下（填充 17 個）」。17 是從「路」起算（「一段」＋15 個空白）。但「段」本身也是 GD-1 的街道用語（GD-1：「路」「街」「大道」「巷」「弄」「段」），從「段」起算的填充只有 15 個空白（≤ 16），接著是 `123 號`，所以依 GD-1 的原文**必然擋下**。實測：修改前的程式（`d4c0526`）與修改後都是 `has_street_number(...) == True`；只看 `段`＋15 個空白＋`123 號` 也是 `True`。要讓第 7 列成立，只能改 GD-1 的規則（例如某些街道用語不另起算），那不是 Executor 可以做的事。

**給 Design Authority 的問題**：「段」同時是 GD-1 的街道用語與填充字元。`合成路一段`＋15 個空白＋`123 號` 從「段」起算只有 15 個填充字元。請裁決：
- (a) 第 7 列改為「擋下」：GD-1 不變，任何一個街道用語起算符合就擋下（與 record 第 2.1 節「限制長度只會讓更長的號碼繞過檢查（fail open）」的方向一致）；或
- (b) 改寫 GD-1，讓「段」「巷」「弄」在前面已經有街道用語時不另外起算。這是 GD-1 的規則變更，會讓 `合成路一段`＋13～16 個空白＋`號` 這類寫法不被擋下（fail open 的方向）；需要寫出新的規則與驗收案例。

在裁決之前，測試只放第 1～6 列（`test_r33_cl_pln_5_the_16_characters_are_filler_only`，6 例），第 7 列不寫成任何一種期待值；程式照 GD-1 的原文（結果是擋下）。

### 11.2 實作（`guard.py`）

| R | 實作 |
| --- | --- |
| R-33-1（CL-PLN-7 第 1 點；CL-PLN-5 不變） | `_DIGIT = 0-9〇零一二兩三四五六七八九十百千`。GD-1：`(?:路\|街\|大道\|巷\|弄\|段)[\s` `_DIGIT` `段巷弄之\-]{0,16}?[` `_DIGIT` `]++\s*+號`；填充字元因此加入 `〇零兩千`（原有的一～十、百仍在）。GD-2：`(?<![` `_DIGIT` `])[` `_DIGIT` `]++\s*+號\s*+[` `_DIGIT` `]++\s*+樓`。一段數字可以混用兩類字元。CL-PLN-5 的讀法不變：16 只計填充字元，最後一段數字與「號」前的空白不限長度。possessive 量詞的論證不變（較短的一段數字之後一定還是數字，不可能接空白與「號」） |
| R-33-2（GD-6） | `_OTHER_DIGIT = (?![0-9])\d`：`str` 樣式的 `\d` 是 Unicode `Nd`，前瞻排除 ASCII 0～9。在 NFKC 之後的文字上判斷（NFKC 會把全形數字與數學數字變成 ASCII，所以「𝟙𝟚𝟛」不是 GD-6，而是照 ASCII 數字處理）。代碼 `free_text_blocked`，訊息 U-2；沒有新增代碼或文字。中文數字是 `Lo`、〇 是 `Nl`，不是 `Nd`，所以不受 GD-6 影響 |
| R-33-3（GD-7） | `_views(normalized)`：NFKC 之後的文字，以及去掉 `unicodedata.category` 為 `Cf`、`Co`、`Cn` 的字元之後的文字（兩者相同時只有一份）。`check_free_text` 與公開的 `has_street_number`、`has_floor_number`、`has_file_name_or_path` 都在每一份上判定，任一份成立就擋下。GD-3 對每一份呼叫 `plan.has_coordinate_pair`，GD-5 對每一份呼叫 `plan.has_gpx_name` 與（每一段）`plan.starts_like_path`；沒有另寫座標或路徑的判斷。去掉字元的副本只用來判定，不回傳、不保存；送出的文字（`PlanForm.free_text`）不改。GD-6 在第一份上判定（去掉 `Cf`／`Co`／`Cn` 不會增加或減少 `Nd` 字元） |
| R-33-4 | 模組說明改寫：數字的字元集、CL-PLN-5 的讀法、GD-6、GD-7、`has_high_precision_decimal` 維持 ASCII；限制段落列出 record 第 2.3 節「維持為已知限制」的各項（與其他文字黏連的路徑、括號中的路徑、不寫「號」的門牌、以地名、店名或敘述透露的位置）與第 2.2 節容許的誤擋（`合成路 3 號線`、`快速道路 1 號`）；並寫明 P1～P6 的道路寫法不被擋下。原有的限制句（只擋下常見的寫法、「我家巷口的超商」、不宣稱一定不含私人地址）保留 |
| CL-PLN-7 第 4 點 | `has_high_precision_decimal` 不變（ASCII）；測試 `test_r33_has_high_precision_decimal_stays_ascii` |

### 11.3 R-33-5 的測試（全部 PASS；`tests/test_planner_pln1.py` 新增的 R-33 一節）

| 要求 | 測試（案例數） |
| --- | --- |
| record 2.1 的案例（第 1～6 列；第 7 列見 11.1） | `test_r33_cl_pln_5_the_16_characters_are_filler_only`（6） |
| 2.2 的兩個誤擋（擋下） | `test_r33_cl_pln_6_allowed_over_blocks_are_blocked`（2） |
| CL-PLN-6：P1～P6 單獨出現與接在街名之後都不擋下 | `test_r33_cl_pln_6_road_writings_are_not_blocked`（32：P1「國道 3 號」「國道3號」「國道三號」；P2「台 9 線」「臺9線」「台7甲線」「台三線」；P3「縣道 118」「縣道118線」「縣道一一八」；P4「市道 101」「市道101甲線」；P5「鄉道」「鄉道投 71 線」；P6「投71線」；接在街名之後 17 例，含 record 的「從合成路上國道 3 號」「合成路接台 9 線」「合成路往縣道 118」，以及沒有連接詞的「合成路國道 3 號」「合成路台9線」「合成段臺 9 線」「合成街縣道118線」「合成巷市道101甲線」「合成路鄉道」等；每一例也核對全形版本與 `check_form`） |
| 2.3 第 1 點：中文數字的擋下 | `test_r33_cl_pln_7_chinese_numeral_house_numbers_are_blocked`（11：record 的五例「合成路一二三號」「合成路三十五號」「合成路一段三號」「三號五樓」「一二三號 五樓」，另加 6 例）、`test_r33_cl_pln_7_the_new_filler_characters`（4：〇零兩千之後接空白，確認是填充字元） |
| 2.3 第 1 點：中文數字的不擋下 | `test_r33_cl_pln_7_chinese_numeral_road_writings_are_not_blocked`（10：record 的五例「國道三號」「從合成路上國道三號」「台三線」「縣道一一八」「第三號出口」，另加 5 例） |
| GD-6 | `test_r33_gd6_other_digits_are_blocked_with_u2`（7：record 的「合成路 ١٢٣ 號」「١٢٣ 號 ٥ 樓」「合成路 १२३ 號」與單獨的「٣」，另加泰文、孟加拉數字與 R1 的「٢٥.٣٤٥٦,١٢١.٦٧٨٩」；結果恰為 `FormError("free_text_blocked", U-2)`）、`test_r33_gd6_digits_that_nfkc_makes_ascii_are_gd1_not_gd6`、`test_r33_has_high_precision_decimal_stays_ascii` |
| GD-7：R1 的五個零寬繞過擋下 | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern`（14：R1 第 6 節的 `合成路​123號`、`合成路12​3號`、`​/home/synthetic`、`ride.g​px`、`25.3456​,121.6789`；另加 U+2060、U+FEFF、U+00AD、私用區 U+E000（Co）、未指派 U+0378（Cn）、標籤字元 U+E0001、U+200D 前置的路徑、同時兩個代碼、只在第一份看法成立的座標對）、`test_r33_gd7_the_public_predicates_use_both_views`、`test_r33_gd7_both_views_matter` |
| GD-7：只含這類字元不擋下、送出的文字不改 | `test_r33_gd7_hidden_characters_alone_are_not_blocked`（5：零寬連接字的家庭表情符號、U+200B、U+200D、U+FEFF、U+FE0F；每一例 `PlanForm.free_text` 在檢查之後與原文相同）、`test_r33_gd7_removes_only_cf_co_cn` |
| GD-3、GD-5 仍呼叫 `plan`，只多一份輸入 | `test_r33_gd7_gd3_and_gd5_still_call_the_plan_functions_on_both_views`（記下 `has_coordinate_pair` 收到的兩份文字與 `starts_like_path` 收到的四段）；既有的 `test_gd3_uses_the_same_function_as_v9`、`test_gd3_gd5_the_guard_calls_the_plan_predicates` 不變並通過 |
| 「通過 GD 就沒有 V-9 違反」涵蓋新的合格案例 | `_candidate_texts()` 加入全部 R-33 案例（`R33_TEXTS`），通過 GD 的從 54 個變成 104 個，`test_r29_pln1_1_every_passing_text_gives_no_v9_violation`（104）都通過；`test_r33_the_passing_set_includes_the_r33_cases` 核對 R-33 的不擋下案例都在內、擋下的都不在內；另加 `test_r33_gd7_on_generated_texts`（3000 個固定種子的合成字串，字母表含 Cf、Co、Cn、Nd 字元與中文數字；通過 GD 的超過 300 個，每一個在兩份看法上都沒有三個 V-9 問題、沒有 GD-6 的數字，每第 10 個也經過 `validate_plan_response`）。宣稱只限於這些案例與字串 |

### 11.4 改動的既有斷言（R-33-5；沒有刪除任何案例）

| # | 測試 | 原斷言 | 新斷言 | 理由 |
| --- | --- | --- | --- | --- |
| A-1 | `test_gd1_at_most_16_characters_between_the_street_word_and_the_number` | `assert not has_street_number("合成路" + "一" * 17 + "3號")` | `assert has_street_number(...)`；並新增 `assert not has_street_number("合成路" + "之" * 17 + "3號")`，保留「17 個填充字元不擋下」的邊界 | CL-PLN-7：「一」是 GD-1 的數字，`一`×17＋`3` 是最後一段數字（CL-PLN-5：不限長度），不再是 17 個填充字元 |
| A-2 | `test_gd1_other_characters_end_the_house_number_context` 與 `test_gd1_each_allowed_character_may_be_between` | 「零」「兩」「〇」在前者（期待不擋下） | 三者移到後者（期待擋下）；後者另加「千」。前者 15 → 12 例，後者 27 → 31 例，案例沒有刪除 | CL-PLN-7：〇零兩千加入填充字元，也是數字 |
| A-3 | `test_gd1_the_number_must_be_digits_and_then_hao` | `assert not has_street_number("合成路三號")` | `assert has_street_number("合成路三號")` | CL-PLN-7：中文數字是 GD-1 的數字 |
| A-4 | `test_r29_pln1_1_the_passing_set_is_what_the_cases_say` | `assert len(passing) == 54` | `assert len(passing) == 104` | R-33-5 要求「通過 GD 就沒有 V-9」的檢查涵蓋新的合格案例，`_candidate_texts()` 因此加入 R-33 的案例；原有的 54 個都還在（同一個測試的其他斷言不變並通過） |
| A-5 | `test_the_guard_patterns_are_the_documented_sets` | `G._STREET_FILLER == r"[\s0-9一二三四五六七八九十百段巷弄之\-]"` | `== r"[\s0-9〇零一二兩三四五六七八九十百千段巷弄之\-]"` | CL-PLN-7：填充字元加入 〇零兩千 |

另外只增加、不改斷言的修改：`_candidate_texts()` 加一行 `texts_ += R33_TEXTS`；匯入 `unicodedata`。其他既有測試（含 `NOT_BLOCKED` 的 22 例、`BLOCKED_ADDRESS` 的 24 例、R-29 的案例、兩個 GD-3／GD-5 的替換測試、5000 個合成字串的測試）都沒有改並且通過：GD-7 在兩份看法相同時只有一份，所以既有替換測試記下的呼叫不變。

### 11.5 Mutation checks（暫時性；self-verification，不是 audit）

方法同第 7 節：scratchpad 的腳本 `pln1_mutate_r33.py`（由 `pln1_mutate.py` 複製）對每一項 mutation 以精確字串取代（每個樣式必須正好出現一次），執行 `pytest -q -x -p no:cacheprovider tests/test_planner_pln1.py`，結束後寫回原始位元組；結束時三個檔的 SHA-256 與開始時相同（`guard.py` `72cdc38d…`，等於 commit `11713de` 的內容；`form.py` `8b55d440…`、`__init__.py` `9713bad1…` 不變）。

- **原有的 62 項全部再跑一次**：`form.py`、`__init__.py` 的 mutation 與 `guard.py` 中樣式沒有變的 mutation 照原字串；`guard.py` 程式改過的 7 項（M06、M07、M11～M15）改寫成對新程式的同一個語義改動（例如 M11「拿掉 GD-2」現在拿掉 `or _floor_number(views)`；M07「填充字元去掉百」現在是 `_DIGIT.replace("百", "")` 只用在填充字元）。
- **新增 18 項**（N01～N18）：中文數字（最後一段數字、GD-2、填充字元的 〇零兩千、單獨去掉千或兩）、GD-6（拿掉、連 ASCII 也擋、代碼錯）、GD-7（拿掉、只留第二份看法、只去掉 Cf、只去掉 Cf 與 Co、多去掉 Mn 與 So、三個公開判斷式只看一份、GD-3 只看第一份）、`has_high_precision_decimal` 接受其他 `Nd`。
- 第一次執行在印出第 66 項的結果時因主控台編碼（cp950）中斷（檔案已在 `finally` 中還原）；以 `PYTHONIOENCODING=utf-8` 重跑全部。N18 的樣式第一次寫錯縮排（腳本回報「pattern occurs 0 times」而停止，沒有改任何檔），修正樣式後單獨執行。

**結果：80 項（原有 62＋新增 18），80 KILLED，0 SURVIVED。**

| # | Mutation | 結果 | 抓到它的測試（第一個失敗） |
| --- | --- | --- | --- |
| M01 | GD-1/GD-2 without NFKC | KILLED | `test_ac1_full_width_public_road_descriptions_are_not_blocked` |
| M02 | GD-1 bound 16 -> 17 | KILLED | `test_gd1_at_most_16_characters_between_the_street_word_and_the_number` |
| M03 | GD-1 bound 16 -> 15 | KILLED | `test_gd1_at_most_16_characters_between_the_street_word_and_the_number` |
| M04 | GD-1 without 大道 | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M05 | GD-1 without 街 | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M06 | GD-1 no white space before 號 | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M07 | GD-1 filler without 百 | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M08 | GD-1 filler without - | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M09 | GD-1 filler without 之 | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M10 | GD-1 filler with 上 | KILLED | `test_gd1_other_characters_end_the_house_number_context` |
| M11 | GD-2 removed | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M12 | GD-3 removed | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M13 | GD-5 whole text only | KILLED | `test_gd3_gd5_the_guard_calls_the_plan_predicates` |
| M14 | GD-5 without has_gpx_name | KILLED | `test_gd3_gd5_the_guard_calls_the_plan_predicates` |
| M15 | GD-5 split at ' ' only | KILLED | `test_gd3_gd5_the_guard_calls_the_plan_predicates` |
| M16 | 5 decimals -> 4 | KILLED | `test_ac4_not_high_precision_decimals` |
| M17 | <= 180 -> < 180 | KILLED | `test_ac4_high_precision_decimals` |
| M18 | <= 180 -> < 181 | KILLED | `test_ac4_not_high_precision_decimals` |
| M19 | integer part not whole | KILLED | `test_ac4_not_high_precision_decimals` |
| M20 | high precision without NFKC | KILLED | `test_ac4_high_precision_decimals` |
| M21 | blocked message None | KILLED | `test_ac2_the_message_is_u2_word_for_word` |
| M22 | guard accepts str subclasses | KILLED | `test_ac2_other_malformed_calls_raise_fixed_messages` |
| M23 | guard error echoes the value | KILLED | `test_ac2_other_malformed_calls_raise_fixed_messages` |
| M24 | guard writes its own coordinate test | KILLED | `test_gd3_uses_the_same_function_as_v9 - as...` |
| M25 | guard imports anthropic | KILLED | `test_e9_ast_pln1_modules_import_only_the_standard_library_and_plan` |
| M26 | missing start fuel accepted | KILLED | `test_ac2_only_the_guard_codes_carry_a_text` |
| M27 | start fuel defaults to a full tank | KILLED | `test_ac3_h4_start_fuel_is_required_and_never_defaulted` |
| M28 | start fuel 0 excluded | KILLED | `test_ac3_passing_forms` |
| M29 | start fuel 100 excluded | KILLED | `test_ac3_passing_forms` |
| M30 | turnaround: isfinite on every number | KILLED | `test_ac3_each_code` |
| M31 | turnaround: no non-finite check | KILLED | `test_ac3_each_code` |
| M62 | start fuel compared as float | KILLED | `test_ac3_each_code` |
| M32 | white space only is not blank | KILLED | `test_ac3_each_code` |
| M33 | no_route_input ignores the GPX | KILLED | `test_ac3_passing_forms` |
| M34 | too long at 1000 | KILLED | `test_ac3_passing_forms` |
| M35 | length after NFKC | KILLED | `test_fm2_the_length_is_counted_on_the_text_as_written` |
| M36 | guard not called | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M37 | GPX ref upper case allowed | KILLED | `test_ac3_each_code` |
| M38 | GPX ref match not fullmatch | KILLED | `test_ac3_each_code` |
| M39 | turnaround_without_gpx removed | KILLED | `test_ac2_only_the_guard_codes_carry_a_text` |
| M40 | turnaround 0 allowed | KILLED | `test_ac3_each_code` |
| M41 | departure date in UTC | KILLED | `test_ac2_a_form_changed_after_construction_is_checked_again` |
| M42 | check_form does not convert again | KILLED | `test_ac2_a_form_changed_after_construction_is_checked_again` |
| M43 | PlanForm does not convert | KILLED | `test_fm1_fields_and_conversion_to_plus_8` |
| M44 | deadline equal accepted | KILLED | `test_ac3_each_code` |
| M45 | window of exactly 24 h rejected | KILLED | `test_ac3_passing_forms` |
| M46 | naive_datetime removed | KILLED | `test_ac3_each_code` |
| M47 | only the first error | KILLED | `test_guard_codes_are_in_order_and_both_can_be_present` |
| M48 | FormCheck keeps the trip description | KILLED | `test_ac2_the_result_keeps_no_part_of_the_trip_description` |
| M49 | PlanForm repr shows the trip description | KILLED | `test_ac2_the_result_keeps_no_part_of_the_trip_description` |
| M50 | bool accepted as a number | KILLED | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M51 | datetime accepted as plan_date | KILLED | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M52 | check_form does not check types again | KILLED | `test_ac2_a_form_changed_after_construction_is_checked_again` |
| M53 | type error echoes the value | KILLED | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M54 | chained exception kept | KILLED | `test_ac2_unreadable_time_zones_raise_fixed_messages` |
| M55 | overflow not caught | KILLED | `test_ac2_unreadable_time_zones_raise_fixed_messages` |
| M56 | trip_type values not checked | KILLED | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M57 | data_mode values not checked | KILLED | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M58 | file-name message is the address message | KILLED | `test_r29_pln1_1_file_names_and_paths_are_blocked` |
| M59 | check_form accepts anything | KILLED | `test_ac2_other_malformed_calls_raise_fixed_messages` |
| M60 | export missing | KILLED | `test_package_exports - AssertionError: ass...` |
| M61 | package imports an HTTP client | KILLED | `test_e9_ast_pln1_modules_import_only_the_standard_library_and_plan` |
| N01 | GD-1 last number ASCII only | KILLED | `test_gd1_at_most_16_characters_between_the_street_word_and_the_number` |
| N02 | GD-2 numbers ASCII only | KILLED | `test_r33_cl_pln_7_chinese_numeral_house_numbers_are_blocked` |
| N03 | filler without 〇零兩千 | KILLED | `test_r33_cl_pln_7_chinese_numeral_house_numbers_are_blocked` |
| N04 | digits without 千 | KILLED | `test_gd1_each_allowed_character_may_be_between` |
| N05 | digits without 兩 | KILLED | `test_gd1_each_allowed_character_may_be_between` |
| N06 | GD-6 removed | KILLED | `test_r33_gd6_other_digits_are_blocked_with_u2` |
| N07 | GD-6 also ASCII digits | KILLED | `test_ac1_public_road_descriptions_are_not_blocked` |
| N08 | GD-7 removed | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N09 | GD-7 second view replaces the first | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N10 | GD-7 removes Cf only | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N11 | GD-7 removes Cf and Co only | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N12 | GD-7 also removes Mn and So | KILLED | `test_r33_gd7_removes_only_cf_co_cn - Asser...` |
| N13 | has_street_number one view | KILLED | `test_r33_gd7_the_public_predicates_use_both_views` |
| N14 | has_floor_number one view | KILLED | `test_r33_gd7_the_public_predicates_use_both_views` |
| N15 | has_file_name_or_path one view | KILLED | `test_r33_gd7_the_public_predicates_use_both_views` |
| N16 | GD-3 on the first view only | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N17 | high precision accepts other Nd | KILLED | `test_r33_has_high_precision_decimal_stays_ascii` |
| N18 | GD-6 code is the file-name code | KILLED | `test_r33_gd6_other_digits_are_blocked_with_u2` |

### 11.6 E-1 pytest（subject `11713de`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 與本 worklog 之外乾淨）

指令：`.venv/Scripts/python.exe -m pytest -q`（Git Bash，repo 根目錄）。結果：**8966 passed**，exit 0；沒有新增 xfail／skip。`tests/test_planner_pln1.py` 從 413 個變成 563 個（8816 − 413 ＋ 563 ＝ 8966）。完整輸出：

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
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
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
........................................................................ [ 48%]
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
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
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
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
......................................                                   [100%]
8966 passed in 137.32s (0:02:17)
```

### 11.7 E-5、E-6、E-7

```text
$ git diff --stat 0c702b1..11713de
 src/moto_copilot/planner/guard.py | 130 +++++++++++++++------
 tests/test_planner_pln1.py        | 239 +++++++++++++++++++++++++++++++++++++-
 2 files changed, 325 insertions(+), 44 deletions(-)

$ git diff --name-only 0c702b1..11713de -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite
（空）

$ git diff --name-only 0c702b1..11713de -- src/moto_copilot/plan src/moto_copilot/planner/form.py src/moto_copilot/planner/__init__.py src/moto_copilot/validator src/moto_copilot/sources src/moto_copilot/routing src/moto_copilot/routes experiments app DESIGN.md README.md docs/spec docs/ui prototype pyproject.toml tests/conftest.py ANALYSIS_PLAN.md
（空）

$ git diff --name-status 0c702b1..11713de
M	src/moto_copilot/planner/guard.py
M	tests/test_planner_pln1.py
```

`git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/`。兩個檔 `git ls-files --eol` 都是 `i/lf w/lf`。

- **H-2**：GD 擋下更多私人位置的寫法（中文數字門牌、其他文字系統的數字、Cf／Co／Cn 字元的繞過），不擋下 P1～P6 的道路寫法（32 例）；結果與例外仍不保存或回顯行程描述（既有的哨兵測試不變並通過；GD-7 的副本只在函式內）；送出的文字不改；仍不匯入 HTTP client 或 `anthropic`（E-9 不變並通過）。測試資料都是合成的（虛構地名、Spec 與 record 的範例字串、R1 自行設計的合成輸入）。
- **H-3**：模組說明依 R-33-4 寫出限制（第 11.2 節）；沒有「行程描述一定不含私人位置」或「檔案只留在使用者的電腦上」的宣稱（`test_ac5_*` 不變並通過）。
- **H-4**：`form.py` 沒有改，出發油量的檢查不變（M26、M27 仍 KILLED）。
- **E-7**：新文字不含 P90、百分位、官方警特報、Google Maps、已驗證的宣稱。

### 11.8 C-1～C-3 的處置（R-33-6）

| Concern | 處置 |
| --- | --- |
| C-1（GD-1 的 16 個字元） | 依 `decision-20261121-issue33-qda.md` 第 2.1 節（CL-PLN-5）：維持現行讀法；第 1～6 列有測試。**第 7 列與 GD-1 原文矛盾，BLOCKED-33-1**（第 11.1 節），required authority = Design Authority |
| C-2（與門牌同形的道路寫法） | 依同一 record 第 2.2 節（CL-PLN-6）：`合成路 3 號線`、`快速道路 1 號` 是 7.12 第 4 項容許的誤擋（測試擋下）；P1～P6 與接在街名之後的寫法不擋下（32 例）。詞彙表的公路名稱屬 R-33-KB-1（G-KB） |
| C-3（擋不住的寫法） | 依同一 record 第 2.3 節（CL-PLN-7）：中文數字門牌、其他 `Nd` 數字（GD-6）與零寬字元的繞過（GD-7）改為擋下；黏連的路徑、括號中的路徑、不寫「號」的門牌、以敘述透露的位置維持為已知限制，寫在模組說明（R-33-4），介面與報告的說明屬 R-33-DOC-1（G-APP、G-DOC） |

### 11.9 新的 concerns（都不阻擋，BLOCKED-33-1 除外）

| # | Concern | Owner |
| --- | --- | --- |
| BLOCKED-33-1 | 第 11.1 節：CL-PLN-5 案例表第 7 列與 GD-1 原文矛盾 | **Design Authority**（阻擋 R-33-5 的這一列；其他部分已完成） |
| C-10 | GD-7 只去掉 `Cf`、`Co`、`Cn`。組合記號（`Mn`，例如 U+0301）、符號（`So`，例如 ★、🏍）放在街道用語與數字之間時不去掉，`合成路́123號`、`合成路★123號` 不被擋下（`test_r33_gd7_removes_only_cf_co_cn` 照 CL-PLN-7 的字面寫定這個結果）。擴大要由 DA 決定 | Design Authority；限制說明屬 G-APP、G-DOC |
| C-9 | 中文數字加入之後，「合成路兩號出口」「合成路十字口三號」這類與門牌同形的寫法也會擋下（7.12 第 4 項的同類）；P1～P6 不受影響 | Design Authority 知悉 |
| C-8 | GD-6 會擋下任何含其他文字系統數字的行程描述，即使數字與位置無關（例如「合成山莊 ๓ 點」）；這是 record 第 2.3 節第 2 點的裁決 | Design Authority 知悉；介面說明屬 G-APP |

### 11.10 Binding

自行觀測（同一 agentId `a5f5305d4d969c0c7`，續派之後的訊息也在同一個 `agent-a5f5305d4d969c0c7.jsonl`）：assistant 訊息 (`claude-opus-5-5`, `high`) 171 則（含第 1～10 節的工作），集合有 1 個元素。這是自我觀測，不是派工者的核對。沒有使用 bounded assignment 或 subagent。

### 11.11 Audit status 與 remaining work

修改在 R1 之後而且涉及 H-2，需要一次 independent review；形式（R2 或新的 cycle）由 Orchestrator 依 orch-default 決定（record 第 4.1 節末段）。BLOCKED-33-1 等 DA 裁決；若裁決 (a)，只需在 CL-PLN-5 的測試加入第 7 列（期待擋下），程式不改；若裁決 (b)，要依新的 GD-1 修改 `guard.py`。

## 12. Targeted correction：BLOCKED-33-1 與 C-10 的 DA 裁決（R-33-7、R-33-8）

本節是追加的紀錄；第 1～11 節的文字不改。

| 欄位 | 內容 |
| --- | --- |
| 依據 | `decision-20261121-issue33-qda.md` 第 7 節（7.1 BLOCKED-33-1、7.2 C-10、7.3 C-8／C-9、7.4 R-33-7／R-33-8）與 `derivation-spec-pln.md` §13 的 CL-PLN-8（commit `0e035bf`）。全文讀過，以 record 的原文與表格為準 |
| 派工 | Orchestrator 以 `SendMessage` 續派同一個 Executor（agentId `a5f5305d4d969c0c7`），起點 HEAD `0e035bf` |
| 範圍 | 只改 `src/moto_copilot/planner/guard.py`、`tests/test_planner_pln1.py` 與本 worklog。`form.py`、`__init__.py`、`plan/`、`validator/`、`sources/`、其他既有測試、FM-6 的檔都沒有改（E-5） |
| 狀態 | **R-33-7、R-33-8 完成，回報 `DONE_WITH_CONCERNS`**。裁決的每一個案例都與實作結果相符（沒有新的 BLOCKED）。BLOCKED-33-1 依第 7.1 節解除 |

### 12.1 R-33-7：BLOCKED-33-1 的更正（程式不改）

DA 選 (a)：第 2.1 節第 7 列是案例表的計算錯誤，更正為「擋下」；GD-1 從**任何一個**街道用語起算（CL-PLN-8）。第 6 列的理由讀作「從『段』起算是 12 個空白」，結果不變。程式本來就照 GD-1 原文，所以沒有改。新增 `test_r33_7_corrected_rows_any_street_word_counts`（3 例，全部 PASS）：

| 輸入 | 期待 | 實測 |
| --- | --- | --- |
| `合成路一段`＋15 個空白＋`123 號` | 擋下 | 擋下 |
| `段`＋15 個空白＋`123 號` | 擋下 | 擋下 |
| `合成路一段`＋17 個空白＋`123 號` | 不擋下 | 不擋下 |

`CL_PLN_5_CASES` 上方的註解改成指向更正後的三列（註解，不是斷言）。

### 12.2 R-33-8：CL-PLN-8（`guard.py`）

- `_HIDDEN_CATEGORIES` 改為 `Cf`、`Co`、`Cn`、`Mn`、`Mc`、`Me`、`Sm`、`Sc`、`Sk`、`So`；不去掉標點（`P*`）。
- 去字元的函式只有一個：新的私有函式 `_without_hidden(text)`（`_views` 呼叫它），是第二種看法唯一的定義，供 PLN-5 的 LM-6 重用（R-33-PLN5-1）。它沒有公開，`guard.__all__` 不變，所以不需要改 `__init__.py`（見 C-12）。
- 模組說明：GD-7 寫出新的類別與「標點不去掉」的理由、「只含符號或表情符號不擋下」的例子（「台 9 線 🏍 出發」）；已知限制加入第 7.2 節的「街道用語與數字之間有標點或括號的門牌」（「合成路（123號）」「合成路,123號」），與原有的黏連路徑、括號中的路徑、不寫「號」的門牌、以地名或敘述透露的位置並列。標題列改為 CL-PLN-5～CL-PLN-8。

### 12.3 R-33-8 的測試（全部 PASS）

| 要求 | 測試（案例數） |
| --- | --- |
| 第 7.2 節的擋下 | `test_r33_8_marks_and_symbols_do_not_hide_a_pattern`（12：record 的「合成路́123號」「合成路★123號」「合成路🏍123號」「25.3456★,121.6789」「ride.g★px」，另加 Mc、Me、Sm、Sc、Sk 各一例、「1★號2★樓」「★/home/synthetic」；代碼依原規則） |
| 第 7.2 節的不擋下 | `test_r33_8_marks_and_symbols_alone_are_not_blocked`（6：record 的「台 9 線 🏍 出發」，另加 5 例；`PlanForm.free_text` 不變） |
| 第 7.2 節的已知限制 | `test_r33_8_known_limits_still_pass`（5：「合成路（123號）」「合成路,123號」「去程/tmp/x」「（/home/x）」「合成路 123」）、`test_r33_8_the_docstring_names_the_known_limits` |
| 新的類別 | `test_r33_gd7_removes_exactly_the_cl_pln_8_categories`（改寫，見 12.4）：十個類別各一個字元被去掉，`Po`、`Pd`、`Ps`、`Pe`、`Lo`、`Ll`、`Nd`、`Zs` 各一個字元保留 |
| V-9 一致性照舊 | `R33_TEXTS` 加入第 12.1、12.3 節的全部案例；通過 GD 的從 104 個變成 116 個，`test_r29_pln1_1_every_passing_text_gives_no_v9_violation`（116）全部通過；`test_r33_8_the_passing_set_includes_the_cl_pln_8_cases` 核對不擋下與已知限制的案例都在內、擋下的都不在內。兩個合成字串的測試（5000、3000 個）不變並通過 |

### 12.4 改動的既有斷言（沒有刪除任何案例）

| # | 測試 | 原斷言 | 新斷言 | 理由 |
| --- | --- | --- | --- | --- |
| B-1 | `test_r33_gd7_removes_only_cf_co_cn` → 改名為 `test_r33_gd7_removes_exactly_the_cl_pln_8_categories` | (i) `check_free_text(t) == ()`，t ＝「合成路́123號」「合成路★123號」「合成路🏍123號」；(ii) `G._views("合成山莊́") == ("合成山莊́",)`；(iii) `G._views("a​b") == ("a​b", "ab")` | (i) 三例移到 `CL_PLN_8_BLOCKED`，期待 `("free_text_blocked",)`（`test_r33_8_marks_and_symbols_do_not_hide_a_pattern`）；(ii) 改為 `== ("合成山莊́", "合成山莊")`；(iii) 不變；另加 `_HIDDEN_CATEGORIES` 的集合相等、十個類別各一個被去掉、八個類別各一個保留、`_views("合成山莊") == ("合成山莊",)` | CL-PLN-8：`Mn` 與 `So` 改為去掉。R-33-8 指名要改寫這個測試 |
| B-2 | `test_r29_pln1_1_the_passing_set_is_what_the_cases_say` | `assert len(passing) == 104` | `assert len(passing) == 116` | R-33-8 要求 V-9 一致性照舊，新的案例因此加入 `_candidate_texts()`；增加的 12 個是更正後的 17 個空白一列、6 個不擋下、5 個已知限制 |

另外只增加、不改斷言：`R33_TEXTS` 加入新的四組案例；`CL_PLN_5_CASES` 上方的註解。第 11.4 節的 A-1～A-5 不變。

### 12.5 Mutation checks（暫時性；self-verification，不是 audit）

方法同第 7、11.5 節：scratchpad 的腳本 `pln1_mutate_r338.py`（由 `pln1_mutate_r33.py` 複製），`PYTHONIOENCODING=utf-8`；每一項以精確字串取代（每個樣式必須正好出現一次），執行 `pytest -q -x -p no:cacheprovider tests/test_planner_pln1.py`，結束後寫回原始位元組；結束時三個檔的 SHA-256 與開始時相同（`guard.py` `dea08b4b…`，等於 commit `1cdaddb` 的內容；`form.py` `8b55d440…`、`__init__.py` `9713bad1…` 不變）。

- **原有的 80 項全部再跑一次**。`_HIDDEN_CATEGORIES` 的字串改了，所以三項改寫成對新程式的同一個改動：N10「只去掉 Cf」與 N11「只去掉 Cf 與 Co」照原意改寫；N12 原本是「多去掉 Mn 與 So」，那正是 CL-PLN-8 現在的行為，所以改成同一類的「多去掉的類別」：多去掉標點 `Po` 與 `Pd`（CL-PLN-8 明文不去掉標點）。其餘 77 項照原字串。
- **新增 9 項**（N19～N27）：十個類別中 `Cn`、`Mn`、`Mc`、`Me`、`Sm`、`Sc`、`Sk`、`So` 各自不去掉（各一項；`Cf`、`Co` 已由 N10、N11 涵蓋），以及回到 CL-PLN-7 的三個類別。
- 曾考慮「GD-6 改在第二種看法上判定」，它是等價的改動（去掉的類別不含 `Nd`），沒有列入。

**結果：89 項（原有 80＋新增 9），89 KILLED，0 SURVIVED。**

| # | Mutation | 結果 | 抓到它的測試（第一個失敗） |
| --- | --- | --- | --- |
| M01 | GD-1/GD-2 without NFKC | KILLED | `test_ac1_full_width_public_road_descriptions_are_not_blocked` |
| M02 | GD-1 bound 16 -> 17 | KILLED | `test_gd1_at_most_16_characters_between_the_street_word_and_the_number` |
| M03 | GD-1 bound 16 -> 15 | KILLED | `test_gd1_at_most_16_characters_between_the_street_word_and_the_number` |
| M04 | GD-1 without 大道 | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M05 | GD-1 without 街 | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M06 | GD-1 no white space before 號 | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M07 | GD-1 filler without 百 | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M08 | GD-1 filler without - | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M09 | GD-1 filler without 之 | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M10 | GD-1 filler with 上 | KILLED | `test_gd1_other_characters_end_the_house_number_context` |
| M11 | GD-2 removed | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M12 | GD-3 removed | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M13 | GD-5 whole text only | KILLED | `test_gd3_gd5_the_guard_calls_the_plan_predicates` |
| M14 | GD-5 without has_gpx_name | KILLED | `test_gd3_gd5_the_guard_calls_the_plan_predicates` |
| M15 | GD-5 split at ' ' only | KILLED | `test_gd3_gd5_the_guard_calls_the_plan_predicates` |
| M16 | 5 decimals -> 4 | KILLED | `test_ac4_not_high_precision_decimals` |
| M17 | <= 180 -> < 180 | KILLED | `test_ac4_high_precision_decimals` |
| M18 | <= 180 -> < 181 | KILLED | `test_ac4_not_high_precision_decimals` |
| M19 | integer part not whole | KILLED | `test_ac4_not_high_precision_decimals` |
| M20 | high precision without NFKC | KILLED | `test_ac4_high_precision_decimals` |
| M21 | blocked message None | KILLED | `test_ac2_the_message_is_u2_word_for_word` |
| M22 | guard accepts str subclasses | KILLED | `test_ac2_other_malformed_calls_raise_fixed_messages` |
| M23 | guard error echoes the value | KILLED | `test_ac2_other_malformed_calls_raise_fixed_messages` |
| M24 | guard writes its own coordinate test | KILLED | `test_gd3_uses_the_same_function_as_v9 - as...` |
| M25 | guard imports anthropic | KILLED | `test_e9_ast_pln1_modules_import_only_the_standard_library_and_plan` |
| M26 | missing start fuel accepted | KILLED | `test_ac2_only_the_guard_codes_carry_a_text` |
| M27 | start fuel defaults to a full tank | KILLED | `test_ac3_h4_start_fuel_is_required_and_never_defaulted` |
| M28 | start fuel 0 excluded | KILLED | `test_ac3_passing_forms` |
| M29 | start fuel 100 excluded | KILLED | `test_ac3_passing_forms` |
| M30 | turnaround: isfinite on every number | KILLED | `test_ac3_each_code` |
| M31 | turnaround: no non-finite check | KILLED | `test_ac3_each_code` |
| M62 | start fuel compared as float | KILLED | `test_ac3_each_code` |
| M32 | white space only is not blank | KILLED | `test_ac3_each_code` |
| M33 | no_route_input ignores the GPX | KILLED | `test_ac3_passing_forms` |
| M34 | too long at 1000 | KILLED | `test_ac3_passing_forms` |
| M35 | length after NFKC | KILLED | `test_fm2_the_length_is_counted_on_the_text_as_written` |
| M36 | guard not called | KILLED | `test_ac1_blocked_addresses_and_coordinates` |
| M37 | GPX ref upper case allowed | KILLED | `test_ac3_each_code` |
| M38 | GPX ref match not fullmatch | KILLED | `test_ac3_each_code` |
| M39 | turnaround_without_gpx removed | KILLED | `test_ac2_only_the_guard_codes_carry_a_text` |
| M40 | turnaround 0 allowed | KILLED | `test_ac3_each_code` |
| M41 | departure date in UTC | KILLED | `test_ac2_a_form_changed_after_construction_is_checked_again` |
| M42 | check_form does not convert again | KILLED | `test_ac2_a_form_changed_after_construction_is_checked_again` |
| M43 | PlanForm does not convert | KILLED | `test_fm1_fields_and_conversion_to_plus_8` |
| M44 | deadline equal accepted | KILLED | `test_ac3_each_code` |
| M45 | window of exactly 24 h rejected | KILLED | `test_ac3_passing_forms` |
| M46 | naive_datetime removed | KILLED | `test_ac3_each_code` |
| M47 | only the first error | KILLED | `test_guard_codes_are_in_order_and_both_can_be_present` |
| M48 | FormCheck keeps the trip description | KILLED | `test_ac2_the_result_keeps_no_part_of_the_trip_description` |
| M49 | PlanForm repr shows the trip description | KILLED | `test_ac2_the_result_keeps_no_part_of_the_trip_description` |
| M50 | bool accepted as a number | KILLED | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M51 | datetime accepted as plan_date | KILLED | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M52 | check_form does not check types again | KILLED | `test_ac2_a_form_changed_after_construction_is_checked_again` |
| M53 | type error echoes the value | KILLED | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M54 | chained exception kept | KILLED | `test_ac2_unreadable_time_zones_raise_fixed_messages` |
| M55 | overflow not caught | KILLED | `test_ac2_unreadable_time_zones_raise_fixed_messages` |
| M56 | trip_type values not checked | KILLED | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M57 | data_mode values not checked | KILLED | `test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description` |
| M58 | file-name message is the address message | KILLED | `test_r29_pln1_1_file_names_and_paths_are_blocked` |
| M59 | check_form accepts anything | KILLED | `test_ac2_other_malformed_calls_raise_fixed_messages` |
| M60 | export missing | KILLED | `test_package_exports - AssertionError: ass...` |
| M61 | package imports an HTTP client | KILLED | `test_e9_ast_pln1_modules_import_only_the_standard_library_and_plan` |
| N01 | GD-1 last number ASCII only | KILLED | `test_gd1_at_most_16_characters_between_the_street_word_and_the_number` |
| N02 | GD-2 numbers ASCII only | KILLED | `test_r33_cl_pln_7_chinese_numeral_house_numbers_are_blocked` |
| N03 | filler without 〇零兩千 | KILLED | `test_r33_cl_pln_7_chinese_numeral_house_numbers_are_blocked` |
| N04 | digits without 千 | KILLED | `test_gd1_each_allowed_character_may_be_between` |
| N05 | digits without 兩 | KILLED | `test_gd1_each_allowed_character_may_be_between` |
| N06 | GD-6 removed | KILLED | `test_r33_gd6_other_digits_are_blocked_with_u2` |
| N07 | GD-6 also ASCII digits | KILLED | `test_ac1_public_road_descriptions_are_not_blocked` |
| N08 | GD-7 removed | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N09 | GD-7 second view replaces the first | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N10 | GD-7 removes Cf only | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N11 | GD-7 removes Cf and Co only | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N12 | GD-7 also removes punctuation Po and Pd | KILLED | `test_gd1_at_most_16_characters_between_the_street_word_and_the_number` |
| N13 | has_street_number one view | KILLED | `test_r33_gd7_the_public_predicates_use_both_views` |
| N14 | has_floor_number one view | KILLED | `test_r33_gd7_the_public_predicates_use_both_views` |
| N15 | has_file_name_or_path one view | KILLED | `test_r33_gd7_the_public_predicates_use_both_views` |
| N16 | GD-3 on the first view only | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N17 | high precision accepts other Nd | KILLED | `test_r33_has_high_precision_decimal_stays_ascii` |
| N18 | GD-6 code is the file-name code | KILLED | `test_r33_gd6_other_digits_are_blocked_with_u2` |
| N19 | GD-7 keeps Cn | KILLED | `test_r33_gd7_hidden_characters_do_not_hide_a_pattern` |
| N20 | GD-7 keeps Mn | KILLED | `test_r33_gd7_removes_exactly_the_cl_pln_8_categories` |
| N21 | GD-7 keeps Mc | KILLED | `test_r33_gd7_removes_exactly_the_cl_pln_8_categories` |
| N22 | GD-7 keeps Me | KILLED | `test_r33_gd7_removes_exactly_the_cl_pln_8_categories` |
| N23 | GD-7 keeps Sm | KILLED | `test_r33_gd7_removes_exactly_the_cl_pln_8_categories` |
| N24 | GD-7 keeps Sc | KILLED | `test_r33_gd7_removes_exactly_the_cl_pln_8_categories` |
| N25 | GD-7 keeps Sk | KILLED | `test_r33_gd7_removes_exactly_the_cl_pln_8_categories` |
| N26 | GD-7 keeps So | KILLED | `test_r33_gd7_removes_exactly_the_cl_pln_8_categories` |
| N27 | GD-7 without M* and S* (CL-PLN-7 only) | KILLED | `test_r33_gd7_removes_exactly_the_cl_pln_8_categories` |

### 12.6 E-1 pytest（subject `1cdaddb`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 與本 worklog 之外乾淨）

指令：`.venv/Scripts/python.exe -m pytest -q`（Git Bash，repo 根目錄）。結果：**9006 passed**，exit 0；沒有新增 xfail／skip。`tests/test_planner_pln1.py` 從 563 個變成 603 個（8966 − 563 ＋ 603 ＝ 9006）。完整輸出：

```text
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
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
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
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
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
........................................................................ [ 99%]
......                                                                   [100%]
9006 passed in 137.75s (0:02:17)
```

### 12.7 E-5、E-6

```text
$ git diff --stat 0e035bf..1cdaddb
 src/moto_copilot/planner/guard.py |  30 +++++++----
 tests/test_planner_pln1.py        | 110 +++++++++++++++++++++++++++++++++-----
 2 files changed, 115 insertions(+), 25 deletions(-)

$ git diff --name-only 0e035bf..1cdaddb -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite
（空）

$ git diff --name-only 0e035bf..1cdaddb -- src/moto_copilot/plan src/moto_copilot/planner/form.py src/moto_copilot/planner/__init__.py src/moto_copilot/validator src/moto_copilot/sources src/moto_copilot/routing src/moto_copilot/routes experiments app DESIGN.md README.md docs/spec docs/ui prototype pyproject.toml tests/conftest.py ANALYSIS_PLAN.md
（空）

$ git diff --name-status 0e035bf..1cdaddb
M	src/moto_copilot/planner/guard.py
M	tests/test_planner_pln1.py
```

`git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/`。兩個檔 `git ls-files --eol` 都是 `i/lf w/lf`。

- **H-2**：GD 擋下更多繞過的寫法（組合記號與符號插在樣式中）；P1～P6 的 32 例照舊不擋下；結果與例外仍不保存或回顯行程描述（既有的哨兵測試不變並通過）；送出的文字不改；E-9 不變並通過。測試資料都是合成的。
- **H-3**：模組說明的已知限制依第 7.2 節更新；沒有「一定不含私人位置」或「檔案只留在使用者的電腦上」的宣稱（`test_ac5_*` 不變並通過）。
- **H-4**：`form.py` 沒有改（M26、M27 仍 KILLED）。

### 12.8 Concerns 的處置與新的 concerns

| # | 處置或內容 | Owner |
| --- | --- | --- |
| BLOCKED-33-1 | **解除**：依 `decision-20261121-issue33-qda.md` 第 7.1 節選 (a)，第 7 列更正為擋下；測試見 12.1 | — |
| C-8、C-9 | 依同一 record 第 7.3 節：在契約內，知悉；由 G-APP／G-DOC 在說明中提及（R-33-DOC-1） | G-APP、G-DOC |
| C-10 | **依第 7.2 節收緊（CL-PLN-8）**，已實作（12.2、12.3） | — |
| C-11（新） | 去掉 `Sm` 之後，「+」「~」「→」「<」「=」等數學符號也會被去掉，所以「合成路~3號」「24.1234 + 120.5678」這類寫法現在也會被擋下（第二種看法變成門牌或座標對）。這是 CL-PLN-8 的直接結果，只會多擋；P1～P6 的案例不受影響 | Design Authority 知悉 |
| C-12（新） | `_without_hidden` 是私有函式。PLN-5 的 LM-6 要重用它時，若需要公開，就要把它加入 `guard.__all__`，而 `test_package_exports` 要求 `guard.__all__` 的名稱也在 `planner.__all__` 中，因此要改 `planner/__init__.py`（不在本 Ticket 的範圍內，本 Ticket 沒有改）。PLN-5 也可以在 `planner` 套件內直接匯入這個私有名稱；選哪一種由 PLN-5 的契約決定 | Design Authority（PLN-5 的範圍）；PLN-5 的 Executor |

### 12.9 Binding

自行觀測（同一 agentId `a5f5305d4d969c0c7`）：assistant 訊息 (`claude-opus-5-5`, `high`) 205 則（含第 1～11 節的工作），集合有 1 個元素。這是自我觀測，不是派工者的核對。沒有使用 bounded assignment 或 subagent。

### 12.10 Audit status 與 remaining work

依第 7.4 節，這次修改與 R-33-1～R-33-6 由同一次 independent review 涵蓋，形式由 Orchestrator 決定。本 Ticket 沒有剩下的 BLOCKED 項目。

## 13. 結案

本節是 dispatcher（Orchestrator）P8 續派的 record-only 追加。審查結果與裁決照各 record 的原文轉錄。兩份 audit record 的 SHA-256 與 commit，由本 Executor 以 `sha256sum` 與 `git log` 重算過，與派工內容相同。上文各節不改；與上文不同的地方以本節為準。程式與測試沒有修改。

| 項目 | 內容 |
| --- | --- |
| R1 | Codex（`primary_reviewer`）。Record `docs/governance/records/audit/issue-33-c1-r1.md`（commit `0c87cad`，SHA-256 `eeac4cbdfc9652c443221d319e33df57a77ae7cc35012e6fc92da6e2eaf0abb5`，本 Executor 重算相同）。Subject `d388df3`。Verdict：**PASS**。沒有 implementation finding；C-1～C-3 提為 routing signals QDA-33-01～03 |
| DA（QDA-33-01～03） | `decision-20261121-issue33-qda.md` 第 1～6 節與 `derivation-spec-pln.md` §13 的 CL-PLN-5～CL-PLN-7（commit `0c702b1`）。QDA-33-01 維持，QDA-33-02 維持，QDA-33-03 收緊；要求 R-33-1～R-33-6。修改在 `11713de`，worklog 第 11 節在 `ab32fb4`（含 BLOCKED-33-1） |
| DA（BLOCKED-33-1、C-10） | 同一 record 第 7 節與 CL-PLN-8（commit `0e035bf`）。BLOCKED-33-1 選 (a)，更正第 2.1 節第 7 列；C-10 收緊；要求 R-33-7、R-33-8。修改在 `1cdaddb`，worklog 第 12 節在 `059185f` |
| R2 | Codex（`primary_reviewer`，fresh），範圍是 R-33-1～R-33-8。Record `docs/governance/records/audit/issue-33-c1-r2.md`（commit `595c8bd`，SHA-256 `0e3f542645341494cca04b8cfb73d836b2bc2fd9d39b474ea187dc6ce994f8ec`，本 Executor 重算相同）。Subject `059185f`，BASE `d388df3`。Verdict：**PASS**。沒有 blocking finding；另有 non-blocking 的 N-R2-33-01（Low）與 routing signal QDA-R2-33-01 |
| DA（QDA-R2-33-01） | 同一 record 第 8 節與 CL-PLN-9（commit `2693d81`）。列為 7.12 第 5 項的已知限制，**產物不改**，不需要審後驗證 |
| Executor binding | Dispatcher 核對本 Executor（agentId `a5f5305d4d969c0c7`）的全程：(`claude-opus-5-5`, `high`) 207 則，集合只有 1 個元素，**符合**（run record 事件 54、55）。第 2、11.10、12.9 節寫的 109、171、205 則，是撰寫當時的自我觀測。本專案不宣告 diversity 關係（Bindings 第 5 節），所以不主張 model diversity |

### 13.1 更正：第 11.9 節 C-9 的例子（N-R2-33-01）

第 11.9 節 C-9 寫「合成路兩號出口」與「合成路十字口三號」這類寫法「也會擋下」。**第二例是錯的**：`check_free_text("合成路十字口三號")` 回傳 `()`。原因是 GD-1 的填充字元不含「字」與「口」，從「路」起算，到「十」之後就斷了；整段也沒有 GD-2 的「樓」。這是正確的契約行為，不是誤擋。第一例「合成路兩號出口」回傳 `("free_text_blocked",)`，屬實。以上兩例都由 R2 獨立實測，本 Executor 在本節寫入前也以 `PYTHONPATH=src` 重跑，結果相同。這個錯誤沒有被拿來建立任何 AC 或測試，也沒有改變 `guard.py`。依 append-only，第 11.9 節原文不改，以本節為準；R-33-DOC-1 承接 C-9 時，不得用「合成路十字口三號」當誤擋的例子（第 13.5 節）。

### 13.2 QDA-R2-33-01：NFKC 合成後的帶重音字母（已知限制）

依 `decision-20261121-issue33-qda.md` 第 8 節（CL-PLN-9），這是 7.12 第 5 項的已知限制，產物不改。R2 第 7 節的兩個實測例子：

| 輸入 | NFKC 之後 | `check_free_text` |
| --- | --- | --- |
| `ride.ǵpx` | `ride.ǵpx`（`ǵ`，Ll） | `()` |
| `Ć:\synthetic\x` | `Ć:\synthetic\x`（`Ć`，Lu） | `()` |

組合重音在 NFKC 時與前面的字母合成為一個字母，GD-7 的第二種看法已經沒有 `M*` 字元可去掉，所以 GD-5 與 V-9 都不命中。檔名與路徑一律以 ASCII 的 `.gpx` 與 `[A-Za-z]:\` 辨識（R-29、CL-CON-2）。以其他文字系統的相似字母寫成的檔名與路徑，同樣不在範圍內。本 Executor 在本節寫入前重跑兩例，都是 `()`。這項限制由 R-33-DOC-1 與 PLN-5 承接（第 13.5 節）。

### 13.3 Concerns 的 disposition

| 項目 | Disposition（依據） | Owner |
| --- | --- | --- |
| C-1（GD-1 的 16 個字元） | QDA-33-01 → CL-PLN-5：維持，只計填充字元（第 2.1 節）。BLOCKED-33-1：第 7 列依第 7.1 節更正為擋下（CL-PLN-8）。已有測試 | — |
| C-2（與門牌同形的道路寫法） | QDA-33-02 → CL-PLN-6：兩例是 7.12 第 4 項容許的誤擋；P1～P6 不擋下（第 2.2 節）。已有測試 | G-KB：R-33-KB-1 |
| C-3（擋不住的寫法） | QDA-33-03 → CL-PLN-7：中文數字、GD-6、GD-7 收緊；其餘列為已知限制（第 2.3 節）。已實作 | G-APP、G-DOC：R-33-DOC-1 |
| C-4（`FormError` 沒有欄位名稱） | 在契約內，不需修正（R1 第 7 節） | G-APP 的 DA（需要時） |
| C-5（FM-1 型別嚴格） | 在契約內（R1 第 7 節） | G-APP 的 Executor／DA（組表單時轉成內建型別） |
| C-6（`trip_type`、`data_mode` 的 `ValueError`） | 在契約內，不新增代碼（R1 第 7 節） | G-APP |
| C-7（匯入既有測試的輔助函式） | 在契約內（R1 第 7 節） | 之後修改那些輔助函式的 Executor；Orchestrator 傳遞 |
| C-8（GD-6 擋下與位置無關的數字） | 第 7.3 節：在契約內，知悉；R2 第 7 節實測確認 | G-APP、G-DOC：R-33-DOC-1 |
| C-9（中文數字造成的同形誤擋） | 第 7.3 節：在契約內，知悉。例子依第 13.1 節更正 | G-APP、G-DOC：R-33-DOC-1 |
| C-10（GD-7 沒有去掉 `M*`、`S*`） | 第 7.2 節：收緊（CL-PLN-8）。已實作，R2 確認 | — |
| C-11（去掉 `Sm` 之後多擋的寫法） | R2 第 7 節：CL-PLN-8 的直接結果，在契約內，不需再 route | G-APP、G-DOC：R-33-DOC-1 |
| C-12（`_without_hidden` 是私有函式） | R2 第 7 節：同一 package 內可以直接匯入呼叫（R2 實跑過），不需要改 `__init__.py` 或另做裁決；PLN-5 必須重用同一個函式與類別，照 NFKC 之後的順序，不得複製類別清單 | PLN-5 的 Executor；Orchestrator 傳遞 R-33-PLN5-1；SPEC-PLN 的 SIA 核對接線 |
| BLOCKED-33-1 | 第 7.1 節解除（第 12.1 節） | — |
| N-R2-33-01 | 第 13.1 節更正 | Orchestrator 把更正一併傳給 G-APP／G-DOC |
| QDA-R2-33-01 | 第 8 節：已知限制，產物不改（第 13.2 節） | G-APP、G-DOC、PLN-5（第 13.5 節） |

### 13.4 NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-33-BIND（R1） | R1 dispatch 的 binding 與 Executor 的全程 binding | dispatcher／Orchestrator。Executor 的全程核對已補齊（run record 事件 54、55，207 則，符合）；R1 dispatch 的核對由 Orchestrator 記在 run record |
| NV-33-ISSUE（R1） | GitHub Issue #33 的遠端現況與原文位元組 hash（沒有連網） | Orchestrator；沿用既有的 Issue 原文 evidence |
| NV-33-REAL（R1） | 在真實 GPX、保留行程、住家位置或真實使用分布上的保護效果 | **acceptor**（RB-7）。維持 NOT VERIFIED |
| NR-33-LIVE（R1） | 真實 LLM／HTTP／API、正式 E1 Lite／E2、費用與模型的實際表現 | **acceptor**（RB-3、RB-4、正式實驗的指示）。維持 NOT RUN |
| NV-33-INTEGRATION（R1） | PLN-2 的 UN-2a、PLN-5 的 LM-6、PLN-6 以計數的假 `PlannerSteps` 驗證與正式入口、G-APP／G-E2／G-DOC 的接線 | 之後各 Ticket 的 Executor／DA；Orchestrator 派工；SPEC-PLN 的 SIA。維持 NOT VERIFIED |
| NV-33-MUT（R1） | Executor 的 62 項 mutation checks 沒有重做 | Orchestrator（保管 self-verification evidence）；不是 gate |
| NV-33-ALL（R1） | 涵蓋全部 Unicode、全部輸入的全稱保證 | DA。不宣稱一定擋下私人位置；QDA-R2-33-01 的殘餘情形已列為限制（第 13.2 節） |
| NV-R2-33-BIND（R2） | R2 dispatch 的 binding，與 R1 之後 Executor 的全程 binding | dispatcher／Orchestrator。Executor 的部分已補齊（事件 54、55）；R2 dispatch 的核對由 Orchestrator 記在 run record |
| NV-R2-33-ISSUE（R2） | 遠端 Issue 原文的 hash 與狀態 | Orchestrator |
| NV-R2-33-PRIVATE（R2） | 在私有 GPX、住家位置、保留行程與真實使用分布上的保護效果 | **acceptor**（RB-7）。維持 NOT VERIFIED |
| NR-R2-33-LIVE（R2） | 真實 LLM、HTTP／API、正式 E1 Lite／E2、費用與模型表現 | **acceptor**。維持 NOT RUN |
| NV-R2-33-INTEGRATION（R2） | PLN-2 的引文、PLN-5 的 LM-6 重用與送出、PLN-6 的計數 fake 與正式入口、G-APP／G-DOC 的實際文案、尚未選定的詞彙表 | 之後各 Ticket 的 Executor／DA；Orchestrator；SPEC-PLN 的 SIA。維持 NOT VERIFIED |
| NV-R2-33-MUTATION（R2） | worklog 中 80／89 項 mutation checks 沒有重做；暫存腳本不在交付內 | Orchestrator（保管 self-verification evidence）；不是 gate |
| NV-R2-33-UNIVERSAL（R2） | 全部 Unicode 組合與語意上私人位置的保證 | DA：QDA-R2-33-01 已處置為已知限制（CL-PLN-9）。全稱保證維持 NOT VERIFIED，也不宣稱 |

### 13.5 交給之後 Ticket 的 tracked items

| ID | 對象 | 要求（摘要；以 decision record 原文為準） |
| --- | --- | --- |
| R-33-PLN2-1 | PLN-2（UN-2a） | 不變：引文仍以 `plan` 的三個判斷式檢查。另加一例：引文含零寬字元、去掉之後變成路徑開頭時，照 UN-2a 的原定義判定，不另外加 GD-7 的看法（第 4.2 節） |
| R-33-PLN5-1 | PLN-5（LM-6） | 座標、`.gpx`、路徑與 `has_high_precision_decimal` 的檢查，也要在第二種看法上執行，任一份成立就是 `privacy_block`（第 4.2 節）。類別與 CL-PLN-8 **相同**（第 7.4 節）。重用 `planner.guard._without_hidden`，不另寫類別清單（C-12）。CL-PLN-9 的限制同樣適用：不要求 LM-6 另外處理合成字母（第 8 節）。PLN-5 的派工內容要附上第 8 節 |
| R-33-KB-1 | G-KB 的 derivation | 詞彙表的公路名稱與別名，要以 CL-PLN-6 的方式證明不被 GD 擋下；不合格就調整名稱或別名，不以 GD 的例外處理（第 4.2 節） |
| R-33-DOC-1 | G-APP、G-DOC | 介面的 U-3 說明與 `DESIGN.md` §12 要寫明：輸入保護是樣式比對；會誤擋與門牌同形的道路寫法，請騎士改寫；擋不住的寫法有：不寫「號」的門牌、與文字黏連或在括號中的路徑、以地名或敘述透露的位置（第 4.2 節），以及街道用語與數字之間有標點或括號的門牌（第 7.2 節）；不得寫成「行程描述一定不含私人位置」。**另加（CL-PLN-9，第 8 節）**：檔名與路徑以 ASCII 的寫法辨識；帶重音的字母或其他文字系統的相似字母寫成的檔名或路徑不會被擋下；不得寫成能擋下所有檔名與路徑。誤擋的例子另有 C-8（GD-6）、C-9（中文數字）、C-11（`Sm` 符號）。**C-9 的例子依 N-R2-33-01 更正（第 13.1 節）**：「合成路十字口三號」不會被擋下，不得當作誤擋的例子 |
| C-7 | 之後修改 `tests/test_plan_con1.py`、`tests/test_plan_con2.py` 輔助函式的 Ticket | 本測試匯入 `plan_result()`、`_wording_violations`、`SPEC_001`、`DECISION_QDA`、`ROOT`、`SRC_DIR`；那些輔助函式改動時，本測試要跟著調整。Orchestrator 傳遞 |

### 13.6 結案

- Issue #33（PLN-1）完成：R1 PASS、R2 PASS，沒有未解的 blocking finding。
- 已 route 的 design questions 都有 decision：QDA-33-01～03（第 1～6 節）、BLOCKED-33-1 與 C-10（第 7 節）、QDA-R2-33-01（第 8 節）。
- N-R2-33-01 已在第 13.1 節更正。
- 第 13.5 節的 tracked items 是之後 Ticket 的要求，不是 #33 的完成條件。
- Ticket closure 由 Orchestrator 依 orch-default §7 判定。
- 最終 audit subject：**`059185f`**（程式 `1cdaddb`）。之後只有 record-only 的變更：run record `2dcb06d`、R2 record `595c8bd`、DA 第 8 節 `2693d81`，以及本節。本節寫入前的 HEAD 是 `2693d81`；本節在另一個 record-only commit。
- 沒有 push。
