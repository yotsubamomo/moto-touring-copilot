# Worklog — Issue #21（SPEC-E1 E1-5）熟悉度與路線引擎路段的幾何（`experiments/e1_lite/geometry.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #21（SPEC-E1 E1-5），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **Q-DA-21-1 已由 DA 裁決（CL-E1-15；`decision-20261119-issue21-qda.md`）→ R-21-2～R-21-4 的修正完成，回報 `DONE_WITH_CONCERNS`（第 10 節）**：pytest `3433 passed`；等待 R1。以下為先前狀態：**Executor 回報 `NEEDS_DA`**：實作與測試完成，AC(1)～AC(7) 與 R-21-1 都有測試證據（第 6 節），pytest `3432 passed`。只有一項語義需要 Design Authority：AP-8「取整數百分比」的取整方式（Q-DA-21-1，第 7 節），目前的實作是暫定的「捨去小數」，隔離在一個函式中。其他 concerns 不阻擋本 Ticket。Independent audit 尚未進行。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | **DA 裁決後的修正 commit `1a8637a65845117c89f9b8452e485c258c1f1479`（`1a8637a`），修正的 BASE `aec9ca2`**（第 10 節）。以下為先前內容：branch `oc1-run3-e1-rte`；BASE `86d5f1421325e867ad240cc86af77c01b35c2e57`（`86d5f14`）；實作 commit `06c63a23b4f35e677cf79259519a2c02020f9971`（`06c63a2`）。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-19 |

## 1. Contract reference

