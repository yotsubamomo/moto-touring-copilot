# Worklog — Issue #22（SPEC-E1 E1-6）隔離的評估腳本與封存資料（`experiments/e1_lite/holdout_eval.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #22（SPEC-E1 E1-6），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **Cycle 2 的 targeted rework 完成（R2-22-01；`ruling-20261119-issue22-c1.md`；R-22-19～R-22-21，`decision-20261119-issue22-qda3.md`，CL-E1-23），回報 `DONE_WITH_CONCERNS`（第 13 節）**：pytest `3594 passed`；等待 cycle 2 的 R1。以下為先前狀態：**Q-DA-22-2 已裁決（CL-E1-22；`decision-20261119-issue22-qda2.md`）→ R1-22-01 的修正完成（R-22-14～R-22-18），回報 `DONE_WITH_CONCERNS`（第 12 節）**：pytest `3583 passed`；等待 R2。以下為先前狀態：**Cycle 1 R1 `BLOCKING`（R1-22-01）→ Executor 回報 `NEEDS_DA`（Q-DA-22-2，第 11 節）**：修正需要寫入方式的語義裁決，程式與測試沒有修改。以下為先前狀態：**DA 裁決後的 targeted correction 完成（R-22-8～R-22-13；`decision-20261119-issue22-qda.md`，CL-E1-18～CL-E1-21），回報 `DONE_WITH_CONCERNS`（第 10 節）**：pytest `3564 passed`；等待 R1。以下為先前狀態：**Executor 回報 `NEEDS_DA`**：實作與測試完成，AC(1)～AC(7) 與 R-22-1～R-22-7 都有測試證據（第 6 節），pytest `3535 passed`；只有地標檔的外形需要 DA（Q-DA-22-1）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | **Cycle 2 的實作 commit `fd3cec9054e00d82984485ab25ff549e9802e69f`（`fd3cec9`），BASE `8db6066`**（第 13 節）。以下為先前內容：**R1-22-01 的修正 commit `5bca3932def6bd9c278e83721e84567e81c9520d`（`5bca393`），BASE `6629bdd`**（第 12 節）。以下為先前內容：**DA 裁決後的修正 commit `ebf86b2b0135de4cd3b918d59e694369a0991bb2`（`ebf86b2`），修正的 BASE `e3f6d13`**（第 10 節）。以下為先前內容：branch `oc1-run3-e1-rte`；BASE `46524b6`；實作 commit `f81e7bec99b383504409c4a20636e5583950eeba`（`f81e7be`）。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-19 |

## 1. Contract reference

- **Ticket**：Issue #22 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-22-body.md`）以 `sha256sum` 重算為 `0ceb5ac5d71a4777ff54334aeb95a2e4943793a2c2c621512f007f3bddaa83f0`，等於派工內容所述 run record 第 4 節的值。以程式核對：內文逐字包含 SPEC-E1 第 6.0 節全文與第 6.6 節全文，引用行是 SPEC-E1 v1（commit `f61768d`）第 4 節、OC-1。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md`）全文，特別是第 4.1 節 AP-8、第 4.2 節 RE-1～RE-3、RE-6、第 4.3 節 FM-1～FM-8、第 4.4 節 IS-1～IS-7、DD-E1-3、DD-E1-6、第 5 節 G-13、第 6.0 節（禁令、E-1～E-7）、第 6.6 節（範圍、AC(1)～(7)、排除、依賴、高風險類別 H-2、H-3）、第 13 節 CL-E1-1～CL-E1-17。
- **契約的一部分**（全部滿足，對照見第 6 節 E-2）：
  - `decision-20261118-issue17-c171.md` §2.3：**R-22-1**（封存資料中凍結清單的雜湊依規則 T；封存檔 UTF-8、只用 LF；印出的封存檔雜湊依規則 B）、**R-22-2**（地標檔在開啟任何 GPX 之前核對）、**R-22-3**（CRLF 的凍結清單與地標檔的測試）。
  - `decision-20261118-issue18-c181.md`：**R-22-4**（表頭、類別與公開版衍生列只取自 `verify_freeze` 的回傳值）。
  - `decision-20261119-issue18-qda.md` §2.4：**R-22-5**（其他 JSON 輸入用 E1-2 的公開嚴格解析函式；至少一例 `1e999` 在開啟任何 GPX 之前被拒；寫出的 JSON 只用 LF、`allow_nan=False`）。
  - `decision-20261119-issue18-qda1-escalated.md` §6：**R-22-6**（凍結清單只經 E1-2 的 `read_manifest`、`verify_manifest_file_sha256`、`verify_freeze`、`verify_landmarks_file`；檔名符合 FG-8；合成凍結清單由 E1-3 產生）。
  - `decision-20261119-issue21-qda.md` §3：**R-22-7**（IS-2 之後、開啟任何 GPX 之前，研究用配速表的 `trip_ids` 為空即拒絕；封存檔中每趟的熟悉度都是 `familiar` 或 `unfamiliar`）。
- **其他 records 與 #22 的關係（核對過，沒有衝突）**：`decision-20261119-issue19-qda.md` 第 172 行（沒有新要求；`manifest_id` 取自經 E1-2 讀取與核對的清單內容——本實作照此）；`decision-20261119-issue19-c196.md`（不涉及 #22）；`decision-20261119-issue20-qda.md` 第 114、199 行（沒有新要求；保留行程的列由凍結的 `IngestParams()` 經 `build_rows` 產生，在 CL-E1-8 的 domain 內）；`decision-20261119-issue20-qda2-escalated.md` 第 266、303 行（沒有影響，不呼叫 AP-7 的計數）。
- **依賴（引用，不修改）**：E1-2 `src/moto_copilot/contracts/freeze_manifest.py`（`read_manifest`、`verify_freeze`、`verify_landmarks_file`、`parse_strict_json`、`holdout_list_sha256`、`rule_b_sha256`、`write_text_once`、`FreezeVerificationError`）；E1-5 `experiments/e1_lite/geometry.py`（`trimmed_track`、`overlap`、`landmark_passes`、`select_segments`、`segment_rows`）；E1-3 `experiments/e1_lite/freeze.py`（只在測試中產生合成凍結清單）；`ingest` 的 `IngestParams`、`read_gpx`、`build_rows`、`to_public`，以及 `ingest/__main__.py` 的 `source_key`、`pace_name_problem`、`pace_link_problem`（CL-B1-11 的檢查）；`contracts` 的 `validate_derived_segments`、`validate_public_private_pair`、`schemas`。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）§2.1 第 5 項、§2.3、§4.2。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.2（H-2）、§3.3（H-3）、§5（self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a8b81ab96546ec8aa.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #22 E1-6」。
- Executor 自行觀測（`f81e7be` 之後、寫本 worklog 之前，掃描該 `jsonl` 中 `type = assistant` 的訊息）：agentId `a8b81ab96546ec8aa`，(`claude-opus-5-5`, `high`) 110 則，集合只有一個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個數字內，Orchestrator 採用本 return 前須自行核對全部 assistant 訊息。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3 第 3.4～3.6、7 節、治理 §3.5、§3.7、§3.8、SPEC-E1 全文（含第 13 節）、Issue #22 原文（核對雜湊與內容）、第 1 節列的五份契約 records 中 R-22-\* 的段落，以及其他 records 提到 #22／E1-6 的段落；高風險類別 record §5；worklog `issue-19.md`、`issue-21.md`（格式、`geometry` 的載入方式）。程式：`freeze_manifest.py`、`freeze.py`、`geometry.py` 全文；`metrics.py` 的 import；`ingest/__init__.py`、`ingest/__main__.py` 全文、`ingest/gpx.py`、`ingest/segments.py` 的 `IngestParams`、`build_rows`、`to_public`；`contracts/schemas.py` 的契約 1、`contracts/validate.py` 的 `validate_derived_segments`、`validate_public_private_pair`；`pace/__init__.py`；`tests/test_e1_freeze.py` 的前 200 行與 CLI 測試、`tests/test_e1_geometry.py` 的載入方式、`tests/test_ingest_cli.py` 的 audit hook 與 lstat 替身；`pyproject.toml`、`.gitignore`。
2. 新增 `experiments/e1_lite/holdout_eval.py`（第 4 節的決定）。
3. 新增 `tests/test_e1_holdout_eval.py`（50 個測試函式，參數化後 102 個案例），全部以合成資料執行。
4. 突變檢查（第 6 節 E-6）：37 種突變全部被測試抓到（第一次 37 種中 3 種漏網，補 3 個測試後抓到）。每次突變後以 SHA-256 確認 `holdout_eval.py` 還原為原內容。
5. 全套 pytest：`3535 passed`（E-1）。
6. 依 SA-1 在 topic branch 作本機 commit `f81e7be`；commit 前以 `git diff --cached --name-only` 確認暫存的只有上列 2 個檔案，不含 `.env`、GPX、FIT、`data/` 或測試的暫存檔。
7. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有執行 `experiments/` 下任何既有腳本，`holdout_eval.py` 只在測試中以合成資料執行，沒有以命令列對任何真實路徑執行；沒有發出網路請求；沒有執行 E1 Lite，沒有產生真實封存資料；沒有在 `experiments/freeze/` 建立任何檔案或目錄；沒有修改 `freeze.py`、`geometry.py`、`metrics.py`、`ANALYSIS_PLAN.md`、`src/moto_copilot/` 任何既有模組、既有測試、`DESIGN.md`、`docs/spec/`、任何 decision／audit／run record。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-22-1 | **介面**：`evaluate(manifest_path, frozen_dir, gpx_dir, trip_manifest_path, landmarks_path, archive_dir, repo_root=REPO_ROOT, now=None)`，`landmarks_path=None` 是明確的「沒有地標檔」；CLI 的六個輸入與 `--landmarks`／`--no-landmarks` 二選一。`repo_root`（計畫路徑與 FM-6 程式的解析位置）與 `freeze.py` 相同，預設是本 repo，CLI 沒有這個參數 | §6.6 範圍的六個輸入；`verify_freeze` 需要 repo 根目錄；與 E1-3 一致 |
| D-22-2 | **封存檔的位置**：檔名固定 `e1-holdout-archive.json`；封存目錄必須已存在（不建立）；封存目錄是凍結檔目錄、凍結清單所在目錄或兩者之下，或 `experiments/freeze/`（呼叫者的 repo 與本 repo）之內時拒絕。檔名固定使「封存檔不存在」可以在開啟任何 GPX 之前判定；寫入用 `write_text_once`（`"x"` 模式），所以即使檢查之後才出現的同名檔也不會被覆寫 | IS-2「封存檔不存在」、IS-4「不寫入凍結檔所在的目錄」、IS-5「寫到呼叫者提供的版控外目錄，只寫一次」。「版控外」本身不由腳本判定，見 C-22-2 |
| D-22-3 | **檢查順序**（全部在開啟任何 GPX 之前）：封存位置與不存在 → `read_manifest`＋`verify_freeze`（FM-8）→ `verify_landmarks_file`＋地標檔內容 → `ingest_version` → 行程對照表 → 保留行程與 `trip_ids` 無交集 → `trip_ids` 每一趟都是 `pace` → 保留行程的趟數與 FM-5 雜湊 → 保留行程的 `trip_id`／`route_id` 符合契約 1 → R-22-7 → IS-3 的項目檢查。交集在雜湊之前，使每一項都能單獨被測試觸發（交集成立時雜湊必然不符） | IS-2 列出的項目；順序不是契約的一部分 |
| D-22-4 | **`ingest_version`**：`IngestParams().ingest_version` 必須等於清單中兩個 `ingest_version`（`research_pace` 與 `derived_segments`） | IS-2「等於凍結清單」；清單有兩處 |
| D-22-5 | **行程對照表**：以 `fm.parse_strict_json` 解析（R-22-5）；物件含 `trips` 清單，每項有非空字串 `trip_id`、`source_file`、`trip_role`，`route_id` 可省略、`null` 或字串；同一 `trip_id` 兩次即拒絕。不使用 `ingest.load_manifest`（它用 `json.loads`，訊息帶 `trip_id`） | R-22-5；錯誤訊息不得回顯 `trip_id` |
| D-22-6 | **開啟的項目**＝保留行程＋研究用配速表 `trip_ids` 的配速行程。其他項目（被排除、其他角色、不在配速表中的 `pace` 項目）只以文字比較。IS-3 的檢查以 `ingest` 既有的 `source_key`、`pace_name_problem`（確切列出的名稱、8.3 短名稱不被未開啟的項目指名）、`pace_link_problem`（一般檔案、不是連結或 reparse point、只有一個 hard link）進行；另外拒絕「兩個要開啟的項目指向同一檔」與「要開啟的項目與未開啟的項目有相同的 `source_key`」。訊息只寫規則，不寫 `trip_id` | IS-3「與 CL-B1-11 對配速行程的檢查相同」；AC(3) |
| D-22-7 | **開啟順序**：先配速行程（只作 AP-8 的參考軌跡），後保留行程。參考行程的 GPX 無法讀取時，在任何保留行程被開啟之前就失敗 | IS-3；保護「保留行程的原始檔只讀一次」 |
| D-22-8 | **封存檔的結構**（`e1-holdout-archive/1`）：`format`、`title`、`manifest_id`（取自經 E1-2 核對的清單）、`manifest_sha256`（`read_manifest` 回傳的規則 T 值）、`ingest_version`、`holdout`（`count`、`list_sha256`）、`created_at`（`+08:00`）、`data_origin`（取自清單）、`derived_segments`（保留行程的私有版列）、`trips`（依 `trip_id` 排序，每趟 `overlap`＝`geometry.overlap` 的結果、`segments`＝每段 `geometry.segment_rows` 的結果加上 `along_m` 與子軌跡的點 `{lat, lon, time}`）。以 `sort_keys=True`、`allow_nan=False`、緊湊分隔、UTF-8、只用 LF 寫出 | IS-4、IS-5、R-22-1、R-22-5；結構屬 HOW，由 #23 讀取 |
| D-22-9 | **地標檔的外形（CL-E1-18）**：恰有一個鍵 `landmarks` 的 JSON 物件，值是**非空**清單，每項恰有 `name`（非空字串、不重複、區分大小寫）、`lat`、`lon`（JSON 數字，不是布林、字串或 `null`，有限，含端點的範圍內）、`source`（非空字串，只檢查、不使用也不複製）；兩層的鍵集合封閉；順序沒有意義。以 `verify_landmarks_file` 核對後讀取位元組，再以規則 B 核對一次（解析的位元組就是核對過的位元組），以 `fm.parse_strict_json` 解析。全部集中在 `_landmarks` 一個函式 | CL-E1-18、`decision-20261119-issue22-qda.md` §1.3（原為 Executor 的暫定做法，DA 維持其外形並加上「空清單不合格」；R-22-8） |
| D-22-10 | **`title`**：`data_origin = synthetic` 時是「SYNTHETIC — not an E1 Lite result」，`real` 時是「E1 Lite holdout archive」。標準輸出不加標題（只有趟數與雜湊） | DD-E1-6、AP-12；IS-5「只印出趟數與封存檔的 SHA-256」 |
| D-22-11 | **失敗的三個階段與開封紀錄（CL-E1-19）**：配速行程都讀取之後、第一次嘗試開啟保留行程 GPX 之前，以 `write_text_once` 在封存目錄寫一次 `e1-holdout-opened.json`（`format` `e1-holdout-opened/1`、`manifest_id`、`manifest_sha256`、`holdout`、`created_at`、`data_origin`；寫入失敗時不開啟任何保留行程）。IS-2 在封存檔或開封紀錄任一存在時拒絕（`archive_exists`／`holdout_already_opened`）。每個失敗以 `HoldoutRefused.stage` 標示：`before_gpx`、`pace_only`（只開啟了配速行程，保留行程仍未解封；含開封紀錄寫入失敗）、`holdout_opened`（自第一次嘗試開啟保留行程起：沒有封存檔，開封紀錄留在封存目錄）；`opened` 保留，等於 stage 不是 `before_gpx`。CLI 的標準錯誤依階段寫明（`STAGE_TEXT`）。腳本不重試，也從不刪除、移動或改寫兩個檔；之後怎麼做（含第二次讀取）屬 acceptor（AR-22-1～AR-22-5） | CL-E1-19、`decision-20261119-issue22-qda.md` §2.3、§2.4（R-22-10）。原 D-22-11（`opened=True`，不留紀錄）由本列取代 |
| D-22-12 | **保留行程的 `trip_id`／`route_id` 預先核對**：開啟之前以契約 1 schema 的 pattern（`schemas.DERIVED_SEGMENT_PUBLIC`、`ROUTE_ID_PATTERN`）核對，避免讀了 GPX 才因代號不合格而失敗 | 保護「只讀一次」；不重新定義 pattern |
| D-22-13 | （CL-E1-20 確認此讀法）**IS-4「不匯入也不呼叫」的範圍**：`holdout_eval.py` 本身不匯入、不呼叫 `create_pace_table`、`build_pace_table`、`loo_folds`、`margin_from_residuals`，也不直接匯入 `pace` 或 `metrics`（AST 測試）。`geometry` 匯入 E1-4 的 `metrics`，`metrics` 為自己的用途匯入這些函式；E1-6 依賴 E1-5 是 Spec 寫定的，所以另以執行期的測試證明一次執行中這些函式都沒有被呼叫 | AC(5) 寫明「AST 檢查」的對象是模組；見 C-22-4；CL-E1-20、`decision-20261119-issue22-qda.md` §3.3；執行期測試依 R-22-12 以物件身分替換 |
| D-22-14 | **`geometry` 的載入**：`import geometry`（同目錄的 sibling module），與 `geometry` 匯入 `metrics` 的方式相同；以腳本執行時 Python 把腳本目錄放進 `sys.path`，測試在載入時暫時加入 | worklog `issue-21.md` 的載入方式；不新增 `__init__.py` |
| D-22-15 | **CLI 的錯誤**：`argparse` 的錯誤經 `_SafeArgumentParser` 只回報選項名稱與問題種類，不回顯值（與 `freeze.py` 的 R1-19-01 修正同一做法；不匯入 `freeze.py`，因為它匯入 `pace` 的建表函式） | `audit/issue-19-c1-r1.md` R1-19-01；IS-4 |

