# Issue #21 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受的 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-E1 v1（`decisions/derivation-spec-e1.md` §4、§6.0、§6.5、§13）及 R-21-1～R-21-4 → Issue #21 |
| Subject | 此專用 worktree 的 detached HEAD `8ad3b24b22fa46e8b79bc6658c08f762bfaec0c2`；BASE `86d5f1421325e867ad240cc86af77c01b35c2e57` |
| Audit kind | **Ticket independent audit, R1, cycle 1；not a Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Project Bindings m3 O-6） |
| 日期 | 2026-11-19 |
| 受審範圍 | E1-5 (a)～(f)、AC(1)～(7)、E-1～E-7、H-2／H-3；包含 DA 在 R1 前裁決的 CL-E1-15～17，及 CL-E1-8／R-21-1 |

## Independence 與 model evidence

| Assurance | 本次的滿足方式與證據界線 |
| --- | --- |
| Independent context | 本次為 fresh Codex thread，只有派工 pack 與專案指示，未繼承 Executor 對話。自行閱讀原始碼、契約、diff、git history 與測試；worklog 的結論均視為待驗證主張。沒有派 subagent 或讓 Executor 代審。 |
| Verifiable binding | 依 Bindings §3.3，由 dispatcher 在 `run/run-20261118-oc1-run3.md` §6 的「派 #21 cycle 1 R1（Codex，fresh）」事件記錄本次 session／rollout、全部 `turn_context` 的 model／effort／sandbox 集合、存取核對與 record hash。**本 subject 的 run record 最後一個事件是 42（第 124 行），尚無本次 R1 dispatch event 或完成後 binding 欄位**；不能冒稱事件 40～42 是本次 R1 的 binding。見 NV-1，須由 dispatcher 補記並核對後才採用本 record 作正式 gate evidence。 |
| Autonomous access | 自行在此 worktree 讀取必要 tracked files、`git diff 86d5f14..8ad3b24`、git log，並使用 PATH 上的 `python` 執行兩次完整 pytest 與記憶體內合成探測。不使用 main checkout 或 worktree 外的檔案；沒有讀取、列出或搜尋私人資料或憑證。 |
| Self-written record | 本檔由本次 Codex 自行寫入，沒有修改實作、測試、契約、worklog 或 run record，沒有 stage／commit。Dispatcher 須核對 worktree 只有本新增檔，原樣轉錄並核對 SHA-256（Bindings §3.3）。 |
| Models／diversity | **Executor：`claude-opus-5-5`／`high`**，由 run record §6 事件 40、42（第 122、124 行）記錄對 agentId `a5b48e7c14b6b5c08` 全部 assistant 訊息的核對。**Primary：本次為 Codex**；run record 第 30 行及 Bindings 的宣告 mapping 是 `gpt-6.1-sol`／`high`，但本次實際 model／effort 尚無 worktree 內的 dispatcher binding evidence，不能以宣告代替觀測，列 NV-1。**no model diversity claim**；Bindings §5 也未宣告 diversity 關係。 |

## 契約、subject 與閱讀範圍

依據 `CLAUDE.md`、Project Bindings m3（尤其 §3.3、§4、§5、§7）、`.claude/agents/gov-primary-reviewer.md`，以及生效 package 的治理 §2.3、§3.8、§4.1～§4.7、impl-default v2 §6～§7、orch-default v2.2 §6～§7 執行。最終 verdict 的字樣依本次明確派工使用 `Verdict: PASS/BLOCKING`。

閱讀 OC-1（AB-10、AB-11、AB-13、§4.2），SPEC-E1 §4 的 AP-3、AP-8、AP-9、RE-2、RE-3、RE-5～RE-8，§6.0、§6.5 與 §13 CL-E1-1～17；`decision-20261119-issue20-qda.md`（特別是第 109～113 行 R-21-1）、`decision-20261119-issue20-qda2-escalated.md` 的相關影響、`decision-20261119-issue21-qda.md`，以及高風險 record §5。CL-E1-1～7、11～14 的檔案／JSON／凍結規則沒有在此純函式中新增適用的 I/O；CL-E1-9／10 沒有要求 #21 執行 AP-7 計數。