- **Ticket**：Issue #21 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-21-body.md`）以 `sha256sum` 重算為 `777ebf4fcf3c63e2642d8f032ac36d8c040b145d28638df279126fafdb1682cf`，等於派工內容所述 run record 第 4 節的值。內文是 SPEC-E1 第 6.0 節全文＋第 6.5 節全文＋引用行（SPEC-E1 v1，commit `f61768d`，第 4 節；OC-1）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md`）全文，特別是第 4.1 節 AP-3、AP-6、AP-8、第 4.2 節 RE-2、RE-3、RE-5～RE-8、第 4.4 節 DD-E1-2、第 6.0 節（禁令、E-1～E-7）、第 6.5 節（E1-5 的範圍、AC(1)～(7)、排除、依賴、高風險類別 H-2、H-3）、第 13 節 CL-E1-1～CL-E1-14。
- **契約的一部分**：`decision-20261119-issue20-qda.md` 第 1.5 節 **R-21-1**（CL-E1-8：RE-6 的「得到的列全部可計時（AP-3）」依 CL-E1-8 判定；domain 外的列是錯誤，不是「未比較」；取列與 E1-4 相同，不另寫一份條件）。
- **其他 clarifications 與 #21 的關係**：`decision-20261119-issue20-qda2-escalated.md`（CL-E1-9、CL-E1-10）第 266、303 行寫明 #21 沒有新要求（不呼叫 AP-7 的計數）。`decision-20261118-issue17-c171.md`、`decision-20261118-issue18-c181.md`、`decision-20261119-issue18-qda.md`、`decision-20261119-issue18-qda1-escalated.md`、`decision-20261119-issue19-qda.md` 都寫明 #21 沒有影響（純函式，不讀寫檔案、不解析清單）。核對第 13 節後沒有衝突：本模組不計算雜湊、不解析 JSON、不寫出任何檔案。
- **依賴（引用，不修改）**：E1-4 `experiments/e1_lite/metrics.py`（commit `86cac15` 的內容；`thresholds_from_scheme`、`_compare_trip`、`REASON_NO_PACE`、`REASON_NO_TRAINING`）；`src/moto_copilot/ingest/` 的 `IngestParams`、`TrackPoint`、`build_rows`、`to_public`、`haversine_m`，`ingest/segments.py` 的 `clean_points`、`trim_ends`、`TripReport`、`EARTH_RADIUS_M`；`src/moto_copilot/pace/table.py` 的 `timed_rows`（CL-B1-12）。worklog `issue-20.md` 的 C-20-4、C-20-5。
- **先例（只讀原始碼，沒有執行）**：`experiments/cr01_checks/routing_c1_curvature.py` 的 `passes`（300 m、2 km 的寫法）與 `candidates`（15 km、重複地標即停的寫法）；`src/moto_copilot/routes/catalog.py` 的 `_sample`（每 100 m 的取樣）。
- **分析計畫**：`experiments/e1_lite/ANALYSIS_PLAN.md`（`E1-AP-v1`）是 SPEC-E1 的轉寫，以 SPEC-E1 為準。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）§2.1 第 5 項、§2.3、§4.2。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.2（H-2）、§3.3（H-3）、§5（self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a5b48e7c14b6b5c08.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #21 E1-5」。
- Executor 自行觀測（`06c63a2` 之後、寫本 worklog 之前，掃描該 `jsonl` 中 `type = assistant` 的訊息）：agentId `a5b48e7c14b6b5c08`，(`claude-opus-5-5`, `high`) 77 則，集合只有一個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個數字內，Orchestrator 採用本 return 前須自行核對全部 assistant 訊息。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3 全文、SPEC-E1 全文（含第 13 節）、Issue #21 原文（核對雜湊）、`decision-20261119-issue20-qda.md` 全文（R-21-1）、`decision-20261119-issue20-qda2-escalated.md` 中提到 #21 的段落、其他 decision records 中提到 #21／E1-5 的段落、高風險類別 record §3.2～§5、worklog `issue-20.md`（格式、C-20-4、C-20-5）；程式：`experiments/e1_lite/metrics.py` 全文、`ingest/segments.py` 全文、`ingest/__init__.py`、`pace/__init__.py`、`pace/table.py` 第 1–140 行（`timed_rows`、`classify`）、`routes/catalog.py` 第 1–147 行、`routing/valhalla.py` 的 `decode_polyline6` 介面、`contracts/validate.py` 的 `validate_derived_segments`；`experiments/cr01_checks/routing_c1_curvature.py` 的檔首與第 84–175 行（只讀原始碼）；`SPEC-001` 7.11 第 10 項與 `ridden_share_pct` 欄位；`pyproject.toml`、`tests/conftest.py`、`tests/test_e1_metrics.py` 與 `tests/test_e1_freeze.py` 的檔首；`docs/conventions/git-commit-rules.md`。
2. 新增 `experiments/e1_lite/geometry.py`（範圍 (a)～(f)，第 4 節）。
3. 新增 `tests/test_e1_geometry.py`（54 個案例），全部以合成資料執行。
4. 突變檢查（第 6 節 E-6）：46 種突變全部被測試抓到（第一次 46 種中 1 種漏網，補測試後抓到）。
5. 全套 pytest：`3432 passed`（E-1）。
6. 依 SA-1 在 topic branch 作本機 commit `06c63a2`；commit 前以 `git diff --cached --name-only` 確認暫存的只有上列 2 個檔案，不含 `.env`、GPX、FIT、`data/` 或測試的暫存檔。
7. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有執行 `experiments/` 下任何既有腳本；沒有發出網路請求；沒有執行 E1 Lite；沒有修改 `metrics.py`、`freeze.py`、`ANALYSIS_PLAN.md`、`src/moto_copilot/` 任何既有模組、既有測試、`DESIGN.md`、`docs/spec/`、任何 decision／audit／run record。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-21-1 | **「裁切後的軌跡」＝`ingest.build_rows` 切成路段的那一段點**：以凍結的 `IngestParams` 經 `ingest.segments.clean_points`（去掉時間不遞增與 GPS 跳點）與 `trim_ends`（兩端各裁 `trim_m`）得到的點，與 `build_rows` 的前兩步相同（`trimmed_track`）。結果是 `TrimmedTrack`（裁切後的點、輸入的原始點、每個裁切後的點在原始點中的位置、凍結參數），只在記憶體中，不出現在任何輸出。參考行程也以同一個函式產生 | AP-8、RE-2、RE-6 的「裁切後的軌跡」；契約 1 的裁切由 `ingest` 定義（不另寫一份） |
| D-21-2 | **沿軌跡的距離**：裁切後軌跡相鄰點的 haversine 距離累加（含停止時的點）。RE-2 的 2 km、RE-3 的 15 km、AP-8／RE-5 的取樣都用它 | RE-2、RE-3「沿軌跡的距離」的字面讀法。C1 先例以 `moving_path`（去掉停止時的點）計算；兩者只差停止時 GPS 漂移的距離。見 C-21-2 |
| D-21-3 | **每 100 m 取樣**：從線的第一點開始，在 0、100、200…m（至線長）處沿線內插取一點；終點不另加（除非恰在 100 m 的倍數上）。與 `routes.catalog._sample` 的取樣間距相同 | AP-8、RE-5「每 100 m 取一點」；SPEC-001 7.11 第 10 項「沿用路線目錄既有的取樣」 |
| D-21-4 | **AP-8 的接近**：取樣點與任一參考行程的裁切後**軌跡點**的 haversine 距離 ≤ 50 m。格網只用來縮小候選，判定一律用 haversine。連續接近的取樣點少於 3 個的片段不計入；比例的分子是計入的取樣點數，分母是全部取樣點數；`overlap_pct` ≥ 50 為 `familiar`，否則 `unfamiliar` | AP-8 原文（「軌跡點」、「50 m 內」、「連續接近少於 3 點的片段不算」、「≥ 50% 為熟悉」） |
| D-21-5 | **整數百分比的取整**：捨去小數（`100 × 接近的點數 // 全部取樣點數`，整數運算），在 `_whole_pct`；熟悉＝這個整數 ≥ 50，等價於「接近的點數 × 2 ≥ 全部取樣點數」；只有全部接近時才是 100。`test_overlap_pct_drops_the_fraction`、`test_overlap_pct_is_100_only_when_every_sample_is_near` 證明 | **CL-E1-15**（`decision-20261119-issue21-qda.md` 第 1.3 節；R-21-2）。原為暫定的 Q-DA-21-1（第 7 節），已裁決 |
| D-21-6 | **沒有參考軌跡**時 `overlap_pct` 與 `familiarity` 是 `None`（`n_near` 也是 `None`，`n_samples` 照算）。行程本身的裁切後軌跡少於 2 點、或某一趟參考行程沒有任何點時報錯（`ValueError`），不回傳 `null` | AC(1)「沒有參考軌跡時是 `null`」；其他情形不補值（fail closed）。見 C-21-4 |
| D-21-7 | **經過（RE-2）**：與地標的 haversine 距離 ≤ 300 m 的軌跡點屬於一次接近；同一地標相鄰兩個 300 m 內的點沿軌跡相隔 > 2 km 時分成兩次。每次接近取距離最小的點（相同時取第一個）。輸出 `{landmark, index, along_m}`，依（`index`，名稱）排序 | RE-2；C1 先例 `passes` 的寫法（相同常數、同一種分次方式） |
| D-21-8 | **地標**：`{name, lat, lon}` 的 mapping（可另有欄位，如出處，不讀）；名稱必須非空且不重複，座標必須是範圍內的有限數，否則報錯 | RE-1 的地標檔欄位；名稱重複會使 RE-3 的「同一個地標」無法判定 |
| D-21-9 | **選取（RE-3）**：經過依（`index`，名稱）排序後，從 i 起找最小的 j，使沿軌跡距離 ≥ 15 km 且 i～j（含兩端）沒有同一個地標兩次；遇到重複就放棄這個 i（之後的 j 也必然重複），改從 i＋1 開始；成段後從 j 開始。經過的 `along_m` 與順序不一致時報錯 | RE-3；C1 先例 `candidates` 的寫法；AC(3)「結果確定、不受輸入地標清單順序影響」 |
| D-21-10 | **相符（RE-5）**：兩條線各每 100 m 取樣；「在…120 m 內」量的是取樣點到另一條**線**（任一段折線上的任一點）的距離，以子軌跡第一點為中心的局部等距投影計算；比例以整數運算判定 ≥ 95%（`100 × 內 ≥ 95 × 全部`）。同方向：子軌跡取樣點中離路線起點最近者（haversine，相同取第一個）的序號**嚴格小於**離路線終點最近者 | RE-5。路線的頂點可能相隔數公里（解碼後的 polyline 只在轉彎處有點），量到「點」會使直路被判為不在路線上；C1 先例的 `align_to_route` 以 25 m 的細取樣比對，效果也是量到線。見 C-21-2 |
| D-21-11 | **子軌跡的列（RE-6）**：子軌跡＝裁切後軌跡的 `start_index`～`end_index`（含兩端）。交給 `ingest.build_rows` 的是**行程原始點中這兩點之間的全部點**（含 `ingest` 清理時會丟掉的 GPS 跳點），參數是 `dataclasses.replace(凍結參數, trim_m=0.0)`。`build_rows` 會以相同規則再丟掉跳點，並像整趟一樣把跳點之後的路段標為 `suspect`；若只交裁切後的點，跳點已不存在，該路段會被誤標為 `ok`（`test_ac5_a_sub_track_with_a_gps_jump_is_suspect_and_not_compared` 同時證明這一點）。輸出公開版的列（`to_public`，沒有 `start_time`） | RE-6「以 `ingest.build_rows` 處理子軌跡……停止步的判定相同」；契約 1 的 `suspect` 語義。子軌跡起點附近的清理脈絡較短，見 C-21-6 |
| D-21-12 | **可計時的判定（RE-6，R-21-1）**：列的複本把 `trip_role` 改為 `pace` 後交給 `pace.timed_rows`（與 E1-4 保留行程的做法相同）；取到的列數等於全部列數才「可計時」，否則 `subtrack_has_untimed_segments`。`timed_rows` 對 domain 外的形狀（`ok`＋有類別＋曲率 `null` 等）拋出的 `ValueError` 不攔截，直接傳出。`build_rows` 沒有產生任何列時報錯（子軌跡至少 15 km，實際上不會發生） | R-21-1；CL-E1-8 第 1～3 項 |
| D-21-13 | **M1（RE-7）**：以 E1-4 的 trip record（`loo_comparison` 的該趟記錄，或 `holdout_comparison` 的該趟記錄；需要 `trip_id`、`category_scheme`、`pace`、`baselines`）呼叫 `metrics.thresholds_from_scheme` 與 `metrics._compare_trip`，取「全部」組的 `m1_moving_s`、`m1_ride_s`。類別依該折（或研究用配速表）的門檻重新分類，不用列上的 `seg_category`。缺配速的類別→E1-4 的 `category_without_pace:<類別>`；該折沒有配速表（`category_scheme` 為 `None`）→E1-4 的 `no_training_segments`。record 的 `trip_id` 與列不同時報錯 | 範圍 (f)「呼叫 E1-4 的預測函式」；RE-7；DD-E1-2（不另寫一份）。`_compare_trip` 是 E1-4 的內部名稱，只呼叫、不修改。見 C-21-7 |
| D-21-14 | **誤差（RE-8）**：e＝（預測 − 實際）÷ 實際，四個：引擎時間對實際移動時間、引擎時間對實際騎乘時間、M1 移動對實際移動、M1 騎乘對實際騎乘；兩種定義並列，不宣稱哪一個是引擎時間的對應定義。「未比較」的原因依 RE 的順序取第一個：RE-5（`route_differs_from_trip`）→ RE-6（`subtrack_has_untimed_segments`）→ RE-7（E1-4 的原因）。`engine_time_s` 必須是大於 0 的有限數；路線錯誤代碼（RE-4）不是本函式的輸入 | RE-8；AP-6 的誤差定義。見 C-21-5 |
| D-21-15 | **E1-4 的載入**：`geometry.py` 以 `import metrics` 匯入同目錄的 `metrics.py`（腳本在 `experiments/e1_lite/` 執行時 `sys.path[0]` 就是該目錄）；沒有新增 `__init__.py`。測試在載入 `geometry.py` 前暫時把該目錄加入 `sys.path`，載入後移除；`geometry.metrics` 就是 E1-4 的模組 | C-20-5（HOW）；不為整理新增 package layout（root `CLAUDE.md`） |
| D-21-16 | **RE-8 的彙總不在本 Ticket**：本模組提供每一段的結果（範圍 (f)「一段的……誤差」）；以段為單位的彙總（段數、涵蓋的趟數、MAPE、平均帶符號誤差、沒有任何一段的趟數）沒有實作 | 範圍 (a)～(f) 只列到一段；報告屬 E1-7。見 C-21-3 |

