# Spec Integration Audit — SPEC-RTE（R1，cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-RTE v1（`docs/governance/records/decisions/derivation-spec-rte.md`：§1–§5、§6（6.0 與 6.1–6.4）、§7、§8、§9、§13 CL-RTE-1～CL-RTE-5）＋DA decision records（`decision-20261119-issue26-qda.md`、`decision-20261119-issue26-qda-escalated.md`、`decision-20261119-issue26-qda3.md`、`decision-20261120-issue26-qda4.md`、`decision-20261120-issue25-qda.md`）＋FA `ruling-20261119-issue26-c1.md` → GitHub Issues #24～#27 |
| 受審 subject | branch `oc1-run3-e1-rte` 的整合結果；HEAD `cfb92af3370c6f961e7089d5577144dd49308172`（detached，專用 worktree `C:/Users/yotsu/AppData/Local/Temp/clsiarte`，`git status` 空、無 `data/`、無 `.env`）；BASE `e5a7559d1272bf0d12af286bed288c3d42ec5971`（SPEC-RTE derivation commit `457146d` 的 parent） |
| Audit 種類 | **Spec Integration Audit of SPEC-RTE（治理 §4.7）**，R1（full independent audit），cycle 1。**不是 Ticket audit**，也不是任何 Ticket audit 的 R3；不兼作任何 Ticket 的 audit |
| 角色 | `primary_reviewer`（`gov-primary-reviewer`，Claude path；R-PR substitution：同一派工先交 Codex `gpt-6.1-sol`／`high`，回報 usage limit 後改派本 path） |
| 日期 | 2026-11-20 |

## 0. Assurance

**(a) Context independence（治理 §2.3；Bindings 第 3.7 節）**

1. **Independent context**：本 review 是 fresh Claude context（非 fork 的 subagent），不繼承 Executor 或 Orchestrator 的對話。派工內容只有 bounded pack 的路徑與識別（Work Contract、Spec、decision records、Issues #24～#27 原文與其 SHA-256、run record、worklog、audit records 的路徑、subject SHA），以及 worktree、record 路徑與禁令；沒有 Executor 或先前 Reviewer 的結論。Worklog 與 Ticket audit records 的內容在本 record 中只作為待驗證的主張，結論以自己讀的原始檔、diff、git 歷史、測試與 probe 為準。
2. **Verifiable binding**：本 assignment 的 binding（agentId、觀測到的 model／effort）由派工者在 run record `docs/governance/records/run/run-20261118-oc1-run3.md` §6 **事件 103 之後**的本次 SIA 派工事件中核對並記錄；在本 subject（`cfb92af`）上 §6 最後是事件 103（#27 completion check），該事件尚未寫入，本 record 不虛構其編號或內容。
3. **Autonomous access**：自行以 Read／Grep／Bash 讀取 worktree 內的追蹤檔案、`git log`／`git diff`／`git show`，執行完整 pytest 與合成 probe；bounded pack 只是入口。
4. **Self-written record**：本檔由本 Reviewer 以自己的 Write 工具直接寫到主 checkout 的 Bindings 第 7 節位置；沒有 Executor 代寫、改寫或篩選。除本檔與 worktree `.venv/tmp/` 下的合成 probe 檔（git-ignored）外沒有建立或修改任何檔案；沒有 stage 或 commit。

**(b) Model diversity（治理 §4.6 V22-17；Bindings 第 5 節）**

- Executors（依 run record §6）：#24 RTE-1 `gov-executor` agentId `a4008569c64de5182`（事件 74、76）；#26 RTE-3 agentId `a7e73a6bdba7423be`（事件 78、82、86、89、93）；#25 RTE-2 agentId `a267c3c7341a6b040`（事件 95、98）；#27 RTE-4 agentId `a74830bdd49f7e76f`（事件 100、102）；全部記錄為 (`claude-opus-5-5`, `high`)。
- 本 Primary review：`claude-opus-5-5`（Claude path，`gov-primary-reviewer`；observed model／effort 由派工者記入上述事件）。
- **無 model diversity**：Executor 與本 Primary 都是 `claude-opus-5-5`。Bindings m3 第 5 節不宣告任何 diversity 關係（D1–D4 未宣告），本 record **不主張 model diversity**，也不記 `diversity_lost`。Diversity 不影響上欄 independence 的判定。

## 1. 範圍與遵守的限制

