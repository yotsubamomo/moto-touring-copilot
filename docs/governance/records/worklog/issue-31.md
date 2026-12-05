# Worklog — Issue #31（SPEC-VAL VAL-2）油量工具與規則 2（`src/moto_copilot/sources/fuel.py`、`validator/rule2.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #31（SPEC-VAL VAL-2），OC-1 第四個 Formal run `run-20261120-oc1-run4` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(9) 都有測試證據（第 7 節 E-2），full pytest 全數通過（E-1），48 項 mutation 全部 KILLED。Concerns 都不阻擋（第 8 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run4-pln`；Ticket BASE `17585d0`（派工時的 HEAD）。派工之後 Orchestrator 另有 record-only commit `d33a97b`（run record）；實作 commit `7eaa55c` 在它之後。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-21 |

## 1. Contract reference

- **Ticket**：Issue #31 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue4-val-2-body.md`）以 `sha256sum` 重算為 `a450d56256ce0ce9cde41ccf030613e6073f650a970b2736a855a60672bdd8c8`，等於派工內容的值；內文是 `derivation-spec-val.md` 第 6.0、6.2 節（Issue 引用 commit `284e33b`）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-VAL v1（`docs/governance/records/decisions/derivation-spec-val.md`）全文，特別是 DD-VAL-1～4、RR-1、第 4.3 節 TX-REASON（R2 的五個模板）、第 4.5 節 FU-1～FU-8 與「已知的行為」、第 4.6 節 R2-1、R2-2、第 6.0、6.2 節、第 8 節（SVAL-AC1～5）、第 13 節 CL-VAL-1（時刻的精確比較，本 Ticket 的營業時段比較沿用同一原則）。
- **SPEC-CON**（`derivation-spec-con.md`）：第 6.0 節的禁令與 E-1～E-7；TB-2、TB-3、TB-5、TB-6、TX-CPLABEL、DF-1、DF-4、DF-6、SC-1、SC-2（FuelPlan、FuelCheckpoint）、V-4、V-5、V-8、V-9；第 13 節 CL-CON-1、CL-CON-2。
- **上位文字**：SPEC-001 §2（`checkpoint_id` 依路線順序編號）、4.6、4.7、5.2、5.3；§9 的 S9、S21、S81；DESIGN §4.1 加油站與油量工具、§4.2 規則 2 與「規則 2 的油量檢查」第 1～7 項、§9.2、§12。契約 2、4（`contracts/schemas.py`、`contracts/validate.py` 的 `checkpoint_arrival` 與 `validate_route_catalog`、`validate_eta_output`；只讀、只匯入）。`routes/checkpoints.py` 的 CN-1～CN-4（旅行順序＝檢查點編號；只讀）。
- **既有程式與紀錄**（只讀、只匯入）：`src/moto_copilot/plan/`；`validator/results.py`、`rules.py`、`status.py`、`rule3.py`、`__init__.py`；`pace.compute_eta`（測試中產生 ETA）；`worklog/issue-28.md`、`issue-29.md`、`issue-30.md`；`decision-20261120-issue29-qda.md`、`decision-20261121-issue30-qda.md`。採用的教訓：錯誤訊息與例外 `args` 不回顯輸入值、不留例外鏈（DD-CON-2、R1-29-03）；數值與時間不失去精度（R1-29-01、CL-VAL-1）；整數欄位不接受 `float` 與 `bool`；公開函式對不合格輸入 fail closed，以固定訊息報錯。
- **Tracked requirement C-5（#30）**：`rule2` 的匯出加入 `validator/__init__.py` 的 `_LAZY`，不直接匯入；`tests/test_rule3.py` 不修改並且通過（見 D-1、E-2 AC(9)、M38）。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.4、3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節（本 Ticket 是 H-4）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261120-oc1-run4`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a14bc7ccee1ed25bd.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: VAL-2 (#31)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- Executor 自行觀測：agentId `a14bc7ccee1ed25bd`，worklog 撰寫時的觀測：assistant 訊息 (`claude-opus-5-5`, `high`) 116 則，集合有 1 個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. 範圍與排除

