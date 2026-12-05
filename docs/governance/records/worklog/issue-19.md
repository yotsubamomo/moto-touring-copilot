# Worklog — Issue #19（SPEC-E1 E1-3）凍結用的腳本（`experiments/e1_lite/freeze.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #19（SPEC-E1 E1-3），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **cycle 1 R1 BLOCKING（`audit/issue-19-c1-r1.md`，R1-19-01）→ Executor 的 targeted correction 完成，回報 `DONE`（第 12 節）**：pytest `3378 passed`；等待 R2。Ticket closure 由 Orchestrator 判定。以下為先前狀態：**依 C-19-6 的裁決（`decision-20261119-issue19-c196.md`，CL-E1-14）完成修改，Executor 回報 `DONE`（第 11 節）**：R-19-17～R-19-19 已實作並有測試，pytest `3362 passed`；等待 R1。Ticket closure 由 Orchestrator 判定。以下為先前狀態：**依 DA 裁決（`decision-20261119-issue19-qda.md`，CL-E1-11～CL-E1-13）完成 rework，Executor 回報 `DONE`（第 10 節）**：R-19-12～R-19-16 已實作並有測試，pytest `3350 passed`；等待 R1。Ticket closure 由 Orchestrator 判定。以下為先前狀態：**Executor 回報 `NEEDS_DA`**：實作與測試完成，AC(1)～AC(7)、R-19-1～R-19-11 都有測試證據，pytest `3320 passed`（第 6 節）。有一項契約缺口需要 Design Authority 裁決：凍結清單 `manifest_id` 與 `analysis_plans.e1.plan_id` 的取值來源（Q-DA-19-1，第 7 節 C-19-1）。目前以「呼叫者明確提供、只經 E1-2 的結構檢查」的方式暫時實作；裁決若不同，修改集中在 `freeze()` 的兩個參數與一個檢查。Independent audit 尚未進行；Ticket closure 由 Orchestrator 判定 |
| Subject | **R1 修正的實作 commit `b8971e2c00fa71e8a89cb7fd84528274acad0ed9`（`b8971e2`），BASE `a1a2981`**（第 12 節）。以下為先前內容：**CL-E1-14 的實作 commit `2d6aa2e2243d2f2993fa70850d7eba47f7a39cb8`（`2d6aa2e`），BASE `eb6ac04`**（第 11 節）。以下為先前內容：**rework 實作 commit `06ba00856a9d4398ca856dd24196add51876bf72`（`06ba008`），rework BASE `2cbd0a4`**（第 10 節）。以下為先前內容：branch `oc1-run3-e1-rte`；BASE `255c79f`；**實作 commit `16a685dc49e97872fb7398b370d04ae3d3d76598`（`16a685d`）**。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-19 |

## 1. Contract reference

- **Ticket**：Issue #19 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-19-body.md`）以 `sha256sum` 重算為 `e3ba169ee35973f0e869debffc2664d390c6c61e485e3f9e8e69f540f2dbd7a1`，等於 run record 第 4 節的值。內文是 SPEC-E1 第 6.0 節全文＋第 6.3 節全文＋引用行（SPEC-E1 v1，commit `f61768d`，第 4 節；OC-1）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md`）：第 4.3 節 FM-1～FM-8、第 4.4 節 DD-E1-5、DD-E1-6、第 5 節（12/5 Gate）、第 6.0 節（禁令、E-1～E-7）、第 6.3 節（E1-3 的範圍、AC、排除、依賴、AB、高風險類別 H-2、H-3）、第 13 節 CL-E1-1～CL-E1-10。
- **Clarifications（MUST）**：
  - `decision-20261118-issue17-c171.md`：CL-E1-1（規則 T／B），第 2.3 節 R-19-1～R-19-3。
  - `decision-20261118-issue18-c181.md`：CL-E1-4、CL-E1-5，R-19-4～R-19-7。
  - `decision-20261119-issue18-qda.md`：CL-E1-6，R-19-8。
  - `decision-20261119-issue18-qda1-escalated.md`：CL-E1-7（FG-1～FG-9），R-19-9～R-19-11（含 R-19-10 對 R-19-6「檔名屬 HOW」的取代）。
  - `decision-20261119-issue20-qda.md`（CL-E1-8）、`decision-20261119-issue20-qda2-escalated.md`（CL-E1-9、CL-E1-10）：兩者對 #19 寫明「沒有新要求」（後者第 265、303 行；前者第 118 行）；凍結清單的 `margin_basis` 取自 `create_pace_table` 回傳的表頭（R-19-9 已要求），本實作照做。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）§2.1 第 5 項、§4.2。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.2（H-2）、§3.3（H-3）、§5（self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a285159dc8ceae1f5.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #19 E1-3」。
- Executor 自行觀測（`16a685d` 之後、寫本 worklog 之前，以第 3.6 節的掃描方式）：agentId `a285159dc8ceae1f5`，(`claude-opus-5-5`, `high`) 88 則，集合只有一個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個數字內，Orchestrator 採用本 return 前須自行核對全部 assistant 訊息。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3（第 0～7 節）、SPEC-E1 全文（含第 13 節）、上列四份 decision record 全文、兩份 #20 decision record 中與 #19 相關的列、Issue #19 原文（核對雜湊）、高風險類別 record §5、worklog `issue-18.md`（格式參考）、`docs/conventions/git-commit-rules.md`；程式：`contracts/freeze_manifest.py` 全文、`contracts/__init__.py`、`contracts/schemas.py`（契約 1 的列）、`pace/table.py` 第 1～300 行（`build_pace_table`、`create_pace_table` 的版本與寫檔方式）、`ingest/__init__.py`、`ingest/segments.py`（`IngestParams`、`build_rows`、`to_public`、曲率）、`ingest/gpx.py`、`ingest/__main__.py`（行程對照表的格式、私有版衍生路段表的外形）、`experiments/e1_lite/metrics.py` 檔首與 `tests/test_e1_metrics.py` 檔首（匯入方式）、`tests/test_freeze_manifest.py` 的合成 helper、`tests/test_ingest.py` 的合成軌跡 helper、`pyproject.toml`、`.gitignore` 的相關列。
2. 新增 `experiments/e1_lite/freeze.py`（第 5 節）。
3. 新增 `tests/test_e1_freeze.py`（83 個案例）。合成 GPX 在 pytest 的暫存目錄產生，由測試以 `ingest.read_gpx` 讀入、以 `ingest.build_rows` 產生配速行程列；所有輸出寫到 `tmp_path`。
4. 突變檢查（第 6 節 E-6）：36 種突變，第一次 34 種抓到、2 種漏網；補 2 個測試後 36 種全部抓到。
5. 全套 pytest：`3320 passed`（E-1）。
6. 依 SA-1 在 topic branch 作本機 commit `16a685d`；commit 前以 `git diff --cached --name-only` 確認暫存的只有上列 2 個檔案，不含 `.env`、GPX、FIT、`data/` 或測試的暫存檔。
7. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有執行 `experiments/` 下任何既有腳本，也沒有以命令列對任何真實路徑執行 `freeze.py`；沒有發出網路請求；沒有產生真實凍結清單，沒有在 `experiments/freeze/` 建立任何檔案或目錄；沒有修改 `src/moto_copilot/` 的任何模組、`experiments/e1_lite/metrics.py`、`ANALYSIS_PLAN.md`、`DESIGN.md`、`docs/spec/` 或任何 decision／audit／run record。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-19-1 | **檢查全部在第一次寫入之前完成。** 研究用配速表先以 `pace.build_pace_table`（與 `create_pace_table` 內部同一個函式、同一個 `built_at`）在記憶體建立，並以 `validate_pace_table` 對公開版列核對契約 3；凍結清單以同樣的值（研究用配速表的雜湊以 64 個 `0` 暫代）先過 `fm.manifest_violations`。之後才依序寫出公開版衍生路段表、`research-NN`（`create_pace_table`）、凍結清單。寫出後比對 `create_pace_table` 回傳的表頭與類別等於記憶體中的值，不同即以 `self_check` 停止 | E1-3 範圍「在記憶體中完成全部計算與檢查之後，依序寫出」；AC(2)「在寫出任何檔案之前拒絕」；R-19-5、R-19-9「在寫出任何檔案之前拒絕」。研究用配速表的雜湊依 R-19-1 只能讀回已寫出的檔案計算（`create_pace_table` 在 Windows 以文字模式寫出 CRLF），所以寫入前不能先知道它；FM-3 的格式檢查與雜湊值無關 |
| D-19-2 | `create_pace_table` 收到的是**公開版列**（`ingest.to_public` 的輸出），與寫出的公開版衍生路段表同一批 | `verify_freeze` 以公開版列做契約 3 的驗證（FM-8 第 (3) 項）；配速表不用 `start_time`；DD-E1-5 的順序 |
| D-19-3 | 行程對照表以 E1-2 的 `parse_strict_json` 解析，只讀 `trip_id`、`trip_role`：必須是含 `trips` 清單的物件，每一項有非空字串的 `trip_id`、`trip_role`。同一個 `trip_id` 同時是 `pace` 與 `holdout` 時以 `role_overlap` 拒絕；其他重複以 `trip_manifest` 拒絕；沒有 `pace` 項目時拒絕。`pace`、`holdout` 以外的角色（例如被排除的一趟）不使用 | DD-E1-5「行程對照表只讀角色與代號」；CL-E1-6「E1 其他程式解析、並據以核對或計算的 JSON 輸入」使用同一個嚴格解析函式（R-19-8）。不使用 `ingest.__main__.load_manifest`：它以一般的 `json.loads` 解析並要求 `source_file`，而且匯入它會連帶匯入 `read_gpx` 所在的模組 |
| D-19-4 | 輸入列先以契約 1 私有版驗證，再以公開版與 public／private 配對驗證；違反時只回報數量 | E1-3 輸入是 `ingest` 的私有版輸出；公開版要通過 FM-8 第 (3) 項（CL-E1-5 D-18-2）；契約訊息含 `trip_id`，不得輸出（AC(7)） |
| D-19-5 | **輸出位置。** `data_origin = synthetic` 時，凍結清單的路徑**或輸出目錄**在 `experiments/freeze/` 之內（含其下），都拒絕；比對的是呼叫者給的 `repo_root` 與腳本所在的 repository 兩者的 `experiments/freeze/`（解析後、依系統的大小寫規則）。檢查在任何存在性檢查之前，所以目錄不存在也一樣拒絕；腳本不建立任何目錄 | DD-E1-6 原文只寫凍結清單；輸出目錄也一併拒絕是較嚴的讀法：DD-E1-6 的理由是「合成資料產生的凍結清單只存在於測試的暫存目錄」，而同一次凍結的兩張表與凍結清單是一組；E1-3 的排除也寫「把任何檔案放進 `experiments/freeze/`」。只會拒絕合成的凍結，對真實凍結（G-11）沒有影響。若 DA 認為只應限制凍結清單，刪除 `or _inside(out_dir, freeze_dir)` 與對應的測試即可 |
| D-19-6 | **不覆寫。** 寫入前檢查：輸出目錄中有任何 `research-<數字>.json`（不分大小寫）其數字等於要建立的編號（例如 `research-001.json` 與編號 1）；`research-NN.json`、`derived-public-NN.json`、凍結清單任一已存在；凍結清單路徑等於另兩個輸出之一。任一成立即拒絕。寫入本身都是「不存在才建立」（`write_text_once`、`create_pace_table` 的 `"x"`） | AC(3)、SB2-T13；`create_pace_table` 以數字判定同一版本（`_existing_versions`），寫入前用同一規則，避免先寫出公開版衍生路段表、再在 `create_pace_table` 失敗 |
| D-19-7 | **取值來源（R-19-9）。** `research_pace` 的 FM-3 值取自 `create_pace_table` 回傳的表頭；兩個 `file` 取自 `fm.research_pace_file_name`／`fm.derived_segments_file_name`；`derived_segments.ingest_version` 是列的唯一值且必須等於 `IngestParams().ingest_version`；`analysis_plans.e1.path` 是 `fm.plan_paths(plan_id)` 中與呼叫者的計畫檔（相對於 repository 根目錄）相同的那一個；`code.files` 是 `fm.code_fingerprint(repo_root)`；`landmarks.file` 是 `fm.LANDMARKS_FILE`，地標檔的檔名不是它時拒絕，地標檔只以位元組計算規則 B 雜湊、不解析；`holdout` 由行程對照表的 `holdout` 項目以 `fm.holdout_list_sha256` 計算；`route_snapshots` 是空清單；`created_at` 是執行時刻（`+08:00`，到秒） | R-19-9、R-19-10、FM-5、FM-7（E1 不使用快照段，可以是空清單）。`created_at` 只有一種合理讀法（凍結清單的建立時刻） |
| D-19-8 | **`manifest_id`、`analysis_plans.e1.plan_id`：暫時由呼叫者明確提供**（`freeze()` 的必填參數、CLI 的 `--manifest-id`、`--plan-id`），只經 E1-2 的結構檢查（FG-9 的嚴格格式、FG-7 的路徑與 `plan_id` 的對應）；不由輸出檔名、計畫檔內容或 `created_at` 推得，也不強制它們一致。**這是 Q-DA-19-1 的暫時做法，不是裁決**（第 7 節 C-19-1） | Ticket 的輸入清單沒有這兩項，SPEC-E1 與 R-19-9 也沒有寫它們的來源 |
| D-19-9 | `landmarks.list_basis` 與地標檔一起由呼叫者提供（`public12`／`public12+c1`），沒有地標檔時必須沒有 `list_basis`。API 的 `landmarks_path`、`landmarks_basis` 沒有預設值，呼叫者必須明寫 `None`；CLI 必須二選一：`--landmarks`（加 `--landmarks-basis`）或 `--no-landmarks` | E1-3 範圍「地標檔（或明確的『沒有地標檔』）」；RE-1／CL-E1-2「採用的清單範圍記入 `landmarks` 段」，範圍是 acceptor 依 AQ-3 的決定，只能由呼叫者提供；FG-9 的列舉 |
| D-19-10 | **程式指紋與計畫檔的根目錄。** `freeze()` 的 `repo_root` 預設是腳本所在的 repository；CLI 沒有改變它的選項，所以命令列執行時程式指紋一定是正在執行的程式。測試以合成的 repository 傳入 `repo_root` | FM-6、FM-8 第 (5) 項；R-19-3(a) 需要以合成計畫測試 |
| D-19-11 | **輸出與錯誤。** 標準輸出只有 5 行：配速行程趟數、保留行程趟數、三個寫出檔案的 SHA-256（衍生路段表與研究用配速表依規則 B；凍結清單依規則 T，只用 LF 所以與規則 B 相同）。拒絕時標準輸出為空，標準錯誤只寫 `FreezeRefused` 的原因與訊息（訊息只寫規則，不重複值、路徑或 `trip_id`）；其他例外只寫型別名稱（其訊息可能含路徑） | AC(7)、DD-E1-5「只印出趟數與各檔的 SHA-256」；R-19-9、R-19-11(b) |
| D-19-12 | **寫入之後的失敗。** 自我核對失敗、或第一個檔案寫出之後才失敗時，以 `FreezeRefused(written=True)` 回報，已寫出的檔案保留原狀（不刪除、不覆寫）；CLI 印 `refused after writing` | FM-1 的「只寫一次……不修改、不刪除」；寫入前的檢查已涵蓋可預期的失敗，剩下的是檔案系統錯誤與自我核對 |
| D-19-13 | `min_segments` 是模組常數 30，`method` 由 `pace` 固定為 `median_unweighted`；`freeze()` 與 CLI 都沒有改變它們的參數 | AC(1)、AP-4 |
| D-19-14 | 腳本匯入 `moto_copilot.ingest.segments`（`IngestParams`、`to_public`）與 `moto_copilot.pace.table`。匯入 `moto_copilot.ingest.segments` 會執行 `moto_copilot/ingest/__init__.py`，它定義（不呼叫）`read_gpx`；腳本本身不匯入、不呼叫任何讀 GPX 的函式，執行時也沒有開啟任何 `.gpx`（AC(5) 的兩個測試） | R-19-4（`to_public`）、R-19-9（`IngestParams()`）；不修改既有模組 |