## 5. Artifacts

| 檔案 | 狀態 | Commit |
| --- | --- | --- |
| `experiments/e1_lite/holdout_eval.py` | 新增 | `f81e7be` |
| `tests/test_e1_holdout_eval.py` | 新增 | `f81e7be` |
| `docs/governance/records/worklog/issue-22.md` | 新增（本檔，record-only） | 另一個 commit |

沒有產生任何留在 repo 中的資料檔；測試的輸入與輸出全部在 pytest 的 `tmp_path`。

## 6. Verification

### E-1 pytest（subject `f81e7be`）

指令：`.venv/Scripts/python.exe -m pytest -q`（repo 根目錄，working tree 等於 `f81e7be`）。完整輸出：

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
........................................................................ [ 22%]
........................................................................ [ 24%]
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
........................................................................ [ 52%]
........................................................................ [ 54%]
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
........................................................................ [ 99%]
.......                                                                  [100%]
3535 passed in 127.26s (0:02:07)
```

執行後 `git status --short` 為空。全數通過；沒有 xfail、沒有 skip（`-rxs` 的摘要中沒有任何 xfail 或 skipped 列）。本 Ticket 的檔案單獨執行：`102 passed`。

### E-2 AC 與 R-22-\* 對測試（全部 PASS，於 `f81e7be`）

| 項目 | 測試 |
| --- | --- |
| AC(1) 合成的行程對照表、合成 GPX、E1-3 產生的合成凍結清單執行成功；封存檔含 IS-5 全部欄位；保留行程的列通過契約 1 私有版、公開版與成對驗證，`trip_role` 都是 `holdout` | `test_ac1_a_synthetic_run_writes_the_archive_with_every_is5_field`；`test_ac1_the_holdout_rows_pass_contract_1_private_public_and_pair`（列也等於以凍結 `IngestParams()` 對同一 GPX 呼叫 `build_rows` 的結果）；`test_ac1_familiarity_and_segments_are_e1_5_results_against_the_pace_trips`（IS-4 的熟悉度與路段等於 E1-5 的結果；路段的 RE-6 列通過契約 1 公開版）；`test_ac1_without_a_landmark_file_there_are_no_segments`；`test_ac1_route_id_of_the_trip_manifest_is_carried_into_the_rows` |
| AC(2) 凍結清單不合格或任一核對不符（FM-8；含 S34 的 `user-`、S45／SB2-T12 的竄改） | `test_ac2_a_manifest_or_freeze_check_that_fails_refuses_before_any_gpx`（15 案例：清單多鍵、缺鍵、非 JSON、不存在、`pace_version = user-01`；研究用配速表與衍生路段表的一個位元組、換行、不存在；計畫檔一個位元組；程式指紋範圍內一個檔案改變、多一個檔案） |
| AC(2) `IngestParams()` 的 `ingest_version` 與清單不同 | `test_ac2_ingest_version_differs_from_the_manifest` |
| AC(2) 保留行程的趟數或雜湊不符 | `test_ac2_trip_manifest_checks_refuse_before_any_gpx[holdout_count]`、`[holdout_count_fewer]`、`[holdout_hash]`；`test_ac2_the_manifests_holdout_count_differs_from_the_entries` |
| AC(2) 保留行程與配速表的 `trip_ids` 有交集 | `test_ac2_trip_manifest_checks_refuse_before_any_gpx[holdout_in_pace_table]` |
| AC(2) 配速表的一趟在行程對照表中不是 `pace` | `…[pace_trip_excluded]`、`…[pace_trip_missing]` |
| AC(2) 封存檔已存在 | `test_ac2_the_archive_exists_already`（既有位元組不變）；另有封存目錄的檢查 `test_ac2_the_archive_folder_must_exist_and_not_be_a_frozen_folder`（5 案例）、`test_ac2_the_real_experiments_freeze_folder_is_refused_without_touching_it` |
| AC(2) 項目不是確切列出的名稱、是連結或有多個 hard link | `test_ac2_a_holdout_entry_not_named_exactly_as_listed`；`test_ac2_a_holdout_entry_in_a_sub_folder`；`test_ac2_a_missing_holdout_file`；`test_ac2_an_entry_with_a_second_hard_link_is_refused`（保留行程與配速行程各一，真實的 `os.link`）；`test_ac2_an_entry_that_is_a_link_or_not_a_regular_file_is_refused`（symlink、reparse point、目錄 × 保留與配速，以 `os.lstat` 替身）；`test_ac2_an_entry_to_open_named_by_an_entry_not_opened_is_refused`（大小寫、尾端空白、NTFS stream 字尾 × 被排除、其他角色、不在表中的 `pace`）；`test_ac2_two_entries_to_open_naming_one_file`；`test_ac2_a_short_name_of_an_entry_to_open_named_by_another_entry`；`test_ac2_a_missing_gpx_folder` |
| AC(2) 的證明方式（開啟次數為 0） | 每一個拒絕案例都經 `refused()`：audit hook 記錄的 `open` 事件中 GPX 目錄的檔案數為 0、替換的 `read_gpx` 計數器為 0、封存檔不存在（或位元組不變）、例外訊息不含私有值 |
| AC(2) 其他輸入的檢查 | 行程對照表：`…[duplicate_trip]`、`[entry_without_source]`、`[route_id_not_text]`、`[route_id_not_contract_1]`、`[not_a_list]`、`[trip_manifest_duplicate_key]`、`[trip_manifest_missing]` |
| AC(3) 被排除的行程與其他角色的項目從不被開啟或 stat | `test_ac3_excluded_and_other_entries_are_never_opened_or_stat_ed`（`os.stat`、`os.lstat`、短名稱查詢的 spy、audit hook、`read_gpx` 計數器；含不在配速表中的 `pace` 項目；同時證明開啟順序與每個檔案只開啟一次）；`test_ac3_only_the_research_tables_pace_trips_are_references` |
| AC(4) 第二次執行在開啟任何 GPX 之前拒絕，第一次的封存檔位元組不變 | `test_ac4_a_second_run_is_refused_before_any_gpx_and_the_archive_is_unchanged`；`test_ac4_the_command_line_refuses_the_second_run_too`；`test_ac4_an_archive_that_appears_during_the_run_is_not_overwritten` |
| AC(5) 不匯入也不呼叫四個建表函式（AST）；凍結檔目錄的內容與位元組不變 | `test_ac5_the_module_neither_imports_nor_calls_the_pace_table_builders`；`test_ac5_a_run_calls_no_pace_table_builder`（D-22-13）；`test_ac5_the_frozen_folders_keep_their_content_and_bytes` |
| AC(6) 標準輸出不含 `trip_id`、座標、日期時間或檔名；封存檔只寫到封存目錄 | `test_ac6_standard_output_has_counts_and_the_archive_hash_only`；`test_ac6_the_command_line_with_its_defaults_on_a_freeze_of_this_repository`；`test_ac6_a_refusal_on_the_command_line_shows_no_private_value`（3 案例）；`test_ac6_argument_errors_do_not_echo_values`（5 案例）；`test_ac6_a_failure_after_opening_writes_no_archive_and_says_so`；`test_ac6_rows_that_break_contract_1_write_no_archive`；只寫到封存目錄：`test_ac5_the_frozen_folders_keep_their_content_and_bytes`（整個工作目錄的前後快照只多出封存檔） |
| AC(7) `data_origin` 由凍結清單帶入 | `test_ac7_data_origin_comes_from_the_manifest`（另見 E-3 最後一項） |
| R-22-1 清單雜湊依規則 T；封存檔只用 LF；印出的雜湊依規則 B | `test_r22_1_archive_is_lf_only_and_the_printed_hash_is_rule_b`；`test_ac1_a_synthetic_run_writes_the_archive_with_every_is5_field` |
| R-22-2 地標檔在開啟任何 GPX 之前核對 | `test_ac2_r22_2_no_landmark_file_given_when_the_manifest_records_one`；`test_ac2_r22_2_a_missing_landmark_file`；`test_ac2_r22_2_the_landmark_bytes_used_are_the_verified_bytes` |
| R-22-3 CRLF 的凍結清單通過且雜湊相同；地標檔一個位元組改變、`null` 卻提供地標檔時拒絕 | `test_r22_3_a_crlf_manifest_still_passes_and_records_the_same_hash`；`test_ac2_r22_3_a_landmark_file_byte_change_refuses`；`test_ac2_r22_3_a_landmark_file_given_when_the_manifest_has_none` |
| R-22-4 表頭與列只取自 `verify_freeze` | `test_r22_4_r22_6_the_frozen_files_are_read_once_through_e1_2`（兩張表各只被開啟一次，即 `verify_freeze` 那一次）；`test_r22_4_the_reference_trips_are_the_verified_headers_trip_ids` |
| R-22-5 其他 JSON 用嚴格解析；`1e999` 在開啟任何 GPX 之前被拒；寫出 `allow_nan=False`、LF | `test_ac2_r22_5_a_manifest_with_1e999_is_refused_before_any_gpx`；`test_ac2_trip_manifest_checks_refuse_before_any_gpx[trip_manifest_1e999]`；`test_ac2_r22_5_landmark_content_is_checked_before_any_gpx`（9 案例，含 `1e999`、重複鍵；地標檔的雜湊由 E1-3 凍結，所以只有內容不合格）；AST：`test_ac5_the_module_neither_imports_nor_calls_the_pace_table_builders` 也證明模組沒有 `json.load`／`json.loads` |
| R-22-6 清單只經 E1-2 的函式；FG-8；合成清單由 E1-3 產生 | `test_r22_4_r22_6_the_frozen_files_are_read_once_through_e1_2`（呼叫序列 `read_manifest` → `verify_freeze` → `verify_landmarks_file`；清單檔只被開啟一次）；`test_the_module_file_name_fits_fg_8`；全部的合成清單都由 `freeze.freeze` 產生（`base` fixture 與兩個測試內的凍結） |
| R-22-7 `trip_ids` 為空即拒絕；每趟的熟悉度是兩個值之一 | `test_r22_7_an_empty_research_trip_ids_is_refused_before_any_gpx`（空的表頭無法通過 E1-2，所以以替身把核對過的表頭的 `trip_ids` 換成空清單）；`test_ac1_familiarity_and_segments_are_e1_5_results_against_the_pace_trips`；`test_cl_e1_16_a_null_familiarity_writes_no_archive` |

### E-3 合成資料

- **GPX**：測試以公式產生的折線軌跡（與 `test_e1_freeze.py` 的 `_track` 同一產生方式），起點 0°N、0°E，向東約 24 km，每秒一點，時間是 2000 年的佔位時刻；寫到 pytest 的 `tmp_path`。保留行程 T201、T203 重用配速行程 2、7 的幾何（時間平移），T202 是配速行程 5 的幾何向南移 20 km（使它不熟悉）。被排除的 T301、其他角色的 T401 的 GPX 存在於同一目錄，以證明它們不被開啟或 stat。
- **行程代號**：T101～T109（配速）、T201～T203（保留）、T301、T401、T110、T204 都是捏造的，不是真實清單；沒有嘗試產生與真實保留清單雜湊相符的代號。
- **地標**：兩個捏造的名稱（「Synthetic Landmark A／B」），位置是 T201 軌跡上約 3.5 km 與 20.5 km 的點向北 30 m，`source` 是「invented for the tests」；不是公開地標，也沒有任何地名查詢。
- **凍結清單**：由 E1-3 `freeze.freeze` 以合成列（合成 GPX → `read_gpx` → `build_rows`）、合成的 repo（只有 FM-6 範圍的短字串與合成計畫）在 `tmp_path` 產生，`data_origin = synthetic`。一個 CLI 測試以本 repo 的計畫與程式指紋凍結合成列（`repo_root = REPO_ROOT`），輸出仍在 `tmp_path`。
- **AC(7) 的一個案例**在 `tmp_path` 中把合成清單的副本改標為 `real`，只為證明值是帶入的而不是固定的；該副本的內容是合成的，測試結束即刪除，沒有發布。
- diff 中沒有真實的軌跡、住家附近的座標、真實行程代號的對應或真實騎乘時間。測試中的任何數字都不是 E1 Lite 的結果。

### E-4 沒有網路請求

每個測試以 autouse fixture 把 `socket.socket` 與 `socket.create_connection` 換成會使測試失敗的函式。模組本身不匯入 `routing` 或任何網路模組。

### E-5 修改的既有測試

沒有修改任何既有測試。SPEC-B1、SPEC-R1 的既有測試（含 `test_integration_b1.py`、`test_integration_r1.py`）與 E1-2～E1-5 的測試在 E-1 中全數通過。

### E-6 高風險類別 H-2、H-3 的 self-verification（高風險 record §5 的清單；不是 audit）

**H-2**
- `git ls-files` 中沒有 `data/`、`.gpx`、`.env`（計數 0）；`experiments/freeze/` 不存在；測試後 `git status --short` 只有本 Ticket 的兩個新檔（commit 後為空）。
- 開啟範圍：只開啟保留行程與研究用配速表的配速行程（AC(3) 的 audit hook、`read_gpx` 計數器、stat spy）；未開啟的項目只以文字比較。所有拒絕都在開啟之前（每個 AC(2) 案例的開啟次數為 0）。
- 輸出位置：封存檔只寫到呼叫者提供的已存在目錄，拒絕凍結檔所在的目錄與 `experiments/freeze/`，只寫一次（`"x"` 模式；競爭寫入的測試）；整個工作目錄的前後快照只多出封存檔。
- 對外：沒有網路；標準輸出只有兩個趟數與一個雜湊；拒絕訊息、`argparse` 錯誤與開啟後的失敗訊息都經 `_no_private_text` 檢查（沒有 `trip_id`、`.gpx` 名稱、路徑、小數、日期、時刻）。
- 封存檔含 `trip_id`、私有版的 `start_time` 與子軌跡的點：依 IS-4、IS-5 它是版控外的私有檔，內容不進任何追蹤檔。腳本不判斷封存目錄是否在版控外（C-22-2）。
- 需要私有資料才能核對的項目：真實行程對照表與真實 GPX 上的行為（例如真實保留行程裁切後的長度、真實檔名的 8.3 短名稱）**NOT VERIFIED**，required authority = acceptor（RB-7）。

**H-3**
- 隔離：這是唯一會開啟保留行程的程式；IS-2 的全部檢查與 R-22-7 在開啟任何 GPX 之前；不建立、不修改任何配速表（AST＋執行期的測試）；凍結檔目錄的位元組不變。
- 陳述：模組說明與本 worklog 寫明以真實資料執行就是解封，屬 acceptor（IS-7），且在 G-13 之前不得以真實資料執行（IS-6）；合成封存檔的 `title` 標明「SYNTHETIC — not an E1 Lite result」。沒有任何結果被寫成 E1 Lite 的結果；真實執行 NOT RUN。
- 突變檢查（37 種，全部抓到）：去掉封存存在檢查、去掉封存位置檢查、以未核對的解析取代 `verify_freeze`、去掉 `verify_landmarks_file`、去掉地標檔的再雜湊、地標檔與行程對照表改用 `json.loads`、去掉 `ingest_version`／交集／`pace` 角色／雜湊／趟數／契約 1 代號的檢查、去掉 R-22-7、去掉整個 IS-3 檢查、去掉同檔檢查、去掉共用名稱檢查、去掉名稱檢查、去掉連結檢查、未開啟的項目鍵集合為空、先開啟保留行程、參考行程改為全部 `pace` 項目、保留行程的列標為 `pace`、丟掉 `route_id`、去掉列的契約 1 檢查、清單雜湊改用規則 B、`data_origin` 固定、`title` 固定、不產生路段、不存子軌跡的點、以平台換行寫出、覆寫封存檔、印出 `trip_id`、`argparse` 回顯值、錯誤訊息帶 `trip_id`、開啟後的例外不轉換、允許 `null` 熟悉度。第一輪漏網的 3 種（趟數檢查、覆寫封存檔、`null` 熟悉度）以 `test_ac2_the_manifests_holdout_count_differs_from_the_entries`、`test_ac4_an_archive_that_appears_during_the_run_is_not_overwritten`、`test_cl_e1_16_a_null_familiarity_writes_no_archive` 補上後抓到。突變腳本在 session scratchpad，不在 repo；每次執行後以 SHA-256 確認模組還原（`823014cb…3892`）。

### E-7 用語

模組說明、測試說明與本 worklog 沒有把保守估計稱為 P90、百分位數或覆蓋率（本 Ticket 不涉及保守估計）；沒有宣稱個人配速比 Google Maps 或一般導航準；100 m、50 m、3 點、50%、300 m、2 km、15 km 寫明是事前寫定、沒有驗證過的啟發式門檻，熟悉度是描述性的分層；沒有把 C2、試算或 Spike 的數字寫成 E1 Lite 的結果。

### 其他核對

- 模組檔名 `holdout_eval` 符合 FG-8；FM-6 的程式指紋範圍因此多一個檔案（凍結之前沒有影響，SPEC-E1 第 11 節）。
- 新增的兩個檔案以 LF 寫入 working tree（git 的 `core.autocrlf` 會在 checkout 時改為 CRLF；FM-6 依規則 T，不受影響）。

## 7. Concerns

| # | 內容 | 建議的 owner／authority | 是否阻擋 |
| --- | --- | --- | --- |
| **C-22-1（Q-DA-22-1）** | **已裁決（CL-E1-18）**：外形維持，空清單不合格；修正見第 10 節。原文：**地標檔的 JSON 外形沒有寫定。** RE-1 只列地標檔的欄位（名稱、緯度、經度、出處），E1-3 依 R-19-9 只以位元組雜湊、不解析它；E1-6 與 E1-7（`pace-geometry`）都必須解析它，G-10 產生它。至少有兩種合理讀法：(a) 恰有 `landmarks` 一個鍵的物件（CL-E1-4 對公開版衍生路段表的範本），(b) 物件組成的頂層清單；另外每一項的鍵集合是否封閉、出處的鍵名也未寫。兩個 Ticket 各自選擇會不一致（真實執行時 fail closed，但只在解封時才發現）。**目前實作暫定 (a)**，每項恰有 `name`、`lat`、`lon`、`source`（D-22-9），集中在 `_landmarks` 與 `LANDMARK_CONTENT` 的測試；DA 若改定外形，只需修改這兩處 | **Design Authority**（跨 Ticket 的檔案外形，與 CL-E1-4 同類）；影響 #23 與 G-10 | 是（本 Ticket 的這一部分） |
| C-22-2 | **已裁決（CL-E1-21 第 1 項）**：版控外是呼叫者的保證，腳本不以 git 判定；不需要修改。原文：「版控外」不由腳本判定：腳本拒絕凍結檔所在的目錄與 `experiments/freeze/`，但不檢查封存目錄是否被 git 忽略（例如不禁止 repo 中未忽略的目錄）。理由：IS-5 寫「呼叫者提供的版控外目錄」，IS-7 寫腳本不判斷授權；以 git 判定需要新的 tooling。若 DA 認為應由腳本判定，需另寫規則 | Design Authority（是否要求）；執行時的選擇屬 acceptor | 否 |
| C-22-3 | **已裁決（CL-E1-19）**：開封紀錄與三個失敗階段已實作（第 10 節）；之後的處置——包括任何真實執行、開啟保留行程之後沒有封存檔時是否同意第二次讀取、需要修改程式時新的凍結清單、刪除或移動兩個檔或改用另一個封存目錄、報告中沒有封存資料的保留行程部分——是 **AR-22-1～AR-22-5，全部屬 acceptor**，本 worklog 與程式都不替 acceptor 決定。原文：開啟之後的失敗（GPX 無法解析、保留行程裁切後少於 2 點使 AP-8 無法取樣、列不符契約 1）不寫封存檔，並回報「after opening GPX files」。此時保留行程已被讀過一次而沒有封存資料；Spec 沒有寫這種情形的處置（是否允許再讀一次）。真實資料上是否會發生 **NOT VERIFIED**（RB-7） | acceptor（是否允許再讀；屬「之後不再讀原始檔」的語義）；DA（若要事前規則） | 否 |
| C-22-4 | **已裁決（CL-E1-20）**：讀法正確；執行期測試依 R-22-12 補齊。原文：IS-4／AC(5) 的「不匯入」讀作模組本身（AST 對象）。`geometry` → `metrics` 會把四個建表函式匯入記憶體；本 Ticket 以執行期的測試證明它們沒有被呼叫（D-22-13）。供 Reviewer 判斷這個讀法 | Reviewer（R1 的核對範圍）；有疑義時 DA | 否 |
| C-22-5 | **已裁決（CL-E1-21 第 2 項）**：不要求，本 Ticket 不加入。原文：參考行程（配速行程）的 GPX 沒有與凍結的衍生列綁定：腳本不檢查以這些 GPX 重建的列是否等於凍結表中的列。Spec 沒有要求；若要加，可在開啟任何保留行程之前進行（D-22-7 的順序已允許） | Design Authority（是否要求） | 否 |
| C-22-6 | （DA record 第 7 節：未受派工裁決；結構以 #22 結案時的模組說明與 D-22-8 為準，有疑義 route 至 DA；D-22-8 未因本次修正改變，封存檔外另有開封紀錄）封存檔的結構（D-22-8）是 #23 的輸入；#23 的 Executor 應以本模組說明與 D-22-8 為準，或由 DA 寫定 | #23 Executor／Orchestrator | 否 |

## 8. Audit status

Formal Ticket：independent audit **required**（每票 R1；高風險 H-2、H-3，最低核對範圍依高風險 record §5）。尚未進行；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 不是 audit。

## 9. Remaining work

- Q-DA-22-1（C-22-1）待 Design Authority 裁決；裁決若改變地標檔的外形，修改 `_landmarks` 與對應測試，重跑 E-1 與突變檢查。
- 之後：R1（Orchestrator 派工）；依 findings 作 targeted correction。
- 不屬本 Ticket：以真實資料執行（解封，acceptor；G-13 之前不得執行）；封存資料中 E2 的部分（G-E2）；路線引擎時間的取得與報告（E1-7，#23）。

## 10. DA 裁決後的 targeted correction：R-22-8～R-22-13（2026-11-19）

### 10.1 輸入、契約引用與授權

- 派工：Orchestrator（run `run-20261118-oc1-run3`，事件 47 之後）以同一 Executor 續派，BASE `e3f6d13`。
- 契約：`docs/governance/records/decisions/decision-20261119-issue22-qda.md`（`sha256sum` 重算為 `015f8331f59207521cede25f3b7c4f23676a631a489a5a5a544e65e875e0241f`，等於派工內容所述的值）全文；`derivation-spec-e1.md` 第 13 節「續七」的 CL-E1-18～CL-E1-21（與 record 一致）。要求 R-22-8～R-22-13 全部 MUST。
- 可以修改的檔案：`experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py`、本 worklog。沒有修改其他檔案。

### 10.2 Binding

- 同一 assignment：agentId `a8b81ab96546ec8aa`（`gov-executor`）。自行觀測（`ebf86b2` 之後、寫本節之前）：(`claude-opus-5-5`, `high`) 163 則，集合只有一個元素。**這是自我觀測，不是派工者的核對。**
- 沒有使用 bounded assignments，沒有派工任何 subagent。

### 10.3 各項的處理（實作 commit `ebf86b2`）

| 要求 | 處理 |
| --- | --- |
| R-22-8 | `_landmarks`：在既有檢查之外拒絕空清單（`landmarks`，開啟任何 GPX 之前）。「provisional（Q-DA-22-1）」字樣去掉，`LANDMARKS_KEY`、`LANDMARK_KEYS` 的註解與函式說明改為引用 CL-E1-18；說明寫明 `source` 只檢查、不使用也不複製 |
| R-22-9 | `LANDMARK_CONTENT` 擴充為 28 個拒絕案例，每例經 `refused()`（GPX 開啟次數 0、封存檔與開封紀錄都不存在）；新增端點座標與整數座標的接受案例（兩種清單順序，結果相同）。「頂層多一個鍵」改用非空的 `landmarks` |
| R-22-10 | 開封紀錄、IS-2 對兩個檔的存在檢查、三個失敗階段（`HoldoutRefused.stage`、`STAGE_TEXT`）、不刪除不改寫（D-22-11 的新寫法）。模組說明同步更新：寫明之後的處置屬 acceptor，沒有任何「刪除後重跑」的說法 |
| R-22-11 | 新增 (a)～(e) 的測試；依 record 修改兩個既有斷言：快照斷言（只多出封存檔 → 封存檔與開封紀錄兩個檔），`test_ac6_a_failure_after_opening_writes_no_archive_and_says_so` 的第二次 `main`（原本再次開啟 GPX、又在開啟之後失敗 → 現在在開啟任何 GPX 之前被拒絕，開封紀錄位元組不變） |
| R-22-12 | `test_ac5_a_run_calls_no_pace_table_builder` 改為以物件身分替換 `sys.modules` 中所有模組的綁定（`_replace_builders`），斷言五處（`moto_copilot.pace`、`moto_copilot.pace.table`、`metrics`、`geometry`、`holdout_eval`）的替換數等於實際存在的綁定數（`pace` 與 `pace.table` 各 4），且替身從未被呼叫（記錄呼叫的清單為空，所以即使呼叫被 `except` 吞掉也會被發現）。AST 測試維持。行為不改 |
| R-22-13 | 本節；D-22-9、D-22-11、D-22-13 與 C-22-1～C-22-6 已就地更新（第 4、7 節） |

**其他既有測試的修改（E-5）**，都是 CL-E1-19 的直接後果，沒有弱化斷言：
- `refused()`：另斷言 `stage == "before_gpx"` 與開封紀錄不存在（或位元組不變）——是加強。
- `test_ac4_an_archive_that_appears_during_the_run_is_not_overwritten`、`test_cl_e1_16_a_null_familiarity_writes_no_archive`、`test_ac6_rows_that_break_contract_1_write_no_archive`：`opened is True` 改為更精確的 `stage == "holdout_opened"`，並加上「開封紀錄存在」。
- `test_ac4_a_second_run_is_refused_before_any_gpx_and_the_archive_is_unchanged`：`opened is False` 改為 `stage == "before_gpx"`。
- `test_ac6_a_refusal_on_the_command_line_shows_no_private_value`：標準錯誤的開頭改為新的階段文字。
- `test_ac7_data_origin_comes_from_the_manifest`：原本在同一封存目錄刪除封存檔後再執行；在 CL-E1-19 之下這會被開封紀錄拒絕，而且「刪除後重跑」的做法與 AR-22-4 相違。改為在另一份獨立的合成工作目錄（各自的封存目錄）執行改標為 `real` 的副本，斷言不變並另核對開封紀錄的 `data_origin`。
- `test_ac1_familiarity_and_segments_are_e1_5_results_against_the_pace_trips`：加上「地標的 `source` 文字不在封存檔中」。

### 10.4 R-22-8～R-22-12 對測試（E-2 的追加；全部 PASS，於 `ebf86b2`）

| 要求 | 測試 |
| --- | --- |
| R-22-8 空清單、去掉暫定 | `test_ac2_r22_5_landmark_content_is_checked_before_any_gpx[empty_array]`；程式碼中沒有 `provisional`（grep） |
| R-22-9 拒絕案例 | `test_ac2_r22_5_landmark_content_is_checked_before_any_gpx`（28 案例：`top_level_array`、`no_landmarks_key`、`landmarks_not_an_array`、`extra_top_key`、`empty_array`、`item_not_an_object`、`item_extra_key`、`item_missing_key`、`name_empty`、`name_not_text`、`name_twice`、`source_empty`、`source_not_text`、`lat_text`、`lon_text`、`lat_bool`、`lon_bool`、`lat_null`、`lon_null`、`lat_above_90`、`lat_below_minus_90`、`lon_above_180`、`lon_below_minus_180`、`overflowing_number`（`1e999`）、`nan_literal`、`duplicate_top_key`、`duplicate_item_key`、`bom`） |
| R-22-9 接受案例 | `test_r22_9_landmarks_at_the_coordinate_end_points_and_with_integers_are_accepted`（`lat = 90`、`lon = -180`、`lat = -90.0`、`lon = 180.0`、整數 `0`；兩種順序結果相同） |
| R-22-10 (a) 開封紀錄的時點、內容、寫入方式 | `test_r22_11a_a_successful_run_leaves_the_opened_record_and_the_archive`；`test_r22_11a_the_opened_record_is_written_before_the_first_holdout_gpx`（每次讀配速行程時開封紀錄不存在、每次讀保留行程時已存在） |
| R-22-10 (b) 兩個檔的存在檢查 | `test_ac2_the_archive_exists_already`；`test_r22_11b_an_opened_record_alone_refuses_before_any_gpx` |
| R-22-10 (c) 三個階段、CLI 的文字 | `test_r22_10_the_stage_is_one_of_three_and_the_messages_name_no_deletion`；`before_gpx`：`refused()` 的全部案例、`test_r22_11b_*`；`pace_only`：`test_r22_11c_*`、`test_r22_11e_*`；`holdout_opened`：`test_r22_11d_*`、`test_ac6_a_failure_after_opening_writes_no_archive_and_says_so` |
| R-22-10 (d) 不刪除、不改寫 | `test_r22_10_the_stage_is_one_of_three_and_the_messages_name_no_deletion`（模組原始碼沒有刪除、移動、改名、截斷的呼叫；階段文字不含 delete／remove）；`test_r22_11b`、`test_r22_11d`、`test_r22_11e` 的位元組不變斷言 |
| R-22-11 (a) | `test_r22_11a_a_successful_run_leaves_the_opened_record_and_the_archive`；`test_ac5_the_frozen_folders_keep_their_content_and_bytes`（快照恰多兩個檔） |
| R-22-11 (b) | `test_r22_11b_an_opened_record_alone_refuses_before_any_gpx`（API 與 CLI） |
| R-22-11 (c) | `test_r22_11c_an_unreadable_pace_gpx_fails_with_no_holdout_gpx_opened`（audit hook 與 `read_gpx` 計數器都沒有保留行程；API 與 CLI） |
| R-22-11 (d) | `test_r22_11d_a_failure_after_opening_holdout_gpx_keeps_the_opened_record_and_blocks_a_rerun`（三種原因：`unreadable_holdout_gpx`、`rows_break_contract_1`、`archive_write_failure`；每種之後以同一組參數再執行 API 與 CLI，都在開啟任何 GPX 之前被拒絕，開封紀錄位元組不變）；`test_ac6_a_failure_after_opening_writes_no_archive_and_says_so`（依 record 修改） |
| R-22-11 (e) | `test_r22_11e_an_opened_record_that_cannot_be_written_opens_no_holdout_gpx` |
| R-22-12 | `test_ac5_a_run_calls_no_pace_table_builder`（`_replace_builders`）；AST：`test_ac5_the_module_neither_imports_nor_calls_the_pace_table_builders` |

### 10.5 E-1 pytest（subject `ebf86b2`）

指令：`.venv/Scripts/python.exe -m pytest -q`（repo 根目錄；執行時 working tree 等於之後 commit 的 `ebf86b2`）。完整輸出：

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
........................................................................ [ 22%]
........................................................................ [ 24%]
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
........................................................................ [ 52%]
........................................................................ [ 54%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 70%]
........................................................................ [ 72%]
........................................................................ [ 74%]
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
....................................                                     [100%]
3564 passed in 106.01s (0:01:46)
```

