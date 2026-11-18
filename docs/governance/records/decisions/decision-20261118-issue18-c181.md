# Decision record — C-18-1：公開版衍生路段表與研究用配速表的檔案外形（CL-E1-4）；C-18-2：E1-2 三項較嚴核對的接受（CL-E1-5）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261118-issue18-c181`（v1） |
| 日期 | 2026-11-18 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`（run record 第 6 節事件 9 之後的 routing）。問題來自 #18（SPEC-E1 E1-2）Executor 的 return `DONE_WITH_CONCERNS`：worklog `docs/governance/records/worklog/issue-18.md` 第 4 節 D-18-1～D-18-4、第 7 節 C-18-1、C-18-2。#18 的 R1 另外進行；**本 record 不審查 #18**，只裁決契約問題。C-18-3（真實資料 NOT VERIFIED、凍結 BLOCKED）屬 acceptor，不在本 record |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）的 clarifications **CL-E1-4、CL-E1-5**，治理 §5.3 第 2 類。同日追加到 `derivation-spec-e1.md` 第 13 節（摘要並指向本 record；既有文字沒有改動） |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `02436439536e9ec322ff4b32232f17b59427eedc`；#18 的 implementation subject `ef73b0e`（之後只有 record-only commit，`git diff --stat ef73b0e HEAD -- src tests` 為空）；寫作前 `git status --short` 為空 |
| 依據的條文 | 治理 §1.2、§2.4、§2.5（E-DA）、§3.4、§3.6、§5.3；Bindings m3 第 2.6 節（RB-7）、第 3.2 節、第 7 節；`derivation-spec-e1.md` FM-3、FM-4、FM-8、DD-E1-5、第 6.2、6.3、6.6、6.7 節、第 13 節（CL-E1-1）；`decision-20261118-issue17-c171.md` 第 2 節；`DESIGN.md` §5 契約 1；`decision-20261117-high-risk-categories.md` §3.2 第 4 項 |

## 1. 讀過的證據與執行的指令

讀過：worklog `issue-18.md` 第 1～4、7 節與第 6 節 AC(6) 列；run record 事件 9；`src/moto_copilot/contracts/freeze_manifest.py` 第 55～91 行（鍵集合與掃描用的樣式）、第 395～442 行（`_free_strings`、`_private_content_violations`）、第 483～500 行（嚴格 JSON）、第 548～612 行（`_frozen_file`、`_parse_object`、`_check_pace_table`、`_check_derived_rows`、`_check_plan`）、第 630～694 行（`verify_freeze`、`verify_landmarks_file`、`write_text_once`、`write_manifest_once`）；`contracts/__main__.py` 檔首（資料集檔案的鍵）、`contracts/validate.py` 的 `validate_dataset`；`ingest/__main__.py` 第 236～256 行（私有版衍生路段表寫成 `{"derived_segments": all_rows}`）；`ingest/segments.py` 的 `ingest_version` 預設值（`ingest-b1-1`）；`pace/table.py` 的 `create_pace_table`（寫成 `{"pace_header", "pace_categories"}`）與 `category_scheme`（兩個整數）；`tests/fixtures/contract_v02/mock_dataset.json` 檔首；`DESIGN.md` §5 契約 1 的「公開版／私有版」說明；`git ls-files` 列出的 FM-6 範圍檔名（`src/moto_copilot/{contracts,ingest,pace}/`、`experiments/e1_lite/`）。

執行：`git rev-parse HEAD`（`0243643`）、`git status --short`（空）；`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（寫本 record 之前）→ `2648 passed`。寫完之後的結果見第 6 節。沒有讀取、列出或搜尋 `data/`，沒有執行 `experiments/` 下任何腳本，沒有讀 `.env`，沒有網路請求，沒有使用 `git status --ignored`。

## 2. C-18-1：凍結檔的檔案外形（CL-E1-4）

### 2.1 問題

FM-3 記錄 `derived_segments` 的 `file`、`sha256`、`n_rows`，FM-8 第 (2)～(4) 項要讀它的列，但 SPEC-E1 沒有寫明這個檔案的 JSON 外形；它由 E1-3 寫出、由 E1-2 讀入，兩邊必須一致。研究用配速表的外形由既有的 `pace.create_pace_table` 決定，同樣沒有在 SPEC-E1 寫明。這是 SPEC-E1 留下的 identity 語義（治理 §3.6 第 2 點），屬 DA。

### 2.2 裁決：確認 Executor 的讀法

- **公開版衍生路段表**：UTF-8 的 JSON 物件，**恰有一個鍵 `derived_segments`**，值是契約 1 公開版的列（物件）組成的陣列：`{"derived_segments": [rows]}`。沒有其他頂層鍵（不另放表頭、版本或說明；`ingest_version` 已在每一列，且由 FM-3 記錄）。不允許重複鍵、`NaN` 或無限大（E1-2 的嚴格 JSON）。
- **研究用配速表**：`pace.create_pace_table` 寫出的外形，恰有 `pace_header`、`pace_categories` 兩個鍵（既有行為，SPEC-B1，不改）。
- 依據：(1) 這是本 repo 對衍生路段表唯一的既有檔案外形——`ingest` 寫出的私有版就是 `{"derived_segments": all_rows}`；(2) `contracts` 的資料集格式以同一個鍵讀衍生路段表（`validate_dataset`、`python -m moto_copilot.contracts`、契約的 mock fixture），所以公開版檔案可以直接以既有的契約 CLI 驗證；(3) 公開版與私有版用同一外形，E1-3 由前者轉成後者只換列的內容。沒有第二種同樣有既有依據的外形，不構成 E-DA/D1。

