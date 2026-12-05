# Decision record — W-E1-RUN：E1 Lite 的正式執行（步驟、明確路徑與 acceptor 的確認）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-w-e1-run`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；預設 mapping。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 91（HEAD `f2d6e2d`，branch `oc1-run7-e2`） |
| 依據 | acceptor 2026-11-27 的 **D-4**（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 1 節、第 2 節第 3 項）：「G-ING＋E1 Lite 正式執行 (Recommended)」——授權依 `FM-20261120-01` 執行 E1 Lite，保留行程依計畫最後讀一次，結果不含座標；**每個 work item 讀取的明確路徑由 DA 列出，經 acceptor 確認後才可讀**。**D-6**：E2 不出真實行程題，SPEC-E1 的 G-13（IS-6）結束（CL-E2-15 (1)） |
| 引用的既有紀錄 | `derivation-spec-e1.md`（IS-1～IS-7、AP-1～AP-13、RE-1～RE-9、§5 G-10、§8.3 W-E1-RUN、CL-E1-19、CL-E1-21、CL-E1-22、CL-E1-24）；`decision-20261119-spec-e1-phase-acceptance.md`（A-7、AR-22-1～AR-22-5、C-23-3、C-23-6、C-23-9、C-23-10、C-23-11、C-R2-22-01、NV-E1-RES、NV-SIA-3）；`decision-20261119-issue22-qda.md` §2.4（AR-22-\*）；`decision-20261120-e1-freeze-preparation.md`（B-7、§6 (d)、§8、§11）；`decision-20261120-e1-freeze-r0-shape.md`；`decision-20261120-e1-freeze-prep-qda.md`；`docs/governance/records/worklog/20261120-e1-freeze.md` 第 9 節（凍結時實際使用的路徑）與它的 C-6；`experiments/freeze/FM-20261120-01.json`；`experiments/e1_lite/ANALYSIS_PLAN.md` 第 4 節 |
| **結論** | Lane **Lightweight**；執行者是 Agent（`gov-executor`），在 acceptor 確認第 7 節的明確路徑與指令之後；保留行程只由最後一個開啟 GPX 的步驟讀一次。**沒有網路請求、沒有 API 支出**；第一次真實路線請求（SPEC-R1 NV-1）**不屬本 work item**（凍結時 `landmarks: null`，路線引擎欄位全部「未比較」）。結果的彙總數字進 git 需要 acceptor 另選（第 7 節問題 2）。沒有 escalation |