程式原始材料為 `experiments/e1_lite/geometry.py` 全文、`tests/test_e1_geometry.py` 全文、E1-4 `metrics.py` 的預測與取列實作、`ingest/segments.py` 的 cleaning／trimming／build_rows／to_public、`pace/table.py` 的 timed_rows、`DESIGN.md` §5、§6.2；另讀 `pyproject.toml`、`tests/conftest.py`、#21 worklog 與 run record 相關段落。只讀其他模組，沒有執行任何 `experiments/` 腳本；授權的 geometry 函式及其 E1-4／ingest／pace 依賴只以合成資料在記憶體中呼叫。

`git log --oneline 86d5f14..8ad3b24` 確認八個 commits：`06c63a2`、`5972951`、`88f5ed5`、`f29306a`、`aec9ca2`、`1a8637a`、`88f0cec`、`8ad3b24`。完整 diff 為 1934 行，只有六個檔案：geometry、新增 geometry tests、#21 worklog、#21 DA decision、SPEC-E1 §13 append 與 run record。後四者都在 record-only paths。`metrics.py`、`src/`、其他既有測試與 `DESIGN.md` 沒有 delta。

以 `git show <HEAD>:<path>` 的原始 bytes 重算 SHA-256，與 worklog／run record 相符：

| 檔案 | SHA-256 |
| --- | --- |
| `experiments/e1_lite/geometry.py` | `33eb6002fbec40c7d073e1cc2b5fe3c2ea0c7ca07f4e29bdd802f130a00d3c66` |
| `tests/test_e1_geometry.py` | `749b889be13b4c31e2a92fe7f39206e20c69b38d1489d1ff46560eb7f76380d3` |
| `decisions/decision-20261119-issue21-qda.md` | `b23bae9180adaf593990e67b813450b909aff82f4b1d952468f94396cf28d13e` |

## 親自執行的檢查

所有 shell commands 的工作目錄均為此 worktree。沒有直接使用虛擬環境的 executable 路徑，也沒有更改 `PYTEST_DEBUG_TEMPROOT`。

