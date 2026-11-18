# Issue #20 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，accepted commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md`，含 §13 與其 decision records）→ Issue #20／E1-4 |
| Subject | 本專用 worktree 的 detached HEAD `36adce4d09363c3f93475c526ce309b99199edfa`；BASE `4cc9a41f55d12d3afe60b7e97183c295ca375ace`；實作 commit `9512c283ae9a17c8de7a97f4990a8bdde6aa76aa` |
| Audit kind | Ticket independent audit，R1，cycle 1；**不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 日期 | 2026-11-19 |
| 範圍 | `experiments/e1_lite/metrics.py`、`tests/test_e1_metrics.py`，以及必要的契約、既有 `pace`、worklog、run record 與 evidence；H-3 |

## 1. Assurance

| (a) Context independence | 滿足方式與證據 |
| --- | --- |
| Independent context | 本次為 fresh Codex thread，未參與 Executor 實作，未繼承其對話。派工 pack 是入口；worklog 與 run record 的結論一律當作待驗證主張。未派 subagent。 |
| Verifiable binding | 依 Bindings §3.3，由 dispatcher 在本次 return 後核對全份 rollout 的 model／effort／sandbox、存取路徑與自寫 record，再記入 run record 的本次 R1 dispatch／binding 事件。本 subject 的 `run-20261118-oc1-run3.md:71` 已標示 R1 進行中，但 §6 **最後只有事件 22（第 104 行，Executor 派工）**，尚無本次 R1 的獨立事件或 binding 欄位。不能把事件 22 冒充本次 review 的 binding；見 NV-1。 |
| Autonomous access | 自行讀取此 worktree 的原始檔案、完整變更檔、git 歷史與契約，自行執行兩輪全套 pytest 及記憶體內合成反例／獨立算式核對。沒有使用網路或讀取 worktree 外路徑。 |
| Self-written record | 本檔由本次 Codex reviewer 自行寫入，是唯一新增的非忽略檔案；不修改 implementation、tests、其他 records，不 stage／commit。Dispatcher 應依 Bindings §3.3 原樣保存本檔並核對 SHA-256，不改寫。 |

| (b) Model diversity | 實際可引用的證據 |
| --- | --- |
| Executor | run record §6 事件 22（`run-20261118-oc1-run3.md:104`）：agentId `ae38be2b6270cb6aa`，`gov-executor`，全部 assistant 訊息觀測集合只有 (`claude-opus-5-5`, `high`)，76 則。本 reviewer 未存取其外部 transcript。 |
| Primary | 本次執行者為 Codex；精確 model／effort 由 dispatcher 依 rollout 核對後補記至本次 R1 binding 事件，不能以舊資格 probe 或先前其他 Ticket 的觀測代替。 |
| Diversity 結論 | **no model diversity claim**。本 subject 尚無本次 Primary 的 runtime binding 核對紀錄；不自行推定 model 名稱或 diversity。 |

下列 verdict 是本 reviewer 對指定 subject 的技術審查結論；本檔的正式採用仍須完成 NV-1 的 dispatcher binding 核對，不能把尚未核對寫成已滿足四項 properties 或 audit closure。

## 2. 契約與變更範圍

實際閱讀並用作判準：root `CLAUDE.md`、Bindings m3（特別是 §3.3、§3.7、§4–§7）；`gov-primary-reviewer.md`；生效 governance 本文 §2.2–§2.4、§3.8、§4.1–§4.7，`impl-default v2` §6–§7，`orch-default v2.2` 的 dispatch、routing 與 completion predicates；OC-1 AB-11／AB-13、§4.2；SPEC-E1 AP-1～AP-13、RE-1～RE-9、DD-E1-2／4／6、§5、§6.0、§6.4、相鄰 Tickets 的介面與 §13；`ANALYSIS_PLAN.md`；`DESIGN.md` §5、§6.1、§6.2；既有 `pace/table.py`、`pace/__init__.py`、`contracts` 的相關 schema／validators、`ingest/segments.py` 的 `_category`。

四份 clarification decision records 都明載 #20 不受影響：`decision-20261118-issue17-c171.md:107`、`decision-20261118-issue18-c181.md:81`、`decision-20261119-issue18-qda.md:107`、`decision-20261119-issue18-qda1-escalated.md:243`。本模組不解析 JSON、不計算凍結雜湊、不讀寫清單；沒有發現 CL-E1-1～CL-E1-7 對本票的另行衝突，不能把 FM-4 專屬的字串白名單擴張成此純函式的新 AC。