## 1. 自行核對的事實（只讀追蹤中的檔案；沒有讀、列出或搜尋 `data/`）

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | 在 HEAD `f2d6e2d`：FM-6 的 16 個檔的指紋等於 `FM-20261120-01` 的 `code.files`；`E1-AP-v1` 的規則 T 雜湊等於清單；凍結清單本身的規則 T SHA-256 是 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`；`git diff --quiet 774dfcc HEAD -- experiments/freeze experiments/e1_lite src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts` exit 0（`774dfcc` 是凍結的 commit） | 本 DA 以 `contracts.freeze_manifest` 的函式只讀追蹤中的程式與清單 |
| F-2 | 凍結清單：`landmarks: null`、`route_snapshots: []`、`research_pace.file = research-01.json`、`derived_segments.file = derived-public-01.json`、`holdout.count = 4`、`list_sha256 = 17c33336…8c02`、`data_origin = real` | `experiments/freeze/FM-20261120-01.json` |
| F-3 | 凍結時使用的路徑（已在追蹤中的紀錄寫明，經 acceptor 授權）：GPX 資料夾 `data/bmw`；對齊的行程對照表 `data/private/e1_freeze/trip_manifest_e1.json`（規則 B SHA-256 `9928eba069e2cc7baa658ac6655f986c3b7f52704c393b2c69d6d33a931cceb6`，16 `pace`／4 `holdout`／1 排除）；兩張凍結表在 `data/private/e1_freeze/frozen/`。B-7 與 W-FREEZE 的 C-6：W-E1-RUN **必須**使用對齊檔，不得使用 `data/private/m1b/trip_manifest.json` | `worklog/20261120-e1-freeze.md` 第 9 節的步驟表、第 352 行；freeze preparation record §7 B-7 |
| F-4 | `.gitignore` 忽略 `data/private/` 與 `data/bmw/`；`git ls-files -- 'data/*' '.env' \| wc -l` 是 0 | `.gitignore`；本 DA 的計數 |
| F-5 | `run_e1.py`：`pace-geometry` 只開啟研究用配速表的 16 趟配速行程（經 `ingest` 的函式），先核對凍結（FM-8）並以 CL-E1-24 把重建的列與凍結列逐列比較，寫一個版控外的幾何檔；`report` 不開 GPX、不連網，以 SHA-256 核對幾何檔與封存檔，寫公開結果（JSON 與 Markdown，只有彙總）與逐趟明細到兩個不同、已存在的資料夾，都只寫一次；`--pace-only` 不需要封存檔；`--no-engine-times` 不需要引擎時間；標準輸出只有計數與 SHA-256 | `experiments/e1_lite/run_e1.py` 檔首與 argparse（第 1265～1309 行） |
| F-6 | `holdout_eval.py` 是唯一開啟保留行程 GPX 的程式：開啟任何 GPX 之前完成 IS-2 的全部檢查；先開啟 16 趟配速行程（AP-8 的參考軌跡），再寫開封紀錄 `e1-holdout-opened.json`，然後開啟 4 趟保留行程，最後寫封存檔 `e1-holdout-archive.json`；兩個檔都經 `.partial` 暫存、`os.link` 發布、只寫一次；失敗分 `before_gpx`、`pace_only`、`holdout_opened` 三種階段；只 fsync 暫存檔，不 fsync 目錄（C-R2-22-01）；檔首仍寫「E2 的部分定義之前不得以真實資料執行」——該前提已由 D-6 結束 | `experiments/e1_lite/holdout_eval.py` 檔首與 argparse（第 718～726 行） |
| F-7 | `ANALYSIS_PLAN.md` 第 4 節的順序：(1) 配速行程的留一趟（`pace-geometry`、`report --pace-only`）；(2) 保留行程的解封與 `holdout_eval.py` 的一次執行；(3) 路線引擎時間的取得（RE-4，SPEC-R1 NV-1）；(4) 最後的報告；(5) `DESIGN.md` §11（G-DOC） | `experiments/e1_lite/ANALYSIS_PLAN.md` 第 126～136 行 |

## 2. Lane、boundary 與執行者

- **Boundary：在 OC-1 boundary 內**（OC-1 §2.1 第 5 項、§4.2；E1 Lite 的正式執行由 acceptor 以 D-4 指示）。本 work item 不改變任何 accepted 語義、不修改任何程式、計畫或凍結清單。
- **Lane：Lightweight**（Bindings 第 4 節第 1 列；與 W-FREEZE 同一判定，`decision-20261120-e1-freeze-preparation.md` §8）：以已凍結、已審過的工具在真實資料上依固定順序執行一次，一個 execution unit，不建立新的設計基線。Contract reference＝D-4 的原文與 acceptor 對第 7 節的確認原文。Worklog：`docs/governance/records/worklog/20261128-e1-run.md`。
- **執行者：Agent（`gov-executor`），在 acceptor 確認之後。** 依據：Bindings RB-7(1) 允許讀取「acceptor 針對該 work item 以明確路徑授權的檔案」，D-4 第 3 項規定明確路徑由 DA 列出、acceptor 確認；RB-7(2) 的解封由 acceptor 決定，D-4 已決定「保留行程依計畫最後讀一次」。W-FREEZE 以同樣的方式由 Agent 執行。acceptor 若要親自執行解封（S5），選第 7 節問題 1 的 (B)。Executor 自己不讀、不列出、不 stat、不搜尋 `data/` 下的任何東西：觸及 `data/` 的只有第 3 節列出的指令與程式在其中的讀寫。
- **高風險類別**：**H-2**（執行開啟 GPX 的程式、決定衍生輸出的位置；判定 3.2 第 1、4 項）、**H-3**（保留行程的隔離與一次讀取、結果與狀態的陳述；判定 3.3 第 1、3 項）。H-1 不涉及（沒有網路、沒有憑證）；H-4 不涉及。**Independent audit：必要，一次**，在結束之後（Bindings 第 5 節）；審查者沒有 `data/` 的授權，需要私有資料才能核對的項目記 NOT VERIFIED（Bindings 第 3.7 節第 3 項）。
- **並行**：本 work item 只寫 `data/private/e1_run/` 與自己的 worklog，與 E2-7（#53）的檔案不重疊；S0 的 pytest 只跑 E1 相關的測試，不受 E2-7 進行中的檔案影響。

## 3. 步驟、指令與明確路徑

全部在 repo 根目錄、Git Bash 下執行。`<G>`、`<A>` 是前一步印出的 SHA-256（C-23-3：記在 worklog 的步驟表）。任一步不是 exit 0 就停止（第 5 節）。

| 步驟 | 指令 | 讀取（明確路徑） | 寫入（明確路徑） | 通過條件 |
| --- | --- | --- | --- | --- |
| **S0** 前置（不觸及 `data/`） | `git status --porcelain -- src experiments/e1_lite experiments/freeze`；`git diff --quiet 774dfcc HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments/e1_lite experiments/freeze`；`PYTHONPATH=src .venv/Scripts/python.exe -c "import json; from moto_copilot.contracts import freeze_manifest as F; m=json.load(open('experiments/freeze/FM-20261120-01.json',encoding='utf-8')); print(F.code_fingerprint('.')==m['code']['files'], F.rule_t_file_sha256('experiments/e1_lite/ANALYSIS_PLAN.md')==m['analysis_plans']['e1']['sha256'], F.rule_t_file_sha256('experiments/freeze/FM-20261120-01.json'))"`（期望輸出 `True True 5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`）；`.venv/Scripts/python.exe -m pytest -q tests/test_e1_analysis_plan.py tests/test_e1_freeze.py tests/test_e1_geometry.py tests/test_e1_holdout_eval.py tests/test_e1_metrics.py tests/test_e1_run.py tests/test_freeze_manifest.py tests/test_ingest.py tests/test_ingest_cli.py tests/test_pace_table.py`；`git ls-files -- 'data/*' '.env' \| wc -l` | 追蹤中的程式與 `experiments/freeze/FM-20261120-01.json` | 無 | porcelain 空；diff exit 0；指紋、計畫與清單雜湊（`5fe7160c…829c`）相同；pytest 全數通過；計數 0 |
| **S1** 對照表的雜湊 | `PYTHONPATH=src .venv/Scripts/python.exe -c "from moto_copilot.contracts import freeze_manifest as F; print(F.rule_b_file_sha256('data/private/e1_freeze/trip_manifest_e1.json'))"` | `data/private/e1_freeze/trip_manifest_e1.json`（只讀它的位元組算雜湊） | 無 | 印出的值等於 `9928eba069e2cc7baa658ac6655f986c3b7f52704c393b2c69d6d33a931cceb6`（B-7；凍結時 R0 以這個檔 PASS，所以 M1～M5 的角色核對不必重跑） |
| **S2** 建立輸出資料夾 | `mkdir data/private/e1_run data/private/e1_run/geometry data/private/e1_run/pace_only data/private/e1_run/pace_only/public data/private/e1_run/pace_only/private data/private/e1_run/archive data/private/e1_run/final data/private/e1_run/final/public data/private/e1_run/final/private`（不加 `-p`：`data/private/e1_run` 已存在時失敗） | 無 | 上列 9 個新的空資料夾（`data/private/` 被 `.gitignore` 忽略） | exit 0。`archive/` 是專用、空的封存目錄（C-23-10、CL-E1-21 第 1 項），它的上層沒有其他輸出 |
| **S3** 配速行程的幾何 | `PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_lite/run_e1.py pace-geometry --manifest experiments/freeze/FM-20261120-01.json --frozen-dir data/private/e1_freeze/frozen --gpx-dir data/bmw --trip-manifest data/private/e1_freeze/trip_manifest_e1.json --no-landmarks --out data/private/e1_run/geometry/pace-geometry.json` | 清單；`data/private/e1_freeze/frozen/research-01.json`、`derived-public-01.json`；`data/private/e1_freeze/trip_manifest_e1.json`；`data/bmw` 的檔名清單與其中研究用配速表的 16 趟配速行程 GPX（程式依對照表的 `source_file` 開啟，各一次） | `data/private/e1_run/geometry/pace-geometry.json` | exit 0；印出計數與 `<G>`。CL-E1-24 的逐列比對通過（不通過時程式在寫出之前拒絕） |
| **S4** 配速行程的報告 | `PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_lite/run_e1.py report --manifest experiments/freeze/FM-20261120-01.json --frozen-dir data/private/e1_freeze/frozen --geometry data/private/e1_run/geometry/pace-geometry.json --geometry-sha256 <G> --pace-only --no-engine-times --public-dir data/private/e1_run/pace_only/public --private-dir data/private/e1_run/pace_only/private` | 清單；兩張凍結表；幾何檔（不開 GPX、不連網） | `data/private/e1_run/pace_only/public/` 的公開結果（JSON、Markdown）；`data/private/e1_run/pace_only/private/` 的逐趟明細 | exit 0；印出計數與 SHA-256 |
| **檢查點 CP-E1** | Orchestrator 核對 S0～S4 的 exit code 與標準輸出（只有計數與 SHA-256），全部通過才進入 S5 | — | run record 一列 | 任何一項不符就停止，保留行程仍未解封 |
| **S5** 保留行程的解封（**唯一一次**） | `PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_lite/holdout_eval.py --manifest experiments/freeze/FM-20261120-01.json --frozen-dir data/private/e1_freeze/frozen --gpx-dir data/bmw --trip-manifest data/private/e1_freeze/trip_manifest_e1.json --no-landmarks --archive-dir data/private/e1_run/archive` | 清單；兩張凍結表；對照表；`data/bmw` 的檔名清單、16 趟配速行程 GPX（參考軌跡）與 **4 趟保留行程 GPX**（各一次）；被排除的那 1 趟不開啟、不 stat | `data/private/e1_run/archive/e1-holdout-opened.json`、`data/private/e1_run/archive/e1-holdout-archive.json`（各經 `.partial` 暫存名稱發布） | exit 0；印出保留行程數 4、參考行程數 16、封存檔的 `<A>`。**本 work item 中最後一個開啟 GPX 的步驟；之後任何步驟都不開啟 GPX** |
| （RE-4，不執行） | `engine-pairs`、`fetch-engine-times` | — | — | 不執行：`landmarks: null`，沒有路段、沒有地標對；路線引擎欄位依 G-10 全部「未比較：地標座標沒有在凍結時提供」（第 4 節） |
| **S6** 最後的報告 | `PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_lite/run_e1.py report --manifest experiments/freeze/FM-20261120-01.json --frozen-dir data/private/e1_freeze/frozen --geometry data/private/e1_run/geometry/pace-geometry.json --geometry-sha256 <G> --archive data/private/e1_run/archive/e1-holdout-archive.json --archive-sha256 <A> --no-engine-times --public-dir data/private/e1_run/final/public --private-dir data/private/e1_run/final/private` | 清單；兩張凍結表；幾何檔；封存檔（不開 GPX、不連網；不讀開封紀錄） | `data/private/e1_run/final/public/` 的公開結果；`data/private/e1_run/final/private/` 的逐趟明細 | exit 0；印出計數與 SHA-256 |
| **S7** 紀錄與 commit | worklog 的步驟表（指令、exit code、標準輸出的全部行）；依第 7 節問題 2 的選擇處理公開結果；`git diff --cached --name-only`；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l`；`git commit --only <worklog>[ <公開結果的複本>]` | 公開結果（只在問題 2 選 (B) 時讀取並複製） | `docs/governance/records/worklog/20261128-e1-run.md`；問題 2 選 (B) 時，`experiments/e1_lite/results/` 下 S4、S6 的公開結果複本 | 暫存只有上列；計數 0；不 push |

