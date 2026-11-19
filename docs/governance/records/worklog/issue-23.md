# Worklog — Issue #23（SPEC-E1 E1-7）E1 的執行程式與端到端的合成整合（`experiments/e1_lite/run_e1.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #23（SPEC-E1 E1-7），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **Cycle 1 R1（`audit/issue-23-c1-r1.md`，`BLOCKING`）後的 targeted correction 完成（R1-23-01、R1-23-02；CL-E1-24 的 R-23-19～R-23-21），回報 `DONE_WITH_CONCERNS`（第 10 節）**：pytest `3743 passed`；等待 R2。以下為先前狀態：**實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(7) 與 R-23-1～R-23-18 都有測試證據（第 6 節），pytest `3711 passed`。Concerns 都不阻擋（第 7 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | **Correction commit `8fd2789aa64c50e0f861942ea1c84627399c9a1f`（`8fd2789`），BASE `245619c`**（第 10 節）。以下為先前內容：branch `oc1-run3-e1-rte`；BASE `f9e3834`；實作 commit `f9985cc96df3004fe257672ce3bf58927b7cea34`。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-19 |

## 1. Contract reference

- **Ticket**：Issue #23 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-23-body.md`）以 `sha256sum` 重算為 `20ed0a5f159e02c7f99b291bf00666e510b3f31dcc5f1221506c93d5aa8986f2`，等於派工內容所述 run record 第 4 節的值。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md`）全文，特別是第 4 節 AP-1～AP-13、RE-1～RE-9、FM-1～FM-8、IS-1～IS-7、DD-E1-2、DD-E1-3、DD-E1-6，第 5 節（12/5 Gate、凍結之後的步驟），第 6.0 節（禁令、E-1～E-7），第 6.7 節（範圍、AC(1)～(7)、排除、依賴、高風險類別 H-1、H-2、H-3），第 13 節 CL-E1-1～CL-E1-23。
- **契約的一部分（R-23-1～R-23-18，全部滿足，對照見第 6 節 E-2）**：
  - `decision-20261118-issue17-c171.md` §2.3：R-23-1（雜湊的規則 T／B，全部經 E1-2 的函式；`pace-geometry` 使用地標檔時依 R-22-2）、R-23-2（輸出 UTF-8、只用 LF；結果中的凍結清單雜湊是規則 T）、R-23-3（竄改與 CRLF 的測試）。
  - `decision-20261118-issue18-c181.md`：R-23-4（表頭、類別與公開版衍生列只取自 `verify_freeze`）。
  - `decision-20261119-issue18-qda.md` §2.4：R-23-5（其他 JSON 輸入用 `parse_strict_json`；`1e999` 在產生任何輸出之前被拒；寫出的 JSON 只用 LF、`allow_nan=False`）。
  - `decision-20261119-issue18-qda1-escalated.md` §6：R-23-6（凍結清單只經 E1-2 的函式；檔名符合 FG-8；合成凍結清單由 E1-3 產生）。
  - `decision-20261119-issue20-qda.md` §1.5：R-23-7（E1-4 的 domain 錯誤在產生任何輸出之前停止，不改記、不略過）。
  - `decision-20261119-issue20-qda2-escalated.md` §5：R-23-8（AP-7 依 `margin_basis` 的標示與說明；`default` 的一句）、R-23-9（留一趟是研究用配速表自己的）、R-23-10（計畫的對照說明）、R-23-11（兩個分支各有 `report` 測試）。
  - `decision-20261119-issue21-qda.md` §2.4、§3.4：R-23-12、R-23-13（熟悉度 `null` 時停止）、R-23-14（路線引擎欄位小格依 CL-E1-17；熟悉度分界以 ID 引用 CL-E1-15）。
  - `decision-20261119-issue22-qda.md` §5.1：R-23-15（地標檔依 CL-E1-18 檢查）、R-23-16（R-22-9 的每一類案例；不匯入 `holdout_eval` 與 `experiments/cr01_checks/`）、R-23-17（只接受 `e1-holdout-archive/1`；不寫入、不刪除、不移動封存目錄中的檔案）。`decision-20261119-issue22-qda2.md` §5（沒有新要求；R-23-17 不變，不讀 `.partial`）。
  - `decision-20261119-issue22-qda3.md` §5.2：R-23-18（CL-E1-23 的代理碼位檢查，與 E1-6 一致）。