### 2.3 對各 Ticket 的要求

**E1-2（#18）**：不需要修改。`verify_freeze` 的 `_parse_object(..., ("derived_segments",))` 與 `("pace_header", "pace_categories")` 就是本裁決的外形。

**E1-3（#19）**

- R-19-4：公開版衍生路段表寫成 `{"derived_segments": rows}`（恰一個鍵），`rows` 是 `ingest.to_public` 對輸入私有版列的輸出；以 E1-2 的 `write_text_once`（UTF-8、只用 LF、不存在才建立）寫出，序列化不允許 `NaN`／無限大。`derived_segments.n_rows` 等於寫出的列數。
- R-19-5：輸入的私有版衍生路段表（`ingest` 的輸出）以同一外形讀入：不是恰有 `derived_segments` 一個鍵的物件、值不是物件陣列、有重複鍵或 `NaN` 時，在寫出任何檔案之前拒絕（fail closed；與 E1-3 AC(2) 的「寫出任何檔案之前拒絕」同一時點）。
- R-19-6：公開版衍生路段表與 `research-NN.json` 寫在同一個輸出目錄（`verify_freeze` 以同一個 `frozen_dir` 解析兩者）；兩者與凍結清單的 `file` 名稱都必須通過 E1-2 的結構檢查，包括第 3 節接受的內容掃描（檔名不得含形如 `trip_id`、日期、時刻、座標的片段，不得是 `.gpx`）。檔名本身屬 HOW。
- R-19-7（測試）：E1-3 AC(1) 的自我核對已覆蓋外形一致；另以一個案例證明輸入的私有版多一個頂層鍵（或少了 `derived_segments`）時沒有寫出任何檔案。

**E1-6（#22）、E1-7（#23）**

- R-22-4／R-23-4：研究用配速表的表頭、類別與公開版衍生路段表的列，**只取自 `verify_freeze` 的回傳值**（`VerifiedFreeze`：雜湊與解析用同一份位元組），不另外開檔或自行解析這兩個檔案；這樣核對過的位元組就是使用的位元組，也不會出現第二種外形的讀法。

## 3. C-18-2：E1-2 三項比最窄讀法更嚴的核對（CL-E1-5）

**裁決：三項都接受，#18 不需要移除。** 它們都是 SPEC-E1 既有條文的直接適用，只會拒絕 SPEC-E1 或契約本來就不允許的內容，對合法的凍結不構成額外條件；不新增 AC、不改變 PASS／FAIL 語義（治理 §3.4）。

| # | 核對 | 為什麼是既有條文的適用 | 合法輸入會不會被誤拒 |
| --- | --- | --- | --- |
| D-18-2 | FM-8 第 (3) 項同時執行 `validate_derived_segments(rows, "public")`（契約 1）與 `validate_pace_table(header, categories, rows)`（契約 3） | FM-3 把 `derived_segments.version` 固定為 `public`：這個檔案依定義是契約 1 的公開版；FM-8 第 (3) 項寫「契約 3 的驗證（含衍生路段表）」，衍生路段表本身違反契約 1 時，契約 3 對它的驗證沒有意義。`DESIGN.md` §5 契約 1 要求公開版不含日期與時間，這項驗證也是 H-2 的防線 | 不會：E1-3 以 `ingest.to_public` 產生的列本來就必須通過契約 1（`ingest` 的既有驗證、E1-3 AC(1)） |
| D-18-3 | FM-8 第 (4) 項另核對 `derived_segments.n_rows` 等於檔案的列數 | `n_rows` 是 FM-3 記錄的值；FM-8 的語義是凍結清單與凍結檔「任何一項不符就停止」。記錄了卻不核對的值會在結果中被當作可追溯的事實引用 | 不會：E1-3 依 R-19-4 以寫出的列數填入 |
| D-18-4 | FM-4 的兩層實作：封閉的鍵集合與型別，加上對生產者可自由填寫的字串掃描形如 `trip_id`、日期、時刻、座標、`.gpx` 檔名與第一層為 `data/` 的路徑 | FM-4 原文：凍結清單「**不含** `trip_id`、座標、日期時間（`created_at` 除外）、私有路徑」；E1-2 的高風險類別 H-2（判定 3.2 第 4 項）要求格式必須排除這些內容。鍵集合只能排除欄位，不能排除被放進自由字串的值；掃描是同一條規則對值的適用 | 已逐項核對既有的真實值形狀：`ingest_version` 預設是 `ingest-b1-1`、`category_scheme` 是 `curv-tercile-<整數>-<整數>`（兩組數字，不會形成 `YYYY-MM-DD`）、`pace_version` 是 `research-NN`、`margin_basis`／`method` 是契約 3 的列舉、計畫路徑與 FM-6 範圍的檔名都不含這些形狀；`file` 依 FM-4 本來就不得含 `:`，時刻樣式不會誤中。剩下會受影響的只有生產者自己選的檔名（R-19-6），選一個不含這些形狀的名稱即可 |

