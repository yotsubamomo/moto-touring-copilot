# Issue #26 — cycle 1 / R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，accepted `873e37a`）→ SPEC-RTE v1（`decisions/derivation-spec-rte.md` §3、§4.1、§4.7、§4.10、§6.0、§6.3）→ Issue #26 |
| Subject | 本 dedicated worktree 的 detached HEAD `c84102156de7c412b6d2159b449478ac8e8042ed`；BASE `817f155c0e0fa7ae29eef492c82709ac6d1b8011`；implementation commit `516a0f449638901450b54cc8d727b0d1b621cb61` |
| Audit kind | Ticket independent audit，R1，cycle 1；**不是 Spec Integration Audit** |
| Role | `primary_reviewer`，Codex |
| 高風險類別 | H-2、H-3；適用 `decision-20261117-high-risk-categories.md` §5 |
| 日期 | 2026-11-19 |
| 結論 | 1 項 High / blocking finding（R1-26-01）；另有 Q-DA-26-1 契約衝突，須直接 route Design Authority。完整測試通過不消除這兩項問題 |

## 1. Assurance 與獨立性

| (a) Context independence：四項 properties | 本次滿足方式與證據界限 |
| --- | --- |
| Independent context | 本次為 fresh Codex thread，只取得本次 bounded pack 與 repo instructions，未繼承 Executor 對話、推理或先前 review。worklog 與 run record 的結論均作為待驗證主張 |
| Verifiable binding | 依 Bindings m3 O-6 的 dedicated-worktree 機制派工；全程 binding 與存取紀錄須由 dispatcher 核對後寫入 `run/run-20261118-oc1-run3.md` §6 的 **#26 R1 dispatch 事件**。本 HEAD 的事件止於 **78（#26 Executor）**，尚無本次 R1 dispatch / binding 列，不能把事件 75（#24 R1）或 78 當成本次證據。此項最終核對為 **NOT VERIFIED（NV-1）**，不虛構事件號或 rollout 觀測 |
| Autonomous access | 自行讀取本 worktree 的契約、原始碼、測試、git 歷史及完整 diff；自行跑兩次完整 pytest、三種必要突變與合成反例。沒有請 Executor 代查或派 subagent |
| Self-written record | 本檔由本 Codex Reviewer 自行寫入；唯一允許新增的檔案即本檔。dispatcher 須依 O-6 核對本次 rollout、worktree status 及原樣回收檔案的 SHA-256，不得改寫本 record |

| (b) 實際 model 與 diversity | 證據 |
| --- | --- |
| Executor | run record §6 **事件 78**（`:175`）：`gov-executor`，agentId `a7e73a6bdba7423be`；dispatcher 觀測 (`claude-opus-5-5`, `high`) 共 83 則、集合單一且符合 mapping。未存取該 record 引用的 worktree 外 transcript |
| Primary | 本次執行者為 **Codex**。run record §1 指定的 O-6 mapping 是 `gpt-6.1-sol` / `high`；但本次實際 model / effort / sandbox 的完整觀測尚待 dispatcher 的本次 dispatch 事件，不能把指定 mapping 寫成已觀測結果（NV-1） |
| Diversity | **no model diversity claim**；Bindings §5 本來就未宣告 diversity 關係，且本次 Primary binding 尚未完成 dispatcher 核對 |

本 record 的審查判斷與 dispatcher 的 binding 核對是不同證據；未完成 NV-1 前不得宣稱本次 formal audit binding 已通過。

## 2. Finding

### R1-26-01 — 軌跡點屬性讀取的例外可把座標直接傳出 API