- **各 record 中寫給 #23 的其他說明（讀過並處理）**：C-20-4（熟悉度 `null`，由 CL-E1-16 裁決，R-23-12／13 處理）；C-21-3（CL-E1-17，R-23-14 處理）；C-21-4（CL-E1-16）；C-21-5（RE-4 的路線錯誤代碼由 E1-7 直接記為未比較；D-23-8）；C-22-6（封存檔的結構以 `holdout_eval.py` 的模組說明與 D-22-8 為準：D-23-2 的讀法）；TI-E1-AP7（計畫改版時才處理，不屬本 Ticket；本 Ticket 依 R-23-10 以 ID 引用）；`decision-20261119-issue19-qda.md`（#23 沒有新要求：`manifest_id` 取自經 E1-2 核對的清單）。
- **依賴（引用，不修改）**：E1-1 `ANALYSIS_PLAN.md`（只以 ID 引用）；E1-2 `src/moto_copilot/contracts/freeze_manifest.py`（`read_manifest`、`verify_freeze`、`verify_landmarks_file`、`parse_strict_json`、`rule_b_sha256`、`rule_b_file_sha256`、`write_text_once`、`FreezeVerificationError`）；E1-3 `freeze.py`（只在測試中產生合成凍結清單）；E1-4 `metrics.py`（`loo_comparison`、`holdout_comparison`、`summarize`、`conservative_count`、`h1_verdict`）；E1-5 `geometry.py`（`trimmed_track`、`overlap`、`landmark_passes`、`select_segments`、`segment_rows`、`route_match`、`segment_comparison`、`TrimmedTrack`）；E1-6 `holdout_eval.py`（只在測試中呼叫；`run_e1.py` 不匯入）；`ingest` 的 `IngestParams`、`TrackPoint`、`read_gpx` 與 `ingest/__main__.py` 的 `load_manifest`、`select_pace_trips`、`check_pace_entries`、`ManifestError`；`routing` 的 `get_route`、`SnapshotStore`、`decode_polyline6`（DD-E1-2）與呼叫 `get_route` 所需的 `EngineRouteRequest`、`ValhallaClient`、`AdoptedRoute`、`RouteFailure`（見 D-23-7、C-23-1），CLI 另匯入 `routing.http_transport`。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）§2.1 第 5 項、§2.3、§4.2。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.1（H-1）、§3.2（H-2）、§3.3（H-3）、§5（self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a3017e7848276ad0d.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #23 E1-7」。
- Executor 自行觀測（實作 commit 之後、寫本 worklog 時，掃描該 `jsonl` 中 `type = assistant` 的訊息）：agentId `a3017e7848276ad0d`，(`claude-opus-5-5`, `high`) 175 則；另有 1 則 `message.model = <synthetic>`、沒有 effort 的 assistant 項目，是派工者所述網路中斷（API ENOTFOUND）時 harness 寫入的錯誤訊息，不是模型的輸出。由模型產生的訊息集合只有一個元素。是否把該項目視為改變點由 Orchestrator 依 Bindings 第 3.6 節判定。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個數字內，Orchestrator 採用本 return 前須自行核對全部 assistant 訊息。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3（第 0～3.7 節）、SPEC-E1 全文（含第 13 節）、Issue #23 原文（核對雜湊）、第 1 節列的契約 records 中 R-23-\* 與寫給 #23 的段落、高風險類別 record §5、worklog `issue-22.md`（格式、D-22-8、C-22-6）。程式：`freeze_manifest.py`（公開介面與核對函式）、`freeze.py` 的介面、`metrics.py`、`geometry.py`、`holdout_eval.py` 全文；`ingest/__main__.py`、`ingest/__init__.py`、`ingest/gpx.py`、`ingest/segments.py` 的 `IngestParams`；`pace/__init__.py`、`pace/table.py` 的 `create_pace_table` 簽名；`routing/__init__.py`、`source.py`、`store.py`、`valhalla.py`、`http_transport.py`、`request_key.py`、`adoption.py` 的 `evaluate_direction`／`decide_code`、`snapshot.py` 的腿驗證；`tests/test_e1_holdout_eval.py` 的前 410 行、地標案例與 R-22-20 的案例、`tests/test_routing_engine.py` 的引擎替身與編碼器、`tests/routing_synthetic.py`、`tests/conftest.py`、`pyproject.toml`。
2. 在 scratchpad 以合成軌跡（與測試同一產生器）探測：哪些合成軌跡經過哪些合成地標、熟悉度的分布、9 趟與 7 趟時研究用配速表的 `margin_basis`（只用合成資料，沒有讀任何 repo 外的檔案）。
3. 新增 `experiments/e1_lite/run_e1.py`（第 4 節的決定）。
4. 新增 `tests/test_e1_run.py`（58 個測試函式，參數化後 117 個案例），全部以合成資料執行。
5. 突變檢查（第 6 節 E-6）：48 種突變；第一輪 7 種漏網，補 6 個測試（並修正 1 個）後全部被抓到。每次突變後以 SHA-256 確認 `run_e1.py` 還原。
6. 全套 pytest：`3711 passed`（E-1）。
7. 依 SA-1 在 topic branch 作本機 commit `f9985cc`；commit 前以 `git diff --cached --name-only` 確認暫存的只有上列 2 個檔案，不含 `.env`、GPX、`data/` 或測試的暫存檔。
8. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有執行 `experiments/` 下任何既有腳本（`freeze.py`、`holdout_eval.py` 只在測試中以合成資料經 import 呼叫）；`run_e1.py` 只在測試中以合成資料執行，沒有以命令列對任何真實路徑或真實網路執行；沒有發出網路請求；沒有執行 E1 Lite，沒有產生真實結果；沒有在 `experiments/freeze/` 建立任何檔案或目錄（測試中凡是出現 `experiments/freeze` 都是 `tmp_path` 內的合成 repo）；沒有修改任何既有模組、既有測試或其他 E1 檔案、`DESIGN.md`、`README.md`、`docs/spec/`、任何 decision／audit／run record。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-23-1 | **介面**：一個 CLI 四個子命令 `pace-geometry`、`engine-pairs`、`fetch-engine-times`、`report`（參數見模組說明）；每個子命令對應一個 API 函式（同名，底線），另有 `repo_root`（計畫路徑與 FM-6 的解析位置，預設本 repo，CLI 沒有這個參數），`pace_geometry` 另有 `now`、`fetch_engine_times` 另有 `transport` 與 `now`。`--landmarks`／`--no-landmarks`、`--archive`／`--pace-only`、`--engine-times`／`--no-engine-times` 都是必須二選一的明確選擇 | §6.7 範圍 (a)～(d)；與 E1-3、E1-6 相同的介面風格（D-22-1） |
| D-23-2 | **檔案格式**（都是 E1-7 自己寫的、UTF-8、只用 LF、`sort_keys`、`allow_nan=False`）：幾何檔 `e1-pace-geometry/1`（`format`、`title`、`manifest_id`、`manifest_sha256`、`ingest_version`、`data_origin`、`created_at`、`trips`；每趟 `trip_id`、`overlap`（E1-5 `overlap`）、`segments`（與 D-22-8 封存檔的路段同一結構：`segment_rows` 的結果加上 `along_m` 與子軌跡的點））；地標對檔 `e1-engine-pairs/1`（`pairs` 只有 `from`、`to` 的名稱，沒有任何行程的連結）；引擎時間檔 `e1-engine-times/1`（每對 `snapshot_id`、`snapshot_sha256`、`engine_time_s`，或 `route_error`）；公開結果 `e1-results.json`（`e1-results/1`）與 `e1-results.md`；逐趟明細 `e1-trip-details.json`（`e1-trip-details/1`）。封存檔依 C-22-6 以 `holdout_eval.py` 的模組說明與 D-22-8 讀取；幾何檔的路段與它同一結構，所以 `report` 對兩者用同一個檢查 | AP-12、IS-5、R-23-2、R-23-5；C-22-6 |
| D-23-3 | **雜湊的綁定鏈**（R-23-1）：(1) 每一個子命令先以 `read_manifest`＋`verify_freeze` 核對 FM-8 第 (1)～(5) 項；(2) 幾何檔、地標對檔、引擎時間檔都記錄凍結清單的規則 T 雜湊，讀取時必須等於 `read_manifest` 的值，`manifest_id`、`data_origin`（與幾何檔、封存檔的 `ingest_version`）也必須相同；(3) 幾何檔、封存檔、地標對檔、引擎時間檔的規則 B 雜湊由呼叫者給（前一步印出的值，`--geometry-sha256` 等），讀到的位元組不符就停止，解析的就是核對過的位元組；(4) 封存檔另核對 `holdout`（趟數與 FM-5 雜湊）等於凍結清單；(5) 引擎時間檔記錄地標檔、幾何檔、封存檔與地標對檔的雜湊，`report` 核對前三者，並自己由幾何檔（與封存檔）重算需要的地標對，與引擎時間檔的地標對**完全相同**才繼續；(6) 每個用到的快照以 `SnapshotStore.load` 讀取（SPEC-R1 的驗證），檔案的規則 B 雜湊（E1-2 的函式）與 `outbound` 的 `engine_time_s` 都必須等於引擎時間檔。全部在產生任何輸出之前 | FM-8、IS-5「之後的報告只讀封存檔，並核對它的 SHA-256 與它記錄的凍結清單雜湊」、§6.7 範圍 (d)、CL-E1-1 第 2.2 節的表 |
| D-23-4 | （**第 10 節 D-23-17 補正**：原文只對 `engine-pairs` 與非 `--pace-only` 的 `report` 排除封存目錄，不滿足 R-23-17，R1-23-01）**輸出位置**：每個輸出檔必須不存在（`lexists`），所在目錄必須已存在（不建立）；不得在凍結檔目錄、凍結清單所在目錄、`experiments/freeze/`（呼叫者的 repo 與本 repo）之內，也不得在封存目錄之內（R-23-17）。`report` 的公開目錄與私有目錄必須不同、互不包含；三個輸出的檔名固定，三者都檢查完才開始寫。寫入用 E1-2 的 `write_text_once`（`"x"` 模式），寫後讀回以規則 B 核對；印出的是讀回的雜湊。「版控外」是呼叫者的保證，程式不以 git 判定（與 CL-E1-21 第 1 項同一原則） | §6.7 範圍「呼叫者提供」「只寫一次」「兩個呼叫者提供的不同目錄」；H-2（決定輸出位置）；R-23-17 |
| D-23-5 | **`pace-geometry` 的開啟範圍**：行程對照表先以 `parse_strict_json` 解析（R-23-5），再經 `ingest.load_manifest`；`select_pace_trips(trips, requested = 研究用配速表的 trip_ids)`（要求的每一趟都必須是 `pace`，否則在開啟任何檔案之前拒絕）；`check_pace_entries`（CL-B1-11）；兩次讀到的 `trips` 必須相同。`ingest` 的 `ManifestError` 訊息帶 `trip_id` 或路徑，所以只回報規則。開啟前另核對 `IngestParams().ingest_version` 等於凍結清單（RE-6 要求凍結的參數）。參考行程＝研究用配速表的其餘配速行程（AP-8）。熟悉度不是兩個值之一時在寫出幾何檔之前停止（CL-E1-16、R-23-12） | §6.7 範圍 (a)「只經 ingest 的 load_manifest、select_pace_trips、check_pace_entries 開啟配速行程」、AC(5)、IS-1 |
| D-23-6 | **`fetch-engine-times` 的請求**：每一個不同的有方向地標對一個 `get_route` 呼叫，一般模式、`one_way`；`EngineRouteRequest` 的 `origin`／`destination` 是 `kind = landmark` 的地點，`ref_id` 與 `name` 是地標名稱，`definitions` 只有兩個地標的 `{lat, lon}`，`positions` 只有兩個地標的位置。送出的只有 `ValhallaClient` 的路線請求（兩個位置與固定的路線參數）、路線服務自己的 shape 的道路屬性查詢、空的狀態查詢（SPEC-R1 CL-R1-5、CL-R1-9）。`ValhallaClient(transport)` 不傳 endpoint，所以端點是 `routing` 的常數 `VALHALLA_ENDPOINT`；CLI 的 transport 是 `routing.http_transport.https_transport`（只在 CLI 的這個子命令中才匯入），API 的 `transport` 參數只為測試替身。程式沒有任何 endpoint／URL 的參數，不讀環境變數（AST 與行為測試）。超過 30 對時在送出任何請求之前停止。每一對只呼叫一次，不重試；`RouteFailure` 記錄代碼（C-21-5）；`get_route` 拋出的任何例外（SPEC-R1 的 store 錯誤等）使執行停止，不寫出引擎時間檔，已存進快照目錄的快照留著（SPEC-R1 的寫入一次，之後 30 天內的重跑會重用）。引擎時間取自存好的快照的 `outbound` 腿（RE-4） | RE-4、RE-9、H-1、AC(6)；SPEC-R1 R1-2、R1-4 |
| D-23-7 | **`routing` 的匯入**：DD-E1-2 寫「另匯入 `routing` 的 `get_route`、`SnapshotStore`、`decode_polyline6`，只為 RE-4、RE-5」。呼叫 `get_route` 一般模式必須傳入 `EngineRouteRequest` 與 `ValhallaClient`，回傳值是 `AdoptedRoute` 或 `RouteFailure`；這四個名稱是 `get_route` 介面的一部分，本實作把它們讀成 DD-E1-2 所說依賴的一部分，用途仍只為 RE-4、RE-5。CLI 另匯入 `http_transport`（真實傳輸層的唯一模組）。見 C-23-1 | DD-E1-2；SPEC-R1 R1-4 範圍 (e)、(f) |
| D-23-8 | **`report` 的路線引擎欄位**：每段依序：引擎時間檔是路線錯誤代碼時「未比較：`route_error:<code>`」（RE-4、C-21-5）；否則以存在幾何檔／封存檔中的子軌跡點建立 E1-5 的 `TrimmedTrack`（索引 0～n-1），以快照 `outbound` 的 shape（`decode_polyline6`）呼叫 `route_match`（RE-5），把結果的索引換回該段在裁切後軌跡中的原索引，再呼叫 `segment_comparison`（RE-6～RE-8），配速行程用 E1-4 `loo_comparison` 中該趟的折、保留行程用 `holdout_comparison` 中該趟的紀錄（RE-7）。`report` 不開啟 GPX、不連網 | RE-4～RE-8、§6.7 範圍 (d)、C-21-5 |
| D-23-9 | **路線引擎欄位的格（CL-E1-17）**：資料集（配速行程的留一趟、保留行程）× 時間定義（移動、騎乘），引擎時間與 M1 並列在同一組被比較的段上；每格有被比較的段數、涵蓋的趟數（至少一段被比較的不同行程數）、未比較的段數與各原因的段數、沒有任何一段被比較的趟數；涵蓋的趟數 ≥ 3 時另有兩者的 MAPE 與平均帶符號誤差（以段為單位，每段權重相同），少於 3 時沒有誤差的鍵。沒有 MAE、分組或熟悉度分層（CL-E1-17 第 3 項） | CL-E1-17、RE-8、AP-9 |
| D-23-10 | **AP-7（R-23-8～R-23-10）**：每個資料集的 AP-7 是 E1-4 `conservative_count` 的輸出（`margin_coeff`、`margin_basis` 取自 `verify_freeze` 回傳的表頭；趟數、成立的趟數或只有趟數、`by_construction`、說明），加上 `plan_note`（R-23-10 的一句，以 ID 引用 `E1-AP-v1`、`CL-E1-9`，兩個分支都有），`margin_basis = default` 時加上 `margin_coeff_note`（預設值、計入的折少於 8、不是由資料得出的；配速行程與保留行程都加）。`report` 不另寫一套主張；不由係數的值推斷分支 | R-23-8、R-23-10；CL-E1-9 |
| D-23-11 | **R-23-9**：配速行程的留一趟＝`metrics.loo_comparison(verify_freeze 的衍生列, 表頭的 trip_ids, min_segments = 表頭的 min_segments)`；AP-7 的係數與分支取自同一表頭。沒有任何 CLI 參數、環境變數或常數可以改變這些值 | R-23-9 |
| D-23-12 | **保留行程**：`metrics.holdout_comparison(封存檔的衍生列, 表頭, 類別, verify_freeze 的衍生列)`；熟悉度取自封存檔每趟的 `overlap`。封存檔中沒有任何衍生列的保留行程（`build_rows` 對太短的行程不產生列）不會出現在 E1-4 的比較中，所以公開結果另列 `n_archive_trips` 與 `n_archive_trips_without_rows`，不隱藏它們。這只是如實列出計數，不是新的分層 | NFR4、AP-6；IS-4 |
| D-23-13 | **公開結果的內容（AP-12）**：`format`、`title`（`synthetic` 時「SYNTHETIC — not an E1 Lite result」）、`data_origin`、`manifest`（`manifest_id`、規則 T 雜湊、`created_at`）、`analysis_plan`（`plan_id`）、`research_pace`（凍結清單中的設定值：`pace_version`、`category_scheme`、`min_segments`、`method`、`margin_coeff`、`margin_basis`、`n_trips`）、`archive_sha256`（`--pace-only` 時 `null`）、`snapshot_ids`（被用到的快照，排序）、`notes`（AP-12 的各項說明：整趟的定義、可計時路段、同一組行程、小樣本、保守估計不是 P90／百分位數／沒有覆蓋率保證、AP-7 依 CL-E1-9 的對照說明、熟悉度分界依 CL-E1-15 且門檻未驗證、路線引擎不代表 Google Maps 或一般導航且不是整趟比較、兩種時間定義並列與 RE-6 的近似、H1 的資料與開發數字、NOT RUN 的意義、合成時「不是 E1 Lite 的結果」）、`pace_loo`（E1-4 的 `summarize`（全部、熟悉、不熟悉三層）、AP-7、H1）、`holdout`（同上，沒有 H1；`--pace-only` 時 `NOT RUN`）、`route_engine`（D-23-9；`landmarks: null` 時「未比較：地標座標沒有在凍結時提供」（G-10）；`--no-engine-times` 時 `NOT RUN`）。公開結果不列任何地標名稱或地標對，所以沒有經過順序；不含 `trip_id`、座標、日期時間（凍結清單的 `created_at` 除外）、檔名或路徑。逐趟明細（含 `trip_id`）只寫到私有目錄 | AP-12、AC(4)、NFR2、NFR4、NFR5、DD-E1-6 |
| D-23-14 | **重現性**：公開結果不含任何執行時刻；JSON 以 `sort_keys` 寫出，Markdown 由同一份資料以固定格式產生，所以同一組輸入的兩次 `report` 位元組相同（AC(3)）。快照代號由 SPEC-R1 的 hash scope 決定，不含取得時刻 | AC(3)、§6.2 驗收標準 3 |
| D-23-15 | **錯誤與輸出**：每個失敗以 `RunRefused(reason, message, stage)` 離開，訊息只寫規則；`stage` 是 `before_gpx`／`pace_opened`（`pace-geometry`）、`before_requests`／`requests_sent`（`fetch-engine-times`）或沒有（不開 GPX、不連網的子命令），CLI 的標準錯誤依階段寫明寫了什麼、沒寫什麼。其他例外只回報型別名稱。argparse 的錯誤依 `freeze.py`、`holdout_eval.py` 的做法不回顯任何輸入（子命令的 parser 同一類別）。標準輸出只有計數與 SHA-256 | AC(7)；H-2、H-3 |
| D-23-16 | **`sibling` 模組的載入**：`import geometry`、`import metrics`（同目錄），與 `holdout_eval.py`、`geometry.py` 相同；測試在載入時暫時把 `experiments/e1_lite` 加入 `sys.path` | D-22-14；不新增 `__init__.py` |