公開介面（名稱屬 HOW）：`trimmed_track(points, params) -> TrimmedTrack`；`overlap(track, references)`（(a)）；`landmark_passes(track, landmarks)`（(b)）；`select_segments(passes)`（(c)）；`route_match(track, segment, route_points)`（(d)）；`segment_rows(track, segment, *, trip_id, trip_role, route_id)`（(e)）；`segment_comparison(timing, match, fold, *, engine_time_s)`（(f)）；常數 `SAMPLE_STEP_M`、`NEAR_M`、`MIN_NEAR_RUN`、`FAMILIAR_MIN_PCT`、`PASS_M`、`SEPARATE_PASS_M`、`MIN_SEGMENT_M`、`MATCH_M`、`MATCH_SHARE`、`FAMILIAR`、`UNFAMILIAR`、`REASON_ROUTE_DIFFERS`、`REASON_UNTIMED`。`segment_rows` 與 `segment_comparison` 的輸出含 `trip_id`（公開版的列），只供記憶體中使用；寫到哪裡屬 E1-6／E1-7（RE-9、AP-12：逐趟的資料留在版控外）。

## 5. Artifacts

| 檔案 | 變更（`86d5f14` → `06c63a2`） | 已提交內容的 SHA-256（`git show 06c63a2:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| `experiments/e1_lite/geometry.py` | 新檔 | `36a2d2e018334c02335330fc9bbb142fb1055da526d9c4e46081e225b2806d71` |
| `tests/test_e1_geometry.py` | 新檔（54 個案例） | `bc7be0f01c8203fbfe238959d3ab9612fc833646a7f4b493312d97a7b9be824e` |

`git ls-files --eol`：兩檔都是 `i/lf w/lf`。沒有修改任何既有檔案。`geometry.py` 會成為凍結清單程式指紋（FM-6：`experiments/e1_lite/` 下全部 `.py`）的範圍，凍結之前沒有影響。

## 6. Verification

### E-1 pytest（subject `06c63a2`）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（commit 之後執行）：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 12%]
........................................................................ [ 14%]
........................................................................ [ 16%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 31%]
........................................................................ [ 33%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 41%]
........................................................................ [ 44%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 52%]
........................................................................ [ 54%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 65%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 71%]
........................................................................ [ 73%]
........................................................................ [ 75%]
........................................................................ [ 77%]
........................................................................ [ 79%]
........................................................................ [ 81%]
........................................................................ [ 83%]
........................................................................ [ 86%]
........................................................................ [ 88%]
........................................................................ [ 90%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 98%]
................................................                         [100%]
3432 passed in 95.90s (0:01:35)
```

`--collect-only -q --ignore=tests/test_e1_geometry.py`：`3378`（BASE 的測試）＋ `54`（`tests/test_e1_geometry.py` 單獨收集）＝ `3432`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`tests/test_e1_geometry.py` 單獨執行：`54 passed`。測試後 `git status --short` 為空。

### E-2 AC 對測試

測試檔：`tests/test_e1_geometry.py`（以下省略檔名）。E-1 中全部 PASS。