`git log` 與 diff 確認 BASE 後只有三個 commits：`9512c28` 新增兩個程式／測試檔；`4821be5` 新增 worklog；`36adce4` 修改 run record。其餘既有模組與既有測試都沒有變更。沒有 E1-5 幾何、I/O／CLI／報告格式、regression 或 LightGBM 的實作；依賴是既有 `pace`，不把其他尚未完成的 E1 Tickets 當成本票的 prerequisite。

本票只涵蓋 AB-11／AB-13 的指定部分。SPEC-E1 §5 G-4～G-11、G-13 的真實資料／解封前提與正式執行仍未驗證或 BLOCKED；本 record 不宣告 12/5 Gate、AB-11、Spec Integration Audit、phase acceptance 或 E1 Lite 成效 PASS。

## 3. 實際執行的檢查

所有命令在此 worktree 執行。只使用 PATH 上的 `python`，沒有以 `.venv` 路徑啟動 Python，也沒有改動 `PYTEST_DEBUG_TEMPROOT`。

| 檢查／命令 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`；`git rev-parse 4cc9a41`；`git status --short` | SHA 如檔首；開始及寫 record 前工作目錄乾淨。 |
| `git log --format='%h %s' --name-status 4cc9a41..36adce4`；`git show --format=fuller --no-patch 9512c28` | 三個 commits 與各自路徑如 §2；沒有其他 implementation delta。 |
| `git diff 4cc9a41..36adce4`、`--stat`、`--name-status`、兩個新增原始檔與 record delta 的閱讀 | 四個 changed files；完整 diff 在記憶體擷取為 99,476 bytes，SHA-256 `b28b4ae925809cd2a3013ff4f9862de0457081ff774aaba10e26d13031e70a8e`。逐行讀取兩個新增檔，完整閱讀 worklog 與 run record 的相關 delta。 |
| `git diff --check 4cc9a41..36adce4` | exit 0，無輸出。 |
| `git ls-files --eol -- experiments/e1_lite/metrics.py tests/test_e1_metrics.py`；Python 以 `git show HEAD:<path>` 核對 | 兩檔 `i/lf w/crlf`；工作目錄只差 checkout 的 CRLF，正規化 LF 後完全等於 HEAD，沒有測試造成的 source mutation。HEAD blob SHA-256 分別為 `2a8414778fcbf48225436f57e8ed1dd3c42b4cbad0805533a338504de9e98ec9`、`7350899dfb42abd1f10547f64178b9610ecfafc91fe9fb2f085d72001c4709de`，等於 worklog。 |
| `python -m pytest -q` | **exit 0；`3200 passed in 88.51s (0:01:28)`**。包含新增 87 cases 及既有 SPEC-B1／SPEC-R1 integration tests。 |
| `python -m pytest -q -rxX` | **exit 0；`3200 passed in 103.52s (0:01:43)`**；沒有 xfail／xpass／skip 統計或附加項目。 |
| `rg -n 'xfail\|skip\|skipif\|importorskip' tests/`，再以 Python AST 掃描 `tests/**/*.py` 的 attributes 與 imports | 文字搜尋只有 `test_routing_store.py:330` 的 `skipped` 測試名稱與 `test_contracts.py:1157` 的說明文字；**AST 的 xfail／skip／skipif／importorskip 使用數為 0**。沒有把普通英文命中誤認為標記。 |
| 指定路徑的 `rg` 與 source／AST 閱讀：imports、I/O、network、用語、AC、concerns、decision records、run record | 模組直接 imports 只有標準純計算模組、`validate_pace_table` 及 `pace` 的五個純函式；沒有 GPX reader、routing、開檔、network 或模型訓練呼叫。禁止用語只在否定說明／測試斷言中出現；預設餘裕來源說明的問題另見 R1-20-02。 |
| `python -` 的環境與 AST 檢查 | Python 3.11.2；`sys.executable` resolve 後在 worktree 內；`PYTEST_DEBUG_TEMPROOT` resolve 後也在 worktree 內，未覆寫。 |
| `python -` 的 P1～P7 合成核對（下文） | 自行計算 oracle 與反例；沒有寫出 probe 檔案。載入模組／測試 helpers 後，把 `socket.socket`、`socket.create_connection`、`builtins.open`、`Path.open` 換成一律失敗的函式；所有 behavioral probes 在封鎖下完成。 |
| `python -` 從 SPEC-E1 §6.0／§6.4 重組 Issue 內文並計算 SHA-256 | 重組文字的不同分隔／尾端換行與 LF／CRLF 變體沒有重現派工給定的 hash；不是原始 Issue bytes 的核對，不能據此判定 Issue 有變更，見 NV-4。未連線。 |

### P1～P7：SYNTHETIC — not an E1 Lite result

P1 使用 `test_e1_metrics.py` 的明示合成 generator（seeds 1、7、20、42），對 `min_segments` 1、10、30、36、200 共 **200 folds** 重建獨立 oracle：逐折直接呼叫 `build_pace_table`／`loo_folds` 比對；另以獨立分類條件與算式逐組加總 M1 moving／ride、B0／B1／R、兩種 actual 與 segment count。共 **4,616 個 group-value checks** 通過；計入折的最大 riding residual 差為 **0.0**（要求 ≤1e-9）。這些資料每趟都有 timed row，故不能取代 P2。

P2 在合成 `pace_dataset()` 中，把 T105 換成 `seg('T105',0,50,quality='suspect')`、`seg('T105',1,None,quality='invalid')`、`seg('T105',2,None)`；契約 1 validator 回傳 `[]`。`min_segments=10`，T105 的其餘訓練行程可正常建表。實際輸出：

```text
reason=no_timed_segments; compared=False
actual category_scheme=None; actual pace=None
build_pace_table expected category_scheme=curv-tercile-50-205
expected speed_kmh: C1=76.86, C2=66.26, C3=36.88
pace.loo_folds thresholds=(50,205); counted=False
```

P3／P7 核對 `quality=ok`、`seg_category='C2'`、曲率 `None` 的行為。P3 把 seg_index=12 的單列單獨送 validator 時，得到的是 index 不連續違規，因此不拿它作「契約 1 合格」的證據；P7 改用 seg_index=0 後 validator 回傳 `[]`。把該形狀加入 LOO 輸入時，`pace.timed_rows`／本模組報 `ValueError: ... an eligible row has no curvature_deg_per_km`，沒有輸出比較結果。這證明 schema／validator 本身沒有排除此形狀，但不裁決 CL-B1-12 與 AP-3／AC(4) 的語義優先關係，見 Q-DA-20-1。

P4 以三趟、`min_segments=1` 的小型合成案例重現 default 餘裕分支。P6 再以**正式設定的 16 趟、`min_segments=30`** 重現，排除「只在非正式參數才會發生」的疑慮：

- `ids=[f'T{101+i}' for i in range(16)]`。前五趟各 30 列，曲率均 10、quality 均 ok；`(length_m,moving_time_s)` 依序重複 `[(1000,100),(1000,100),(10000,10000)]` 十次；其餘十一趟各一列曲率 10 的 suspect；全部 short stop 為 0，其他欄位由 `seg()` 合成。
- `validate_derived_segments(rows)==[]`；`build_pace_table(...,pace_version='research-01',min_segments=30,built_at=NOW)` 的 header／categories／rows 通過契約 3。
- 五個 counted folds；header `margin_basis='default'`、`margin_coeff=0.2`。`conservative_count(loo_comparison(...),margin_coeff=header['margin_coeff'])` 得 `n_trips=5`、`n_within=0`、`by_construction=True`，note 仍含 **`The margin coefficient is derived from the leave-one-trip-out residuals`**。見 R1-20-02。

P5 以六趟合成 holdout、原始 pace training rows 與研究表核對五組的全部預測／actual，**232 個 group-value checks** 通過；再分 all／familiar（三趟）／unfamiliar（三趟），以另寫的 arithmetic mean 計算 MAE／MAPE／signed error／optimistic counts，**280 個 metric checks** 通過；不足三趟的子格僅有 `n_trips`。四份輸入深拷貝前後相同。沒有使用真實行程或地標。

## 4. Findings

### R1-20-01 — 沒有 timed row 的留出行程，其有效訓練折缺少 M1 配速與門檻

- **Severity：Medium；blocking。Owner：#20 Executor。**
- **契約**：SPEC-E1 §6.4 AC(1) 要求「每一折」的 M1 配速、停等比例與 `category_scheme` 等於同折、同 `min_segments` 的 `pace.build_pace_table` 結果；AP-4 亦要求每折重建。AC(4) 明定整趟沒有可計時路段是支援的未比較情形，沒有把這種折從 AC(1) 排除。
- **證據**：`metrics.py:196` 在 `not held` 時先設原因，只有 `else` 的 `metrics.py:202` 才建表，造成 `metrics.py:148`／149 初始化的 `category_scheme`、`pace` 保持 `None`。P2 的訓練集有合法配速與停等比例，直接建表／`loo_folds` 都有門檻，本模組卻不保留它們。`test_e1_metrics.py:236` 的 AC(1) 測試只有每趟都有 timed row 的資料；`test_e1_metrics.py:337` 的全 untimed 測試只驗未比較與排除數，漏核對同折 M1。
- **影響**：AC(1) 的全折一致性不成立；逐折 evidence 在一種明定支援的情形缺失。這不是要求該趟進入誤差彙總，也不是要求訓練集完全無 timed row 時憑空建立配速。
- **Required fix**：訓練折能建表時，仍建立並保留該折真正的 `category_scheme`、配速與停等比例；留出行程維持未比較與原原因。補涵蓋 P2 的合成回歸，逐折比較完整 M1，並保留 counted folds／residual／summary 行為。更新 worklog 的 AC(1) evidence。

### R1-20-02 — default 餘裕仍被輸出描述成由 LOO 殘差導出

- **Severity：Medium；blocking（H-3）。Owner：#20 Executor；AP-7 的完整措辭另需 DA 釐清，見 Q-DA-20-2。**
- **契約**：SPEC-E1 §2 明確引用 `DESIGN.md` §6.1 的餘裕規則；`DESIGN.md:593` 說 counted folds 少於八時 0.20 是預設值，**不是由資料得出**。H-3 §5 要求每項狀態／來源陳述可對應 evidence。§6.4(d) 的「依建構方式」標記不授權把 default 來源寫成殘差。
- **證據**：`metrics.py:68` 的 `AP7_NOTE_PACE` 無條件宣稱係數由同批 LOO 殘差導出；`metrics.py:368`／369 只以 dataset 決定 note，介面沒有取得或區別 `margin_basis`。P6 在 16 趟／30 段門檻、合法研究表上重現：五折計入、default 0.20、零趟 within，仍輸出 derived-from-residuals 的文字。既有 `pace/table.py:186` 明確走 default 分支。`worklog/issue-20.md:48` 已承認 default 不是由殘差導出，但輸出仍如此陳述；現有 AP-7 tests 只驗計數／標記／禁詞，沒有測真實建表流程的 default 分支。
- **影響**：描述性計數的算式本身正確，但來源說明與所用研究表不符，會傳遞給後續報告。H-3 的實驗誠信是本票範圍，不能以文字格式留給 E1-7 為由忽略已存在的錯誤陳述。
- **Required fix**：讓純函式的 AP-7 說明如實區分或明確限定 residual rule 與 default，不能在 default 時仍斷言「由殘差導出」；保留所要求的標記及非獨立檢查／描述性限制，不改 `pace` 的餘裕算法。加入 P6 與 `loo_rule` 的實際建表合成測試並更新說明／worklog。AP-7「最多兩趟」與 default 的適用範圍先依 Q-DA-20-2 route，不由 Executor 自行創設新保證。

沒有其他 non-blocking findings；上列兩項都不是 deferred disposition。

## 5. AC、範圍與 concerns 的逐項結論

| 要求 | 判定與 evidence |
| --- | --- |
| AC(1)，AP-4：逐折 M1／停等／門檻與同 `min_segments` 建表一致 | **FAIL：R1-20-01**。已有 timed row 的折通過參數化 tests 與 P1；P2 證明全 untimed 留出折不符合「每一折」。 |
| AC(2)：counted folds 與 residual ≤1e-9 | **PASS（合成 evidence）**。原測試 `test_ac2_counted_folds_and_ride_residuals_equal_loo_folds` 八組參數、混合 counted／uncounted cases；P1 再驗 200 folds，最大 residual 差 0.0。P2 的 counted=False 仍相同。 |
| AC(3)，AP-5／AP-6：B0／B1／R 與指標；B0 不受 `min_segments` 影響 | **PASS（合成 evidence）**。原手算 tests（`test_ac3_b0_b1_r_on_a_hand_computed_case`、`test_ac3_mae_mape_and_mean_signed_error_on_a_hand_computed_case`、`test_ac3_b0_does_not_depend_on_min_segments`）；P1／P5 獨立 oracle。v0 為不加權中位數，v1 含 short stops，R 用全訓練集 rho；M1 取表中兩位小數速度。 |
| (a)(b) 的 M1 moving／riding、actual 與 all／C1／C2+C3／C2／C3 | **PASS（除 R1-20-01 的折 metadata）**。`metrics.py:103`／110–127 逐組同範圍加總；原分組測試、P1／P5 同時核對每項預測與 actual。 |
| AC(4)，AP-3：suspect／invalid／null curvature 同時排除兩端；全 untimed 未比較 | **符合 ingest 產生的 null/null 形狀；classified/null 形狀待 DA**。四個 AC(4) 排除／全 untimed tests 通過，含長度比例；P2 重現未比較。不可把 Q-DA-20-1 未裁決的一般化讀法標成 PASS。 |
| AC(5)：holdout 用 research 表與 scheme 還原；缺配速未比較；角色混入報錯 | **PASS（合成 evidence）**。`test_ac5_*`、五個 `test_holdout_refuses_*`；P5 額外核對全部組。錯誤 scheme（含錯版本、小數、負號、尾端換行）報錯；不用衍生列原類別分類；缺任何用到的類別整趟不比較；pace／holdout 混入拒絕。 |
| (c)，AP-6：同一 trip set 的兩種比較與未比較原因 | **PASS（合成 evidence）**。`test_all_models_are_compared_on_the_same_trips`、`metrics.py:302`／321；沒有以 B0 的額外可用行程擴張分母。 |
| (c)：排除段數與長度比例中位數、熟悉度分層 | **PASS（合成 evidence）**。原手算排除數、AC(4)、familiarity tests、P5；以 compared trips 作層級彙總，無法分類的 excluded rows 不硬分入 C1～C3。 |
| AC(6)，AP-9：2 趟僅 count，3 趟有 errors | **PASS（合成 evidence）**。`test_ac6_*` 與 P5；少於三趟不輸出 MAE／MAPE／signed error／optimistic count／excluded aggregates／AP-7 n_within。資料集與說明等 metadata 不是新誤差指標。 |
| (d)，AP-7：實際 ≤ M1 ride ×(1+margin)、建構標記 | **計數與 ≤ 邊界 PASS；來源文字 FAIL：R1-20-02；最多兩趟文字的 default 適用待 DA**。原 `test_ap7_*`、P4／P6；holdout 為 descriptive、by_construction=False；不計未比較趟。 |
| AC(7)，AP-10：H1 | **PASS（合成 evidence）**。相等不支持、嚴格小於支持、二趟 insufficient；只用 pace LOO／moving／C2+C3 的同趟集合，holdout 明確拒絕；原 `test_ac7_*` 亦驗較大值、不用 ride／all；note 揭露開發數字與污染。 |
| AC(8) 與排除：純函式、不匯入 GPX reader／routing／開檔函式 | **PASS**。完整 source、三個 AC(8) tests、P1～P7 的封鎖檢查；輸入不變。沒有 I/O、geometry、regression、LightGBM 或既有模組變更。 |

| Executor concern | 獨立判斷與 disposition／authority |
| --- | --- |
| C-20-1 | **需要 DA，Q-DA-20-1**。不能只憑「ingest 平常不產生」消除 AP-3／AC(4) 與指定 `pace.timed_rows` 行為的文字差異。 |
| C-20-2 | **在契約內**。AP-3 的「每一層另報告」、§6.4(c)「同一組行程」、AP-9「只列趟數」足以支持 D-20-5／6：excluded aggregates 用 compared trips、按 familiarity 層；小格不額外列樂觀／排除／within 數值。沒有需要 reviewer 補定的 threshold；後續若要求不同母體或放寬 small-cell，才交 DA。 |
| C-20-3 | **在契約內**。五項 fail-closed 檢查由研究表契約、同來源訓練集、IS-2 的固定 ingest、角色隔離導出；合法已核對輸入不會被拒絕。S34／SB2-T10 的 research/user 分離有測試，沒有把 FM-4 白名單搬入此介面。 |
| C-20-4 | **對本票宣告輸入在契約內**。API 要求 caller 提供 familiar／unfamiliar，缺漏或 null 明確報錯且不補值；不提供 labels 則僅 all 層。E1-5 沒有參考軌跡的 null 如何由 E1-7 呈現，是後續整合語義，若會到達 report，由 DA／#21、#23 承接；本 record 沒有把 null 改稱 unfamiliar，也不宣告該整合已驗證。 |
| C-20-5 | **HOW，在契約內**。沒有新增 `__init__.py` 不違反要求，測試的檔案載入實際可用；不要求本票創建 package layout。#21／#23 的載入與 RE-7 整合留給其實作及 SIA，不以本票測試通過代替。 |

### Q-DA-20-1 — AP-3／AC(4) 與 `pace.timed_rows` 對 classified/null 的處理

**Required authority = Design Authority。** `derivation-spec-e1.md:62`／AC(4) 可以讀成「任何 null curvature 都排除、其他行程繼續比較」；同一 Spec 指定 `pace.timed_rows` 與不得修改既有 pace，而 CL-B1-12 §3.3／`pace/table.py:86` 對 quality ok 且 category 有值的 null curvature 要明確報錯。`ingest/segments.py:201` 確實讓正常產出曲率與類別同為 null，但 P7 證明目前契約 1 validator 沒有禁止不一致形狀。請 DA 寫明 E1 接受的輸入 domain，以及這種形狀是拒絕、略過或上游先拒絕；並說明 AC(4) 的證據要求。這是具體的 contract ambiguity，依治理 §4.2 route，**不列為 implementation blocking finding，不由本 reviewer 選讀法**。

### Q-DA-20-2 — AP-7 的「最多兩趟」與既有 default 分支

**Required authority = Design Authority。** AP-7（Spec 第 66 行）要求報告「依建構方式最多兩趟不成立」，而所引用 DESIGN §6.1／`pace.margin_from_residuals` 在 counted folds 少於八時使用 default 0.20，沒有該性質。P6 顯示即使 16 趟與 min_segments=30 也會有五趟不成立；這些只是反例數字，沒有任何真實成效含義。請 DA 明定 AP-7 敘述對 default 的適用限制與 #20／#23 的說明責任。R1-20-02 只要求消除已知錯誤的來源斷言，不授權改餘裕算法、放寬 H-3 或自行補一個最多兩趟保證。

## 6. 共通 evidence E-1～E-7 與 H-3 最低檢查

| Evidence | 結論 |
| --- | --- |
| E-1 | worklog §6 E-1 有完整 pytest 輸出（`3200 passed in 85.22s`）；本 reviewer 兩次重跑均 3200 passed、exit 0，沒有 xfail／skip markers。Executor 過往執行的 wall time 不冒充本次結果。 |
| E-2 | worklog §6 E-2 逐條對應 AC(1)～(8)、另列 AP-7／familiarity。映射存在，但 AC(1) 的 coverage 不足（R1-20-01）；AC(4) 的泛稱待 Q-DA-20-1；AP-7 default wording 缺驗證（R1-20-02）。不能因表中都寫 PASS 就視為充分 evidence。 |
| E-3 | 讀過新增 tests 的全部資料生成：invented T1xx／T2xx、固定 seed 與手算常數；沒有 GPX、座標、真實代號對應或真實騎乘時間，沒有尋找 holdout hash preimage。NOW 僅是合成建表用 timestamp。沒有公開地標座標需追源。worklog §6 E-3 說明來源。 |
| E-4 | 新 tests 的 autouse `no_network`（`test_e1_metrics.py:38`）替換 socket／create_connection；純函式沒有傳輸呼叫。Reviewer probes 亦封鎖 network。全套測試通過；沒有執行任何真實外部請求。 |
| E-5 | diff 沒有改既有 tests；兩次全套測試包含 `test_integration_b1.py`／`test_integration_r1.py`，均通過。 |
| E-6 | worklog §6 E-6 有 H-3 self-verification 與突變清單；本 reviewer 另依 H-3 §5 檢查並取得 P1～P7，沒有用 Executor self-verification 代替 independent audit。原 32 個突變的獨立重現範圍見 NV-3。 |
| E-7 | source／tests／worklog 沒有把保守估計當 P90、percentile 或 coverage claim，沒有個人配速勝過 Google Maps／一般導航的主張，沒有 threshold 已驗證宣稱，沒有把 C2／Spike／合成反例數字當 E1 Lite 結果。AP-7 default 的來源誠信仍有 R1-20-02，不能把禁詞檢查通過當作 H-3 全部 PASS。 |

H-3 §5 的逐項結論：

1. **結果與狀態對應 evidence**：pytest、公式、正常／失敗分支均由本次執行核對；兩項 blocking 不因原 worklog PASS 消失。Default 來源斷言不符 evidence（R1-20-02）；真實數字維持 NOT RUN／NOT VERIFIED。
2. **保留隔離／凍結前路徑**：新增模組不開任何檔，無在凍結前讀保留 GPX 的路徑；LOO 拒絕選用非 pace 的 trip_ids，建表直接使用既有 pace 的角色檢查。Holdout 函式驗證角色、集合與 ingest；只把 holdout 列的複本交給 `timed_rows` 作 eligibility 檢查，不傳入任何 `build_pace_table`／`loo_folds` 或 baseline training。未修改原始角色，沒有 holdout 進配速表。
3. **技術檢查／預覽／Spike 與正式結果區分**：程式第 24 行與 tests 第 4–6 行、worklog 都說明 synthetic 非 E1 Lite 結果。P1～P7 同樣明示；沒有執行 E1 Lite、C2 或其他 experiments 腳本，沒有聲稱完成任何真實凍結 gate。
4. **用語與能力限制**：否定 percentile／coverage 保證；H1 note 揭露開發資料、C2 預覽、停等／ingest 調整與 holdout 污染；沒有 Google Maps／navigation 優越宣稱，沒有將任何啟發式 threshold 當成已驗證。唯一已發現的來源說明缺陷為 R1-20-02。

## 7. NOT VERIFIED 與後續 authority

| ID | 未驗證事項／原因 | Required authority／owner |
| --- | --- | --- |
| NV-1 | 本次 Primary 的完整 runtime binding、rollout 存取核對、record 作者／SHA-256 的 dispatcher 核對；本 subject 尚無本次 R1 dispatch 事件，不能虛構事件編號或引用事件 22 當成 R1。沒有讀 worktree 外 session 檔。 | **dispatcher／Orchestrator**，依 Bindings §3.3 新增本次 R1 dispatch／binding event；本 record 可由該事件引用，原樣保存。未核對前不宣告正式 audit closure。 |
| NV-2 | 真實 16／4 趟角色、來源檔與保留清單 hash、資料範圍、真實 pace／margin／thresholds、12/5 凍結與成效：需讀私有資料或正式執行，本次沒有授權亦不取得。所有正式 E1 Lite 數字 **NOT RUN**；真實資料事實 **NOT VERIFIED**。 | **acceptor**（RB-7、OC-1 §4.2；SPEC-E1 G-4～G-11／G-13、W-E1-RUN）。 |
| NV-3 | Executor 聲稱的 32 個突變均被捕捉：腳本在其 scratchpad，不是本 worktree 的 tracked artifact，未取得／未重跑。Run record 事件 22 與 worklog 確有該主張；本次 evidence 是原測試重跑與獨立 probes，沒有宣稱重現 32 mutations。 | Executor 為原始 evidence owner；若要正式依賴該 mutation 結果，由 Orchestrator 取得可引用的原始 evidence。不是本票額外 AC，也不單獨阻擋。 |
| NV-4 | 派工 Issue body 的聲明 hash `2185ea4e0ffb454ed6742e52dadf32fa4d6bd4dd614a71fac5f23abdc530194e` 與 run record §4 一致，§6.0／§6.4 的可見條款已逐項核對；未取得原始 Issue bytes，從 Spec 重組的換行變體不能重現 hash。這不證明提供的 Issue 有異動，也不能宣稱完成獨立 byte hash 驗證。 | dispatcher 保留建立時原始 body 的責任；需要 byte-level 對照時提供離線原始 evidence。本次不呼叫 GitHub／網路，不把它新增成 implementation defect。 |
| Q-DA-20-1／Q-DA-20-2 | classified/null 的 AC(4) 適用，及 AP-7 最多兩趟在 default 的限制，尚無針對本問題的 DA record。 | **Design Authority**。依治理 §4.2 的 routing signal；不把語義未定偽裝成 implementation finding。 |

本次未讀取、列出或搜尋私有資料、憑證或 worktree 外路徑；未執行 experiments 目錄下的腳本入口，僅在 pytest 與記憶體 probes 中載入指定純函式；沒有網路、stage、commit、push 或其他檔案修改。下一步由 Orchestrator route DA 問題並派 Executor 對兩項 blocking 作 targeted correction，之後 R2 只核對 closure 與直接回歸；本 record 不授權或代作設計裁決。

Verdict: BLOCKING