全數通過；輸出中沒有 xfail 或 skipped。本 Ticket 的檔案單獨執行：`131 passed`。commit 後 `git status --short` 為空；`git ls-files` 中沒有 `data/`、`.gpx`、`.env`（計數 0）；`experiments/freeze/` 不存在。

### 10.6 突變檢查（E-6 的追加；R-22-13）

第二輪 51 種突變（第一輪的 37 種依新結構更新後重跑，加上 14 種新的），**全部被測試抓到**。R-22-13 指定的七種都在內：接受空的地標清單、不寫開封紀錄、IS-2 不檢查開封紀錄、在開封紀錄之前開啟保留行程、失敗時刪除開封紀錄、把「開啟了保留行程」標成「只開啟了配速行程」、執行期測試只替換部分綁定（對測試檔的突變：只替換 `moto_copilot.pace.table`，被替換數的斷言抓到）。其他新增的：地標項目的鍵集合開放、座標接受字串、範圍不含端點、配速階段的失敗標成「開啟了保留行程」、開封紀錄缺 `manifest_sha256`、開封紀錄寫入失敗之後照常開啟保留行程、CLI 不寫階段、經 `moto_copilot.pace` 套件命名空間的間接呼叫（以 `getattr` 繞過 AST，並以 `try/except` 吞掉例外：由執行期測試的呼叫紀錄抓到）。突變腳本在 session scratchpad，不在 repo；每種突變後還原，結束時以 SHA-256 確認兩個檔案還原（`holdout_eval.py` `778e3c312525…`、`test_e1_holdout_eval.py` `7818f48d41f3…`，即 commit 的內容）。