| Command／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`；`git status --short`（開始時） | HEAD 等於上列 subject；status 空白。 |
| `Get-Command python`；讀取 `PYTEST_DEBUG_TEMPROOT` 環境值 | Python 指向此 worktree 內的 Python；pytest temporary root 在此 worktree 內，未覆寫。 |
| `git log --oneline 86d5f14..8ad3b24`；`git diff --stat 86d5f14..8ad3b24`；`git diff 86d5f14..8ad3b24` | 與上述八個 commits／六檔範圍相符。完整 diff 經 stdin Python 的 subprocess 讀取，程式與測試另逐行閱讀，兩份契約／run 的 delta 另行檢視。 |
| `git diff --check 86d5f14..8ad3b24` | exit 0，無 whitespace error。 |
| `python -m pytest -q` | exit 0；**3433 passed in 103.28s (0:01:43)**。 |
| `python -m pytest -q -rxX` | exit 0；**3433 passed in 94.71s (0:01:34)**；沒有 xfail／xpass 摘要，也沒有 skipped 測試。 |
| `rg -n 'xfail\|pytest\.mark\.skip\|pytest\.skip\|importorskip' tests/`（以 regex alternation 執行） | 0 筆（rg exit 1）。另以較寬的 `xfail\|skip` 搜尋只有兩處英文敘述，不是標記。 |
| `python -B -`：對 `tests/` 全部 `.py` 解析 AST，檢查 skip／skipif／xfail／importorskip 的 Attribute 與 ImportFrom | `TEST_SKIP_XFAIL_AST_REFERENCES: 0`。與實際兩次全部通過的計數一致。 |
| `python -B -`：從 `git ls-files --cached -z` 回傳的 tracked path 字串在記憶體中檢查 release-gate 禁止路徑，只輸出數量 | `H2_TRACKED_FORBIDDEN_COUNT: 0`。沒有讀取或列出禁止路徑的內容。 |
| `git diff 06c63a2..1a8637a -- experiments/e1_lite/geometry.py tests/test_e1_geometry.py`；`python -B -` 去掉 module／function／class docstrings 後比較 geometry AST | 說明文字外 AST 完全相同，符合 R-21-2 的行為不改限制。 |
| `git diff 86d5f14..8ad3b24 -- experiments/e1_lite/metrics.py` | 空白，未修改 E1-4。 |
| `Get-Content -Encoding utf8` 與限定路徑的 `rg -n` | 用於上述契約、角色、run／worklog、原始碼、測試、設定的閱讀與行號核對。首次 PowerShell 預設解碼不正確，已以 UTF-8 重讀；不以錯碼內容作判斷。 |
| `python -B -`：由 SPEC §6.0、§6.5 及引用行重建 Issue body，再計算 SHA-256 | 重建的 LF／CRLF 與分隔／EOF 換行版本未重現派工提供的 hash；這不是原始 Issue body bytes 的核對，不據此主張 Issue 有變更。見 NV-4。 |

完整 pytest 輸出均為進度點直到 `[100%]`，沒有 failure、error、warning 或 skip／xfail 區塊；本次兩個 summary 如上。worklog §6 E-1 與 §10.4 也有 Executor 各次完整輸出，本次重跑結果支持其通過主張。E1-5 新測試有 55 個案例（原 54 加 R-21-3 一例）；兩次完整 suite 均包含它們與 B1／R1 integration tests。

### 額外的獨立合成探測

以 PowerShell here-string 傳給 `python -B -`，只把此 worktree 的 `src` 與 `experiments/e1_lite` 加到 import path、匯入 geometry，未建立探測檔案。使用自行編寫的直線／折返公式、2040 年的合成時鐘與虛構代號，**未使用測試檔的 helpers**；第一組探測另把 `socket.socket`／`socket.create_connection` 設為拋出錯誤。以下均有 assertion，command exit 0：

```text
PROBE_AP8: 99/200 -> 49 unfamiliar; 199/200 -> 99 familiar; 200/200 -> 100
PROBE_ROUND_MUTATION: caught differing 49 -> 50; restored entirely in memory
PROBE_SELECTION: both examples, all 48 permutations pass
PROBE_MATCH: 100/100, reverse, 95/95, 90/90, 100/90 pass
PROBE_TRIM_ZERO: exact public rows, moving sum, short-stop sum and ride sum agree
PROBE_SUSPECT_END_TO_END: actual GPS jump -> untimed -> no engine/M1 comparison
PROBE_R21_1: schema-valid eligible/null curvature errors on pace and holdout
ALL_INDEPENDENT_PROBES: PASS; no file writes; synthetic only; not an E1 Lite result
PROBE_LANDMARKS: 300 m closest index 500; 301 m none; 2.1 km two; 1.9 km one
PROBE_MATCH_RADIUS: 119.9 m in; 120.1 m out; source comparison is inclusive <=120 m
```

構造與核對方式：

- AP-8：每 10 m 一點的 19950 m 直線，參考覆蓋到 9800／19800／19950 m，得到上述 200 點的計數。把 `_whole_pct` **僅在記憶體中**換為 `round(100*part/total)`，99/200 的結果變成 50／familiar，與契約期望 49／unfamiliar 不符；隨即恢復並再斷言 49。沒有修改磁碟上的模組。
- RE-3：對兩個契約範例各枚舉四個 passes 的 24 種輸入排列，全部得到指定結果。
- RE-5：1950 m 子軌跡產生 20 個樣點；直線、反向、轉離到 200 m／300 m、提前結束的路線分別核對兩側樣點計數與 `matched`，包括 19/20、18/20 及一側 100% 而另一側 90%。另以 119.9／120.1 m 平行線探測半徑兩側。
- RE-6：16000 m 合成直線中插入 60 秒停留，凍結參數取 `trim_m=0`；`segment_rows` 的全部 public rows 與同參數整趟 `build_rows` 完全相等，Σ moving、Σ short stop（60）、Σ ride 相等。再加入 3 km GPS jump，經真實 cleaning／rows／match／comparison，得到 `suspect`、不可計時、`compared=False`、`errors=None`。
- R-21-1：手製通過 `validate_derived_segments` 的 `ok`＋`C1`＋null curvature 列，pace／holdout 都由同一個 `_timed` 路徑拋出 curvature `ValueError`，沒有部分結果。
- RE-2：直線旁距離 300／301 m 的虛構地標，300 m 的浮點表示向內調到不超過門檻；最近點 index 500。兩個 U-turn 令相鄰接近區間間距為 2100／1900 m，分別得到兩次／一次經過。

以上數字只用於驗證函式，**不是 E1 Lite 結果**。

## Acceptance criteria 與範圍 (f) 的結論

下列測試名稱均在 `tests/test_e1_geometry.py`，且在兩次完整 pytest 中實際通過。原始碼行號指本次 HEAD 的 `geometry.py`。

| 條款 | 核對與 evidence | 判定 |
| --- | --- | --- |
| AC(1)、AP-8 | 第 233～264 行；`test_ac1_the_same_track_is_100_percent_and_familiar`、`test_ac1_a_parallel_track_200_m_away_is_0_percent`、`test_ac1_a_run_of_two_near_samples_does_not_count_and_three_do`、`test_ac1_the_same_track_in_reverse_is_100_percent`、`test_ac1_no_reference_trip_is_null`、`test_ac1_the_result_is_a_whole_percentage`、`test_ac1_50_percent_is_familiar_and_49_unfamiliar`（測試第 131～174 行）。相同 100%、200 m 平行 0%、連續 2 點不計／3 點計、反向 100%、空 reference 為 null、整數及 50／49 的分類均成立。100 m 取樣及距 reference **軌跡點** ≤50 m，連續 run 最後一段也結算；49.9／50.1 m 另有測試。 | PASS |
| CL-E1-15／AC(1) 的 floor | 第 227～230、262～263 行是整數 `100*part//total` 與 `>=50`；`test_overlap_pct_drops_the_fraction`、`test_overlap_pct_is_100_only_when_every_sample_is_near`（測試第 177、185 行）及獨立合成探測：99/200→49、不熟悉；199/200→99；全部接近才為 100。 | PASS |
| AC(2)、RE-2 | 第 284～313 行；`test_ac2_within_300_m_is_a_pass_at_the_closest_point`、`test_ac2_301_m_is_not_a_pass`、參數化的 `test_ac2_two_approaches_2_1_km_apart_are_two_passes_and_1_9_km_one`（測試第 209～245 行）。300 m inclusive、取最近點、301 m out、2.1 km 兩次／1.9 km 一次。分次條件是兩次接近的 within-300-m 區間之間沿線距離 **>2000 m**。 | PASS |
| AC(3)、RE-3 | 第 317～349 行；測試第 267～311 行的 `test_ac3_*`。A0、B10、C16、D40→A-C、C-D；A0、B5、A10、C30→B-C；15 km inclusive，14.9999 km 不成段；從 j 接續、重複地標即放棄該 i；地標清單亂序與同 index 的名稱排序有測試。另獨立驗證全部 48 個排列。 | PASS |
| AC(4)、RE-5 | 第 370～406 行；測試第 330～385 行的 `test_ac4_*`。相同線兩側 20/20；同向相符，反向即使兩側 100% 也不符；一端偏離 300 m 為 18/20、不符；兩側恰 19/20＝95% 相符；單側達標不夠；最近的起／終點樣點必須嚴格先後，out-and-back 相等不成立。半徑為 ≤120 m，取樣 100 m。 | PASS |
| AC(5)、AP-3、RE-6 | 第 410～447 行；測試第 422～493 行的 `test_ac5_*`。whole／subtrack 的 moving、short stop、ride sums 相等；spy 證明只改 `trim_m` 為 0，其餘 frozen params 不變；GPS jump 與 ridden recording gap 都產生 `suspect`／未比較；子軌跡含兩端。另獨立以原本就 trim=0 的整趟核對，以及實際 suspect 的完整 comparison 路徑核對。 | PASS |
| AC(6)、H-2 | 第 250、313、346、403、440、488 行的 result dict 與 `to_public`；`test_ac6_no_output_carries_a_coordinate`、`test_ac6_the_output_keys_are_names_numbers_and_reasons`（測試第 694～734 行）遞迴檢查結果鍵、葉值型別、無輸入座標值與無時間欄位。六項 (a)～(f) 的結果不含點／經緯度；`TrimmedTrack` 是保留於記憶體供函式運算的輸入載體，不是被序列化的結果，沒有被嵌入結果。 | PASS |
| AC(7)、純函式／排除項目 | 第 39～49 行的 imports 及全部 call sites；三個 `test_ac7_*`（測試第 742～785 行）核對 AST allowlist、禁止 file／reader／network 名稱，以及封鎖 `builtins.open`、`io.open`、`Path.open` 後完整函式鏈成功。沒有匯入 `read_gpx`、file-opening function 或 routing client，沒有 network／GPX opening／engine fetch。 | PASS |
| 範圍 (f)、RE-7、RE-8 | 第 451～511 行呼叫 E1-4 `thresholds_from_scheme`、`_compare_trip`，只取 all 組 M1。`test_f_m1_is_e1_4s_prediction_for_a_pace_trip_and_a_holdout_trip`（測試第 647 行）用真實 E1-4 LOO／research-table 結果核對兩種 M1／實際時間；`test_f_errors_of_engine_and_m1_on_a_hand_computed_segment`（第 571 行）手算三類別、兩種時間及四個帶符號誤差 `(prediction-actual)/actual`。缺配速／無訓練表不比較，RE-5→6→7 的原因順序有測試。`metrics.py` 沒有變更。 | PASS |