**哪些內容可以進 git、log、文件或 evidence（RB-7(3)）。** 只有：各步驟的指令（含上表的固定路徑名稱）、exit code、標準輸出與標準錯誤的行（程式保證只有計數、SHA-256 與規則名稱），以及問題 2 選 (B) 時的公開結果檔（只有彙總數字；依 AP-12 與 F-5 不含 `trip_id`、座標、日期時間、檔名、路徑與地標的經過順序）。**不得**進入的：幾何檔、封存檔、開封紀錄、逐趟明細、對照表、GPX，或任何由它們讀出的值（含逐趟的熟悉度、重疊比例、行程時間）。Executor 不讀幾何檔、封存檔與逐趟明細的內容；公開結果只在問題 2 選 (B) 時以複製的方式處理，並在 commit 前以 `git diff` 確認只有彙總。

**run record 記什麼**（Orchestrator）：S0～S6 每一步的 exit code、計數與 SHA-256（`<G>`、`<A>`、公開結果的雜湊）、CP-E1 的判定、失敗時的階段與規則名稱；不記任何路徑以外的私有內容。

## 4. 第一次真實路線請求（SPEC-R1 NV-1）

**不屬本 work item。** 凍結清單的 `landmarks` 是 `null`（acceptor 2026-11-20 的決定，G-10），所以沒有地標對、沒有 RE-4 的請求；`report` 以 `--no-engine-times` 執行，路線引擎欄位依 AP-12 全部列為「未比較：地標座標沒有在凍結時提供」。第一次真實路線請求屬 E2 的路線快照（W-E2-DATA）或產品的正式路線解析，由它們的 derivation 寫明對象與範圍。