## 5. Artifacts

| 檔案 | 內容 | SHA-256（工作目錄，LF） |
| --- | --- | --- |
| `experiments/e1_lite/freeze.py` | `freeze()`（全部檢查、三次寫入、自我核對）、`verify_written_freeze()`（以 E1-2 的 `verify_manifest_file_sha256`、`verify_freeze`、`verify_landmarks_file` 自我核對）、`FreezeRefused`（`reason`、`written`）、`FreezeResult`、CLI `main()`。只匯入標準函式庫、`moto_copilot.contracts`、`moto_copilot.ingest.segments`、`moto_copilot.pace.table`。FG-8：檔名 `freeze` 在語法內 | `c05dcf3b343b5a336042921395ef7ba0ecd8761208bbd4d0e140ff089a345140` |
| `tests/test_e1_freeze.py` | 83 個案例 | `a08d30d6b0c00387350d39b026b643bf053506c1f7c5a24d24b46cbbb481e61e` |

執行方式（只在 acceptor 授權的真實凍結時；本 run 沒有執行）：`PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_lite/freeze.py --derived … --trip-manifest … --out-dir … --research-number N --plan experiments/e1_lite/ANALYSIS_PLAN.md --plan-id E1-AP-v1 --manifest-id FM-<YYYYMMDD>-<NN> --manifest-out … (--landmarks landmarks.json --landmarks-basis public12 | --no-landmarks) --data-origin real`。指令寫入 `DESIGN.md` §10 屬 G-DOC，不在本 Ticket。

## 6. Verification