## 5. Artifacts

| 檔案 | 內容 |
| --- | --- |
| `experiments/e1_lite/run_e1.py` | 新增。E1-7 的 CLI 與 API |
| `tests/test_e1_run.py` | 新增。E1-7 的測試與端到端的合成整合 |
| `docs/governance/records/worklog/issue-23.md` | 本 worklog（record-only commit） |

## 6. Verification

### E-1 pytest（subject `f9985cc`）

```text
$ .venv/Scripts/python.exe -m pytest -q -rxs
........................................................................ [  1%]
........................................................................ [  3%]
........................................................................ [  5%]
........................................................................ [  7%]
........................................................................ [  9%]
........................................................................ [ 11%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 36%]
........................................................................ [ 38%]
........................................................................ [ 40%]
........................................................................ [ 42%]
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
........................................................................ [ 64%]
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
........................................................................ [ 87%]
........................................................................ [ 89%]
........................................................................ [ 91%]
........................................................................ [ 93%]
........................................................................ [ 95%]
........................................................................ [ 97%]
........................................................................ [ 98%]
.......................................                                  [100%]
3711 passed in 105.33s (0:01:45)
```

於實作 commit `f9985cc` 之後執行，exit 0；全數通過，沒有 xfail、沒有 skip（`-rxs` 的摘要中沒有任何 xfail 或 skipped 列）。執行後 `git status --short` 只有本 worklog（未追蹤）。本 Ticket 的檔案單獨執行：`117 passed`。BASE `f9e3834` 時為 3594 個；增加的 117 個全部是 `tests/test_e1_run.py`。

### E-2 AC 與 R-23-\* 對測試（全部 PASS，於 `f9985cc`）