## 5. 停止條件與失敗的處理

所有失敗：**不自動重試**，不刪除、不移動、不改寫任何已寫出的檔，不清除 `.partial` 暫存名稱；如實記錄 exit code、階段與規則名稱；route 至下列 authority。

| 情形 | 處理 | Authority |
| --- | --- | --- |
| S0 任一項不符（FM-6、計畫或清單改變；pytest 失敗；有追蹤中的私有檔） | 停止，不觸及 `data/` | DA（FM-6 改變時只能在讀取保留行程之前依「取代與作廢」重新凍結） |
| S1 的雜湊不符（對照表在凍結之後改變，B-7） | 停止；不得改用 `data/private/m1b/trip_manifest.json` | acceptor |
| S2 失敗（資料夾已存在） | 停止，不刪除既有資料夾 | acceptor（是否改用新的資料夾名稱） |
| S3 拒絕（凍結核對、CL-E1-24 的逐列比對不符、熟悉度為 `null`） | 停止；保留行程仍未解封；程式在寫出幾何檔之前拒絕 | acceptor（查明與再執行，W-E1-RUN）；DA（任何程式修改只能在讀取保留行程之前依「取代與作廢」） |
| S4 失敗 | 停止；保留行程仍未解封 | DA（判定原因）；再執行需要新的空資料夾，屬 acceptor |
| S5 拒絕，階段 `before_gpx` 或 `pace_only` | 停止；保留行程仍未被讀取；再執行是 AR-22-1 | acceptor（AR-22-1；`archive/` 中若已有四個名稱之一，屬 AR-22-4） |
| S5 失敗，階段 `holdout_opened`（含寫入中斷、斷電；C-R2-22-01：目錄沒有 fsync，目錄項目不保證） | 停止；開封紀錄留在原處；**不再讀取保留行程** | acceptor（AR-22-2～AR-22-5；沒有封存檔時報告依 AR-22-5 如實寫明「保留行程的評估已執行、在開啟之後失敗、沒有封存資料」） |
| S5 成功但標準錯誤有「暫存名稱無法移除」的警告 | 執行成功，照實記錄；不清除該暫存名稱 | acceptor（知悉） |
| S6 失敗 | 停止；它不開 GPX，再執行不是第二次讀取。只能以新的空資料夾 `data/private/e1_run/final-2/public`、`data/private/e1_run/final-2/private` 再執行一次（問題 1 一併確認） | DA（判定原因） |
| 任何步驟出現網路請求或要求金鑰 | 不可能（程式沒有網路路徑）；若發生即停止 | acceptor |