### E-1 pytest（subject `16a685d`）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（commit 之後執行）：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 26%]
........................................................................ [ 28%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 36%]
........................................................................ [ 39%]
........................................................................ [ 41%]
........................................................................ [ 43%]
........................................................................ [ 45%]
........................................................................ [ 47%]
........................................................................ [ 49%]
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
........................................................................ [ 78%]
........................................................................ [ 80%]
........................................................................ [ 82%]
........................................................................ [ 84%]
........................................................................ [ 86%]
........................................................................ [ 88%]
........................................................................ [ 91%]
........................................................................ [ 93%]
........................................................................ [ 95%]
........................................................................ [ 97%]
........................................................................ [ 99%]
........                                                                 [100%]
3320 passed in 84.86s (0:01:24)
```

`--ignore=tests/test_e1_freeze.py` 的同一套件：`3237 passed`；`3237 + 83 = 3320`。`tests/test_e1_freeze.py` 單獨執行：`83 passed`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。測試後 `git status --short` 為空。

### E-2 AC 與 R-19-\* 對測試

測試檔：`tests/test_e1_freeze.py`（以下省略檔名）。E-1 中全部 PASS。共用的 `refused()` helper 對每一個拒絕案例同時證明：拋出 `FreezeRefused`、`written is False`、輸出目錄與凍結清單目錄的內容（檔名與位元組）在呼叫前後相同。

| AC | 測試 | 結果 |
| --- | --- | --- |
| (1) 合成資料（合成 GPX 經 `ingest.build_rows`）產生的三個檔案通過 E1-2 的結構檢查與全部核對；`research_pace` 各值等於表頭；`min_segments` 30、`method` `median_unweighted`，不能由參數改變 | `test_synthetic_rows_are_contract_1_pace_rows_from_build_rows`；`test_ac1_synthetic_freeze_writes_three_files_that_pass_every_e1_2_check`（`manifest_violations` 為空、`read_manifest`、`verify_manifest_file_sha256`、`verify_freeze`、`verify_landmarks_file`）；`test_ac1_research_pace_values_equal_the_pace_table_header`；`test_ac1_min_segments_and_method_are_not_parameters`（簽章沒有這類參數、傳入時 `TypeError`、CLI 的 `--min-segments`／`--method` 是錯誤）；`test_ac1_freeze_against_the_real_repository_code_and_plan`（本 repo 的 FM-6 範圍含 `freeze.py`，計畫雜湊等於 CL-E1-1 記錄的 `1465dbee…a79cf`；輸出在 `tmp_path`） | PASS |
| (2) 非 `pace` 的列、行程集合與 `pace` 項目不同、保留行程與 `pace` 項目重疊 → 寫出任何檔案之前拒絕 | `test_ac2_a_row_that_is_not_pace_is_refused_before_any_write`；`test_ac2_rows_missing_a_pace_trip_are_refused`；`test_ac2_rows_of_a_trip_the_manifest_does_not_list_as_pace_are_refused`；`test_ac2_a_holdout_trip_that_is_also_pace_is_refused`；`test_ac2_a_trip_listed_twice_is_refused`；`test_ac2_an_unusable_trip_manifest_is_refused[...]`（5）；`test_ac2_a_contract_1_violation_is_refused` | PASS |
| (3) 同一個 `research-` 編號已存在時報錯、既有位元組不變（SB2-T13）；凍結清單或公開版衍生路段表已存在時同樣報錯 | `test_ac3_an_existing_research_version_is_refused_and_unchanged[research-01.json/research-001.json]`；`test_ac3_an_existing_public_derived_table_is_refused_and_unchanged`；`test_ac3_an_existing_manifest_is_refused_and_unchanged`；`test_ac3_a_second_run_with_the_same_number_changes_nothing`；`test_ac3_the_manifest_path_may_not_be_another_output` | PASS |
| (4) `list_sha256` 由 `holdout` 項目計算、`count` 正確；凍結清單不含 `trip_id`（掃描輸出檔） | `test_ac4_holdout_list_hash_comes_from_the_trip_manifest_holdout_entries`（等於 SHA-256(`"T201,T202,T203"`)）；`test_ac4_no_holdout_entry_gives_count_zero`；`test_ac4_written_manifest_contains_no_trip_id`（每一個合成代號、`[Tt][0-9]{3}`、`.gpx`、`source_file` 都不出現） | PASS |
| (5) 不匯入、不呼叫 `read_gpx`、`read_gpx_geometry` 或任何讀 GPX 的函式（AST） | `test_ac5_the_script_neither_imports_nor_calls_a_gpx_reader`（匯入的名稱與呼叫都沒有 `read_gpx`、`read_gpx_geometry`、`parse_gpx_geometry`；沒有匯入 `ingest.gpx`、`ingest.geometry`、`ingest.__main__`、`xml`、`routing`；匯入的模組是封閉清單；沒有含 `.gpx` 的字串常數）；`test_ac5_at_run_time_only_the_listed_inputs_are_opened`（以 `io.open` 的記錄替身證明：沒有開啟 `.gpx`；讀取的只有兩個輸入、計畫檔、FM-6 的程式檔與自己寫出的三個檔；寫入的恰是三個輸出） | PASS |
| (6) `synthetic` 時凍結清單帶這個值；拒絕把 `synthetic` 的凍結清單寫進 `experiments/freeze/`（DD-E1-6） | `test_ac6_a_synthetic_manifest_carries_data_origin_synthetic`；`test_ac6_a_synthetic_manifest_is_refused_in_the_repository_freeze_directory`（本 repo 的 `experiments/freeze/`，凍結清單路徑與輸出目錄各一次；目錄的存在與內容不變——它在本 repo 不存在，測試後仍不存在）；`test_ac6_synthetic_outputs_are_refused_in_the_given_repository_freeze_directory`；`test_ac6_the_freeze_directory_rule_is_about_synthetic_only`（`real` 時不套用這條規則，停在之後的計畫位置檢查，沒有寫出任何標為 `real` 的檔案）；`test_ac6_data_origin_outside_the_enumeration_is_refused[...]`（4） | PASS |
| (7) 標準輸出不含 `trip_id`、座標、日期時間或檔案路徑 | `test_ac7_standard_output_is_trip_counts_and_sha256_only`（恰 5 行，各行 `fullmatch` 計數或 64 個十六進位；值等於重算的雜湊；標準錯誤為空）；`test_ac7_a_refusal_prints_nothing_on_standard_output_and_no_value`；`test_r19_11b_*` 的 CLI 部分 | PASS |

**R-19-1～R-19-11**

| 要求 | 測試 | 結果 |
| --- | --- | --- |
| R-19-1 計畫依規則 T；兩張表與地標檔讀回後依規則 B；不自行實作雜湊 | `test_r19_3a_the_plan_hash_is_the_same_for_lf_and_crlf_and_equals_the_lf_sha256`；`test_r19_1_table_hashes_are_rule_b_of_the_written_files`（`research-01.json` 在 Windows 由 `create_pace_table` 寫成 CRLF，雜湊等於原始位元組）；`test_r19_9_every_manifest_value_comes_from_its_source`（地標檔含 CRLF，雜湊等於原始位元組）。程式只呼叫 `fm.rule_t_file_sha256`、`fm.rule_b_file_sha256`、`fm.rule_b_sha256`、`fm.write_text_once`、`fm.write_manifest_once` | PASS |
| R-19-2 公開版衍生路段表與凍結清單 UTF-8、只用 LF、不存在才建立；`research-NN` 由 `create_pace_table` 寫出 | `test_r19_3b_manifest_and_public_derived_table_have_no_cr`；`test_r19_2_the_research_table_is_written_by_create_pace_table`（替身記錄呼叫：`kind="research"`、`min_segments=30`、`number=7`）；AC(3) 的測試 | PASS |
| R-19-3 (a) LF／CRLF 的同一份合成計畫，`analysis_plans.e1.sha256` 相同且等於 LF 內容的 SHA-256；(b) 寫出的凍結清單與公開版衍生路段表不含 CR；(c) 凍結清單以 CRLF 重新存放的副本自我核對仍通過，不改寫輸出檔 | `test_r19_3a_*`；`test_r19_3b_*`；`test_r19_3c_self_check_passes_on_a_crlf_copy_of_the_manifest` | PASS |
| R-19-4 公開版衍生路段表 `{"derived_segments": rows}`、`rows` 是 `to_public` 的輸出、`allow_nan=False`、`n_rows` 等於列數 | `test_r19_4_public_table_is_one_key_of_to_public_rows` | PASS |
| R-19-5 輸入不是恰一個鍵 `derived_segments`、值不是物件陣列、有重複鍵或 `NaN` → 寫出任何檔案之前拒絕 | `test_r19_5_r19_7_private_table_of_another_shape_writes_nothing[...]`（6：多一個鍵、沒有 `derived_segments`、值是物件、值是數字陣列、頂層是陣列、重複鍵）；`test_r19_8_*` 的 `NaN` | PASS |
| R-19-6（R-19-10 修訂後）兩張表寫在同一個輸出目錄；名稱通過 E1-2 的結構檢查 | AC(1) 的測試（`verify_freeze` 以同一個目錄解析兩者）；寫入前的 `manifest_violations` 檢查（`test_identifiers_outside_their_format_write_nothing`） | PASS |
| R-19-7 多一個頂層鍵或少了 `derived_segments` 時沒有寫出任何檔案 | `test_r19_5_r19_7_*` | PASS |
| R-19-8 非有限數值（含 `1e999`）以 E1-2 的嚴格解析函式拒絕，沒有寫出任何檔案 | `test_r19_8_non_finite_number_in_the_private_table_writes_nothing[NaN/Infinity/1e999/-1e999]`（例外訊息不含該字面）；`test_r19_8_non_finite_number_or_duplicate_key_in_the_trip_manifest_writes_nothing` | PASS |
| R-19-9 每個字串值只取自宣告的來源；來源不成立時寫出任何檔案之前拒絕 | `test_r19_9_every_manifest_value_comes_from_its_source`；`test_r19_9_no_landmark_file_is_null`；`test_r19_9_a_landmark_file_needs_a_valid_list_basis[...]`（3）；`test_r19_9_a_list_basis_without_a_landmark_file_is_refused`；`test_r19_9_a_versioned_plan_path_follows_its_plan_id`；`test_api_requires_an_explicit_landmark_choice`；`test_cli_requires_an_explicit_landmark_choice` | PASS |
| R-19-10 檔名依 FG-2～FG-4；`freeze.py` 符合 FG-8 | `test_r19_9_every_manifest_value_comes_from_its_source`（`research-01.json`、`derived-public-01.json`、`landmarks.json`）；`test_ac1_freeze_against_the_real_repository_code_and_plan`（`experiments/e1_lite/freeze.py` 在 `code.files` 中且清單通過 E1-2） | PASS |
| R-19-11 (a) 每個值等於來源；(b) 地標檔名不是 `landmarks.json`、計畫檔不在 FG-7 路徑、`ingest_version` 與 `IngestParams()` 不同 → 沒有寫出，輸出與例外訊息不含該檔名或該值；(c) AC(4) 的掃描 | (a) `test_r19_9_every_manifest_value_comes_from_its_source`；(b) `test_r19_11b_a_landmark_file_with_another_name_writes_nothing`、`test_r19_11b_a_plan_outside_the_fg7_path_writes_nothing`、`test_r19_11b_rows_with_another_ingest_version_write_nothing`（三者都另以 CLI 證明標準輸出為空、標準錯誤不含檔名或值）、`test_r19_11b_rows_with_two_ingest_versions_write_nothing`（契約 1 先擋下）；(c) `test_ac4_written_manifest_contains_no_trip_id` | PASS |

其他：`test_identifiers_outside_their_format_write_nothing[...]`（4：`manifest_id`、`plan_id` 不合格時寫入前拒絕、訊息不含該值）、`test_research_number_must_be_a_non_negative_integer[...]`（4）、`test_missing_output_directories_are_never_created`、`test_a_naive_time_is_refused`、`test_rows_that_cannot_build_a_pace_table_write_nothing`、`test_a_contract_3_violation_of_the_in_memory_table_writes_nothing`、`test_a_written_pace_table_that_differs_from_the_checked_one_is_reported`、`test_self_check_failure_is_reported_as_after_writing`、`test_self_check_uses_the_e1_2_functions`（依序呼叫 `verify_manifest_file_sha256`、`verify_freeze`、`verify_landmarks_file`）、`test_h2_only_the_three_output_files_are_created`。全部 PASS。

### E-3 合成資料

- **合成 GPX**：`_track(n)` 以每秒一點產生約 24 km 的鋸齒軌跡，起點 0°N、0°E，全部點在 0.5° 以內（`test_synthetic_rows_are_contract_1_pace_rows_from_build_rows` 證明）；航向每步左右交替擺動，擺幅每公里依固定清單改變（使曲率不同），速度依行程編號為 14～20 m/s，10 km 處停 20＋n 秒；時間是 2000 年的佔位值（UTC）。`_gpx_text` 寫成 GPX 1.1，存到 pytest 的 `tmp_path_factory` 目錄，由**測試**以 `ingest.read_gpx` 讀入、`ingest.build_rows`（預設 `IngestParams()`）產生 9 趟配速行程的私有版列。被測的 `freeze.py` 不讀這些 GPX。
- **代號**：`T101`～`T109`（配速）、`T201`～`T203`（保留）、`T301`（排除）是虛構的；保留清單雜湊只用 `T201`～`T203`，沒有嘗試產生與真實保留清單雜湊相符的代號。
- **其他**：合成的 repository 只含 FM-6 範圍的短字串與合成計畫；地標檔是不含任何座標的短位元組；為證明拒絕而虛構的名稱（`home-T101-landmarks.json`、`plan-T101.md`、`ingest-x9-9`）不是位置資訊。diff 中沒有真實軌跡、住家附近的座標、真實行程代號的對應或真實騎乘時間，也沒有公開地標的座標。所有輸出只寫到 `tmp_path`。
- 測試中以合成資料得到的任何數字（配速、餘裕係數、雜湊）都不是 E1 Lite 的結果。

### E-4 沒有網路請求

`tests/test_e1_freeze.py` 有 autouse fixture `no_network`，把 `socket.socket` 與 `socket.create_connection` 換成一律拋出 `AssertionError` 的替身；83 個案例全部在它之下通過。`freeze.py` 不匯入任何網路模組或 `routing`（`test_ac5_the_script_neither_imports_nor_calls_a_gpx_reader` 的封閉匯入清單）。

### E-5 修改的既有測試

沒有修改任何既有測試或既有模組。`tests/test_integration_b1.py`、`tests/test_integration_r1.py`、`tests/test_freeze_manifest.py`（其中 `code_fingerprint(REPO_ROOT)` 的測試現在也涵蓋新增的 `freeze.py`）等既有測試在 E-1 中照常通過。

### E-6 高風險類別 H-2、H-3 的 self-verification（高風險 record §5 的清單）

這是 Executor 的 self-verification，不是 independent audit。

**H-2（決定衍生輸出寫到哪裡）**
- `git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。Commit 只含 2 個新檔。`experiments/` 下沒有 `freeze/` 目錄（`ls experiments`：`cr01_checks`、`e1_lite`、`llm_smoke_test`、`m1b_spike`）。
- 輸出位置由呼叫者明確提供，目錄必須已存在、腳本不建立任何目錄（`test_missing_output_directories_are_never_created`）；合成的凍結不得進 `experiments/freeze/`（AC(6) 的三個測試）；一次執行只建立三個檔案（`test_h2_only_the_three_output_files_are_created`、`test_ac5_at_run_time_only_the_listed_inputs_are_opened`）。
- 凍結清單的內容：每個字串值依 R-19-9 取自宣告的來源，並在寫入前與寫入時（`write_manifest_once`）經 E1-2 的結構檢查（封閉鍵集合、FG-1～FG-9、有界的形狀掃描）。依 CL-E1-7 §3.2，這項檢查保證每個值只能被讀成欄位宣告的量，**不保證、也沒有宣稱能辨識語法內的值是否由位置導出**；那由來源（本腳本的取值）與 G-11 的 acceptor 授權承擔。凍結清單不含 `trip_id`（AC(4)）。
- 標準輸出只有計數與 SHA-256；拒絕訊息只寫規則（AC(7)、R-19-11(b)）；契約驗證的訊息（含 `trip_id`）只計數、不輸出。
- 公開版衍生路段表不含 `start_time`（`to_public`；`test_r19_4_*`）。它與研究用配速表含 `trip_id`，依契約預設不進版控（A-6，acceptor）；本腳本不決定它們是否進版控。
- 腳本不開啟 GPX、不連網；只讀呼叫者指定的兩個 JSON 輸入、計畫檔、FM-6 範圍的程式、地標檔與自己寫出的檔案。送往第三方的內容：無。