| AC | 測試 | 結果 |
| --- | --- | --- |
| (1) 重疊比例：相同的軌跡 100%；相距 200 m 的平行軌跡 0%；只有連續 2 個取樣點接近的片段不計入、3 個計入；反方向的相同軌跡 100%；沒有參考軌跡時是 `null`；結果是整數百分比；50% 為熟悉、49% 為不熟悉 | `test_ac1_the_same_track_is_100_percent_and_familiar`（100 個取樣點全部接近）；`test_ac1_a_parallel_track_200_m_away_is_0_percent`；`test_ac1_a_run_of_two_near_samples_does_not_count_and_three_do`（2 點→0、3 點→3%；兩趟參考各 2 點、接成 4 點的一段→4）；`test_ac1_the_same_track_in_reverse_is_100_percent`；`test_ac1_no_reference_trip_is_null`；`test_ac1_the_result_is_a_whole_percentage`（`int`，0～100）；`test_ac1_50_percent_is_familiar_and_49_unfamiliar`（100 個取樣點中 50 與 49 個接近，比例恰為整數，不受取整方式影響）；另 `test_overlap_near_is_within_50_m_of_a_reference_point`（49.9 m 接近、50.1 m 不接近）、`test_overlap_refuses_what_it_cannot_sample`。**取整（CL-E1-15，R-21-3）**：`test_overlap_pct_drops_the_fraction`（200 個取樣點中 99 個接近→49、不熟悉；兩種四捨五入都會得 50）；`test_overlap_pct_is_100_only_when_every_sample_is_near`（200 中 199 個接近→99、熟悉；兩種四捨五入都會得 100）。E-1 見第 10.4 節 | PASS |
| (2) 經過：進入 300 m 內取最近點；301 m 不算；同一地標兩次接近相隔 2.1 km 算兩次、1.9 km 算一次 | `test_ac2_within_300_m_is_a_pass_at_the_closest_point`（以模組自己的距離剛好 ≤ 300 m 的地標得到一次經過，位置在最近點；斜向的地標取最近的點）；`test_ac2_301_m_is_not_a_pass`（301 m，以及剛好超過 300 m 一個浮點位數）；`test_ac2_two_approaches_2_1_km_apart_are_two_passes_and_1_9_km_one[1345.0-2/1245.0-1]`（U 形軌跡；先斷言兩次接近之間的沿軌跡距離恰為 2100／1900 m，再斷言經過數與最近點；相同距離時取第一個）；另 `test_passes_refuse_bad_landmarks` | PASS |
| (3) 選取：A(0)、B(10)、C(16)、D(40) 得到 (A, C)、(C, D)；A(0)、B(5)、A(10)、C(30) 得到 (B, C)；結果確定、不受輸入地標清單順序影響 | `test_ac3_a_b_c_d_gives_a_c_and_c_d`（含索引與長度）；`test_ac3_a_repeated_within_range_gives_only_b_c`；`test_ac3_15_km_exactly_makes_a_segment`（15 km 成段、14.9999 km 不成段、沒有經過時是空的）；`test_ac3_the_result_does_not_depend_on_the_input_order`（經過以五種亂序輸入）；`test_ac3_end_to_end_the_landmark_list_order_does_not_matter`（41 km 的合成軌跡、四個合成地標，地標清單以四種順序輸入，經過與選取的結果相同）；`test_ac3_passes_at_the_same_index_are_ordered_by_name`；另 `test_select_segments_refuses_inconsistent_passes` | PASS |
| (4) 相符：同一條線兩個方向都 100% 且同方向時相符；反方向不相符；一端偏離 300 m 的路線不足 95% 時不相符；邊界 95% 成立 | `test_ac4_the_same_line_matches_with_100_percent_both_ways`（20／20、20／20；另一條只有兩個頂點的路線也相符，證明量的是到線的距離）；`test_ac4_the_reverse_direction_does_not_match`（兩側都 100% 而方向相反）；`test_ac4_a_route_out_and_back_is_not_the_same_direction`（突變檢查後補：兩端最近的是同一個取樣點，「嚴格早於」不成立）；`test_ac4_a_route_whose_end_leaves_by_300_m_is_below_95_percent`（18／20）；`test_ac4_exactly_95_percent_matches`（兩側都恰為 19／20）；`test_ac4_95_percent_is_needed_on_the_trip_side_too`（路線側 100%、子軌跡側 18／20）；`test_ac4_only_the_segment_part_of_the_track_is_the_sub_track`；另 `test_route_match_refuses_bad_input` | PASS |
| (5) 子軌跡的列：在合成軌跡上，子軌跡剛好對齊整趟時，Σ 移動時間與 Σ 短停留等於整趟 `build_rows` 的結果（`trim_m = 0` 的同一參數）；含 `suspect` 的子軌跡記為未比較 | `test_ac5_a_sub_track_that_is_the_whole_trip_has_the_whole_trips_times`（25 km、有短停留與長停留的合成行程；子軌跡＝整段裁切後軌跡；Σ 移動與 Σ 短停留等於整趟 `build_rows`（凍結參數）的結果，也等於把裁切後的點以 `trim_m = 0` 的同一參數交給 `build_rows` 的結果；短停留 > 0；列與整趟的公開版列完全相同）；`test_ac5_only_trim_m_is_changed_from_the_frozen_params`（spy：參數等於 `replace(FROZEN, trim_m=0.0)`，其他欄位逐一相同）；`test_ac5_a_sub_track_with_a_gps_jump_is_suspect_and_not_compared`（GPS 跳點→與整趟相同的 `suspect`→`subtrack_has_untimed_segments`，實際時間為 `None`）；`test_ac5_a_sub_track_with_a_ridden_recording_gap_is_not_compared`；`test_ac5_a_part_of_the_track_uses_only_its_points`；另 `test_segment_rows_refuses_bad_input` | PASS |
| (6) 輸出的資料結構沒有任何座標欄位（只含名稱、數值與原因），以檢查輸出的鍵證明 | `test_ac6_no_output_carries_a_coordinate`（60 km 合成行程、一趟參考、三個合成地標；收集 `overlap`（有／沒有參考）、經過、選取、每段的 `segment_rows`、`route_match`、`segment_comparison` 的全部輸出，遞迴走訪：沒有 `lat`、`lon`、`coordinates`、`points`、`geometry`、`shape`、`path`、`start_time`、`time` 等鍵；葉節點只有 `str`／`int`／`float`／`bool`／`None`；沒有任何浮點值等於任一輸入座標；沒有形如小數的字串）；`test_ac6_the_output_keys_are_names_numbers_and_reasons`（各函式輸出的鍵集合完全等於文件所列） | PASS |
| (7) 模組不匯入 `read_gpx` 或任何開檔的函式，沒有網路 | `test_ac7_module_imports_only_ingest_pace_e1_4_and_pure_standard_modules`（AST：匯入集合恰為 `__future__`、`bisect`、`datetime`、`math`、`dataclasses`、`metrics`、`moto_copilot.ingest`、`moto_copilot.ingest.segments`、`moto_copilot.pace`；沒有相對匯入；匯入的名稱不含 `read_gpx`、`read_gpx_geometry`、`load_pace_table`、`create_pace_table`）；`test_ac7_module_names_no_gpx_reader_file_or_network_function`（AST 中沒有 `open`、`read_gpx`、`read_text`、`write_text`、`Path`、`os`、`io`、`socket`、`urllib`、`http`、`requests`、`routing`、`get_route`、`SnapshotStore`、`importlib`、`__import__`、`exec`、`eval`、`environ`、`getenv` 等名稱）；`test_ac7_functions_run_without_opening_any_file`（`builtins.open`、`io.open`、`Path.open` 換成一律失敗的替身，七個公開函式依序執行成功） | PASS |
| **R-21-1**（CL-E1-8）：RE-6 的「全部可計時」依 CL-E1-8；domain 內不可計時的列→未比較；取列與 E1-4 相同；domain 外的形狀是錯誤 | **domain 內**：`test_r_21_1_untimed_rows_in_the_domain_are_not_compared[change0/1/2]`（`suspect`、`invalid`、`ingest` 形狀的曲率與類別同為 `null`；整份列通過 `validate_derived_segments`；記為 `subtrack_has_untimed_segments`，不報錯）；`test_r_21_1_the_timed_condition_is_e1_4s_on_holdout_rows_too`（保留行程的列以 E1-4 的方式改標複本，輸出的列仍是 `holdout`）。**domain 外**：`test_r_21_1_an_eligible_row_without_curvature_is_an_error`（`ok`＋`C1`＋曲率 `null`；整份列通過 `validate_derived_segments`；`segment_rows` 與 `segment_comparison` 都以 `ValueError`（`curvature`）失敗，不記為未比較）。**同一個條件**：模組只經 `pace.timed_rows` 判定（AST 匯入測試；突變「domain 錯誤改記為未比較」與「保留行程的列不改標」都被抓到） | PASS |
| 範圍 (f)：一段的 M1 預測與引擎時間的誤差（呼叫 E1-4 的預測函式） | `test_f_m1_is_e1_4s_prediction_for_a_pace_trip_and_a_holdout_trip`（四趟合成配速行程經 `build_rows`→`metrics.loo_comparison`、一趟合成保留行程→`metrics.holdout_comparison`；子軌跡＝整趟時，M1 兩種時間與實際兩種時間等於 E1-4 該趟「全部」組的值）；`test_f_errors_of_engine_and_m1_on_a_hand_computed_segment`（三列、三個類別，手算 M1 與四個誤差）；`test_f_a_category_without_pace_is_not_compared`（`category_without_pace:C3`、`no_training_segments`）；`test_f_reasons_follow_re5_then_re6_then_re7`；`test_f_refuses_bad_input`（引擎時間 0、負數、NaN、無限大、布林、字串、`None`；不同段；另一趟的 record；不合格的 `category_scheme`；缺欄位；宣稱可計時而列不是） | PASS |