結果不論是否支持 H1 都照實記錄（`DESIGN.md` §6.2 驗收標準 4）；AP-7 的標示依 CL-E1-9；配速行程的留一趟不是事前預測、保留行程有已知的污染（AP-10、§6.2）。寫進 `DESIGN.md` §11 屬之後的文件工作（W-DOC-FINAL），不屬本 work item。

## 6. 支出

**沒有 API 支出、沒有網路請求。** 所有步驟都在本機執行；`fetch-engine-times` 不執行。

## 7. 給 acceptor 的問題（原文，供選項提問）

**問題 1：W-E1-RUN 的明確路徑與執行者**

> W-E1-RUN（E1 Lite 的正式執行，依您 2026-11-27 的 D-4）只讀寫下列路徑，請確認：
>
> **讀取**
> - `experiments/freeze/FM-20261120-01.json`（凍結清單，已在 git 中）
> - `data/private/e1_freeze/frozen/research-01.json`、`data/private/e1_freeze/frozen/derived-public-01.json`（凍結時的兩張表）
> - `data/private/e1_freeze/trip_manifest_e1.json`（凍結時對齊的行程對照表；先核對它的雜湊仍是 `9928eba0…cceb6`）
> - `data/bmw/` 的檔名清單，以及其中由對照表指定的 16 趟配速行程與 **4 趟保留行程**的 GPX；被排除的 1 趟不開啟
>
> **寫入**（都在不進 git 的 `data/private/` 之下，新建、只寫一次）
> - `data/private/e1_run/` 與其下的 `geometry/`、`pace_only/public/`、`pace_only/private/`、`archive/`、`final/public/`、`final/private/`；最後的報告失敗時另用 `final-2/public/`、`final-2/private/` 再執行一次
>
> **依序執行**：(S3) `run_e1.py pace-geometry` → (S4) `run_e1.py report --pace-only` → Orchestrator 核對 → (S5) `holdout_eval.py`：保留行程的解封，**只執行一次** → (S6) `run_e1.py report`（含封存檔）。所有步驟不連網、沒有 API 支出；路線引擎時間不取得（凍結時沒有地標檔）。保留行程在 S5 之後不再被任何步驟開啟；S5 失敗時不重試，由您決定。
>
> - (A) 確認，Agent 依序執行全部步驟 (Recommended)
> - (B) 確認，但 S5（保留行程的解封）由我親自執行，其他步驟由 Agent 執行
> - (C) 先不要執行