**H-3（凍結清單、`research-` 版本不覆寫、保留行程不進配速表）**
- 結果與狀態陳述都對應實際執行的 evidence（E-1、E-2、下方突變表）。沒有執行 E1 Lite、技術檢查或 `experiments/` 的既有腳本，沒有以命令列對真實路徑執行 `freeze.py`，沒有產生真實凍結清單；G-4～G-11 仍是 BLOCKED（acceptor）。
- 不覆寫：AC(3) 的測試；寫入都是「不存在才建立」。
- 保留行程不進配速表：列必須全部是 `pace`、行程集合等於行程對照表的 `pace` 項目、同一趟不能同時是 `pace` 與 `holdout`（AC(2)）；`create_pace_table` 的 `trip_ids` 只有 `pace` 項目。凍結前沒有開啟保留行程的程式路徑：腳本不開啟任何 GPX（AC(5)）。
- fail closed：所有可預期的不符都在第一次寫入之前停止（`refused()` helper 證明沒有任何檔案被建立或改變）；寫入之後的失敗以 `written=True` 明確回報，不回退、不改寫。
- 用語（E-7）：`freeze.py` 與測試以 `grep -i` 搜尋 `P90|percentile|coverage|Google|validated|accurate`：0 筆；測試檔首寫明「Any number seen here is not an E1 Lite result」，模組說明寫明合成資料的數字不是 E1 Lite 的結果。
- **突變檢查**（session scratchpad 的 `mutate_freeze.py`：每次替換 `freeze.py` 中一段確切文字、跑 `tests/test_e1_freeze.py`、在 `finally` 寫回原始位元組；結束後 SHA-256 仍是 `c05dcf3b…5140`）：

| 突變 | 結果 |
| --- | --- |
| 不檢查非 `pace` 的列 | 抓到 |
| 不檢查行程集合 | 抓到 |
| 不檢查 `pace`／`holdout` 重疊 | 抓到 |
| 不檢查重複的行程 | 抓到 |
| 不檢查 `ingest_version` | 抓到 |
| 不掃描同編號的 `research-` 檔 | 抓到 |
| 不檢查輸出檔已存在 | 抓到 |
| 不檢查凍結清單已存在 | 抓到 |
| 凍結清單路徑可以等於另一個輸出 | 抓到 |
| 拿掉合成凍結的位置規則 | 抓到 |
| 位置規則忽略輸出目錄 | 抓到 |
| 位置規則忽略腳本所在的 repository | 抓到 |
| 不檢查計畫檔的位置 | 抓到 |
| 計畫改用規則 B | 抓到 |
| 研究用配速表改用規則 T | 抓到 |
| 不檢查地標檔名 | 抓到 |
| 不檢查 `list_basis` | 抓到 |
| 地標檔改用規則 T | 抓到 |
| 沒有地標檔時接受 `list_basis` | 抓到 |
| `min_segments` 改為 1 | 抓到 |
| 略過自我核對 | 抓到 |
| 保留清單雜湊改用配速行程 | 抓到 |
| 保留趟數改用配速趟數 | 抓到 |
| 寫入前的配速表錯誤不包成 `FreezeRefused` | 抓到 |
| 忽略記憶體中配速表的契約 3 違反 | 第一次**漏網**；補 `test_a_contract_3_violation_of_the_in_memory_table_writes_nothing` 後抓到 |
| 嚴格解析改成 `json.loads` | 抓到 |
| 不檢查 `data_origin` | 抓到 |
| 標準輸出多印一個路徑 | 抓到 |
| 拒絕訊息印到標準輸出 | 抓到 |
| 不做寫入前的凍結清單格式檢查 | 抓到 |
| 忽略契約 1 的違反 | 抓到 |
| 不檢查輸入的外形 | 抓到 |
| 接受沒有時區的時間 | 抓到 |
| 接受負的編號 | 抓到 |
| 不比較寫出的表頭與檢查過的表頭 | 第一次**漏網**；補 `test_a_written_pace_table_that_differs_from_the_checked_one_is_reported` 後抓到 |
| `created_at` 改用牆鐘 | 抓到 |

最終 36 種全部抓到。

- **需要私有資料才能核對的項目**：以真實的私有版衍生路段表與行程對照表執行本腳本、產生的研究用配速表與凍結清單通過核對、保留清單雜湊等於 `17c33336…8c02` — **NOT VERIFIED**（required authority = acceptor，RB-7；SPEC-E1 第 5 節 G-4、G-8～G-11）。

### 其他核對

- `git status --short`（commit `16a685d` 之後、跑完全部測試之後）：空。`experiments/e1_lite/__pycache__` 由 `.gitignore` 的 `__pycache__/` 排除；它不是 `.py`，不在 FM-6 範圍。
- `core.autocrlf` 是 `true`，git 提示兩個新檔之後 checkout 時會換成 CRLF；`freeze.py` 在 FM-6 範圍內，指紋依規則 T 不受影響。

## 7. Concerns

| # | 內容 | 建議的 owner／authority | 是否阻擋 |
| --- | --- | --- | --- |
| C-19-1 | **Q-DA-19-1：凍結清單 `manifest_id` 與 `analysis_plans.e1.plan_id` 的取值來源。** E1-3 的輸入清單（範圍欄）沒有這兩項；SPEC-E1 與 R-19-9（CL-E1-7 L3「每個值只取自它宣告的來源」）沒有寫它們的來源。合理的讀法不只一種，後果不同：**`manifest_id`**——(a) 呼叫者明確提供，與輸出檔名無關；(b) 由凍結清單輸出檔名的 stem 取得（FM-1 的 `experiments/freeze/<manifest_id>.json`；但 R-19-9 寫「E1-3 不把呼叫者提供的……檔名……放進任何欄位」）；(c) 呼叫者提供，並要求輸出檔名等於 `<manifest_id>.json`（一律，或只在 `experiments/freeze/` 內）；另外 `YYYYMMDD` 是否須等於 `created_at` 的日期。**`plan_id`**——(a) 呼叫者明確提供；(b) 取自計畫檔自己宣告的 `plan_id`（E1-1 要求檔首寫明 `plan_id: E1-AP-v1`，但計畫檔沒有可機械解析的格式契約）；(c) 呼叫者提供並核對計畫檔的宣告。FG-7 允許任何 `plan_id` 搭配 `ANALYSIS_PLAN.md`，所以在 (a) 之下，清單所記的 `plan_id` 是否就是被雜湊的那份計畫，只由呼叫者承擔（H-3：凍結清單的 identity）。**暫時的做法**（D-19-8）：(a)／(a)，只經 E1-2 的格式檢查。裁決若是其他讀法，修改限於 `freeze()` 的 `manifest_id`／`plan_id` 參數、CLI 的兩個選項與一個寫入前的檢查，以及對應的測試 | **Design Authority**（契約語義：值的來源，CL-E1-7 L3） | **是**（本 Ticket 的這一部分；其餘 AC 與 R-19-\* 已完成） |
| C-19-2 | D-19-5：合成凍結的位置規則同時套用到輸出目錄，比 DD-E1-6 的字面（只寫凍結清單）嚴格 | Design Authority（知悉或確認） | 否 |
| C-19-3 | 行程對照表中的 `role_status: provisional`（`ingest` 對它印出「Confirm roles before building a pace table」）本腳本不讀也不檢查：DD-E1-5 只讀角色與代號，角色是否已確認屬 G-4 的核對 | Design Authority（知悉）；acceptor（G-4） | 否 |
| C-19-4 | 真實資料的執行與核對（G-4、G-8～G-11）NOT VERIFIED；正式凍結 BLOCKED | acceptor（RB-7、OC-1 §4.2） | 否（不屬本 Ticket） |
| C-19-5 | 命令列執行需要 `PYTHONPATH=src`（與 `python -m moto_copilot.*` 相同的前提）；指令尚未寫入 `DESIGN.md` §10 | G-DOC（不屬本 Ticket） | 否 |