其他：`test_trimmed_track_is_the_track_build_rows_cuts_into_segments`（裁切後的點等於以 `clean_points`＋`trim_ends` 獨立算出的點；對應回原始點的同一物件）；`test_trimmed_track_refuses_bad_points`；`test_wording_follows_the_term_rules`（模組文字沒有 `p90`、`percentile`、`coverage`；有「not validated」、「not Google Maps」、「not a whole-trip comparison」、「not an E1 Lite result」）。全部 PASS。

### E-3 合成資料

測試資料全部在測試中以公式產生：
- 位置：`pos(x, y)` 把「基準點以東 x m、以北 y m」換成經緯度，基準點是 0°N、0°E（`test_ac6_no_output_carries_a_coordinate` 用 0.3°N、0.7°E，讓所有座標值都不是 0）。軌跡是直線（`line`）、U 形折返（`u_turn`）與振幅隨距離增加的正弦曲線（`curvy_trip`，約每秒 9 m，在指定的距離插入 45～300 秒的停留）。GPS 跳點是把一點往北移 3 km；未記錄的騎乘是刪去 30 秒的點。
- 時間：合成的時鐘，自 2030-01-01 08:00 UTC 起每點 1 秒（或指定秒數）；`fake_rows` 的 `start_time` 是虛構的 `2030-01-01T16:00:00+08:00`（只在 `to_public` 之前存在）。
- 地標：虛構的名稱 `A`～`D`、`LM`，位置由上述公式產生，不是任何公開地標。
- 行程代號：虛構的 `T901`～`T941`；`ingest_version` 是 `ingest-b1-1`（`IngestParams()` 的預設值）或虛構的 `ingest-test`。
- 配速表：只在記憶體中由 `pace.build_pace_table`（`research-01`，`min_segments = 1`）與 E1-4 建立，沒有寫出任何檔案；手寫的 fold record 數值是為了能手算而選的。

diff 中沒有真實的軌跡、住家附近的座標、行程代號的對應、騎乘時間，也沒有公開地標的座標；沒有嘗試產生與真實保留清單雜湊相符的代號（本模組不計算雜湊）。以合成資料得到的任何數字（重疊比例、經過、段、誤差）都不是 E1 Lite 的結果。

### E-4 沒有網路請求

`tests/test_e1_geometry.py` 有 autouse fixture `no_network`，把 `socket.socket` 與 `socket.create_connection` 換成一律拋出 `AssertionError` 的替身；54 個案例全部在它之下通過。被測模組不匯入任何網路模組，也不匯入 `routing`（AC(7) 的兩個 AST 測試）。

### E-5 修改的既有測試

沒有修改任何既有測試。`tests/test_e1_metrics.py`、`tests/test_integration_b1.py`、`tests/test_integration_r1.py`、`tests/test_ingest.py`、`tests/test_pace_table.py` 等既有測試在 E-1 中照常通過。

### E-6 高風險類別的 self-verification（高風險 record §5 的清單）

這是 Executor 的 self-verification，不是 independent audit。