- **Severity：High；blocking。Owner：Issue #26 Executor。** 類別 H-2。
- **契約依據：** SPEC-RTE DD-RTE-3（`derivation-spec-rte.md:72`）要求例外訊息不含任何座標值、軌跡點或檔案路徑；RS-1（`:128`）允許任何有 `lat`、`lon` 的點，未把介面限定為 `TrackPoint` / `GeoPoint` 或排除 property。OC-1 AB-10 的隱私限制同樣適用。`coverage.py:32`、`:35` 也宣告所有失敗會成為 `CoverageError`、訊息僅含固定原因。
- **實作證據：** `src/moto_copilot/routes/coverage.py:111` 直接呼叫兩個 `getattr`；`:126`、`:261` 沒有將輸入物件拋出的例外轉成安全訊息。讀 `lat` 時若原物件拋出含座標的 `ValueError`，呼叫者會收到原始值。`tests/test_routes_coverage.py:588` 的訊息測試只涵蓋普通資料物件的值檢查，未測這條路徑。
- **本人重現：** 以合成 GPX bytes 經 `get_route` 取得合法 1250.5 m 單向 `AdoptedRoute`；`trip_ids=[PACE]`，`tracks={PACE: [GetterFailure()]}`，其中：

```python
class GetterFailure:
    @property
    def lat(self):
        raise ValueError("synthetic coordinate 0.0123456")
    lon = 0.0
```

實際輸出（只印判斷，不印原始座標）：

```text
getter_error_type: ValueError is_CoverageError: False contains_synthetic_coordinate: True
```

- **影響與分類理由：** 這是宣告輸入介面的錯誤處理路徑，座標可進入呼叫端的錯誤顯示或 log。不能以「訊息是輸入物件製造」或假設尚未實作的 G-ING 一定只供應普通 dataclass 來滿足 DD-RTE-3。C-26-4 已指出這條路徑，但尚無 DA 排除條款；這是既有隱私要求的 implementation defect，不需要先發明新 requirement。
- **Required fix：** 在既有介面範圍內，把讀取 / 檢查輸入時此類失敗轉為固定、安全的錯誤訊息；向外呈現的 exception / chaining 不得帶出原始值或路徑。新增合成 regression，確認 getter 失敗時不洩漏座標，並保留 ordinary `lat` / `lon` 點可使用、`time` 不被讀取、未列出行程不被碰觸的行為。核對其他 caller-supplied container / point 存取路徑的同類風險；不要只刪掉 docstring 的保證。若改採限制點型別、降低 DD-RTE-3 保證的方案，須先 route DA，Executor 不得自行縮減契約。
- 本次僅用合成值證明可洩漏的路徑，**不主張真實私有資料已外洩**；高風險 §5 的實際外洩處置未因此觸發。

沒有另列 non-blocking finding，因此沒有待處置的 non-blocking finding；下節是獨立的 design routing signal。

## 3. Q-DA-26-1 — S42 與 RS-3～RS-5 無法對所有允許的幾何同時成立

**Required authority / owner：Design Authority。** 依治理 §2.4、§4.2，這是契約 sufficiency / 相容性問題，**不是 implementation blocking finding**，也不由 Reviewer 選擇新的取樣算法。影響 Ticket completion 的 ambiguity 尚未解決（治理 §3.8；orch-default P6）。

**對應條款與證據：** SPEC-RTE `derivation-spec-rte.md:130`～`:132` 固定每 leg 從起點每 100 m 取樣、≤50 m 才接近、連續至少 3 點；`:239` 的 AC(1) 與 SPEC-001 `:965` 的 S42 又要求反向相同。`coverage.py:169`～`:182`、`:220`～`:231` 忠實執行前者；`tests/test_routes_coverage.py:147`～`:166` 的反向測試只使用長度為整百公尺加 0.5 m 且接近區間端點在整百公尺的案例，沒有揭露取樣相位的差異。

本人以 `@' ... '@ | python -` 執行下列合成構造，沒有寫入測試或實作：

```python
# t = 本 worktree 的 test_routes_coverage；at / xs 都由公尺公式產生合成座標。
def adopted(points):
    return get_route(
        TargetGpxRequest("one_way", data=t.eng.gpx([(p.lat, p.lon) for p in points])),
        store=t.eng.Untouchable(), client=ValhallaClient(t.eng.refusing_transport))

points = t.xs(0, 1250.5, step=10)
forward = adopted(points)
backward = adopted(tuple(reversed(points)))
tracks = {t.PACE: t.track(t.xs(0, 180, step=10))}
# 兩者均實際通過 isinstance(..., AdoptedRoute)。
compute_ridden_share(forward, [t.PACE], tracks)
compute_ridden_share(backward, [t.PACE], tracks)

sparse = adopted([t.at(0), t.at(600), t.at(1250.5)])
compute_ridden_share(sparse, [t.PACE], {t.PACE: list(sparse.legs[0].points)})
```