| 項目 | 測試 |
| --- | --- |
| AC(1) 端到端的合成整合：合成 GPX（配速 9、保留 3、排除 1）→ `ingest` 重建（CLI，只開啟 `pace`）→ E1-3 → E1-2 核對 → `pace-geometry` → E1-6 → `fetch-engine-times`（替身傳輸層）→ `report`；兩種比較、五個分組、熟悉度分層、AP-7、H1、路線引擎欄位、未比較的趟數與原因、`data_origin = synthetic`、SYNTHETIC 標題 | `test_ac1_the_synthetic_chain_from_gpx_to_the_report`（重建只開啟 9 個配速 GPX；E1-3 的表是 `loo_rule`；E1-6 寫出封存檔與開封紀錄；JSON 與 Markdown 的內容；`engine-pairs` 也在鏈中）；`test_ac1_the_command_line_runs_the_four_subcommands`（同一鏈經 `main`） |
| AC(2) 竄改凍結清單、研究用配速表、衍生路段表、計畫檔、程式指紋範圍內的任一檔案、幾何檔或封存檔的任一位元組時，`report` 在產生任何輸出之前停止；`user-` 時拒絕（S34、S45） | `test_ac2_any_changed_byte_stops_the_report_before_any_output`（10 案例：凍結清單、研究用配速表、衍生路段表、計畫檔、程式檔改變、程式範圍多一個檔、幾何檔、封存檔、引擎時間檔、快照；每例公開與私有目錄都是空的、沒有開啟 GPX、訊息不含私有內容）；`test_ac2_a_user_pace_table_is_refused_s34_s45`（清單寫 `user-01`）；`test_ac2_a_research_file_holding_a_user_table_is_not_research`（`create_pace_table(kind="user")` 的表放在研究用配速表的位置並記錄其雜湊 → `not_research`） |
| AC(3) 同一組輸入兩次 `report`（不同目錄），公開結果表位元組相同 | `test_ac3_two_reports_of_the_same_inputs_have_the_same_bytes`；`test_ac3_each_output_is_written_once` |
| AC(4) 公開結果表沒有 `trip_id`、座標、日期時間（`created_at` 除外）、檔名或路徑、地標的經過順序；含 `manifest_id`、凍結清單與封存檔的 SHA-256、`snapshot_id` 清單、AP-12 的說明 | `test_ac4_the_public_results_have_no_trip_id_coordinate_time_file_name_path_or_pass_order`（JSON 與 Markdown 都掃描：`T` 加三位數、任何輸入座標的字串、ISO 日期時間只有 `created_at`、輸入的檔名與 `tmp_path`、地標名稱）；`test_ac4_the_per_trip_details_go_to_the_private_folder_only`；`test_ac4_outputs_go_to_two_different_folders_outside_the_frozen_and_archive_folders`（6 案例） |
| AC(5) `pace-geometry` 不開啟行程對照表中非 `pace` 的項目（計數器）；沒有接受保留行程 GPX 的參數 | `test_ac5_pace_geometry_opens_only_the_pace_entries`（audit hook 的 `open` 事件、`read_gpx` 計數器、`os.stat`／`os.lstat` 的替身：保留與排除的 GPX 都沒有被開啟或 stat）；`test_ac5_there_is_no_parameter_for_a_holdout_gpx_file`（四個子命令的選項集合與 API 簽名）；`test_ac5_a_trip_manifest_naming_a_pace_trip_not_in_the_table_or_breaking_ingest_checks_is_refused`；`test_ac5_a_trip_manifest_that_is_not_strict_json_is_refused`；`test_ac5_a_pace_gpx_that_cannot_be_read_fails_after_opening_without_a_geometry_file`；`test_pace_geometry_output_location`（5 案例）；`test_pace_geometry_checks_the_freeze_before_any_gpx`；`test_pace_geometry_refuses_another_ingest_version` |
| AC(6) 請求只含兩個地標的位置；超過 30 對在送出任何請求之前停止；沒有端點或 URL 的參數、不讀環境變數（設定環境變數不改變端點）；不重試；測試沒有網路 | `test_ac6_each_route_request_holds_only_the_two_landmark_positions`（路線請求的 `locations` 恰為兩個地標、鍵集合封閉；道路屬性查詢只帶替身回覆的 shape；狀態查詢是空的；引擎時間等於快照）；`test_ac6_more_than_30_pairs_stop_before_any_request`（31 對：傳輸層 0 次呼叫、沒有輸出、快照目錄空）；`test_ac6_thirty_pairs_are_sent_once_each_and_nothing_is_retried`（30 對：各一次、HTTP 500 記為 `routing_unavailable`）；`test_ac6_an_unreachable_engine_is_not_retried`；`test_ac6_there_is_no_endpoint_parameter_and_no_env_variable_is_read`（CLI 選項、API 簽名、AST）；`test_ac6_h1_env_variables_do_not_change_the_endpoint`（9 個代理與端點類環境變數下經 `main`，每個 URL 都是 `VALHALLA_ENDPOINT`）；`test_ac6_a_pair_whose_landmark_is_missing_or_a_changed_pairs_file_stops_before_any_request`；`test_ac6_a_store_error_stops_and_writes_no_engine_time_file`；autouse `no_network`（`socket.socket`、`create_connection`、`getaddrinfo` 都會使測試失敗） |
| AC(7) 每個子命令的標準輸出只有計數與 SHA-256 | `test_ac1_the_command_line_runs_the_four_subcommands`（每一行都符合 `<名稱>: <整數或 64 位十六進位>`，標準錯誤為空）；`test_ac7_argument_errors_do_not_echo_values`（5 案例）；`test_ac7_a_refusal_on_the_command_line_names_the_rule_only` |
| R-23-1 規則 T／B，全部經 E1-2 的函式；`pace-geometry` 的地標檔依 R-22-2 | `test_ac5_pace_geometry_opens_only_the_pace_entries`（幾何檔記錄的凍結清單雜湊＝規則 T）；`test_ac4_the_public_results_...`（結果中的值＝規則 T、封存檔＝規則 B）；`test_ac6_each_route_request_...`（快照＝規則 B）；`test_r23_3_*`；`test_r23_15_a_landmark_file_that_does_not_match_the_manifest_is_refused`（地標檔只改換行即拒絕；清單記錄地標檔卻給 `--no-landmarks` 即拒絕）；`test_a_route_snapshot_with_other_bytes_or_another_engine_time_is_refused` |
| R-23-2 公開結果、逐趟明細、幾何檔 UTF-8、只用 LF；結果中的凍結清單雜湊是規則 T | `test_ac4_the_public_results_...`（JSON 與 Markdown 沒有 `CR`）；`test_ac5_pace_geometry_opens_only_the_pace_entries`（幾何檔沒有 `CR`）；逐趟明細與其他檔案由同一個 `_json_bytes`／`write_text_once` 寫出（拒絕 `CR`） |
| R-23-3 竄改改變非換行的位元組；計畫檔、程式檔、凍結清單改存 CRLF 時結果位元組相同；幾何檔或封存檔只改換行即停止 | `test_ac2_any_changed_byte_...`（改一個字母或插入一個空白）；`test_r23_3_crlf_copies_of_the_plan_a_code_file_and_the_manifest_give_the_same_results`；`test_r23_3_a_geometry_file_or_archive_saved_with_crlf_stops`（2 案例） |
| R-23-4 表頭、類別與衍生列只取自 `verify_freeze` | 程式閱讀：`_report` 與 `_pace_geometry` 只用 `verified.pace_header`、`verified.pace_categories`、`verified.derived_rows`，沒有另外開啟這兩個檔；`test_r23_9_the_pace_comparison_is_the_research_tables_own_leave_one_out` |
| R-23-5 其他 JSON 輸入以 `parse_strict_json`；`1e999` 在產生任何輸出之前被拒 | `test_r23_5_an_overflowing_number_in_a_json_input_is_refused_before_any_output`（4 案例：幾何檔、封存檔、引擎時間檔、地標對檔）；地標檔的 `1e999`、`NaN`、重複鍵、BOM 在 R-23-16 的案例中；`test_ac5_a_trip_manifest_that_is_not_strict_json_is_refused` |
| R-23-6 凍結清單只經 E1-2 的函式；檔名符合 FG-8；合成清單由 E1-3 產生 | 程式閱讀：只呼叫 `read_manifest`、`verify_freeze`、`verify_landmarks_file`；`run_e1.py` 符合 `[a-z_]+([0-9][a-z_]*)?`；測試的每一份凍結清單都由 `freeze_mod.freeze` 產生（`test_ac2_a_research_file_holding_a_user_table_is_not_research` 是唯一以 `write_manifest_once` 改寫 E1-3 清單的案例，目的就是讓 `not_research` 的檢查被觸發） |
| R-23-7 E1-4 的錯誤在產生任何輸出之前停止，不改記 | `test_r23_7_an_e1_4_domain_error_stops_the_report_and_is_not_relabelled` |
| R-23-8 AP-7 的每個計數帶 `margin_coeff`、`margin_basis`、趟數與成立的趟數、標記與說明；`default` 的一句；標記只在配速行程 × `loo_rule` | `test_r23_8_to_11_loo_rule_branch`；`test_r23_8_to_11_default_branch_pace_only` |
| R-23-9 留一趟是研究用配速表自己的；沒有參數可以改變 | `test_r23_9_the_pace_comparison_is_the_research_tables_own_leave_one_out`（公開結果的摘要等於以 `verify_freeze` 的列、表頭的 `trip_ids` 與 `min_segments` 呼叫 E1-4 的結果；`report` 沒有相關的選項） |
| R-23-10 兩個分支都有計畫的對照說明（ID 引用） | `test_r23_8_to_11_*`（`plan_note` 含 `CL-E1-9` 與 `E1-AP-v1`，Markdown 也有） |
| R-23-11 兩個分支各一個 `report` 測試，表由 E1-3 產生；`default` 用較小的資料與 `--pace-only` | `test_r23_8_to_11_loo_rule_branch`（9 趟，E1-3 的表是 `loo_rule`）；`test_r23_8_to_11_default_branch_pace_only`（7 趟，E1-3 的表是 `default`；`--pace-only`、`--no-engine-times`）。AC(1) 的端到端測試落在 `loo_rule` 分支 |
| R-23-12、R-23-13 熟悉度 `null` 或缺漏時停止，沒有輸出 | `test_r23_12_13_a_null_familiarity_stops_pace_geometry_before_the_geometry_file`；`test_r23_12_13_a_null_or_missing_familiarity_stops_the_report_before_any_output`（4 案例：幾何檔 `null`、缺鍵；封存檔 `null`、其他值） |
| R-23-14 小格依 CL-E1-17：(a) 2 趟（一趟 2 段、總段數 3）只有計數；(b) 3 趟有 MAPE 與平均帶符號誤差；(c) 未比較的段不進兩者；熟悉度分界以 ID 引用 CL-E1-15 | `test_r23_14_a_cell_of_two_trips_has_counts_only`；`test_r23_14_a_cell_of_three_trips_has_mape_and_mean_signed_error`；`test_r23_14_a_segment_not_compared_is_in_neither_engine_nor_m1`（RE-5、RE-4、RE-6 的原因）；`test_r23_14_the_report_takes_route_errors_and_mismatches_out_of_both`（鏈中 RE-5 的繞路與 RE-4 的路線錯誤；`notes` 含 CL-E1-15）；`test_r23_14_the_chain_has_a_pace_cell_with_errors_when_three_trips_are_compared`（鏈中配速行程 3 趟 3 段被比較：有誤差；保留行程 1 趟：只有計數） |
| R-23-15 地標檔以 `verify_landmarks_file` 核對後以同一份位元組（再以規則 B 核對）解析，依 CL-E1-18 檢查；在開啟任何 GPX、送出任何請求或寫出任何輸出之前停止 | `test_r23_15_16_18_landmark_content_is_checked_before_any_gpx_request_or_output`（31 案例，每例 `pace-geometry` 與 `fetch-engine-times` 都拒絕：沒有開啟 GPX、`read_gpx` 0 次、傳輸層 0 次呼叫、私有目錄與快照目錄不變、訊息不含私有內容）；`test_r23_15_a_landmark_file_that_does_not_match_the_manifest_is_refused` |
| R-23-16 R-22-9 的每一類拒絕案例與端點座標的接受案例；不匯入 `holdout_eval` 與 `cr01_checks`；AC(1) 的地標檔符合 CL-E1-18 | 同上（R-22-9 的 28 類與 R-22-20 的 3 類，與 `tests/test_e1_holdout_eval.py` 的案例相同）；`test_r23_15_16_end_points_integers_and_any_order_are_accepted`；`test_r23_16_run_e1_imports_neither_holdout_eval_nor_cr01_checks`（AST，與在子程序中匯入後 `sys.modules` 沒有 `holdout_eval`、`cr01`、`routing_landmarks`、`http_transport`）；AC(1) 的地標檔是 `{"landmarks": [{name, lat, lon, source}]}` |
| R-23-17 只接受 `e1-holdout-archive/1`；不寫入、不刪除、不移動封存目錄中的檔案；AC(1) 的封存目錄有開封紀錄，`report` 照常 | `test_r23_17_the_opened_record_is_not_an_archive`；`test_r23_17_no_subcommand_writes_deletes_or_moves_anything_in_the_archive_folder`；`test_r23_17_an_archive_of_another_manifest_or_holdout_list_is_refused`；`test_ac1_the_synthetic_chain_from_gpx_to_the_report`（封存目錄恰有封存檔與開封紀錄） |
| R-23-18 CL-E1-23：R-22-20 的三個拒絕案例與配成對 escape 的接受案例 | `test_r23_15_16_18_...`（`name_lone_high_surrogate`、`name_lone_low_surrogate`、`source_lone_surrogate`）；`test_r23_18_paired_escapes_and_non_ascii_names_are_accepted` |
| 其他綁定（D-23-3）、輸出與 NOT RUN（D-23-4、D-23-13） | `test_the_engine_time_file_must_match_the_geometry_archive_and_pairs`（4 例：少一對、多一對、沒有封存檔、另一個幾何檔）；`test_pace_only_with_engine_times_marks_the_holdout_cells_not_run`；`test_an_output_that_appears_after_the_checks_is_not_overwritten`；`test_ap7_takes_margin_basis_from_the_header_never_from_the_coefficient`；`test_a_geometry_file_of_other_trips_is_refused`；`test_a_route_snapshot_with_other_bytes_or_another_engine_time_is_refused`；`test_landmarks_null_has_no_routing_engine_column`（G-10 的「地標座標沒有在凍結時提供」；`landmarks: null` 時給地標檔即拒絕） |
| E-7 用語 | `test_e7_wording_of_the_module_and_the_public_results` |

### E-3 合成資料

- GPX：測試內以程式產生的鋸齒形軌跡（與 `tests/test_e1_holdout_eval.py` 同一產生器），位於 0°N、0°E 附近的海面，時間是 2000 年的佔位值，寫在 pytest 的 `tmp_path`。保留行程沿用配速行程的幾何（T201、T203）或把它向南移 20 km（T202）。
- 行程代號：T101～T109（配速）、T201～T203（保留）、T301（排除），是捏造的值；不是真實的保留清單，也沒有嘗試產生與真實雜湊相符的代號。
- 地標：四個捏造的名稱（「Synthetic Landmark A」～「D」），位置是兩條合成軌跡上某點的北方 30 m；另有測試用的「Synthetic Point 1～9」（`lat = 0.001k`、`lon = 0.002k`）與 CL-E1-18 的端點案例（±90、±180、0）。
- 路線引擎：替身傳輸層以合成軌跡建立路線（沿著軌跡，或在中途向北繞 2 km），shape 由測試內的獨立編碼器產生；道路名稱、版本、時間都是捏造的。
- 衍生列由 `ingest` 的 CLI 對合成 GPX 重建；凍結清單由 E1-3 產生；封存檔由 E1-6 產生；「repo」（計畫檔與 FM-6 的程式）是合成的。
- diff 中沒有真實軌跡、住家附近的座標、真實行程代號的對應或真實騎乘時間。任何數字都不是 E1 Lite 的結果。