**H-2（私有騎乘資料與位置）**
- `git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。實作 commit 只含 2 個新檔。
- diff 中的座標、軌跡與時間全部來自 E-3 的公式；沒有任何真實資料或公開地標。
- **輸出不帶出座標（AC(6)）**：六個產生輸出的公開函式（`overlap`、`landmark_passes`、`select_segments`、`route_match`、`segment_rows`、`segment_comparison`）的輸出只有名稱、數值與原因；`TrimmedTrack`（含點）只在記憶體中，任何輸出都不含它。`test_ac6_no_output_carries_a_coordinate` 以鍵集合、葉節點型別與「沒有浮點值等於任一輸入座標」三種方式證明。輸出中的軌跡位置只以裁切後軌跡的索引（整數）表示；`along_m` 是沿軌跡的距離，不是位置。
- **送往第三方的內容**：本模組不連網、不匯入 `routing`（AC(7)）。RE-3 的選取只在本機計算（RE-3 末句）；送往路線服務的內容屬 E1-7。
- **寫出位置**：本模組不寫任何檔案（AC(7) 的執行測試）。逐趟的輸出（含 `trip_id` 的公開版列、經過的地標與索引、每趟的重疊比例）寫到哪裡屬 E1-6／E1-7，依 RE-9、AP-8、AP-12 留在版控外。
- 本模組在真實軌跡上的行為 **NOT VERIFIED**（需要 RB-7 的授權，required authority = acceptor）。

**H-3（實驗與宣稱的誠信）**
- **結果與狀態陳述對應實際執行的 evidence**：本 worklog 的每一項 PASS 都對應 E-1 的執行與 E-2 的測試名稱。沒有執行 E1 Lite、技術檢查或 `experiments/` 的既有腳本；E1 Lite 的任何數字都是 **NOT RUN**（W-E1-RUN，required authority = acceptor，OC-1 §4.2）。
- **凍結前沒有開啟保留行程的程式路徑**：模組不開啟任何檔案，只處理呼叫者已在記憶體中的點；它不建立、不寫出任何配速表（不引用 `create_pace_table`、`build_pace_table`、`loo_folds`）。M1 只經 E1-4 的函式，以呼叫者提供的 fold／研究用配速表的值計算。
- **技術檢查、預覽或 Spike 的結果沒有寫成 E1 Lite 的結果**：模組、測試與本 worklog 沒有引用 C1、C2、試算或 Spike 的任何數字；C1 只被引用為常數與寫法的先例（AP-11 的依據）。
- **第 3.3 節第 4 項的宣稱（E-7）**：模組說明寫明 100 m、50 m、3 個取樣點、50%、300 m、2 km、15 km、120 m、95% 都是「heuristic thresholds set before any result, not validated」；熟悉度是描述性的分層；路線引擎的時間「not Google Maps or general navigation」，一段的比較「not a whole-trip comparison」。`test_wording_follows_the_term_rules` 檢查這些句子，並檢查模組文字沒有 `p90`、`percentile`、`coverage`。
- **突變檢查**（session scratchpad 的 `mutate_e1_geometry.py`：每次替換模組中一段確切文字、跑 `tests/test_e1_geometry.py`、在 `finally` 寫回原始位元組；前後的 SHA-256 都是 `36a2d2e0…6d71`）。**46 種全部被抓到**：

| 類別 | 突變 | 結果 |
| --- | --- | --- |
| AP-8 | 50 m 改 60 m；連續 3 點改 2、改 4；50% 改 51%；熟悉改用 `>`；取整改為四捨五入；沒有參考時回傳 0；最後一段連續接近不結算 | 全部抓到 |
| RE-2 | 300 m 改 301、改 299；300 m 改為不含；2 km 改 1.8、改 2.2 km；最近點取最後一個；不取最近點 | 全部抓到 |
| RE-3 | 15 km 改 14 km；改為嚴格大於；不檢查重複地標；下一段從 j＋1 開始；同索引不依名稱排序；經過不排序 | 全部抓到 |
| RE-5 | 120 m 改 160、改 90；95% 改 90%、改 96%；不檢查方向；方向允許相等（第一次漏網，補 `test_ac4_a_route_out_and_back_is_not_the_same_direction`）；不檢查子軌跡側；不檢查路線側 | 全部抓到 |
| RE-6／R-21-1 | 不把 `trim_m` 改為 0；只交裁切後的點；子軌跡少最後一點；任一列可計時即算可計時；騎乘時間不含短停留；保留行程的列不改標；domain 外的錯誤改記為未比較；不重新核對 timing 的列 | 全部抓到 |
| RE-7／RE-8 | 誤差的符號相反；引擎對騎乘時間改用移動時間；M1 騎乘對移動時間；M1 騎乘取 M1 移動；不核對 fold 的行程；缺配速的類別被忽略；原因的順序 RE-6 先於 RE-5；引擎時間 0 被接受 | 全部抓到 |
| 輸入 | 重複的地標名稱被接受 | 抓到 |

### E-7 用語

見 E-6 H-3 最後兩項。本 worklog 的用語：重疊比例與熟悉度寫作描述性的分層；所有門檻寫作事前寫定、沒有驗證過的啟發式門檻；路線引擎的比較只就一段而言，不是整趟的比較，也不代表 Google Maps 或一般導航；沒有提到 P90、百分位數或覆蓋率。

### 其他核對

- `git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。
- 實作 commit 只含 2 個新檔（`git diff --cached --name-only`）；commit message 依 `docs/conventions/git-commit-rules.md`，沒有 Claude 標記。
- 測試後 `git status --short` 為空；測試沒有寫出任何檔案。

## 7. Concerns

| # | Concern | 建議的 owner／authority |
| --- | --- | --- |
| **Q-DA-21-1**（**已裁決（CL-E1-15）**，`decision-20261119-issue21-qda.md`；行為不改，R-21-2～R-21-4 見第 10 節） | **AP-8「取整數百分比」的取整方式。** AP-8、`E1-AP-v1` 第 64 行與 SPEC-001 7.11 第 10 項都只寫「取整數（百分比）」，沒有寫是捨去小數、四捨五入（半數進位或 Python 的偶數進位）或其他。repo 中寫明取整方式的地方各有不同（`DESIGN.md` §6.1「四捨五入到 5 度／km」、§6.2 保留行程的選取規則「無條件進位」），沒有可沿用的 `ridden_share_pct` 實作（G-RTE 未實作）。後果：比例落在 49.5%～50% 之間的行程，捨去小數是不熟悉、四捨五入是熟悉；其他比例只差顯示的整數。本實作**暫定**為捨去小數（理由：使「≥ 50%」等於「至少一半的取樣點」，與 AP-8 依據欄「大多數取樣點接近」一致，也使 100% 只在全部接近時出現），隔離在 `_whole_pct`，以 `test_overlap_pct_drops_the_fraction_pending_q_da_21_1` 記錄。AC(1) 的 50%／49% 測試用的是恰為整數的比例，不受取整方式影響。**請 DA 裁決取整方式**；若裁決不同，修改只涉及 `_whole_pct` 與該測試。`ridden_share_pct`（G-RTE）用同一句話，建議一併寫定 | **Design Authority** |
| C-21-2 | 兩項以字面讀法寫定、Reviewer 可能有不同看法的 HOW：(a) 「沿軌跡的距離」以裁切後軌跡全部相鄰點累加（D-21-2；C1 先例用去掉停止點的 `moving_path`，差異只在停止時的 GPS 漂移）；(b) RE-5 的「在…120 m 內」量到另一條線，不是到它的頂點或取樣點（D-21-10；量到頂點會使只在轉彎處有點的路線誤判） | Reviewer 知悉；有爭議時 Design Authority |
| C-21-3 | **已裁決（CL-E1-17）**：AP-9 對路線引擎欄位的格計涵蓋的趟數。原文：RE-8 的彙總（段數、涵蓋的趟數、MAPE、平均帶符號誤差、沒有任何一段的趟數）不在本 Ticket（D-21-16）。E1-7 實作時，AP-9（少於 3 趟只列趟數）對「以段為單位」的格是以段數還是涵蓋的趟數判定，SPEC-E1 沒有寫明 | **#23（R-23-14）** |
| C-21-4 | **已裁決（CL-E1-16）**：正式流程不產生 `null`；E1-7 遇到 `null` 在任何輸出之前停止；E1-6 拒絕空的參考集合；#21 不改。原文：承接 C-20-4：沒有參考軌跡時 `familiarity` 是 `None`（AC(1)），而 E1-4 的 `summarize` 對缺標籤或 `None` 報錯。正式流程中配速行程的留一趟有 15 趟參考、保留行程有 16 趟，不會出現 `None`；E1-7 的端到端合成測試若出現，要決定如何呈現（例如不分層或記為未分層），本模組不替它決定 | **#23（R-23-12、R-23-13）**；#22（R-22-7） |
| C-21-5 | RE-4 的路線錯誤代碼（不採用的路線）不是 `segment_comparison` 的輸入：沒有引擎時間的段由 E1-7 直接記為「未比較」並記錄代碼，不呼叫本函式。`segment_comparison` 只接受大於 0 的有限引擎時間 | **E1-7（#23）Executor** |
| C-21-6 | 子軌跡交給 `build_rows` 時從它的第一點重新清理（D-21-11），所以起點之後幾個點的「時間抖動」判定所用的近期速度比整趟短；只有在子軌跡起點附近恰有一步超過 200 km/h 時才可能與整趟不同。與 RE-6 對邊界停等事件的「已知的近似」同類 | Reviewer 知悉 |
| C-21-7 | M1 經 E1-4 的內部函式 `metrics._compare_trip`（D-21-13），沒有修改 `metrics.py`。E1-4 之後若改名或改介面，`test_f_m1_is_e1_4s_prediction_for_a_pace_trip_and_a_holdout_trip` 等測試會失敗，不會靜默改變結果 | Reviewer 知悉 |
| C-21-8 | 真實資料規模下的執行時間 **NOT VERIFIED**（需要私有資料，RB-7）。AP-8 與 RE-5 以格網縮小候選，合成的 60 km 行程在測試中不到一秒 | acceptor（RB-7）；E1-7 的正式執行 |