**問題 2：結果的彙總數字進 git**

> S4、S6 產生的公開結果表（JSON 與 Markdown）只有彙總數字，不含行程代號、座標、日期時間或檔名。要不要把它們放進 git？
>
> - (A) 不放進 git：worklog 只記指令、結束代碼、計數與 SHA-256；結果表留在 `data/private/e1_run/`，之後寫 `DESIGN.md` §11 時再決定
> - (B) 放進 git：把兩份公開結果表複製到 `experiments/e1_lite/results/`，與 worklog 一起在本機 commit（不 push） (Recommended)

（問題 2 的 (B) 是 RB-7(3) 對「由私有資料導出的彙總數字」進版控的授權；選 (A) 不影響執行。）

## 8. 需要其他 authority 的事項

| # | 事項 | Authority |
| --- | --- | --- |
| A-W1 | 第 7 節問題 1、問題 2 | **acceptor**（RB-7(1)、(2)、(3)；D-4 的明確路徑確認） |
| A-W2 | 執行之後的 independent audit（H-2、H-3） | `primary_reviewer`（依 Bindings 的順序） |
| A-W3 | `DESIGN.md` §11 的 E1 Lite 結果與 §12 的相關限制 | 之後的文件工作（W-DOC-FINAL，DA derive） |
| A-W4 | `holdout_eval.py` 檔首「E2 的部分定義之前不得執行」一句已因 D-6 過時；它在 FM-6 範圍內，不修改 | 知悉（不影響執行；之後的文件同步） |

