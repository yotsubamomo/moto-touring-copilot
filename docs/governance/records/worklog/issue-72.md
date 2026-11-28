# Worklog — Issue #72（DOC-5）：`DESIGN.md` §11 Results 與 §12 Limitations——E1 Lite 的結果與新的限制

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-5（GitHub Issue #72），SPEC-DOC v2 第一部分的 Ticket（`docs/governance/records/decisions/derivation-spec-doc.md` §15.3；W-DOC-FINAL），cycle 1 |
| Lane | Formal（同一 derivation 的 §15.1；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 257 是本次派工；與 DOC-6（#73）並行，同一個 checkout。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**、**H-2**（§15.3 DOC-5 列的標示；第 0 節）。FM-6 不觸及 |
| 狀態 | cycle 1：`DESIGN.md` 的修改 commit `63335d5` 完成：**DONE_WITH_CONCERNS**（第 12 節；C-1、C-2 交 Orchestrator，C-3 交 DA） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `b4ed9c6`（`b4ed9c6d5a5779243dcc5c4439fc88e28a01a83f`）；開始時 `git status --short` 只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage），`DESIGN.md` 與 HEAD 相同（SHA-256 `ffb4edf6…aebd`） |
| 受審 subject | `DESIGN.md` 的 commit **`63335d5`**（`63335d5387b8a4741fd82fae5d9d7610fd06f70f`，parent `b4ed9c6`）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 0. 高風險類別（`decision-20261117-high-risk-categories.md` §4；開始時依 derivation 的標示記錄，結案前以最終 diff 重新判定）

| 類別 | 判定 | 依據（該 record 第 3 節的判定項目） |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 3.1 的各項都不符合：沒有讀 `.env` 或環境變數中的憑證，沒有網路、API 或 LLM 呼叫，沒有支出；文件的新文字沒有提到金鑰的處理 |
| H-2 私有騎乘資料與位置 | **涉及**（§15.3 的標示） | 3.2：§11 引用的 E1 Lite 數字是由私有 GPX 導出的彙總數字；只能逐字引用已追蹤、acceptor 以 D-11、D-16 授權進 git 的公開結果表（`experiments/e1_lite/results/`），不得加入座標、行程代號、騎乘日期時間或私有路徑（§15.2「隱私」；WD-6） |
| H-3 實驗與宣稱的誠信 | **涉及**（§15.3 的標示） | 3.3 第 3 項：§11 寫入 E1 Lite「已正式執行」與結果、E2「NOT RUN」的陳述；第 4 項：§11、§12 的宣稱涉及保守估計與百分位數、降雨機率門檻與官方警特報、與 Google Maps 的比較、啟發式門檻的驗證狀態、模擬與真實資料的標示 |
| H-4 決策關卡的 fail-closed 語義 | **不涉及** | 3.4 的各項都是程式的新增或修改；本 Ticket 沒有修改任何程式 |

結案前以最終 diff（`git diff b4ed9c6 63335d5`：只有 `DESIGN.md` 的 §11、§12 與 Change Log 一列，第 9.2 節）重新判定：與開始時相同，沒有涉及未記錄的類別。

**紀錄的時點**：本 worklog 在 `DESIGN.md` 的 commit 之後、同一個 session 中寫成（中間沒有中斷）；第 0 節的「開始時」判定取自派工與 §15.3 的標示，工作中沒有改變。

## 1. Contract reference

契約鏈：OC-1 → SPEC-DOC v2（v1＋§15）→ Issue #72。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show b4ed9c6:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-DOC v2，`docs/governance/records/decisions/derivation-spec-doc.md`（v1 的 §5 DD-DOC-1～DD-DOC-5、ST-\*、WD-\*，§6.0 的共通規則，§14 的 CL-DOC-1～7；v2 的 §15.1～§15.7；§15 由 `c91eb00` 加入） | `7338a7bac64ac43d1d2e1ec6de06d17876fa2f721583157cf6623918e8ed2c66` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3、4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #72：§6.0＋§15.2＋§15.3 的 DOC-5 表＋引用行 | Body UTF-8 SHA-256 `d60e00b3ff9f5b8d40d8fad4a9037ace59faa6abaf63026b7e7ca7eaaa14772f`（派工與 run record 第 4 節所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub 呼叫），以 derivation §6.0、§15.2、§15.3 的原文工作 |

適用於 DOC-5 的契約內容：§15.3 的 DOC-5 列（區段、範圍 (1)、(2)、AC(1)～(5)、H-3、H-2）；§15.2 的全部共通規則；§6.0 的禁令、不得修改的位置、E-1～E-8；§5.2 的 ST-\*；§5.3 的 DD-DOC-4（保留的文字）；§5.6 的 WD-1、WD-2、WD-6；§14 的 CL-DOC-2（E-4 的第三類）。

**E1 Lite 的資料來源**（§15.2）：`experiments/e1_lite/results/final/e1-results.md`（`20a251c2…bcc6`）、`final/e1-results.json`（`6d37d54f…1fc9`）、`pace_only/e1-results.md`（`6fe08cbe…23ef6`）、`pace_only/e1-results.json`（`da77e64e…e0f9`）；四個值與 W-E1-RUN worklog 第 3.1 節的 S4、S6 相同。另讀 W-E1-RUN 的 `decision-20261128-w-e1-run.md`、worklog `20261128-e1-run.md`、audit `20261128-e1-run-c1-r1.md`，與 `experiments/e1_lite/ANALYSIS_PLAN.md`（`E1-AP-v1`）的 AP-2～AP-10。

**派工的追加限制**：只改 `DESIGN.md` 的 §11、§12、Change Log 一列與本 worklog；DOC-6 同時在同一個 checkout 修改其他區段與 `README.md`；E1 Lite 的數字附對照表；E2 列不寫任何 E2 的數字或結論；§12 的六類新列；用語規則（違反即 blocking）；不寫座標、行程代號、騎乘日期；不讀、不列出、不搜尋 `data/`，不讀 `.env`；搜尋都指定明確的路徑；沒有網路、API、LLM 或 GitHub 寫入；`DESIGN.md` 與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a7cf3ec13b5d05659`（`agent-a7cf3ec13b5d05659.meta.json`：`agentType` 是 `gov-executor`，`pickedEffortModel` 是 `claude-opus-5-5`，description「Executor: DOC-5 (#72)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 之前觀測到 {(`claude-opus-5-5`, `high`): 111 則}，只有一個元素，等於事件 257 的 mapping。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

- **修改**：`DESIGN.md` 的 §11（第 1392～1522 行，`63335d5`）、§12（第 1523～1581 行）、§13 Change Log 表尾一列（第 1628 行）。
- **沒有修改**：`DESIGN.md` 的其他位置（第 9.1 節：`## 11.` 之前的全部位元組相同，`### 13.1` 之後相同，Change Log 既有各列相同）；`README.md`；程式、測試、`experiments/`（含四份結果檔與 FM-6）、`docs/` 的其他檔（本 worklog 除外）、run record、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、GitHub Issue。
- **排除**（§15.3、§15.4）：E2 的任何數字與結論（DOC-8）；§9.7、§6.2、§10 等現況區段（DOC-6）；§3、§4.3、§8（DOC-7）；介面的說明文字（TI-SRC-HORIZON 的介面部分，C-3）。

## 4. Work performed

1. 讀 `gov-executor` 的指示；Bindings m9（檔首、第 2.5、2.6、3、4、5、7 節）；治理本文 §3.5、§3.7、§3.8；Implementation Profile §3～§5、§9；`decision-20261117-high-risk-categories.md` 第 3.3～5 節；`derivation-spec-doc.md` 全文（v1 第 1～14 節與 v2 §15）；`issue-64.md`（格式）與 `20261128-rte-town-convert.md` 第 0 節（H-1～H-4 紀錄的格式）；W-E1-RUN 的 decision、worklog 與 audit；四份結果檔全文；`ANALYSIS_PLAN.md` 的 AP-2～AP-10；`DESIGN.md` §6.2、§11、§12、§13 的 Change Log 表；§12 新列的來源 record（第 8 節的「依據」欄）。
2. 以 scratchpad 的腳本 `apply_doc5.py`（SHA-256 `134ab506814903537e96f000855f848da7529f895547fbebef98490d168a9bdc`）由 HEAD 的 `DESIGN.md` 產生新版本：只替換 `## 11.` 到 `**技術檢查（不是 E1 Lite／E2 的結果）。**` 之間的文字、§12 六列的狀態子句與六列新列、Change Log 表尾一列；E1 Lite 的表格列由腳本從 `final/e1-results.md` **逐字複製**（不重打）。寫入前確認工作目錄的 `DESIGN.md` 與 HEAD 位元相同（DOC-6 尚未修改），之後以產生的檔取代。
3. Self-verification（第 9 節）：保留區塊的 SHA-256、範圍、數字的逐字與 JSON 一致性、E2 的數字、用語掃描（E-4）、私有資料掃描（E-6）、讀取 `DESIGN.md` 的測試、契約 CLI。
4. 本機 commit `63335d5`（只有 `DESIGN.md`），之後本 worklog 的 record-only commit。