### 10.7 H-2／H-3 的追加（self-verification，不是 audit）

- H-3（隔離）：保留行程只在開封紀錄寫出之後開啟（`test_r22_11a_the_opened_record_is_written_before_the_first_holdout_gpx`）；開封紀錄或封存檔存在時不開啟任何 GPX；開啟保留行程之後的失敗，以同一封存目錄再執行在開啟任何 GPX 之前被拒絕。腳本無法阻擋改用另一個封存目錄（CL-E1-19 第 6 項），那屬 acceptor（AR-22-4）。「不呼叫」以物件身分對整次執行證明（CL-E1-20）。
- H-2：開封紀錄不含 `trip_id`、座標、檔名、路徑或行程時間（`_no_private_text` 檢查，只有本次執行的 `created_at`）；只用 LF；只寫到封存目錄（快照）。地標的 `source` 不進封存檔。真實資料上的行為 **NOT VERIFIED**（RB-7，acceptor）；真實執行 **NOT RUN**。
- E-7 用語：沒有變化；說明文字沒有暗示可以刪除開封紀錄後重跑，也沒有替 acceptor 決定第二次讀取。

### 10.8 Artifacts

| 檔案 | 狀態 | Commit |
| --- | --- | --- |
| `experiments/e1_lite/holdout_eval.py` | 修改 | `ebf86b2` |
| `tests/test_e1_holdout_eval.py` | 修改 | `ebf86b2` |
| `docs/governance/records/worklog/issue-22.md` | 修改（本節與第 4、7 節的就地更新，record-only） | 另一個 commit |