## R-21-1～4、clarifications 與 Executor concerns

| 項目 | 本次判斷與處置 |
| --- | --- |
| R-21-1／CL-E1-8 | 第 410～413 行只經 `pace.timed_rows`；holdout 以複本改標、輸出仍保留原角色。測試第 513～543 行涵蓋 domain 內 suspect／invalid／unclassified 不比較、合格而 null curvature 是 error，且先證明列通過契約 1；`segment_comparison` 第 498 行重新核對。另獨立探測兩種角色的 domain-out rejection。符合，沒有自寫另一套資格條件。 |
| R-21-2 | docstring 引用 CL-E1-15／16，取整與分類行為不變；git diff 及移除 docstrings 後 AST equality 已親自核對。 |
| R-21-3 | 測試名稱／docstring 不再含 pending／Provisional；保留 99/200 斷言並新增 199/200。worklog §10.5 明列 `round(100 * part / total)` 突變；本次另以不改檔的記憶體突變確認 99/200 反例能區分 round 與 floor。 |
| R-21-4 | worklog D-21-5、E-2、Q-DA-21-1、C-21-3／4 與 §10 已更新；E-1 有修正後完整輸出。本次兩次重跑支持其新狀態。舊問題敘述標為歷史／原文，不把它當作目前未決契約。 |
| CL-E1-16／C-21-4 | #21 空 reference→null 維持，沒有自行新增第三層。#22 的空 trip_ids 先拒絕與 #23 的 null／缺漏先停止屬 R-22-7、R-23-12／13，由對應 Ticket 及 SIA 驗證，本 R1 沒有將其標 PASS。 |
| CL-E1-17／C-21-3 | 此模組只交付單段比較，同一 compared segment 同時具引擎與 M1 誤差；未比較段沒有 errors。少於三**趟**的彙總、資料集×時間定義的格及 R-23-14 屬 #23。此處沒有以段數替代趟數或自行加報表層。 |
| C-21-2(a) | 全部裁切後相鄰點的 haversine 累加符合「沿軌跡」字面，包含停等 GPS 漂移；沒有把 C1 moving_path 的先例擴成新契約。與 DA decision §4 一致。 |
| C-21-2(b) | RE-5 用點到折線距離；稀疏兩頂點路線仍能相符。局部投影是計算 HOW，沒有聲稱經真實資料驗證。與 DA decision §4 一致。 |
| C-21-5 | 只有有限且 >0 的 engine_time_s 可進 comparison；0、負數、NaN、infinity、bool 等被拒絕。RE-4 路線錯誤由 #23 直接記未比較，沒有要求 #21 取得引擎時間。 |
| C-21-6 | 從子軌跡第一點重跑 cleaning 符合 RE-6。近期速度 context 較短可能改變邊界 jitter 判定，是已記錄的近似，不另行重新設計；保留 raw span 也避免把中間 jump 清掉後遺失 suspect。 |
| C-21-7 | 呼叫 E1-4 內部 `_compare_trip` 符合範圍 (f)；沒有修改 closed module。對真正 LOO／holdout record 的對照測試提供介面變更的回歸防線。 |
| C-21-8 | 真實資料規模效能 NOT VERIFIED，required authority＝acceptor；合成測試時間不外推成正式執行時間。 |

