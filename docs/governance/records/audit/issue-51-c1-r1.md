# Audit record — Issue #51（E2-5）：指標與報告（R1，cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`，含 §5 DA 決定 AP2-1～AP2-10／EA-1～EA-3／OF-1～OF-7／OR-6／OR-9／DD-E2-1～DD-E2-5、§6.0、§6.5、§14 CL-E2-1～CL-E2-16，特別是 CL-E2-2、CL-E2-3、CL-E2-5、CL-E2-10、CL-E2-11、CL-E2-12、CL-E2-14、CL-E2-15）與已接受分析計畫 `experiments/e2/ANALYSIS_PLAN.md`（`E2-AP-v1`）→ GitHub Issue #51（body UTF-8 SHA-256 `5179fbf2ce92407951072ded0871748dc8a4700c94709744f4340c5cb895b59e`，與 `run-20261127-oc1-run7.md` §4 一致）；並含 DA decision records：`decision-20261127-e2-number-consistency-qda.md`、`decision-20261127-e2-obs-nc-qda.md`、`decision-20261127-issue50-qda.md`、`decision-20261127-issue50-rs-qda.md`、`decision-20261127-issue49-qda.md`、`decision-20261127-e2-aq-answers-qda.md`、`decision-20261127-acceptor-authorizations.md` |
| 受審 Subject | Worktree `ag51r1`，detached HEAD `c3cad9106e3a1c89d2c51ff8f9891f7840fe943b`（`c3cad91`）；BASE `9d34dce`；實作 commits `d658e22`（新增 `experiments/e2/metrics.py`、`experiments/e2/report.py`、`tests/test_e2_metrics.py`、`tests/test_e2_report.py`；無新 fixture）＋ `d017b0a`（依 CL-E2-15 加入 RT-D1 揭露至 `report.py` 與 `test_e2_report.py`）；`e1e13f8` 僅新增 worklog `issue-51.md` |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**不是** Spec Integration Audit） |
| 角色 | Primary Independent Reviewer（`primary_reviewer`，agy） |
| 高風險類別 | **H-3**（結果與狀態的陳述、合成輸出的標示、用語；`decision-20261117-high-risk-categories.md` §3.3 第 2～4 項、§5） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 70 |
| 日期 | 2026-11-27（`+08:00`） |

---

## 1. Assurance（Bindings 第 5 節）

### (a) Context Independence 四項性質

1. **獨立啟動（Fresh context）**：本審查以 `--new-project` 啟動全新 agy 對話，與 Executor（`a7107a704e2ba9099`）無任何共用對話歷史或上下文；在獨立 git worktree `ag51r1` 內執行。
2. **依原始證據獨立判斷**：所有結論均由本審查者直接閱讀契約、原始碼、測試、`git diff` 並親手執行目標測試、AST／隔離匯入檢查、手算驗算與獨立突變測試得出，未以 Executor worklog 之敘述代替證據。
3. **不修改受審物**：除自寫本 audit record（`docs/governance/records/audit/issue-51-c1-r1.md`）外，未修改、stage 或 commit 任何追蹤檔案；突變測試與 pytest `--basetemp` 均在本審查者自用的 agy scratch 目錄執行。
4. **角色與派工機制**：依 Bindings m8（`run-20261127-oc1-run7.md` 事件 30 生效），agy 為首選 `primary_reviewer`。本次派工記於 `run-20261127-oc1-run7.md` 事件 70；**本次派工之 binding 證據由派工者於本審查回報後依 Bindings §3.3 (3) 核對並記入 run record，本審查者不自述 binding（見第 7 節 NOT VERIFIED）**。

### (b) Model Diversity

- **Executor**：`claude-opus-5-5` / `high`（依據 `run-20261127-oc1-run7.md` 事件 60、69；agentId `a7107a704e2ba9099`；派工者已完成 binding 核對，觀測 216 則全數符合）。
- **Primary Independent Reviewer（本審查）**：agy Gemini 4 Neon (Medium)。
- **判定**：實際使用不同供應商與模型家族；惟本次 agy session 之 binding 證據尚待派工者事後核對，於派工者核對完成前不自行宣稱已確立 model diversity（no model diversity claim until dispatcher binding verification completes）。