## 5. AC 與共通規則的判定

| 條款 | 內容 | 證據 | 判定 |
| --- | --- | --- | --- |
| DOC-5 AC(1) | §11 的每個數字都能在兩個結果檔中逐字找到；對照表 | 第 6 節：74 列表格列逐字等於 `final/e1-results.md` 的列（腳本比對，0 列不符），其中配速行程的 55 列也逐字等於 `pace_only/e1-results.md`；文中的數字（第 6.2 節）逐字對應結果檔的行；另以 JSON 核對每一格（第 6.3 節） | 成立 |
| DOC-5 AC(2) | §15.2 的用語全部成立 | 第 7 節的逐條核對；第 9.5 節的 E-4 掃描 | 成立 |
| DOC-5 AC(3) | §11 沒有任何 E2 的數字 | E2 列的數字只有識別碼（`D-9`、`CL-E2-16`、`E2-AP-v3`、`D-7`、record 檔名的日期、§6.3、§9.7）；§11 的其他段落沒有提到 E2 的數值（第 9.4 節） | 成立 |
| DOC-5 AC(4) | §12 的新列各有依據（紀錄路徑） | 第 8 節的變更表 N-1～N-6；每列的「對策」欄寫出 record 路徑 | 成立 |
| DOC-5 AC(5) | `git diff` 只含 §11、§12 與 Change Log 的一列 | 第 9.2 節：10 個 hunk，都在舊檔第 1394～1454 行（§11、§12）與第 1515 行之後的一列（Change Log 表尾） | 成立 |
| §15.3 範圍 (1) | E1 Lite 列改為已正式執行；結果摘要（配速行程的留一趟與保留行程分開，各層的 MAE、MAPE、平均帶符號誤差、偏樂觀的趟數、比較與不比較的趟數與原因）；H1 照結果檔；路線引擎欄只涵蓋公開地標之間的路段；引用兩個結果檔與 W-E1-RUN 的 worklog 與 audit；E2 列 NOT RUN 加第一階段凍結的一句；技術檢查的表不改 | `DESIGN.md` 第 1398、1399、1403～1508 行；技術檢查段落的 SHA-256 不變（第 9.1 節） | 成立（D-72-2、D-72-3 的讀法） |
| §15.3 範圍 (2) | §12 新列：TI-SRC-HORIZON、TI-S2-ROUTE-WORDING、SPEC-WX 的對應參數、南投縣的核對、模擬天氣的一般說明、E1 Lite 結果檔 Notes 中的限制；既有的列不刪改，只更新狀態 | 第 8 節 N-1～N-6、U-1～U-6；§12 舊表 48 列都還在，6 列只改狀態子句，新表 54 列 | 成立 |
| §15.2 E1 Lite 的數字 | 只取自結果檔、逐字、寫出路徑；不另算、不改位數、不合併；少於 3 趟的格只列趟數；開發的數字與描述性結果分開；H1 只照結果檔與 `E1-AP-v1` | 第 6 節；保留行程的少於 3 趟的格照原列「(counts only, AP-9)」；熟悉、不熟悉兩層只寫趟數 | 成立 |
| §15.2 隱私 | 不含座標、行程代號、私有路徑、騎乘日期時間 | 第 9.6 節：新增的 108 行沒有座標樣式、`data/private`、`data/bmw`、`.gpx`、`trip_id`、ISO 日期時間；新增行中的日期只有 2026-11-15、2026-11-20、2026-11-28（檢查、凍結與正式執行的日期，不是騎乘日期）；沒有寫入凍結清單的 `created_at` | 成立 |
| §15.2 保留的文字（DD-DOC-4） | Algorithm 1 與 Mermaid 區塊位元相同；§13.1～§13.5 不改 | 第 9.1 節 | 成立 |
| §15.2 How to Run | 本 Ticket 沒有 How to Run 的區段 | — | 不適用 |
| §6.0 E-1 | pytest 與讀取文件的測試 | §15.2：完整 pytest 不需要；派工指定執行讀取 `DESIGN.md` 的測試：第 9.3 節 `1754 passed` | 成立（範圍依 §15.2 與派工） |
| §6.0 E-3 | 變更表 | 第 8 節 | 成立 |
| §6.0 E-4 | 用語掃描，每一筆命中都分類 | 第 9.5 節 | 成立 |
| §6.0 E-5 | 範圍與保留文字的 SHA-256 | 第 9.1、9.2 節 | 成立 |
| §6.0 E-6 | 私有資料與憑證 | 第 9.6 節；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` → 0 | 成立 |
| §6.0 E-7 | H-2、H-3 的 self-verification | 第 9.7 節 | 成立 |
| §6.0 E-8 | 沒有 LLM 呼叫、支出與網路 | 第 9.8 節 | 成立 |

## 6. E1 Lite 數字的對照表

### 6.1 表格列（74 列）

`DESIGN.md` 的每一列資料與結果檔的那一行**逐字相同**（整行字串比對）。Markdown 的 MAE 以分鐘、兩位小數寫出，JSON 以秒記錄；第 6.3 節的核對只用來確認兩者一致，文件中沒有寫入任何由 JSON 換算的數字。「—」：保留行程的列只在 `final` 中。

| `DESIGN.md` 行（`63335d5`） | 資料集／層 | 比較／組／模型 | `final/e1-results.md` 行 | `pace_only/e1-results.md` 行 | `final/e1-results.json` 欄位（`mae_s`、`mape_pct`、`mean_signed_error_pct`、`n_optimistic`；組的 `n_trips`） |
| ---: | --- | --- | ---: | ---: | --- |
| 1413 | pace_loo／all | moving／all／M1 | 33 | 33 | `pace_loo.summary.layers.all.comparisons.moving.all.models.m1` |
| 1414 | pace_loo／all | moving／all／B0 | 34 | 34 | `pace_loo.summary.layers.all.comparisons.moving.all.models.b0` |
| 1415 | pace_loo／all | moving／C1／M1 | 35 | 35 | `pace_loo.summary.layers.all.comparisons.moving.C1.models.m1` |
| 1416 | pace_loo／all | moving／C1／B0 | 36 | 36 | `pace_loo.summary.layers.all.comparisons.moving.C1.models.b0` |
| 1417 | pace_loo／all | moving／C2+C3／M1 | 37 | 37 | `pace_loo.summary.layers.all.comparisons.moving.C2+C3.models.m1` |
| 1418 | pace_loo／all | moving／C2+C3／B0 | 38 | 38 | `pace_loo.summary.layers.all.comparisons.moving.C2+C3.models.b0` |
| 1419 | pace_loo／all | moving／C2／M1 | 39 | 39 | `pace_loo.summary.layers.all.comparisons.moving.C2.models.m1` |
| 1420 | pace_loo／all | moving／C2／B0 | 40 | 40 | `pace_loo.summary.layers.all.comparisons.moving.C2.models.b0` |
| 1421 | pace_loo／all | moving／C3／M1 | 41 | 41 | `pace_loo.summary.layers.all.comparisons.moving.C3.models.m1` |
| 1422 | pace_loo／all | moving／C3／B0 | 42 | 42 | `pace_loo.summary.layers.all.comparisons.moving.C3.models.b0` |
| 1423 | pace_loo／all | ride／all／M1 | 43 | 43 | `pace_loo.summary.layers.all.comparisons.ride.all.models.m1` |
| 1424 | pace_loo／all | ride／all／B1 | 44 | 44 | `pace_loo.summary.layers.all.comparisons.ride.all.models.b1` |
| 1425 | pace_loo／all | ride／all／R | 45 | 45 | `pace_loo.summary.layers.all.comparisons.ride.all.models.r` |
| 1426 | pace_loo／all | ride／C1／M1 | 46 | 46 | `pace_loo.summary.layers.all.comparisons.ride.C1.models.m1` |
| 1427 | pace_loo／all | ride／C1／B1 | 47 | 47 | `pace_loo.summary.layers.all.comparisons.ride.C1.models.b1` |
| 1428 | pace_loo／all | ride／C1／R | 48 | 48 | `pace_loo.summary.layers.all.comparisons.ride.C1.models.r` |
| 1429 | pace_loo／all | ride／C2+C3／M1 | 49 | 49 | `pace_loo.summary.layers.all.comparisons.ride.C2+C3.models.m1` |
| 1430 | pace_loo／all | ride／C2+C3／B1 | 50 | 50 | `pace_loo.summary.layers.all.comparisons.ride.C2+C3.models.b1` |
| 1431 | pace_loo／all | ride／C2+C3／R | 51 | 51 | `pace_loo.summary.layers.all.comparisons.ride.C2+C3.models.r` |
| 1432 | pace_loo／all | ride／C2／M1 | 52 | 52 | `pace_loo.summary.layers.all.comparisons.ride.C2.models.m1` |
| 1433 | pace_loo／all | ride／C2／B1 | 53 | 53 | `pace_loo.summary.layers.all.comparisons.ride.C2.models.b1` |
| 1434 | pace_loo／all | ride／C2／R | 54 | 54 | `pace_loo.summary.layers.all.comparisons.ride.C2.models.r` |
| 1435 | pace_loo／all | ride／C3／M1 | 55 | 55 | `pace_loo.summary.layers.all.comparisons.ride.C3.models.m1` |
| 1436 | pace_loo／all | ride／C3／B1 | 56 | 56 | `pace_loo.summary.layers.all.comparisons.ride.C3.models.b1` |
| 1437 | pace_loo／all | ride／C3／R | 57 | 57 | `pace_loo.summary.layers.all.comparisons.ride.C3.models.r` |
| 1443 | pace_loo／familiar | moving／all／M1 | 66 | 66 | `pace_loo.summary.layers.familiar.comparisons.moving.all.models.m1` |
| 1444 | pace_loo／familiar | moving／all／B0 | 67 | 67 | `pace_loo.summary.layers.familiar.comparisons.moving.all.models.b0` |
| 1445 | pace_loo／familiar | moving／C1／M1 | 68 | 68 | `pace_loo.summary.layers.familiar.comparisons.moving.C1.models.m1` |
| 1446 | pace_loo／familiar | moving／C1／B0 | 69 | 69 | `pace_loo.summary.layers.familiar.comparisons.moving.C1.models.b0` |
| 1447 | pace_loo／familiar | moving／C2+C3／M1 | 70 | 70 | `pace_loo.summary.layers.familiar.comparisons.moving.C2+C3.models.m1` |
| 1448 | pace_loo／familiar | moving／C2+C3／B0 | 71 | 71 | `pace_loo.summary.layers.familiar.comparisons.moving.C2+C3.models.b0` |
| 1449 | pace_loo／familiar | ride／all／M1 | 76 | 76 | `pace_loo.summary.layers.familiar.comparisons.ride.all.models.m1` |
| 1450 | pace_loo／familiar | ride／all／B1 | 77 | 77 | `pace_loo.summary.layers.familiar.comparisons.ride.all.models.b1` |
| 1451 | pace_loo／familiar | ride／all／R | 78 | 78 | `pace_loo.summary.layers.familiar.comparisons.ride.all.models.r` |
| 1452 | pace_loo／familiar | ride／C1／M1 | 79 | 79 | `pace_loo.summary.layers.familiar.comparisons.ride.C1.models.m1` |
| 1453 | pace_loo／familiar | ride／C1／B1 | 80 | 80 | `pace_loo.summary.layers.familiar.comparisons.ride.C1.models.b1` |
| 1454 | pace_loo／familiar | ride／C1／R | 81 | 81 | `pace_loo.summary.layers.familiar.comparisons.ride.C1.models.r` |
| 1455 | pace_loo／familiar | ride／C2+C3／M1 | 82 | 82 | `pace_loo.summary.layers.familiar.comparisons.ride.C2+C3.models.m1` |
| 1456 | pace_loo／familiar | ride／C2+C3／B1 | 83 | 83 | `pace_loo.summary.layers.familiar.comparisons.ride.C2+C3.models.b1` |
| 1457 | pace_loo／familiar | ride／C2+C3／R | 84 | 84 | `pace_loo.summary.layers.familiar.comparisons.ride.C2+C3.models.r` |
| 1463 | pace_loo／unfamiliar | moving／all／M1 | 99 | 99 | `pace_loo.summary.layers.unfamiliar.comparisons.moving.all.models.m1` |
| 1464 | pace_loo／unfamiliar | moving／all／B0 | 100 | 100 | `pace_loo.summary.layers.unfamiliar.comparisons.moving.all.models.b0` |
| 1465 | pace_loo／unfamiliar | moving／C1／M1 | 101 | 101 | `pace_loo.summary.layers.unfamiliar.comparisons.moving.C1.models.m1` |
| 1466 | pace_loo／unfamiliar | moving／C1／B0 | 102 | 102 | `pace_loo.summary.layers.unfamiliar.comparisons.moving.C1.models.b0` |
| 1467 | pace_loo／unfamiliar | moving／C2+C3／M1 | 103 | 103 | `pace_loo.summary.layers.unfamiliar.comparisons.moving.C2+C3.models.m1` |
| 1468 | pace_loo／unfamiliar | moving／C2+C3／B0 | 104 | 104 | `pace_loo.summary.layers.unfamiliar.comparisons.moving.C2+C3.models.b0` |
| 1469 | pace_loo／unfamiliar | ride／all／M1 | 109 | 109 | `pace_loo.summary.layers.unfamiliar.comparisons.ride.all.models.m1` |
| 1470 | pace_loo／unfamiliar | ride／all／B1 | 110 | 110 | `pace_loo.summary.layers.unfamiliar.comparisons.ride.all.models.b1` |
| 1471 | pace_loo／unfamiliar | ride／all／R | 111 | 111 | `pace_loo.summary.layers.unfamiliar.comparisons.ride.all.models.r` |
| 1472 | pace_loo／unfamiliar | ride／C1／M1 | 112 | 112 | `pace_loo.summary.layers.unfamiliar.comparisons.ride.C1.models.m1` |
| 1473 | pace_loo／unfamiliar | ride／C1／B1 | 113 | 113 | `pace_loo.summary.layers.unfamiliar.comparisons.ride.C1.models.b1` |
| 1474 | pace_loo／unfamiliar | ride／C1／R | 114 | 114 | `pace_loo.summary.layers.unfamiliar.comparisons.ride.C1.models.r` |
| 1475 | pace_loo／unfamiliar | ride／C2+C3／M1 | 115 | 115 | `pace_loo.summary.layers.unfamiliar.comparisons.ride.C2+C3.models.m1` |
| 1476 | pace_loo／unfamiliar | ride／C2+C3／B1 | 116 | 116 | `pace_loo.summary.layers.unfamiliar.comparisons.ride.C2+C3.models.b1` |
| 1477 | pace_loo／unfamiliar | ride／C2+C3／R | 117 | 117 | `pace_loo.summary.layers.unfamiliar.comparisons.ride.C2+C3.models.r` |
| 1487 | holdout／all | moving／all／M1 | 149 | — | `holdout.summary.layers.all.comparisons.moving.all.models.m1` |
| 1488 | holdout／all | moving／all／B0 | 150 | — | `holdout.summary.layers.all.comparisons.moving.all.models.b0` |
| 1489 | holdout／all | moving／C1／(counts only, AP-9) | 151 | — | `holdout.summary.layers.all.comparisons.moving.C1.n_trips（only）` |
| 1490 | holdout／all | moving／C2+C3／M1 | 152 | — | `holdout.summary.layers.all.comparisons.moving.C2+C3.models.m1` |
| 1491 | holdout／all | moving／C2+C3／B0 | 153 | — | `holdout.summary.layers.all.comparisons.moving.C2+C3.models.b0` |
| 1492 | holdout／all | moving／C2／M1 | 154 | — | `holdout.summary.layers.all.comparisons.moving.C2.models.m1` |
| 1493 | holdout／all | moving／C2／B0 | 155 | — | `holdout.summary.layers.all.comparisons.moving.C2.models.b0` |
| 1494 | holdout／all | moving／C3／(counts only, AP-9) | 156 | — | `holdout.summary.layers.all.comparisons.moving.C3.n_trips（only）` |
| 1495 | holdout／all | ride／all／M1 | 157 | — | `holdout.summary.layers.all.comparisons.ride.all.models.m1` |
| 1496 | holdout／all | ride／all／B1 | 158 | — | `holdout.summary.layers.all.comparisons.ride.all.models.b1` |
| 1497 | holdout／all | ride／all／R | 159 | — | `holdout.summary.layers.all.comparisons.ride.all.models.r` |
| 1498 | holdout／all | ride／C1／(counts only, AP-9) | 160 | — | `holdout.summary.layers.all.comparisons.ride.C1.n_trips（only）` |
| 1499 | holdout／all | ride／C2+C3／M1 | 161 | — | `holdout.summary.layers.all.comparisons.ride.C2+C3.models.m1` |
| 1500 | holdout／all | ride／C2+C3／B1 | 162 | — | `holdout.summary.layers.all.comparisons.ride.C2+C3.models.b1` |
| 1501 | holdout／all | ride／C2+C3／R | 163 | — | `holdout.summary.layers.all.comparisons.ride.C2+C3.models.r` |
| 1502 | holdout／all | ride／C2／M1 | 164 | — | `holdout.summary.layers.all.comparisons.ride.C2.models.m1` |
| 1503 | holdout／all | ride／C2／B1 | 165 | — | `holdout.summary.layers.all.comparisons.ride.C2.models.b1` |
| 1504 | holdout／all | ride／C2／R | 166 | — | `holdout.summary.layers.all.comparisons.ride.C2.models.r` |
| 1505 | holdout／all | ride／C3／(counts only, AP-9) | 167 | — | `holdout.summary.layers.all.comparisons.ride.C3.n_trips（only）` |

### 6.2 文中的數字

| `DESIGN.md`（`63335d5`）的位置 | 數字或文字 | 結果檔（`final/e1-results.md` 的行；JSON 欄位） |
| --- | --- | --- |
| 第 1403 行 | `data_origin` 是 `real` | 第 3 行；`data_origin` |
| 第 1403 行 | `FM-20261120-01`、規則 T 的 SHA-256 `5fe7160c…829c` | 第 4 行；`manifest.manifest_id`、`manifest.sha256`（`created_at` 沒有寫入） |
| 第 1403 行 | `research-01`、`curv-tercile-70-215`、`min_segments` 30、`median_unweighted`、16 趟 | 第 6 行；`research_pace.*` |
| 第 1403 行 | 沒有使用路線快照 | 第 8 行「route snapshots used: none」；`snapshot_ids`（`[]`） |
| 第 1409 行 | 16 趟、比較 16、不比較 0（原因：無）；被排除的路段 186、比例的中位數 0.087 | 第 28、29 行；`pace_loo.summary.layers.all.{n_trips, n_compared, not_compared, excluded_segments}` |
| 第 1439 行 | 8、8、0（無）；107、0.093 | 第 61、62 行；`pace_loo.summary.layers.familiar.*` |
| 第 1459 行 | 8、8、0（無）；79、0.077 | 第 94、95 行；`pace_loo.summary.layers.unfamiliar.*` |
| 第 1439 行 | 「熟悉」是與參考行程重疊至少 50% | Notes 第 18 行 |
| 第 1479 行 | `supported`；16 趟（moving、C2+C3）；M1 的 MAPE 9.97%、B0 的 MAPE 14.56% | 第 134、135 行；`pace_loo.h1.{verdict, n_trips, comparison, group, mape_m1_pct, mape_b0_pct}` |
| 第 1481 行 | `margin_coeff` 0.20、`loo_rule`；配速行程比較 16、在內 14、依建構方式：是 | 第 127、128 行；`pace_loo.ap7.*` |
| 第 1481 行 | 保留行程比較 3、在內 1、依建構方式：否 | 第 207、208 行；`holdout.ap7.*` |
| 第 1483 行 | 封存的保留行程 4 趟、其中 1 趟沒有任何衍生列 | 第 140 行；`holdout.n_archive_trips`、`holdout.n_archive_trips_without_rows` |
| 第 1483 行 | 層 `all`：3、3、0（無）；8、0.057 | 第 144、145 行；`holdout.summary.layers.all.*` |
| 第 1483 行 | `familiar` 2 趟、`unfamiliar` 1 趟，都全部比較，不比較 0 | 第 171、189 行；`holdout.summary.layers.{familiar, unfamiliar}.{n_trips, n_compared, not_compared}` |
| 第 1507 行 | 「not compared: the landmark coordinates were not provided at the freeze (landmarks: null)」 | 第 214 行；`route_engine.reason`（`status` 是 `not_compared`） |
| 第 1398 行 | 2026-11-28、執行一次、保留行程只由解封的步驟讀取一次 | 不是結果檔的數字：W-E1-RUN worklog 檔首、第 3 節（S5）與第 5 節 |
| 第 1539 行（§12 N-1） | 3 趟可比較、4 趟中 1 趟沒有衍生列、`C1`、`C3` 只有趟數；100 m、50 m、3 個取樣點、50%；300 m、2 km、15 km、120 m、95% | 第 140、144、149～167 行；Notes 第 18、20 行 |
| 第 1531、1533 行（§12 U-1、U-3） | 讀取一次；3 趟可比較 | W-E1-RUN worklog 第 3 節；結果檔第 144 行 |

### 6.3 JSON 的一致性核對（self-verification，不是新的指標）

腳本 `verify_doc5.py`（SHA-256 `de651be31c69dafb93499a4969a2b539e3416c0c27616a4ee29ab0cb9a219cf4`）對每一列：`n_trips` 等於 JSON 組的 `n_trips`；有數字的列，`mae_s ÷ 60`、`mape_pct`、`mean_signed_error_pct` 以兩位小數格式化後等於 Markdown 的格，`n_optimistic` 相等；「(counts only, AP-9)」的列，JSON 的組只有 `n_trips`。結果：74 列全部一致。另核對 `pace_only` 與 `final` 的「## Pace trips」一節逐字相同（`diff` 沒有輸出）。

## 7. 用語規則的核對（§15.2；違反任一條即 blocking）

| 規則 | §11、§12 的新文字 | 判定 |
| --- | --- | --- |
| `ETA_safe`（保守估計）不稱為 P90 或任何百分位數，也沒有涵蓋保證 | AP-7 一段寫「保守估計不是 P90，不是任何百分位數，也沒有覆蓋率的保證」，並寫明配速行程的計數來自係數的建構方式、不是獨立的檢查、不保證最多只有兩趟在外；§12 N-1 同樣寫法。沒有任何正面的百分位數說法 | 成立 |
| 不宣稱個人配速比 Google Maps 或一般導航準確；路線引擎的時間不代表 Google Maps | H1 一段：「B0 是單一移動速度，不是 Google Maps 或任何導航服務，這個判定不表示個人配速比任何導航服務準」；路線引擎欄一段：「路線引擎的時間不代表 Google Maps 或一般導航，本節不宣稱個人配速比任何導航服務準」 | 成立 |
| 降雨機率 ≥70% 的規則不稱為官方警特報 | §12 N-6：「這是本專題自訂的提醒，不是官方警特報」；其他新文字沒有提到警特報 | 成立 |
| 啟發式規則（折返、對應鄉鎮的參數、熟悉度門檻）不描述為已驗證 | N-1：熟悉度與路線引擎欄的門檻「沒有驗證」；N-4：100 m、1 m、200 m「都沒有驗證」；沒有任何「已驗證」的正面說法 | 成立 |
| 隱私說明不宣稱檔案只留在使用者的電腦上 | 新文字沒有隱私說明；E-4 的 `只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟` 在 §11、§12 沒有命中 | 成立 |
| 技術檢查、Spike、合成資料的結果不寫成 E1 Lite 或 E2 的結果 | §11 開頭：測試、示範入口與合成資料的數字不是結果；技術檢查的表與它的標題「不是 E1 Lite／E2 的結果」不變；§12 N-2～N-5 的來源（探測、轉換、合成資料的 WX-1）沒有寫成 E1 Lite／E2 的結果 | 成立 |
| 設計寫定的功能不等於已完成；現況與預期分開寫 | E2：「尚未執行，NOT RUN」與「題庫與資料在第二階段凍結之後才執行」分開；N-5：「預定：……在 W-E2-WX 時核對；尚未執行」；N-6：「E2 的題庫（第二階段，尚未建立）……可以」；沒有任何「完成」 | 成立 |
| ST-7：「PASS」只用於技術檢查並寫明是哪一項，不用於 E1 Lite | 新文字中的 PASS 只在「不是 PASS」（N-2）；E1 Lite 的 audit 寫成「沒有 blocking finding」，不寫 PASS | 成立 |
| ST-8：「完成」「已驗證」不描述實驗或門檻 | 新文字沒有正面的「完成」「已驗證」 | 成立 |
| H1 的判定只照結果檔與 `E1-AP-v1` | 寫結果檔的 `supported` 與 AP-10 的「支持 H1」，附 AP-10 的判定資料與「開發的數字，不是事前預測」；沒有加入結果檔沒有的結論 | 成立 |
| 不寫座標、行程代號、騎乘日期 | 第 9.6 節 | 成立 |

## 8. 變更表（E-3；位置是 `63335d5` 的行）

| # | 位置 | 舊內容（摘要） | 新內容 | 依據 |
| --- | --- | --- | --- | --- |
| S-1 | §11 第 1394 行 | 「尚無結果。截至 2026-11-26（`9cc4773`），E1 Lite 與 E2 都沒有正式執行……」 | 截至 2026-11-28（`b4ed9c6`）：E1 Lite 已正式執行一次；E2 沒有執行、沒有 E2 的數字；測試、示範與合成資料的數字不是結果 | W-E1-RUN worklog 檔首與第 3 節；run record 事件 257 的 HEAD |
| S-2 | §11 第 1398 行（E1 Lite 列的狀態欄） | 「程式與分析計畫已凍結，正式執行 NOT RUN」 | 已正式執行（2026-11-28，`FM-20261120-01`、`E1-AP-v1`，執行一次；保留行程只由解封的步驟讀取一次）；執行紀錄與 audit 的路徑（「沒有 blocking finding」） | `decision-20261128-w-e1-run.md`；`20261128-e1-run.md` 第 3、5 節；`20261128-e1-run-c1-r1.md`（Blocking findings：0） |
| S-3 | §11 第 1399 行（E2 列的狀態欄） | 「尚未實作，NOT RUN」 | 尚未執行，NOT RUN；第一階段的凍結紀錄（程式的指紋、`E2-AP-v3`、提示與設定）；之後只允許錯誤修正與 D-9 項目，差異在第二階段核對；題庫與資料在第二階段凍結之後才執行；沒有 E2 的數字或結論 | `decision-20261128-spec-e2-phase-acceptance.md` 第 4 節；`derivation-spec-e2.md` CL-E2-16 (2)、(4)；`decision-20261127-acceptor-authorizations.md` D-7；§15.3 |
| S-4 | §11 第 1403～1508 行（新增） | — | 「E1 Lite 的結果」：來源與設定、讀法（定義）、配速行程的留一趟（三層）、H1、保守估計的計數、保留行程、路線引擎欄 | 第 6 節的對照表；結果檔 Notes；`ANALYSIS_PLAN.md` AP-2～AP-10；`DESIGN.md` §6.2（「不把配速行程的留一趟結果稱為獨立驗證」） |
| S-5 | §11 第 1510～1522 行 | 技術檢查的段落、表與 §13.4／§13.5 的說明 | **不變**（SHA-256 相同） | §15.3「技術檢查的表不改」 |
| U-1 | §12 第 1531 行「保留行程不是完全沒被看過的資料」的對策欄 | 現況：凍結時保留行程沒有開啟 | 原文保留，後加：保留行程在 2026-11-28 的 E1 Lite 正式執行中由解封的步驟讀取一次，結果只作描述 | `20261128-e1-run.md` 第 3 節（S5）、第 5 節 |
| U-2 | §12 第 1532 行「配速行程的留一趟結果不是事前預測」的對策欄 | — | 原文保留，後加：§11 依此分開列；結果檔也標明開發的數字、不是事前預測 | 結果檔 Notes 第 21 行、H1 一節第 136 行 |
| U-3 | §12 第 1533 行「抵達時間偏樂觀」的對策欄 | 「……在保留行程上的誤差要等 E1 Lite 的正式執行（NOT RUN），所以紀錄沒有證明這項限制已不成立，仍然列出。E1 Lite 分開報告山路的代理與低曲率路段」 | 「它只用配速行程。E1 Lite 已在 2026-11-28 正式執行，分開報告山路的代理與低曲率路段（§11）；保留行程只有 3 趟可比較，結果只作描述，紀錄沒有證明這項限制已不成立，仍然列出」（只改狀態子句；限制保留） | W-E1-RUN worklog；結果檔第 144 行；AP-10 |
| U-4 | §12 第 1536 行「E1 Lite 不比較路線引擎的時間」的對策欄 | — | 原文保留，後加：正式執行照此報告，結果檔的路線引擎欄是「not compared: …(landmarks: null)」 | 結果檔第 214 行 |
| U-5 | §12 第 1538 行「E1 Lite 的保留行程封存不保證斷電後完整」的對策欄 | — | 原文保留，後加：目錄由 DA 列出、專題負責人確認（D-10）；依執行紀錄，解封只執行一次、exit 0、沒有故障；這不表示封存具備 crash durability | `decision-20261127-acceptor-authorizations.md` 第 4 節 D-10；`20261128-e1-run.md` 第 3 節（S5）；`decision-20261128-w-e1-run.md` 第 5 節 |
| U-6 | §12 第 1562 行「真實的來回行程很少」的對策欄 | — | 原文保留，後加：依 D-6，E2 不出真實行程題，抵達終點時間的誤差在 E2 不適用 | `decision-20261127-acceptor-authorizations.md` 第 1、2 節 D-6；`derivation-spec-e2.md` CL-E2-15 (1)（RT-D1） |
| N-1 | §12 第 1539 行（新增，接在封存一列之後） | — | E1 Lite 的結果只是小樣本的描述；熟悉度與路線引擎欄的門檻是啟發式的（AP-9 的小格、保留行程 3 趟、熟悉度的門檻、RE-2～RE-5 的門檻、開發的數字、AP-7 的計數不是獨立的檢查） | 結果檔 Notes 第 15、16、18、20、21 行與 AP-7 一節；`ANALYSIS_PLAN.md` AP-7～AP-10；W-E1-RUN worklog 的 C-5（「寫 §11 時需要如實陳述」）與 audit 第 5 節 |
| N-2 | §12 第 1544 行（新增，接在「曲率分類在路線引擎的折線上沒有驗證」之後） | — | 路線長度與圖資日期的說法（TI-S2-ROUTE-WORDING）：累計長度與路線服務的距離不同；`map_data_date` 是路線服務回報的圖資檔日期，不是 OpenStreetMap 資料或路況的日期 | `derivation-e2-stage2-data.md` CL-S2-6 (1)、(2)；`decision-20261128-spec-wx-phase-acceptance.md` 的 TI-S2-ROUTE-WORDING 列；`src/moto_copilot/routing/snapshot.py` 的 `map_data_date` 欄位（名稱核對） |
| N-3 | §12 第 1559 行（新增，接在「降雨機率是預報時段的數值」之後） | — | 規則 3 只能在預報有值的期間內判定（TI-SRC-HORIZON）：一次觀測，約取得之後 4 天；之外是 UNKNOWN（`R3_OUT_OF_COVERAGE`／`R3_FORECAST_UNAVAILABLE`），不補值；一週的資料在其他時刻 NOT VERIFIED；不寫成可以判定一週內的天氣 | `derivation-spec-src.md` CL-SRC-30 (1)、(3)、(5)；`20261128-src-probe-2.md` 第 11 節；`decision-20261128-spec-src-phase-acceptance.md` 的 TI-SRC-HORIZON 列 |
| N-4 | §12 第 1560 行（新增） | — | 路段對應鄉鎮的參數（100 m 補點、邊界 1 m、最近鄉鎮 200 m）是本專題自訂、沒有驗證的值；補點不保證找到寬度小於 100 m、路線斜穿的鄉鎮；對應失敗是 `AREA_UNMAPPED` 的空值，不補值 | `derivation-spec-wx.md` DD-WX-1、DD-WX-2、DD-WX-5、第 16.3 節；`issue-64.md` 第 13.2 節 C-6 |
| N-5 | §12 第 1561 行（新增） | — | 鄉鎮代號與氣象署鄉鎮預報的對應只在南投縣核對（13 個鄉鎮）；其他 21 個縣市沒有以鄉鎮預報核對；預定在 W-E2-WX 核對臺中市、嘉義縣、嘉義市，尚未執行 | `20261128-rte-town-convert.md` 第 3 節（(c) 列）、第 7 節（NOT VERIFIED）；`derivation-spec-wx.md` CL-WX-2 (4)(c)、第 16.3 節；run record 事件 255（W-E2-WX 尚未執行） |
| N-6 | §12 第 1566 行（新增，接在「封路只有模擬情境」之後） | — | E2 的模擬天氣情境（CL-S2-10）：只在真實預報無法提供必備題時使用，上限 3 題；依氣象署格式產生、不是氣象署的預報；標示與固定的來源文字；報告分開列；實際題數在 E2 執行之後寫 | `derivation-e2-stage2-data.md` CL-S2-10 (1)～(3)、(5)、(6) |
| C-L | Change Log 第 1628 行（表尾新增一列） | — | DOC-5 的一列（只寫本 Ticket 的變更） | §15.3「Change Log」一段；DD-DOC-1 |

## 9. Verification（self-verification；不是 independent audit）

### 9.1 保留的文字（DD-DOC-4、E-5）

以 `verify_doc5.py` 比較 `b4ed9c6` 與 `63335d5` 的 `DESIGN.md`（SHA-256 `ffb4edf6…aebd` → `04aab6fd569224dc2d965e79d9cde1036ca7e8589fa828c1aeabad704718bd51`）：

| 區塊 | 方法 | 結果（兩版本的 SHA-256） |
| --- | --- | --- |
| `## 11.` 之前的全部（§1～§10，含檔首、§3 的兩個 Mermaid 區塊、§8 的 Algorithm 1 區塊） | 字串相等 | 相同，`b7c7748e046641de8ba8b2c9e65e5e1cc49095694ac352ecacf2b6ef245c068f` |
| §3 的 Mermaid 架構圖區塊 | 擷取 fence | 相同，`baa9c213fd1923ed241324d99c1d77214a270d7eeb7cb55775800ee4e521944b` |
| §3.1 的 Mermaid flowchart 區塊 | 擷取 fence | 相同，`6bf381c75126d8c72513af12d81de782ed592e2772d9f171dfc66ed302eba8b2` |
| §8 的 Algorithm 1 區塊（`text` fence） | 擷取 fence | 相同，`4d0f167cbdcf91fdbd91d12d1bbd7e0f280d1479286eeeabce11f76b11d1674a` |
| `### 13.1` 到檔尾（§13.1～§13.5） | 字串相等 | 相同，`e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` |
| §11 的技術檢查段落、表與說明（`**技術檢查…**` 到 `## 12.`） | 字串相等 | 相同，`b7ed017f8b080e64a2eb61ac18df87fe677a3dcfb3abd8f869ef876e3dc6ec6e` |
| §12 的 Future Work 一行 | 字串相等 | 相同，`d32e459de07e806c9b38bee53cc7758dcbca72e82ed5f5ad4de50bca6d25b012` |
| Change Log 表 | 逐行比較 | 新增 1 行、刪除 0 行，既有列的順序不變 |
| §12 表 | 逐行比較 | 舊表 48 列全部保留（42 列位元相同，6 列以第一欄比對各恰有 1 列，只改狀態子句：U-1～U-6）；新表 54 列 |