```text
get_route_valid_1250m_forward: RouteCoverage(ridden_share_pct=23, n_counted=3, n_samples=13)
get_route_valid_1250m_reverse: RouteCoverage(ridden_share_pct=0, n_counted=0, n_samples=13)
get_route_valid_identical_sparse: RouteCoverage(ridden_share_pct=0, n_counted=0, n_samples=13)
```

第一組正向取 0、100、200 m 的 3 點都接近；反向只有原里程 50.5、150.5 m 的 2 點接近，因 RS-5 全部不計。沒有方向判斷仍然不能保證反向相同。第二組路線與軌跡的點完全相同、相鄰距離未超過 1 km，仍因 RS-4 不插值軌跡且沒有 3 點片段得到 0；所以 AC(1)「相同是 100」亦缺乏適用條件。

較早的直接 `AdoptedRoute` 反例也得到：250 m route / track 0～180 m 正向 `(100,3,3)`、反向 `(0,0,3)`；相同的稠密 99.5 m / 150.5 m 短 leg 分別 `(0,0,1)`、`(0,0,2)`。曾嘗試把 250 m 單向 GPX 經 `get_route` 作對照，因 SPEC-R1 的 1 km 最小長度被拒、該次 assertion 失敗；**未把它當成合法產品路線證據**，改用上述實際採用的 1250.5 m 案例確認問題仍在。

**須裁決事項：** S42 的 invariance 與 identical ≥95 / 100 是全域要求還是有明確適用條件的案例；與已固定的 RS-3～RS-5 衝突時如何處理。Reviewer 不自行加入最小長度、軌跡密度、取樣相位等排除條件，也不要求 Executor 私下改成對稱取樣或插值軌跡。如果裁決涉及更改 acceptor 已裁決的 S42 語義，依 SPEC-RTE §9.1 A-4、§10 由 DA 判斷並 route acceptor；本 record 不授權變更。

## 4. 範圍、原始材料與 git 核對

親自讀取 Root `CLAUDE.md`、Bindings m3、`.claude/agents/gov-primary-reviewer.md`；治理 §2.3、§2.4、§3.8、§4.1～§4.7，impl-default v2 §6、§7，orch-default v2.2 §6、§7、§11、§12。讀取 OC-1 的授權 / AB-3、AB-10、AB-13，SPEC-RTE 的 boundary、DD-RTE-1 / 3、RS-1～8、TI-E1-RTE-1 裁決、FM-6 / FG-8、§6.0 / §6.3、排除與 tracked items；SPEC-R1 AdoptedRoute 共用介面、issue21 QDA §1.5、SPEC-E1 phase acceptance §11、高風險 decision §3.2 / §3.3 / §5；run record 事件 72～78 與 Issue hash 列；Issue #26 worklog 全部段落。

實作 / 測試材料：`coverage.py` 與新測試全文、匯出 diff、`routing/source.py` 介面、`ingest` 的 GeoPoint / haversine 與半徑常數、合成 routing test helpers；`DESIGN.md` 的路線涵蓋比例與 scope / 依賴文字；SPEC-001 4.12、5.4、5.5、7.11(10)、S42，`docs/cr/CR-01-appendix/ui0_decision_table.md:57` 的 **U-15** 與 UI Delta 對應句。U-15 不在 SPEC-001 檔內；初次查錯 UI 子路徑後以明確的 `docs/` 搜尋定位。`experiments/e1_lite/geometry.py:130`～`:265` **只讀原始碼**，沒有匯入或執行 experiments。