### 10.9 Concerns 與剩餘工作

- 新的 concern：沒有需要 DA 的新疑義。
- C-22-6 維持（#23 以模組說明與 D-22-8 讀取封存檔；封存目錄中另有開封紀錄，R-23-17 已寫明它不是封存檔）。
- AR-22-1～AR-22-5：acceptor（C-22-3）。
- 剩餘：R1（Orchestrator 依 Bindings 第 3.7 節派工）；依 findings 作 targeted correction。不屬本 Ticket：真實執行（解封，acceptor；G-13 之前不得執行）、G-10（地標檔的產生，acceptor）、E2 的封存部分、#23。

## 11. Cycle 1 R1 的 R1-22-01：停在 `NEEDS_DA`（Q-DA-22-2，2026-11-19）

### 11.1 輸入與 binding

- 派工：Orchestrator 以同一 Executor 續派 targeted correction，BASE `b421fa0`。R1 record `docs/governance/records/audit/issue-22-c1-r1.md`（Codex，`Verdict: BLOCKING`）只有 R1-22-01（Medium，blocking）。派工寫明：不得修改 E1-2；若修正需要改 E1-2，或做法（例如先寫暫存檔再以不覆寫的方式發布、失敗時清除暫存檔）可能與 CL-E1-19「不刪除、移動或改寫」或 R-22-1 衝突而無法確定，停下 return `NEEDS_DA`。
- Binding：同一 assignment，agentId `a8b81ab96546ec8aa`（`gov-executor`）；自行觀測見回報。沒有使用 bounded assignments。

### 11.2 Finding 的核對

以閱讀原始碼確認（沒有執行 R1 的探測腳本；它是合成的，但結論由程式碼即可確定）：`holdout_eval.py` 以 `fm.write_text_once(archive_path, …)` 直接寫最終路徑；`freeze_manifest.py` 第 919–920 行 `Path(path).open("xb")` 之後 `handle.write(data)`，寫入中途（或 flush／close 時）失敗會留下最終路徑上的部分檔案。`_archive_write_failure` 測試在呼叫真正的 writer 之前就拋錯，沒有涵蓋這個分支。**R1-22-01 成立**；先前的陳述「`archive_write_failure` 之後封存檔不存在」只對那種替身成立。

### 11.3 為什麼停下：CL-E1-19 第 (4) 項的兩句在這個失敗上互相牽制

CL-E1-19 (4)：「不寫出部分的封存檔，不自動重試；腳本從不刪除、移動或改寫兩個檔」。R-22-11 (d)：封存檔寫入失敗之後「開封紀錄存在、封存檔不存在」。寫入在最終路徑上中途失敗時，要讓最終路徑上沒有部分封存檔，只能（i）事後刪除或截斷它，或（ii）根本不在最終路徑上寫，而是先寫到另一個名稱再發布。兩者都碰到「刪除、移動或改寫」，而這一句的對象（「兩個檔」）是否包含暫存檔、發布是否算「移動」，契約沒有寫。E1-2 已結案，不得修改。

| 候選 | 做法 | 衝突點 |
| --- | --- | --- |
| A（建議） | 在封存目錄以 create-only 寫暫存檔（例如 `e1-holdout-archive.json.partial`；UTF-8、只用 LF、`allow_nan=False`），write、flush、`fsync`、close 都成功之後，以 `os.link(暫存檔, 最終路徑)` 發布（最終路徑存在時失敗，不覆寫；在 NTFS 與 POSIX 上都是一步完成），再移除暫存檔的名稱（位元組留在最終路徑，hard link 回到 1）。任何一步失敗：最終路徑不存在，移除暫存檔（只動暫存檔，不動開封紀錄或任何已存在的封存檔），回報 `holdout_opened`。IS-2 另在暫存檔存在時拒絕（它表示之前開啟過保留行程）。暫存檔的移除本身失敗時，CLI 如實寫明「部分的暫存檔可能留在封存目錄」 | (1) 移除暫存檔（成功與失敗兩條路徑）與以 link 發布，是否屬於 CL-E1-19 (4) 禁止的「刪除、移動」——禁止的對象若只是開封紀錄與最終封存檔，A 就符合；若涵蓋「任何封存內容的檔案」，A 不符合。(2) 封存檔不再經 E1-2 的 `write_text_once` 寫出（R-22-1 只要求 UTF-8、只用 LF，沒有指定函式；位元組只寫一次）。(3) 移除暫存檔失敗時仍可能在另一個名稱留下部分內容 |
| A′ | 同 A，但從不移除暫存檔：失敗時暫存檔留著（最終路徑不存在），成功時暫存檔與最終封存檔是同一份位元組的兩個名稱 | 不刪除任何檔，但失敗時封存目錄中留下部分內容（是否算「寫出部分的封存檔」）；成功時多一個名稱、hard link 為 2，下游的 IS-3 類檢查與 E1-7 的讀法要另定 |
| B | 照現行直接寫最終路徑，失敗時刪除或截斷最終路徑的部分檔 | 直接違反「從不刪除……改寫兩個檔」 |
| C | 照現行，失敗時保留部分檔，只把訊息改成「部分封存檔可能存在」 | 違反「不寫出部分的封存檔」與 R-22-11 (d)；R1 明寫不可只改訊息 |
| D | 修改 E1-2 `write_text_once` 為原子發布 | E1-2 已結案；派工禁止 |

另一個相關的點：R-22-10 (d) 的測試 `test_r22_10_the_stage_is_one_of_three_and_the_messages_name_no_deletion` 以「模組原始碼沒有刪除、移動、改名的呼叫」證明不刪除不改寫；A 需要 `os.link` 與移除暫存檔名稱，這個測試要改為「只對暫存檔名稱」的證明。這也取決於 DA 對 (4) 的讀法。

### 11.4 Q-DA-22-2（route 至 Design Authority）