### 9.2 範圍（E-5、AC(5)）

- `git diff --name-only b4ed9c6 63335d5` → 只有 `DESIGN.md`；`git diff --stat` → `1 file changed, 122 insertions(+), 9 deletions(-)`。
- `git diff -U0 b4ed9c6 63335d5 -- DESIGN.md` 的 hunk：`-1394`、`-1398,2`、`-1402,0 +1403,106`、`-1425,3`、`-1430`、`-1432 +1538,2`、`-1436,0`、`-1451 +1559,4`、`-1454,0`、`-1515,0 +1628`。舊檔的 §11 是第 1392～1416 行、§12 是第 1417～1469 行、Change Log 表的最後一列是第 1515 行（`### 13.1` 在第 1517 行）：每一個 hunk 都在 DOC-5 的區段內。
- 換行：commit 中的 `DESIGN.md` 沒有 CR（`git show 63335d5:DESIGN.md \| grep -c $'\r'` → 0），與 scratchpad 產生的檔位元相同（SHA-256 `04aab6fd…bd51`）。
- Commit 時 `git diff --cached --name-only` 是空的，工作目錄的 `DESIGN.md` 與產生的檔位元相同（`cmp`），所以 `git commit --only -- DESIGN.md` 沒有帶入 DOC-6 的內容（DOC-6 當時還沒有修改 `DESIGN.md`）。