## 8. Audit status

- **Required**：Formal lane，每張 Ticket 的 independent audit 必須執行（Bindings 第 5 節；治理 §4.1）；E1-3 標示 H-2、H-3，R1 record 須依高風險 record §5 寫明對兩類的核對。
- **進度**：尚未進行。C-19-1 由 Design Authority 裁決之後，由 Orchestrator 決定何時派 R1；受審 subject 的實作 commit 目前是 `16a685d`（本 worklog 的 commit 是 record-only path）。
- 本 worklog 第 6 節是 self-verification，不是 audit。

## 9. Remaining work

- **Q-DA-19-1（C-19-1）**：Design Authority 裁決；Orchestrator route。裁決之後，Executor 依裁決調整 `manifest_id`／`plan_id` 的來源與測試（若裁決與 D-19-8 相同，則不需要修改），並在本 worklog 追加一節。
- Independent audit（R1）與之後的流程：Orchestrator。
- C-19-2、C-19-3：Design Authority 知悉（不阻擋）。
- 不屬本 Ticket：真實資料的凍結（acceptor，BLOCKED）；地標檔的產生（G-10）；`DESIGN.md` §10 的指令（G-DOC）。

## 10. DA 裁決後的 rework：R-19-12～R-19-16（2026-11-19）

本節是追加；第 1～9 節的既有文字保留，與本節衝突時以本節為準。

### 10.1 輸入與契約引用

- Orchestrator 以同一 Executor 續派（R1 之前），rework BASE `2cbd0a4`（branch `oc1-run3-e1-rte`）。
- 裁決：`docs/governance/records/decisions/decision-20261119-issue19-qda.md`（以 `sha256sum` 重算為 `52cb40cb7fc2adf0fd9a3f301befc61e4a6ea5838b8efb4f7c311d2dfbb546da`，等於派工內容所述的 `52cb40cb…46da`），以及 `derivation-spec-e1.md` 第 13 節的 CL-E1-11、CL-E1-12、CL-E1-13。全文讀過。
- 可修改的檔案只有 `experiments/e1_lite/freeze.py`、`tests/test_e1_freeze.py` 與本 worklog（該 record 第 3 節）；沒有修改其他檔案。

### 10.2 Binding

- 同一 agent：agentId `a285159dc8ceae1f5`（`gov-executor`）。Executor 自行觀測（`06ba008` 之後、寫本節之前）：(`claude-opus-5-5`, `high`) 153 則，集合只有一個元素。這是自我觀測，不是派工者的核對。
- 沒有使用 bounded assignment，沒有派工任何 subagent。

### 10.3 先前紀錄的處置（R-19-16）

| 項目 | 處置 |
| --- | --- |
| D-19-8（`manifest_id`、`plan_id` 只由呼叫者提供、只經格式檢查） | **由 CL-E1-11、CL-E1-12 取代。** 兩者仍由呼叫者明確提供，但必須與所指的對象一致：凍結清單檔名恰為 `<manifest_id>.json`；`manifest_id` 的日期等於 `created_at`（`+08:00`）的日期；`plan_id` 等於被雜湊計畫檔中唯一的 `plan_id: E1-AP-v<N>` 宣告 |
| D-19-5（合成凍結時輸出目錄也受 `experiments/freeze/` 限制） | 依據加入 **CL-E1-13**：DD-E1-6 適用於同一次凍結寫出的整組檔案。D-19-5 中「若 DA 認為只應限制凍結清單……」不適用；行為不變 |
| C-19-1（Q-DA-19-1） | **已裁決**（CL-E1-11、CL-E1-12；本節 10.4） |
| C-19-2 | **已確認（CL-E1-13）** |
| C-19-3 | **DA 知悉**（decision record 第 4.2 節）。腳本不檢查 `role_status`，也不核對角色已確認或保留清單雜湊等於真實值；這屬 G-4（acceptor）。模組說明已寫明這一點（10.4） |
| 第 5 節的執行方式 | `--manifest-out` 必須是 `<目錄>/<manifest_id>.json`，例如 `--manifest-id FM-<YYYYMMDD>-<NN> --manifest-out <目錄>/FM-<YYYYMMDD>-<NN>.json`，其中 `<YYYYMMDD>` 是執行當天（`+08:00`）的日期。其他不變；仍只在 acceptor 授權的真實凍結時執行，本 run 沒有執行 |

### 10.4 實作（commit `06ba008`）

| 要求 | 實作 |
| --- | --- |
| R-19-12 | 寫入前的凍結清單格式檢查（`manifest_violations`）通過之後，`manifest_path.name != f"{manifest_id}.json"` 即以 `manifest_name` 拒絕（逐字元、區分大小寫；所有位置、兩種 `data_origin`）。`manifest_id` 不合 FG-9 時照舊先以 `manifest_format` 拒絕。介面保留 `manifest_path`／`--manifest-out`；`manifest_id` 不由檔名推得 |
| R-19-13 | `manifest_id[3:11]` 不等於寫進清單的 `created_at` 前 10 字元去掉 `-` 時以 `manifest_date` 拒絕。`created_at` 取自同一個 `moment`（呼叫者的 `now`，或模組函式 `_now()` 讀一次時鐘），換算到 `+08:00`；比較不再讀時鐘 |
| R-19-14 | `_plan_record`：FG-7 的路徑檢查照舊先做；之後 `plan_path.read_bytes()` 只讀一次，同一份位元組先以 `_declared_plan_id`（CL-E1-12 第 2 項：CR LF→LF 一次、嚴格 UTF-8、`plan_id:` 恰一次、緊接一個空白與 `E1-AP-v[1-9][0-9]*`、之後是文字結尾或不是 ASCII 字母／數字／`_`／`-` 的字元）判定宣告，不等於呼叫者的 `plan_id` 即以 `plan_declaration` 拒絕；雜湊以 E1-2 的 `fm.rule_t_sha256(data)` 計算 |
| R-19-16 | 模組說明（檔首）寫明兩項一致性檢查；並寫明腳本**不**核對行程角色已確認，也**不**核對保留清單雜湊等於真實清單的值（屬 G-4，acceptor）。CLI 的 `--manifest-out` 說明改為「named exactly <manifest_id>.json」 |

三項檢查都在第一次寫入之前；拒絕訊息只寫規則，不重複 `manifest_id`、`plan_id`、檔名或路徑。

**一項讀法（D-19-15）。** CL-E1-12 第 2 項把「位於其他字中的 `plan_id:`」計入出現次數。R-19-15 (c) 的「`plan_id:` 出現在其他字中（`old_plan_id: E1-AP-v1`）」以「計畫同時有正常的宣告與 `old_plan_id: E1-AP-v1`」測試（出現兩次→拒絕）。依規則的字面，若全文**只有** `old_plan_id: E1-AP-v1` 這一次出現，它恰好一次、後面接著合格的宣告，會被接受；本實作照規則字面，沒有另加「前一個字元不得是字的一部分」的條件（規則寫明「不是 Executor 的選擇」）。見 10.8 C-19-6。

| Artifact | SHA-256（工作目錄，LF） |
| --- | --- |
| `experiments/e1_lite/freeze.py` | `da527255136ec3a3a0c8e3770a7e39a5e3eff038145ed63bac3377d5a400c67c` |
| `tests/test_e1_freeze.py`（113 個案例） | `d6b8f741bf4589c7aa56f01e894cecc4f28cd2996cf32ada8aee3b39e25f7d26` |

### 10.5 R-19-12～R-19-15 對測試（E-2 的追加）

測試檔 `tests/test_e1_freeze.py`。新增 autouse fixture `fixed_clock`，把 `freeze._now` 換成固定的 `NOW`（2026-11-19 09:00 `+08:00`），使 CLI 測試的日期不依執行當天而變。下列全部在 10.6 的 E-1 中 PASS。

| 要求 | 測試 | 結果 |
| --- | --- | --- |
| R-19-12 檔名恰為 `<manifest_id>.json`；R-19-15 (a) | `test_r19_12_the_manifest_file_name_must_be_exactly_manifest_id_json[...]`（5：`FM-20261119-02.json`、`fm-20261119-01.json`、`FM-20261119-01.json.json`、`x-FM-20261119-01.json`、沒有 `.json`；每一個都證明沒有寫出任何檔案、例外訊息不含該名稱或 `manifest_id`、CLI 的標準輸出為空且標準錯誤不含兩者）；`test_r19_12_the_rule_holds_for_data_origin_real_too`（在寫出任何檔案之前停止，沒有產生任何標為 `real` 的檔案） | PASS |
| R-19-13 日期等於 `created_at`（`+08:00`）；R-19-15 (b) | `test_r19_13_a_manifest_id_date_other_than_created_at_is_refused`（API 與 CLI）；`test_r19_13_the_date_is_taken_in_plus_0800`（`2026-11-18T17:30:00+00:00`：`FM-20261119-01` 被接受、`created_at` 是 `2026-11-19T01:30:00+08:00`；`FM-20261118-01` 被拒絕）；`test_r19_13_the_clock_is_read_once`（`now=None` 時 `_now` 只被呼叫一次） | PASS |
| R-19-14 宣告；R-19-15 (c) 拒絕的情形 | `test_r19_14_a_plan_without_exactly_one_matching_declaration_writes_nothing[...]`（12：沒有宣告、兩個同值、兩個不同值、`old_plan_id:` 另加正常宣告、冒號後沒有空白、兩個空白、`E1-AP-v12`、`E1-AP-v1x`、`E1-AP-v1-`、`E1-AP-v1_`、`E1-AP-v0`、小寫；訊息不含 `plan_id` 的值或計畫檔名）；`test_r19_14_a_plan_that_is_not_utf8_writes_nothing`；`test_r19_14_the_declaration_must_equal_the_given_plan_id`（`ANALYSIS_PLAN.md` 宣告 v1 而 `plan_id = E1-AP-v2`；`ANALYSIS_PLAN_v2.md` 宣告 v1 而 `plan_id = E1-AP-v2`，即 decision record F-4 的情形） | PASS |
| R-19-14；R-19-15 (c) 合格的情形 | `test_r19_14_lf_and_crlf_plans_are_both_accepted`（`sha256` 等於 LF 內容的 SHA-256，R-19-3(a)）；`test_r19_14_a_declaration_followed_by_end_or_another_character_is_accepted[...]`（4：文字結尾、反引號、句點、空白）；`test_r19_14_the_real_e1_ap_v1_declares_itself`；`test_ac1_freeze_against_the_real_repository_code_and_plan`（本 repo 的 `E1-AP-v1` 照舊被接受） | PASS |
| R-19-14 雜湊與宣告用同一次讀取 | `test_r19_14_the_plan_is_read_once_for_hash_and_declaration`（以 `io.open` 的記錄替身：自我核對之前計畫檔只被開啟一次；之後 E1-2 的 `verify_freeze` 再開啟一次，共兩次） | PASS |
| R-19-15 (d) 值 | `test_r19_9_every_manifest_value_comes_from_its_source` 另斷言：`manifest_id` 等於呼叫者的值，也等於輸出檔名的 stem；它的日期等於 `created_at` 的日期；`plan_id` 等於計畫檔的宣告 | PASS |
| R-19-15 (e) 突變 | 10.7 | 見 10.7 |