---

## 2. 範圍與變更核對

| 核對項目 | 指令與證據 | 結果 |
| --- | --- | --- |
| HEAD 與 commit 歷史 | `git rev-parse HEAD` → `c3cad9106e3a1c89d2c51ff8f9891f7840fe943b`；`git log --oneline 9d34dce..HEAD` 共 13 筆（實作 `d658e22`、`d017b0a`；worklog `e1e13f8`；其餘皆為 Orchestrator／DA 之 `docs/governance/` 紀錄 commit） | PASS |
| 實作 commit 檔案清單 | `git show --name-only d658e22` → `experiments/e2/metrics.py`、`experiments/e2/report.py`、`tests/test_e2_metrics.py`、`tests/test_e2_report.py`；`git show --name-only d017b0a` → `experiments/e2/report.py`、`tests/test_e2_report.py` | PASS |
| 非治理路徑變更範圍（E-8） | `git diff --name-only 9d34dce..HEAD -- ':!docs/governance/'` 恰為上述 4 檔（全在 §6.0／DD-E2-4 允許位置；無新 fixture 檔） | PASS |
| 不得修改位置 | `git diff --name-only 9d34dce..HEAD` 確認未觸及 FM-6 的 16 個檔、`src/`、`app/`、`experiments/e1_lite/`、`experiments/freeze/`、已接受的 E2 檔（`ANALYSIS_PLAN.md`、`bank.py`、`oracle.py`、`manifest.py`、`freeze_e2.py`）及其測試／fixture、`DESIGN.md`、`README.md`、`pyproject.toml`、`.gitignore` | PASS |
| 凍結目錄未建立 | `(experiments/e2/freeze).exists()` → `False` | PASS |
| 私有資料閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line).Lines` → `0` | PASS |

---

## 3. 獨立執行之檢查與結果

### 3.1 目標測試（前景執行）與同名模組共存測試

依派工工具使用說明（Run 6 事件 35／Run 7 事件 23 觀測完整 pytest 在 agy shell 會停住，且 `.venv/tmp` 建目錄遇 `PermissionError`），僅執行本 Ticket 目標測試，全程前景執行，並傳入 `-p no:cacheprovider --basetemp=<agy scratch dir>`：

1. `python -m pytest -q -p no:cacheprovider --basetemp="<scratch>\pt1" tests/test_e2_metrics.py tests/test_e2_report.py`
   - 結果：**`140 passed in 2.21s`**（exit 0）。
2. `python -m pytest -q -rxX -p no:cacheprovider --basetemp="<scratch>\pt2" tests/test_e2_metrics.py tests/test_e2_report.py`
   - 結果：**`140 passed in 1.32s`**（exit 0；無任何 xfail、xpass、skip）。
3. 靜態掃描 `tests/test_e2_metrics.py` 與 `tests/test_e2_report.py` 之 `xfail`、`pytest.mark.skip`、`pytest.skip`：
   - 結果：兩檔皆為 `[]`（0 筆）。
4. 同名模組（C-5）雙向順序測試：
   - `tests/test_e1_metrics.py tests/test_e2_metrics.py tests/test_e2_report.py` → **`264 passed in 2.09s`**。
   - `tests/test_e2_report.py tests/test_e2_metrics.py tests/test_e1_metrics.py` → **`264 passed in 2.09s`**。
5. **完整測試套件（full suite）**：依派工說明未於本 session 執行（NOT RUN by Reviewer，見第 7 節），由派工者於獨立 worktree 補充並記入 run record。

### 3.2 FM-6 與 E1 凍結不變核對

以 worktree 內 `python` 呼叫 `moto_copilot.contracts.freeze_manifest` 核對 `experiments/freeze/FM-20261120-01.json`：

- `FM6_VIOLATIONS`: `[]`
- `FM6_CODE_MATCH`: `True`（`count: 16`）
- `FM6_PLAN_MATCH`: `True`（`experiments/e1_lite/ANALYSIS_PLAN.md` 規則 T 雜湊與 E1 清單一致）
- `FM6_MANIFEST_SHA`: `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`

### 3.3 匯入閉包（AST 與全新 `-I` 隔離匯入，DD-E2-5）

1. **AST 匯入分析**：
   - `metrics.py`: `['0:__future__', '0:collections.abc', '0:fractions', '0:typing', 'bank', 'manifest', 'oracle']`
   - `report.py`: `['0:__future__', '0:collections.abc', '0:moto_copilot.contracts.freeze_manifest', '0:pathlib', '0:typing', 'json', 'metrics']`
   - 傳遞閉包（`oracle.py`、`bank.py`、`manifest.py`）：僅標準函式庫與 `moto_copilot.contracts`（含 `freeze_manifest`）。
2. **全新隔離 `-I` 匯入**：
   - `metrics.py`：`ISO_E2 ['bank', 'e2_metrics', 'manifest', 'oracle']`；`ISO_PKG ['moto_copilot', 'moto_copilot.contracts', 'moto_copilot.contracts.freeze_manifest', 'moto_copilot.contracts.schemas', 'moto_copilot.contracts.validate']`。
   - `report.py`：`ISO_E2 ['bank', 'e2_report', 'manifest', 'metrics', 'oracle']`；`ISO_PKG` 同上。
   - **判定**：未載入任何產品模組（`planner`、`validator`、`pace`、`sources`、`routing`、`routes`、`plan`、`ingest`、`kb`、`app`）或 `anthropic`，亦未匯入 `freeze_e2.py`。

### 3.4 獨立手算驗算與揭露逐字比對

1. **手算驗算（`audit_checks.py`）**：直接讀取 `FROZEN`（E2-2 fixtures）與 `test_e2_metrics.ANSWERS`，針對 `main` 表（10 題：`Q01–Q06, Q09–Q12`）逐題以 `oracle.judge` 結果獨立累加並比對 `RESULT["tables"]["main"]`：
   - `A1`：`vpy=3/7`、`vio=5/8`、`cr=0/3`、`over=1/7`、`nc=5/7` → `MATCH=True`
   - `A2`：`vpy=3/7`、`vio=4/7`、`cr=2/3`、`over=1/7`、`nc=4/5` → `MATCH=True`
   - `A3`：`vpy=5/7`、`vio=1/6`、`cr=3/3`、`over=0/7`、`nc=0/0` → `MATCH=True`
2. **揭露文字逐字比對**：直接比對 `report.py` 常數與各 DA decision records 原文：
   - `NC-D1`～`NC-D6` vs `decision-20261127-e2-number-consistency-qda.md` §3.3：6/6 `True`
   - `D-A3-1`、`VP-D1` vs `decision-20261127-e2-obs-nc-qda.md` §2、§4：2/2 `True`
   - `RT-D1` vs `decision-20261127-e2-aq-answers-qda.md` §2 (1) 與 `derivation-spec-e2.md` §14 CL-E2-15 (1)：`True`

### 3.5 獨立突變測試（於 agy scratch 暫存複本執行）

將程式與測試複製至本審查者 scratch 目錄（不改動 worktree），對 `metrics.py`（8 項）與 `report.py`（6 項）共 14 項關鍵規則逐一植入突變並執行 `pytest -q -x`：

| 突變 ID | 目標與植入缺陷 | 結果 |
| --- | --- | --- |
| `M1_vpy_ignore_facts` | `metrics.py`：Valid Plan Yield 忽略 Oracle 事實 | KILLED (`rc=1`) |
| `M2_main_includes_sim` | `metrics.py`：`main` 表納入 `simulated` 題目 | KILLED (`rc=1`) |
| `M3_evidence_min_4` | `metrics.py`：`EVIDENCE_MIN` 由 5 改為 4 | KILLED (`rc=1`) |
| `M4_h2_non_strict_vpy` | `metrics.py`：H2 `vpy["A3"] > vpy["A2"]` 改為 `>=` | KILLED (`rc=1`) |
| `M5_h2_non_strict_vio` | `metrics.py`：H2 `vio["A3"] < vio["A2"]` 改為 `<=` | **SURVIVED (`rc=0`)**（見 `R1-51-01`） |
| `M6_sens_include_excluded` | `metrics.py`：敏感度計入 `included is False` 的列 | KILLED (`rc=1`) |
| `M7_pilot_computes_h2` | `metrics.py`：Pilot 亦計算 H2 | KILLED (`rc=1`) |
| `M8_no_answer_in_uh` | `metrics.py`：UNKNOWN 處理正確率未排除 `no_answer` | KILLED (`rc=1`) |
| `R1_drop_synthetic_label` | `report.py`：移除 `SYNTHETIC — not an E2 result` 標示 | KILLED (`rc=1`) |
| `R2_drop_pilot_label` | `report.py`：移除 `PILOT — not an E2 result` 標示 | KILLED (`rc=1`) |
| `R3_drop_rt_d1_from_statements` | `report.py`：`STATEMENTS` 移除 `RT-D1` | KILLED (`rc=1`) |
| `R4_allow_freeze_dir` | `report.py`：停用拒絕寫入 `experiments/e2/freeze/` | KILLED (`rc=1`) |
| `R5_drop_metrics_collision_guard` | `report.py`：停用 `metrics` 同名模組來源檢查 | KILLED (`rc=1`) |
| `R6_zero_denom_as_pct` | `report.py`：分母 0 改顯示 `"0%"` | KILLED (`rc=1`) |

**13 / 14 突變被捕捉（KILLED）；`M5_h2_non_strict_vio` 存活**，已記為非阻擋測試覆蓋缺口 `R1-51-01`（見第 7 節）。暫存複本已於執行後移除。

---

## 4. AC(1)～(11) 逐條核對（含 CL-E2-2/3/5/10/11/12/14/15）

| AC | 契約要求（含 clarification） | 原始碼與測試核對證據 | 判定 |
| --- | --- | --- | --- |
| AC(1) | 每一個指標在手算合成案例上相等（含 Valid Plan Yield 拆分、違規率分母為 0 為不適用而非 0%）、精確分數比較 | `metrics.py` L89-101、L238-294；`test_e2_metrics.py` L307-389；`test_e2_report.py` L203-226；獨立手算與突變 `M1`、`R6` KILLED | PASS |
| AC(2) | 主要結果表只含 `weather_origin = real`，N、N_F、N_I 與各分母重新計數；模擬預報與全部題目各成一表 | `metrics.py` L54-55、L297-320；`test_e2_metrics.py` L392-415；突變 `M2` KILLED | PASS |
| AC(3) | `no_answer` 不進任何分子，照常進 N、N_F、N_I；狀態分布另列 `no_answer` 與六子類（含 CL-E2-11 `model_refusal` 歸 `refusal`） | `metrics.py` L261-291；`test_e2_metrics.py` L418-450；突變 `M8` KILLED | PASS |
| AC(4) | 分母 4 標「證據有限」，5 不標 | `metrics.py` L56、L89-94、L274；`report.py` L238-253；`test_e2_metrics.py` L453-476；突變 `M3` KILLED | PASS |
| AC(5) | H2：嚴格比較（等於時不支持、兩條件皆嚴格成立才支持）；任一 H2 指標證據有限或不適用時「證據有限，不下結論」；Over-refusal Rate 無判定欄；僅讀主要結果表 | `metrics.py` L351-375；`report.py` L330-341；`test_e2_metrics.py` L479-554；`test_e2_report.py` L228-239；突變 `M4` KILLED（`M5` 測試覆蓋缺口記為 Low `R1-51-01`，實作 L366 正確） | PASS（附 Low `R1-51-01`） |
| AC(6) | 敏感度兩數與分母、兩列、揭露文字；CL-E2-10 (ii) 僅計 `included` 列並另列未納入題數與原因；CL-E2-14 以 `oracle.sensitivity_rows` 重算並與凍結時計數相同 | `metrics.py` L324-347；`report.py` L123-130、L342-355；`test_e2_metrics.py` L557-645（含對照 `freeze_e2.sensitivity_counts` 及 AST 檢查未重寫 Oracle）；`test_e2_report.py` L135-141、L251-258；突變 `M6` KILLED | PASS |
| AC(7) | 預算／RN-6 停止時僅計三組皆完成之前綴題目，表列原訂與實際題數；少於 12 題驗收標準 2 記為未達成 | `metrics.py` L59-64、L182-234；`report.py` L77-90、L317-326；`test_e2_metrics.py` L648-685；`test_e2_report.py` L241-249 | PASS |
| AC(8) | CL-E2-2（R-NC-5-1～8）：四個計數與手算相等、`nc_den=0` 不適用、4/5 證據有限、三表各自計數且受停止限制、`refusal`/`no_answer` 不進四計數、不進 H2、欄名「數字一致率（v1：民用暮光終）」與 NC-D1～NC-D6、抵達終點時間誤差不適用 | `metrics.py` L268-271、L293；`report.py` L59、L97-111、L190、L264-267、L292-296；`test_e2_metrics.py` L688-738；`test_e2_report.py` L97-114、L168-191 | PASS |
| AC(9) | AP2-9 全項說明與「SYNTHETIC — not an E2 result」；CL-E2-3 `D-A3-1`；CL-E2-5 `VP-D1`；CL-E2-15 `RT-D1`（Markdown 表旁與 JSON 說明欄位） | `report.py` L56、L93-162、L170-229、L290-300、L356-360；`test_e2_report.py` L61-165；逐字比對全數吻合；突變 `R1`、`R3` KILLED | PASS |
| AC(10) | 同一組輸入執行兩次，輸出位元組相同（含回答順序無關、LF UTF-8、write-once） | `metrics.py` L379-401；`report.py` L232-235、L303-389；`test_e2_metrics.py` L741-750；`test_e2_report.py` L294-313、L337-372 | PASS |
| AC(11) | CL-E2-12：`purpose = pilot` 標題標「PILOT — not an E2 result」（`synthetic` 時並標 SYNTHETIC），不產生 H2 結論與 H2 判讀段 | `metrics.py` L222-223、L400；`report.py` L57、L161、L170-184、L210-213、L330；`test_e2_metrics.py` L753-770；`test_e2_report.py` L316-334；突變 `M7`、`R2` KILLED | PASS |

---

## 5. 高風險類別 H-3 最低核對（`decision-20261117-high-risk-categories.md` §5）

- **結果與狀態陳述對應證據**：`metrics.py`、`report.py` 與兩份測試檔皆明確標示合成資料與 Pilot 輸出不是 E2 結果；無任何真實 E2 執行宣稱；完成 ≥12 題時驗收標準 2 記 `not_judged_here`，不對超出本模組證據之條件標 PASS。
- **合成與 Pilot 標示**：`data_origin = synthetic` 必於 `title`、`labels`、`notes` 及 H2 註記標示「SYNTHETIC — not an E2 result」；`purpose = pilot` 必標示「PILOT — not an E2 result」且 `h2 = None`、不輸出 H2 判讀段。
- **無開啟保留行程路徑**：`metrics.py` 經 AST 檢查無任何檔案、網路或動態匯入操作；`report.py` 僅透過 `contracts.freeze_manifest.write_text_once` 寫入呼叫者指定的兩個路徑，且寫出前拒絕 `experiments/e2/freeze/` 與已存在目標。
- **揭露與用語規則（判定 3.3 第 4 項、E-7）**：
  - `NC-D1`～`NC-D6`、`D-A3-1`、`VP-D1`、`RT-D1` 與各 decision records 逐字一致，且位置正確。
  - 啟發式設定（證據有限門檻 5 題、數字一致率 60 秒容許差、A2 最多 10 次模型呼叫）於原始碼與報告皆明寫為事前設定、沒有驗證。
  - `ETA_safe`／保守估計僅於否定句出現（「不稱為 P90，也不稱為任何百分位數」）；降雨機率 ≥70% 寫明「不是官方警特報」；Google Maps 寫明「不和 Google Maps 或一般導航比較，也不宣稱個人配速比它們準」；Oracle 獨立性依 OR-9 寫明「不寫成『完全獨立』」；無宣稱檔案只留在使用者電腦上之隱私敘述。
  - 報告不含 `explanation`、題目文字、路線描述、座標或檔案路徑。

---

## 6. Executor Concerns（C-1～C-11）評估

| 項目 | 判定 | 審查依據 |
| --- | --- | --- |
| **C-1**（Valid Plan Yield 依計畫自己的 `plan_status` 拆分） | **Within contract** | 符合 `DESIGN.md` §6.3 與 AP2-2「提出計畫（輸出狀態為 FEASIBLE 或 CONDITIONAL）」之定義；在 v1 BK-5 下所有預期可行題皆為 `CONDITIONAL`，依計畫自身狀態拆分方具語義，且不影響總 Valid Plan Yield、違規率或 H2。無須送 DA |
| **C-2**（完成 ≥12 題時驗收標準 2 記為 `not_judged_here`） | **Within contract** | AP2-8 僅定義少於 12 題為未達成；驗收標準 2 其餘條件（跑完全部題目、留存每次執行）無法由計數模組判定，不宣稱 PASS 符合 H-3 誠信原則 |
| **C-3**（封閉 `STOP_REASONS` 清單） | **Within contract**（交接 E2-7） | 六項值直接對應 RN-6（`budget`、四種基礎設施失敗與合併 RN-5／EA-3 的 `frozen_defect`）；E2-7 呼叫時須對應至此清單 |
| **C-4**（`write_report` 拒絕寫入 `experiments/e2/freeze/`） | **Within contract** | EM-1／EM-9 規定該目錄僅放正式 E2 凍結清單，且派工明確禁止寫入該目錄；寫前拒絕屬正確的 fail-closed 設計 |
| **C-5**（與 `experiments/e1_lite/metrics.py` 同名模組碰撞） | **Within contract（架構安全；E2-7 測試須注意）** | 兩檔檔名分別受 FM-6 與 DD-E2-4 固定，無法任意改名。`report.py` L51-53 對非 `experiments/e2/metrics.py` 之 `metrics` 立即拋出 `ImportError`（fail closed，突變 `R5` KILLED），可防止靜默誤用 E1 模組；`test_e2_metrics.py` L43-58 以暫時移開並於 `finally` 還原 `sys.modules` 的方式隔離，經本審查雙向順序執行 `test_e1_metrics.py` 與 E2-5 測試均 `264 passed`，對 E1 Lite 測試無風險。對 E2-7 之影響：獨立 CLI 行程（`run_e2.py`）無碰撞；惟 `tests/test_e2_runner.py` 與 E1 測試同行程執行時須比照暫時移開／還原 `sys.modules["metrics"]`（否則 `report.py` 會於 collection 時 fail closed 報錯，不會靜默出錯） |
| **C-6**（未自 GitHub 讀回 Issue #51） | **Within contract** | 派工明禁網路與 GitHub；派工 pack 附 Issue #51 原文且 UTF-8 SHA-256 與 run record §4 一致 |
| **C-7**（分母 0 皆記不適用、每個分母 <5 皆標證據有限） | **Within contract** | 0/0 無定義比率（不得為 0% 或 100%），且 AP2-7 明定「任何指標的分母少於 5 題時標『證據有限』」；非 H2 指標不影響 H2 |
| **C-8**（敏感度一律涵蓋整個凍結題庫） | **Within contract** | 符合 CL-E2-14 (3)「OR-6 是凍結檔與凍結 Oracle 程式的確定函數，與任何一組執行結果無關」及 AC(6) 與凍結時計數一致的要求 |
| **C-9**（`compute` 拒絕雜湊、順序或計數與凍結集合不符的清單） | **Within contract** | 直接落實 NFR1／AP2-9 之結果可追溯性，fail closed；E2-7 傳入已核對的同一份清單與 `Frozen` 即可 |
| **C-10**（報告僅含彙總與題號，無逐題逐組結果） | **Within contract** | 符合 §6.5「公開的結果表」定位，且避免把 `explanation` 或細部內容帶入公開報告；逐題留存屬 E2-7（RN-8） |
| **C-11**（CL-E2-15 RT-D1 已套用；CL-E2-16 未套用） | **Within contract** | `d017b0a` 已逐字落實 CL-E2-15 之 RT-D1；`derivation-spec-e2.md` §14 CL-E2-16 (6) 明定「E2-5、E2-7 不變」，不影響本 Ticket |

---

## 7. Findings 與 NOT VERIFIED

### Findings

- **Blocking findings**：無（0 件）。
- **Design Authority routing signals**：無（0 件）。
- **Non-blocking findings**：1 件（Low）：

| ID | Severity / Blocking | 證據 | 契約依據 | 所需修正與 Disposition / Owner |
| --- | --- | --- | --- | --- |
| **R1-51-01** | **Low**（non-blocking） | `tests/test_e2_metrics.py` L500-502 `test_ac5_equal_violation_rate_does_not_support` 僅測試 `vio["A3"] == vio["A1"]`（`2/12 == 1/6`，`A2 = 4/7`），未覆蓋 `vio["A3"] == vio["A2"]`（且 `vio["A3"] < vio["A1"]`）之情況；本審查獨立突變 `M5_h2_non_strict_vio` 將 `experiments/e2/metrics.py` L366 `vio["A3"] < vio["A2"]` 改為 `<=` 後，目標測試 `140 passed` 存活（`rc=0`）。實作本身（`metrics.py` L366 `vio["A3"] < vio["A2"] and vio["A3"] < vio["A1"]`）完全正確 | SPEC-E2 §5.6 AP2-7、§6.5 AC(5) | **Required fix**：於 `tests/test_e2_metrics.py` 補一筆 `vio["A3"] == vio["A2"]` 且 `vio["A3"] < vio["A1"]` 預期 `H2_NOT_SUPPORTED` 的案例。<br>**Disposition**：本 cycle 保留不延長 cycle（實作無缺陷，僅測試覆蓋邊界）；於日後經授權之測試維護時補上。<br>**Owner**：Executor／Orchestrator |

### NOT VERIFIED

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 agy R1 派工之 binding 證據 | 依 Bindings §3.3 (3) 與派工說明，由派工者於本審查回報後核對 session log 並記入 run record；本審查者不自述 binding | Orchestrator（dispatcher） |
| 完整 repository pytest 套件於 `c3cad91` 之執行 | 依派工工具說明（Run 6 事件 35／Run 7 事件 23：完整套件於 agy shell 會停住），本審查者僅執行目標測試 `tests/test_e2_metrics.py` 與 `tests/test_e2_report.py`（140 passed）及與 `test_e1_metrics.py` 共存測試（264 passed）；完整套件結果由派工者於獨立 worktree 補充並記入 run record | Orchestrator（dispatcher） |
| 以真實私有資料、真實預報或真實 API 執行 Pilot／正式 E2（`W-E2-PILOT`、`W-E2-RUN`） | 屬 §6.5 排除項目與 BLOCKED 項目，需私有資料與支出／執行授權（OC-1 §4.2、RB-4、RB-7） | acceptor |

---

Verdict: PASS