### 9.3 讀取 `DESIGN.md` 的測試與契約 CLI（E-1；§15.2）

- `git grep -l "DESIGN.md" -- tests` → 10 個檔：`test_app_page.py`、`test_contracts.py`、`test_e1_analysis_plan.py`、`test_e2_analysis_plan.py`、`test_e2_analysis_plan_v2.py`、`test_e2_analysis_plan_v3.py`、`test_e2_groups.py`、`test_pace_table.py`、`test_sources_road_events.py`、`test_streamlit_theme.py`。其中讀取 `DESIGN.md` 內容的是 `test_e2_analysis_plan_v2.py`、`_v3.py`（以 `_at_commit` 讀固定 commit 的版本）與 `test_e2_groups.py`（`git show 222666a:DESIGN.md`）；其他是說明文字或 `docs/ui/UI_DESIGN.md`。檔名含 `doc` 的測試：沒有。
- 執行（主 checkout、既有的 `.venv`，`DESIGN.md` 已是 DOC-5 的版本、尚未 commit）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider <上列 10 個檔>` → **`1754 passed in 36.25s`**，exit 0；輸出中沒有 skipped 或 xfail。輸出檔 `…/scratchpad/doc5/pytest-targeted.txt`（不進 git）。
- 限定路徑的 `git grep -n -E "DESIGN\.md|README\.md" -- tests src app`（E-1）：`src/` 與 `app/` 的命中都是模組說明中的章節引用；`tests/` 的命中如上；沒有測試讀取 `DESIGN.md` 的 §11、§12。
- 完整 pytest：**NOT RUN**（§15.2「完整 pytest 不需要（只改文件）」；派工只要求上列測試）。
- 契約 CLI：`PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` → `derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK`，exit 0。

### 9.4 E2 的數字（AC(3)）

§11 的 E2 列中所有的數字樣式：`2`（`D-9`、`CL-E2-16`、`E2-AP-v3`、`D-7` 等識別碼中的數字）、record 檔名中的 `20261128`、`20261127`、第 4 節、§6.3、§9.7。沒有題數、比率或任何 E2 的結果。§11 的其他段落只在「E2 沒有執行」「不是 E1 Lite／E2 的結果」中提到 E2。§12 N-6 的「上限 3 題」是已接受的設計（CL-S2-10 (1)），不是結果；實際題數寫明「在 E2 執行之後寫」。

### 9.5 用語掃描（E-4；CL-DOC-2）

指令：`git grep -n -E "P90|P50|百分位|分位數|警特報|Google|已驗證|驗證過|只留在|不離開本機|只在記憶體|不寫入磁碟|多個 Agent|PASS|完成" -- DESIGN.md`（工作目錄的版本，等於 `63335d5`）：163 行。

**DOC-5 的區段（§11、§12、Change Log 第 1628 行）的每一筆命中**（Change Log 第 1628 行沒有命中）：

| 行 | 詞 | 分類 |
| --- | --- | --- |
| 1479 | Google | 否定句（B0 不是 Google Maps；不表示個人配速比任何導航服務準）——保留 |
| 1481 | P90、百分位 | 否定句（保守估計不是 P90、不是任何百分位數）——保留 |
| 1507 | Google | 否定句（路線引擎的時間不代表 Google Maps）——保留 |
| 1513、1517、1518 | PASS | 技術檢查 C1、C4b、G-REG 的紀錄結果（ST-7，寫明是哪一項檢查、不是 E1 Lite／E2 的結果；DOC-3 的既有文字，本 Ticket 沒有修改）——保留 |
| 1515 | PASS | 否定句（C3 整體不是 PASS）——保留 |
| 1519 | 完成 | 技術檢查 AQ-1 的紀錄（描述性、只報告，不是 E1 Lite 的結果；既有文字）——保留 |
| 1529 | 分位數 | 否定句（不是校正過的分位數）——保留 |
| 1533 | PASS | G-REG 的紀錄結果（ST-7；既有文字）——保留 |
| 1539 | 已驗證 | 否定句（不把這些門檻寫成已驗證）——保留 |
| 1542 | 已驗證 | 否定句（不宣稱這組設定已驗證；既有文字）——保留 |
| 1546 | 驗證過 | 否定句（沒有以真實資料驗證過；既有文字）——保留 |
| 1550 | PASS、已驗證 | 規則 5 的界線（L8 的行為描述；「不寫成……都已驗證」的否定句；既有文字）——保留 |
| 1552 | PASS（兩次） | 否定句（INV-T 不寫成窮舉驗證、不寫成「固定模板一律 PASS 已證明」；既有文字）——保留 |
| 1554 | PASS | 否定句（PASS 不代表去程不會下雨；既有文字）——保留 |
| 1556 | 已驗證 | 否定句（不宣稱已驗證跨預報時段的對齊；既有文字）——保留 |
| 1559 | PASS | 否定句（期間外是 UNKNOWN，不是 PASS）——保留 |
| 1560 | 已驗證 | 否定句（文件與報告不寫成已驗證）——保留 |
| 1566 | 警特報 | 否定句（自訂的提醒，不是官方警特報）——保留 |
| 1570 | PASS | 否定句（不會產生錯誤的 PASS；既有文字）——保留 |
| 1571 | 警特報 | 否定句（不等於氣象署的警特報；既有文字）——保留 |
| 1580 | 分位數 | Won't／Future Work 的紀錄（不改的一行）——保留 |

「已修正」：0（DOC-5 的區段中沒有正面的違規說法）。

**其他 Ticket 的區段（第三類，CL-DOC-2）**：只記錄位置與詞，**未修正**，DOC-5 不得修改。行號是 `63335d5` 的。

- DOC-6（#73）（107）：3:完成、7:PASS、7:PASS、11:完成、11:完成、11:完成、51:Google、62:分位數、63:P50、63:P90、63:分位數、63:P90、64:警特報、66:PASS、67:Google、84:完成、91:Google、93:P50、93:P90、93:分位數、96:警特報、100:Google、100:Google、101:Google、101:Google、104:警特報、113:完成、269:驗證過、276:PASS、280:驗證過、280:驗證過、288:P90、288:分位數、292:PASS、297:PASS、298:PASS、298:已驗證、298:PASS、304:PASS、310:PASS、317:PASS、331:警特報、333:PASS、334:PASS、338:警特報、367:PASS、367:PASS、375:警特報、375:警特報、379:Google、379:Google、379:Google、513:完成、559:驗證過、625:P90、672:分位數、702:P90、702:P90、702:分位數、716:PASS、745:分位數、745:P50、745:P90、770:Google、770:Google、793:完成、820:已驗證、820:已驗證、835:PASS、835:PASS、844:已驗證、845:PASS、860:已驗證、891:完成、891:完成、893:完成、896:完成、902:完成、905:完成、906:完成、907:PASS、921:警特報、1027:完成、1056:PASS、1062:完成、1069:完成、1204:完成、1224:完成、1228:完成、1228:完成、1228:完成、1228:PASS、1236:PASS、1238:警特報、1250:PASS、1251:已驗證、1255:P90、1255:警特報、1266:完成、1272:完成、1274:PASS、1302:PASS、1305:PASS、1307:PASS、1309:完成、1330:已驗證、1332:已驗證
- DOC-7（#74）（11）：129:PASS、186:百分位、189:PASS、217:驗證過、941:P90、943:PASS、944:PASS、966:已驗證、1019:P50、1019:P90、1021:分位數
- 不改的段落（§1、§9.3、§9.4、§13.1～§13.5；DD-DOC-4／CL-DOC-1）（60）：1119:完成、1121:完成、1123:完成、1123:完成、1124:完成、1124:完成、1126:完成、1126:完成、1128:完成、1129:完成、1130:完成、1134:完成、1198:警特報、1653:分位數、1653:P50、1653:P90、1653:P90、1653:分位數、1653:分位數、1656:Google、1656:Google、1660:警特報、1660:警特報、1661:Google、1661:P90、1666:Google、1673:分位數、1682:PASS、1685:警特報、1685:警特報、1685:警特報、1686:完成、1687:完成、1723:警特報、1744:警特報、1747:完成、1758:完成、1780:完成、1782:完成、1790:完成、1798:只留在、1832:完成、1835:完成、1843:分位數、1850:驗證過、1851:PASS、1852:Google、1855:完成、1856:PASS、1862:PASS、1865:PASS、1867:完成、1891:已驗證、1912:警特報、1951:Google、1951:Google、1955:Google、1970:PASS、1970:PASS、1970:驗證過
- Change Log 既有列（歷史紀錄；DOC-5 只加一列）（12）：1587:P50、1587:P90、1592:完成、1597:分位數、1604:完成、1604:完成、1611:PASS、1611:PASS、1617:已驗證、1622:驗證過、1624:完成、1627:已驗證

### 9.6 私有資料與憑證（E-6、H-2）

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**（commit 前後）。
- `verify_doc5.py` 對 `63335d5` 相對 `b4ed9c6` 新增或改變的 108 行掃描：座標樣式（兩個帶四位以上小數的數字並列）0；`C:/Users` 等本機路徑 0；`data/private` 0；`data/bmw` 0；`sk-ant-` 0；`.gpx`／`.fit` 0；`trip_id` 0；ISO 日期時間（`YYYY-MM-DDTHH:MM`）0。新增行中的日期只有 `2026-11-15`、`2026-11-20`、`2026-11-28`（技術檢查、E1 凍結與正式執行的日期；沒有騎乘日期）。凍結清單的 `created_at` 沒有寫入 `DESIGN.md`。
- 引用的數字都是 acceptor 以 D-11、D-16 授權進 git 的公開結果表中的彙總數字；沒有讀取、引用任何版控外的幾何檔、封存檔、逐趟明細或對照表。

### 9.7 H-2、H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **H-3**：每一項結果與狀態陳述都對應到實際執行的 evidence：E1 Lite 的「已正式執行」對應 W-E1-RUN 的 worklog（S0～S7）與 audit；數字逐字對應結果檔（第 6 節）；E2 的 NOT RUN 對應 run record（沒有 E2 的執行事件）與第一階段的凍結紀錄；技術檢查沒有寫成 E1 Lite／E2 的結果（技術檢查段落位元不變）；第 3.3 節第 4 項的宣稱符合用語規則（第 7 節）。保留行程：本 Ticket 沒有任何讀取保留行程的程式路徑（沒有執行任何腳本）。
- **H-2**：見第 9.6 節；沒有送往第三方的內容。

### 9.8 外部活動與禁令

- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；私有資料的閘門只用 `git ls-files` 的計數。搜尋都指定 `DESIGN.md`、`docs/`、`src/`、`tests/`、`experiments/` 下的明確路徑（`git grep … -- <路徑>`）。沒有 `cd` 進 `docs/` 的子資料夾（以絕對路徑讀檔）。
- 沒有執行 `experiments/` 下任何腳本；scratchpad 的 `apply_doc5.py`、`verify_doc5.py` 是本 Executor 自己寫的，只讀追蹤中的 `DESIGN.md` 與四份公開結果檔。
- **沒有網路請求、沒有 API 或 LLM 呼叫、沒有支出、沒有呼叫 GitHub。**
- 自己的失誤（已處理）：`verify_doc5.py` 的第一版把對照表的暫存檔 `mapping.json` 寫到 repo 根目錄（未追蹤，內容只有行號與欄位名稱）；發現後立即移到 scratchpad，沒有 stage，`git status --short` 恢復為只有 zip。

## 10. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-72-1 | **表格列以腳本從 `final/e1-results.md` 逐字複製**，表頭改為中文；`moving`、`ride`、`M1`、`B0`、`B1`、`R`、`(counts only, AP-9)` 保留結果檔的寫法，在「讀法」一段說明 | §15.2「逐字或逐數引用」；逐字複製最能避免抄寫錯誤，並可機械核對 |
| D-72-2 | **「主要表格」的範圍**：配速行程的層 `all` 與保留行程的層 `all` 列出全部的組；配速行程的 `familiar`、`unfamiliar` 兩層列出 `all`、`C1`、`C2+C3` 三組（研究問題的整趟、低曲率、山路的代理），`C2`、`C3` 分開的列在文中寫明「見結果檔」；保留行程的兩層只有趟數（AP-9）。沒有因數字的方向而挑選列 | §15.3 範圍 (1)「主要表格（各層的……）」；研究問題 1（`DESIGN.md` §6.2）；C-4 |
| D-72-3 | **E2 列的寫法**：§15.3 的一句是「E2 的程式已凍結（第一階段……）」；因 CL-E2-16 (2) 允許第一階段之後的錯誤修正與 D-9 項目，寫成「E2 的程式已在第一階段記錄凍結（……第 4 節：程式的指紋、`E2-AP-v3`、提示與設定）；之後只允許錯誤修正與 D-9 的項目，差異在第二階段核對」，避免讀者以為 `experiments/e2/` 之後完全不變 | `decision-20261128-spec-e2-phase-acceptance.md` 第 4 節；`derivation-spec-e2.md` CL-E2-16 (2)、(4)；§15.2「現況與預期分開寫」 |
| D-72-4 | **§12 既有列的狀態更新**：只在原句之後加「現況：……」或改寫已過時的狀態子句（U-3 的「要等……（NOT RUN）」），限制本身與其他文字不改；U-6 依 §15.2 的「依 <決定>（<紀錄路徑>）」形式加句 | §15.3 範圍 (2)「既有的列不刪改，只更新狀態」；§15.2 |
| D-72-5 | **新列的位置**：放在相關的既有列之後（E1 的限制群、路線的限制群、降雨機率的限制群、模擬資料的限制群），不放在表尾 | 可讀性；不改變任何既有列 |
| D-72-6 | **不寫入的內容**：凍結清單的 `created_at`（不是必要的資訊）；CL-S2-6 的 0.10%（E2 資料準備的數字，避免被讀成 E2 的結果）；W-SRC-PROBE-2 觀測的日期時刻 | §15.1「不在本節：任何 E2 的數字」；§15.2 隱私的精神 |
| D-72-7 | **§11 的日期與 HEAD**：開頭寫「截至 2026-11-28（`b4ed9c6`）」；`b4ed9c6` 是派工時的 HEAD（DD-DOC-2 的改讀：程式基線是派工時的 HEAD） | §15.1「現況的依據」 |

## 11. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-2、H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-DOC v2 的 SIA 在 DOC-8 之後（§15.1）。
- 本 worklog 第 9 節是 Executor 的 self-verification，不是 audit。

## 12. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-1** | **同一個 checkout 的並行寫入**：DOC-6 在同一個工作目錄修改 `DESIGN.md` 的其他區段。本 Ticket 的 commit 時 DOC-6 還沒有修改 `DESIGN.md`（第 9.2 節），所以 `63335d5` 只含 DOC-5 的內容。之後若 DOC-6 以「讀入之前的檔、整份寫回」的方式寫入，或以 `git commit --only -- DESIGN.md` commit 一份不含 DOC-5 內容的工作目錄檔，可能把 §11、§12 改回 `b4ed9c6` 的版本。建議 Orchestrator 在 DOC-6 commit 之後核對：HEAD 的 `DESIGN.md` 中 `## 11. Results` 到 `## 13. Change Log` 之間與 `63335d5` 位元相同，且 Change Log 有第 1628 行的 DOC-5 列 | **Orchestrator** |
| **C-2** | **跨區段的暫時不一致**：`63335d5` 中 DOC-6 的區段（例如 §6.2 的「現況（2026-11-26）……正式執行 NOT RUN」、§9.7、§10）仍寫 E1 Lite 沒有執行，與新的 §11 不一致；依 §15.3 由 DOC-6 更新。DOC-5 沒有修改它們（第三類，C-DOC-2） | **Orchestrator**（DOC-6 結案時核對；之後的 SIA） |
| **C-3** | **TI-SRC-HORIZON 的介面部分**：CL-SRC-30 (5) 要求「`DESIGN.md` 的 Limitations **與介面說明**」；DOC-5 只完成 Limitations 的一列（N-3）。介面的說明屬程式（`app/`），不在 SPEC-DOC 的任何 Ticket 內，TI-SRC-HORIZON 的這一半仍未處理 | **Design Authority**（歸屬；例如 W-APP-WX 或 TI-WX-APP） |
| C-4 | **「主要表格」的讀法**（D-72-2）：配速行程的熟悉、不熟悉兩層沒有列出 `C2`、`C3` 分開的列（文中寫明見結果檔）。若 Reviewer 認為 §15.3 的「主要表格」要求各層全部的組，補列只是從同一檔逐字複製 20 列 | Reviewer（資訊） |
| C-5 | **E2 列的一句與 §15.3 的字面不同**（D-72-3）：意思相同，只加上 CL-E2-16 的限定 | Reviewer（資訊） |
| C-6 | **Issue #72 的內文沒有讀回**；以 derivation 的原文與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-7 | **完整 pytest NOT RUN**（§15.2 不要求）；讀取 `DESIGN.md` 的 10 個測試檔 `1754 passed` | Orchestrator（資訊） |
| R-1 | Independent audit（第 11 節） | Orchestrator |
| R-2 | Push、PR、合併 | acceptor（RB-1） |

