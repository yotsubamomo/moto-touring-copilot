# Audit record — Issue #35（SPEC-PLN PLN-3）R1，cycle 1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-PLN v1（`docs/governance/records/decisions/derivation-spec-pln.md` §3、§4.1、§4.5、§4.6、§4.10、§6.0、§6.3、§7、§8、§13 CL-PLN-2／10／11／14）→ GitHub Issue #35（內文 SHA-256 `b219697a8bd0943a923ea94d94a160fdada412ad7a396cb36b0694d069e156e5`）；另加 Issue 之外的 follow-up 要求（run record 事件 48、71，TI-CON-PLN-R29）：R-29-PLN3-1、R-30-PLN3-1、#30 C-6／C-7、#31 C-2／C-10／C-12、TI-VAL-RSV-1、R-34-PLN-1（CL-PLN-10／11）、NC-34-3 |
| 受審 subject | branch `oc1-run4-pln`；detached HEAD **`005c141e9a53becd68dbc6190574ba873d6ae19c`**（worktree `C:/Users/yotsu/AppData/Local/Temp/cl35r1`，`core.autocrlf=false`）；BASE **`817cea1`**。實作 commit `286f084`（新增 `src/moto_copilot/planner/evaluate.py`、`tests/test_planner_pln3.py`）；`005c141` 只加 worklog |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**。**不是** Spec Integration Audit |
| 角色 | `primary_reviewer`（`gov-primary-reviewer`，Claude path；R-PR substitution，run record 事件 73、74） |
| 高風險類別 | H-4、H-2（`decision-20261117-high-risk-categories.md` §5 的最低核對範圍，見第 4 節） |
| 日期 | 2026-11-21 |

## Assurance

**(a) Context independence（治理 §2.3 四項 properties）**

1. **Independent context**：本 review 由 Orchestrator 以 `gov-primary-reviewer` 派工，fresh context（run record 事件 74；原定的 Codex dispatch 在事件 72 因 usage limit 中止，事件 73 改為 R-PR substitution）。沒有繼承 Executor（agentId `a3aee9e0bd5f327c3`）的對話或推理；worklog `issue-35.md` 只當作待驗證的主張。
2. **Verifiable binding**：宣告的 mapping 是 Opus 5.5／`high`（事件 73）。Binding 的證據由派工者事後依 Bindings §3.6 從本 review 的 transcript 核對並記入 run record；本 record 不自述 binding。
3. **Autonomous access**：在 dedicated worktree 中自行讀取原始碼、`git diff 817cea1..005c141`、`git log`、契約與 decision records，自己執行 pytest 與自寫的合成 probes（第 3 節）。沒有使用 Executor 挑選的摘要代替原始材料。
4. **Self-written record**：本 record 由本 reviewer 以 Write 工具直接寫入主 checkout 的 audit 路徑；沒有 stage 或 commit。

**(b) Model diversity**：無 model diversity（Executor 與 Primary 同為 `claude-opus-5-5`）。Executor 的 model 依 run record 事件 71（觀測 (`claude-opus-5-5`, `high`) 183 則，符合）；Bindings m3 §5 沒有宣告 diversity 關係。

## 1. 範圍

- `git diff --name-status 817cea1..005c141`：只有 `A docs/governance/records/worklog/issue-35.md`、`A src/moto_copilot/planner/evaluate.py`、`A tests/test_planner_pln3.py`。沒有 M／D／R（`--diff-filter=MDR` 計數 0）。`0d0d427..817cea1` 只改 run record（Orchestrator 的 record-only commit）。
- 逐行讀過 `evaluate.py`（786 行）與 `test_planner_pln3.py`（1329 行）；另讀了它們依賴的 `planner/types.py`（PD-INJ、TL-1～TL-4、`Rule3Context`）、`planner/breaks.py`（`RESTABLE_KINDS`）、`routes/rebuild.py`（`check_category_scheme`）、`routes/coverage.py`、`pace/table.py`（`compute_eta`）、`validator/rules.py`（`judge_rule1`）、`plan/texts.py`（TX-STEP、TX-EVAL-FAIL）、`plan/schema.py`（SC-1、列舉）、SPEC-VAL FU-7、SPEC-001 4.7。
- 不在本 audit：PLN-4、PLN-6 的接線（尚未實作）；規則 3 的實際判定（W-VAL-R3 BLOCKED）。