| 本人執行的核對 | 結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse 817f155` | 與檔首完整 SHAs 相符；結束前再次確認 HEAD 不變 |
| `git log --oneline 817f155..c841021`、`git show --format=fuller --stat 516a0f4` | 只有 implementation `516a0f4`、worklog `d187b06`、run record `c841021` 三筆 commit；後兩筆為 record-only |
| `git diff 817f155..c841021`（透過 Python subprocess 取得完整 diff 並逐個 section 核對）、`git diff --stat 817f155..c841021` | 5 檔、1248 insertions / 1 deletion：coverage +270、new test +718、exports +5；worklog +253；run record +2 / -1。所有程式 / 測試內容已讀取 |
| `git diff 817f155..c841021 -- src/moto_copilot/routes/__init__.py` | 只加 1 個 import 與 4 個 exports；既有名稱保留 |
| `git diff --name-status 516a0f4..c841021` | 只有本票 worklog 與 run record；不影響 implementation identity |
| `git diff --name-only 817f155..c841021 -- <各禁止路徑>`（Python 逐一路徑檢查） | contracts / ingest / pace / routing / catalog.py / segmenting.py / experiments / DESIGN.md / README.md / docs/spec / docs/ui / prototype 全部空輸出 |
| `git diff --name-only --diff-filter=MD 817f155..c841021 -- tests` | 空；既有測試未修改 |
| `git diff --check 817f155..c841021` | exit 0，無輸出 |
| `git ls-files -z`（只在記憶體判斷，不印候選路徑、不讀檔案） | forbidden tracked paths 數量 0：`.env`、`*.gpx`、`*.fit`、`*.key`、`data/` 下路徑 |
| SHA-256（CRLF 正規化為 LF，與 git blob / worklog 比較） | coverage `4dac149000c98b13c3c87a1907b2f11fb6f7c42d8a85f12312a0044b5d8589eb`；test `1d05bd353b606b3b92586d760f942f142660abf6a22a611d3af399294dcd3463`，均相符 |
| BASE / HEAD 契約內容比較 | OC-1、SPEC-RTE 原文不變 |
| `git status --porcelain --untracked-files=no` | 審查前與寫 record 前均 clean；無 stage / commit / 實作修改 |

FM-6 的四個 contracts 檔、ingest / pace 全部 `.py`、experiments/e1_lite 全部內容均無變更；FG-8 的 coverage 檔名符合語法且不在 FM-6 目錄。沒有改寫 CL-E1-15、E1-AP-v1 或凍結範圍。不把 dispatcher 修改 run record 的記錄動作誤認成 Executor 越界。

## 5. 本人執行的測試與獨立檢查

所有命令的 cwd 均為本 worktree，使用 PATH 上的 `python`；確認 `sys.executable` 與既有 `PYTEST_DEBUG_TEMPROOT` 均解析在 worktree 內，沒有改環境設定或另指定 interpreter。

| 命令 / 檢查 | 實際結果 |
| --- | --- |
| `python -m pytest -q` | exit 0；**4027 passed in 218.21s (0:03:38)** |
| `python -m pytest -q -rxX` | exit 0；**4027 passed in 203.50s (0:03:23)**；沒有 xfail / xpass / skipped 結果 |
| `rg -n '(pytest\.mark\.(skip\|skipif\|xfail)\|pytest\.(skip\|xfail)\|unittest\.skip\|@skip\|xfail\|skipif)' tests/` 的對應 regex 搜尋 | 無命中（rg exit 1 表示無命中） |
| Python 對 `tests/**/*.py` 作 AST 檢查 | `skip` / `skipif` / `xfail` / `skipUnless` / `skipIf` 的 attribute 與 from-import markers 共 0；不僅檢查新增檔 |
| Python AST / 原始碼檢查 coverage | imports 僅 `__future__`、bisect、math、collections.abc、dataclasses、ingest、routing；沒有 pace、experiments、HTTP、open / write / logging 呼叫。現有 AST 與 subprocess-import 測試亦於兩次 full suite 通過 |
| Python `dataclasses.fields(RouteCoverage)` | 只有 `ridden_share_pct`、`n_counted`、`n_samples`；普通成功 / null 輸出不帶座標 |
| 本人實際 haversine 邊界檢查 | 以 `at(0,50)` 公式造點，距離實際為 `50.0`，`_NearIndex.near(0,0)` 為 True；並非僅靠 monkeypatch 的邊界測試 |
| 合成 property 失敗反例 | R1-26-01 重現；raw ValueError、非 CoverageError、訊息含合成座標 |
| 合成 reversal / identical sparse / short-leg 反例 | 第 3 節列實際輸出；揭露 Q-DA-26-1 |

完整測試輸出均在本次工具執行紀錄；worklog E-1 亦保存 Executor 的完整 4027 passed 輸出（204.09s），與本次獨立執行分開。既有 `test_integration_b1.py`、`test_integration_r1.py`、`test_e1_run.py`、`test_routes_pace_eta.py` 都在兩次全套內通過。

### RS-6 必查突變

為遵守不修改檔案，在每個獨立 Python 子行程以記憶體函式替換 coverage / package / test 的 `share_pct` reference（含 `compute_ridden_share.__globals__`）；保留 n=0 分支，將正數分支分別替換為下表。執行 `pytest.main(['-q', '-p', 'no:cacheprovider', 'tests/test_routes_coverage.py', '-k', 'ac2_rs6_rounding or ac2_rs6_a_geometric'])`，實際跑既有 assertions，沒有寫入突變檔或 regression 檔。

| 正數分支突變 | exit / 結果 | 分辨證據 |
| --- | --- | --- |
| `round(100 * n / total)` | 1；6 failed、17 passed、116 deselected（0.16s） | 3/1000、949/1000、999/1000 等案例失敗 |
| `math.ceil(100 * n / total)` | 1；9 failed、14 passed、116 deselected（0.20s） | 幾何值 94 的測試也失敗 |
| `100 * n // total`（拿掉至少 1） | 1；6 failed、17 passed、116 deselected（0.16s） | 幾何 3/301 → 1 的測試也失敗 |