### 10.6 E-1 pytest（subject `06ba008`）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（commit 之後執行）：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 12%]
........................................................................ [ 15%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 36%]
........................................................................ [ 38%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 45%]
........................................................................ [ 47%]
........................................................................ [ 49%]
........................................................................ [ 51%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 70%]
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
......................................                                   [100%]
3350 passed in 91.53s (0:01:31)
```

`3320`（第 6 節）＋ `30`（本次新增的案例）＝ `3350`。`tests/test_e1_freeze.py` 單獨執行：`113 passed`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。`experiments/` 下沒有 `freeze/`。測試後 `git status --short` 為空。`freeze.py` 與測試以 `grep -i` 搜尋 `P90|percentile|coverage|Google|validated|accurate`：0 筆（E-7）。

### 10.7 突變檢查（R-19-15 (e)；E-6 的 self-verification）

方式同第 6 節（session scratchpad 的 `mutate_freeze.py`，每次替換一段確切文字、跑 `tests/test_e1_freeze.py`、在 `finally` 寫回原始位元組；結束後 `freeze.py` 的 SHA-256 仍是 `da527255…c67c`）。第 6 節的 36 種照舊執行（其中兩種的替換文字依新程式更新：「計畫改用規則 B」現在替換 `fm.rule_t_sha256(data)`；「`created_at` 改用牆鐘」現在是「有 `now` 仍讀時鐘」），另加 10 種，共 46 種：

| 突變（新增或結果改變者） | 結果 |
| --- | --- |
| 不檢查凍結清單檔名（R-19-12） | 抓到 |
| 檔名比較不分大小寫 | 抓到 |
| 不檢查 `manifest_id` 的日期（R-19-13） | 抓到 |
| 日期改與第二次讀取的時鐘比較 | 抓到 |
| 不比較宣告與 `plan_id`（R-19-14） | 抓到 |
| 宣告改成「至少一個」 | 抓到 |
| 不檢查 `<N>` 之後的字元 | 抓到 |
| `<N>` 之後允許 `-` | 抓到 |
| 以寬鬆方式解碼（`errors="replace"`） | 抓到 |
| 不做 CR LF→LF 正規化 | **漏網，等價突變**：CL-E1-12 的規則下，`<N>` 之後的 `\r` 與 `\n` 一樣是合格的字元，`plan_id:` 的出現次數與嚴格 UTF-8 也不受 CR 影響，所以有沒有正規化，對任何輸入的判定都相同。程式照規則保留正規化 |
| 凍結清單路徑可以等於另一個輸出（第 6 節原本抓到） | **漏網，等價突變**：依 R-19-12，凍結清單的檔名必須是 `FM-<YYYYMMDD>-<NN>.json`，不可能等於 `research-NN.json` 或 `derived-public-NN.json`；拿掉 D-19-6 的同路徑檢查後，同一個輸入改由 `manifest_name` 在寫出任何檔案之前拒絕。依 R-19-15 (f)，`test_ac3_the_manifest_path_may_not_be_another_output` 接受兩個 reason，同路徑檢查保留作為第二道防線 |

其餘 35 種照舊抓到。46 種中 44 種抓到，2 種是上表說明的等價突變。

### 10.8 既有測試的調整（E-5；R-19-15 (f)）

| 測試 | 調整 | 理由 |
| --- | --- | --- |
| `test_ac3_a_second_run_with_the_same_number_changes_nothing` | 第二次執行另傳 `manifest_id="FM-20261119-02"`，與新的檔名一致 | 使它仍到達 `already_exists`（同編號的 `research-` 版本），斷言（reason 與「輸出不變」）不變 |
| `test_ac3_the_manifest_path_may_not_be_another_output` | reason 接受 `already_exists` 或 `manifest_name` | 這個路徑依 R-19-12 也違反檔名規則；仍斷言拒絕、`written is False`、沒有任何檔案被建立或改變（`refused()`） |
| `test_r19_9_a_versioned_plan_path_follows_its_plan_id` | `ANALYSIS_PLAN_v2.md` 的內容改為宣告 `E1-AP-v2` | CL-E1-12；`plan_id` 與 `path` 的斷言不變 |
| `test_identifiers_outside_their_format_write_nothing` | 容許的 reason 加入 `plan_declaration` | `plan_id = E1-AP-v0` 或 `plan-T101` 現在先被宣告的比較擋下；仍斷言拒絕、沒有寫出、訊息不含該值 |
| 模組層級 | 新增 autouse fixture `fixed_clock` | CLI 測試原本依賴執行當天就是 2026-11-19；R-19-13 之後必須固定時鐘。API 測試本來就傳入 `now`，不受影響 |

沒有修改其他既有測試或任何既有模組。

### 10.9 H-2／H-3 self-verification 的追加

- **H-3**：凍結清單的 identity 三項一致（檔名、日期、計畫宣告）都在寫入前檢查並 fail closed（10.5）。模組說明不宣稱核對了角色已確認或保留清單雜湊等於真實值。真實資料的執行仍 **NOT VERIFIED／BLOCKED**（acceptor，RB-7；G-4、G-8～G-11）。
- **H-2**：凍結清單的檔名由 `manifest_id` 約束，呼叫者無法以檔名帶入其他內容；拒絕訊息不重複檔名、`manifest_id` 或 `plan_id`。其餘同第 6 節 E-6。

### 10.10 Concerns 與剩餘工作

| # | 內容 | 建議的 owner／authority | 是否阻擋 |
| --- | --- | --- | --- |
| C-19-1 | **已裁決**（CL-E1-11、CL-E1-12）；已實作 | — | 否 |
| C-19-2 | **已確認（CL-E1-13）** | — | 否 |
| C-19-3 | **DA 知悉**（decision record 第 4.2 節） | — | 否 |
| C-19-4、C-19-5 | 不變 | acceptor；G-DOC | 否 |
| C-19-6 | D-19-15：依 CL-E1-12 第 2 項的字面，全文只有一次 `old_plan_id: E1-AP-v1` 的計畫會被接受（它的 `plan_id:` 恰好一次、後面是合格的宣告）。R-19-15 (c) 的對應案例以「另有正常宣告」（出現兩次）測試。若 DA 的意思是位於其他字中的出現本身就不算宣告，需要在規則中寫明前一個字元的條件；目前的實作與測試都依字面 | Design Authority（知悉或確認） | 否 |

剩餘工作：R1（Orchestrator 派工；pack 加入 `decision-20261119-issue19-qda.md`）。本 Ticket 沒有 Executor 的其他剩餘工作。

## 11. C-19-6 的裁決後的修改：R-19-17～R-19-19（2026-11-19）

本節是追加；第 1～10 節的既有文字保留，與本節衝突時以本節為準。

### 11.1 輸入、契約引用與 binding

- Orchestrator 以同一 Executor 續派（R1 之前），BASE `eb6ac04`。
- 裁決：`docs/governance/records/decisions/decision-20261119-issue19-c196.md`（以 `sha256sum` 重算為 `fbd29a9b609bb73268610ebc4ccd35b8ffb9e34acaaa262b081489bba56d8769`，等於派工內容所述的 `fbd29a9b…8769`），以及 `derivation-spec-e1.md` 第 13 節的 CL-E1-14。全文讀過。
- 只修改 `experiments/e1_lite/freeze.py`、`tests/test_e1_freeze.py` 與本 worklog。
- Binding：同一 agent `a285159dc8ceae1f5`（`gov-executor`）。Executor 自行觀測（`2d6aa2e` 之後、寫本節之前）：(`claude-opus-5-5`, `high`) 185 則，集合只有一個元素。這是自我觀測，不是派工者的核對。沒有使用 bounded assignment，沒有派工任何 subagent。

### 11.2 先前紀錄的處置（R-19-19）

| 項目 | 處置 |
| --- | --- |
| D-19-15（依 CL-E1-12 的字面，唯一一次的 `old_plan_id:` 會被當成宣告） | **由 CL-E1-14 取代**：唯一的 `plan_id:` 只有在文字開頭，或前一個字元不是 ASCII 字母、數字、`_`、`-` 時才算宣告；出現次數的計法不變 |
| C-19-6 | **已裁決（CL-E1-14）**；已實作 |

### 11.3 實作（commit `2d6aa2e`）

- **R-19-17**：`_declared_plan_id` 在「`plan_id:` 恰好一次」之後，另檢查這一次出現的位置：位置大於 0 而且前一個字元在 `_WORD_CHARACTERS`（ASCII 大小寫字母、數字、`_`、`-`，與 `<N>` 之後的條件同一個集合）中時，回傳 None（沒有宣告），`_plan_record` 因此以 `plan_declaration` 在寫出任何檔案之前拒絕，訊息不含 `plan_id` 的值或計畫檔名（訊息與 10.4 相同）。出現次數照舊以全文計，包括位於其他字中的出現。
- **R-19-19**：模組說明（檔首）與 `_declared_plan_id` 的 docstring 寫明前一個字元的條件（並以 `old_plan_id:`、`x-plan_id:`、`1plan_id:` 舉例）；檔首的 clarification 範圍改為 CL-E1-11～CL-E1-14。
- `E1-AP-v1` 的宣告前一個字元是反引號，照舊被接受。

| Artifact | SHA-256（工作目錄，LF） |
| --- | --- |
| `experiments/e1_lite/freeze.py` | `4ab6bc392267299d3c017d814b6fb5155dc5df3b6614207b02da1476b0cdc40d` |
| `tests/test_e1_freeze.py`（125 個案例） | `e80568d15c36d3dc55227aaa310e05390d712dfba39e450aab469eb93542e4fe` |

### 11.4 R-19-17、R-19-18 對測試（E-2 的追加）

全部在 11.5 的 E-1 中 PASS。

| 要求 | 測試 | 結果 |
| --- | --- | --- |
| R-19-17／R-19-18 拒絕：唯一一次的 `plan_id:` 位於其他字中，後面是合格的值 | `test_r19_17_a_sole_plan_id_inside_another_word_is_not_a_declaration[...]`（6：`old_plan_id:`、`x-plan_id:`、`1plan_id:`、`myplan_id:`、`A_plan_id:`、`Aplan_id:`；每一個先斷言全文恰有一次 `plan_id:`，再證明拒絕、沒有寫出任何檔案、訊息不含 `E1-AP-v1` 或計畫檔名） | PASS |
| R-19-18 接受：文字開頭、換行之後、CRLF 換行之後、空白之後、反引號之後、括號之後 | `test_r19_18_a_declaration_at_the_start_or_after_a_non_word_character_is_accepted[...]`（6；`plan_id` 等於 `E1-AP-v1`，`sha256` 等於規則 T 正規化後內容的 SHA-256）；另有 10.5 的 `test_r19_14_a_declaration_followed_by_end_or_another_character_is_accepted`（4 個在文字開頭或反引號之後的案例） | PASS |
| R-19-18 本 repo 的 `E1-AP-v1` 照舊被接受 | `test_r19_14_the_real_e1_ap_v1_declares_itself`；`test_ac1_freeze_against_the_real_repository_code_and_plan` | PASS |
| R-19-18 既有的 `inside_another_word`（兩次出現）保留 | `test_r19_14_a_plan_without_exactly_one_matching_declaration_writes_nothing[inside_another_word]`（未修改） | PASS |
| R-19-18 突變 | 11.6 | 見 11.6 |

### 11.5 E-1 pytest（subject `2d6aa2e`）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（commit 之後執行）：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 12%]
........................................................................ [ 14%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 36%]
........................................................................ [ 38%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 47%]
........................................................................ [ 49%]
........................................................................ [ 51%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 59%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 70%]
........................................................................ [ 72%]
........................................................................ [ 74%]
........................................................................ [ 77%]
........................................................................ [ 79%]
........................................................................ [ 81%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 89%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 98%]
..................................................                       [100%]
3362 passed in 91.41s (0:01:31)
```

