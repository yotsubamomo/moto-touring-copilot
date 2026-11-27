# Issue #48 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`，commit `a6af290`，含 §4、§5、§6.0、§6.2、§8 與 §14 CL-E2-1～CL-E2-5，特別是 CL-E2-4 修改 BK-4 並新增 E2-2 AC(8)）→ GitHub Issue #48；`decision-20261127-e2-number-consistency-qda.md` 與 `decision-20261127-e2-obs-nc-qda.md` 同屬契約 |
| Subject BASE | `6aa4ac8` |
| Subject HEAD | detached HEAD `4584e09`（本 worktree `ag48r1`） |
| 實質受審 commit | `99786a5`（新增 `experiments/e2/bank.py`、`tests/test_e2_bank.py` 與 `tests/fixtures/e2/` 下 13 個合成檔）；`17bf882` 僅新增 worklog `issue-48.md`；`e57e6f4`、`4584e09` 為 Orchestrator 的 run record record-only commits |
| Audit kind | **Ticket independent audit, R1, cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（agy，依 Bindings §3.3 (4) 替代因 usage limit 中止之 Codex，見 run record 事件 21、22） |
| 日期 | 2026-11-27 |
| 高風險類別 | **H-3**（E2 題目與標準答案的格式，判定 3.3 第 2 項）、**H-2**（題庫進版控且題目文字將送給語言模型；格式不得容納座標或私有路徑，判定 3.2 第 3、4 項）；依 `decision-20261117-high-risk-categories.md` §5 最低核對範圍審查 |
| 派工事件 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 **22**（事件 20 為 Codex 派工、事件 21 為 Codex usage limit 中止與 agy 替代紀錄；事件 5～22 記錄於該檔 §2 表中） |

## 1. Assurance：independence 與 model diversity 分開陳述

| Independence property | 本次滿足方式與證據邊界 |
| --- | --- |
| Independent context | 本次為以 `--new-project` 啟動的全新 agy 對話，未繼承 Executor 或先前 Codex 派工（事件 20～21）的對話與推理；worklog 與 Executor concerns（C-1～C-9）均視為待驗證主張，自行從程式碼、測試、合成 fixture、契約與 git diff 形成獨立判斷，未派工任何 subagent |
| Verifiable binding | 機制依 Bindings §3.3 (4) 與 run record 事件 21、22（agy 替代 Codex）。**本 Reviewer NOT VERIFIED，pending dispatcher**：本次派工之全程實際 model／effort、工具與存取紀錄及 record 原樣搬移 SHA-256，依派工說明於本 Reviewer return 後由 dispatcher 核對並寫入 run record；本 Reviewer 未讀取 worktree 以外之 transcript 或外部紀錄 |
| Autonomous access | 在本 worktree 內自行讀取 `experiments/e2/bank.py`、`tests/test_e2_bank.py`、全部 13 個合成 fixture、契約與治理文件、相關產品常數來源及 git 歷史／diff，並自行執行 pytest、匯入閉包、FM-6 指紋、私有資料閘門與 9 項獨立突變；嚴守私有資料與禁網禁令 |
| Self-written record | 本檔由本 Reviewer 自行以寫檔工具建立；為本 worktree 內唯一新增檔案，未修改、stage 或 commit 任何其他檔案 |

**Model diversity：** Executor 的實際 model 依 run record 事件 19 所載 dispatcher 觀測為 `claude-opus-5-5`／`high`（125 則，agentId `a35e72ce94bbb7b61`；本 Reviewer 僅引用已追蹤之 run record，未查驗其外部 transcript）。本 Primary 為 agy（Gemini 4 Neon (Medium) / `gemini-4-neon-medium`），但本次派工之實測 binding 尚待 dispatcher 於 return 後核對，故本 record 陳述：**no model diversity claim**。

## 2. Findings 與 disposition

沒有 **blocking** finding。以下為兩項 **Low／non-blocking** findings；涉及契約未定形狀之處不列為 blocking finding，依治理 §2.4 與 role definition 列於 §3 作為 Design Authority routing signals。

### R1-48-01 — Low／non-blocking