## 2. 契約鏈的核對

- Issue #35 內文：pack 中 BEGIN／END 之間的文字（去掉最後的換行）重算 SHA-256 為 `b219697a…e156e5`，等於 run record §4 第 58 行的值。內文的 §6.0、§6.3 與 `git show 284e33b:docs/governance/records/decisions/derivation-spec-pln.md` 的同名節逐行相同（`diff` 無差異；§6.0 比對時去掉空行）。沒有呼叫 GitHub。
- Follow-up 的原文：R-29-PLN3-1（`decision-20261120-issue29-qda.md` 第 82 行）、R-30-PLN3-1（`decision-20261121-issue30-qda.md` 第 38 行）、#30 C-6（同檔第 46 行）、#30 C-7 與 #31 C-2／C-10／C-12（run record 第 233、249 行）、TI-VAL-RSV-1（`decision-20261121-spec-val-phase-acceptance.md` 第 98～101 行）、CL-PLN-10／11（`derivation-spec-pln.md` §13）、NC-34-3（run record 第 297 行）都從檔案讀過。

## 3. 執行的檢查與結果

| # | 指令／方法 | 結果 |
| --- | --- | --- |
| K-1 | `.venv/Scripts/python.exe -m pytest -q -rxX -p no:cacheprovider`（`PYTEST_DEBUG_TEMPROOT=.venv/tmp`，worktree 內） | **`9325 passed in 158.50s`**，exit 0；輸出沒有 xfail／xpass／skipped／warning（`grep -ciE` 計數 0）。等於 worklog 第 10 節的數字 |
| K-2 | `pytest -q -rxX tests/test_planner_pln3.py tests/test_planner_pln1.py tests/test_planner_pln2.py` | `922 passed`（PLN-1、PLN-2 的既有 E-9 測試未修改且通過） |
| K-3 | `grep -rnE 'xfail\|mark\.skip\|pytest\.skip\|skipif\|importorskip' tests/` | 0 筆 |
| K-4 | `git diff --name-only 817cea1..005c141 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments` | 空（FM-6 與 `experiments/` 都沒有變更） |
| K-5 | FM-6 的 16 個檔：`git show HEAD:<path> \| tr -d '\r' \| sha256sum`，與 `decision-20261120-e1-freeze-preparation.md` §1.2 的參考值比對 | 16 個前綴全部相同；`git ls-files` 在 `ingest/`、`pace/`、`experiments/e1_lite/` 下的 `.py` 是 12 個（＋`contracts/` 4 個＝16），沒有新增 `.py`；分析計畫檔沒有出現在 diff |
| K-6 | `git diff --name-only 817cea1..005c141 --` `plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`app/`、`planner/__init__.py`、`guard.py`、`form.py`、`types.py`、`profile.py`、`understand.py`、`breaks.py`、`DESIGN.md`、`README.md`、`docs/spec`、`docs/ui`、`prototype`、`pyproject.toml`、`.streamlit`、`tests/conftest.py` | 0 筆 |
| K-7 | `git ls-files -- '.env' '*.gpx' '*.fit' 'data/raw/*' 'data/private/*' 'data/bmw/*' '*.key' \| wc -l`；`git ls-files -- 'data/*' '*.gpx' '.env' \| wc -l` | 都是 0（只取計數） |
| K-8 | diff 中搜尋類似台灣範圍的高精度小數、金鑰樣式、`data/`、`.env`、`open(`、`environ` | 唯一的座標樣字串是 `SECRET = "SECRET-RULE3-24.1234, 120.5678 /home/rider/ride.gpx"`，它是 GD-3 公開範例（`derivation-spec-pln.md` 第 87 行，PLN-1 測試已使用）作為洩漏哨兵；其他命中都在 worklog 的禁令敘述或 docstring。沒有金鑰樣式 |
| K-9 | `git ls-files --eol` 三個新檔 | 都是 `i/lf w/lf` |
| K-10 | 子行程 `python -I -c "import sys; sys.path.insert(0,'.'); import moto_copilot.planner.evaluate; …"`（cwd `src`） | 載入 `routes`、`routing`（含 `routing.valhalla`，它只匯入 `copy`、`json`、`math`、`re`、`dataclasses`、`datetime` 與 `.snapshot`）、`ingest`、`pace`、`validator`；**沒有** `socket`、`ssl`、`http`、`http.client`、`urllib.request`、`moto_copilot.routing.http_transport`、`moto_copilot.planner.llm`、`anthropic`（`urllib` 套件本身有載入，沒有 `urllib.request`） |
| K-11 | Commit 訊息（`git log -2 --format=%B`） | 符合 `[Modify] – …` 格式，沒有 Claude 標記 |
| K-12 | 自寫的合成 probes `.venv/tmp/probe35.py`、`probe35b.py`（socket 的 `connect`／`create_connection` 換成拋例外；目標路線 GPX 以公式產生在南大西洋公海 −40.537913、−30.261847 附近，加油站座標也在那裡；不讀任何檔案） | 見第 4 節 |

## 4. 高風險類別的核對（`decision-20261117-high-risk-categories.md` §5）

### 4.1 H-4（配速與 ETA 的缺漏、RI 守門、候選評估、評估失敗不宣稱最晚出發）

| 項目 | 證據（程式＋測試＋本 reviewer 的 probe） | 結論 |
| --- | --- | --- |
| RI 守門在每一次 ETA 之前、同一份紀錄 | `evaluate.py:390-403`（`_eta`：`prepared.catalog()` → `check_category_scheme(catalog, header)` → 同一個 `catalog.route` 等交給 `compute_eta` → `validate_eta_output`）；`guarded_eta`（`:422-446`）走同一段；模組中沒有其他 `compute_eta` 呼叫。測試 `test_ac2_the_guard_runs_before_every_eta_on_the_same_records`（`["check","eta"]×44`、`checked is used`、44 個不同的 route 物件） | 成立 |
| 守門拒絕 → 評估失敗、沒有候選、沒有 ETA | `test_ac2_a_catalog_with_another_category_scheme_…`（RI-1 與 RI-3 兩例；`spy["order"] == ["check"]`、`etas == []`、規則 3 沒被呼叫）；probe P1b：`check_category_scheme` 拋出含座標的例外 → `failure` 是 TX-STEP-ETA（06:00），0 個候選，`recommended` None | 成立 |
| 配速表不合契約 3（缺 `margin_coeff`、負速度、NaN、少一個類別、`min_segments` 是字串） | probe P2：五例都是第一個候選的 ETA 步驟失敗，0 個候選，`recommended` None，無洩漏；`category_scheme` 不是字串 → `PreparationFailed`；`trip_ids` 是 None → EV-4 失敗（涵蓋比例的 TX-STEP），之後每一輪 0 個候選 | 成立（C-7 的行為，見第 6 節） |
| ETA 未知 → UNKNOWN，不補值 | `test_ev7_an_unknown_eta_…`；probe（`build_pace_table(min_segments=10)`）：規則 1、2 是 UNKNOWN（`R1_ETA_UNKNOWN`、`R2_ETA_UNKNOWN`），`eta_safe_end` 與 `time_margin_s` 是 null，全部 CONDITIONAL，沒有 FEASIBLE | 成立 |
| 其他缺漏：暮光終未知、沒有路況來源、Profile 缺油箱容量 | `test_ac5_evidence_…`（`R1_DUSK_UNAVAILABLE`）、`test_ac5_rules_…`（`R4_NO_SOURCE`，CONDITIONAL）；probe P3：暮光 `SOURCE_ERROR`＋無路況 → 規則 1、4 UNKNOWN、CONDITIONAL；`tank_capacity_l=None` → 規則 2 UNKNOWN、CONDITIONAL（PLN-3 的測試沒有這一例，見 N-35-01） | 成立 |
| 不預設滿油 | `evaluate.py:731-732`；`test_the_other_inputs_…[start_fuel_pct-None/nan/101/True]`；probe P1e：字串值 → 固定訊息的 ValueError | 成立 |
| 所有候選都評估、不截斷（D9） | `candidate_departures`（`:360-374`）沒有上限；`test_ac4_d9_…`（44 個，`candidates_evaluated == candidates_total`，最後一個 16:45 早於 17:00） | 成立 |
| 任一步的例外 → 評估失敗，停止該輪，不保存例外 | `:749-763`（`except Exception` 只設旗標，失敗文字在 except 區塊外組成）；`test_ac6_rule3_raising_…[1/3/44]`、`test_ac6_a_failing_step_…`（8 個步驟）；probe P1b、P1c（規則 3 在第 7 個候選拋出 → 07:30 的規則判定步驟，6 個候選保留，`completed` False） | 成立 |
| 評估失敗後不宣稱最晚出發 | `RoundEvaluation.recommended` 在 `failure` 時回傳 None 且不呼叫 `recommend`（`:522-528`）；測試掃描所有輸出沒有「最晚的可行出發時間」；probe P7：部分候選之後失敗，輸出中沒有「最晚」 | 成立 |
| 規則 3 沒有預設；不合格的規則 3 結果不會 PASS | `evaluate_round` 的 `rule3` 是無預設的 keyword-only 參數，第一行檢查 `type(rule3) is Rule3Input`（`:720-721`）；`test_ac7_…`；`_rule3`（`:618-627`）要求 `dict`、`validate_rule_result` 無違反、`rule_id == 3`；probe P4：dict 子類別、多一個鍵、`rule_id = 3.0`、`result = "OK"` 全部是規則判定步驟的評估失敗 | 成立 |
| TI-VAL-RSV-1 | probe P3：`reserve_pct = 5e-324` → 06:00 規則判定步驟的評估失敗，0 個候選，`recommended` None；`1e-300` 正常評估。符合 TI-VAL-RSV-1 的傳遞事項（「依 EV-8 成為評估失敗」），沒有修改 `sources/` 或 `validator/` | 成立 |
| 不能偽造完成的評估；結果不能被外部改寫 | `PreparedRoute`／`RoundEvaluation` 以模組私有的 `_KEY` 建立、`__setattr__` 拒絕；`candidates`、`recommended` 每次都是深拷貝（probe：改了 `recommended` 的 `plan_status`，再讀仍是原值）；`plan_status` 一律由 `validator.plan_status` 決定 | 成立 |
| 畸形的路線目錄 | probe P5：兩個 `turnaround`、NaN 長度、缺 `checkpoint_id`、不是 `RouteCatalog`、`n_segments = 0` → `PreparationFailed`；不存在的 `seg_category` → ETA 步驟的評估失敗 | 成立 |
| 畸形的安排 | `_arrangement`（`:557-598`）；`test_breaks_and_refuel_stops_…`（12 例）、`test_a_break_after_a_breakable_checkpoint_at_position_0_or_n_…`；都在任何工具呼叫之前以固定訊息拋出（C-6，見第 6 節） | 成立 |
| D16（來回以回到起點判定） | `_end_times` 取 `seg_index == n−1`（`:603-615`）；`test_c6_a_round_trip_is_judged_on_its_return_to_the_start`（折返點在期限內、終點超過 → `R1_OVER_LATEST_ARRIVAL`、INFEASIBLE） | 成立 |

### 4.2 H-2（路線幾何、途經點與加油站座標不外流）

| 項目 | 證據 | 結論 |
| --- | --- | --- |
| 本 reviewer 的座標哨兵 | probe P1：路線目錄確實含哨兵座標（`end_lat` 以 `-40.53` 開頭），但 44 個候選、Evaluation、ReplanRound、`repr(RoundEvaluation)`、`repr(PreparedRoute)`、`best_status`、`recommended` 的所有字串與數值的 `repr` 中，沒有任何一個路線點或加油站座標的 `repr`、沒有 `-40.5379`／`-30.2618`，`has_coordinate_pair` 與 `has_gpx_name` 都不成立 | 沒有外流 |
| 例外的訊息、args、chain | probe P1b（8 個工具各自拋出含座標與 `.gpx` 路徑的 `RuntimeError`）、P1c（規則 3）、P1d（在處理含哨兵的 `KeyError` 時呼叫 `guarded_eta` → `EvaluationError`，`__cause__`／`__context__` 都是 None，訊息固定）、P1e（9 種含哨兵的不合格參數，在處理含哨兵的例外時呼叫 → 固定訊息、`__context__` None、沒有哨兵）；`_no_chain`（`:176-190`） | 沒有外流 |
| `repr` | `PreparedRoute.__repr__` 只有 `route_id`（雜湊代號）、`route_source`、`trip_type`、計數；`PreparationFailed()` 固定；`Rule3Context`、`StationInputs`、`PaceInputs` 的 `repr`（PLN-2）不含紀錄 | 成立 |
| 刻意交出座標的地方 | 只有 `compute_eta`、`compute_fuel_plan` 與注入的規則 3（`Rule3Context` 深拷貝路線目錄紀錄，TL-4 的設計）；都不外送 | 在契約內 |
| 測試資料 | 合成：公式產生在 0°N 0°E 附近的幾何、`SYN-ST-*` 加油站、`Synthetic *` 地名、`T901`～`T903`／`T999`；快照只寫入 pytest 的 tmp（`test_ac1_…` 斷言 tmp 只有那一個快照檔）。K-7、K-8 | 成立 |
| 送往第三方、隱私裁切 | PLN-3 不送任何內容到外部；E-4 的 socket 與 `anthropic` 守衛（`test_e4_…` 兩例）；K-10 | 不適用／成立 |

## 5. AC 與 follow-up 要求的逐項核對（以程式與測試為據）

| 項目 | 程式 | 測試 | 結論 |
| --- | --- | --- | --- |
| AC(1) 來回快照存在 tmp 的 `SnapshotStore`，合成 resolver 經 `get_route` Snapshot Mode（`snapshot_mode=True`，`refusing_transport`），`resolved.snapshot == store.load(route.snapshot_id)`；目標 GPX 位元組 | `prepare_route` | `test_ac1_round_trip_snapshot_mode_…`、`test_ac1_target_gpx_bytes_…[round_trip/one_way]` | PASS |
| AC(2) EV-3 次數相等；scheme 不同 → 評估失敗、沒有候選、沒有 ETA | `_eta` | 見 4.1 | PASS |
| AC(3) EV-2：準備之後改 `build_catalog` 回傳物件的 dict，結果不變 | `_build` 立刻 `_freeze`（`:304-305`），`records()`／`catalog()` 每次 `_thaw` | `test_ac3_changing_the_route_catalog_dicts_…`（改 scheme、`n_segments`、長度、類別、kind、name、清空一段 → 候選與紀錄不變） | PASS |
| AC(4) EV-5、D9 | `candidate_departures` | `test_ac4_*`（44＞40；剛好落在期限的時間不是候選；+00:00 換成 +08:00；不成立的時窗是錯誤） | PASS |
| AC(5) 規則 1～4 各有結果；`eta_typ` 含休息（S46、S47、S65、S67，經 PLN-2 `map_rider_breaks`／`arrange_round0`，`BreakRequest` 給 `place_kind`，NC-34-3）；S21 路線摘要部分；每個 ETA 通過 `validate_eta_output`（EV-9） | `_candidate` | `test_ac5_*`（`eta_typ_end` 差值等於休息秒數 ±1；回程休息對到回程的途經點；兩個 `SYN-ST-BOTH` 檢查點與 `turnaround`） | PASS |
| AC(6) EV-8、D10、S3 | `evaluate_round` | 見 4.1 | PASS |
| AC(7) TL-4 | `:720-721` | `test_ac7_…`（缺參數、None、裸 callable、stub、`.evaluate`；守門、ETA、油量都沒被呼叫） | PASS |
| AC(8) E-4、E-9（CL-PLN-11） | AST 允許清單只含 DD-PLN-3 名稱；沒有開檔、log、環境變數 | `test_e4_*`、`test_e9_*`（AST、檢查器正反例、`-I` 子行程、`import moto_copilot.planner` 不載入 `evaluate`／`routes`）；K-10 | PASS |
| R-29-PLN3-1／CL-PLN-2 | EV-1 失敗 → `PreparationFailed`（只接受 U-17）；EV-3／EV-4／EV-8 → 有 `failure` 的 `RoundEvaluation`；`candidates_total` 是 EV-5 數；`round_record()` 的 `stop_reason` 一律 null | `test_r29_*`（含真實的 `CoverageError` 與 `SegmentingError`；兩種 PlanResult 外殼通過 `validate_plan_response`） | 成立 |
| R-30-PLN3-1 | 只用 `validator.recommend`；沒有 `sorted`／`.sort`／`rank_key`；`plan_id` 由出發 `datetime` 的 `strftime` 產生 | `test_r30_*`、`test_c7_and_r30_…` | 成立 |
| #30 C-6、C-7 | `_end_times`；交給 `plan_status`／`best_status`／`recommend` 的是 11 個欄位的完整候選 | `test_c6_…`、`test_c7_…` | 成立 |
| #31 C-2、C-10、C-12 | `checkpoint_labels` 涵蓋路線目錄每個檢查點（`_catalog_values`）；`judge_rule2(computation, …)` 收到 `compute_fuel_plan` 的物件本身 | `test_c2_…`、`test_c10_c12_…`（`is`） | 成立 |
| TI-VAL-RSV-1 | 沒有改 `sources/`、`validator/` | `test_ti_val_rsv_1_…`；probe P3 | 成立 |
| R-34-PLN-1、CL-PLN-10／11 | `__all__` 12 個名稱；`planner/__init__.py` 與 PLN-1／PLN-2 測試沒有變更（K-6、K-2） | `test_r34_…`、`test_e9_…` | 成立 |
| 證據代號（EV-6） | 規則 1：`EV-ETA`＋（有暮光終證據時）`EV-DUSK`；規則 2：`EV-ETA`、`EV-PROFILE`＋（有計畫加油站且有加油站證據時）`EV-STATION`；規則 4：有來源時 `EV-ROAD` | `test_ac5_rules_…`、`test_ac5_evidence_…` | 照 EV-6 字面（規則 4 見 RS-35-02） |

E-1～E-9 的 worklog 記載（第 6～8、10 節）與上述重跑的結果一致；E-8 的字面不適用（PLN-3 不產生 PlanResult），以合成外殼通過 `validate_plan_response` 作為替代證據，屬合理的讀法。

**Ticket 文字之外的兩個公開函式。** `guarded_eta` 是 EV-3「每一次 `compute_eta` 之前」對 AR-2 無休息 ETA 的同一個守門（AR-2 需要一次 ETA，若 PLN-6 直接呼叫 `pace.compute_eta` 就會繞過 EV-3），屬 EV-3 的 HOW；`failed_round` 只為「第一個候選之前發現的評估失敗」（BR-1 的不符、`guarded_eta` 失敗）組出 CL-PLN-2 寫定的第 0 輪紀錄（0 個候選、`candidates_total` 是 EV-5 數、`stop_reason` null），`step_text` 限定在 TX-STEP 的合法值。兩者都在 `evaluate.__all__`（CL-PLN-10），都沒有新增 requirement、改變結果種類或放寬 fail closed。**判定：在 Ticket 範圍與契約內。**

## 6. Executor concerns（worklog 第 11 節）

| # | 判定 | 說明 |
| --- | --- | --- |
| C-1 | **前半在契約內；後半是 DA routing signal（RS-35-01）** | BR-1（§4.5）寫明數目不符是「評估失敗，TX-STEP『路線目錄的準備』」；CL-PLN-2 只把 EV-1 的路線目錄建立失敗定為 `PreparationFailed`，所以 BR-1 的不符是 `evaluation_failed`，以 `failed_round(step_text=TX_STEP_CATALOG)` 表達成立。AR-2 無休息 ETA 的失敗使用哪個 TX-STEP 則契約沒有寫，見 RS-35-01 |
| C-2 | 在契約內（PLN-6 的義務） | EV-3 要求每一次 `compute_eta` 之前都守門；PLN-3 已提供唯一的守門路徑。PLN-6 不得直接呼叫 `pace.compute_eta`，建議由 PLN-6 的 AST 測試與 SPEC-PLN SIA 核對 |
| C-3 | **DA routing signal（RS-35-02）** | 實作照 EV-6「有來源時 `EV-ROAD`」的字面；TL-3 與 `RoadEventsInput`（PLN-2，已結案）允許 `source_available = True` 而 `evidence` 是 None。這種輸入會讓 PLN-6 的結果在 V-5 被 AS-7 拒絕（fail closed，不會 PASS），但沒有任何結果可顯示 |
| C-4 | 在契約內（DA、SIA 知悉） | DD-PLN-3 的「不匯入 `routing` 的 HTTP 與 Valhalla 模組」約束主程式自己的匯入，AST 證明 `evaluate.py` 沒有；`routing.valhalla` 經由已結案、DD-PLN-3 允許的 `routes` 傳遞載入，它本身不匯入任何網路模組；CL-PLN-11 的執行期禁止清單（`anthropic`、`openai`、`planner.llm`、HTTP 請求端、`experiments`）都不在 `sys.modules`（K-10） |
| C-5 | 在契約內（DA、G-APP 知悉） | SC-1 允許秒以下的小數；DF-1 捨去到分；ETA 表頭取到秒是 `pace`（FM-6，凍結）的行為。probe P9：`06:00:00.6` 的候選 `departure_time` 保留小數、`plan_id` 是 `0600` |
| C-6 | 在契約內 | 不合格的安排是 PLN-2／PLN-4 的程式錯誤，缺出發油量由 FM-2 `start_fuel_missing` 在進入規劃前擋下（DESIGN §4.2）；EV-8 指的是「候選的任何一步」，評估開始前以固定訊息拋出是 fail closed。PLN-4、PLN-6 不得把這些例外轉成計畫（轉交其 Executor） |
| C-7 | 在契約內 | CL-PLN-2 只把 EV-1（路線目錄建立）列為 `PreparationFailed`；契約 3 的檢查屬 `compute_eta`（`PaceInputs` 的說明亦同），失敗發生在第一個候選的 ETA 步驟 → `evaluation_failed`（probe P2 確認） |
| C-8 | 在契約內 | 同 4.1 TI-VAL-RSV-1 列 |
| C-9 | 在契約內 | EV-5、D9 明定不截斷；24 小時上限由 FM-2 `window_over_24h` 提供，PLN-6 須先通過 `check_form` |
| C-10 | 在契約內 | 見第 5 節 E-8 的說明；不證明 PLN-6 |
| C-11 | 在契約內 | RP-3 的合法性屬 PLN-4；`round_record` 只檢查 V-13 的有無 |

**本 reviewer 另外轉交的事項（不是 finding）。** 評估中途失敗的一輪，`best_status`／`round_record()["best_status"]` 反映已完整評估的部分候選，可能是 FEASIBLE（probe P7：規則 3 在第 3 個候選拋出 → FEASIBLE）。RP-1 寫明「第 r 輪評估完成後」才判斷 `found`，所以 PLN-4 必須以 `completed`（或 `failure is None`）作前提，不得只看 `best_status`。轉交 PLN-4 的 Executor 與 SPEC-PLN SIA。

## 7. Findings

| ID | Severity | Blocking | 內容與證據 | 依據 | Disposition／owner |
| --- | --- | --- | --- | --- | --- |
| N-35-01 | Low | non-blocking | PLN-3 的測試沒有「Profile 缺 `tank_capacity_l` 或 `consumption_l_per_100km`」的案例來顯示規則 2 在整合後是 UNKNOWN、候選不是 FEASIBLE（`grep -n 'tank_capacity_l=None\|consumption_l_per_100km=None\|R2_PROFILE' tests/test_planner_pln3.py` 0 筆）。行為本身正確：`evaluate.py:653-659` 原樣傳入，probe P3 得到規則 2 UNKNOWN、全部 CONDITIONAL；producer／consumer 的單元行為由 `tests/test_sources_fuel_val2.py` 涵蓋（含 `R2_PROFILE_INCOMPLETE`） | high-risk §5 H-4「缺漏的每條路徑都有測試」（PLN-3 的接線層級） | 不需要為 #35 closure 修改。由 Orchestrator 轉交 PLN-6 的整合測試或 SPEC-PLN SIA 補一個案例；不補也不影響本 verdict |

沒有 Critical、High 或 Medium finding。

## 8. Routing signals（交 Design Authority；都不是 blocking finding，不阻擋 #35）

| ID | 具體的 ambiguity | 問題 | Required authority／時點 |
| --- | --- | --- | --- |
| RS-35-01 | AR-2 的無休息 ETA「與出發時間無關」，但它也要經過 EV-3 的守門；守門或 `compute_eta` 失敗（`guarded_eta` 的 `EvaluationError`，含 EV-4 已失敗的 prepared route）時，CL-PLN-2 要求 `evaluation_failed`，但沒有寫用哪一個 TX-STEP。TX-STEP-ETA 需要 `{time}`，而這次 ETA 沒有對應的候選 | AR-2 無休息 ETA 的失敗，`failure` 應是哪個 TX-STEP？若是 TX-STEP-ETA，`{time}` 取哪個時間（例如 `earliest_departure`）？EV-4 已失敗時應沿用 TX-STEP「配速資料涵蓋比例的計算」嗎？ | **Design Authority**；在 PLN-6（#38）實作之前（PLN-3 的 `failed_round` 已能表達任一答案，不需要改 #35） |
| RS-35-02 | EV-6 寫「規則 4 有來源時 `EV-ROAD`」，規則 1、2 則以「有證據時」為條件；TL-3／`RoadEventsInput` 允許 `source_available = True` 且 `evidence = None` | `source_available = True` 時 `evidence` 是否必須存在（由 TL-3 的提供者 G-SRC 或 PLN-6 在入口檢查）？還是規則 4 的 `evidence_ids` 應以證據存在為條件？目前的實作在這種輸入下使 PLN-6 的結果被 V-5／AS-7 拒絕（fail closed） | **Design Authority**；owner G-SRC、PLN-6。在 PLN-6 或 G-SRC 的 derivation 前 |

## 9. NOT VERIFIED

| ID | 項目 | 原因 | Required authority |
| --- | --- | --- | --- |
| NV-R1-35-01 | 真實騎乘資料、保留行程、真實路線引擎、真實加油站、暮光終與路況上的行為 | 需要私有資料或外部來源；本 audit 只用合成資料（RB-7） | acceptor（RB-3、RB-7）；G-SRC |
| NV-R1-35-02 | 規則 3 的實際判定 | W-VAL-R3 BLOCKED；只以注入的 stub 驗證接線 | acceptor（W-VAL-R3） |
| NV-R1-35-03 | GitHub Issue #35 的遠端現況 | 沒有網路；只以 pack 原文重算 SHA-256 並與 run record §4 比對 | Orchestrator |
| NV-R1-35-04 | Executor 的 45 個 mutation 結果 | 沒有重跑（不得修改受審檔案）；本 audit 改以自寫的 probes 獨立檢查行為 | — （不影響 verdict） |
| NV-R1-35-05 | 本 review 的 binding | 由派工者依 Bindings §3.6 從 transcript 核對 | Orchestrator |
| NV-R1-35-06 | 「所有輸入」的全稱性質 | 只限於第 3～5 節實際執行的測試與 probes；不宣稱窮舉 | — |

## 10. 結論

AC(1)～AC(8)、R-29-PLN3-1、R-30-PLN3-1、#30 C-6／C-7、#31 C-2／C-10／C-12、TI-VAL-RSV-1、R-34-PLN-1（CL-PLN-10／11）與 NC-34-3 都有程式與測試證據，本 reviewer 重跑的 pytest 全數通過，自寫的 H-4／H-2 probes 沒有發現 PASS 的缺漏路徑、最晚出發的宣稱或座標外流。Diff 只新增三個允許的檔案；FM-6 的 16 個檔與其他受保護路徑都沒有變更。兩個額外的公開函式在契約內。唯一的 finding N-35-01 是 Low、non-blocking；RS-35-01、RS-35-02 交 Design Authority，不阻擋本 Ticket。ETA_safe 在本 record 中只稱為保守估計，不稱為任何百分位數；本 record 不宣稱任何門檻或規則已以真實資料驗證。

Verdict: PASS