初次 source-exec harness 未同步 exports / test references，得到 23 passed，未作為有效突變證據；修正 harness 時另有一次 child-code SyntaxError，亦未採證。上表為修正後確認函式分支已變、由 pytest assertions 抓到的結果。原始檔始終未修改。Executor 聲稱的全部 59 次歷史突變之逐次原始 transcript 不在 worktree，未宣稱已重跑那 59 次（NV-3）。初次 Python 文件列印曾因 stdout cp950 失敗，改為 UTF-8 後重讀；不是產品測試失敗。

## 6. Issue #26 / SPEC-RTE §6.3 的逐條 AC 核對

下列測試均在 `tests/test_routes_coverage.py`，兩次 full suite 都通過；「通過測試」不等於已排除本次新增反例。

| AC / 條款 | 親自核對的測試與結果 / 限制 |
| --- | --- |
| (1) S42 相同 100 | `test_ac1_s42_a_route_equal_to_a_listed_track_is_100`，31/31、62/62 → 100；稠密 fixture PASS。合法相同稀疏軌跡反例得到 0，**一般性條件未能確認，Q-DA-26-1** |
| (1) 平行 30 m → 100 | `test_ac1_s42_a_track_parallel_30_m_away_is_100`，南北兩側 PASS |
| (1) 96% 長度沿軌跡 ≥95 且符合 RS-6 | `test_ac1_s42_a_route_96_percent_along_the_track_is_at_least_95_and_follows_rs6`：route 10000.5 m / track 0～9600 m，n=97、N=101、96；PASS |
| (1) ≥200 m 分離 → 0 | `test_ac1_s42_a_route_apart_from_every_track_is_0`，±200 / 250 / 500 / 5000 m；PASS |
| (1) 單一垂直交叉 → 0 | `test_ac1_s42_a_track_crossing_the_route_at_one_junction_is_0`，四個交叉位置，包含恰好只有兩點在 50 m 內；PASS |
| (1) reversal invariance | `test_ac1_s42_a_reversed_route_gives_the_same_value` 的七組 fixture PASS；**不能推出一般 invariance，實際合法反例 23 vs 0，Q-DA-26-1** |
| (1) 只有未列出行程騎過 → 0，且永不讀取該行程 | `test_ac1_s42_a_route_ridden_only_by_a_trip_not_in_trip_ids_is_0`；`test_rs1_a_trip_not_in_trip_ids_is_never_looked_up_read_or_checked`：Watched mapping 只碰列出鍵，不迭代，unlisted Untouchable / 壞座標不被讀；空 ids 完全不查鍵；另測多趟 union / 順序無關。PASS |
| (2) RS-6 六個必要例子 | `test_ac2_rs6_rounding`：0/1000→0、3/1000→1、949→94、950→95、999→99、1000→100；另測 1/1000、995/1000 等。整數運算與 counts 防呆 PASS |
| (2) 幾何 1 與 94；突變 | `test_ac2_rs6_a_geometric_case_with_a_share_under_1_percent_is_1`（3/301）；`test_ac2_rs6_a_geometric_case_of_94`（95/101）；上節三種突變均被抓到。PASS |
| (3) 連續 2 不計、3 計；不跨 leg | `test_ac3_two_consecutive_near_samples_do_not_count_and_three_do`、`test_ac3_only_the_runs_of_three_or_more_count`（2 / 3 / 6 點片段只算 9）、`test_ac3_a_run_does_not_cross_from_the_outbound_leg_into_the_return_leg`（2+2 → n=0、N=42；3+3 → n=6）。PASS |
| (4) 250 m leg 取 0 / 100 / 200；N 為各 leg 合計 | `test_ac4_a_250_m_leg_has_three_samples_at_0_100_and_200_m`；endpoint / exact-multiple / interpolation / repeated-point 測試；`test_ac4_n_samples_is_the_sum_over_the_legs`（3+11=14）。PASS；RS-3 與 E1 `_samples` 的 source 算法一致，沒有執行 E1 |
| (5) 49.9 接近、50.1 不接近；50 含 | `test_ac5_near_within_50_m_by_haversine`（正負偏移）；`test_rs4_exactly_50_m_is_near`；本人另測真實 haversine 50.0。PASS |
| (5) 軌跡不插值、網格不漏候選 | `test_ac5_the_track_points_are_not_interpolated`、`test_ac5_the_grid_finds_points_on_every_side_and_far_from_the_origin`、`test_ac5_the_grid_agrees_with_a_full_scan`；讀取三維格子 / 鄰格 proof，最後仍用 haversine ≤50 判斷。PASS |
| (6) 三種 null | `test_ac6_no_pace_trip_is_null`、`test_ac6_a_listed_trip_with_no_track_is_null_even_when_another_listed_trip_matches`、`test_ac6_a_listed_trip_whose_track_has_no_point_is_null`；不使用部分行程，n=None、N 仍是 route samples。PASS |
| (6) 重複 ids、非有限 / 超範圍座標報錯 | `test_ac6_broken_input_is_an_error_not_a_null` 的 43 組：軌跡 / route / return leg、nan / ±inf、範圍、極大 int、非數字、損壞與缺漏同時存在、layout / container 等；另有 valid controls。PASS；getter 拋例外的隱私缺口另列 R1-26-01 |
| (7) 純幾何、不讀時間 | `test_ac7_points_with_or_without_a_time_give_the_same_result`、`test_ac7_a_time_is_never_read`；GeoPoint / Bare / TrackPoint 一致；time property bomb 未被碰。PASS |
| (7) AST / no I/O / no coordinates in result | AST、subprocess import、`test_ac7_the_result_has_no_coordinate_field` 均 PASS；新程式不讀寫檔、不發請求、不 log。普通錯誤訊息測試 PASS，**完整例外訊息保證 FAIL：R1-26-01** |
| (8) RS-8 docstring | `test_ac8_the_module_docstring_states_the_rs8_limits` 與人工閱讀 PASS：只表示幾何接近、不保證同路、不代表全部騎過道路；100 m / 50 m / 3 點是未經真實資料驗證的 MVP 設定；只告知、不分級、不改規則結果 |
| Scope / dependency / exclusions | 無 Ticket dependency；有合成 target GPX 與 Snapshot Mode 的 `get_route` 測試。G-ING 取得裁切軌跡、G-PLN / G-APP 組裝與選句、E1 AP-8 均未擴入本票；匯出保留既有 API；所有禁止修改路徑未變 |