### E-4 沒有網路請求

- 每個測試都有 autouse fixture，把 `socket.socket`、`socket.create_connection`、`socket.getaddrinfo` 換成會使測試失敗的函式。
- `fetch-engine-times` 的傳輸層在 API 測試中是替身（`FakeEngine`、`Recorder`）；經 `main` 的兩個測試把 `routing.http_transport.https_transport` 換成替身，所以 CLI 用的是同一個名稱、不會連線。
- `test_r23_16_*` 在子程序中只匯入 `run_e1`（不呼叫任何函式），並證明匯入不會載入 `http_transport`。

### E-5 修改的既有測試

沒有修改任何既有測試或既有程式。

### E-6 高風險類別的 self-verification（高風險 record §5 的清單；不是 audit）

**H-1（憑證與機密；端點）**
- diff 與新檔案沒有任何憑證值；程式不讀 `.env`、不讀環境變數（AST：沒有 `environ`、`getenv`、`putenv`；`test_ac6_there_is_no_endpoint_parameter_and_no_env_variable_is_read`）。
- 端點不可被參數或環境變數轉向：`ValhallaClient(transport)` 不傳 endpoint；四個子命令都沒有 url／endpoint／host／proxy／server 的選項；`test_ac6_h1_env_variables_do_not_change_the_endpoint` 在九個環境變數下經 `main` 執行，每個 URL 都是 `VALHALLA_ENDPOINT`。真實傳輸層本身（不跟隨轉址、不用代理、TLS 驗證）是 SPEC-R1 `http_transport.py` 的既有性質，本 Ticket 沒有修改它。
- 付費：路線服務不是付費 API；超過 30 對在送出任何請求之前停止。
- `git ls-files` 不含 `.env`、`*.key`（第 6 節「其他核對」）。

**H-2（私有騎乘資料）**
- 開啟範圍：`pace-geometry` 只經 `ingest` 的三個函式開啟研究用配速表的配速行程（AC(5) 的測試）；其他子命令不開啟任何 GPX（`report` 的竄改測試以 audit hook 證明）。沒有接受保留行程 GPX 的參數。
- 輸出位置：D-23-4；公開結果與逐趟明細在兩個不互相包含的目錄；任何輸出都不寫進凍結目錄、`experiments/freeze/` 或封存目錄（`test_ac4_outputs_go_to_...`、`test_pace_geometry_output_location`、`test_r23_17_*`）。幾何檔、地標對檔、引擎時間檔、逐趟明細與快照目錄都是私有的；「版控外」是呼叫者的保證（C-23-6）。
- 送往第三方的內容：路線請求只有兩個公開地標的位置與固定參數；道路屬性查詢只有路線服務自己回傳的 shape；狀態查詢是空的；User-Agent 是 SPEC-R1 的通用名稱（`test_ac6_each_route_request_holds_only_the_two_landmark_positions`）。沒有任何軌跡點、行程代號或行程時間被送出。
- 公開結果：AC(4) 的測試；不列地標名稱或地標對（沒有經過順序）。
- 錯誤訊息與標準輸出：不含值、路徑、`trip_id`、座標、日期時間（`_no_private_text`、AC(7) 的測試）；`ingest` 的 `ManifestError`（訊息帶 `trip_id`／路徑）只以規則回報。
- 測試資料全部合成（E-3）；`git ls-files` 不含 `data/`、`.gpx`（第 6 節「其他核對」）。

**H-3（實驗與宣稱的誠信）**
- 保留行程的隔離：`run_e1.py` 不匯入 `holdout_eval`（AST 與子程序）、不開啟保留行程 GPX；`report` 只讀封存檔，且只接受 `e1-holdout-archive/1`。
- 結果的可追溯：每個數字都綁到凍結清單（規則 T）、封存檔與幾何檔（規則 B）、快照代號（D-23-3）；任何不符都在產生任何輸出之前停止（AC(2) 的 10 案例與其他綁定的測試）。
- 合成輸出的標示：`data_origin = synthetic` 時每一份 E1-7 輸出（幾何檔、地標對檔、引擎時間檔、公開結果 JSON 與 Markdown、逐趟明細）的 `title` 都是「SYNTHETIC — not an E1 Lite result」，公開結果另有「Every number here comes from synthetic inputs and is not an E1 Lite result.」。
- 未執行的部分：`--pace-only` 的保留行程、`--no-engine-times` 的路線引擎欄位都寫 `NOT RUN`；`landmarks: null` 寫「未比較：地標座標沒有在凍結時提供」。
- AP-7：兩個分支的說明與標記取自 E1-4；`default` 另寫預設值的一句；兩者都有 R-23-10 的一句；沒有把「最多兩趟」寫成保證（`test_r23_8_to_11_*` 的 `_check_ap7_wording`）。
- 用語：E-7。
- 突變檢查（self-verification，與 #20、#21、#22 同一方式）：
| 突變 | 內容 | 第一輪 | 補測試後 |
| --- | --- | --- | --- |
| `max_pairs_31` | 上限改為 31 | CAUGHT | — |
| `pairs_ge` | 30 對也拒絕 | CAUGHT | — |
| `endpoint_redirect` | 傳入另一個 endpoint | CAUGHT | — |
| `no_surrogate_check` | 去掉代理碼位檢查 | CAUGHT | — |
| `surrogate_name_only` | 只檢查 name 不檢查 source | CAUGHT | — |
| `reject_paired` | 配成對的 escape 也拒絕 | CAUGHT | — |
| `empty_landmarks_ok` | 接受空清單 | CAUGHT | — |
| `open_item_keys` | 每項的鍵集合開放 | CAUGHT | — |
| `lat_range` | 不檢查緯度範圍 | CAUGHT | — |
| `open_all_pace` | 開啟行程對照表的全部 pace 項目 | CAUGHT | — |
| `no_strict_trip_manifest` | 行程對照表不用嚴格解析 | CAUGHT | — |
| `geometry_null_familiarity` | pace-geometry 不攔 null 熟悉度 | CAUGHT | — |
| `report_null_familiarity` | report 不攔 null 熟悉度 | CAUGHT | — |
| `accept_opened_record` | 把開封紀錄當封存檔 | CAUGHT | — |
| `no_manifest_binding` | 不核對記錄的凍結清單雜湊 | CAUGHT | — |
| `no_hash_check` | 不核對呼叫者給的雜湊 | CAUGHT | — |
| `rule_t_for_inputs` | 私有輸入改用規則 T | CAUGHT | — |
| `no_default_coeff_note` | default 不寫預設值的一句 | CAUGHT | — |
| `no_plan_note` | 沒有 R-23-10 的一句 | CAUGHT | — |
| `min_segments_10` | min_segments 改為 10 | SURVIVED | CAUGHT |
| `cells_two_trips` | 小格門檻改為 2 趟 | CAUGHT | — |
| `cells_count_segments` | 小格以段數計 | CAUGHT | — |
| `route_error_dropped` | 路線錯誤的段被略過 | CAUGHT | — |
| `overwrite_outputs` | 輸出改為可覆寫 | SURVIVED | CAUGHT |
| `report_archive_dir_allowed` | 允許寫進封存目錄 | CAUGHT | — |
| `report_nested_dirs` | 允許公開／私有目錄互相包含 | CAUGHT | — |
| `trip_ids_public` | 公開結果加入 trip_id | CAUGHT | — |
| `no_snapshot_ids` | 不列 snapshot_id | CAUGHT | — |
| `never_synthetic_title` | 不加 SYNTHETIC 標題 | CAUGHT | — |
| `argparse_echo` | argparse 回顯輸入 | CAUGHT | — |
| `message_with_path` | 錯誤訊息帶路徑 | CAUGHT | — |
| `retry_route_error` | 路線錯誤時重試一次 | CAUGHT | — |
| `third_position` | 請求多一個位置 | CAUGHT | — |
| `env_endpoint` | 由環境變數取 endpoint | CAUGHT | — |
| `import_holdout_eval` | 匯入 holdout_eval | CAUGHT | — |
| `no_ingest_version_check` | 不核對 ingest_version | CAUGHT | — |
| `self_reference` | 參考行程含自己 | CAUGHT | — |
| `no_archive_binding_in_engine` | 不核對引擎時間檔的封存檔雜湊 | SURVIVED | CAUGHT |
| `no_snapshot_sha_check` | 不核對快照雜湊 | CAUGHT | — |
| `no_engine_time_check` | 不核對快照的引擎時間 | CAUGHT | — |
| `pairs_need_exact` | 引擎時間檔的地標對可以多於需要的 | SURVIVED | CAUGHT |
| `landmark_names_unchecked` | 不核對地標對的名稱 | CAUGHT | — |
| `no_freeze_check_geometry` | pace-geometry 不呼叫 verify_freeze | CAUGHT | — |
| `landmarks_null_ok_with_engine` | landmarks: null 時接受引擎時間檔 | SURVIVED | CAUGHT |
| `default_label_by_coeff` | 由係數 0.20 推斷 default | SURVIVED | CAUGHT |
| `output_cr` | 輸出改用 CRLF | CAUGHT | — |
| `public_holdout_reason_hidden` | --pace-only 時保留行程的引擎格不寫 NOT RUN | SURVIVED | CAUGHT |
| `partial_pace_only_holdout` | --pace-only 時保留行程標為 RUN | CAUGHT | — |

第一輪 48 種中 7 種漏網（表中 SURVIVED）。補的測試：`test_r23_9_*` 以 spy 斷言 `loo_comparison` 的 `min_segments` 與 `trip_ids`；`test_an_output_that_appears_after_the_checks_is_not_overwritten`；`test_the_engine_time_file_must_match_the_geometry_archive_and_pairs` 改為每個案例都從原檔改起（原本第二例疊在第一例的修改上，使封存檔雜湊的核對沒有被單獨觸發），並加入多一對與另一個幾何檔；`test_landmarks_null_has_no_routing_engine_column` 加入給引擎時間檔即拒絕；`test_ap7_takes_margin_basis_from_the_header_never_from_the_coefficient`；`test_pace_only_with_engine_times_marks_the_holdout_cells_not_run`。補測試後 7 種都被抓到，48 種全部 CAUGHT。突變工具與紀錄在 session scratchpad（`probe/mutate.py`、`probe/mutations.txt`），不在 repo；每次突變後與結束時都核對 `run_e1.py` 的 SHA-256 等於 `a119ad5b42681fb496243f1e83842d3008c5a5364e35edfb2fc1c52a8986c124`（commit 的內容）。

### E-7 用語