## 13. Artifacts、commit 與最終驗證

- 修改：`DESIGN.md`（`63335d5`；`git show 63335d5:DESIGN.md \| sha256sum` → `04aab6fd569224dc2d965e79d9cde1036ca7e8589fa828c1aeabad704718bd51`；`b4ed9c6` 是 `ffb4edf644a827177bd04f336c7305c86b6e4fede852a89a4ce2b04d8f74aebd`）。
- 新增：本 worklog `docs/governance/records/worklog/issue-72.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - `DESIGN.md`（受審 subject）：`63335d5`（parent `b4ed9c6`），`git commit --only -m "…" -- DESIGN.md`。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 都沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、DOC-6 的任何內容，或任何 `.env`、GPX、`data/` 的檔案；commit message 沒有 Claude 或工具的標記。
- Scratchpad 的證據（不進 git）：`…/scratchpad/doc5/apply_doc5.py`（`134ab506814903537e96f000855f848da7529f895547fbebef98490d168a9bdc`）、`verify_doc5.py`（`de651be31c69dafb93499a4969a2b539e3416c0c27616a4ee29ab0cb9a219cf4`）、`verify-out.txt`、`mapping.json`、`e4-all.txt`、`pytest-targeted.txt`。

## 14. 沒有做的事

- 沒有修改 `DESIGN.md` 的 §11、§12、Change Log 一列以外的任何位置，沒有修改 `README.md`、程式、測試、結果檔、FM-6 或任何 record（本 worklog 除外）。
- 沒有計算任何新的數字或指標，沒有改變結果檔數字的位數。
- 沒有寫入任何 E2 的數字或結論。
- 沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程；沒有執行 `experiments/` 下的腳本；沒有網路、API、LLM 或 GitHub 呼叫。
- 沒有派工任何 subagent；沒有 push、PR 或合併；沒有裁決任何契約語義（需要 authority 的事列在第 12 節）。

## 15. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（HEAD `1286eb9`）；上文沒有改動。與檔首「狀態」列或第 12 節不一致時以本節為準。

### 15.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-72-c1-r1.md`（commit `fcbf319`，HEAD 上的 SHA-256 `a90c05d56118187b6d6d1591279ec9e5ab87b82e85e64bc881ee32c9b7efe53e`）；`primary_reviewer`：agy。
- **Verdict：PASS**；blocking findings 0；non-blocking 1（R1-72-01）。
- **最終受審 subject：`63335d5`**（`DESIGN.md`）。R1 之後沒有 correction，subject 不變；本節的 commit 只含本 worklog。