### TI-E1-RTE-1 的 rounding ruling 一致性

SPEC-001 `:654`～`:656` / U-15 以值大於 0、等於 0、null 選句；不能把 n>0 的小比例捨成 0，否則「沒有幾何接近」句子不符定義。RS-6 的 n=0→0、否則 max(1,100*n//N) 保證 `pct==0 ⇔ n==0`，`pct==100 ⇔ n==N`，且所有整數 T≥2（包括 S42 的 95）有 `pct≥T ⇔ 100*n≥T*N`；在 (0%,1%) 的最小顯示是「約有 1%」。`test_ac2_rs6_matches_the_three_constraints_on_every_count_up_to_400` 對 N≤400 的每組 n 與多個門檻驗證；原始碼亦符合數學式。

因此 **rounding 本身的一致性成立**。issue21 QDA §1.5、SPEC-E1 phase acceptance §11 明確說 CL-E1-15 不約束本量，不能只因 AP-8 捨去小數就照搬；本實作使用 SPEC-RTE 的獨立裁決，沒有改 E1。Q-DA-26-1 是幾何取樣與 S42 的另一個衝突，不能用 rounding 通過來掩蓋。

## 7. E-1～E-7 與 H-2 / H-3 minimum checks

| 證據要求 | 本次判斷 |
| --- | --- |
| E-1 | worklog `:68`～`:130` 保存完整 pytest 輸出；本人兩次 4027 passed，沒有 skip / xfail markers。使用 `-p no:cacheprovider` 的 Executor 命令不改驗證範圍 |
| E-2 | worklog `:134` 起逐條 AC → test 對照存在；列名可在新測試找到。本次表格另指出 C-26-4 訊息缺口與 S42 一般性未成立，不能沿用 worklog「全部 PASS」作完整驗收結論 |
| E-3 | `at` / `xs` / `ys`、網格點、時間與 fake ids 全由公式 / placeholders 產生；新 GPX 是程式合成 bytes，快照只由 FakeEngine 產生。讀取 helper 與 diff，沒有真實軌跡 / 住家座標 / 真實行程代號對應或加油站資料 |
| E-4 | 新測試 autouse fixture 拒絕 socket / create_connection / getaddrinfo；target GPX 與 Snapshot Mode 使用拒絕 transport，不使用真實路線引擎。本人未發出網路請求 |
| E-5 | worklog 有 BASE..implementation diff stat；本人對 BASE..HEAD 再核對所有禁止路徑 / existing tests 零變更。既有 B1 / R1 / E1 / routes pace ETA tests 全通過；FM-6 untouched |
| E-6 | Executor H-2 / H-3 self-verification 與必查三種突變表存在，沒有冒充 independent audit。本人重跑必要突變與 H-2 / H-3 minimum checks；隱私例外路徑不滿足，R1-26-01 |
| E-7 | 模組、錯誤文字與 worklog 沒有將 200 / 100 / 50 m、3 點或 FP-4 說成已驗證；沒有同路 / 全部道路、P90、比導航準、主管機關驗證等超額宣稱；合成數字沒有寫成真實路線表現。PASS |

**H-2 逐項：** git index forbidden count 0；新增 diff / fixture / record 中的位置、軌跡、時間可追溯到合成公式；coverage 無 third-party / file / log 路徑，成功輸出只有整數 / None；普通錯誤訊息無座標，但 getter 例外可洩漏，故 H-2 的訊息保護不通過。隱私裁切與錨點代換在本票範圍外，既有相關程式 / 測試未變且全套通過；沒有把本票當成真實裁切品質的驗證。

**H-3 逐項：** 所列測試與反例皆實際執行；歷史額外突變、真實資料品質 / 效能另標 NOT VERIFIED；coverage 只查配速表列出的鍵，測試證明 unlisted holdout 不被碰，未引入開 holdout 檔案的路徑；沒有執行 experiments、E1 Lite 或 E2，更沒有宣稱其結果；RS-8、門檻與比例語意的限制均明載。S42 的 blanket PASS 主張須依 Q-DA-26-1 重新釐清，不能從七個合成反向案例推廣到所有路線。

## 8. Executor concerns 的獨立處置

| Concern | 判斷 / owner |
| --- | --- |
| C-26-1 | **契約內，不另需 DA ruling。** RS-2 已把 corrupt input 定為 error、missing data 定為 null；先驗證而不回傳部分結果，與兩者區分及 NFR4 一致。混合損壞 / 缺漏與空 ids + 壞 route 的測試已通過。不因沒有逐字規定檢查順序就新增 approval |
| C-26-2 | **本票 operational validation / HOW，未發現拒絕有效上游輸入。** AdoptedRoute layout 對應 SPEC-R1；少於 2 點或零長度、錯誤 container / ids 型別不符合介面所需資料形狀；沒有因此修改上游。RS-3 的 250 m leg 仍可計算，不套用 RTE-1 的曲率最小長度。之後若 G-ING 要供應不同容器協定，由 DA 處理整合契約，不由本票增需求 |
| C-26-3 | **目前可接受，無 material ambiguity。** null 表示無法取得完整 n，n=None 不偽造 0；N 仍由 route 獨立算得，符合 RS-7 附計數的目的，與既有 E1 missing-reference 表達一致。G-PLN / G-CON 的序列化屬既有 TI-RTE-CON-1（owner DA），本票不決定 JSON / UI 表達 |
| C-26-4 | **不接受「都不阻擋」的主張；R1-26-01 High / blocking，owner Executor。** RS-1 的泛用點介面與 DD-RTE-3 已足以要求安全錯誤處理；「G-ING 應給普通資料物件」不是已接受的 exclusion。修正不必等新 ruling；若要縮減介面 / 保證，才需 DA |
| C-26-5 | **NOT VERIFIED（NV-2）；不作效能 finding。** 沒有契約效能門檻，三維格子只是候選加速，未以真實規模量測，也未宣稱量測過。真實資料評估需 acceptor RB-7 授權 |

## 9. NOT VERIFIED、authority 與後續

| ID | 項目 / 原因 | Required authority |
| --- | --- | --- |
| NV-1 | 本次 Codex model / effort / sandbox 全程 binding、fresh-thread dispatch 證據、存取紀錄與回收 record hash。Subject 的 run record 止於事件 78，尚無本次 R1 dispatch 事件；Reviewer 依禁令不讀 worktree 外 rollout | **dispatcher / Orchestrator**，依 Bindings O-6 在本次 #26 R1 dispatch 事件補齊並核對；不得冒用其他 Ticket 證據 |
| NV-2 | 真實路線 / 真實裁切軌跡上的 coverage 準確性、50 m / 100 m / 3 點的品質與真實規模效能（NV-RTE-2），以及真實隱私裁切品質。未取得 / 未讀私有騎乘資料；僅合成測試不足以判定 | **acceptor**（RB-7；如涉及真實路線服務，另需網路指示）；本 Ticket 不以此為 gate |
| NV-3 | Executor 59 次歷史突變的逐次 transcript / 外部 scratchpad 不在 worktree。worklog 的必需三種主張已由本人獨立重現，其他 56 次未宣稱已逐次重跑 | **dispatcher** 如需核對原始 execution evidence；本次不要求重跑全部歷史突變 |
| NV-4 | GitHub 上的即時 Issue bytes / metadata。依指示使用 pack 內文與 run record §4 的 SHA-256，沒有網路查詢或存取原始 body 檔。嘗試從 Spec 節次重組文字、比較 LF / CRLF 與分隔空行，未重現該 body hash，不能把非原始 byte reconstruction 當成 hash 驗證 | **dispatcher** 核對建立時的原始 body bytes；本 record 沒有據此指稱內容被改動 |

**後續 routing：** Orchestrator 先把 Q-DA-26-1 直接 route DA，保留本 record 原始 findings；R1-26-01 交 Executor targeted correction，提供 getter 失敗的 closure / regression evidence，之後按治理 §4.4 派 R2。若 DA ruling 改變本次契約 / subject 有效性，依該 ruling 處理，不自行創造新 cycle。本票尚未結案，本 record 不代表 SIA、phase acceptance、AB-3 / AB-10 / AB-13 整體 PASS 或 release authorization。

本次沒有讀取、列出或搜尋私有資料目錄，沒有讀憑證或環境檔，沒有存取主 checkout / worktree 外路徑，沒有網路或 GitHub 呼叫，沒有執行 experiments 下任何檔案；沒有修改、stage 或 commit 實作 / 測試 / 契約 / 其他 records。唯一新增為本 audit record（測試自動產生的 ignored caches 除外）。

Verdict: BLOCKING