- 程式說明、輸出與本 worklog：保守估計只寫「不是 P90、不是任何百分位數、沒有覆蓋率的保證」；路線引擎的時間「不代表 Google Maps 或一般導航，也不是整趟比較」，並明寫不宣稱個人配速比任何導航服務準；50 m／100 m／3 點／50 %／300 m／2 km／15 km／120 m／95 % 都寫成事前寫定、沒有驗證過的啟發式門檻；熟悉度是描述性的分層；合成資料的數字不是 E1 Lite 的結果；C2、試算或 Spike 的數字沒有出現。
- `test_e7_wording_of_the_module_and_the_public_results` 掃描模組的全部字串常數與 Markdown：每一個 `P90` 前面是 `not`，每一個 `percentile` 前面是 `not a`／`not any`／`no`，每一個 `coverage` 前面是 `no`，每一個 `validated` 前面是 `not`，`more accurate` 只出現在「no claim」之後；Markdown 中每一個「E1 Lite result」都在「not an E1 Lite result」之中。
- AP-7 的 `default` 分支寫明係數是預設值（R-23-8、CL-E1-9 第 6 項）。

### 其他核對

- `git ls-files` 中符合 `^data/`、`.gpx`、`.env`、`.fit`、`.key` 的檔案數：0。
- `experiments/freeze/` 不存在（`experiments/` 只有 `cr01_checks`、`e1_lite`、`llm_smoke_test`、`m1b_spike`）。
- 實作 commit 的暫存檔只有 `experiments/e1_lite/run_e1.py`、`tests/test_e1_run.py`（`git diff --cached --name-only`）；commit message 沒有 Claude 標記或 Co-Authored-By。
- `run_e1.py` 的 SHA-256（工作目錄，LF）：`a119ad5b42681fb496243f1e83842d3008c5a5364e35edfb2fc1c52a8986c124`；`tests/test_e1_run.py`：`d8296079c11487c8a75a56293f383c515146924d66dabf85c24ea9a1d9f26d79`。
- 本 Executor 的 session 曾因網路中斷（API ENOTFOUND）提早終止，由 Orchestrator 以同一 agent 續派。續派後先以上面的 SHA-256 確認 `run_e1.py` 是突變還原後的內容（等於突變前記下的值；突變工具只改 `run_e1.py`，`tests/test_e1_run.py` 沒有被突變），再跑全套 pytest 與 commit。

## 7. Concerns

| # | Concern | 建議的 owner／authority | 阻擋？ |
| --- | --- | --- | --- |
| C-23-1 | DD-E1-2 列出的 `routing` 名稱是 `get_route`、`SnapshotStore`、`decode_polyline6`；呼叫 `get_route` 一般模式另需要 `EngineRouteRequest`、`ValhallaClient`（回傳值的型別 `AdoptedRoute`、`RouteFailure`），CLI 另匯入 `http_transport`。本實作把它們讀成 `get_route` 介面的一部分（D-23-7），用途只為 RE-4、RE-5。若 Reviewer 認為 DD-E1-2 是封閉清單，需要 DA 的讀法 | Reviewer；有疑義時 Design Authority | 否 |
| C-23-2 | `report` 的 `--no-engine-times`：地標檔存在但沒有取得引擎時間時，路線引擎欄位寫 `NOT RUN`（AP-12「未執行的部分寫 NOT RUN」）。SPEC-E1 沒有明寫這個選項；不提供它時，沒有網路授權就無法產生配速行程的報告（凍結之後第 5 節的 `report --pace-only` 在真實路線請求之前）。屬 HOW 的讀法 | Reviewer；有疑義時 Design Authority | 否 |
| C-23-3 | 期望的 SHA-256（幾何檔、封存檔、地標對檔、引擎時間檔）由呼叫者在命令列給（前一步印出的值）。真實執行時這些值記在哪裡（例如解封的 work item 紀錄）屬 W-E1-RUN | acceptor（W-E1-RUN） | 否 |
| C-23-4 | **已裁決（CL-E1-24，`decision-20261119-issue23-qda.md`），已實作（第 10 節）。** 原文：`pace-geometry` 不以參考 GPX 重建的列與凍結的列核對（CL-E1-21 第 2 項的同類情形：該列只對 E1-6 裁決，並寫「E1-7 `pace-geometry` 的同類情形不在本列，需要時 route 至 DA」）。本 Ticket 沒有加入；真實資料上若重建與凍結不一致，幾何（熟悉度、路段的列）可能與凍結的衍生列不同步，這只影響描述性的分層與路線引擎欄位，不影響 M1、B0、B1、H1 | Design Authority（是否需要） | 否 |
| C-23-5 | 路線引擎欄位依 CL-E1-17 第 3 項只有「資料集 × 時間定義」，沒有分組或熟悉度分層；`DESIGN.md` §6.2 驗收標準 2 是否要求這一欄分層，本 Ticket 沒有判斷（CL-E1-17 第 3 項：需要時 route 至 DA） | Design Authority（是否需要） | 否 |
| C-23-6 | 幾何檔、地標對檔、引擎時間檔、逐趟明細與快照目錄都是私有的；程式只擋凍結目錄、`experiments/freeze/` 與封存目錄，「版控外」是呼叫者的保證（與 CL-E1-21 第 1 項同一原則）。真實執行時由該 work item 確認 | acceptor（W-E1-RUN） | 否 |
| C-23-7 | **R1-23-02 已修正狀態陳述（第 10 節）；依序寫出不變（R1 與 DA 都不要求 atomic 發布）。** 原文：`report` 的三個輸出依序以 `write_text_once` 寫出；寫第二或第三個時失敗會留下前面的檔，標準錯誤寫明「some output files may have been written」。CL-E1-22 的暫存名稱與 `os.link` 發布只對 E1-6 寫定，本 Ticket 沒有採用 | Reviewer | 否 |
| C-23-8 | R-23-10 的一句以字面引用 `E1-AP-v1`；凍結清單若指向之後的計畫版本，這一句要依 TI-E1-AP7 改寫（屬計畫改版的工作） | Design Authority（TI-E1-AP7） | 否 |
| C-23-9 | 真實資料規模的執行時間、真實路線服務的回覆（SPEC-R1 NV-1）、真實封存目錄與快照目錄的檔案系統行為 **NOT VERIFIED**（RB-7、OC-1 §4.2） | acceptor（W-E1-RUN） | 否 |

## 8. Audit status

Independent audit 尚未進行（Formal：每張 Ticket 都需要 R1；由 Orchestrator 依 Bindings 第 3.7 節派工）。本 worklog 的 self-verification 與突變檢查不是 audit。

## 9. Remaining work

- Orchestrator：核對 binding、派 R1（H-1、H-2、H-3 的核對範圍依高風險 record §5）。
- SPEC-E1 的 Spec Integration Audit（SE1-AC1～SE1-AC6）：本 Ticket 是七張的最後一張；AC(1) 的端到端測試是 SE1-AC2 的證據。
- BLOCKED／保留給 acceptor（不屬本 Ticket）：第 5 節 G-4～G-13、W-E1-RUN（正式的配速行程留一趟、解封、真實路線請求、最後的報告）。E1 Lite **NOT RUN**。

## 10. Cycle 1 R1 後的 targeted correction：R1-23-01、R1-23-02、CL-E1-24（R-23-19～R-23-21）（2026-11-19）

### 10.1 輸入、契約引用與授權

- R1 record `docs/governance/records/audit/issue-23-c1-r1.md`（Codex，`Verdict: BLOCKING`）第 2 節：**R1-23-01**（封存目錄的禁止寫入沒有涵蓋全部子命令）、**R1-23-02**（已留下輸出時仍宣稱 nothing was written）、**Q-DA-23-1**（＝C-23-4，route 至 DA）。
- DA record `docs/governance/records/decisions/decision-20261119-issue23-qda.md`（SHA-256 `45ec7208bebab93f407c598303885e2e4e968c96712beac936ff96cf5d6fb022`，重算相同）與 `derivation-spec-e1.md` 第 13 節的 **CL-E1-24**：R-23-19～R-23-21（MUST）；第 5 節：R1 對 R-23-17 的讀法就是原意，R1-23-02 沒有契約問題。
- 派工：Orchestrator 以同一 Executor 續派，BASE `245619c`；只改 `run_e1.py`、`tests/test_e1_run.py`、本 worklog。
- Binding（自我觀測，不是派工者的核對）：agentId `a3017e7848276ad0d`，assistant 訊息 (`claude-opus-5-5`, `high`) 241 則（含先前輪次），另 1 則第 6 節已說明的 `<synthetic>` 錯誤項目。

### 10.2 各項的處理（commit `8fd2789`）

| 項目 | 處理 |
| --- | --- |
| **R1-23-01**（R-23-17） | **D-23-17**：新增 `ARCHIVE_FOLDER_NAMES`（E1-6 寫進封存目錄的四個名稱：`e1-holdout-archive.json`、`e1-holdout-opened.json` 與兩個 `.partial`）與 `_in_archive_folder(folder)`：解析後的資料夾（處理 `..`、別名；大小寫依系統比較）或其任一上層含四個名稱之一，就是封存目錄或其下。`_check_output_folder` 套用到**每一個**輸出位置：`pace-geometry` 的幾何檔、`engine-pairs` 的地標對檔、`fetch-engine-times` 的時間檔與**快照目錄**（`SnapshotStore` 寫入的地方）、`report` 的公開與私有目錄；不論是否收到封存檔參數。收到封存檔時，它所在的資料夾仍另外禁止（封存檔改名複製到沒有四個名稱的資料夾時也擋）。全部在開啟 GPX、送出請求或寫出任何輸出之前拒絕（`output_location`）。程式只以 `lexists` 詢問這四個名稱，不開啟、不讀資料夾中的任何檔。D-23-4 的其餘內容不變 |
| **R1-23-02**（H-3） | **D-23-18**：新增階段 `writing`（「failed while writing an output file」）。`_write_once` 一旦呼叫 writer，任何失敗都以 `writing` 離開，notes 如實寫：這個輸出檔「may exist, complete or in part; it was not removed」（writer 失敗）或「was written but its bytes read back do not verify」（讀回失敗或雜湊不符）；之前的輸出「exist」或「no other output file of this run was written」；`pace-geometry` 另寫「pace GPX files were opened」，`fetch-engine-times` 另寫「snapshots stored so far stay in the snapshot folder」。不覆寫、不刪除、不重試。檢查階段（寫任何檔之前）的拒絕維持原來的「nothing was written」等陳述，它們在那時為真。`OUTPUT_PARTIAL` 移除（被上述 notes 取代）。共用 writer 的四個呼叫點都改為這個介面；`pace_opened` 與 `requests_sent` 的「no geometry／engine-time file was written」只用在寫出之前的失敗 |
| **R-23-19**（CL-E1-24） | **D-23-19**：`pace-geometry` 對 `chosen`（研究用配速表 `trip_ids` 的配速行程，仍只經 `load_manifest`、`select_pace_trips`、`check_pace_entries`）逐趟：`read_gpx` 一次 → `build_rows(points, trip_id, trip_role="pace", route_id=<行程對照表>, params=IngestParams())` → `to_public` → 與 `verify_freeze` 回傳的該趟凍結列（凍結檔中的順序）比較。比較以 canonical JSON 文字（`sort_keys`、`allow_nan=False`）相等判定：列數、每一欄、型別都相同，不設容許誤差；無法序列化的值算不相等。第一個不相等的趟就拒絕（`rebuild_mismatch`，階段 `pace_opened`：「refused after opening pace GPX files (no geometry file was written)」，訊息寫「1 pace trip」，不寫 `trip_id`、檔名、路徑或值），不重試、不略過。通過比對的同一份 `points` 才交給 `trimmed_track`，熟悉度、路段與 RE-6 子軌跡列都由它產生。`pace_opened` 的文字由「failed after」改為「refused after」。模組說明寫明比對與其意義（幾何與凍結列來自同一份資料），並寫明它不證明 GPX 的真實性或熟悉度的效度。幾何檔沒有新增欄位（CL-E1-24 第 4 項） |
| R-23-20 | 第 10.3 節的測試 |
| R-23-21 | C-23-4 標為已裁決（第 7 節）；E-2 的追加（第 10.3 節）；突變（第 10.4 節）；E-1（第 10.5 節） |