CL-E1-19 (4) 的「腳本從不刪除、移動或改寫兩個檔」，對象是否只限開封紀錄 `e1-holdout-opened.json` 與最終的 `e1-holdout-archive.json`，從而允許候選 A：封存位元組先寫到封存目錄中的 create-only 暫存檔，完整寫入之後以不覆寫的 hard link 發布到最終名稱，再移除暫存檔名稱；任何一步失敗時最終名稱不存在、移除暫存檔、開封紀錄保留？若不允許，R1-22-01 要求的「不留下部分封存檔」要以什麼方式達成（A′ 或其他），以及暫存檔殘留時 IS-2 與 CLI 的規則。

### 11.5 狀態與 evidence

- 沒有修改 `holdout_eval.py`、`tests/test_e1_holdout_eval.py` 或任何其他程式；本節是唯一的變更（record-only commit）。沒有執行 pytest（程式沒有改變；上一次的全套結果是第 10.5 節的 `3564 passed`，subject `ebf86b2`）。
- 沒有讀取、列出或搜尋 `data/`；沒有執行 `experiments/` 下任何腳本；沒有網路；沒有 push。
- 剩餘：DA 裁決 Q-DA-22-2 之後，依裁決實作與測試（經過真正的 writer、在部分位元組已寫入後故障；核對開封紀錄保留、最終封存狀態、CLI 陳述、同參數 API／CLI 重跑的 GPX 開啟次數為 0），重跑突變與全套 pytest。

## 12. R1-22-01 的修正：R-22-14～R-22-18（CL-E1-22，2026-11-19）

### 12.1 輸入、契約引用與 binding

- 派工：Orchestrator 以同一 Executor 續派，BASE `6629bdd`。契約：`docs/governance/records/decisions/decision-20261119-issue22-qda2.md`（`sha256sum` 重算為 `a5d3deaa31127a3eb1bd5d67a8bf9eddf2fc8494d16ef4dcd6e81a613011227b`，等於派工內容所述的值）第 3、4 節，與 `derivation-spec-e1.md` 第 13 節的 CL-E1-22。**Q-DA-22-2（第 11 節）已裁決**：CL-E1-19 第 4 項的「兩個檔」只指兩個最終名稱；採用候選 A，並延伸到開封紀錄。
- 可以修改的檔案：`experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py`、本 worklog。沒有修改 `freeze_manifest.py`（E1-2）或其他檔案。
- Binding：同一 assignment，agentId `a8b81ab96546ec8aa`（`gov-executor`）；自行觀測（`5bca393` 之後、寫本節之前）：(`claude-opus-5-5`, `high`) 224 則，集合只有一個元素。**這是自我觀測，不是派工者的核對。** 沒有使用 bounded assignments。

### 12.2 實作（commit `5bca393`）

| 要求 | 處理 |
| --- | --- |
| R-22-14 發布 | 私有的 `_publish(final, text)`：文字（`_json_text`：`sort_keys`、緊湊分隔、`allow_nan=False`、`ensure_ascii=False`、一個 LF 結尾）含 CR 時在建立任何檔案之前失敗；以 `"xb"` 建立 `<最終名稱>.partial`，write、flush、`os.fsync`、close；全部成功後 `os.link(暫存名稱, 最終名稱)`（最終名稱存在時 `FileExistsError`，不覆寫；不使用 rename／replace／move／複製）；移除暫存名稱（`_remove_staging`：只接受以 `.partial` 結尾的名稱，`os.unlink`）；以 E1-2 `rule_b_file_sha256` 從最終名稱讀回並與寫入位元組的 `rule_b_sha256` 比較。開封紀錄與封存檔都經它；開封紀錄的發布在開啟任何保留行程之前，兼作 hard link 能力的檢查。印出的封存檔 SHA-256 是讀回的值。`write_text_once` 在本模組不再使用 |
| R-22-14 失敗的陳述 | `HoldoutRefused` 加上 `notes`（固定的片語）；`stage_text(error)` 產生標準錯誤的開頭：階段＋封存目錄的狀態（`STAGE_PREFIX` 取代 `STAGE_TEXT`）。開封紀錄：寫入／link 失敗 → 「no opened record was written」（暫存名稱移除失敗時另加「the opened record's staging file may remain in the archive folder」）；最終名稱已出現 → 「an opened record exists that this run did not write, and it was not changed」；讀回不符 → 「the opened record was written but does not verify, and it was not changed」；link 成功但暫存名稱移除失敗 → 不開啟保留行程，「the opened record was written, but its staging name was not removed」。階段都是 `pace_only`。封存檔：寫入／link 失敗 → `write_failed`「no archive was written」；最終名稱已出現 → `archive_name_exists`「an archive name exists that this run did not write, and it was not changed」；讀回不符 → `archive_mismatch`「the archive was written but does not verify, and it was not changed」；暫存名稱移除失敗時另加「a partial staging file of the archive may remain in the archive folder」；全部另加「the opened record stays in the archive folder」，階段 `holdout_opened`。封存檔發布成功、只有暫存名稱移除失敗：成功，結束碼 0，標準輸出不變，標準錯誤一行「warning: the archive's staging name was not removed」（`HoldoutResult.archive_staging_left`）。不重試，不刪除、不改寫最終名稱；所有片語都只陳述事實，不建議刪除、清除或再執行（AR-22-1～AR-22-5） |
| R-22-15 IS-2 | `_check_archive_location` 依序檢查 `e1-holdout-archive.json`（`archive_exists`）、`e1-holdout-opened.json`（`holdout_already_opened`）、`e1-holdout-archive.json.partial`（`archive_staging_exists`）、`e1-holdout-opened.json.partial`（`opened_staging_exists`），以 `lexists`；任一存在即在開啟任何 GPX 之前拒絕；不清除 |
| 說明 | 模組說明、`HoldoutRefused` 的說明更新；D-22-11 的「以 `write_text_once` 寫出」由本列取代（CL-E1-22 §3.5 第 4 項），其他內容不變；D-22-8 的封存檔結構不變 |

### 12.3 R-22-16、R-22-17 對測試（E-2 的追加；全部 PASS，於 `5bca393`）

故障都經過真正的寫入路徑：替換 `Path.open` 對暫存名稱 `"xb"` 回傳的 handle（寫入 128 bytes 並 flush 後拋 ENOSPC；或全部寫入後 flush／close 失敗），替換 `os.fsync`（真正 fsync 之後拋錯）、`os.link`、`os.unlink`；與 R1 的探測同一層級。

| 要求 | 測試 |
| --- | --- |
| R-22-16 (a)(b) | `test_r22_16ab_an_archive_staging_fault_leaves_no_archive_and_blocks_a_rerun[write]`、`[flush]`、`[fsync]`、`[close]`：移除暫存名稱時它的大小是 128（`write`）或完整長度（其他），之後最終封存檔與暫存名稱都不存在，開封紀錄存在；CLI 的陳述；之後以同參數 API 與 CLI 再執行，GPX 開啟次數 0、封存目錄位元組不變（`_rerun_is_refused`） |
| R-22-16 (c) | `test_r22_16c_an_archive_link_failure[unsupported-…]`、`[appears-…]`（最終名稱在 IS-2 之後出現：位元組不變，CLI 寫明不是本次執行寫出的） |
| R-22-16 (d) | `test_r22_16d_an_archive_write_failure_whose_staging_cannot_be_removed`（暫存檔留下 128 bytes，CLI 寫明；再執行被拒絕） |
| R-22-16 (e) | `test_r22_16e_an_archive_published_whose_staging_cannot_be_removed_is_a_success`（結束碼 0，標準輸出與成功時相同，標準錯誤恰為警告一行，封存檔可以嚴格解析、雜湊等於印出的值） |
| R-22-16 (f) | `test_r22_16f_an_opened_record_publication_failure_opens_no_holdout_gpx[partial_write]`、`[partial_write_staging_left]`、`[link_unsupported]`、`[staging_not_removed]`：沒有保留行程 GPX 被開啟（audit hook 與計數器），只讀了 9 個配速行程，階段 `pace_only`；前兩例與 link 不支援時沒有最終開封紀錄 |
| R-22-16 (g) | `test_r22_16g_an_archive_that_does_not_verify_after_publication`（以替身使讀回的雜湊不同：最終名稱不動、可解析，CLI 依 §3.3 第 3 項） |
| R-22-16「已開啟保留行程」的再執行 | 上列每個封存檔案例都經 `_rerun_is_refused`（API 與 CLI，GPX 開啟次數 0）；`test_r22_11d_…[archive_write_failure]` 改為經過真正的寫入路徑（128 bytes 後 ENOSPC），並斷言暫存檔確實寫入 128 bytes、之後被移除 |
| R-22-17 (a) | `test_r22_17a_a_success_leaves_two_final_names_with_one_link_each`（恰兩個最終名稱、沒有 `.partial`、`st_nlink == 1`、只用 LF；事件順序 fsync → link 開封紀錄 → fsync → link 封存檔；印出的雜湊等於規則 B） |
| R-22-17 (b) | `test_r22_17b_each_of_the_four_names_alone_refuses_before_any_gpx`（四個參數化案例；API 與 CLI；位元組不變；沒有清除） |
| R-22-17 (c) | `test_r22_17c_deletion_only_touches_staging_names_and_final_names_are_only_linked`（AST：沒有 `os.rename`、`os.replace`、`os.remove`、`shutil`、`truncate`；唯一的 `os.unlink` 在 `_remove_staging` 中、唯一的 `os.link` 在 `_publish` 中、沒有 `Path.unlink`。執行期：移除只有兩個 `.partial` 名稱、link 只建立兩個最終名稱、audit hook 顯示最終名稱從未以寫入／附加／更新模式開啟）；取代原 `…no_deletion` 的證明。`test_r22_10_the_stage_is_one_of_three_and_the_texts_suggest_nothing` 改為核對 `STAGE_PREFIX` 與所有片語不含刪除、清除、再執行之類的建議 |

**既有測試的修改（E-5）**：`test_ac4_an_archive_that_appears_during_the_run_is_not_overwritten` 的原因由 `write_failed` 改為更精確的 `archive_name_exists`，並加上「暫存名稱已移除」；`refused()` 另斷言兩個暫存名稱不存在（加強）；`_archive_write_failure` 由「在呼叫 writer 之前拋錯」改為經過真正的寫入路徑（R-22-16 取代 R-22-11 (d) 的該案例）；`test_r22_10_…` 依 R-22-17 (c) 改寫。沒有弱化任何斷言。

### 12.4 E-1 pytest（subject `5bca393`）