## 9. 是否改變 accepted 語義；escalation

不改變 accepted 語義：本 record 只把已凍結的計畫（`E1-AP-v1` 第 4 節）、已審過的工具與 acceptor 的 D-4、D-6 寫成可執行的步驟與路徑；第 4 節步驟 (3) 依 G-10 不適用。沒有新增 Must，沒有修改程式、計畫或凍結清單。沒有 escalation：E-DA/D1、D2 都不成立；接受與授權的缺口（明確路徑、結果進 git）依治理 §2.5 交 acceptor。

## 10. 執行紀錄

讀過：`decision-20261127-acceptor-authorizations.md` 全文；`worklog/20261120-e1-freeze.md` 中所有含 `data/` 的行與第 9 節的步驟表；`experiments/e1_lite/run_e1.py` 檔首與 argparse；`experiments/e1_lite/holdout_eval.py` 檔首與 argparse；`experiments/e1_lite/ANALYSIS_PLAN.md` 第 4 節；`decision-20261119-spec-e1-phase-acceptance.md` 中 A-7、AR-22、C-23、C-R2-22-01、NV-E1-RES、NV-SIA-3 的各行；`decision-20261119-issue22-qda.md` 的 AR-22-1～AR-22-5 與版控外一段；`worklog/issue-23.md` 中 C-23-3、C-23-6、C-23-9、C-23-10 的各行；`decision-20261120-e1-freeze-r0-shape.md` 的章節；`.gitignore`。執行：`git log`、`git status --short`、`git ls-files`（`tests`、`data/*` 與 `.env` 的計數）、`git diff --quiet 774dfcc HEAD -- …`；以 `PYTHONPATH=src` 執行 `contracts.freeze_manifest` 的 `code_fingerprint`、`rule_t_file_sha256`（只讀追蹤中的程式、計畫與清單）。

沒有讀取、列出、stat 或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；沒有執行 `experiments/` 下任何腳本；沒有網路、API、LLM 或 GitHub 呼叫；沒有修改程式、測試、run record。只以 `git commit --only` 提交本 record，不 push。

Decision: W-E1-RUN — Lightweight；acceptor 確認第 7 節之後由 Agent 執行（或依問題 1 (B) 由 acceptor 執行 S5）；S0 前置 → S1 對照表雜湊 → S2 建立 `data/private/e1_run/` → S3 `pace-geometry` → S4 `report --pace-only` → CP-E1 → S5 `holdout_eval.py`（唯一一次讀保留行程）→ S6 最後的 `report`；沒有網路、沒有 API 支出；NV-1 不屬本 work item；結果的彙總數字進 git 待問題 2；H-2、H-3，結束後一次 independent audit；沒有 escalation。