- **問題：Worklog 與相關紀錄的 fixture 檔案數誤記（實為 13 個檔，誤記為 14 個檔）。**
- **證據：** `git ls-files tests/fixtures/e2` 與 `git diff --name-only 6aa4ac8..99786a5` 顯示 `tests/fixtures/e2/` 下共有 **13** 個檔（`E2-BANK-v1.json`、`E2-KEY-v1.json`、`E2-PILOT-v1.json`、`E2-PROFILE-v1.json`、`E2-VOCAB-v1.json` 共 5 個，`bundle-DB-01.json`～`bundle-DB-06.json` 共 6 個，`catalog-RS-0a1b2c3d4e.json`、`catalog-RS-5f6e7d8c9b.json` 共 2 個；5 + 6 + 2 = 13）。`docs/governance/records/worklog/issue-48.md:11`、`:43`、`:168`、`:190`、`:224` 均記載為「14 個檔」（該誤記亦反映於 run record 事件 19）。
- **依據與風險：** 治理 §4.3 的 evidence traceability 要求紀錄數字與實際交付物相符。本項屬純文字計數誤差，不影響 `bank.py` 功能、測試覆蓋、H-2／H-3 防線或任一 AC，故為 Low／non-blocking。
- **Required fix／disposition：** 於 P8 worklog 結案更新時將 `docs/governance/records/worklog/issue-48.md` 的 14 個檔更正為 13 個檔（不改寫既有 commit 歷史）；run record 側由 Orchestrator 於後續事件加註。**Owner：Executor（worklog P8）；Orchestrator（run record 附註）。**

### R1-48-02 — Low／non-blocking

- **問題：單檔檢查 `bundle_violations` 未拒絕「`source_available = true` 且 `events = []`」。**
- **證據：** `experiments/e2/bank.py:967-997`（`_road_events_violations`）只檢查 `source is False` 時不得有 `events`／`evidence`，未檢查 `source is True` 時 `events` 不可為空清單。本 Reviewer 探針 M10（將 `bundle-DB-02.json` 的 `road_events.events` 清空後呼叫 `bank.bundle_violations`）回傳 `[]`。
- **依據與風險：** SPEC-E2 BK-5 明定「不使用『有來源、沒有事件』的模擬（它會在沒有依據時宣稱沒有封路）」。但 `bank_data_violations`／`pilot_data_violations`（`experiments/e2/bank.py:1125-1138`）在跨檔核對時，對無 `closure`/`control` 情境之題目會拒絕 `source_available = true`，對有 `closure`/`control` 情境之題目則會因缺少對應事件種類而拒絕空 `events`，因此任何整組題庫或 Pilot 均無法帶入此類 bundle，AC(4) 實際成立。故本項為單檔函式的縱深防禦缺口，屬 Low／non-blocking。
- **Required fix／disposition：** 本 cycle 保留現狀，不延長 cycle；建議日後已授權維護 `bank.py`（例如依 DA 對 C-1／C-2 的決定調整）時，於 `_road_events_violations` 補上 `source is True and type(events) is list and not events` 的違反訊息與對應單元測試。**Owner：Executor（由 Orchestrator 於後續已授權變更派工）。**

（技術備註，非 finding：`experiments/e2/bank.py:1061-1062` 的 `_exact(value)` 使用 `Fraction(value)` 而非 `Fraction(str(value))`，對 JSON 浮點數會帶入 IEEE-754 二進位近似誤差，雖在現行測試與探針 M11（`40.4 - 20.1 == 20.3`）未翻轉結果，日後若調整 `bank.py` 可順手改為 `Fraction(str(value))` 以達成精確十進位算術。）

## 3. Executor concerns（C-1～C-9）逐項判定與 DA routing signals