`3350`（第 10 節）＋ `12`（本次新增的案例）＝ `3362`。`tests/test_e1_freeze.py` 單獨執行：`125 passed`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。`experiments/` 下沒有 `freeze/`。測試後 `git status --short` 為空。`freeze.py` 與測試以 `grep -i` 搜尋 `P90|percentile|coverage|Google|validated|accurate`：0 筆（E-7）。沒有修改任何既有測試（E-5）。

### 11.6 突變檢查（R-19-18；E-6 的 self-verification）

方式同第 6、10.7 節（session scratchpad 的 `mutate_freeze.py`；結束後 `freeze.py` 的 SHA-256 仍是 `4ab6bc39…c40d`）。第 10.7 節的 46 種照舊執行，另加 6 種，共 52 種：

| 突變（新增） | 結果 |
| --- | --- |
| 拿掉前一個字元的條件 | 抓到 |
| 前一個字元允許 `_` | 抓到 |
| 前一個字元允許 `-` | 抓到 |
| 前一個字元允許數字 | 抓到 |
| 前一個字元允許大寫字母 | 第一次**漏網**（`A_plan_id:` 的前一個字元其實是 `_`）；補 `Aplan_id:` 案例後抓到 |
| 文字開頭也拒絕 | 抓到 |

52 種中 50 種抓到；另 2 種是第 10.7 節已說明的等價突變（「凍結清單路徑可以等於另一個輸出」、「不做 CR LF→LF 正規化」）。後者在 CL-E1-14 之後仍然等價：CRLF 文字中 `plan_id:` 的前一個字元是 LF，正規化與否都相同。

### 11.7 Concerns 與剩餘工作

| # | 內容 | 建議的 owner／authority | 是否阻擋 |
| --- | --- | --- | --- |
| C-19-6 | **已裁決（CL-E1-14）**；已實作 | — | 否 |
| C-19-4、C-19-5 | 不變 | acceptor；G-DOC | 否 |

沒有新的 concern。真實資料的執行仍 **NOT VERIFIED／BLOCKED**（acceptor，RB-7；G-4、G-8～G-11）。

剩餘工作：R1（Orchestrator 派工；pack 加入 `decision-20261119-issue19-qda.md` 與 `decision-20261119-issue19-c196.md`）。本 Ticket 沒有 Executor 的其他剩餘工作。

## 12. Cycle 1 R1 的 targeted correction：R1-19-01（2026-11-19）

本節是追加；第 1～11 節的既有文字保留，與本節衝突時以本節為準。

### 12.1 輸入與 binding

- Orchestrator 以同一 Executor 續派（R1 後，cycle 1），BASE `a1a2981`。輸入：Codex R1 record `docs/governance/records/audit/issue-19-c1-r1.md`（`Verdict: BLOCKING`），第 2 節全文讀過。只有一項 finding：**R1-19-01（High，H-2）**。
- 只修改 `experiments/e1_lite/freeze.py`、`tests/test_e1_freeze.py` 與本 worklog；只修 R1-19-01。
- Binding：同一 agent `a285159dc8ceae1f5`（`gov-executor`）。Executor 自行觀測（`b8971e2` 之後、寫本節之前）：(`claude-opus-5-5`, `high`) 227 則，集合只有一個元素。這是自我觀測，不是派工者的核對。沒有使用 bounded assignment，沒有派工任何 subagent。

### 12.2 Finding 與先前陳述的更正

R1-19-01：`main()` 的 `_parser().parse_args(argv)` 在安全錯誤處理的 `try` 之前；`--research-number`（`type=int`）、`--data-origin`、`--landmarks-basis`（`choices`）與未知引數的錯誤由 `argparse` 自行印出原始值（例如 `invalid int value: 'T987'`），程式名稱也由 `sys.argv[0]` 取得。

**更正。** 第 4 節 D-19-11 與第 6 節 E-6 的「拒絕時……標準錯誤只寫 `FreezeRefused` 的原因與訊息」、「拒絕訊息只寫規則」只涵蓋 `freeze()` 的拒絕與其他例外，**沒有涵蓋命令列解析錯誤**；在 `b8971e2` 之前，解析錯誤會在標準錯誤回顯輸入的值。既有文字保留，自本節起以本節為準。AC(7)（標準輸出）原本就成立；失敗的是標準錯誤。

### 12.3 修正（commit `b8971e2`）

- `_parser()` 改用 `_SafeArgumentParser`（`argparse.ArgumentParser` 的子類別），覆寫 `error()`。`argparse` 對所有解析錯誤（型別轉換、`choices`、未知引數、多餘的位置引數、缺少值、互斥衝突、缺少必要引數）都先呼叫 `error()` 才印出任何內容；預設的 `error()` 會印 usage 與含值的訊息。新的 `error()` 不使用 `argparse` 的訊息原文，只印一行 `refused (invalid_arguments): <規則>` 到標準錯誤，以 status 2 結束（`SystemExit(2)`，與先前相同的 exit code；標準輸出為空）。
- `<規則>` 由 `_safe_argument_error` 決定，只使用本 parser 自己定義的 option 名稱：
  - `argument <option>: …` 而且 `<option>` 是本 parser 的 option → `argument <option>: missing, invalid or conflicting value (value not shown)`；
  - `the following arguments are required: …`，全部是本 parser 的 option → 原樣列出這些 option 名稱；
  - `one of the arguments … is required`，全部是本 parser 的 option → 原樣列出；
  - 其他一律（包括未知引數、多餘引數，以及名稱不是本 parser option 的任何訊息）→ `unrecognized or extra arguments (not shown); see --help`。
- `prog` 固定為 `freeze.py`，不由 `sys.argv[0]` 取得（`--help` 與 usage 也不含呼叫路徑）。
- `allow_abbrev=False`：關閉 option 縮寫，使 `argparse` 的「ambiguous option」訊息（會引用輸入的文字）不會出現；縮寫的 option 改為未知引數處理。完整的 option 名稱照舊可用，既有的成功與拒絕測試都不需要修改。
- `freeze()` 與其他行為沒有改變。

| Artifact | SHA-256（工作目錄，LF） |
| --- | --- |
| `experiments/e1_lite/freeze.py` | `dc11104715f6586e9b3c78710bb6e8f68e4a8d75f9c838bddfb27be23e370a0b` |
| `tests/test_e1_freeze.py`（141 個案例） | `e5eb7a4beda2c5cfc468735c670bc4b87407fb8218c578845460d7d8f2d8a362` |

### 12.4 Regression 測試（E-2 的追加）

測試用的值都是捏造的：`T987`（行程代號的形狀）與 `24.123,121.456`（座標對的形狀），不指向任何真實行程或位置。全部在 12.5 的 E-1 中 PASS。

| 證據 | 測試 | 結果 |
| --- | --- | --- |
| 解析錯誤只報規則：每一個案例都證明 exit code 2、標準輸出為空、標準錯誤恰一行且以 `refused (invalid_arguments): ` 開頭、不含該值（`T987`、`24.123`、`.gpx`）、不含 `tmp_path` 或任何 `\`、不含 `[Tt][0-9]{3}`、`tmp_path` 下沒有任何檔案被建立或改變。`sys.argv[0]` 換成名稱為 `T987-24.123,121.456.py` 的路徑 | `test_r1_19_01_parse_errors_report_the_rule_only[...]`（13：`int_trip_shape`、`int_coordinate_shape`（型別轉換）；`choice_data_origin`、`choice_landmarks_basis`（`choices`）；`unknown_option_with_value`（`--T987=24.123,121.456`）、`unknown_option_then_value`（`--lat 24.123,121.456`）（未知引數）；`extra_positional_trip_shape`、`extra_positional_coordinate_shape`、`extra_positional_path`（多餘的位置引數，含 `.gpx` 路徑）；`abbreviated_option`；`option_without_value`；`conflicting_landmark_choice`；`nothing_given`） | PASS |
| 訊息的確切內容只用本 parser 的 option 名稱 | `test_r1_19_01_the_message_names_only_this_parsers_options`（型別錯誤的整行文字；缺少必要引數時只列 option 名稱、不含輸入的 `x.json`；`--` 之後的多餘引數為通用訊息） | PASS |
| 名稱不是本 parser option 的 argparse 訊息改用通用訊息 | `test_r1_19_01_an_argparse_message_with_unknown_names_falls_back_to_the_generic_rule` | PASS |
| 程式名稱固定、縮寫關閉、`--help` 不含呼叫路徑 | `test_r1_19_01_the_program_name_is_fixed` | PASS |
| 原有的成功與拒絕測試 | 第 6、10、11 節列出的全部測試（未修改），含 `test_ac1_min_segments_and_method_are_not_parameters`、`test_cli_requires_an_explicit_landmark_choice`（仍以 `SystemExit` 拒絕）、`test_ac7_*` | PASS |

### 12.5 E-1 pytest（subject `b8971e2`）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（commit 之後執行）：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 12%]
........................................................................ [ 14%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 31%]
........................................................................ [ 34%]
........................................................................ [ 36%]
........................................................................ [ 38%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 46%]
........................................................................ [ 49%]
........................................................................ [ 51%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 59%]
........................................................................ [ 61%]
........................................................................ [ 63%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 70%]
........................................................................ [ 72%]
........................................................................ [ 74%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 80%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 89%]
........................................................................ [ 91%]
........................................................................ [ 93%]
........................................................................ [ 95%]
........................................................................ [ 98%]
..................................................................       [100%]
3378 passed in 91.38s (0:01:31)
```