以上 concerns 的處理與 `decision-20261119-issue21-qda.md` §4 一致。本次沒有發現新的 design ambiguity 或需要自行補寫的 requirement。`ridden_share_pct` 的產品實作／取整仍排除；CL-E1-15 不能代替 G-RTE derivation。

## E-1～E-7 與 H-2／H-3 最低核對

| 要求 | 本次核對結果 |
| --- | --- |
| E-1 | worklog §6／§10.4 有完整測試輸出；親跑兩個指定完整命令皆 3433 passed；沒有 skip／xfail。 |
| E-2 | worklog 第 138～146 行逐列 AC、R-21-1、範圍 (f) 對測試名稱與結果；本次逐讀測試與程式，而非只接受表格。 |
| E-3 | 新測試的 `pos`／`line`／`u_turn`／`curvy_trip`（第 61～94、224～228、400～415 行）以公式產生位置、合成時鐘產生時間、虛構代號產生 rows；無真實 GPX／家附近座標／行程對照；沒有公開地標座標須另外取來源。沒有嘗試匹配真實 holdout hash。worklog §6 E-3 的來源描述相符。 |
| E-4 | geometry test 的 autouse `no_network`（第 51～57 行）封鎖 socket；geometry／metrics 所走函式沒有傳輸層；本次獨立合成核心探測也封鎖 socket。沒有外部服務呼叫。 |
| E-5 | #21 新增測試而未修改其他既有測試；兩次 suite 包含 `test_integration_b1.py`、`test_integration_r1.py` 及原有 ingest／pace／routing tests，全部通過。 |
| E-6 | worklog 的 H-2／H-3 self-verification、突變表與 DA 後追加存在。對其可由本 worktree 證明的主張已獨立核對；47 種突變的逐次原始紀錄並未在此重跑，見 NV-3。 |
| E-7 | geometry 第 34～37 行明寫 heuristic thresholds、not validated、非 Google Maps／general navigation、非 whole-trip comparison、synthetic 非 E1 Lite 結果；第 426 行明寫 boundary stop approximation。worklog 正式 E1 標 NOT RUN，沒有準確度優越／百分位數／覆蓋率保證。相關 wording test 實際通過。 |
| H-2 §5：tracked paths／來源 | 禁止 tracked paths 數量 0；diff、tests、worklog 的位置／時間可追溯到合成公式。未見私有資料外洩的 evidence。未讀取私人資料來做「進一步確認」。 |
| H-2 §5：第三方／裁切／錨點 | geometry 無 I/O、無第三方請求。裁切重用 ingest；`test_trimmed_track_is_the_track_build_rows_cuts_into_segments` 與 AC(5) 測試覆蓋 frozen trimming。此 Ticket 沒有錨點代換或請求內容的變更，其產品驗收不在本 R1 擴張範圍。 |
| H-2 §5：輸出 | (a)～(f) 結果鍵與遞迴葉值檢查通過；不含座標／軌跡點／逐點時間。indices／along_m 是供本機呼叫端定位的數值；不等於授權公開逐趟地標順序或時間，寫出位置與公開彙總仍受 RE-9／AP-12 約束並由 #22／#23 負責。 |
| H-3 §5：結果與隔離 | 本次與 worklog 的測試 PASS 都有實際 pytest evidence。geometry 不開檔、不接觸 GPX、沒有凍結前開啟 holdout 的路徑；合成 holdout 只在記憶體用來驗證角色處理。正式 E1 Lite／E2、真實資料與 engine fetch 均未執行。 |
| H-3 §5：宣稱 | 沒有把 C2／Spike／合成測試數字寫成 E1 Lite 結果；未將 50 m／100 m／50% 或其餘 heuristic 描述為已驗證；引擎時間只按兩種實際時間並列，沒有宣稱相當於 Google Maps 或個人配速更準。 |