- **範圍（Ticket 6.2）**：新增 `src/moto_copilot/sources/__init__.py`、`sources/fuel.py`（FU-1～FU-8）、`validator/rule2.py`（R2-1）；修改 `validator/__init__.py`（DD-VAL-1：`judge_rule2` 的匯出與模組說明）。新測試檔 `tests/test_sources_fuel_val2.py`；本 worklog。
- **排除（Ticket 6.2，未做）**：加油站資料集的讀取與營業時間文字的解析（G-SRC：本工具的 `station_hours` 是已正規化的時段）；加油安排的提出與重新規劃（SPEC-PLN）；`checkpoint_labels`、`eta_unknown_detail` 的組成（SPEC-PLN；本 Ticket 只接收）；規則 5（VAL-3）；規則 3 的判定（W-VAL-R3）。
- **沒有修改** `plan/`、`validator/rule3.py`、`results.py`、`rules.py`、`status.py`、`contracts/`、`ingest/`、`pace/`、`routing/`、`routes/`、`experiments/`、`ANALYSIS_PLAN.md`、既有測試（含 `tests/test_rule3.py`、`test_plan_con1.py`、`test_plan_con2.py`、`test_validator_val1.py`、`test_eta.py`；新測試只匯入它們的輔助函式）。沒有在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`。FM-6 的 16 個檔與分析計畫檔沒有變更（E-5）。

## 4. Work performed

1. 讀第 1 節列出的契約與治理文件；以 `sha256sum` 核對 Issue 內文。
2. 讀 `plan/` 的 `schema.py`（FuelPlan、FuelCheckpoint）、`validate.py`（V-5、V-8、V-10、V-16 與 `_instant`）、`texts.py`（TX-REASON 的 R2 模板、`TX_REASON_R2_FUEL_OK_NO_STATIONS`、`TX_REASON_MISSING_*`、`checkpoint_label`）、`display.py`（DF-4、DF-6）；`contracts/schemas.py` 的契約 2、4 與 `contracts/validate.py` 的 `checkpoint_arrival`、路線目錄的不變條件；`routes/checkpoints.py` 的旅行順序；`pace/table.py` 的 `compute_eta`；VAL-1 的 `validator/` 與測試的 AST、子行程檢查。
3. 以 venv 的 Python 3.11.2 確認 `import moto_copilot.sources` 載入的模組（`jsonschema`、`moto_copilot.contracts.{schemas,validate}`、`moto_copilot.plan.*`、`urllib.parse`；沒有 `http`、`socket`、`ssl`、`urllib.request`、`anthropic`、`moto_copilot.validator` 或 `planner`）。
4. 實作三個新模組並修改 `validator/__init__.py`（第 5、6 節）。
5. 寫 `tests/test_sources_fuel_val2.py`（第 7 節 E-2）。
6. 暫時性的 mutation checks（第 7 節），每一項以原始位元組還原，結束後以 `sha256sum -c` 核對。第一輪 48 項中 M19 存活；補一個測試後全部 KILLED。
7. 實作 commit `7eaa55c`（只在本機，沒有 push）；在該 subject 上跑 full pytest；本 worklog。

## 5. Decisions and assumptions

都在 accepted contract 內的 HOW；沒有改變 requirement、AC、invariant 或 gate。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **`judge_rule2` 經 `validator/__init__.py` 的 `_LAZY` 延後載入**（`"judge_rule2": "rule2"`；`__getattr__` 內的 `from . import results, rule2, rules, status`），不在 `__init__.py` 直接匯入。`sources` 的公開名稱（`compute_fuel_plan`、`FuelComputation`）**不**加入 `validator` 的匯出：DD-VAL-2 規定 `validator/` 不匯入 `sources`，VAL-1 既有的 E-9 測試也要求 `from moto_copilot.validator import *` 不載入 `moto_copilot.sources`。它們由 `moto_copilot.sources` 匯出（見 C-1） | DD-VAL-1、DD-VAL-2；#30 C-5；SPEC-B1 CL-B1-6 第 1 項 |
| D-2 | **旅行順序＝檢查點編號**（`-CP` 之後的數字，SPEC-001 §2「依路線順序由 01 起編」；RTE 的 CN-1～CN-4 依此編號）。輸入的清單順序不影響結果（測試以多種排列核對）。依編號排序後核對：恰有一個 `start`，排第一、`after_seg_count = 0`；恰有一個 `end`，排最後、等於 n；最多一個 `turnaround`，在 0 與 n 之間；`after_seg_count` 不倒退；`fuel_station` 必須有 `station_ref`，其他種類不得有；ID 與編號不重複、前綴是路線的 `route_id`；路段的 `seg_index` 恰為 0..n−1、`length_m` > 0。不合格是錯誤 | FU-1「路線目錄的檢查點順序（travel order）」；契約 2；fail closed |
| D-3 | **FU-1 的錯誤**：`refuel_checkpoint_ids` 必須是 `list`／`tuple` 的 `str`；每一個都必須是這條路線的 `fuel_station`（`start`、`end`、`turnaround`、`waypoint`、其他路線或不存在的 ID 都是 `ValueError`）；重複的 ID 是錯誤 | FU-1；AC(8) |
| D-4 | **FU-2 的抵達時間**：`start` 兩者 `null`；其他列入的檢查點呼叫 `contracts.validate.checkpoint_arrival`。呼叫前先確認它會讀的列恰有一列（`plan_id` 相同、`seg_index = after_seg_count − 1`），否則以固定訊息報錯（`checkpoint_arrival` 的 `next()` 會拋出 `StopIteration`）；每一列都要有 `plan_id`、`int` 的 `seg_index`、`eta_typ`、`eta_safe`；取得的兩個時間必須是 SC-1 的真實時間，且 `eta_typ ≤ eta_safe`。位於起點的計畫加油站（`after_seg_count = 0`）的抵達時段是 `departure_time`（`checkpoint_arrival` 的定義）。ETA 的 `status = unknown` 時不讀任何列，全部抵達時間是 `null` | FU-2；契約 4 不變條件 4 |
| D-5 | **精確的數值**：所有數值輸入（`length_m`、油箱、油耗、保留油量、出發油量）以 `Fraction` 取得給定的 `int`／`float` 的精確值，距離、扣除、保留油量與比較都沒有捨入誤差；只在輸出時轉成 `float`。測試 `test_the_comparison_is_exact_not_in_floating_point`：同樣的步驟以 `float` 計算會得到 0.5999999999999999 < 0.6，精確計算等於保留油量，不算低於 | FU-7「比較一律用未取位的值」；R1-29-01 的同一原則 |
| D-6 | **精確的時刻**：營業時段（有時區的 `datetime`）與抵達時間（SC-1 字串）都轉成 `(整秒, 去掉結尾 0 的小數位數字)` 比較，與 `plan.validate._instant`、CL-VAL-1 相同；SC-1 的 6 位以上小數不被截斷（`08:11:30.0000001` 晚於 `08:11:30`）。營業時段可以是任何時區，依時刻比較 | FU-4、FU-6；CL-VAL-1 |
| D-7 | **FU-4 的狀態與油量**：OPEN ⇔ 存在一個時段 `open ≤ arrival_typ` 且 `arrival_safe ≤ close`（等於是 OPEN）；營業時段已知、抵達時段已知而沒有時段容納它（含空清單、跨兩個時段）是 CLOSED；營業時段是 `None`、沒有這個鍵或抵達時段未知是 UNKNOWN。OPEN 之後油量設為油箱容量；CLOSED 不變；UNKNOWN 之後**每一個**檢查點的剩餘油量是 `null`，之後再遇到 OPEN 的站也不恢復（「之後每個檢查點」；V-8；見 C-6）。UNKNOWN 的站本身的抵達油量照算（V-8「不含它本身」）。站的狀態與油量是否已知無關（UNKNOWN 之後的站仍判定 OPEN／CLOSED） | FU-4；DESIGN §4.2 第 3、6 項；V-8；S9 |
| D-8 | **FU-3**：每兩個相鄰的列入檢查點之間的距離＝`seg_index ∈ [前一個的 after_seg_count, 這一個的 after_seg_count)` 的 `length_m` 總和；沒有列入的檢查點（途經點、沒有安排的站）不切開路段。油耗＝距離 ÷ 1000 × 油耗 ÷ 100。剩餘油量可以是負數（油箱在那之前就會用完），照實輸出、不截成 0（見 C-4） | FU-3；FU-4 |
| D-9 | **FU-5**：`tank_capacity_l` 或 `consumption_l_per_100km` 是 `None` 時，`reserve_l` 與每一個 `fuel_on_arrival_*` 都是 `null`，`below_reserve` 是空的，`profile_missing` 依序記下缺的項目（`tank_capacity_l`、`consumption_l_per_100km`）；營業時段與抵達時間的判定照常（狀態仍寫入 FuelPlan）。FuelPlan 的 `tank_capacity_l`、`consumption_l_per_100km`、`reserve_pct` 寫出給定的值（缺的是 `null`） | FU-5；NFR4；H-4 |
| D-10 | **FU-7 的輸出**：`fuel_on_arrival_l` ＝ DF-6（`plan.fmt_liters`，half up 一位小數）後存成 `float`；`fuel_on_arrival_pct` ＝ **未取位的**公升 ÷ 油箱 × 100，經 DF-4（`plan.fmt_pct1`）後存成 `float`（見 C-3）；`reserve_l` ＝ 油箱 × `reserve_pct` ÷ 100，不取位（FU-7 沒有要求取位；規則 5 以 DF-6 比對它）。`station_evidence_id`：計畫加油站而營業時段不是 `None` 時是 `station_evidence_id`（ETA 未知時也是，FU-7 的條件只看營業時段），其他是 `null`；有站需要它而參數是 `None` 是錯誤。`refuel_planned` 是 `kind == fuel_station`（列入的站都是計畫加油站） | FU-7；SPEC-001 4.7；V-5、V-8 |
| D-11 | **`FuelComputation`**（`NamedTuple`）：`plan`、`below_reserve`、`closed`、`hours_unknown`（檢查點 ID 的 tuple，依旅行順序）、`eta_unknown`（`bool`）、`profile_missing`，另加三個只供核對的欄位 `leg_distance_m`、`leg_fuel_l`、`unrounded_fuel_l`（與 `plan["checkpoints"]` 一一對應，`float` 或 `None`；規則 2 不讀它們，見 C-5）。`below_reserve` 只比較計畫加油站、`turnaround`、`end`，不含 `start`；剩餘油量未知的檢查點不比較。`hours_unknown` 是營業時段為 `None`（或沒有鍵）的計畫加油站，ETA 是否已知都列入（R2-2 的順序讓 ETA 未知優先） | FU-7；R2-2 |
| D-12 | **FU-8**：`reserve_pct` 0 ＜ x ＜ 100、`start_fuel_pct` 0～100、`tank_capacity_l`、`consumption_l_per_100km` 非 `None` 時 ＞ 0；四者都必須是有限的 `int`／`float`（`bool`、字串、NaN、inf 是錯誤）。`station_hours` 是 mapping；鍵是非空的 `str`；值是 `None` 或 `(open, close)` 的清單，兩者是有時區的 `datetime` 且 `open < close`。`profile_evidence_id` 必須符合 TB-5 的樣式。全部是錯誤（`TypeError`／`ValueError`），不是 UNKNOWN | FU-8；FU-6 |
| D-13 | **規則 2 讀的介面**：`judge_rule2(computation, *, eta_unknown_detail, checkpoint_labels, evidence_ids)`。`rule2.py` 不匯入 `sources`（DD-VAL-2），以欄位名稱讀 `computation`。`checkpoint_labels` 解讀為「`checkpoint_id` → TX-CPLABEL 文字」的 mapping（呼叫者以 `plan.checkpoint_label` 由路線目錄的 `name`、`kind` 產生；見 C-2），必須含 `reason` 指名的檢查點。`eta_unknown_detail`：`eta_unknown` 時必須是非空的 `str`，否則必須是 `None`（與 `judge_rule1` 相同）。`evidence_ids` 經 RR-1 原樣傳入 | R2-1；TX-CPLABEL；RR-1 |
| D-14 | **R2-1 的判定順序**：`below_reserve` → `R2_BELOW_RESERVE`（第一個）；`closed` → `R2_STATION_CLOSED`（第一個）；`eta_unknown` → `R2_ETA_UNKNOWN`（`UPSTREAM_UNKNOWN`）；`profile_missing` → `R2_PROFILE_INCOMPLETE`（`MISSING_INPUT`；`{missing}` 取 `TX_REASON_MISSING_TANK`／`_CONSUMPTION`／`_BOTH`）；`hours_unknown` → `R2_STATION_HOURS_UNKNOWN`（`NO_SOURCE`，第一個）；其他 `R2_FUEL_OK`，FuelPlan 中沒有 `fuel_station` 時用 `TX_REASON_R2_FUEL_OK_NO_STATIONS`。`{fuel_l}`、`{reserve_l}` 以 DF-6、`{arrival_typ}`、`{arrival_safe}` 以 DF-1 由 FuelPlan 的值格式化（判定只用未取位的清單） | R2-1、R2-2；第 4.3 節；SD-11 |
| D-15 | **規則 2 對 computation 的一致性核對**（fail closed，避免手組或不一致的 computation 得到 PASS）：清單的 ID 都在 FuelPlan 中、不重複；`below_reserve` 是 `fuel_station`／`turnaround`／`end` 且有油量；`closed` 是狀態 CLOSED 且有抵達時間的站；`hours_unknown` 是狀態 UNKNOWN 的站；FuelPlan 中每一個 CLOSED 的站都在 `closed`；每一個 UNKNOWN 的站在 `hours_unknown` 或 `eta_unknown` 為真；`profile_missing` 非空 ⇔ `reserve_l` 是 `null`，非空時 `below_reserve` 必須是空的；`profile_missing` 只能是兩個名稱依序的組合 | SVAL-AC3；H-4 |
| D-16 | **「CLOSED 與 ETA 未知同時」**（AC(5)）由 `compute_fuel_plan` 產生不出來（ETA 未知時抵達時間都是 `null`，不會有 CLOSED，FU-2、FU-4），所以在 `judge_rule2` 上以手組的 `FuelComputation` 測試（R2-1 是定義在 computation 的欄位上的順序）；其餘兩個組合（低於保留油量＋另一站沒有營業時間、ETA 未知＋缺 Profile）都由 `compute_fuel_plan` 產生，另加 ETA 未知＋低於保留油量、ETA 未知＋沒有營業時間 | AC(5)；R2-1 |
| D-17 | **AC(1) 的資料**：路線目錄是合成的契約 2 紀錄（`RS-00000000a1` 等，`route_source = routing`，終點座標是 (0, 0) 附近的佔位值），測試以 `contracts.validate_route_catalog` 核對為空；ETA 以 `pace.compute_eta`（`tests/test_eta.py` 的合成配速表）在測試中產生，以 `validate_eta_output` 核對為空；ETA 未知以「C3 沒有配速」產生。只有 6 位以上小數的精度測試（`test_station_window_is_compared_exactly_beyond_microseconds`）手寫 ETA 紀錄：欄位形狀依契約 4，數值是佔位值，不宣稱滿足契約 4 的全部不變條件（見 C-10） | AC(1)「以 `pace.compute_eta` 在測試中產生，或手寫……worklog 寫明」 |
| D-18 | 錯誤一律在 `except` 區塊之外拋出（`_key_of_text`、`_one_decimal`、`_float`、`rule2._sc1`、`rule2._liters`）；`plan.fmt_liters`／`fmt_pct1`／`fmt_time` 只在值已檢查過之後才呼叫，或包在只記下失敗的區塊內，所以例外沒有 `__cause__`／`__context__`。極大的數（`1e300` 公尺）以固定訊息報錯，不洩漏 `OverflowError` 或 `decimal.InvalidOperation` | DD-VAL-3；R1-29-03 的教訓 |
| D-19 | E-8：每一個測試中由 `compute_fuel_plan` 回傳的 FuelPlan 都在輔助函式 `fuel()` 內嵌進 `test_plan_con2.py` 的合成 PlanResult（換上該路線的 `route_id`、清空 `breaks`、`refuel_stops`），通過 `plan.validate_plan_response`（含 V-5、V-8）；每一個 `judge_rule2` 的結果都在 `r2()`／測試內通過 `plan.validate_rule_result`。另有兩個整合測試以 VAL-2 的 FuelPlan 與規則 2 結果、ST-1 的狀態組成 `plan` 與 `infeasible` 的 PlanResult，通過 `validate_plan_response`（含 V-4、V-11） | E-8 |
| D-20 | E-9：AST 測試（沿用 VAL-1 的 `_imports`、`_io_violations`）證明 `sources/fuel.py` 只匯入標準函式庫、`moto_copilot.plan.*` 與恰好 `moto_copilot.contracts.validate.checkpoint_arrival`；`sources/__init__.py` 只匯入 `sources.fuel`；`rule2.py` 與 `validator/__init__.py` 只匯入標準函式庫、`moto_copilot.plan`、`moto_copilot.validator`，不含 `sources`；沒有 `open`、`print`、`logging`。子行程 `python -I -c …`（程式碼自己把 `src` 放進 `sys.path`，核對 `sys.flags.isolated == 1`）：`import moto_copilot.validator` 再取 `judge_rule2` 與 `import *`，不載入 `anthropic`、`openai`、`moto_copilot.planner`、`moto_copilot.sources` 或 HTTP 模組；單純的 `import moto_copilot.validator` 不載入 `rule2`；`import moto_copilot.sources` 不載入 `anthropic`、`planner`、`validator`、`routing`、`routes`、`pace`、`ingest` 或 HTTP 模組（`http`、`urllib.request`、`urllib3`、`requests`、`httpx`、`aiohttp`、`socket`、`ssl`） | E-9；DD-VAL-2；AB-7 |

## 6. Artifacts

| 檔案 | 內容 |
| --- | --- |
| `src/moto_copilot/sources/__init__.py`（新增） | 匯出 `compute_fuel_plan`、`FuelComputation`；模組說明 |
| `src/moto_copilot/sources/fuel.py`（新增） | `compute_fuel_plan`、`FuelComputation`；常數；模組說明含第 4.5 節的已知行為（起點的計畫加油站、單一平均油耗、折線長度）與負油量不截斷 |
| `src/moto_copilot/validator/rule2.py`（新增） | `judge_rule2` |
| `src/moto_copilot/validator/__init__.py`（修改） | `_LAZY` 增加 `judge_rule2`；模組說明依現況改寫（規則 2 已建立、規則 5 尚未） |
| `tests/test_sources_fuel_val2.py`（新增） | 第 7 節 E-2（227 個測試） |

Commit：`7eaa55c`（`[Modify] – Add the fuel tool and rule 2 to sources and the validator (VAL-2)`），只在本機，沒有 push。五個檔 `git ls-files --eol` 都是 `i/lf w/lf`。

## 7. Verification

### E-1 pytest（subject `7eaa55c` 的程式與測試；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

`.venv/Scripts/python.exe -m pytest -q` 的完整輸出（在 mutation 的最後一輪與還原核對、以及 commit 之後執行，exit code 0；沒有新增 xfail／skip）：

```text
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
...                                                                      [100%]
6411 passed in 122.94s (0:02:02)
```

本 Ticket 的測試檔單獨執行：`227 passed`；與 `tests/test_rule3.py` 一起：`320 passed`。

### E-2 AC 對測試（全部 PASS；`tests/test_sources_fuel_val2.py`）

| AC | 內容 | 測試 |
| --- | --- | --- |
| (1) 資料 | 五個合成路線目錄通過 `validate_route_catalog`；`compute_eta` 的 ETA（ok 與 unknown）通過 `validate_eta_output` | `test_the_synthetic_catalogs_and_etas_conform_to_contracts_2_and_4` |
| (1) FU-1、S81 | 單向：只列出起點、兩個計畫加油站、終點；同一邊界上編號在前的站列入、途經點與沒有安排的站不列入；種類、`refuel_planned`、狀態、`station_evidence_id`；起點的抵達時間 `null`，其他等於 ETA 的對應列 | `test_s81_one_way_lists_start_planned_stations_and_end_only`、`test_unplanned_stations_and_waypoints_are_never_listed` |
| (1) S21 | 來回：同一座站（`SYN-ST-A`）在去程與回程各一個檢查點，兩個都安排加油時都列入，`checkpoint_id` 不同、抵達時間不同；折返點列入；油量逐段（4.0、3.0、8.0、6.0、9.0） | `test_s21_round_trip_lists_the_same_station_twice_with_different_ids`、`test_round_trip_lists_the_turnaround_without_planned_stations`、`test_only_one_of_the_two_passes_of_a_station_planned` |
| (1) FU-2、順序 | 抵達時間是在該處休息之前（加 600 秒休息後，該站不變、下一站晚 600 秒）；旅行順序依檢查點編號，輸入的排列不影響結果 | `test_fu2_the_arrival_is_before_the_break_taken_there`、`test_travel_order_is_the_checkpoint_number_not_the_input_order` |
| (2) FU-3、FU-4 | 非整數的長度、油箱、油耗、保留與出發油量：每段距離、油耗、未取位的剩餘油量與手算值相同（`abs=1e-9`）；OPEN 加滿、CLOSED 不加；DF-6／DF-4 的取位等於手算值的 half up；距離是列入的檢查點之間的折線總和；負的剩餘油量照實輸出；half up（5.25 → 5.3、−0.275 → −0.3） | `test_fu3_fu4_fuel_use_equals_the_hand_computation`、`test_fu3_the_distance_is_the_catalog_polyline_between_listed_checkpoints`、`test_fu4_the_fuel_on_arrival_can_be_negative_and_is_not_clamped`、`test_fu7_litres_and_percent_are_rounded_half_up_on_one_decimal` |
| (3) 營業時段 | 完全在時段內（含兩端相等）→ OPEN 並加滿；`arrival_safe` 超出 1 秒、`arrival_typ` 早 1 秒 → CLOSED 不加；跨兩個時段 → CLOSED；空清單 → CLOSED；6 位以上小數精確比較（4 例）；其他時區相同時刻 | `test_window_inside_the_hours_is_open_and_refills_otherwise_closed`（4 例）、`test_a_window_split_over_two_intervals_is_closed`、`test_an_empty_interval_list_is_closed_all_day_with_evidence`、`test_station_window_is_compared_exactly_beyond_microseconds`（4 例）、`test_opening_hours_in_another_timezone_are_the_same_instants` |
| (3) S9 | 沒有資料（`None`、沒有鍵、只有別的站）→ UNKNOWN，它本身的油量照算、之後全部 `null`、`station_evidence_id` 是 `null`；之後 OPEN 的站也不恢復；V-8 拒絕 UNKNOWN 之後的數值；沒有名稱的站以 TX-CPLABEL 的 ID 形式顯示 | `test_s9_no_hours_is_unknown_and_every_later_fuel_value_is_null`（3 例）、`test_an_open_station_after_an_unknown_one_does_not_bring_the_fuel_back`、`test_s9_v8_rejects_a_fuel_value_after_an_unknown_station`、`test_unknown_station_without_a_name_is_labelled_with_its_id` |
| (3) ETA 未知 | 抵達時間全部 `null`、每個計畫加油站 UNKNOWN、第一個計畫加油站之後的油量 `null`；沒有計畫加油站時仍是 `R2_ETA_UNKNOWN`（不是 PASS）；不讀任何列的時間 | `test_eta_unknown_makes_every_planned_station_unknown_and_later_fuel_null`、`test_eta_unknown_without_planned_stations_keeps_the_fuel_and_is_still_unknown`、`test_an_unknown_eta_reads_no_row_times` |
| (4) FU-5 | 缺油箱、缺油耗、兩者都缺：全部油量與 `reserve_l` 是 `null`，`R2_PROFILE_INCOMPLETE`（`MISSING_INPUT`、5.3 的指引），`{missing}` 三種文字；營業時段照常判定 | `test_fu5_a_missing_profile_value_gives_null_fuel_and_profile_incomplete`（3 例） |
| (4) 不預設滿油 | 出發油量 0% → 起點 0.0 公升，終點 −0.4 公升，`R2_BELOW_RESERVE`；出發油量依比例（50%、100、12.5%）；保留油量依比例 | `test_no_full_tank_is_assumed_a_start_of_zero_starts_from_zero`、`test_the_start_fuel_is_the_given_share_of_the_tank`（3 例）、`test_the_reserve_is_the_given_share_of_the_tank` |
| (5) R2-1 每一種結果 | `R2_FUEL_OK`（有站／沒有站，兩種文字）、`R2_BELOW_RESERVE`（第一個）、`R2_STATION_CLOSED`（第一個與它的時段）、`R2_STATION_HOURS_UNKNOWN`（第一個）、`R2_PROFILE_INCOMPLETE`、`R2_ETA_UNKNOWN`；六個代碼都由 `compute_fuel_plan` 產生 | `test_r2_fuel_ok_with_planned_stations`、`test_r2_fuel_ok_without_planned_stations_leaves_the_station_clause_out`、`test_r2_below_reserve_names_the_first_checkpoint_below`、`test_r2_station_closed_names_the_first_closed_station_and_its_window`、`test_r2_hours_unknown_names_the_first_station_without_hours`、`test_r2_every_result_is_reachable_and_valid` |
| (5) 組合 | 低於保留＋另一站沒有營業時間 → FAIL；CLOSED＋ETA 未知 → FAIL（手組，D-16）；ETA 未知＋缺 Profile → `R2_ETA_UNKNOWN`；另：低於保留先於 CLOSED、ETA 未知＋低於保留 → FAIL、ETA 未知＋沒有營業時間 → `R2_ETA_UNKNOWN`、缺 Profile 先於沒有營業時間 | `test_r2_below_reserve_and_another_station_without_hours_is_fail`、`test_r2_closed_and_eta_unknown_together_is_fail`、`test_r2_eta_unknown_and_missing_profile_together_is_eta_unknown`、`test_r2_below_reserve_comes_before_closed`、`test_r2_below_reserve_and_eta_unknown_together_is_fail`、`test_r2_eta_unknown_and_station_hours_unknown_together_is_eta_unknown`、`test_r2_missing_profile_comes_before_hours_unknown` |
| (6) 未取位 | 3.96 公升對 4.0 公升 → FAIL，FuelPlan 兩者都顯示 4.0，`reason` 是「4.0 公升，低於安全保留油量 4.0 公升」；剛好等於保留油量不是低於；精確計算（float 會誤判）；規則 2 讀清單、不讀取位後的數 | `test_3_96_litres_against_a_4_0_reserve_is_fail_although_both_show_4_0`、`test_exactly_the_reserve_is_not_below_it`、`test_the_comparison_is_exact_not_in_floating_point`、`test_rule2_reads_the_lists_not_the_rounded_numbers` |
| (6) 起點不比較 | 出發油量低於保留油量時起點不列入 `below_reserve` | `test_the_start_is_never_compared_with_the_reserve` |
| (7) 起點的計畫加油站 | `after_seg_count = 0` 的計畫加油站以出發油量（1.2 公升 < 2.4）抵達，抵達時段是出發時間，`R2_BELOW_RESERVE`；之後加滿 | `test_a_planned_station_at_the_start_with_a_low_start_fuel_is_fail` |
| (8) `refuel_checkpoint_ids` | 起點、途經點、終點、折返點、其他路線的站、不存在的 ID、重複、sentinel → `ValueError`；字串、集合、非字串的項目、`None` → `TypeError` | `test_refuel_ids_must_be_fuel_stations_of_this_route`（7 例）、`test_the_turnaround_is_not_a_station`、`test_refuel_ids_must_be_a_list_of_str`（4 例） |
| (9) E-8 | 每一個 FuelPlan 嵌進合成 PlanResult 通過 `validate_plan_response`（D-19）；每一個規則 2 結果通過 `validate_rule_result`；`plan` 與 `infeasible` 的整合 | 上列全部（經 `fuel()`、`r2()`）；`test_e8_a_plan_result_with_val2_fuel_plans_and_rule2_results_passes_validation`、`test_e8_an_infeasible_rule2_result_in_a_plan_result_passes_validation` |
| (9) E-9 | AST（`fuel.py`、`sources/__init__.py`、`rule2.py`、`validator/__init__.py`）與檢查器自測；三個 `python -I` 子行程；匯出 | `test_the_fuel_import_checker_catches_what_it_must`、`test_e9_ast_fuel_imports_only_what_dd_val_2_allows`、`test_e9_ast_sources_package_imports_only_its_fuel_module`、`test_e9_ast_rule2_and_the_validator_package_import_only_what_dd_val_2_allows`（2 例）、`test_e9_python_isolated_import_validator_loads_no_sources_planner_llm_or_http`、`test_e9_python_isolated_bare_import_validator_loads_no_rule_module`、`test_e9_python_isolated_import_sources_loads_no_planner_llm_or_http`、`test_package_exports` |
| (9) C-5 | `tests/test_rule3.py` 未修改，全部通過（`import moto_copilot.validator.rule3` 仍只載入標準函式庫） | `tests/test_rule3.py` 全部；M38 |
| FU-8、不合格的輸入 | 36 種參數錯誤；25 種路線目錄錯誤（含 `seg_index`／`after_seg_count` 的 `float` 與 `bool`）；折返點在端點；16 種 ETA 錯誤；`station_evidence_id` 何時可以是 `None`；輸入不變、輸出是新的；極大的值是固定錯誤 | `test_fu8_and_malformed_arguments_are_errors`（36 例）、`test_malformed_catalogs_are_errors`（25 例）、`test_a_turnaround_at_an_end_of_the_route_is_an_error`、`test_malformed_etas_are_errors`（16 例）、`test_station_evidence_may_be_none_when_no_planned_station_has_hours`、`test_inputs_are_not_changed_and_outputs_are_new`、`test_values_too_large_to_write_are_a_fixed_error` |
| R2 的輸入 | 合格的手組 computation；21 種不一致或不合格的 computation；`eta_unknown_detail`、`checkpoint_labels`、`evidence_ids` 的錯誤；`reason` 指名的檢查點必須有標籤；輸入不變 | `test_a_hand_made_computation_that_holds_together_is_judged`、`test_a_computation_that_does_not_hold_together_is_an_error`（21 例）、`test_judge_rule2_argument_errors`（3 例）、`test_eta_unknown_needs_a_detail`（3 例）、`test_the_label_of_the_named_checkpoint_is_required`、`test_judge_rule2_does_not_change_the_computation` |
| DD-VAL-3 | 28 種錯誤以 sentinel（`SENTINEL7731`、`7731`、`07:31`、`7:31:31`、`CP77`、座標樣式）觸發，訊息、`args`、`repr` 都不含它們，而且沒有例外鏈 | `test_errors_do_not_echo_input_values`（28 例） |
| E-7、已知行為 | 四個模組與測試檔的禁用詞掃描（CON-1 的掃描器）；模組說明寫明第 4.5 節的已知行為 | `test_e7_wording`（5 例）、`test_the_module_docstring_states_the_known_behaviours` |

### E-3 合成資料

測試只用合成的值：合成的路線與檢查點代號（`RS-00000000a1`～`RS-00000000e5`）、整數或任意的路段長度、(0, 0) 附近的佔位終點座標（不是任何地點）、合成的加油站代號（`SYN-ST-A` 等）與名稱（「合成加油站甲」）、合成日 2026-11-21 的時刻與營業時段、`tests/test_eta.py` 的合成配速表、`tests/test_plan_con2.py` 的合成 PlanResult。符合座標對樣式的字串只有 V-9 的 sentinel「24.7731, 120.7731」，不對應任何真實位置。沒有真實加油站資料（G-SRC）。沒有讀 `data/`、任何 GPX、保留行程或 `.env`；測試讀取的檔案只有 `src/moto_copilot/{sources,validator}/*.py`、本測試檔與 `test_plan_con1.py` 既有的 SPEC-001 讀取。

### E-4 沒有網路請求，沒有 LLM 呼叫

新模組沒有網路程式（E-9 的 AST 與子行程）。測試唯一的子程序是本機的 `python -I -c …`。沒有建立 Anthropic client，沒有 API 支出。沒有執行 `experiments/` 的腳本。

### E-5 既有檔案與「不得修改」的路徑

```text
$ git diff --stat 17585d0..7eaa55c
 .../records/run/run-20261120-oc1-run4.md           |    3 +-
 src/moto_copilot/sources/__init__.py               |   16 +
 src/moto_copilot/sources/fuel.py                   |  517 ++++++++
 src/moto_copilot/validator/__init__.py             |   15 +-
 src/moto_copilot/validator/rule2.py                |  223 ++++
 tests/test_sources_fuel_val2.py                    | 1282 ++++++++++++++++++++
 6 files changed, 2050 insertions(+), 6 deletions(-)

$ git diff --name-only 17585d0..7eaa55c -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite
（空）
```

run record 的 3 行是 Orchestrator 在派工之後的 record-only commit `d33a97b`，不是本 Ticket 的變更。另以 `git diff --name-only 17585d0..7eaa55c -- src/moto_copilot/plan src/moto_copilot/validator/rule3.py src/moto_copilot/validator/results.py src/moto_copilot/validator/rules.py src/moto_copilot/validator/status.py src/moto_copilot/routing src/moto_copilot/routes experiments app DESIGN.md README.md docs/spec docs/ui docs/requirement prototype pyproject.toml ANALYSIS_PLAN.md tests/conftest.py tests/test_rule3.py tests/test_plan_con1.py tests/test_plan_con2.py tests/test_validator_val1.py tests/test_eta.py` 核對：空。`git diff --name-status`：`validator/__init__.py` 是 `M`（範圍內），其他四個是 `A`。`git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`*.key`、`data/raw/`、`data/private/`、`data/bmw/`。staged 清單在 commit 前核對過，只有上述五個檔，沒有 `.env`、GPX、`data/`、run record 或 `docs/review/ui-delta-review-20261120.zip`。

### E-6 高風險類別的 self-verification（H-4；高風險 record §5 的清單；不是 audit）

- **H-1～H-3：不涉及**（判定依高風險 record 3.1～3.3）：沒有憑證、付費呼叫、外部端點（H-1）；沒有私有資料、位置或軌跡，測試資料全部合成（H-2）；沒有實驗結果、狀態宣稱或固定文字的新增（文字都取自 `plan/texts.py`，H-3）。以最終 diff 重新判定，結論相同。
- **H-4 判定 3.4 第 1 項（規則 2 的判定）**：R2-1 的六個結果與六個組合都有測試；FAIL 先於 UNKNOWN（M29、M30、M45）；UNKNOWN 的順序（M31、M32）；第一個（M34）；沒有站時的文字（M35）。規則 2 只讀 computation 的未取位清單（`test_rule2_reads_the_lists_not_the_rounded_numbers`），不一致的 computation 是錯誤，不會得到 PASS（D-15；M36）。
- **H-4 判定 3.4 第 3 項（油量工具的缺漏處理、不預設滿油）**：
  - 缺 Profile → 全部 `null` 與 UNKNOWN，不以預設值代替（M12、M44）；出發油量依給定的比例，0% 從 0 開始（M4）；只有 OPEN 加滿（M7），CLOSED 不加；
  - 沒有營業時段 → UNKNOWN，之後全部 `null`（M8、M9、M10、M40），不是 OPEN 或 CLOSED；ETA 未知 → 每個計畫加油站 UNKNOWN、`R2_ETA_UNKNOWN`，沒有計畫加油站時也不是 PASS（M11）；
  - 比較用未取位、精確的值（M1、M2、M22）；時刻不截斷（M21）；起點不比較（M3），計畫加油站要比較（M41）；
  - 清單只含起點、計畫加油站、折返點、終點（M15、M16），旅行順序（M18），抵達時間（M42、M43），距離與單位（M13、M14），取位（M19、M20）；
  - 不合格的輸入都是固定訊息的錯誤，不是 UNKNOWN 或預設值（M17、M23～M25、M46～M48）；訊息不回顯值、沒有例外鏈（M26、M27）。
- **Planner 不能改寫狀態**：`judge_rule2` 只讀工具的結構化輸出；`eta_unknown_detail` 與標籤只進文字，不影響結果。
- **匯入限制（AB-7）**：AST 與 `python -I` 子行程（M28、M37、M38）；`tests/test_rule3.py` 的 CL-B1-6 檢查不受影響。

### Mutation checks（暫時性；self-verification，不是 audit）

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate_val2.py` 執行：每一項只改 `sources/fuel.py`、`validator/rule2.py` 或 `validator/__init__.py` 的一處（先確認樣式恰好出現一次），執行 `pytest -x -q -p no:cacheprovider tests/test_sources_fuel_val2.py tests/test_rule3.py tests/test_validator_val1.py`，再以原始位元組還原；結束後 `sha256sum -c` 確認三個模組與測試檔都與 mutation 前相同（全部 `OK`）。

第一輪 48 項中 **M19 存活**（litres 以 `round()` half to even 取位）：既有測試的值沒有落在 .x5 的邊界。補強：新增 `test_fu7_litres_and_percent_are_rounded_half_up_on_one_decimal`（5.25 → 5.3、−0.275 → −0.3、−2.75 → −2.8）。補強後在最終的測試檔上重跑全部 48 項：

| # | Mutation | 抓到的測試（第一個失敗） |
| --- | --- | --- |
| M1 | 低於保留：`<` 改 `<=` | `test_exactly_the_reserve_is_not_below_it` |
| M2 | 以取位後的值比較 | `test_3_96_litres_against_a_4_0_reserve_is_fail_although_both_show_4_0` |
| M3 | 起點也比較 | `test_no_full_tank_is_assumed_a_start_of_zero_starts_from_zero` |
| M4 | 出發時預設滿油 | `test_s21_round_trip_lists_the_same_station_twice_with_different_ids` |
| M5 | OPEN 只看 `arrival_typ` | `test_window_inside_the_hours_is_open_and_refills_otherwise_closed[…CLOSED]` |
| M6 | OPEN 要求 `typ` 嚴格晚於開門 | `test_window_inside_the_hours_is_open_and_refills_otherwise_closed[…OPEN]` |
| M7 | CLOSED 也加滿 | `test_fu3_fu4_fuel_use_equals_the_hand_computation` |
| M8 | UNKNOWN 之後不設為 `null` | `test_s9_no_hours_is_unknown_and_every_later_fuel_value_is_null[hours0]` |
| M9 | UNKNOWN 之後的 OPEN 恢復油量 | 同上 |
| M10 | 沒有鍵視為當天不營業 | `test_s9_…[hours1]` |
| M11 | ETA 未知視為 OPEN | `test_eta_unknown_makes_every_planned_station_unknown_and_later_fuel_null` |
| M12 | 缺油箱時以 12 公升代替 | `test_fu5_…[None-4.0-…]` |
| M13 | FU-3 多算一段 | `test_s21_…` |
| M14 | FU-3 單位錯（÷1000） | `test_s21_…` |
| M15 | 列入途經點 | `test_s81_one_way_lists_start_planned_stations_and_end_only` |
| M16 | 列入沒有安排的站 | 同上 |
| M17 | 不核對 `refuel_checkpoint_ids` | `test_refuel_ids_must_be_fuel_stations_of_this_route[planned0]` |
| M18 | 依輸入順序而不是編號 | `test_travel_order_is_the_checkpoint_number_not_the_input_order` |
| M19 | 公升以 half to even 取位 | `test_fu7_litres_and_percent_are_rounded_half_up_on_one_decimal`（第一輪存活，補強後 KILLED） |
| M20 | 百分比由取位後的公升計算 | `test_fu3_fu4_fuel_use_equals_the_hand_computation` |
| M21 | 時間小數截到 6 位 | `test_station_window_is_compared_exactly_beyond_microseconds[…0000001…CLOSED]` |
| M22 | 以 float 計算 | `test_the_comparison_is_exact_not_in_floating_point` |
| M23 | 不核對 `eta_typ ≤ eta_safe` | `test_malformed_etas_are_errors[<lambda>-ValueError10]` |
| M24 | `reserve_pct` 含 0 與 100 | `test_fu8_and_malformed_arguments_are_errors[overrides0-ValueError]` |
| M25 | 整數欄位接受 `bool` | `test_malformed_catalogs_are_errors[<lambda>-TypeError1]` |
| M26 | 訊息回顯 `reserve_pct` | `test_errors_do_not_echo_input_values[case00]` |
| M27 | 在 `except` 內拋出（留下例外鏈） | `test_errors_do_not_echo_input_values[case10]` |
| M28 | `fuel.py` 匯入 `socket` | `test_e9_ast_fuel_imports_only_what_dd_val_2_allows` |
| M29 | CLOSED 先於低於保留 | `test_r2_below_reserve_names_the_first_checkpoint_below` |
| M30 | ETA 未知先於低於保留 | `test_r2_below_reserve_and_eta_unknown_together_is_fail` |
| M31 | 缺 Profile 先於 ETA 未知 | `test_r2_eta_unknown_and_missing_profile_together_is_eta_unknown` |
| M32 | 沒有營業時間先於缺 Profile | `test_r2_missing_profile_comes_before_hours_unknown` |
| M33 | 沒有營業時間判為 PASS | `test_s9_…[hours0]` |
| M34 | `reason` 用最後一個 | `test_r2_below_reserve_names_the_first_checkpoint_below` |
| M35 | 沒有站時仍用含站的文字 | `test_r2_fuel_ok_without_planned_stations_leaves_the_station_clause_out` |
| M36 | 不核對沒有解釋的 UNKNOWN 站 | `test_a_computation_that_does_not_hold_together_is_an_error[<lambda>-ValueError6]` |
| M37 | `rule2.py` 匯入 `sources` | `test_e9_ast_rule2_and_the_validator_package_import_only_what_dd_val_2_allows[rule2.py]` |
| M38 | `__init__.py` 直接匯入 `rule2`（不延後） | `test_e9_python_isolated_bare_import_validator_loads_no_rule_module`（`tests/test_rule3.py` 的 runtime 檢查也會失敗） |
| M39 | 兩者都缺時寫成只缺油箱 | `test_fu5_…[None-None-…]` |
| M40 | 不記錄 `hours_unknown` | `test_s9_…[hours0]` |
| M41 | 計畫加油站不比較 | `test_r2_below_reserve_names_the_first_checkpoint_below` |
| M42 | 抵達時間取前一個邊界 | `test_s81_…` |
| M43 | 起點有抵達時間 | `test_s81_…` |
| M44 | 缺油耗時保留 `reserve_l` | `test_fu5_…[12.0-None-…]` |
| M45 | ETA 未知先於 CLOSED | `test_r2_closed_and_eta_unknown_together_is_fail` |
| M46 | 接受重複的 ETA 列 | `test_malformed_etas_are_errors[<lambda>-ValueError6]` |
| M47 | 接受重複的 refuel ID | `test_refuel_ids_must_be_fuel_stations_of_this_route[planned5]` |
| M48 | 接受 `open == close` 的時段 | `test_fu8_and_malformed_arguments_are_errors[overrides26-ValueError]` |

最後一輪：**48 項全部 KILLED**，還原後 `sha256sum -c` 全部 `OK`；之後 commit，再跑 full pytest 即 E-1。

### E-7 用語

程式、例外訊息、測試與本 worklog 沒有把保守估計稱為 P90 或任何百分位數，沒有把降雨機率 ≥70% 的提醒寫成官方警特報，沒有宣稱個人配速比 Google Maps 或一般導航準，沒有把折返判斷或任何門檻寫成已驗證，沒有宣稱檔案只留在使用者的電腦上；合成資料的測試結果沒有寫成產品表現。測試以 CON-1 的禁用詞掃描器掃描四個模組與測試檔。

## 8. Concerns（都不阻擋）

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | 派工內容寫「把 VAL-2 的匯出（`rule2`，以及 `sources` 的公開名稱）加入 `validator/__init__.py` 的延後載入清單」。`sources` 的部分與 DD-VAL-2（`validator/` 不匯入 `sources`）及 VAL-1 既有的 E-9 測試（`import *` 不得載入 `moto_copilot.sources`）衝突；本實作依 Spec：`validator` 只延後匯出 `judge_rule2`，`compute_fuel_plan`、`FuelComputation` 由 `moto_copilot.sources` 匯出（D-1）。若派工的本意不同，需要改 DD-VAL-2 | Orchestrator（確認派工文字的本意）；Design Authority（只在要改 DD-VAL-2 時） |
| C-2 | R2-1 只寫了參數名稱 `checkpoint_labels`；本實作解讀為「`checkpoint_id` → TX-CPLABEL 文字」的 mapping（D-13），因為 FuelPlan 沒有檢查點的名稱。SPEC-PLN 的呼叫者需要以 `plan.checkpoint_label(name, kind, checkpoint_id)` 由路線目錄建立它 | Orchestrator（PLN 派工時告知）；Design Authority（只在要不同的形狀時） |
| C-3 | FU-7「`fuel_on_arrival_pct`＝公升 ÷ 油箱 × 100 取小數一位」沒有寫公升是否先取位；本實作用未取位的公升（D-10），與「比較一律用未取位的值」與不失精度的原則一致。兩種做法最多差 0.1 個百分點；規則 5 以 FuelPlan 的值比對，兩種都可追溯 | Design Authority（只在要改為由取位後的公升計算時） |
| C-4 | 剩餘油量可以是負數並照實輸出（D-8），例如 `reason`「抵達終點時的剩餘油量 -0.4 公升，低於安全保留油量 2.4 公升。」判定正確（FAIL）；顯示是否要改寫（例如「不足」）不屬本 Ticket。同樣地，AC(6) 的 3.96 公升顯示為「4.0 公升，低於 4.0 公升」（DF-6 的已知顯示結果，與 #30 C-4 同類） | Design Authority（文字契約，若要改善）；G-APP 知悉 |
| C-5 | `FuelComputation` 在 FU-7 列出的欄位之外，另有三個只供核對的欄位 `leg_distance_m`、`leg_fuel_l`、`unrounded_fuel_l`（D-11），使 AC(2) 的 1e-9 比對能在未取位的值上進行；規則 2 不讀它們，它們不進 Plan Schema | Design Authority（只在不要這些欄位時） |
| C-6 | UNKNOWN 的站之後，再遇到 OPEN 的站也不恢復油量（D-7）。依 FU-4「之後每個檢查點的剩餘油量都未知」與 V-8；這比物理上的「加滿之後已知」保守，結果只會是 UNKNOWN 或已有的 FAIL，不會因此 PASS | Design Authority（知悉；只在要放寬時） |
| C-7 | ETA 未知而營業時段已知時，計畫加油站的 `station_evidence_id` 仍是 `station_evidence_id`（FU-7 的條件只看營業時段是否為 `None`），狀態是 UNKNOWN（D-10） | Design Authority（只在要改為 `null` 時） |
| C-8 | AC(5) 的「CLOSED 與 ETA 未知同時」由 `compute_fuel_plan` 產生不出來，以手組的 `FuelComputation` 在 `judge_rule2` 上測試（D-16） | Reviewer 知悉 |
| C-9 | 6 位以上小數的精度測試手寫 ETA 紀錄，欄位形狀依契約 4、數值是佔位值，不宣稱滿足契約 4 的全部不變條件；AC(1) 的主要資料由 `pace.compute_eta` 產生並通過 `validate_eta_output`（D-17） | Reviewer 知悉 |
| C-10 | `compute_fuel_plan` 自己核對它用到的契約 2、4 的形狀與順序（D-2、D-4），不呼叫 `contracts.validate_route_catalog`／`validate_eta_output`（DD-VAL-2 只允許匯入 `checkpoint_arrival`）；完整的契約核對由上游（RTE、`pace`）與 SPEC-PLN 負責 | Orchestrator（PLN 派工時告知） |
| C-11 | 輸入由 SPEC-PLN 與 G-SRC 提供：`station_hours`（FU-6 的形狀，含 24 小時與跨日的時段）、`refuel_checkpoint_ids`、`eta_unknown_detail`（EV-7）、`checkpoint_labels`、`evidence_ids`。本 Ticket 沒有真實加油站資料上的證據（NOT VERIFIED，G-SRC） | Orchestrator（PLN、G-SRC 派工時告知）；acceptor（真實資料，RB-7） |

## 9. Audit status

Formal：每張 Ticket 的 independent audit 必要（Bindings 第 5 節；高風險類別 H-4，R1 依高風險 record §5 的 H-4 最低核對範圍）。**尚未進行**；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 與 mutation checks 不是 audit。

## 10. Remaining work

- Independent audit（R1）與其後的 disposition：Orchestrator。
- Ticket closure：Orchestrator 依 orch-default §7。SPEC-VAL 的 Spec Integration Audit 在 VAL-1～VAL-3 結案後。
- 沒有未完成的必要實作或驗證。沒有 push、沒有 PR（RB-1）。

## 11. Targeted correction：R1-31-01（cycle 1）

本節依 Orchestrator 的續派（同一 cycle 的 targeted correction）追加；本節之前的各節維持原文。

| 項目 | 內容 |
| --- | --- |
| 依據 | R1 record `docs/governance/records/audit/issue-31-c1-r1.md`（Codex，`Verdict: BLOCKING`，commit `f41b0b4`）第 3 節 R1-31-01 與第 7 節 C-1～C-11 的 disposition（全部判為契約內，沒有 DA routing signal） |
| Correction BASE | `f41b0b4`（續派時的 HEAD） |
| 程式與測試的 commit | `2eafb02`（`[Modify] – Make rule 2 refuse broken fuel computations instead of passing them (R1-31-01)`）。本節在另一個 record-only commit |
| 修改的檔 | `src/moto_copilot/validator/rule2.py`、`tests/test_sources_fuel_val2.py`。`sources/fuel.py` **沒有修改**：finding 在 consumer 邊界（`judge_rule2`），`compute_fuel_plan` 的合法輸出不需要改變（R1 第 3 節「影響界限」）。`plan/`、VAL-1 的模組、`rule3.py`、`validator/__init__.py`、FM-6 檔案與其他既有測試都沒有修改 |
| 契約 | 沒有修改契約，也沒有放寬 UNKNOWN 的傳播；不需要 DA |

### 11.1 Finding

R1-31-01（Medium，blocking）：`judge_rule2` 只對已列在 `below_reserve` 的 row 檢查油量是有限數；沒有任何異常清單時無條件回傳 `R2_FUEL_OK`。終點的 `fuel_on_arrival_l` 是 `None`、NaN、inf、`True`、字串或 dict，或 checkpoints 是空的、`station_status` 是未定義的字串、`kind` 是 list 時，都得到 PASS；`None` 的情形嵌進 PlanResult 後 `validate_plan_response` 也回傳 `[]`。違反 SVAL-AC3、DD-VAL-3 與 H-4 record §5。本 Executor 同意這個 finding：原本的一致性核對（第 5 節 D-15）只涵蓋清單裡的 ID，沒有涵蓋 FuelPlan 中**沒有被任何清單提到**的 row，而 PASS 正是由「沒有清單」得到的。

### 11.2 修正（`rule2.py`）

`_read` 在判定之前多做下列核對；任何一項不成立都以固定訊息拋出 `TypeError`／`ValueError`（不回顯值，在 `except` 之外拋出，沒有例外鏈），不回傳 PASS：

| # | 核對 | 依據 |
| --- | --- | --- |
| K-1 | `checkpoints` 是非空的 `list`／`tuple`；每一列是 mapping，含 `checkpoint_id`、`kind`、`arrival_typ`、`arrival_safe`、`fuel_on_arrival_pct`、`fuel_on_arrival_l`、`refuel_planned`、`station_status` | SPEC-001 4.7；R1-31-01「必要的檢查點結構是空的」 |
| K-2 | `checkpoint_id` 符合 SC-1 的樣式（`plan.schema.CHECKPOINT_ID`），同一條路線、編號遞增（旅行順序，與 V-8 相同；也排除重複） | FU-1；V-8 |
| K-3 | `kind` 是 `start`、`fuel_station`、`turnaround`、`end` 之一（`str`；`waypoint` 不列入 FuelPlan）；恰一個 `start` 在第一列、恰一個 `end` 在最後一列、最多一個 `turnaround` | FU-1；V-8；R1-31-01「無效的 kind」 |
| K-4 | `station_status`：`fuel_station` 是 OPEN、CLOSED 或 UNKNOWN，其他種類是 NOT_APPLICABLE；`refuel_planned` 是 `bool`，恰好在 `fuel_station` 為真 | FU-4、FU-7；V-8；R1-31-01「無效的 status」 |
| K-5 | 兩個抵達時間都是 `null` 或都是 SC-1 的真實時間；`start` 沒有抵達時間 | FU-2 |
| K-6 | `fuel_on_arrival_l`、`fuel_on_arrival_pct` 各是 `null` 或有限的 `int`／`float`（`bool`、字串、dict、NaN、±inf 是錯誤），兩者同時為 `null` | FU-7；R1-31-01「非有限值、bool 或非數值」 |
| K-7 | **油量的 `null` 恰好在 FU-4、FU-5 讓它未知的地方**：缺 Profile 時每一列都是 `null`；否則一列是 `null` 若且唯若它在一個 UNKNOWN 的站之後（不含該站本身）。所以「缺油量而 Profile 缺漏與 UNKNOWN 傳播都解釋不了」是錯誤，「UNKNOWN 之後仍有數值」也是錯誤。ETA 未知經由「每個計畫加油站都是 UNKNOWN」使之後的油量為 `null`（FU-2、FU-4），本身不另外解釋 `null` | FU-4、FU-5；V-8；R1-31-01「缺油量，而且無法由 Profile 缺漏、ETA 未知或 UNKNOWN 傳播解釋」 |
| K-8 | 有 Profile 時 `reserve_l` 是有限且 ＞ 0 的數（FU-8：`reserve_pct` ＞ 0、油箱 ＞ 0） | FU-7、FU-8 |
| K-9 | `below_reserve`、`closed`、`hours_unknown` 的 ID 都在 FuelPlan 中，**依旅行順序**（`reason` 用「第一個」，所以順序必須是路線的順序） | R2-1「第一個」 |

不變的部分：判定仍只依 FU-7 的未取位清單（`below_reserve` 等），不由取位後的 `fuel_on_arrival_l` 重算是否低於保留油量（`test_rule2_reads_the_lists_not_the_rounded_numbers` 照舊）；原有的清單核對（D-15）保留。K-1～K-9 都不要求 ETA 未知時抵達時間為 `null`，所以 AC(5) 手組的「CLOSED＋ETA 未知」照舊判為 `R2_STATION_CLOSED`（C-8；`test_r2_closed_and_eta_unknown_together_is_fail` 與新的 `test_r1_31_01_unknown_propagation_and_eta_unknown_are_still_accepted`）。`compute_fuel_plan` 的每一個合法輸出都通過 K-1～K-9：測試中所有 `fuel()` 的結果都經 `judge_rule2`（ok、UNKNOWN 傳播、缺 Profile、ETA 未知、負油量、起點的站）。

### 11.3 Evidence

- **Reviewer 的重現程式**（R1 record 第 3 節）在 `2eafb02` 上執行：`ValueError computation plan fuel values must be null exactly where a missing profile value or an earlier UNKNOWN station makes them unknown`，`__cause__`、`__context__` 都是 `None`。
- **新測試**（`tests/test_sources_fuel_val2.py`，新增 55 個，合計 282 個）：

| 測試 | 內容 |
| --- | --- |
| `test_r1_31_01_a_broken_end_fuel_value_is_an_error_not_pass`（6 例） | Reviewer 的六個終點值：`None`、NaN、inf、`True`、字串、dict；都是錯誤，沒有例外鏈 |
| `test_r1_31_01_reproduction_a_null_end_with_null_percent_is_an_error` | Reviewer 的重現：終點兩個油量都是 `null`；先確認 `validate_plan_response` 接受它（Schema 抓不到），再確認規則 2 拒絕 |
| `test_r1_31_01_the_reviewers_further_cases_are_errors`（3 例） | 清空 checkpoints、未定義的 `station_status`、`kind` 是 list |
| `test_r1_31_01_every_field_rule_2_relies_on_is_checked`（26 例） | K-1～K-6 的每一項：站的狀態是 NOT_APPLICABLE、起點有狀態、狀態是 `None`、列出途經點、`kind` 是 `None`、`refuel_planned` 錯或不是 `bool`、起點有抵達時間、只有一個抵達時間、不存在的日期、非字串的時間、公升有值而百分比是 `null`、百分比是 NaN 或 `bool`、起點或站的油量 `null`、−inf、順序顛倒、重複的列、沒有起點、沒有終點、兩個終點、其他路線的 ID、不合格的 ID、缺 `refuel_planned` 鍵、列不是 mapping |
| `test_r1_31_01_an_unknown_station_nothing_explains_is_an_error_even_with_null_fuel_after_it` | UNKNOWN 的站之後油量正確為 `null`，但 `hours_unknown` 與 `eta_unknown` 都沒有解釋它 → 錯誤；補上 `hours_unknown` 就是 `R2_STATION_HOURS_UNKNOWN` |
| `test_r1_31_01_start_first_and_end_last`（2 例） | 起點不在第一列、終點不在最後一列 |
| `test_r1_31_01_a_row_of_another_kind_with_valid_fields_is_an_error`（2 例） | 其他欄位都合格的 `waypoint`、`depot` 列 |
| `test_r1_31_01_a_fuel_value_after_an_unknown_station_is_an_error` | K-7：UNKNOWN 之後仍有數值 |
| `test_r1_31_01_a_fuel_value_with_a_missing_profile_value_is_an_error` | K-7：缺 Profile 而有數值 |
| `test_r1_31_01_a_reserve_that_is_not_positive_is_an_error`（3 例） | K-8：0、0.0、−2.4 |
| `test_r1_31_01_lists_out_of_travel_order_are_an_error` | K-9：`below_reserve`、`closed` 反序 |
| `test_r1_31_01_unknown_propagation_and_eta_unknown_are_still_accepted` | 修正沒有過嚴：沒有營業時間、兩個 Profile 值都缺、ETA 未知都仍是 UNKNOWN；手組的 CLOSED＋ETA 未知仍是 `R2_STATION_CLOSED`（C-8） |
| `test_errors_do_not_echo_input_values`（新增 7 例，合計 35 例） | 新核對的錯誤以 sentinel（狀態、種類、油量、極大的油量、ID、不存在的日期、負的保留油量）觸發，訊息與 `args` 不含它們，沒有例外鏈 |

- **新測試能抓到原本的缺陷**：把 `rule2.py` 暫時換回 `7eaa55c` 的版本執行 `-k "r1_31_01 or errors_do_not_echo"`：47 個失敗（含 reviewer 的六例、三個補充情況與 7 個新的 sentinel 例），之後以位元組比對還原（`cmp` 相同）。當時兩個新測試（重複的列、列不是 mapping）在舊版本也已是錯誤，所以通過。這一次的檢查在新增 `waypoint`／`depot`、未解釋的 UNKNOWN、起點與終點位置的測試之前執行。
- **相關測試**：`tests/test_sources_fuel_val2.py tests/test_rule3.py tests/test_validator_val1.py` 全部通過；`tests/test_rule3.py` 未修改。
- **範圍**：

```text
$ git diff --stat f41b0b4..2eafb02
 src/moto_copilot/validator/rule2.py | 129 +++++++++++++++++++------
 tests/test_sources_fuel_val2.py     | 181 ++++++++++++++++++++++++++++++++++++
 2 files changed, 282 insertions(+), 28 deletions(-)
```

`git diff --name-only f41b0b4..2eafb02 -- src/moto_copilot/plan src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/sources src/moto_copilot/validator/rule3.py src/moto_copilot/validator/results.py src/moto_copilot/validator/rules.py src/moto_copilot/validator/status.py src/moto_copilot/validator/__init__.py experiments tests/test_rule3.py tests/test_validator_val1.py tests/test_plan_con1.py tests/test_plan_con2.py tests/test_eta.py tests/conftest.py`：空（FM-6 不受影響）。staged 清單在 commit 前核對過，只有兩個檔；沒有 `.env`、GPX、`data/`、run record 或 `docs/review/ui-delta-review-20261120.zip`。兩個檔 `git ls-files --eol` 都是 `i/lf w/lf`。

### 11.4 Mutation checks（暫時性；self-verification，不是 audit）

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate_val2_r1.py`（原有 M1～M48 加上 M49～M64）執行，做法同第 7 節；結束後 `sha256sum -c` 確認三個模組與測試檔都與 mutation 前相同（全部 `OK`）。

第一輪 64 項中 **M36 與 M61 存活**：
- M36（不核對沒有解釋的 UNKNOWN 站）：原本抓到它的手組案例（UNKNOWN 的站之後終點仍有油量）現在先被 K-7 擋下，所以 M36 的核對沒有被單獨證明；它仍是必要的（UNKNOWN 之後油量正確為 `null` 而沒有解釋時，少了它會得到 PASS）。補強：`test_r1_31_01_an_unknown_station_nothing_explains_is_an_error_even_with_null_fuel_after_it`。
- M61（不核對起點在第一列、終點在最後一列）：個數的核對仍在。補強：`test_r1_31_01_start_first_and_end_last`。另以 `test_r1_31_01_a_row_of_another_kind_with_valid_fields_is_an_error` 單獨證明 K-3 的種類核對（M54）。

補強後在最終的測試檔上重跑全部 64 項：**64 項全部 KILLED**（原有 M1～M48 仍全部被抓到；抓到 M36、M61 的是上列的新測試）。新增的 16 項：

| # | Mutation | 抓到的測試（第一個失敗） |
| --- | --- | --- |
| M49 | 不核對油量的 `null` 位置（K-7） | `test_r1_31_01_reproduction_a_null_end_with_null_percent_is_an_error` |
| M50 | K-7 不跟隨 UNKNOWN 的傳播 | `test_s9_no_hours_is_unknown_and_every_later_fuel_value_is_null[hours0]`（合法輸出被拒絕） |
| M51 | 不核對油量是有限數（K-6） | `test_r1_31_01_a_broken_end_fuel_value_is_an_error_not_pass[nan]` |
| M52 | `bool` 算作數 | `test_a_computation_that_does_not_hold_together_is_an_error[<lambda>-ValueError13]` |
| M53 | 接受空的 checkpoints | `test_r1_31_01_the_reviewers_further_cases_are_errors[empty]` |
| M54 | 不核對 `kind` | `test_r1_31_01_a_row_of_another_kind_with_valid_fields_is_an_error[waypoint]` |
| M55 | 不核對 `station_status` | `test_r1_31_01_the_reviewers_further_cases_are_errors[status]` |
| M56 | 不核對 `refuel_planned` | `test_r1_31_01_every_field_rule_2_relies_on_is_checked[<lambda>-ValueError5]` |
| M57 | 不核對抵達時間 | `test_r1_31_01_every_field_rule_2_relies_on_is_checked[<lambda>-ValueError8]` |
| M58 | 起點可以有抵達時間 | `test_r1_31_01_every_field_rule_2_relies_on_is_checked[<lambda>-ValueError7]` |
| M59 | 公升與百分比不必同時為 `null` | `test_r1_31_01_every_field_rule_2_relies_on_is_checked[<lambda>-ValueError11]` |
| M60 | 不核對旅行順序與同一路線 | `test_r1_31_01_every_field_rule_2_relies_on_is_checked[<lambda>-ValueError22]` |
| M61 | 不核對起點在第一列、終點在最後一列 | `test_r1_31_01_start_first_and_end_last[start-not-first]`（第一輪存活，補強後 KILLED） |
| M62 | 保留油量不必 ＞ 0 | `test_r1_31_01_a_reserve_that_is_not_positive_is_an_error[0]` |
| M63 | 接受不依旅行順序的清單 | `test_r1_31_01_lists_out_of_travel_order_are_an_error` |
| M64 | 不要求 `refuel_planned` 鍵 | `test_r1_31_01_every_field_rule_2_relies_on_is_checked[<lambda>-TypeError0]` |

原有 48 項的抓到者與第 7 節相同，只有 M36 改由新測試抓到（見上）。完整輸出在 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate_val2_r1_out.txt`。

### 11.5 E-1 pytest（subject `2eafb02`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

`.venv/Scripts/python.exe -m pytest -q` 的完整輸出（在 mutation 的最後一輪與還原核對、以及 commit 之後執行，exit code 0；沒有新增 xfail／skip）：

```text
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 99%]
..........................................................               [100%]
6466 passed in 267.55s (0:04:27)
```

本 Ticket 的測試檔單獨執行：`282 passed`；與 `tests/test_rule3.py` 一起：`375 passed`。

### 11.6 H-4 self-verification（修正部分；不是 audit）

- 缺漏與畸形的油量、空的結構、無效的種類與狀態，現在都是明確的錯誤，不是 PASS（K-1～K-9、M49～M64）。沒有任何新的路徑把缺漏判為 PASS；修正只增加拒絕，不改變任何合格 computation 的結果（合格輸出的全部 AC 測試照舊通過）。
- UNKNOWN 的傳播沒有放寬：K-7 要求的 `null` 位置與 FU-4、FU-5、V-8 相同；ETA 未知仍是 `R2_ETA_UNKNOWN`；手組的 CLOSED＋ETA 未知仍是 FAIL（C-8）。
- 判定仍只依未取位的清單（第 11.2 節）。
- H-1～H-3：仍不涉及（修正沒有憑證、外部端點、位置資料或新的固定文字）。

### 11.7 Binding

Executor 與第 2 節相同（agentId `a14bc7ccee1ed25bd`，同一個 subagent 由 Orchestrator 續派）。撰寫本節時的自我觀測：assistant 訊息 (`claude-opus-5-5`, `high`) 153 則，集合有 1 個元素（含第 2 節之前的 116 則）。**這是自我觀測，不是派工者的核對。** 沒有使用 bounded assignment，沒有派工 subagent。

### 11.8 Concerns（新增；都不阻擋）

| # | Concern | Owner |
| --- | --- | --- |
| C-12 | 規則 2 現在要求 FuelPlan 的形狀與 `compute_fuel_plan` 的輸出一致（K-1～K-9）。之後若有其他程式組成或修改 `FuelComputation`（例如 SPEC-PLN 在重新規劃時），必須由 `compute_fuel_plan` 重新計算，不能手動改 `plan` 的數值；否則會得到錯誤而不是結果。這是 fail closed 的預期行為 | Orchestrator（PLN 派工時告知） |
| C-13 | K-7 不接受「ETA 未知但沒有 UNKNOWN 的站」而油量為 `null` 的 computation（`compute_fuel_plan` 產生不出來：沒有計畫加油站時 ETA 未知不影響油量）。若 DA 認為 ETA 未知本身也可以解釋油量的 `null`，需要放寬 K-7；本修正依 FU-4 的字面不放寬 | Design Authority（只在要放寬時） |
| C-14 | `judge_rule2` 仍不核對 FuelPlan 的數值彼此一致（例如 `below_reserve` 是空的而某一列取位後的油量明顯低於保留油量）：依 finding 的要求，判定只依未取位的清單，不從取位後的數值重算。這類矛盾只能來自手改的 computation（見 C-12） | Reviewer 知悉 |

第 8 節的 C-1～C-11 依 R1 第 7 節全部判為契約內；本修正沒有改變它們。

### 11.9 Remaining work

- R2 scoped closure review：Orchestrator 依 Bindings 第 3.7 節派工（同一 cycle）。
- Ticket closure：Orchestrator 依 orch-default §7。沒有 push、沒有 PR（RB-1）。

## 12. R2 closure review 與結案

本節依 dispatcher（Orchestrator）記錄的 audit evidence 轉錄（run record `run-20261120-oc1-run4.md` 的事件 24、25、26）；Executor 另以 `sha256sum` 與 `git log` 核對了 R1、R2 record 的雜湊與 commit。本節之前的各節維持原文；與上文不同的地方以本節為準。

| 項目 | 內容 |
| --- | --- |
| R1 | Codex `gpt-6.1-sol`／`high`，worktree `cx31r1`（detached `5783d22`，BASE `d33a97b`），thread `01a1f9f1-d1f9-78c0-a176-c60f7d92de7e`，`turn_context` 相符（事件 24）。Record `docs/governance/records/audit/issue-31-c1-r1.md`（commit `f41b0b4`，SHA-256 `28ad159da2744e64b91538bcc82378f76a34efbcf319dff40fdcba556daf9f8c`，本 Executor 重算相同）。Verdict：**BLOCKING**——R1-31-01（Medium）；沒有 non-blocking finding；C-1～C-11 判為契約內，沒有 routing signal |
| Correction | `2eafb02`（`validator/rule2.py`、`tests/test_sources_fuel_val2.py`）；worklog 第 11 節在 `f7c46e0`（事件 25） |
| R2 | Codex `gpt-6.1-sol`／`high`，worktree `cx31r2`（detached `f7c46e0`，BASE `f41b0b4`），thread `01a1fa0a-1477-75f1-816d-cdaa361dc7dc`，`turn_context` 相符（事件 26）。Record `docs/governance/records/audit/issue-31-c1-r2.md`（commit `aac24db`，SHA-256 `12c94b60bc471aba40e6cee927e028019ef212e8673ce1a7e86a68adce47ce04`，本 Executor 重算相同）。Verdict：**PASS**——R1-31-01 RESOLVED；沒有新的 blocking finding；新增 R2-31-01（Low，non-blocking）；C-12～C-14 判為契約內，沒有 DA routing signal |
| Executor binding | Dispatcher 核對本 Executor（agentId `a14bc7ccee1ed25bd`）的全程：(`claude-opus-5-5`, `high`) 159 則，集合只有 1 個元素，**符合**（事件 26）。第 2 節的 116 則與第 11.7 節的 153 則是撰寫當時的自我觀測。Executor 是 Claude、Reviewer 是 Codex，但本專案不宣告 diversity 關係（Bindings 第 5 節），不主張 model diversity |

### 12.1 R1-31-01 的 closure

**RESOLVED**（R2 §2）。R2 重做 R1 的最小重現（現在拋出固定的 `ValueError`）、R1 的六個終點值與三個補充情況，另以 56 個自訂的 malformed probe 核對：全部是 `TypeError`／`ValueError`，沒有 PASS、沒有回顯、沒有例外鏈；8 個合法的有限 float（0.0、−0.0、3.25、−0.25）照舊接受。`judge_rule2` 的判定主體的 AST 與 BASE 相同，仍只依未取位的清單；AC(5) 手組的「CLOSED＋ETA 未知」測試未改並通過（C-8）。R2 以 1,584 組合成的 producer 輸出比較新舊 `rule2.py`，完整 RuleResult 全部相同。

### 12.2 R2-31-01（Low，non-blocking）的 tracked disposition

| 項目 | 內容 |
| --- | --- |
| Finding | 正的 subnormal 保留油量（例如 `reserve_pct = 5e-324` 或 `1e-323`，tank 20）在 `sources/fuel.py` 以精確值算出 `reserve_l > 0`，匯出成 `float` 時 underflow 成 `0.0`；第 11 節新增的 K-8（`reserve_l` 必須 ＞ 0）把這個未經修改的 producer 輸出以固定訊息拒絕。舊版對同樣四個案例分別回傳 `R2_FUEL_OK`、`R2_ETA_UNKNOWN`、`R2_STATION_HOURS_UNKNOWN`、`R2_STATION_CLOSED`。這是明確的錯誤，不會把缺漏判為 PASS，也沒有恢復預設滿油 |
| Disposition | **Tracked follow-up，不阻擋本 cycle 的 closure，不延長 cycle；本次不修正。** Owner：**Orchestrator**（保存並 route）；修正需要另行授權，獲授權後由 Executor 處理。R2 record 不新建 Ticket、不授權額外範圍 |
| Required fix 要點（R2 §3） | consumer 的 reserve 一致性檢查必須能區分「原本合法的正數相乘後的 float underflow」與手改的不合格 0／負數 reserve，對 malformed computation 仍以固定訊息拒絕；新增未修改的 producer 輸出的 regression case。不得從取位後的油量重算 `below_reserve`；不得未經授權修改 `sources/fuel.py`、`plan/` 或契約；若要收窄數值的 operating domain（例如增訂輸入下限），必須先由 DA 明定，不由 Executor 自行增加限制 |

### 12.3 更正：第 11.2 節對 K-1～K-9 的主張

第 11.2 節寫「`compute_fuel_plan` 的每一個合法輸出都通過 K-1～K-9」。**這不是已證明的事實**：R2-31-01 是反例（subnormal 保留油量的合法輸出被 K-8 拒絕）。可以成立的說法只有：本 Ticket 測試中由 `compute_fuel_plan` 產生並經 `judge_rule2` 判定的輸出，以及 R2 的 1,584 組 producer matrix，都通過 K-1～K-9，而且判定與修正前相同；數值極端的邊界（至少 subnormal 的保留油量）不在此列。第 11.8 節 C-12 的「必須由 `compute_fuel_plan` 重新計算」仍成立，但不得引用為「producer 的輸出一定被接受」。第 11.6 節「修正只增加拒絕，不改變任何合格 computation 的結果」同樣限於上述範圍：R2-31-01 的輸入由「有結果」變成「錯誤」。

### 12.4 Concerns 的 disposition

| 項目 | Disposition（依據） | Owner |
| --- | --- | --- |
| C-1（`sources` 的匯出不進 `validator`） | 契約內：DD-VAL-2 優先於派工文字；`judge_rule2` 在延後載入清單、`compute_fuel_plan`、`FuelComputation` 由 `sources` 匯出正確（R1 §7）。沒有待裁決的問題 | Orchestrator（之後的派工引用這個分工）；DA 只在要改 DD-VAL-2 時 |
| C-2（`checkpoint_labels` 的形狀） | 契約內（R1 §7） | Orchestrator（PLN 派工時傳遞）；PLN 的 Executor 以 `plan.checkpoint_label` 建立 |
| C-3（百分比由未取位的公升計算） | 契約內（R1 §7）；第 8 節「最多差 0.1 個百分點」的敘述不作 evidence | DA 只在要改時 |
| C-4（負油量與 3.96 顯示為 4.0） | 契約內的已知顯示結果（R1 §7） | DA（文字契約，若要改善）；G-APP、G-DOC 知悉 |
| C-5（三個只供核對的欄位） | 契約內 HOW（R1 §7）；之後的呼叫者不得把它們當作 Plan Schema | Orchestrator（PLN 派工時傳遞） |
| C-6（UNKNOWN 之後的 OPEN 不恢復油量） | 契約內，必須維持（FU-4、V-8；R1 §7） | — |
| C-7（ETA 未知仍寫出 `station_evidence_id`） | 契約內（R1 §7） | — |
| C-8（手組的 CLOSED＋ETA 未知） | 契約內（R1 §7）；修正後仍保留並通過（R2 §2） | — |
| C-9（手寫的高精度 ETA fixture） | 契約內（R1 §7） | — |
| C-10（工具只核對自己用到的契約 2、4 欄位） | 契約內（R1 §7）；完整的契約核對留在上游 | Orchestrator（PLN 派工時傳遞） |
| C-11（輸入由 SPEC-PLN、G-SRC 提供；真實資料 NOT VERIFIED） | 契約內的已知邊界（R1 §7） | Orchestrator（PLN、G-SRC 派工時傳遞）；acceptor（真實資料，RB-7） |
| C-12（FuelComputation 必須由 producer 重算，不得手改） | 契約內的介面分工（R2 §4）；措辭依第 12.3 節更正 | Orchestrator（PLN 派工時傳遞） |
| C-13（ETA 未知本身不解釋油量的 `null`） | 契約內，沒有 DA routing signal（R2 §4）；只有日後要求 ETA 未知直接使油量為 `null` 時才是新的 DA 問題 | DA 只在要改時 |
| C-14（不由取位後的數值重算 `below_reserve`） | 契約內，沒有 DA routing signal（R2 §4；FU-7、R1 的 required fix） | — |

### 12.5 NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-31-01（R1） | R1 dispatch 的 binding 與 #31 Executor 的全程 binding 在受審 snapshot 尚無事件 | dispatcher／Orchestrator：**已補齊**（事件 24：Codex `turn_context` 相符、record SHA-256 原樣複製後相同；Executor 的全程核對見事件 26） |
| NV-31-02（R1） | 真實加油站資料的欄位、營業時間的解析、私有騎乘資料上的油量／ETA、實際產品效果 NOT VERIFIED | acceptor（私有資料與實際執行的授權）；資料介面屬 DA 的 G-SRC。仍未授權，也不是本合成資料 Ticket 的必要輸入；維持 NOT VERIFIED |
| NV-31-03（R1） | Executor 的 48 項 mutation 沒有由 Reviewer 重做 | Executor：self-verification 的原始 evidence（第 7 節；腳本在 Executor 的 scratchpad），不是新增的 gate |
| NV-31-04（R1） | 真實 API、Planner 的 LLM、E1 Lite／E2 的正式執行、端到端產品、Spec Integration Audit NOT RUN | acceptor／DA 依既有 boundary；SIA 由 Orchestrator 在 SPEC-VAL 全部 Tickets 結案後另派。維持 NOT RUN |
| NV-R2-31-01（R2） | R2 的 binding 與 dispatch event、correction 後 Executor 的全程 binding 在受審 snapshot 尚無事件 | dispatcher／Orchestrator：**已補齊**（事件 26：Codex `turn_context` 相符、record SHA-256 原樣複製後相同；Executor 159 則符合） |
| NV-R2-31-02（R2） | 真實騎乘／加油站資料的效果、實際 Profile 的分布、正式 API 整合 NOT VERIFIED | acceptor（明確的資料路徑、執行與支出授權）；之後的規格屬 DA／G-SRC。維持 NOT VERIFIED |
| NV-R2-31-03（R2） | Executor 的 mutation 重做、真實 LLM、E1 Lite／E2 正式執行、Spec Integration Audit、phase acceptance NOT RUN | mutation：Executor 的 self-verification（第 11.4 節的 64 項），不是 gate；其他依 acceptor boundary 與之後的既定派工（SIA、phase acceptance：Orchestrator／DA）。維持 NOT RUN |

### 12.6 交給之後 Ticket 的 tracked items

| ID | 對象 | 要求（摘要） |
| --- | --- | --- |
| C-2 | PLN | `judge_rule2` 的 `checkpoint_labels` 是 `checkpoint_id` → TX-CPLABEL 文字的 mapping，以 `plan.checkpoint_label(name, kind, checkpoint_id)` 由路線目錄建立，必須含 `reason` 會指名的檢查點 |
| C-10 | PLN | `compute_fuel_plan` 只核對自己用到的契約 2、4 欄位；路線目錄與 ETA 的完整核對由上游（RTE、`pace`）與 PLN 負責 |
| C-12 | PLN | 傳給 `judge_rule2` 的 `FuelComputation` 由 `compute_fuel_plan` 產生；重新規劃時重新計算，不手改 `plan` 的數值或清單（措辭見第 12.3 節的更正） |
| C-11 | G-SRC／acceptor | `station_hours` 依 FU-6 的形狀（含 24 小時與跨日的時段）由 G-SRC 提供；真實加油站資料上的效果需要 acceptor 的授權（RB-7） |
| R2-31-01 | Orchestrator | subnormal 保留油量的 underflow 回歸；修正需要另行授權，要點見第 12.2 節 |

### 12.7 結案

- Issue #31（VAL-2）完成：R1 的 blocking finding R1-31-01 經 targeted correction 後由 R2 判定 RESOLVED，沒有未解的 blocking finding；R2-31-01 是 tracked follow-up（owner Orchestrator），不阻擋 closure。Ticket closure 的判定由 Orchestrator 依 orch-default §7 進行。
- 最終 audit subject：`f7c46e0`（實作 `7eaa55c`、correction `2eafb02`）；之後只有 record-only 的變更（`6ff9b9d` run record、`aac24db` R2 record，以及本節）。本節寫入前的 HEAD 是 `aac24db`；本節在另一個 record-only commit。
- 沒有 push。