`3362`（第 11 節）＋ `16`（本次新增的案例）＝ `3378`。`tests/test_e1_freeze.py` 單獨執行：`141 passed`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。`experiments/` 下沒有 `freeze/`。測試後 `git status --short` 為空。`freeze.py` 與測試以 `grep -i` 搜尋 `P90|percentile|coverage|Google|validated|accurate`：0 筆（E-7）。沒有修改任何既有測試（E-5）。

### 12.6 突變檢查（E-6 的 self-verification）

方式同第 6、10.7、11.6 節（session scratchpad 的 `mutate_freeze.py`；結束後 `freeze.py` 的 SHA-256 仍是 `dc111047…0a0b`）。第 11.6 節的 52 種照舊執行，另加 9 種，共 61 種：

| 突變（新增） | 結果 |
| --- | --- |
| parser 改回一般的 `argparse.ArgumentParser` | 抓到 |
| 程式名稱由 `sys.argv[0]` 取得 | 第一次**漏網**：測試把 `sys.argv[0]` 設為 `.../T987/freeze.py`，`argparse` 只取最後一段 `freeze.py`。測試改為最後一段本身含捏造值（`T987-24.123,121.456.py`）後抓到 |
| 允許縮寫 | 抓到 |
| `error()` 印出 argparse 的訊息原文 | 抓到 |
| `argument …` 分支回傳訊息原文 | 抓到 |
| `argument …` 分支不核對 option 名稱 | 抓到 |
| 必要引數分支不核對 option 名稱 | 抓到 |
| 互斥群組分支不核對 option 名稱 | 抓到 |
| 通用分支回傳訊息原文 | 抓到 |

61 種中 59 種抓到；另 2 種是第 10.7 節已說明的等價突變。

### 12.7 H-2 self-verification 的追加

- 命令列的所有輸出路徑現在都只含計數、SHA-256，或規則與本 parser 的 option 名稱：成功時的標準輸出（AC(7)）、`freeze()` 的拒絕（D-19-11）、其他例外（只有型別名稱）、解析錯誤（本節）。`--help` 只有固定的說明文字。
- 真實資料的執行仍 **NOT VERIFIED／BLOCKED**（acceptor，RB-7；G-4、G-8～G-11）。R1 record 寫明沒有實際外洩的主張；本 correction 也沒有以真實資料執行。

### 12.8 Concerns 與剩餘工作

沒有新的 concern。C-19-4（acceptor）、C-19-5（G-DOC）不變。

剩餘工作：R2（Orchestrator 派工；受審 subject 的實作 commit 是 `b8971e2`）。本 Ticket 沒有 Executor 的其他剩餘工作。

## 13. Closure 前的紀錄更新（record-only，2026-11-19）

本節是 record-only 的追加；第 1～12 節的既有文字保留。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。

### 13.1 Audit 與裁決歷程

| # | 事件 | 紀錄 | 結果 |
| --- | --- | --- | --- |
| 1 | Executor 初次實作 | 本 worklog 第 1～9 節；commit `16a685d` | `NEEDS_DA`（C-19-1 → Q-DA-19-1） |
| 2 | DA 裁決 Q-DA-19-1、C-19-2、C-19-3 | `decision-20261119-issue19-qda.md`；CL-E1-11、CL-E1-12、CL-E1-13（`derivation-spec-e1.md` 第 13 節） | R-19-12～R-19-16 |
| 3 | Executor rework | 第 10 節；commit `06ba008` | `DONE`；新增 C-19-6 |
| 4 | DA 裁決 C-19-6 | `decision-20261119-issue19-c196.md`；CL-E1-14 | R-19-17～R-19-19 |
| 5 | Executor 修改 | 第 11 節；commit `2d6aa2e` | `DONE` |
| 6 | Cycle 1 R1（Codex） | `docs/governance/records/audit/issue-19-c1-r1.md`（SHA-256 `75a8be655ae45f3f2e6676e568f49edb90dd1dba4e68a0da23c2f9fdbb89c215`） | `BLOCKING`：R1-19-01（High，H-2） |
| 7 | Executor targeted correction | 第 12 節；commit `b8971e2` | `DONE` |
| 8 | Cycle 1 R2（Codex） | `docs/governance/records/audit/issue-19-c1-r2.md`（SHA-256 `8ae42c2d15fb77790d9897033c7b643d233abb31f292d5e7a5e93b32bdd9473d`）；run record 事件 37 | `PASS`：R1-19-01 RESOLVED，沒有新 finding |

兩份 audit record 的 SHA-256 由本 Executor 在寫本節時以 `sha256sum` 計算（工作目錄的位元組），只供引用核對；record 本身未修改。R2 的 binding 核對（R2 record 的 NV-R2-1）屬 dispatcher／Orchestrator，記在 run record，本 worklog 不代為陳述。

### 13.2 最終實作 commits 與受審 subject

| Commit | 內容 |
| --- | --- |
| `16a685dc49e97872fb7398b370d04ae3d3d76598`（`16a685d`） | 初次實作：`experiments/e1_lite/freeze.py`、`tests/test_e1_freeze.py` |
| `06ba00856a9d4398ca856dd24196add51876bf72`（`06ba008`） | CL-E1-11、CL-E1-12（R-19-12～R-19-16） |
| `2d6aa2e2243d2f2993fa70850d7eba47f7a39cb8`（`2d6aa2e`） | CL-E1-14（R-19-17～R-19-19） |
| `b8971e2c00fa71e8a89cb7fd84528274acad0ed9`（`b8971e2`） | R1-19-01 的 correction |

最終 audit subject（R2 record 的 Subject HEAD）：`dfa8db6bff921f0362d038c3f20bdacebe25d23d`。`b8971e2` 之後到 `dfa8db6` 只有 record-only 的 commit（R2 record 第 89 行：`git diff --exit-code b8971e2..dfa8db6 -- experiments tests` 為 exit 0）。本節的 commit 同樣只改本 worklog（record-only path）。

### 13.3 Concerns 的最終狀態

| # | 最終狀態 | Owner |
| --- | --- | --- |
| C-19-1（`manifest_id`、`plan_id` 的來源） | **已裁決**（CL-E1-11、CL-E1-12）；已實作（第 10 節） | — |
| C-19-2（合成凍結時輸出目錄也受 `experiments/freeze/` 限制） | **已確認**（CL-E1-13） | — |
| C-19-3（不讀 `role_status`） | **DA 知悉**（`decision-20261119-issue19-qda.md` 第 4.2 節）；角色是否已確認屬 G-4 | acceptor（G-4） |
| C-19-4（真實資料的執行與核對） | **BLOCKED**；真實凍結（G-4、G-8～G-11）沒有執行 | acceptor（RB-7、OC-1 §4.2） |
| C-19-5（`PYTHONPATH=src`；`DESIGN.md` §10 的指令） | 不屬本 Ticket | G-DOC |
| C-19-6（唯一一次的 `old_plan_id:`） | **已裁決**（CL-E1-14）；已實作（第 11 節） | — |

### 13.4 留下的 tracked items

| ID（R2 record） | 內容 | Owner |
| --- | --- | --- |
| NV-R2-2 | 真實的 pace／holdout 角色、真實保留清單雜湊、真實 provenance、清單數值公開的授權、真實的三個檔與 G-4、G-8～G-11：**NOT VERIFIED**。需要私有資料，本 Ticket 排除，沒有嘗試取得。正式 E1 Lite 是 NOT RUN | acceptor（RB-7、OC-1 §4.2） |
| NV-R2-3 | 突變檢查的原始 runner 與執行輸出不在受審 subject 中，在本 session 的 scratchpad：runner `mutate_freeze.py`（寫本節時 SHA-256 `4861e48e6a6a4f099fb00f719b8c814c46d30d5a123cfbab722ce54fcbc13d75`；它是第 6、10.7、11.6、12.6 節逐次擴充後的最終版本）；最後兩次執行的輸出 `mutate-c196.txt`（SHA-256 `664878684e8d2f44a1f6bc915b01a3b66689a53aaf72a4f2278e3f676cd3a2ed`，CL-E1-14 之後的 52 種）與 `mutate-r1.txt`（SHA-256 `8b48960c217371c1a2493f035c3cec463c4b6965ebe28bb2d460d0baad50426b`，R1-19-01 之後的 61 種，最後三行為 `caught: declaration: start of text refused`、`restored: True (dc111047…0a0b)`、`missed: 2 of 61`）。較早的執行輸出只在 session 的背景工作輸出檔中，沒有另存。scratchpad 會隨 session 清理而消失，所以它們不是持久的 evidence；R2 的獨立驗證以它自己的兩輪 pytest 與 probes 為直接 evidence | Executor／Orchestrator（若需查驗，提供 boundary 內的引用） |

R2 record 的 NV-R2-1（R2 的 binding 核對）屬 dispatcher／Orchestrator，不在本表。

### 13.5 執行紀錄

寫本節時只讀了 R2 record 的相關列（Subject、Verdict、NV-R2-1～NV-R2-3、第 89 行），並計算兩份 audit record 與 scratchpad 三個檔的 SHA-256；沒有執行測試，沒有修改實作、測試或其他紀錄。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有網路請求，沒有碰 GitHub。