## Findings 與 NOT VERIFIED

**沒有 blocking 或 non-blocking finding。** 因而沒有 required implementation fix、deferral 或待延長本 cycle 的項目。以下是 evidence／授權界線，不冒充 implementation finding：

| ID | NOT VERIFIED／NOT RUN 項目、原因 | Required authority／owner 與處置 |
| --- | --- | --- |
| NV-1 | 本次實際 Codex model／effort／sandbox、完整 session 的存取核對與 record 原樣轉錄 hash，不能由 worktree 內尚未存在的 R1 dispatch binding 欄位證明。宣告 model 不等於觀測 model；本次未讀任何 worktree 外 rollout。 | **dispatcher／Orchestrator** 依 Bindings §3.3，在 `run/run-20261118-oc1-run3.md` §6 補本次 #21 c1 R1 event（現有最後事件為 42），核對後才採用作正式 audit gate；不符合 mapping 時依 Bindings 處理，不能以本 verdict 略過 binding。 |
| NV-2 | 真實騎乘上的熟悉度分布、路段數／route match、GPS 品質影響、真實規模效能（C-21-8）及真實 E1 Lite 結果 **NOT VERIFIED／NOT RUN**。需要私人資料及正式執行授權；本次沒有接觸。 | **acceptor**（RB-7、OC-1 §4.2、W-E1-RUN）。保持未驗證，不以合成數字替代。 |
| NV-3 | worklog §6 E-6／§10.5 的 46／47 種 mutation 全部被抓到之逐次原始輸出及 scratchpad script 不在此 worktree，故完整歷史 run **NOT VERIFIED**。本次已獨立重現必需的 round 突變可被區分，且完整 suite 通過；沒有宣稱重跑 47 種。 | **Executor／Orchestrator** 持有原始 evidence；資訊性界線，沒有新增 gate，也不需為此擴張本 R1 或修改原檔。 |
| NV-4 | pack 與 run record §4 都記錄 Issue body SHA-256 `777ebf4fcf3c63e2642d8f032ac36d8c040b145d28638df279126fafdb1682cf`。本次依 pack 原文審查其條款，與 SPEC §6.0／§6.5 語義對照一致；但沒有取得原始 body 檔 bytes，從 Spec 重建的格式版本沒有重現此 hash，因此**原始 bytes 的獨立 hash 核對 NOT VERIFIED**。沒有使用網路取得 Issue。 | **dispatcher／Orchestrator** 如需 bytes 層級核對，使用其保有的建立 Issue 原文檔離線核對；不需要讀私人資料。本項不是已證實的內容差異，沒有據此創造 blocking finding。 |

### 寫出後的 integrity 核對

`python -B -` 讀本 record、檢查最後一行，並核對 `git status --short` 只有 `?? docs/governance/records/audit/issue-21-c1-r1.md`。初次把 source／tests 的 worktree 原始 bytes 與前述 Git blob hash 直接比較時 assertion 失敗；後續查明此 worktree checkout 使用 CRLF（geometry 511 行、tests 799 行），將 CRLF 正規化為 LF 後兩檔皆與 `git show HEAD:<path>` 完全相同。`git diff HEAD -- experiments/e1_lite/geometry.py tests/test_e1_geometry.py` 為空，HEAD 未變，修正核對方式後 command exit 0：`FINAL_INTEGRITY: PASS; only new audit record, unchanged HEAD and source/tests`。這是 checkout 換行差異，不是修改原檔或測試失敗。

本 verdict 只涵蓋上述 subject 的 E1-5 Ticket 審查。#22／#23、SPEC-E1 SIA、DA phase acceptance、整個 OC-1 AB closure 與 release 仍依各自程序處理；本檔不代為宣告完成。

Verdict: PASS