**附帶的規則。**

- 這三項核對自本 record 起是 SPEC-E1 對 FM-4、FM-8 的讀法（CL-E1-5）。之後若某個合法值被誤拒，處置是改用不含該形狀的名稱或值，或 route 至 DA；**不得由 Executor 自行放寬或刪除掃描**（H-2 的防線；治理 §3.4）。
- 例外訊息只寫欄位與規則、不重複值（D-18-4、D-18-9）：符合 H-2，接受。
- 本裁決不評價這三項的實作與測試是否正確、充分；那是 #18 R1 的範圍。

## 4. 相關的觀察（不是本 record 的裁決）

`DESIGN.md` §5 契約 1 寫「公開版進版控」，SPEC-E1 第 5 節 G-11 與 A-6 則把「公開版衍生路段表本身是否進版控」留給 acceptor、預設不進（RB-7(3)：由私有資料導出的內容進版控須 acceptor 授權）。兩者不衝突於本 run 的工作：本 run 不產生真實的公開版檔案。acceptor 依 A-6 決定讓它進版控時，CL-E1-1 已寫定的條件適用（同一 commit 對該路徑設定 `.gitattributes` 的 `-text`，使規則 B 的雜湊在任何 checkout 都成立）。本 record 不改變 A-6。

## 5. 是否改變 accepted 語義；boundary；escalation

- **是否改變 accepted 語義：否。** CL-E1-4 寫定 SPEC-E1 沒有寫明的檔案外形，採用 repo 既有的唯一外形；CL-E1-5 確認三項核對是 FM-3、FM-4、FM-8 與契約 1 的直接適用。沒有新增 Must、沒有改變 OC-1 的 intent、scope、constraints 或 acceptance semantics；治理 §5.3 第 2 類，不需要 acceptor。
- **Boundary：在 OC-1 boundary 內**（OC-1 §2.1 第 5 項的凍結清單與 E1 程式；不涉及私有資料、網路或付費）。
- **需要 acceptor 的事項：沒有新增。** C-18-3 本來就屬 acceptor（RB-7、OC-1 §4.2），本 record 不處理。
- **Escalation：沒有。** E-DA/D1 不成立：檔案外形只有一種有既有依據的選擇；三項核對對合法輸入的後果相同（不誤拒），對不合法輸入的後果都是 SPEC-E1 已要求的停止。E-DA/D2 不成立：本 DA 先前沒有就這些問題作過被推翻或爭議的決定。

## 6. 受影響的 work items、evidence 與檔案

| Work item | 影響 | 需要的動作（owner） |
| --- | --- | --- |
| #18 E1-2 | 不需要修改；R1 的 subject `ef73b0e` 不變 | R1 照常進行；契約引用可加入本 record（Orchestrator） |
| #19 E1-3 | R-19-4～R-19-7 適用（與 `decision-20261118-issue17-c171.md` 的 R-19-1～R-19-3 並列） | 派工 Executor／Reviewer 時把本 record 與 `derivation-spec-e1.md` 第 13 節列為契約引用（Orchestrator） |
| #22 E1-6、#23 E1-7 | R-22-4／R-23-4 適用 | 同上 |
| #17、#20、#21 | 沒有影響 | — |
| SPEC-E1 SIA | SE1-AC2（端到端外形一致）、SE1-AC6（隱私：FM-4 的掃描）可引用 CL-E1-4、CL-E1-5 | SIA 的範圍引用本 record（Orchestrator） |

既有 evidence：#18 的 pytest 與 44 個突變不受影響。

新增與修改的檔案：

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261118-issue18-c181.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在第 13 節末追加「Clarifications（2026-11-18，續）」：CL-E1-4、CL-E1-5 的摘要與指向本 record；既有文字沒有改動 |

兩個檔案的 SHA-256 記在 Orchestrator 的 run record（本 record 不能包含自己的雜湊）。寫完之後：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → `2648 passed`，exit 0。沒有修改實作、測試、worklog、`DESIGN.md` 或 `docs/spec/`；沒有派工任何 subagent；沒有 commit。

Decision: CL-E1-4 — 公開版衍生路段表是恰有 `derived_segments` 一個鍵的 UTF-8 JSON 物件（與 `ingest` 私有版、`contracts` 資料集同一外形），研究用配速表維持 `create_pace_table` 的兩鍵外形；E1-3 依 R-19-4～R-19-7 寫出與讀入，E1-6／E1-7 只使用 `verify_freeze` 的回傳值。CL-E1-5 — E1-2 的契約 1 驗證、`n_rows` 核對與 FM-4 的內容掃描都接受，#18 不需要移除，且不得自行放寬。不改變 accepted 語義；在 OC-1 boundary 內；不需要 acceptor；沒有 escalation。