### 10.3 測試（E-2 的追加；全部 PASS，於 `8fd2789`）

| 項目 | 測試 |
| --- | --- |
| R1-23-01：`pace-geometry` 的幾何檔 | `test_r1_23_01_pace_geometry_does_not_write_into_an_archive_folder`（4 案例：封存目錄本身、子目錄、`..` 的拼法、大寫的拼法；`before_gpx`、`read_gpx` 0 次、封存目錄的檔案不變） |
| R1-23-01：`fetch-engine-times` 的時間檔與快照目錄 | `test_r1_23_01_fetch_engine_times_does_not_write_into_an_archive_folder`（8 案例＝2 種輸出 × 4 種位置；傳輸層 0 次呼叫、`before_requests`、封存目錄的檔案不變、沒有時間檔）。這就是 R1 的反例 |
| R1-23-01：沒有封存檔參數時 | `test_r1_23_01_engine_pairs_and_report_without_an_archive_input_do_not_write_into_one`（4 案例；`engine-pairs` 與 `report --pace-only` 的公開與私有目錄） |
| R1-23-01：四個名稱任一 | `test_r1_23_01_a_folder_with_any_of_the_four_archive_names_is_an_archive_folder`（3 案例：只有開封紀錄、只有兩個 `.partial` 之一；並斷言四個名稱等於 `holdout_eval` 的常數） |
| R1-23-01：改名複製的封存檔 | `test_r1_23_01_the_folder_of_a_renamed_archive_copy_is_not_written_either` |
| R1-23-02：第一個輸出失敗 | `test_r1_23_02_a_failure_of_the_first_output_says_it_may_exist`（writer 寫入 10 個位元組後拋出 OSError；經 `main`：exit 2、stdout 空、stderr 以 `writing` 的文字開頭、含「may exist」與「no other output file」、不含「nothing was written」；writer 只被呼叫一次；殘留的 10 個位元組沒有被移除） |
| R1-23-02：之後的輸出失敗 | `test_r1_23_02_a_failure_of_a_later_output_says_the_earlier_ones_exist`（第 2 個；stderr 含「the output files written before it exist」，不含「no other output file」；第 1 個檔完整） |
| R1-23-02：讀回失敗 | `test_r1_23_02_a_read_back_failure_says_the_output_does_not_verify`（2 案例：讀回拋出、雜湊不符；檔沒有被移除） |
| R1-23-02：其他呼叫點 | `test_r1_23_02_a_geometry_write_failure_is_not_reported_as_no_geometry_file`；`test_r1_23_02_every_other_writer_call_reports_the_writing_stage`（`engine-pairs`、`fetch-engine-times`，後者含快照的 note） |
| R-23-20 (a) | `test_ac1_the_synthetic_chain_from_gpx_to_the_report`：端到端流程中以 spy 斷言 `run_e1.build_rows` 對 9 趟配速行程各被呼叫一次（比對真的執行，沒有被替身略過），流程照常通過。其他用 `ws`／`cws` 的測試也都經過真實的比對 |
| R-23-20 (b) | `test_r23_20_b_a_changed_pace_gpx_is_refused_after_opening_without_any_output`（2 案例：一點向北 25 m、一點之後的時間延後 40 s；檔名不變；API：`rebuild_mismatch`、`pace_opened`、沒有幾何檔、私有目錄不變、該 GPX 已被讀取；CLI：stderr 以「refused after opening pace GPX files (no geometry file was written)」開頭，除「1 pace trip」外不含數字、`trip_id`、檔名或路徑）；`test_r23_20_b_a_change_of_a_few_centimetres_is_refused_with_no_tolerance`（一點向東 5 cm：重建列與凍結列只有一個值差 0.1——`ingest` 寫出一位小數的最小差——也拒絕） |
| R-23-20 (c) | `test_r23_20_c_a_changed_route_id_is_refused`（一趟的 `route_id` 改為合法的 `R01`，仍通過 `ingest.load_manifest`；拒絕） |
| R-23-20 (d) | `test_r23_20_d_bytes_that_do_not_change_the_rows_pass`（GPX 加入換行、縮排並改為 CRLF：比對通過，幾何檔的位元組與未改動時相同） |
| R-23-20 (e) | `test_r23_20_e_each_pace_gpx_is_read_once_and_its_points_feed_the_geometry`（`read_gpx` 對每個配速 GPX 各一次；交給 `build_rows` 的 `points` 物件就是交給 `trimmed_track` 的物件） |

### 10.4 突變檢查（E-6 的追加；R-23-21）

突變工具與紀錄在 session scratchpad（`probe/mutate2.py`、`probe/mutations_c1_new.txt`、`probe/mutations_c1_old.txt`），不在 repo；每次突變後與結束時都核對 `run_e1.py` 的 SHA-256 等於 `14670f81f7176d80feb71ba60b2b8a2af741c68e0ccd34611e53b524d0cbb043`（`8fd2789` 的內容）。

| 突變 | 內容 | 結果 |
| --- | --- | --- |
| `cl24_no_comparison` | 去掉比對（R-23-21 第 1 種） | CAUGHT |
| `cl24_rows_count_only` | 只比列數（第 2 種） | CAUGHT |
| `cl24_tolerance_0_15` | 數值欄位容許 0.15 的誤差（第 3 種） | CAUGHT（第一次 SURVIVED，補 `test_r23_20_b_a_change_of_a_few_centimetres_...` 後抓到） |
| `cl24_tolerance` | 比較前四捨五入到一位小數 | SURVIVED：**等價突變**。`ingest` 寫出的 `length_m`、`moving_time_s`、`curvature_deg_per_km` 等本來就只有一位小數（`segments.py` 第 330～334 行），所以這個變更不改變任何比較結果；能觀察到的最小差 0.1 由上一列的容許誤差突變代表 |
| `cl24_reopen_for_geometry` | 比對後重新開檔產生幾何（第 4 種） | CAUGHT |
| `cl24_write_despite_mismatch` | 不相等時仍寫出幾何檔（第 5 種） | CAUGHT |
| `cl24_skip_mismatched_trip` | 略過不相等的趟 | CAUGHT |
| `cl24_no_route_id` | 重建時不帶行程對照表的 `route_id` | CAUGHT |
| `r1_01_no_archive_scan` | 不檢查封存目錄 | CAUGHT |
| `r1_01_folder_only_not_parents` | 只看資料夾本身，不看上層 | CAUGHT |
| `r1_01_archive_name_only` | 只認封存檔一個名稱 | CAUGHT |
| `r1_01_snapshot_dir_unchecked` | 不檢查快照目錄 | CAUGHT |
| `report_archive_dir_allowed`（第 6 節的舊突變） | `report` 不另外禁止封存檔所在的資料夾 | 在新程式上第一次 SURVIVED（四個名稱的檢查已涵蓋 E1-6 的封存目錄），補 `test_r1_23_01_the_folder_of_a_renamed_archive_copy_is_not_written_either` 後 CAUGHT |
| `r1_02_nothing_written_stage` | 寫入失敗時的階段改回 None（「nothing was written」） | CAUGHT |
| `r1_02_earlier_ignored` | 一律寫「no other output file」 | CAUGHT |
| `r1_02_no_may_exist` | 不寫「may exist」 | CAUGHT |
| `r1_02_readback_unchecked` | 不核對讀回 | CAUGHT |
| `r1_02_retry` | writer 失敗時重試一次 | CAUGHT |
| `r1_02_no_context` | 幾何檔寫入失敗時不寫「pace GPX files were opened」 | CAUGHT |

第 6 節的 48 種舊突變在新程式上重跑：47 種 CAUGHT，`report_archive_dir_allowed` 如上表補測試後 CAUGHT。合計：舊 48 種與新 18 種中，除 1 種等價突變外全部被抓到。

### 10.5 E-1 pytest（subject `8fd2789`）

在工作目錄的內容等於 `8fd2789`（commit 前後 `run_e1.py`、`tests/test_e1_run.py` 的 SHA-256 為 `14670f81…b043`、`02199ef7…7831`）時執行：

```text
$ .venv/Scripts/python.exe -m pytest -q -rxs
........................................................................ [  1%]
........................................................................ [  3%]
........................................................................ [  5%]
........................................................................ [  7%]
........................................................................ [  9%]
........................................................................ [ 11%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 28%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 36%]
........................................................................ [ 38%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 59%]
........................................................................ [ 61%]
........................................................................ [ 63%]
........................................................................ [ 65%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 71%]
........................................................................ [ 73%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 80%]
........................................................................ [ 82%]
........................................................................ [ 84%]
........................................................................ [ 86%]
........................................................................ [ 88%]
........................................................................ [ 90%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 98%]
.......................................................................  [100%]
3743 passed in 202.78s (0:03:22)
```