指令：`.venv/Scripts/python.exe -m pytest -q`（repo 根目錄；執行時 working tree 等於之後 commit 的 `5bca393`）。完整輸出：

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
........................................................................ [ 22%]
........................................................................ [ 24%]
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
........................................................................ [ 52%]
........................................................................ [ 54%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 70%]
........................................................................ [ 72%]
........................................................................ [ 74%]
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
.......................................................                  [100%]
3583 passed in 143.15s (0:02:23)
```

全數通過；輸出中沒有 xfail 或 skipped。本 Ticket 的檔案單獨執行：`150 passed`。commit 後 `git status --short` 為空；`git ls-files` 中沒有 `data/`、`.gpx`、`.env`（計數 0）；`experiments/freeze/` 不存在。

### 12.5 突變檢查（E-6 的追加；R-22-18）

第三輪 67 種（第二輪的 51 種中 43 種依新結構原樣重跑，8 種依新程式改寫，加上 24 種新的）。**66 種被抓到**。R-22-18 指定的每一種都被抓到：直接寫最終名稱（封存檔）；以 `os.replace` 發布；以 `os.rename` 發布；失敗時不移除暫存名稱（寫入失敗、link 失敗、發布後三處各一）；IS-2 不檢查 `.partial`（兩個名稱各一）；暫存檔殘留時訊息仍說沒有殘留（封存檔、開封紀錄各一）；開封紀錄不經暫存檔；省略 `fsync`；發布後不核對雜湊。其他新增：成功但暫存名稱殘留時不印警告、開封紀錄暫存名稱沒有移除仍開啟保留行程、最終名稱已存在被報成「沒有寫出封存檔」、移除也碰到最終名稱、暫存檔以會覆寫的模式開啟、不寫開封紀錄、在開封紀錄之前開啟保留行程、失敗時刪除開封紀錄、開封紀錄失敗後照常開啟保留行程、CLI 不寫階段。

第一次執行時漏網 2 種，各補一個測試後抓到：開封紀錄寫入失敗而暫存名稱也無法移除時的陳述（補 `test_r22_16f_…[partial_write_staging_left]`）；R-22-11 (d) 的封存檔案例若改回「在 writer 之前拋錯」（補「暫存檔確實寫入 128 bytes」的斷言；誠實的這個測試突變被抓到，`1 failed`）。

唯一沒有被抓到的是對測試的突變「在 writer 之前拋錯，同時偽造暫存檔大小的證據（回傳 `[128]`）」：它連證據也偽造，依構造不會被該測試抓到。經過真正 writer 的覆蓋另由 R-22-16 (a)(b) 提供，那裡的大小是在移除當下從真正的暫存檔讀出。突變腳本在 session scratchpad，不在 repo；結束時以 SHA-256 確認兩個檔案還原（`holdout_eval.py` `63d942b38e8b…`、`test_e1_holdout_eval.py` `bb8e41dac769…`，即 commit 的內容）。

### 12.6 H-2／H-3 的追加（self-verification，不是 audit）

- H-3：最終封存檔名稱下任何時候都不會出現不完整的位元組（只經 `os.link` 由完整、已 fsync 的暫存檔建立，之後讀回核對）；寫入失敗時最終名稱不存在。開封紀錄同樣。四個名稱任一存在即在開啟任何 GPX 之前拒絕，殘留不清除；之後的處置屬 acceptor（AR-22-1、AR-22-2、AR-22-4；`decision-20261119-issue22-qda2.md` §4.4）。
- H-2：封存檔的暫存檔含私有資料，只在版控外的封存目錄中（CL-E1-21）；殘留時由 acceptor 處置（RB-7）。訊息不印任何檔名或路徑（`_no_private_text`）。真實資料上的行為（真實檔案系統的 hard link 支援、fsync 行為）**NOT VERIFIED**（RB-7，acceptor）；真實執行 **NOT RUN**。

### 12.7 Concerns 與剩餘工作

- Q-DA-22-2：**已裁決（CL-E1-22）**。R1-22-01：修正對照 R-22-14～R-22-17（第 12.2、12.3 節），待 R2 closure review。
- 新的 concern：沒有需要 DA 的新疑義。一項說明（不阻擋）：`os.fsync` 只對暫存檔本身；封存目錄的目錄項目沒有 fsync（Windows 沒有對目錄 fsync 的標準做法，CL-E1-22 也沒有要求）。程序在 link 之後被強制中斷時，可能留下暫存名稱（IS-2 會拒絕再執行）；這屬 acceptor 的殘留處置（§4.4）。Owner：Reviewer 知悉。
- C-22-6 維持；AR-22-1～AR-22-5：acceptor。
- 剩餘：R2 closure review（Orchestrator 派工）。

## 13. Cycle 2 的 targeted rework：R2-22-01 與 R-22-19～R-22-21（2026-11-19）

### 13.1 輸入、契約引用與 binding

- 派工：Orchestrator 依 FA 授權的 cycle 2，以同一 Executor 續派，BASE `8db6066`。
- 依據（全文閱讀）：R2 `docs/governance/records/audit/issue-22-c1-r2.md`（blocking **R2-22-01**）；Alternate `docs/governance/records/audit/issue-22-c1-alt.md`（`UNRESOLVED (R2-22-01)`，implementation defect，含非有限數的同類入口；O-ALT-22-01）；FA ruling `docs/governance/records/decisions/ruling-20261119-issue22-c1.md`（`sha256sum` `de81f081c48958c9e400412986dbcd104f34bcfc0ba444fdb377b24603490223`；第 3.2 節的結果 1～4、封閉檔案清單、closure 證據 1～8）；DA `docs/governance/records/decisions/decision-20261119-issue22-qda3.md`（`sha256sum` 重算為 `da254ddf07628987e8dcdb3782cef1bfe9e9bd1bfc72cb46d3cb624a2a12b349`，等於派工內容所述的值）與 `derivation-spec-e1.md` 第 13 節的 **CL-E1-23**。分支 (b)：rework＝R2-22-01＋R-22-19～R-22-21。**Q-DA-22-3 已裁決（CL-E1-23）。**
- 可以修改的檔案（FA 封閉清單）：`experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py`、本 worklog。E1-2、`geometry.py` 與其他既有模組沒有修改。
- **R2-22-01 成立**（以閱讀 `5bca393` 確認）：兩個發布點以 `_publish(path, _json_text(...))` 呼叫，`_json_text` 的 `json.dumps`（`allow_nan=False` 的 `ValueError`、`TypeError`）與 `_publish` 內第一行的 `text.encode("utf-8")`（`UnicodeEncodeError`）都在 `except _PublishError` 之外。我在 cycle 1 的 `5bca393` 把原本的 `except (OSError, ValueError, TypeError)` 縮成 `except _PublishError`，引入了這個缺陷；第 12 節「每一個失敗都屬三個階段之一」的陳述對 `5bca393` 不成立。
- Binding：同一 assignment，agentId `a8b81ab96546ec8aa`（`gov-executor`）；自行觀測（`fd3cec9` 之後、寫本節之前）：(`claude-opus-5-5`, `high`) 265 則，集合只有一個元素。**這是自我觀測，不是派工者的核對。** 沒有使用 bounded assignments。

### 13.2 實作（commit `fd3cec9`）

| 要求 | 處理 |
| --- | --- |
| R2-22-01，FA 結果 1（封存檔的發布點） | 新的 `_encoded(obj)`＝`_json_text(obj)`（含 CR 時 `ValueError`）再 `encode("utf-8")`；`_publish` 改為接受位元組。封存檔的發布點把 `_encoded(archive)` 與 `_publish` 放在同一個 `try`，捕捉 `(_PublishError, *CONTENT_ERRORS)`（`CONTENT_ERRORS`＝`ValueError`（含 `UnicodeEncodeError`）、`TypeError`、`RecursionError`、`OverflowError`）；文字失敗視為 `write`：`write_failed`、stage `holdout_opened`、notes「no archive was written」，CLI 另加「the opened record stays in the archive folder」。文字失敗時沒有建立任何檔案（暫存名稱與最終名稱都不存在），開封紀錄不動 |
| R2-22-01，FA 結果 2（開封紀錄的發布點） | 同一做法：`_encoded({"format": …, **common})` 與 `_publish` 在同一個 `try`；文字失敗為 `opened_record_failed`、stage `pace_only`、notes「no opened record was written」；沒有開啟任何保留行程 |
| 例外的屬性不含值（FA 結果 1、2） | 兩個發布點與下一列的 safety net 都在 `except` 區塊之外拋出 `HoldoutRefused`，所以 `__context__` 與 `__cause__` 都是 `None`；原本的 `UnicodeEncodeError`（其 `object` 含整份文字，Alternate 第 5.2 節）不被保留 |
| FA 第 3.2 節結果 4（`evaluate` 中其他不帶階段的路徑） | `evaluate` 改為薄的外層：呼叫 `_evaluate(progress, …)`，`progress[0]` 在開啟配速行程之前設為 `pace_only`、在第一次嘗試開啟保留行程之前設為 `holdout_opened`。任何沒有被轉成 `HoldoutRefused` 的例外，以 `unexpected_failure`、當時的階段、只有型別名稱的訊息拋出（notes：`pace_only`「no opened record was written」，`holdout_opened`「no archive was written」）。涵蓋例如 `_check_rows` 未列入的例外型別、開啟前檢查中意外的例外。`main` 的通用分支（`failed (<type>)`）因此不再由 `evaluate` 的失敗觸發 |
| R-22-19（CL-E1-23） | `_has_surrogate(text)`：以碼位判定（`0xD800 <= ord(ch) <= 0xDFFF`），不依賴任何 codec 或 Python 版本；`_landmarks` 對每項的 `name` 與 `source` 檢查，不合格時 `landmarks`、開啟任何 GPX 之前、訊息不含值；不論該地標是否會被路段用到。配成對的 escape 已由 `parse_strict_json` 合成一個 scalar value，合格。說明引用 CL-E1-23 |
| 陳述更正（FA 實質改變第 3 項） | 模組說明：發布一段寫明序列化與 UTF-8 編碼在發布點的同一個 guard 內；「Every failure belongs to one of three stages」一段加上「其他種類的失敗以當時的階段回報，不會以裸的例外離開」；CL-E1-23 一句加入 IS-2 的地標檔說明。`_PublishError` 說明的「or the text itself」改為「the bytes contain a CR」（文字的序列化與編碼失敗不在 `_PublishError` 中，而在發布點捕捉）。D-22-11 與第 12.2 節中「每一個失敗都有階段」的陳述在 `fd3cec9` 上成立 |

### 13.3 測試（E-2 的追加；全部 PASS，於 `fd3cec9`）

失敗都由模組自己呼叫的 `json.dumps` 或 `str.encode` 實際拋出：以替換上游的計算結果或 `read_manifest` 的回傳值（`dataclasses.replace`），把非有限數或含未配對代理字元的字串放進要寫的內容；另以包裝（呼叫真正的函式並記錄它拋出的例外型別）證明是 `_encoded`／`json.dumps` 自己拋出的。沒有在 `_publish` 或 `_json_text` 的呼叫點拋出替身例外。

| 要求 | 測試 |
| --- | --- |
| FA closure 證據第 1 項（依 DA record §4 改為拒絕測試）；R-22-20 拒絕案例 | `test_r22_20_a_landmark_string_with_a_surrogate_is_refused_before_any_gpx[name_lone_high_surrogate]`、`[name_lone_low_surrogate]`、`[source_lone_surrogate]`：地標檔是純 ASCII（JSON escape），E1-3 凍結它、`parse_strict_json` 接受它；以 E1-5 證明兩個地標都在 T201 會選出的路段上；API 經 `refused()`（GPX 開啟 0 次、沒有開封紀錄、沒有封存檔、沒有暫存名稱）；CLI 標準錯誤為「refused (no GPX file was opened)」、不含名稱或代理字元 |
| R-22-20 接受案例 | `test_r22_20_paired_escapes_and_non_ascii_names_are_accepted`（`\ud83d\ude00` 的配對 escape 與中文的合成名稱；兩者都進入 T201 路段的 `from`／`to`，封存檔可以嚴格解析） |
| FA closure 證據第 2 項（`allow_nan=False` 入口），結果 1 | `test_r2_22_01_an_archive_content_that_cannot_be_written_fails_with_the_holdout_stage[nonfinite_number]`（`overlap` 的真實結果加上 `n_near = NaN`；`json.dumps` 拋 `ValueError`）；另一例 `[unencodable_string]`（真實的路段選取結果把 `to` 換成含 `\ud800` 的合成名稱；`str.encode` 拋 `UnicodeEncodeError`）。每例：`HoldoutRefused`、`holdout_opened`、`write_failed`、notes 恰為「no archive was written」、`__context__`／`__cause__` 為 `None`、訊息不含值；最終封存檔與兩個暫存名稱都不存在、開封紀錄存在；接著同參數 API 與 CLI 再執行在開啟任何 GPX 之前拒絕（GPX 開啟 0 次、位元組不變）；另一份獨立工作目錄以 CLI 執行同一故障，標準錯誤為「failed after opening holdout GPX files (no archive was written; the opened record stays in the archive folder): … (write_failed)」，沒有 `failed (`、沒有值 |
| FA closure 證據第 3 項（開封紀錄的發布點），結果 2 | `test_r2_22_01_an_opened_record_content_that_cannot_be_written_opens_no_holdout_gpx[unencodable_string]`（`manifest_sha256` 換成含未配對代理字元的字串）、`[nonfinite_number]`（換成 `inf`）：API 與 CLI 各一次；`pace_only`、`opened_record_failed`、notes「no opened record was written」、沒有 context；只讀了 9 個配速行程，audit hook 沒有任何保留行程 GPX；封存目錄為空；CLI 標準錯誤為「refused after opening pace GPX files only (no holdout GPX file was opened; no opened record was written)」 |
| FA 結果 4（其他路徑） | `test_r2_22_01_any_other_failure_leaves_with_the_stage_reached[before_gpx]`、`[pace_only]`、`[holdout_opened]`（以替身拋出含路徑、代號與小數的 `RuntimeError`：訊息只有型別名稱，階段與 notes 正確，沒有 context；CLI 不出現 `failed (`）。這三例的替身只用於 safety net，不是 closure 證據第 1～3 項 |
| FA closure 證據第 4 項 | 既有測試全數保留並通過；本 cycle 沒有修改任何既有測試的斷言（只在測試檔的說明加上 cycle 2 的引用）。R1-22-01 的回歸測試（R-22-16、R-22-17）照舊通過 |

### 13.4 E-1 pytest（subject `fd3cec9`）

指令：`.venv/Scripts/python.exe -m pytest -q`（repo 根目錄；執行時 working tree 等於之後 commit 的 `fd3cec9`）。完整輸出：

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
........................................................................ [ 22%]
........................................................................ [ 24%]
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
........................................................................ [ 52%]
........................................................................ [ 54%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 70%]
........................................................................ [ 72%]
........................................................................ [ 74%]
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
..................................................................       [100%]
3594 passed in 78.60s (0:01:18)
```

全數通過；輸出中沒有 xfail 或 skipped。本 Ticket 的檔案單獨執行：`161 passed`。commit 後 `git status --short` 為空；`git ls-files` 中沒有 `data/`、`.gpx`、`.env`（計數 0）；`experiments/freeze/` 不存在。

### 13.5 突變檢查（E-6；FA closure 證據第 5 項、R-22-21）

第四輪 81 種（第三輪的 67 種依新結構重跑，其中 8 種的樣式依新程式改寫，加上 14 種新的）。**80 種被抓到。**
- FA 指定的三種都被抓到：封存檔發布點恢復為只捕捉 `_PublishError`；開封紀錄發布點恢復為只捕捉 `_PublishError`；封存檔發布點的文字失敗被標成 `pace_only`。
- DA 指定的三種都被抓到：去掉代理碼位的檢查；只檢查 `name` 不檢查 `source`；把配成對的 escape（大於 U+FFFF 的 scalar value）也拒絕。
- 其他新增的都被抓到：序列化移到封存檔／開封紀錄的 guard 之外（cycle 1 的缺陷形狀，各一）；去掉 safety net；safety net 保留原例外為 context；封存檔發布點以 `from None` 在 `except` 內拋出（保留 context）；階段沒有前進到 `holdout_opened`；階段沒有前進到 `pace_only`；文字允許非有限數。
- 唯一沒有被抓到的仍是第 12.5 節記載的測試突變「在 writer 之前拋錯，同時偽造暫存檔大小的證據」，依構造不會被抓到；誠實的版本被抓到。
- 突變腳本在 session scratchpad，不在 repo；結束時以 SHA-256 確認兩個檔案還原（`holdout_eval.py` `3504e167a9ad…`、`test_e1_holdout_eval.py` `9e7b863b271b…`，即 `fd3cec9` 的內容）。

### 13.6 E-3、E-4、E-7 與 H-2／H-3 的追加（self-verification，不是 audit）

- E-3：代理字元的地標名稱與出處（`Synthetic Landmark \ud800` 等）、配對 escape 的名稱與中文名稱，都是捏造的合成值，位置沿用既有的合成地標；非有限數與代理字元的內容替換只在 pytest 的工作目錄中。沒有真實資料。
- E-4：沒有網路（既有的 autouse fixture）。E-7：用語沒有變化。
- H-3：保留行程被嘗試開啟之後，任何失敗都以 `holdout_opened` 回報、開封紀錄保留、同參數再執行在開啟任何 GPX 之前被拒絕；開啟前可判定的地標字串失敗移到開啟前（CL-E1-23），不會白白用掉保留行程的讀取。
- H-2：例外的訊息與屬性不含任何值（沒有 context）；CLI 不印值、路徑、檔名或 `trip_id`。真實地標檔是否符合 CL-E1-23、真實資料能否使非有限數進入封存內容 **NOT VERIFIED**（RB-7、G-10，acceptor）；真實執行 **NOT RUN**。只在 Python 3.11.2 執行。

### 13.7 Concerns 與剩餘工作

- 新的 concern：沒有需要 DA 的新疑義。
- 說明（不阻擋）：safety net 的 `unexpected_failure` 只報型別名稱；這是 FA 第 3.2 節第 4 項所允許、在封閉清單內的 HOW，是否充分由 cycle 2 的 R1 判定。
- C-R2-22-01（目錄 fsync）：不在本次 rework 範圍（FA 第 3.6 節），維持 R2 的 non-blocking disposition。C-22-6 維持。AR-22-1～AR-22-5：acceptor。
- 剩餘：cycle 2 的 R1（完整 independent audit；Orchestrator 派工）。

## 14. Closure 前的紀錄更新（P8，record-only，2026-11-19）

本節只記錄歷程與狀態，不是結案宣告；Ticket 的 closure 由 Orchestrator 依 orch-default §7 判定。既有各節不改。

### 14.1 Audit 與裁決歷程

| # | 事件 | 紀錄 | 結果 |
| --- | --- | --- | --- |
| 1 | 實作 `f81e7be`；Executor 回報 `NEEDS_DA`（Q-DA-22-1，地標檔的外形） | 本 worklog 第 1～9 節 | — |
| 2 | DA 裁決 Q-DA-22-1 與 C-22-2～C-22-5 | `decision-20261119-issue22-qda.md`；CL-E1-18～CL-E1-21 | R-22-8～R-22-13 → 修正 `ebf86b2`（第 10 節） |
| 3 | Cycle 1 R1 | `audit/issue-22-c1-r1.md` | `BLOCKING`：R1-22-01（寫入中途失敗留下部分封存檔） |
| 4 | Executor 回報 `NEEDS_DA`（Q-DA-22-2，CL-E1-19 第 4 項的範圍） | 第 11 節 | — |
| 5 | DA 裁決 Q-DA-22-2 | `decision-20261119-issue22-qda2.md`；CL-E1-22 | R-22-14～R-22-18 → 修正 `5bca393`（第 12 節） |
| 6 | Cycle 1 R2 | `audit/issue-22-c1-r2.md` | `BLOCKING`：R2-22-01（發布點的序列化／UTF-8 編碼失敗失去階段）；R1-22-01 RESOLVED；C-R2-22-01 non-blocking |
| 7 | Cycle 1 Alternate Review | `audit/issue-22-c1-alt.md` | `UNRESOLVED (R2-22-01)`；O-ALT-22-01 route 至 DA |
| 8 | Final Adjudication | `decisions/ruling-20261119-issue22-c1.md` | R2-22-01 要求 targeted rework，授權 cycle 2（自 R1 起）；Q-DA-22-3 先於 rework |
| 9 | DA 裁決 Q-DA-22-3 | `decision-20261119-issue22-qda3.md`；CL-E1-23 | FA 分支 (b)：R-22-19～R-22-21 併入 cycle 2 |
| 10 | Cycle 2 rework `fd3cec9` | 第 13 節 | — |
| 11 | Cycle 2 R1 | `audit/issue-22-c2-r1.md`（subject `6034aaf`；run record 事件 58） | **`Verdict: PASS`**：R1-22-01、R2-22-01 RESOLVED 且未復發；沒有新 finding |

### 14.2 最終的實作 commits 與受審 subject

- 觸及兩個受審檔案（`experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py`）的 implementation commits 只有四個：`f81e7be`（初始實作）、`ebf86b2`（CL-E1-18～CL-E1-21）、`5bca393`（CL-E1-22，R1-22-01）、`fd3cec9`（cycle 2：R2-22-01、CL-E1-23）。其他 commits 只改 `docs/governance/records/**`。
- 最終 audit subject：`6034aaf`（cycle 2 R1 的受審 HEAD）。`fd3cec9..6034aaf` 之間沒有程式或測試的變更（R1 record 第 2 節以 `git diff --exit-code` 核對）。最後一次全套 pytest 是第 13.4 節的 `3594 passed`（subject `fd3cec9`）。

### 14.3 Concerns 的最終狀態

| # | 最終狀態 |
| --- | --- |
| C-22-1（Q-DA-22-1，地標檔外形） | 已裁決：CL-E1-18（`decision-20261119-issue22-qda.md`）；實作於 `ebf86b2`，字串的補充 CL-E1-23 於 `fd3cec9` |
| C-22-2（版控外） | 已裁決：CL-E1-21 第 1 項（呼叫者的保證），不需修改 |
| C-22-3（開啟之後的失敗） | 已裁決：CL-E1-19（開封紀錄、三個階段），之後由 CL-E1-22 延伸；後續處置 AR-22-1～AR-22-5 屬 acceptor |
| C-22-4（IS-4「不匯入也不呼叫」的範圍） | 已裁決：CL-E1-20；執行期測試依 R-22-12 補齊 |
| C-22-5（參考 GPX 與凍結列的核對） | 已裁決：CL-E1-21 第 2 項，不要求 |
| C-22-6（封存檔結構是 #23 的輸入） | 交 #23（Executor／Orchestrator 以模組說明與 D-22-8 為輸入契約承接；R1 record 第 7 節記為 non-blocking tracked item） |
| 第 13.7 節 `unexpected_failure` 只報型別名稱 | cycle 2 R1 判定充分（帶 stage、固定 notes 與 reason；R1 record 第 7 節，非 finding） |
| C-R2-22-01（目錄 fsync） | tracked operational limitation（R2 record 第 7 節；FA ruling 第 3.6 節；cycle 2 R1 沿用）；本 Ticket 不修改 |

### 14.4 留下的 tracked items

| 項目 | Owner／authority |
| --- | --- |
| AR-22-1～AR-22-5：任何真實執行與再次執行、保留行程開啟之後的第二次讀取、讀取之後修改程式或發布新的凍結清單、刪除或移動最終名稱或殘留暫存名稱、改用另一個封存目錄、沒有封存檔時報告的處置 | acceptor |
| NV-2（cycle 2 R1）：真實資料上的行為 **NOT VERIFIED**（真實 GPX、角色與保留清單雜湊、真實地標是否符合 CL-E1-23、真實檔名與短名稱、封存目錄的版控外性、hard link／fsync／crash 行為）；E1 Lite **NOT RUN**；G-10（地標檔）、G-13（E2 的封存部分）、W-E1-RUN | acceptor（RB-7、OC-1 §4.2） |
| NV-3（cycle 2 R1）：Executor 各輪突變檢查的腳本與輸出在 session scratchpad，不在 repo；R1 已自行重現 FA／DA 指定的突變 | Executor 的 self-verification 紀錄（第 6、10.6、12.5、13.5 節） |
| NV-4（cycle 2 R1）：SPEC-E1 的整合、#23 對同一組地標案例的一致性、`report` 對封存檔的使用、Spec 層級的 AB closure 與 phase acceptance | SPEC-E1 Spec Integration Audit／DA |

### 14.5 執行紀錄

只修改本 worklog（record-only commit）；沒有修改程式、測試或其他紀錄；沒有執行 pytest；沒有讀取、列出或搜尋 `data/`；沒有執行 `experiments/` 下任何腳本；沒有網路；沒有 push。