## 8. Audit status

Independent audit 尚未進行。依 Formal lane，本 Ticket 需要 R1（`primary_reviewer`），audit record 須依高風險 record §5 寫明對 H-2、H-3 的核對。本 worklog 中的突變檢查與 E-6 是 self-verification，不是 audit。

## 9. Remaining work

- 本 Ticket：Q-DA-21-1 已裁決（CL-E1-15），修正見第 10 節；等待 Orchestrator 派 R1，依 finding 作 targeted correction。
- 不屬本 Ticket：開啟 GPX 與產生裁切後軌跡的呼叫端（E1-6、E1-7）；路線引擎時間的取得（E1-7 的 `fetch-engine-times`）；RE-8 的彙總與報告（E1-7）；`ridden_share_pct` 的產品實作（G-RTE）；以真實資料執行的全部步驟（SPEC-E1 第 5 節 G-4～G-13、W-E1-RUN，required authority = acceptor）。

以合成資料得到的任何數字都不是 E1 Lite 的結果。

## 10. DA 裁決後的修正（R-21-2～R-21-4，2026-11-19）

### 10.1 輸入、契約引用與授權

- 派工：Orchestrator（run `run-20261118-oc1-run3`，事件 41）以同一 Executor 續派，R1 之前；BASE `aec9ca2`（branch `oc1-run3-e1-rte`）。
- `docs/governance/records/decisions/decision-20261119-issue21-qda.md` 全文（`sha256sum` 重算為 `b23bae9180adaf593990e67b813450b909aff82f4b1d952468f94396cf28d13e`，與派工內容的 `b23bae91…d13e` 相符）：CL-E1-15（Q-DA-21-1）、CL-E1-16（C-21-4）、CL-E1-17（C-21-3）；R-21-2～R-21-4。`derivation-spec-e1.md` 第 13 節新增的 CL-E1-15～CL-E1-17。
- 可修改的檔案：`tests/test_e1_geometry.py`、本 worklog，以及 `experiments/e1_lite/geometry.py` 的說明文字（不改行為）。沒有修改 `metrics.py`、`freeze.py`、`ANALYSIS_PLAN.md`、`src/moto_copilot/`、其他既有測試、`DESIGN.md`、`docs/spec/` 或任何 decision／audit／run record。
- 沒有新的疑義：裁決寫定了全部需要的語義。

### 10.2 Binding

- 同一 agentId `a5b48e7c14b6b5c08`（`gov-executor`，`description`「Executor: implement Issue #21 E1-5」）。Executor 自行觀測（`1a8637a` 之後、寫本節之前，同第 2 節的掃描方式）：(`claude-opus-5-5`, `high`) 104 則，集合只有一個元素。**這是自我觀測**；Orchestrator 採用本 return 前須自行核對全部 assistant 訊息。
- 沒有使用 bounded assignments，沒有派工任何 subagent。

### 10.3 各項的處理（實作 commit `1a8637a`）

| 要求 | 處理 | 測試／證據 |
| --- | --- | --- |
| **R-21-2**（行為） | 行為不改：`_whole_pct` 仍是 `100 * part // total`，熟悉仍依整數 ≥ 50。只改說明文字：模組說明的 AP-8 一項寫明「a whole percentage with the fraction dropped (CL-E1-15)」與「No reference trip: null (CL-E1-16)」；`_whole_pct` 與 `overlap` 的 docstring 引用 CL-E1-15（`overlap` 另引用 CL-E1-16）。兩個檔案中沒有「provisional」「pending」字樣（`grep -niE` 沒有輸出） | 行為不變的證據：把 `06c63a2` 與 `1a8637a` 的 `geometry.py` 各自去掉全部 docstring 後比較 AST（`ast.dump`），**完全相同**；`git diff` 只有 docstring 行 |
| **R-21-3**（測試） | `test_overlap_pct_drops_the_fraction_pending_q_da_21_1` 改名為 `test_overlap_pct_drops_the_fraction`，docstring 引用 CL-E1-15 第 1、2 項，刪去「Provisional」；既有斷言（200 中 99 → 49、不熟悉）保留。新增 `test_overlap_pct_is_100_only_when_every_sample_is_near`（200 個取樣點的合成直線，參考行程覆蓋 0～19800 m，199 個接近 → 99、熟悉） | 兩個測試在 E-1 中 PASS。突變（10.5）：「取整改為 `round(100 * part / total)`」與新增的「取整改為半數進位」都被抓到 |
| **R-21-4**（紀錄） | D-21-5 去掉「暫定」並引用 CL-E1-15 與 decision record；Q-DA-21-1 標為已裁決（CL-E1-15）；C-21-3 標為已裁決（CL-E1-17），owner 改為 #23（R-23-14）；C-21-4 標為已裁決（CL-E1-16），owner 改為 #23（R-23-12、R-23-13）與 #22（R-22-7）；E-2 的 AC(1) 一列去掉「取整方式待 DA」並列出 R-21-3 的兩個測試；E-1 重跑（10.4）。這些修改在各列中原地進行，第 1～9 節其餘文字不變 | 本節 |

### 10.4 Verification（E-1，subject `1a8637a`）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（commit 之後執行）：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 12%]
........................................................................ [ 14%]
........................................................................ [ 16%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 31%]
........................................................................ [ 33%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 41%]
........................................................................ [ 44%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 52%]
........................................................................ [ 54%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 65%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 71%]
........................................................................ [ 73%]
........................................................................ [ 75%]
........................................................................ [ 77%]
........................................................................ [ 79%]
........................................................................ [ 81%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 88%]
........................................................................ [ 90%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 98%]
.................................................                        [100%]
3433 passed in 102.38s (0:01:42)
```

`3432`（`06c63a2`）＋ `1`（新增的 `test_overlap_pct_is_100_only_when_every_sample_is_near`；改名的測試數目不變）＝ `3433`；`tests/test_e1_geometry.py` 單獨執行 `55 passed`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。測試後 `git status --short` 為空。

### 10.5 突變核對（R-21-3）

session scratchpad 的 `mutate_e1_geometry.py`（第 6 節 E-6 的同一腳本，加入一種）：**47 種全部被抓到**；前後的 `geometry.py` SHA-256 都是 `33eb6002fbec40c7d073e1cc2b5fe3c2ea0c7ca07f4e29bdd802f130a00d3c66`（`1a8637a` 的內容）。與取整有關的兩種：

| 突變 | 結果 |
| --- | --- |
| 取整改為 `round(100 * part / total)`（R-21-3 要求；第 6 節表中「取整改為四捨五入」即此項） | 抓到 |
| 取整改為半數進位 `(200 * part + total) // (2 * total)`（新增） | 抓到 |