| Concern | 分類 | 判定依據與說明（含精確 DA 問題） |
| --- | --- | --- |
| **C-1**（`oracle_confirmation` 只檢查外層容器與禁用鍵） | **Within contract for E2-2；DA routing signal（RS-48-01，E2-4 開始前）** | E2-2 §6.2 排除 OR-4／OR-5／OR-8 執行；`bank.py:592-611` 已核對非空清單、唯一 `case_id` 及 H-2 禁用鍵／`.gpx`/`.fit`，不違反 E2-2 AC(1)–(8)。但 BK-1 要求追蹤檔鍵集合封閉，而 E2-4（OR-8、CL-E2-4）須讀取案例內容。**請 DA 於 E2-4 開始前裁決：** `oracle_confirmation` 案例的內部結構與封閉鍵集合（涵蓋規則 3 方案 A／B、OF-1～OF-7、OR-5 與 CL-E2-4 取決於休息的案例）是由 E2-4（`oracle.py`）自行定義並核對，還是由 DA 寫定後在 `bank.py` 補上封閉檢查？ |
| **C-2**（`rule3_table` 形狀、超出涵蓋區間表示法與 SPEC-001 7.13 第 3 項部分對應失敗） | **Within contract for E2-2；DA routing signal（RS-48-02，E2-4 開始前）** | `bank.py:416-503` 完整涵蓋 BK-4 字面列出的欄位（`cum_length_m`、`after_turnaround`、`towns` 或 `null`＋`town_null_reason`、各時段 `pop` 或 `null`），符合 E2-2。但 E2-4（OR-3、OR-4）直接消費此結構，且 `bank.py:477` 要求每鎮 `periods` 非空、每段僅能為「鄉鎮清單」或「`null`」。**請 DA 於 E2-4 開始前確認：** (a) `rule3_table` 現有形狀（`{segments, forecast}`，每鎮 `periods` 非空、超出預報涵蓋區間由時段未覆蓋 `[earliest_departure, latest_arrival]` 推得）是否足以作為 OR-3／OR-4 輸入；(b) E2 v1 是否需表示 SPEC-001 7.13 第 3 項之「單一路段部分對應失敗＋其餘鄉鎮有 `HIGH_ALERT`（FAIL 優先）」，或現行 `towns: list \| null` 即為 v1 契約？ |
| **C-3**（鄉鎮代號語法與 `town_record_ref` 形狀） | **Within contract for E2-2；延後之 DA routing signal（RS-48-04，W-E2-TOWN derivation 時，不阻擋 E2-4）** | `_TOWN_CODE`（`[0-9A-Za-z][0-9A-Za-z-]{0,31}`）與 `town_record_ref`（`{file, sha256, manual_check}`，裸檔名且禁 GPX／FIT）符合 BK-4、EM-7 與 H-2；E2-4 僅把鄉鎮代號當作 `segments` 與 `forecast` 間之不透明鍵比對，不受阻擋。**請 DA 於未來關閉 SB-3、derive W-E2-TOWN 時確認：** 實際鄉鎮代號與 W-E2-TOWN 輸出紀錄是否相容於此語法與三鍵形狀。 |
| **C-4**（`hand_values` 原有兩值亦要求正整數秒） | **Within contract** | CL-E2-4 (1) 與 AC(8) 要求新增兩無休息值為正整數秒並與原有兩值比較大小；四個秒數欄位採一致的正整數秒型別可避免浮點誤差，與契約 4（整數秒）及 E2-4 OR-5 計算一致，無過度限制。 |
| **C-5**（BK-2 之外的時間窗核對，源自 FM-2 `check_form`） | **Within contract** | RN-4 規定 A3 的 `PlanForm` 取自題目結構化條件，EA-3 規定表單被擋下屬凍結缺陷；`planner/form.py`（FM-2）對跨日出發、非開區間、超過 24 小時（`MAX_WINDOW`）一律拒絕，且測試已比對 `bank.MAX_WINDOW == form.MAX_WINDOW`。於格式層前置拒絕不合法時間窗符合一日行程契約。 |
| **C-6**（Profile 預設休息可為 `null` → A3 追問 CQ-7 → `no_answer`） | **Within contract for E2-2；DA routing signal（RS-48-03，W-E2-BANK／E2-7 前，不阻擋 E2-4）** | `bank.py:746-748` 忠實對齊 `RiderProfile` 型別與 CL-E2-3 (3)（該條僅禁止 `tank_capacity_l`、`consumption_l_per_100km` 為 `null`）。但 `planner/profile.py:6` 在預設休息為 `null` 時會觸發 CQ-7 追問（EA-2 歸為 `no_answer`），且 BK-4 `hand_values` 以預設休息為前提。**請 DA 於 W-E2-BANK／E2-7 前確認：** E2 Profile 是否應禁止預設休息為 `null`，抑或維持格式允許 `null`、僅在 B-E2-11／W-E2-BANK 填入非 `null` 值？ |
| **C-7**（`route_id` 是否在凍結清單 `route_snapshots` 留給 E2-3） | **Within contract** | 凍結清單屬 E2-3（`manifest.py`、`freeze_e2.py`），E2-2 無依賴；`bank_data_violations` 已核對每題 `route_id` 對應凍結路線目錄且 `trip_type` 一致。 |
| **C-8**（Executor 未讀回 GitHub Issue #48） | **Within contract（本 Reviewer 已離線驗證雜湊）** | 派工禁止網路。本 Reviewer 自 `derivation-spec-e2.md`（`a6af290`）§6.0、§6.2 與引用行離線重建 Issue #48 內文，UTF-8 SHA-256 為 `903a662a617f8d315113de94ba58a7a4f7559e64f0de05387e3041c93bcba1c8`，與派工 verbatim body 及 run record §4 完全一致。線上狀態記為 NOT VERIFIED。 |
| **C-9**（fixture 路線目錄非 `build_catalog` 輸出，虛構 `catalog_version`） | **Within contract** | `bank.py`（DD-E2-5(1)）不可匯入 `routes`，僅核對契約 2 結構與語法；BK-6 以 `build_catalog` 重建比較（`builder = rte-1`）屬 E2-3 範圍。 |