- 審查對象：`git diff e5a7559..cfb92af` 的整合結果，重點是 `src/moto_copilot/routes/`（`segmenting.py`、`checkpoints.py`、`coverage.py`、`rebuild.py`、`__init__.py`）與 `tests/test_routes_segmenting.py`、`test_routes_checkpoints.py`、`test_routes_coverage.py`、`test_routes_rebuild.py`、`test_integration_rte.py`；以及 run record、四份 worklog、九份 Ticket audit records、上列 decision records、OC-1、first-run derivation §4／§6、`derivation-spec-b1.md`／`-r1.md`／`-ui0.md`／`-e1.md` 的 §7、SPEC-R1／SPEC-E1 phase acceptance 的相關節、高風險類別 record §5。
- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`）、`.env`、任何 GPX、保留行程或任何憑證；每次搜尋都指定 worktree 內的明確路徑（`src/`、`tests/`、`docs/`）。沒有執行 `experiments/` 下任何腳本；沒有網路、GitHub 或 API 呼叫。Issues #24～#27 的內文只以 pack 所附的原文核對（未連 GitHub）。
- 讀過的 `tests/fixtures/contract_v02/mock_dataset.json` 是追蹤中的合成 fixture（只讀其頂層鍵），不是私有資料。

## 2. 執行的檢查與結果

| # | 指令／作法 | 結果 |
| --- | --- | --- |
| C1 | `git status`、`git rev-parse HEAD`（worktree） | 乾淨；HEAD `cfb92af3370c6f961e7089d5577144dd49308172` |
| C2 | `PYTEST_DEBUG_TEMPROOT=<worktree>/.venv/tmp .venv/Scripts/python.exe -m pytest -q -rxX` | `4790 passed in 230.13s`，exit 0；沒有 xfail／xpass／skip 的摘要行 |
| C3 | 同上 `-m pytest -q`（另一次完整執行） | `4790 passed in 226.95s`，exit 0 |
| C4 | `pytest -q tests/test_integration_rte.py tests/test_integration_b1.py tests/test_integration_r1.py tests/test_e1_run.py tests/test_routes_pace_eta.py` | `182 passed` |
| C5 | `grep -rnE 'xfail\|pytest\.mark\.skip\|skipif\|pytest\.skip\|importorskip' tests/` | 0 筆 |
| C6 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | 四項 OK（`data contracts v0.3`），exit 0 |
| C7 | `git ls-files \| grep -iE '(^data/\|\.gpx$\|\.fit$\|(^\|/)\.env)' \| wc -l`；`git diff e5a7559..HEAD --name-only` 同樣樣式 | 0；0。diff 中沒有金鑰樣式字串 |
| C8 | `git diff --stat e5a7559..HEAD -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py experiments DESIGN.md README.md docs/spec docs/ui prototype` | 空（§6.0「不得修改」路徑與 FM-6 指紋範圍沒有變更） |
| C9 | `git diff --name-status e5a7559..HEAD -- tests`；整個 diff 去掉 `docs/governance/records/` 後的檔案 | tests 只有 5 個 `A`（新檔），沒有既有測試被修改；records 之外只有 `routes/__init__.py`（M）與 4 個新程式檔、5 個新測試檔 |
| C10 | 逐 commit 列出 records 以外的檔案（`git rev-list e5a7559..HEAD`） | 只有 `5c35109`、`516a0f4`、`e772d3f`、`9edea76`、`dba8937`、`8cc1e7a`、`33a7d15` 觸及 `src`／`tests`，與 pack 所列的實作 commits 相同；其他 commits 只改 `docs/governance/records/**` |
| C11 | `git diff 7a306d1..HEAD -- segmenting.py test_routes_segmenting.py`；`e6e0de2..HEAD -- coverage.py test_routes_coverage.py`；`9386155..HEAD -- checkpoints.py test_routes_checkpoints.py`；`f2dfa81..HEAD -- src tests` | 全部空：每個程式檔與測試檔在最終 subject 上的內容等於其 Ticket 最終 audit subject 的內容；`__init__.py` 的最終內容在 #27 R1 的 subject `f2dfa81` 上已存在 |
| C12 | `git diff 457146d..HEAD -- derivation-spec-rte.md` | 只有 19 行新增、0 行刪除（§13 的 CL-RTE-1～5） |
| C13 | 以 pack 所附 Issue 原文計算 UTF-8 SHA-256（去掉標記兩側的換行），並與 `git show 457146d:…derivation-spec-rte.md` 的 §6.0、§6.x 比對 | 四個 hash 等於 run record §4（`48ad70ce…`、`36cb0e9c…`、`93a51528…`、`2e58012e…`）；四份內文都逐字包含 `457146d` 的 §6.0 全文與各自的 §6.x 全文 |
| C14 | 閱讀四個新模組全文與 `__init__.py` diff；`routing/source.py` 的 `AdoptedLeg`／`AdoptedRoute`、`routing/adoption.py` 的 `nearest_on_shape`、`contracts/schemas.py` 的 `ROUTE_ID_PATTERN` | 見第 3、4 節 |
| C15 | 匯入與 I/O 的檢視：`grep -nE '^(from\|import) '` 與 `open(`／`logging`／`print(`／`socket`／`urllib`／`requests`／`http` | 四個模組只匯入標準函式庫與 DD-RTE-1 列出的名稱（`contracts.validate_route_catalog`、`contracts.schemas` 常數、`ingest` 的 `IngestParams`／`curvature_deg_per_km`／`haversine_m`／`GeoPoint`、`routing` 的 `AdoptedRoute`／`AdoptedLeg`／`sha256_hex`／`nearest_on_shape`、同 package 的 RTE 模組）；不匯入 `pace`、`experiments` 或 HTTP；沒有 I/O、log 或 print。各模組另有 AST 測試（`test_ac8_…segmenting…`、`test_ac9_…checkpoints…`、`test_ac7_…coverage…`、`test_ac7_rebuild_py…`）在 C2 中通過 |
| C16 | 合成 probe `.venv/tmp/sia_probe.py`（記憶體內，座標以 0°N 0°E 附近的公式產生）：對四個模組 23 種不合格輸入或會拋例外的呼叫者物件（例外訊息與值含標記字串 `23.456789`），分別在一般情形與在呼叫者的 `except` 區塊內呼叫；檢查訊息、`args`、`__cause__`、`__context__` 與例外型別 | 全部是 `routes` 自己的錯誤型別與固定 reason，沒有任何訊息含標記；RTE-2、RTE-3、RTE-4 的 46 次中 `__cause__`／`__context__` 全為 `None`；直接呼叫 RTE-1 `segment_route` 時在 `except` 區塊內 `__context__` 是呼叫者自己的例外（F-SIA-RTE-01） |
| C17 | 同一 probe：四種 `category_scheme`（含 `curv-tercile-0-0`、`curv-tercile-5-5000`）下，`build_catalog` 的每段類別等於 `pace.classify(segment_route 的曲率, c1, c2)`，路段紀錄與 `segment_route` 的紀錄逐欄相同；RI-2 重建後 `catalog_version` 改變、檢查點相同、原目錄的 `category_scheme` 不變；相同時 `rebuild_catalog` 回傳同一物件（`is`）且不讀其他輸入 | 全部成立 |
| C18 | probe：RS-2 與 RS-6 | `trip_ids` 空、列出的行程沒有軌跡、軌跡沒有點、兩個列出行程缺一 → `None`；遠離的軌跡 → `0`；同一折線 → `100`；`share_pct` 對 (0,1000)、(3,1000)、(949,1000)、(950,1000)、(999,1000)、(1000,1000) 得 0、1、94、95、99、100 |
| C19 | probe `.venv/tmp/sia_probe3.py`：以 RC-3 的範圍（`builder` `"rte-1"`、去掉 `catalog_version` 的路線紀錄、路段、檢查點、`station_snapshot_version`）自行以 `sha256_hex` 重算 | 等於 `build_catalog` 的 `catalog_version`；加油站清單反序時版本與檢查點相同；`station_snapshot_version` 改變時版本改變 |
| C20 | probe `.venv/tmp/sia_probe4.py`：309 與 4301 位的極大門檻（R1-24-N01 的情形）經整合路徑 | `build_catalog` → `CatalogError(unsegmentable_route)`；`rebuild_catalog` → `CatalogRebuildError`（`rebuild_failed`／`invalid_category_scheme`）；沒有回傳路線目錄，fail closed；chain 為 `None` |
| C21 | 用語：對四個模組、五個新測試檔與四份 worklog `grep -niE 'p90\|percentil\|百分位\|google\|accura\|準確\|validat\|verified\|驗證\|guarantee\|保證\|主管機關\|same road\|同一條路\|every road\|全部道路\|real route\|真實'` | 命中都是否定或限制句（例如「have not been checked against real stations or real routes」「does not guarantee that the rider rode the same road」），或是測試中禁止這些宣稱的斷言；沒有 P90／百分位、沒有優於 Google Maps 的宣稱、沒有把門檻或 FP-4 寫成已驗證 |
| C22 | H-2：新測試檔與 records diff 中的座標樣式（台灣附近的經緯度數字）搜尋；各測試檔檔首的產生方式 | 測試座標都由「0°N 0°E 起算的公尺偏移」公式產生（open ocean），命中的 `1234.5678, 23.456` 是公尺偏移；records 的 diff 沒有座標樣式；`T901`～`T903`、`T999`、`SYN-ST-*` 是編造的代號，對應的是合成軌跡 |

## 3. Spec-level AC（SRTE-AC1～SRTE-AC6）

| AC | 證據 | 判定 |
| --- | --- | --- |
| **SRTE-AC1** RTE-1～RTE-4 依 orch-default §7 結案 | Run record §8.1 對 #24、#26、#25、#27 的 P1～P9（P9 依設計留在本 SIA）；Ticket audit records 的最後一行：#24 `issue-24-c1-r1.md` `Verdict: PASS`；#25 `issue-25-c1-r1.md` `Verdict: PASS`；#26 經 cycle 1（R1／R2 BLOCKING、Alternate UNRESOLVED、FA ruling 授權 cycle 2）與 cycle 2（R1／R2 BLOCKING）後 `issue-26-c2-alt.md` `VERDICT: CLOSURE`（治理 §4.4 允許 Alternate 作 audit closure），Q-DA-26-4 有 decision record（P6）；#27 `issue-27-c1-r1.md` `Verdict: PASS`。C11：每個 Ticket 的最終 audit subject 與最終 subject 之間沒有 `src`／`tests` 的 delta（P7 在整合 subject 上仍成立）。四份 worklog 都有完整 pytest 結果與 `git diff --stat`（E-1、E-5） | **PASS** |
| **SRTE-AC2** 整合測試通過且實際經過每一環節 | `tests/test_integration_rte.py`：`test_srte_ac2_routing_round_trip_from_snapshot_mode_through_every_step` 以合成引擎回覆存入 `tmp_path` 的 `SnapshotStore`，再以 `get_route(..., snapshot_mode=True)`、`ValhallaClient(eng.refusing_transport)` 取回（第 298–305 行）→ `build_catalog`（內部呼叫 RTE-1 `segment_route`，第 310 行）→ `compute_ridden_share`（第 343 行）→ `check_category_scheme` 拒絕、`rebuild_catalog`、再檢查通過（第 249–253 行）→ `pace.compute_eta`（第 272 行）與 `validate_route_catalog`／`validate_eta_output == []`（第 268、285 行）；`breaks` 一筆在 `waypoint`、一筆在 `turnaround`（第 351–354 行）。`test_srte_ac2_target_gpx_routes_through_every_step` 以合成 GPX 位元組經 `get_route` 取得單向與來回（第 371 行）。全部是 `moto_copilot.routes`／`routing`／`pace` 的真實函式，沒有手寫的中間結果；`sealed` fixture 使 socket 與 `tmp_path` 外的寫入失敗。C2、C4 通過 | **PASS** |
| **SRTE-AC3** Fail closed | 程式閱讀：RTE-1 在 `segment_route` 回傳前檢查全部（`segmenting.py:215–259`，`None` 曲率 → `unclassifiable_segment`，沒有預設類別）；RTE-2 的加油站逐筆檢查，任一不合格就拋出，不略過（`checkpoints.py:386–411`），`stations=None` 是錯誤（:388），國道服務區站不投影（:465），回傳前以 `validate_route_catalog` 自我核對（:574）；途經點偏移／順序錯誤即拋出（:475–479）；RTE-3 在任何值回傳前檢查路線、`trip_ids`、列出的軌跡（`coverage.py:444–475`），`None` 只在 `trip_ids` 空、`in` 為 False、軌跡為空三種情形（:460–471，RS-2）；RTE-4 類別不同時 `check_category_scheme` 拋 RI-1，`rebuild_catalog` 只回傳既有（相同時）或重建後核對過的目錄，否則 RI-3，不修改原目錄（`rebuild.py:250–298`）。CL-RTE-3：`in` 為 False 才是「沒有提供軌跡」；`in` 為 True 後的讀取失敗是錯誤（`coverage.py:280–284`、:462）；不要求偵測呼叫者協定內部吞掉的失敗。CL-RTE-4：只核對後置條件與明文區分的結果（錯誤 vs `null`、RI-1 vs RI-3、沒有部分結果），不以 reason 代碼分類為判準；`coverage.py:53–55` 依 CL-RTE-4 第 3 項讀。測試：各 Ticket 的 AC(5)／AC(7)／AC(6)／AC(3) 系列、`test_cs4_without_geometry_the_guard_gives_no_catalog_to_compute_eta`。Probe C16、C18、C20 | **PASS**（在合成輸入與程式路徑的範圍內） |
| **SRTE-AC4** 一致性 | 類別：`checkpoints.py` 以 RTE-1 的 `segment_route` 切段分類，`classify_curvature` 與 `pace.classify` 同界（`segmenting.py:141–155`）；`test_ac3_every_class_equals_pace_classify_of_the_segment_curvature`、`test_ac3_classify_curvature_agrees_with_pace_classify_on_a_grid`、整合測試第 258–260 行、probe C17。距離：投影與途經點都呼叫 `routing.adoption.nearest_on_shape`（`checkpoints.py:467`、:474），與 SPEC-R1 偏移檢查（`adoption.py:351–361`）是同一函式；FP-4 的邊界里程 `boundaries_m` 是同一點序的累計 `haversine_m`（`segmenting.py:227–229`、:252），與 `nearest_on_shape` 的沿線里程（`adoption.py:343–346`）是同一個量。取整：`_share_pct` 為 `0 if n == 0 else max(1, 100 * n // N)`（`coverage.py:157–159`），`test_ac2_rs6_rounding`、`test_ac2_rs6_matches_the_three_constraints_on_every_count_up_to_400`、probe C18；所以 0 若且唯若 n = 0（5.5 的 0／大於 0 分支）。S42 依 CL-RTE-2 讀：五句各有在條件內的測試，條件在測試中核對（`test_ac1_s42_*`、`test_d_and_l_give_100_both_ways_*`、`test_u1_*`），條件之外的行為以測試固定為已知限制（`test_outside_cl_rte_2_condition_p/d/l/x_*`）；整合測試的 `ridden_share_pct` 斷言先以 haversine 逐點核對 D、L、Z 再比對 (n, N)（第 338–346、387–393 行，R-27-2） | **PASS**（S42 依 CL-RTE-2 的有條件讀法；見第 6 節不得記為已驗證的事項） |
| **SRTE-AC5** 隱私與範圍 | C15（無 I/O、網路、log；AST 測試通過）；例外訊息都是固定字串，RTE-1 只帶已通過 `ROUTE_ID_PATTERN` 的 `route_id`、方向與 `seg_index`（DD-RTE-3 允許）；CL-RTE-1 的路徑：RTE-2、RTE-3、RTE-4 對呼叫者物件的每個操作都在 `_call` 中執行，任何 `Exception` 轉為新的模組錯誤，公開函式再清掉 `__cause__`／`__context__`（`checkpoints.py:159–201`、:533–536；`coverage.py:120–184`、:438–441；`rebuild.py:107–138`、:244–274），probe C16 46 次全部無 chain、無標記；`RouteCatalog.__repr__` 不含座標（`checkpoints.py:154–156`），C-24-2 所說的 `SegmentedRoute` repr 沒有進入任何訊息。C8、C9：§6.0「不得修改」路徑在整個 Spec diff 中沒有變更，FM-6 指紋範圍不受影響。C2、C4：SPEC-B1、SPEC-R1、SPEC-E1 的測試與 `test_routes_pace_eta.py` 全數通過 | **PASS**（F-SIA-RTE-01 為 Low 的觀察，不屬 CL-RTE-1 的適用範圍） |
| **SRTE-AC6** 用語（E-7） | C21：四個模組、五個新測試檔、四份 worklog 都沒有 E-7 禁止的陳述；`coverage.py:26–44` 寫明 RS-8 與 CL-RTE-2 (6) 的限制（`test_ac8_the_module_docstring_states_the_rs8_limits` 固定）；`checkpoints.py:51–56` 寫明 FP-7；`segmenting.py:36–38` 寫明曲率分類在路線引擎折線上沒有以真實路線核對 | **PASS** |

## 4. 治理 §4.7 的五個範圍

### 4.1 跨 Ticket invariants

| Invariant | 核對 | 結論 |
| --- | --- | --- |
| RTE-1 的路段原樣被下游使用 | RTE-2 以 `dict(record)` 複製 `segmented.segments`（`checkpoints.py:566`），值不變；probe C17 逐欄相同；RTE-4 只經 `build_catalog` 重建，不自行切段；RTE-3 依 RS-3 直接沿 leg 折線取樣，不使用路段（規格如此） | 成立 |
| 單一的 `category_scheme` 解析 | `parse_category_scheme`（`segmenting.py:123–134`）是唯一的 SG-5 解析：`segment_route` 使用它，`build_catalog` 經 `segment_route` 使用，`rebuild._valid_scheme` 也呼叫它（`rebuild.py:186–193`）；RI-1 的比較在純 `str` 副本上逐字元（`rebuild.py:253`） | 成立 |
| `catalog_version` 與 RI-2 | RC-3 範圍與 `builder = "rte-1"`（`checkpoints.py:94`、:506–519；CL-RTE-5 第 4 項）；probe C19 自行重算相同；RI-2 重建後版本不同（整合測試第 266 行、probe C17）；加油站原始座標沒有改變任何紀錄時版本不變屬 RC-3 的設計（CL-RTE-5 第 1 項），不記為缺陷 | 成立 |
| 錯誤型別家族與 CL-RTE-1 後置條件 | `SegmentingError`、`CatalogError`、`CoverageError`、`CategorySchemeMismatchError`、`CatalogRebuildError` 都是 `ValueError` 子類、帶固定 `reason`；`build_catalog` 對路線與門檻字串拋 RTE-1 的 `SegmentingError`（只對自己的純副本執行，已文件化），`rebuild_catalog` 把 `build_catalog` 的任何失敗轉為 RI-3；RI-1 與 RI-3 彼此不是子類（CL-RTE-4 第 4 項，`test_cl_rte4_ri1_and_ri3_are_separate_types`）。CL-RTE-1 的後置條件在 RTE-2～RTE-4 一致成立（C16）；RTE-1 依 CL-RTE-1 第 4 項不在其列（F-SIA-RTE-01） | 成立 |
| §4.9 Spike 的處置 | `routes/catalog.py` 與 `tests/test_routes_pace_eta.py` 沒有變更（C8、C9）；`build_route`、`common_stretch`、`align_to_route`、`MatchParams` 仍從 `routes` 匯出；`test_ac1_the_cut_matches_the_spike_build_route_segment_by_segment` 以 Spike 交叉核對切段；產品路線由 `build_catalog` 建立（SP-1） | 成立 |
| 例外與輸出不帶座標（H-2） | 第 3 節 SRTE-AC5；`RouteCoverage` 沒有座標欄位（`test_ac7_the_result_has_no_coordinate_field`） | 成立 |

### 4.2 Spec-level AC coverage 與分配的 acceptance boundary

SRTE-AC1～AC6 都有 evidence 並判為 PASS（第 3 節）。對 derivation §7 的分配逐項：

| AB | §7 分配的部分 | 對應的 Spec AC 與 evidence | 狀態 |
| --- | --- | --- | --- |
| AB-1 | 「切段並產生沿線檢查點」的能力，不含端到端執行證據 | SRTE-AC2（`get_route` → … → `compute_eta` 的合成整合）、RTE-1／RTE-2 的 AC | 合成範圍內涵蓋；端到端證據不在本分配 |
| AB-3 | `ridden_share_pct` 的計算（RS-\*） | SRTE-AC3、AC4、#26 的 AC | 合成範圍內涵蓋；句子選用與顯示、上傳與涵蓋度摘要不在本分配 |
| AB-4 | 路段依配速表門檻分類（SG-4、SG-5）與 RI-1～RI-3 | SRTE-AC2、AC3、AC4、#27 的 AC | 合成範圍內涵蓋；主程式每次 ETA 前的接線屬 G-PLN（TI-RTE-PLN-1），不記為涵蓋 |
| AB-5 | 路段對應鄉鎮的部分：BLOCKED（W-RTE-TOWN），不是 Ticket | 沒有 Spec AC，也不應有 | **BLOCKED；AB-5 不得記為 PASS**，本 record 不記為 PASS |
| AB-6 | 加油站投影到路段邊界、兩方向各自投影、國道服務區站不算沿線、折返點與途經點檢查點、編號 | SRTE-AC2、AC3、AC4、#25 的 AC | 合成範圍內涵蓋；快照取得、營業時間、油量檢查、封路情境不在本分配 |
| AB-10 | NFR1（`station_ref`、`catalog_version` 追溯）、NFR2（不寫檔、不送請求、不寫 log、訊息無座標、只用配速行程）、NFR4（不合格報錯、無法比對為 `null`、無法重建報錯）；NFR5 不在本分配 | SRTE-AC3、AC5、C19 | 合成範圍內涵蓋 |
| AB-13 | 本 Spec 的 pytest 全數通過、SIA closure、DA phase acceptance | C2、C3；本 record | pytest 與 SIA 的部分以本 record 為證據；**DA phase acceptance 尚未進行**，AB-13 的本 Spec 部分在其完成前不是完成 |

Spec AC 整體涵蓋 §7 分配的可執行部分；未涵蓋者只有 §7 本身已排除或 BLOCKED 的部分，沒有分配缺口。

### 4.3 整合行為

- **路線來源**：Snapshot Mode 的 `routing` 來回路線、`target_gpx` 單向與來回都經同一條 `build_catalog` → `compute_ridden_share` → RI → `compute_eta` 路徑通過（SRTE-AC2）。
- **RI 守門（H-4）**：類別不同時 `check_category_scheme` 拒絕（第 249–250 行）；重建後通過再交給 `compute_eta`；沒有幾何時 RI-3 且沒有回傳值（`test_cs4_without_geometry_the_guard_gives_no_catalog_to_compute_eta`）；新配速只搭配新類別（第 278–280 行逐段比對 `typ_seg_time_s`）。
- **整合路徑上的 fail closed**：極大門檻（R1-24-N01 的情形）在整合路徑上都以模組錯誤終止，不回傳目錄（C20）；這是已結案 finding 的整合層佐證，不重開它。
- **加油站與檢查點（H-4）**：兩方向都經過的站有兩個檢查點、國道服務區站在 10 m 內也沒有檢查點、200 m 外的站沒有（第 315–325、380–382 行）；檢查點在折返邊界上的順序符合 CN-2（probe 輸出：`start`、去程站、`turnaround`、回程站、`end`）。
- **涵蓋比例**：未列在 `trip_ids` 的 `T999` 不被使用（第 340 行先證明若被使用就會計入），RS-1 的保留行程隔離在整合層成立（H-3）。

### 4.4 最終 subject 的 verification／audit coverage（治理 §3.8）

- 每個 `src`／`tests` 檔的最終內容都等於其 Ticket 最終 audit subject 上的內容（C10、C11）；Ticket audit 之後的 delta 只有 `docs/governance/records/**`（Bindings 第 7 節的 record-only paths）。
- 跨 Ticket 的整合由 RTE-4 的整合測試與本 SIA 覆蓋；最終 subject 上完整 pytest 兩次通過（C2、C3），沒有 xfail／skip（C5），契約 CLI 通過（C6）。
- 最終 subject 的整合結果受到本 independent audit 的覆蓋。

### 4.5 Traceability 與 boundary 符合性

- **引用鏈**：OC-1 → `derivation-spec-rte.md`（`457146d`）→ Issues #24～#27；四份 Issue 內文的 SHA-256 等於 run record §4，且逐字含 `457146d` 的 §6.0 與各 §6.x（C13）；derivation 之後只追加 §13（C12）。每張 Ticket 的 AB 與 §7 一致。
- **與 first-run derivation §4 的分配一致**：該表 AB-5 為 BLOCKED（SB-3 等）、AB-6 留給 G-RTE／G-SRC、AB-3 的 G-ING 部分、AB-4 由 SPEC-B1 擔主要部分；SPEC-RTE §7 只取 AB-5 的鄉鎮對應（BLOCKED）、AB-6 的投影與檢查點、AB-3 的涵蓋比例、AB-4 的分類與 RI，與之相符。
- **與其他 derived Specs 沒有重疊或矛盾**：SPEC-B1 §7 的 AB-4 是 ETA 本身，並明列 RI-1～RI-3 不在 SPEC-B1（`derivation-spec-b1.md` 第 115、132 行、CL-B1-5）；SPEC-R1 §7 的 AB-1 是路線快照上的路線產生，SPEC-RTE 是其後的切段與檢查點；SPEC-UI0（AB-8、AB-10 NFR5、AB-13）與 SPEC-E1（AB-10、AB-11、AB-13）沒有與本 Spec 相同的內容。SIA-R1-G06 指派給 G-RTE 的「`build_route` 的返工或取代」由 SP-1（以 `build_catalog` 取代、不修改 Spike）處置；SIA-R1-G10 要求的 NFR 部分在 §7 AB-10 列出。
- **整個 boundary 的涵蓋核對**：SPEC-RTE 不是 OC-1 最後一份未結 Spec（first-run §6 的 G-PLN、G-APP、G-SRC、G-ING、G-E2 等仍未 derive，W-RTE-TOWN BLOCKED），依治理 §4.7 與 SPEC-R1 phase acceptance §10.1 第 3 點，全部分配的核對不在本次；事實上的缺口仍是 AB-1 的端到端證據、AB-3 的上傳與摘要、AB-5（含本 Spec 的 BLOCKED 部分）、AB-6 的 G-SRC／G-VAL 部分、AB-9、AB-12 等，由之後的 derivation 承接。
- **Boundary 符合性**：沒有新增 Must、沒有恢復 Scope Reduction、沒有修改契約 2 或 `CONTRACT_VERSION`；實作沒有超出 §6.0 允許的檔案（C9）。沒有 boundary 疑義需要交 Design Authority。

## 5. Findings

### F-SIA-RTE-01 — RTE-1 直接呼叫時的錯誤 chain 與 RTE-2～RTE-4 不一致

- **Severity：Low；non-blocking。**
- **證據**：probe C16。在呼叫者自己的 `except` 區塊內直接呼叫 `segment_route`（例如 lat 超出範圍、或不合 SG-5 的門檻字串）時，拋出的 `SegmentingError` 的 `__context__` 是呼叫者正在處理的例外（`segmenting.py` 的 `raise` 沒有像 `checkpoints.py:533–536`、`coverage.py:438–441`、`rebuild.py:244–247` 那樣清除）；同樣情形經 `build_catalog`、`compute_ridden_share`、`check_category_scheme`／`rebuild_catalog` 時都是 `None`。另外，直接呼叫 `parse_category_scheme` 時，4301 位以上的門檻拋出 Python 自己的 `ValueError`（已是 R1-24-N01 的內容，不重開）。
- **依據與判定**：CL-RTE-1 第 4 項明定 `AdoptedRoute`（RTE-1 的輸入）不在其列、#24 的結案不受影響；被帶上的 context 是呼叫者自己的例外，不是 `routes` 從路線資料產生的內容，`SegmentingError` 本身的訊息沒有座標（DD-RTE-3 成立）。產品路徑經 `build_catalog` 或 `rebuild_catalog` 時沒有這個差異。所以不是契約違反，只是跨模組行為不一致的觀察。
- **Disposition**：不需修正。提醒 G-PLN 的整合者：主程式以 `build_catalog`／`rebuild_catalog` 取得路線目錄，不直接把 `segment_route` 的例外連同其 chain 送進 log 或畫面（與 C-24-2 同類）。**Owner**：Design Authority（G-PLN derivation）。依治理 §1.2，這只是 tracked item，不是新工作。

### F-SIA-RTE-02 — `routes/__init__.py` 的模組說明仍寫 Spike

- **Severity：Low；non-blocking。**
- **證據**：`src/moto_copilot/routes/__init__.py:1` 是 `"""Route catalog (Pre-Spec Technical Spike, M1-B)."""`，而 package 現在也匯出產品的 `build_catalog`、`compute_ridden_share`、`rebuild_catalog` 等（第 3–13 行）。
- **依據與判定**：§6.0 只允許 RTE Tickets 在 `__init__.py`「只增加匯出」，所以 Executor 不改它是對的；這不是任何 AC 或 E-7 的違反，只是說明文字落後於現況。
- **Disposition**：併入 TI-RTE-DOC-1／G-DOC 的文字同步（建議，不是本 Spec 的 AC）。**Owner**：Design Authority（G-DOC）。

沒有 Critical、High 或 Medium finding；沒有 blocking finding。沒有需要 Design Authority 裁決的契約 ambiguity 或 boundary 疑義。

## 6. NOT VERIFIED、BLOCKED 與不得記為已涵蓋的事項

| 項目 | 狀態與理由 | Required authority |
| --- | --- | --- |
| W-RTE-TOWN（路段對應鄉鎮，SB-3） | **BLOCKED／NOT RUN**；沒有 Ticket，不在本 subject；**AB-5 不記為 PASS** | acceptor（氣象署授權碼、C3 的執行指示、界線資料的取得指示），之後 DA |
| NV-RTE-1（加油站資料集是否有經緯度與可判定 `on_freeway` 的欄位、`station_ref` 取哪個欄位） | **NOT VERIFIED**：本 review 無網路，也不讀資料集；FP-2 的國道判定依資料集欄位，未核對 | acceptor（網路請求的指示）；G-SRC 的 DA（TI-RTE-SRC-1） |
| NV-RTE-2（真實路線、真實配速行程、真實軌跡點距上的 FP-3 門檻、曲率分類、`ridden_share_pct` 的表現與效能） | **NOT VERIFIED**：需要私有資料與真實路線請求；本 review 只用合成資料 | acceptor（RB-7、第一次真實路線請求的指示） |
| CL-RTE-2 之外的性質（`decision-20261119-issue26-qda-escalated.md` §6） | **不記為已驗證**：`ridden_share_pct` 的反向不變作為一般性質；同一條路在任何軌跡點距下都 ≥ 95；真實路線與真實配速行程上的表現；合成資料上的任何數字 | —（A-5 只供 acceptor 知悉） |
| `T901`～`T903`、`T999` 是否與真實行程代號重疊 | 未核對（需要讀私有的行程清單）；它們對應的是合成軌跡，沒有真實行程的對應，所以不影響 E-3 的判定 | acceptor（若需要核對，RB-7） |
| Issues #24～#27 在 GitHub 上的現況（是否已關閉、內文是否仍相同） | 未核對：本 review 不連 GitHub；只以 pack 所附原文對 run record §4 的 hash 與 derivation 原文核對（C13） | Orchestrator（若需要） |
| §8.2 列出的項目 | **不記為已涵蓋**：鄉鎮對應；加油站資料集的欄位、取得與 `on_freeway` 的來源；營業時間、`station_status`、油量、FuelPlan、規則 2；simulated 標記；封路情境；RouteSummary 與 PlanResult 的組裝（含 `distance_m`、`leg_length_diff_pct`、`turnaround_checkpoint_id` 的填寫）與涵蓋比例句子的選用；路線請求的解析與途經點位置的來源；主程式在每一次 ETA 前呼叫 RI 守門的接線；路線目錄的檔案格式、保存與凍結；配速行程裁切後軌跡的取得；真實路線與行程上的表現；`DESIGN.md`、`docs/spec/` 的文字同步 | 各承接的 DA derivation；真實資料的部分 acceptor |

以合成資料得到的結果只證明程式在這些合成案例上的行為，不描述產品在真實路線上的表現。E1 Lite 與 E2 都沒有執行，本 record 的任何數字都不是 E1 Lite 或 E2 的結果。

## 7. Tracked items 的 owner 與 authority（核對）

| Item | Owner／required authority（依其來源 record） | 核對 |
| --- | --- | --- |
| A-5（`ridden_share_pct` 沒有一般性的反向相同保證、稀疏軌跡可能低估；改變須修改已裁決的 7.11 第 10 項） | acceptor 知悉；Orchestrator 在 run 回報中轉達（escalated record 第 286 行） | 有 owner 與 authority |
| TI-RTE-PLN-1（每次 `compute_eta` 前呼叫守門、途經點交給 `build_catalog`、`routing` 的 `name`、`ridden_share_pct` 填入 RouteSummary、`distance_m` 與 `total_length_m` 的區分；含 C-27-3、C-27-4） | DA（G-PLN） | 有 |
| TI-RTE-PLN-2（WP-4：對到起點或終點的途經點不能排休息） | DA（G-PLN） | 有 |
| TI-RTE-SRC-1（FP-1 欄位、`on_freeway`、`station_snapshot_version`；CL-RTE-5 第 3 項；simulated 標記） | DA（G-SRC）；資料集取得需 acceptor 的網路指示 | 有 |
| TI-RTE-CON-1（`ridden_share_pct` 在 Plan Schema 的序列化） | DA（G-CON） | 有 |
| TI-RTE-ING-1、TI-RTE-ING-2（提供 `trip_ids` 各行程的全部裁切後軌跡、不開保留行程、紀錄缺口與條件 D） | DA（G-ING） | 有 |
| TI-RTE-E2-1（E2 Oracle 讀凍結的路線目錄） | DA（G-E2） | 有 |
| TI-RTE-DOC-1、TI-RTE-DOC-2、TI-RTE-26-1（文字同步；`coverage.py:53–55` 可寫得更精確） | DA（G-DOC） | 有 |
| TI-RTE-TOWN-1（W-RTE-TOWN 承接時是否修改 `contracts/`） | DA（SB-3 關閉後的 derivation） | 有 |
| NV-RTE-1、NV-RTE-2 | 見第 6 節 | 有 |
| R1-24-N01（極大整數門檻的 hardening）、C-24-2（`SegmentedRoute` repr 含座標）、C-25-4／C-25-5／C-25-7、C-25-1、C-27-5（可變 dict） | DA（含 G-PLN／G-SRC）；依 run record §8.1 | 有 |
| F-SIA-RTE-01、F-SIA-RTE-02（本 record） | DA（G-PLN；G-DOC） | 有 |

## 8. 結論

- SRTE-AC1～SRTE-AC6 在最終 subject `cfb92af` 上 **PASS**（以合成資料與程式閱讀為範圍）；治理 §4.7 的五個範圍逐項核對，沒有 blocking finding。
- AB-5 **不是 PASS**（W-RTE-TOWN BLOCKED）；NV-RTE-1、NV-RTE-2 **NOT VERIFIED**（acceptor）；§8.2 的項目不記為已涵蓋。
- 本 record 是 SPEC-RTE 的 Spec Integration Audit closure 的證據；它**不是** Design Authority 的 phase acceptance，也不是 run completion 或 release authorization。DA phase acceptance 仍須另行進行並引用本 record（orch-default §7 P10）。
- 需要其他 authority 的事項：上表的 acceptor 項目（W-RTE-TOWN、NV-RTE-1、NV-RTE-2、A-5 的知悉）；本 SIA 沒有新的 routing signal。

Verdict: PASS