其餘 45 種與第 6 節的表相同，全部抓到。

### 10.6 Artifacts

| 檔案 | 變更（`aec9ca2` → `1a8637a`） | 已提交內容的 SHA-256（`git show 1a8637a:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| `experiments/e1_lite/geometry.py` | 只改說明文字 | `33eb6002fbec40c7d073e1cc2b5fe3c2ea0c7ca07f4e29bdd802f130a00d3c66` |
| `tests/test_e1_geometry.py` | 改名一個測試、新增一個（55 個案例） | `749b889be13b4c31e2a92fe7f39206e20c69b38d1489d1ff46560eb7f76380d3` |

`git ls-files --eol`：兩檔都是 `i/lf w/lf`。實作 commit 只含這 2 個檔案（`git diff --cached --name-only`）；本節在另外的 record-only commit。

### 10.7 H-2／H-3 的追加（self-verification，不是 audit）

- H-2：新增的測試只用公式產生的合成直線（0°N、0°E）；輸出的鍵與內容不變。
- H-3：說明文字寫明取整依 CL-E1-15；50% 與取整都是事前寫定的描述性分界，模組說明維持「heuristic thresholds set before any result, not validated」。`ridden_share_pct` 的取整不在 CL-E1-15 內（TI-E1-RTE-1），本模組與本 worklog 沒有把它寫成已裁決。E1 Lite 的任何數字仍是 **NOT RUN**；真實資料的比例分布 **NOT VERIFIED**（RB-7，required authority = acceptor）。

### 10.8 Concerns 與剩餘工作

- Q-DA-21-1、C-21-3、C-21-4：已裁決（CL-E1-15、CL-E1-17、CL-E1-16）。C-21-2、C-21-5～C-21-8：DA 判定沒有契約問題（decision record 第 4 節），維持知悉。
- 沒有新的 concern。
- 剩餘：等待 R1（Orchestrator 派工）；R1 依 CL-E1-15～CL-E1-17 判定。

以合成資料得到的任何數字都不是 E1 Lite 的結果。

## 11. Closure 紀錄（P8，2026-11-19）

本節只記錄 audit 與裁決的歷程與最終狀態；既有各節不改。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。

### 11.1 Audit 與裁決歷程

| 階段 | Record／commit | 結果 |
| --- | --- | --- |
| Executor 實作（BASE `86d5f14`） | 實作 commit `06c63a2`；worklog 第 1～9 節（commit `5972951`） | 回報 **`NEEDS_DA`**：Q-DA-21-1（AP-8 整數百分比的取整）；C-21-3、C-21-4 一併 route（run record 事件 40） |
| DA | `docs/governance/records/decisions/decision-20261119-issue21-qda.md`；`derivation-spec-e1.md` 第 13 節 CL-E1-15～CL-E1-17（run record 事件 41） | **CL-E1-15**（捨去小數，熟悉＝整數 ≥ 50）、**CL-E1-16**（熟悉度為 `null` 的處理）、**CL-E1-17**（路線引擎欄位的小格計趟）；#21 行為不改，R-21-2～R-21-4 |
| Targeted correction（BASE `aec9ca2`） | 實作 commit `1a8637a`；worklog 第 10 節（commit `88f0cec`） | 只改說明文字與測試；pytest `3433 passed`；47 種突變全部抓到；回報 `DONE_WITH_CONCERNS` |
| cycle 1 R1（Codex，fresh，subject `8ad3b24`） | `docs/governance/records/audit/issue-21-c1-r1.md`（SHA-256 `4e1ca10c2efb3b002752cda7e7bcdefffba3be667419d3cbd604ae9ce92cb963`；run record 事件 43） | **`Verdict: PASS`**；沒有 blocking 或 non-blocking finding |

- 最終的實作 commits：`06c63a23b4f35e677cf79259519a2c02020f9971`（`06c63a2`，實作）、`1a8637a65845117c89f9b8452e485c258c1f1479`（`1a8637a`，DA 裁決後的修正）。
- 最終 audit subject：`8ad3b24b22fa46e8b79bc6658c08f762bfaec0c2`（`8ad3b24`）。

### 11.2 Concerns 的最終狀態

| # | 最終狀態 |
| --- | --- |
| Q-DA-21-1 | **已裁決（CL-E1-15）**：捨去小數，以整數運算 `100 × 接近 // 全部`；熟悉＝整數 ≥ 50。行為不改（R-21-2） |
| C-21-2 | DA 判定屬 HOW、沒有契約問題（decision record 第 4 節）；R1 沒有 finding |
| C-21-3 | **已裁決（CL-E1-17）**：AP-9 對路線引擎欄位的格計涵蓋的趟數；交 **#23（R-23-14）** |
| C-21-4 | **已裁決（CL-E1-16）**：正式流程不產生 `null`；交 **#23（R-23-12、R-23-13）**、**#22（R-22-7）**；#21 不改 |
| C-21-5 | DA 判定沒有契約問題；R1 沒有 finding（RE-4 的路線錯誤代碼由 #23 處理） |
| C-21-6 | DA 判定沒有契約問題；R1 沒有 finding |
| C-21-7 | DA 判定沒有契約問題；R1 沒有 finding |
| C-21-8 | 真實資料規模的執行時間 **NOT VERIFIED**；required authority = **acceptor**（RB-7） |

### 11.3 留下的 tracked items

| ID | 內容 | Owner／required authority |
| --- | --- | --- |
| NV-2（R1） | 真實騎乘上的熟悉度分布、路段數與路線相符、GPS 品質的影響、真實規模的效能（C-21-8）：**NOT VERIFIED**；E1 Lite **NOT RUN** | **acceptor**（RB-7、OC-1 §4.2、W-E1-RUN） |
| NV-3（R1） | Executor 的 46／47 種突變的原始腳本與輸出在 session scratchpad（`mutate_e1_geometry.py`），不在 repository；R1 獨立重現了必要的取整突變 | 原 evidence owner＝Executor；需要引用完整突變紀錄時由 **Orchestrator** 取得 |
| NV-1、NV-4（R1） | R1 的 binding 核對與 Issue 原文的 bytes 層級雜湊核對；run record 事件 43 記錄 dispatcher 已核對（`turn_context` 符合；Issue 原文 SHA-256 等於第 4 節的值） | **Orchestrator**（已記錄於 run record） |
| TI-E1-AP8 | 計畫之後若發布新版本，AP-8 一段寫明取整方式（CL-E1-15） | **Design Authority** |
| TI-E1-RTE-1 | `ridden_share_pct` 的取整與 SPEC-001 5.5 的句子、S42 的一致性；CL-E1-15 不適用於它 | **G-RTE derivation 的 Design Authority** |

以合成資料得到的任何數字都不是 E1 Lite 的結果。