## 4. Subject、範圍、保護路徑與 FM-6 核對

- **Git 歷史與變更集合：** `git log --oneline -n 8` 與 `git diff --name-only 6aa4ac8..HEAD` 確認：`99786a5` 僅新增 `experiments/e2/bank.py`（SHA-256 `dc8882e8f328b714d3a312d0cf4decbfd868aba6fd4a05175353196b33dae733`）、`tests/test_e2_bank.py`（SHA-256 `5f00ed0e3778736e919d5d5b3a0c63fd465925658769f0fb609f56d7e775c1a7`，85 個測試函式、收集 614 項）與 `tests/fixtures/e2/` 下 **13** 個合成檔；`17bf882` 僅新增 `docs/governance/records/worklog/issue-48.md`；`e57e6f4`、`4584e09` 僅更新 `run-20261127-oc1-run7.md`。全部新增檔 `git ls-files --eol` 均為 `i/lf w/lf`。
- **保護路徑未修改（E-8）：** `git diff --exit-code 6aa4ac8..HEAD -- src app experiments/e1_lite experiments/freeze experiments/e2/ANALYSIS_PLAN.md tests/test_e2_analysis_plan.py pyproject.toml .gitignore DESIGN.md README.md CLAUDE.md AGENTS.md .claude` 回傳 exit 0（無任何變更）。
- **FM-6 與 E1 凍結（§6.0）：** 以 `moto_copilot.contracts.freeze_manifest` 核對：`code_fingerprint` 16 個檔與 `FM-20261120-01.json` 的 `code.files` 完全相同；`manifest_violations` 為 `[]`；`E1-AP-v1` 規則 T SHA-256 與清單相符；`FM-20261120-01.json` 規則 T SHA-256 為 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`。

## 5. E2-2 AC(1)–(8) 與 H-3／H-2 逐項核對

| 項目 | 實作與測試核對結果 | 結論 |
| --- | --- | --- |
| **AC(1)** 合格合成組無違反；缺鍵、未知鍵、超列舉、非 `+08:00`、`start_fuel_pct` 超 0–100、`question_id` 重複皆拒 | `bank.py` 對 24 種封閉紀錄檢查缺鍵與未知鍵（`_keys` 不重複鍵名）、18 處列舉、`parse_datetime` 嚴格 `YYYY-MM-DDTHH:MM:SS+08:00`、`0 <= start_fuel_pct <= 100`（拒 bool／NaN／Inf）、題庫／標準答案／Pilot 的 `question_id` 唯一性。`tests/test_e2_bank.py` 均有對應參數化測試（含 125 缺鍵、24 未知鍵、72 列舉、56 時間、10 油量超界）並通過 | **PASS** |
| **AC(2)** `question_type = real_trip` 被拒（DD-E2-3） | `bank.py:68-69, 292-296` 僅允許 `simulated_scenario` 並明確拒絕 `real_trip`；測試涵蓋題庫與 Pilot，且突變 M1 被抓到 | **PASS** |
| **AC(3)** `N_total`（11／16 拒、12／15 接受）、`N_weather_sim`（4 拒、3 接受）、必有預期 `INFEASIBLE`、有 `round_trip` 須含兩種必備規則 3 題、`n_total = n_weather_real + n_weather_sim` | `bank.py:370-398, 660-708` 正確實作 `n_values`、`bank_violations`、`bank_key_violations` 與 `counts`（EM-4 六鍵）；突變 M2、M3 皆被抓到 | **PASS** |
| **AC(4)** BK-5：無封路／管制情境不得 `source_available = true`、`weather` 必為 `null`、項目必含 `origin`、要加油題目之站營業時間不得僅涵蓋部分時段 | `bank.py:865-1017, 1065-1084, 1125-1159` 均實作並通過測試（含早關、晚開、分段相接、全天不營業、不需加油時允許部分時段）；突變 M7 被抓到。單檔 `bundle_violations` 細節見 R1-48-02 | **PASS** |
| **AC(5)** `missing_items` 含 `road_events` 被拒 | `bank.py:88, 555-567` 明確拒絕 `road_events` 及重複項；突變 M4 被抓到 | **PASS** |
| **AC(6)** `parse_strict_json` 拒絕重複鍵、非有限數、BOM | `bank.py:1208-1212` 全部 7 個讀取函式共用 `parse_strict_json`，AST 確認無直接 `.loads` 呼叫；49 個參數化案例（7 讀取函式 × 7 破壞）全部通過 | **PASS** |
| **AC(7)** AST 與匯入閉包僅含標準函式庫與 `moto_copilot.contracts` | AST 核對恰為 10 個允許模組；獨立 `python -I` 匯入後 `sys.modules` 僅含 `moto_copilot` 與 `moto_copilot.contracts.*`，無產品模組、無 `anthropic` | **PASS** |
| **AC(8)**（CL-E2-4）`hand_values` 缺兩無休息值、非正整數秒、或大於對應預設休息值皆拒 | `bank.py:89-92, 402-413` 檢查四個鍵皆正整數秒且 `norest <= with_rest`（含 Pilot）；突變 M5 被抓到 | **PASS** |
| **H-2 最低核對範圍**（`decision-20261117-high-risk-categories.md` §5） | (1) `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數 **0**。(2) 全部 13 個合成 fixture 僅含虛構名稱與 0°N 0°E 附近座標（32 個座標欄位，最大絕對值 `0.6789`），無私有路徑、無真實 `trip_id`（契約 2 路線目錄僅 `source_trip_id: null`）。(3) 追蹤格式鍵集合封閉且不含座標／軌跡／路徑鍵（唯一 `file` 鍵為 `town_record_ref.file`，限裸檔名且禁 GPX／FIT）；不透明之 `oracle_confirmation` 封鎖與 `planner.llm.privacy.FORBIDDEN_KEYS` 一致之禁用鍵與 `.gpx`/`.fit` 字串（突變 M8 被抓到）；所有違反訊息與 `BankFormatError` 不重複輸入值（突變 M9 被抓到）；`profile.start_anchor` 強制 `null` | **PASS** |
| **H-3 最低核對範圍**（同上 §5） | (1) 無任何 E2 結果或已驗證宣稱；`bank.py` 模組說明載明「does not decide any expected result」「holds no real question」。(2) 無開啟保留行程或私有資料之路徑，v1 拒絕 `real_trip`（DD-E2-3）。(3) E-7 禁用詞掃描：`bank.py` 命中 **0**；`test_e2_bank.py` 僅出現於 `test_h3_the_module_states_its_limits_and_holds_no_result` 的禁用詞檢查清單。(4) 測試 `test_h3_freeze_conditions_are_not_overridden_by_the_format` 確認格式不取代 OR-4／OR-5 | **PASS** |