exit 0；全數通過，沒有 xfail、沒有 skip（`-rxs` 的摘要中沒有任何 xfail 或 skipped 列）。本 Ticket 的檔案單獨執行：`149 passed`（73 個測試函式）。BASE 時為 3711 個，增加的 32 個全部在 `tests/test_e1_run.py`；沒有修改既有測試的斷言對象，只有 `test_ac1_the_synthetic_chain_from_gpx_to_the_report` 加入 `monkeypatch` 參數與 R-23-20 (a) 的 spy，`test_the_engine_time_file_must_match_the_geometry_archive_and_pairs` 改為每個案例從原檔改起並增加兩例（理由：原本第二例疊在第一例的修改上，沒有單獨觸發封存檔雜湊的核對；第 6 節的突變表已記錄這一點）。

### 10.6 H-1／H-2／H-3 的追加（self-verification，不是 audit）

- **H-2**：輸出位置的封存隔離現在涵蓋四個子命令的每一個輸出（含快照目錄），在任何副作用之前拒絕；R1 的反例（快照目錄與時間檔寫進封存目錄、幾何檔寫進封存目錄）以測試證明被拒絕，封存目錄的檔案不變。四個名稱的檢查只用 `lexists`，不開啟、不讀任何檔。
- **H-3**：失敗的狀態陳述依實際情形：寫出之前的拒絕寫「nothing was written」；writer 一旦被呼叫，就寫可能存在、之前寫出了什麼、沒有移除，不再同時肯定與否定。CL-E1-24 的拒絕如實寫在開啟配速行程之後、沒有寫出幾何檔；說明沒有把比對寫成 GPX 真實性或熟悉度效度的驗證。
- **H-1**：沒有變更（端點、環境變數、30 對上限、不重試的測試照舊通過）。

### 10.7 Artifacts、concerns 與剩餘工作

- `experiments/e1_lite/run_e1.py`、`tests/test_e1_run.py`：commit `8fd2789`。本 worklog：另一個 record-only commit。
- 沒有修改 E1-1～E1-6、`src/` 的任何模組、既有測試檔以外的檔案；沒有讀取、列出或搜尋 `data/`；沒有執行 `experiments/` 下的既有腳本（`freeze.py`、`holdout_eval.py` 只在測試中經 import 呼叫）；沒有網路請求；沒有在 `experiments/freeze/` 建立任何東西；沒有 push。
- **C-23-10（新）**：封存目錄以 E1-6 的四個名稱辨認（DA record 第 5 節列出的做法之一）。一個在 E1-6 執行**之前**就被 E1-7 寫入、之後才被當作封存目錄的資料夾，程式無法事先知道；E1-6 本身只檢查四個名稱，不會因為資料夾中有其他檔而拒絕。真實執行時指定一個專用、空的封存目錄屬 W-E1-RUN。Owner：acceptor（W-E1-RUN）；Reviewer 知悉。不阻擋。
- **C-23-11（新）**：`_in_archive_folder` 也詢問輸出資料夾的每一個上層（到磁碟根目錄）是否有四個名稱之一；在真實環境中這只是幾次 `lexists`，不讀內容。Reviewer 知悉。不阻擋。
- C-23-1～C-23-3、C-23-5、C-23-6、C-23-8、C-23-9 不變；C-23-4、C-23-7 見第 7 節的更新。
- 剩餘：Orchestrator 核對 binding、派 R2（R1-23-01、R1-23-02 的 closure；R-23-19～R-23-21 的核對範圍依 DA record 第 4 節）。真實 GPX 上的比對結果 **NOT VERIFIED**（W-E1-RUN，acceptor）。E1 Lite **NOT RUN**。

## 11. Audit 與裁決的歷史、concerns 的最終狀態（P8 紀錄，2026-11-19）

本節只記錄 audit 與裁決的結果與留下的 tracked items；第 1～10 節不改。本節不宣告 Ticket closure：closure 由 Orchestrator 依 orch-default §7 判定（run record 事件 66 之後）。本次沒有修改程式或測試。

### 11.1 歷史

| 順序 | 事件 | 紀錄 | 結果 |
| --- | --- | --- | --- |
| 1 | 實作（BASE `f9e3834`） | 實作 commit `f9985cc`；worklog 第 1～9 節（`384ae8f`） | `DONE_WITH_CONCERNS`；pytest `3711 passed` |
| 2 | Cycle 1 R1（Codex） | `docs/governance/records/audit/issue-23-c1-r1.md` | `BLOCKING`：**R1-23-01**（封存目錄的禁止寫入沒有涵蓋全部子命令）、**R1-23-02**（已留下輸出時仍宣稱 nothing was written）；routing signal **Q-DA-23-1**（＝C-23-4） |
| 3 | Design Authority | `docs/governance/records/decisions/decision-20261119-issue23-qda.md`；`derivation-spec-e1.md` 第 13 節 **CL-E1-24** | `pace-geometry` 以重建的列綁定凍結的衍生列：R-23-19～R-23-21。R1-23-01、R1-23-02 沒有契約問題（R1 對 R-23-17 的讀法即原意） |
| 4 | Targeted correction（BASE `245619c`） | 實作 commit `8fd2789`；worklog 第 10 節（`2e118c2`） | `DONE_WITH_CONCERNS`；pytest `3743 passed` |
| 5 | Cycle 1 R2 | `docs/governance/records/audit/issue-23-c1-r2.md` | `BLOCKING`：R1-23-01 RESOLVED；R1-23-02 部分修正，剩下 **R2-23-01**（`fetch-engine-times` 寫出快照後，時間檔寫入或讀回失敗的訊息含「no other output file of this run was written」） |
| 6 | Alternate Review | `docs/governance/records/audit/issue-23-c1-alt.md`（run record 事件 66，HEAD `49c77c2`） | **`VERDICT: CLOSURE`**：R1-23-01、R1-23-02 RESOLVED；R2-23-01 事實成立，但整則訊息列出了本次可能留下的全部檔案（快照與時間檔），不構成狀態陳述與 evidence 不符，改判 **Low、non-blocking**（治理 §4.3）。R2 record 不被覆寫，兩者的結論各自保留 |

- 最終的實作 commits：`f9985cc96df3004fe257672ce3bf58927b7cea34`（實作）、`8fd2789aa64c50e0f861942ea1c84627399c9a1f`（correction）。之後沒有再修改 `run_e1.py` 或 `tests/test_e1_run.py`。
- 最終 audit 的 subject：`0749a9d`（含上述兩個實作 commit 與第 10 節的 worklog；之後的 `8fb3503`、`49c77c2` 只是 audit records）。

### 11.2 Concerns 的最終狀態

| # | 最終狀態 | Owner |
| --- | --- | --- |
| C-23-1（DD-E1-2 之外的 `routing` 名稱） | R1 判為契約內的 HOW（`get_route` 介面的一部分，用途沒有擴張）；不需要 DA | — |
| C-23-2（`--no-engine-times`） | R1 判為契約內的 HOW（AP-12 的 NOT RUN）；不需要 DA | — |
| C-23-3（期望的 SHA-256 在真實執行時記在哪裡） | 保留給 W-E1-RUN | acceptor |
| C-23-4（參考 GPX 與凍結列的一致性） | 由 DA 以 CL-E1-24 裁決，`8fd2789` 實作，R2 判定符合 | — |
| C-23-5（路線引擎欄位的分層） | R1 判為符合 CL-E1-17 第 3 項，不是 finding；要改分層屬 DA 的新設計 | — |
| C-23-6（私有輸出與快照目錄在版控外） | 保留給 W-E1-RUN | acceptor |
| C-23-7（依序寫出三個輸出） | 依序寫出本身不是 finding；狀態陳述的問題即 R1-23-02，已解決（Alternate） | — |
| C-23-8（R-23-10 的一句字面引用 `E1-AP-v1`） | 維持 tracked item TI-E1-AP7（計畫改版時處理） | Design Authority |
| C-23-9（真實資料規模、真實路線服務、真實檔案系統） | NOT VERIFIED，保留給 W-E1-RUN | acceptor |
| C-23-10（E1-6 寫出名稱之前的資料夾無法被辨認為未來的封存目錄） | R2、Alternate 判為 non-blocking 的操作限制；真實執行時指定專用、空的封存目錄 | acceptor（W-E1-RUN） |
| C-23-11（對上層目錄詢問四個名稱） | R2 確認 non-blocking：只以 `lexists` 詢問固定名稱，不列目錄、不讀內容 | Executor（說明）；acceptor（W-E1-RUN 的目錄安排） |

### 11.3 Non-blocking 的觀察與其 disposition

- **R2-23-01（Low，non-blocking；Alternate §3.3）。** 建議的改進：把「no other output file of this run was written」這一句的否定範圍明寫（例如「除上述快照外」），並補一個從**空的**快照目錄起跑的回歸測試（writer 失敗與讀回失敗、API 與 CLI，核對完整訊息與實際保留的檔）。Owner：#23 Executor。`run_e1.py` 在 FM-6 程式指紋的範圍內，任何修改都會改變凍結時記錄的程式雜湊；所以若要進行，須在凍結之前、依治理 §1.2 的接受與授權另行安排，**不在本 cycle 進行**，是否進行不由本 worklog 決定。
- **O-ALT-1（Low；Alternate §5）。** `requests_sent` 的階段文字是「failed after sending routing requests (…)」，但階段在迴圈之前就設定；第一個 `get_route` 就拋出例外時（0 次傳輸呼叫、0 個快照），文字仍說已送出請求。它多報而不是少報副作用，也沒有否認任何存在的檔；在 R1 subject 就已存在。Disposition：只記錄，不要求處理；若日後修改 R2-23-01 的用語可以一併考慮。

### 11.4 留下的 tracked items

- 真實資料上的一切（真實 GPX 上 CL-E1-24 的比對結果、真實的封存目錄與輸出位置、真實路線服務與檔案系統的行為）：**NOT VERIFIED**，W-E1-RUN（acceptor；RB-7、OC-1 §4.2）。
- E1 Lite：**NOT RUN**。SPEC-E1 第 5 節 G-4～G-13 仍 BLOCKED（acceptor）。
- 突變檢查的原始紀錄只在 Executor 的 session scratchpad（第 6 節 E-6、第 10.4 節所列的 `probe/mutate.py`、`probe/mutate2.py`、`probe/mutations*.txt`），不在 repo；Alternate 記為 NV-ALT-3，它的判斷不依賴這些紀錄。
- R2-23-01 的建議改進（第 11.3 節），若進行須另行安排。