### 15.2 R1-72-01（Low，Accept-as-is）：§12 的列數

第 5 節（AC 表 §15.3 範圍 (2) 列）與第 9.1 節（§12 表列）的「舊表 48 列、42 列位元相同、新表 54 列」把表頭與分隔線算成了列。**更正後的計數（只算資料列）：舊表 46 列，全部保留，其中 40 列位元相同、6 列只改狀態子句（U-1～U-6）；新表 52 列（新增 N-1～N-6）。** 本 Executor 以 `git show b4ed9c6:DESIGN.md` 與 `git show 63335d5:DESIGN.md` 的 §12 表、去掉表頭與分隔線後重算，得到相同的 46／52／40。上文的兩處依 Reviewer 的 disposition 不改寫；以本節為準。結論（沒有刪除任何列、只更新狀態）不變。

### 15.3 Concerns 的最終狀態

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **已核對，沒有覆寫**：DOC-6 的 commit `a5a138d` 之後，Orchestrator 核對 HEAD 的 `## 11.`～`## 13.` 與 `63335d5` 位元相同、Change Log 的 DOC-5 列仍在。本 Executor 在 HEAD `1286eb9` 以 `git show` 重新比對，結果相同（`## 11.` 到 `## 13. Change Log` 相等；DOC-5 列恰有一列且與 `63335d5` 相同） | run record（`1286eb9`）；本節的重算 |
| C-2 | **由 DOC-6 處理**：§6.2、§9.7、§10 的現況已由 DOC-6（`a5a138d`）依 §15.3 更新；跨 Ticket 的一致性由 SPEC-DOC v2 的 SIA（DOC-8 之後）核對。DOC-5 不需要 correction | `a5a138d`；`derivation-spec-doc.md` §15.1 |
| C-3 | **DA 裁決**：TI-SRC-HORIZON 的介面部分併入 TI-WX-APP，由 W-APP-WX 的 derivation 以固定文字的 AC 處理；文件部分已由 DOC-5 完成；DOC-5 不需要 correction | `docs/governance/records/decisions/decision-20261128-ti-src-horizon-ui-owner.md`（`18a63d9`） |
| C-4 | **Within contract**（R1 判定）：熟悉、不熟悉兩層列 `all`、`C1`、`C2+C3` 符合「主要表格」 | `issue-72-c1-r1.md` 第 4 節 |
| C-5 | **Within contract**（R1 判定）：E2 列加上 CL-E2-16 的限定，意思與 §15.3 一致 | `issue-72-c1-r1.md` 第 4 節 |
| C-6 | 資訊；已結：Reviewer 以 run record 的 Issue 內文雜湊工作 | `issue-72-c1-r1.md` 檔首 |
| C-7 | 資訊；完整 pytest 依 §15.2 不要求，讀取 `DESIGN.md` 的 10 個測試檔 `1754 passed`（第 9.3 節） | 第 9.3 節 |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 15.4 最終狀態

**DONE。** Executor 的工作完成；結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；SPEC-DOC v2 的 SIA 與 phase acceptance 在 DOC-8 之後；push、PR、合併保留給 acceptor（RB-1）。本節沒有修改 `DESIGN.md`、`README.md` 或 run record，沒有讀取 `data/` 或 `.env`，沒有網路、API 或 LLM 呼叫。