## 6. 自行執行的檢查、指令與結果

- **環境備註（pytest 暫存目錄）：** 本 worktree 在 agy Windows sandbox 中直接對 `.venv/tmp` 或 `.pytest_cache` 呼叫 `os.mkdir` 會遭遇 `PermissionError: [WinError 5]`（導致 64 個使用 `tmp_path` 的測試於 setup 報錯）。本 Reviewer 未覆寫 `PYTEST_DEBUG_TEMPROOT`，改以 `-p no:cacheprovider --basetemp=<agy scratch 目錄>` 執行目標測試檔，使全部 614 個測試（含 64 個 `tmp_path` 測試）於同一 worktree 內完整執行並通過；未對 worktree 留下任何暫存檔。依派工 tool-use notes（Run 6 事件 35 觀測完整套件於 agy shell 會停住），**未執行完整 pytest 套件**（記於 §7）。

| 檢查項目 | 指令／方式 | 實際結果 |
| --- | --- | --- |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pt1 tests/test_e2_bank.py` | **`614 passed in 5.58s`**，exit 0 |
| 目標測試（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>/pt2 tests/test_e2_bank.py` | **`614 passed in 5.16s`**，exit 0；無 failed／error／skipped／xfailed／xpassed |
| xfail／skip 掃描 | Python regex 掃描 `tests/**/*.py` 的 pytest／unittest skip／xfail markers，並掃描 `tests/test_e2_bank.py` 的 `skip\|xfail` | `marker_hits= []`、`bank_skip_xfail= []` |
| AST 匯入檢查 | Python `ast.parse` 檢查 `experiments/e2/bank.py` | 恰 10 個：`__future__`, `collections.abc`, `datetime`, `fractions`, `math`, `moto_copilot.contracts`, `moto_copilot.contracts.freeze_manifest`, `pathlib`, `re`, `typing` |
| 隔離匯入閉包 | `python -I -c` 載入 `experiments/e2/bank.py` 並列印 `sys.modules` 中 `moto_copilot*` 與 `anthropic` | `['moto_copilot', 'moto_copilot.contracts', 'moto_copilot.contracts.freeze_manifest', 'moto_copilot.contracts.schemas', 'moto_copilot.contracts.validate']`（無產品模組、無 `anthropic`） |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | 輸出空（計數 **0**） |
| 合成 fixture 掃描 | Python 遍歷 `tests/fixtures/e2/*.json`（實為 13 檔） | `coords_count= 32`, `max_abs= 0.6789`；`paths= []`；`trip_id` 字樣僅出現在兩份契約 2 路線目錄的 `"source_trip_id": null` |
| FM-6 與 E1 凍結 | `code_fingerprint`、`manifest_violations`、`rule_t_file_sha256` | `fm6_match= True`（16 檔）、`manifest_violations= []`、`e1_plan_match= True`、`fm_sha256= 5fe7160c…829c` |
| 獨立突變測試（M1–M9） | 於 scratch 暫存目錄複製 `bank.py` 與 `test_e2_bank.py`，逐一植入 9 項缺陷並執行 `pytest -c pyproject.toml -q -x`（不改動 worktree） | **9／9 全部被抓到（rc=1）**：M1（放行 `real_trip`）、M2（`N_TOTAL_MIN=11`）、M3（`N_WEATHER_SIM_MAX=4`）、M4（`missing_items` 放行 `road_events`）、M5（移除 CL-E2-4 `a > b`）、M6（放寬 `+08:00` 至 `+09:00`/`Z`）、M7（允許 `weather` 非 `null`）、M8（移除 `FORBIDDEN_KEYS`）、M9（未知鍵訊息重複鍵名） |
| 邊界探針（M10、M11） | 記憶體內呼叫 `bank.bundle_violations` 與 `bank.requires_refuel` | M10：`bundle_violations` 接受 `source_available=True, events=[]`（記為 R1-48-02）；M11：`40.4 - 20.1 == 20.3` 回傳 `False` |
| Issue #48 內文雜湊 | 離線由 `derivation-spec-e2.md` §6.0＋§6.2＋引用行重建計算 UTF-8 SHA-256 | `903a662a617f8d315113de94ba58a7a4f7559e64f0de05387e3041c93bcba1c8`（與派工 verbatim body 及 run record §4 完全相同） |

## 7. NOT VERIFIED／NOT RUN 項目與 required authority

| 項目 | 狀態、原因與 required authority |
| --- | --- |
| 本次 Reviewer（agy）的 binding、全程實際 model／effort、存取紀錄及 record 原樣搬移 | **NOT VERIFIED by Reviewer，pending dispatcher**。證據位於本 worktree 之外，依 Bindings §3.3 (3)–(4) 與派工說明由 **dispatcher（Orchestrator）** 於 return 後核對並記入 run record |
| 完整 pytest 套件（E-1、E-5 的全套回歸執行） | **NOT RUN by Reviewer**。依派工 tool-use notes（Run 6 事件 35 觀測完整套件於 agy shell 中會因 socket 測試停住），本次僅執行目標測試 `tests/test_e2_bank.py`（614 passed）；完整套件結果由 **dispatcher（Orchestrator）** 於全新 worktree 另行執行並附於 run record |
| 既有 `PYTEST_DEBUG_TEMPROOT`（`.venv/tmp`）預設路徑下的 `tmp_path` 執行 | 在 agy Windows sandbox 中遭遇 `WinError 5`（見 §6），改以 scratch `--basetemp` 補足全部 614 測試；未修改 `PYTEST_DEBUG_TEMPROOT` |
| GitHub Issue #48 線上目前狀態 | **NOT VERIFIED**（派工禁止網路）；已離線驗證 verbatim body 與 run record §4 雜湊一致。如需線上核對由 **Orchestrator** 處理 |
| 私有騎乘資料、研究用配速表、保留行程、真實題庫內容與正式 E2 凍結／執行 | **NOT VERIFIED／NOT RUN**（不屬 #48，且無私有資料授權或支出授權）；required authority ＝ **acceptor（RB-4、RB-7、OC-1 §4.2）**；相關後續 derivation 屬 **Design Authority** |

Verdict: PASS
