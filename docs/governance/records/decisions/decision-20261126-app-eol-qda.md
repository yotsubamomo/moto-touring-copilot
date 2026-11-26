# Decision record — TI-APP-EOL-1（PA-APP-C2）的 routing signal Q-DA-EOL-1：`tests/test_app_page.py` 的 LF 檢查與 R-41-1 的換行依賴

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261126-app-eol-qda`（v1） |
| 日期 | 2026-11-26 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | Lightweight work item **TI-APP-EOL-1**（`decision-20261126-spec-app-phase-acceptance.md` §4.3 的條件 PA-APP-C2）的派工者；Executor 回報 `BLOCKED`（部分）之後。Branch `app-test-eol-fix`（自 `oc1-run5-app` 的 `b61646d`），HEAD `12a89b1` |
| Work Contract | acceptor 2026-11-26 的直接指示（原文）「開 Lightweight 處理」（Bindings 第 2.3、4 節），範圍是 PA-APP-C2；Bindings 第 5 節：Lightweight 預設不要求 independent audit（acceptor 已確認） |
| 受影響的 Spec | SPEC-APP v1（已 phase-accepted）：`derivation-spec-app.md` CL-APP-14 第 (i) 點與 R-41-1；PA-APP-C2 |
| 讀過的證據 | `docs/governance/records/worklog/20261126-app-test-eol.md` 全文（D-1～D-12、第 5 節 V-1～V-7 與 M1～M4、第 8 節 Q-DA-EOL-1 與 C-1～C-3、第 9 節 binding）；`git diff b61646d..HEAD -- tests`（`tests/app_support.py` +67，三個測試檔各 +4／−1，`tests/test_app_page.py` 沒有差異）；`tests/app_support.py` 的 `assert_committed_lf`；`tests/test_app_results.py` 第 1092～1112 行（R-41-1：`APP2_PAGE_TEST_SHA256`、`AUTHORIZED_LINES`、`test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`）；`tests/test_app_page.py` 第 1446～1449 行與 `git show 635b077:tests/test_app_page.py` 的同一段；`decision-20261126-spec-app-phase-acceptance.md` §4.3（PA-APP-C1、PA-APP-C2）；`decision-20261121-issue41-qda.md` 第 2.1 節（CL-APP-14）；`run-20261118-oc1-run3.md` 事件 61、64、67（`<synthetic>` 的先例） |
| **結論** | **採 (a) 與 (b) 的組合。** (b) R-41-1 改為與換行無關：先把 CRLF 正規化成 LF，再做既有的還原與 SHA-256 核對——它要釘住的是**內容**，換行由 LF 檢查負責。(a) `tests/test_app_page.py` 第三處授權修改：只有 `test_e8_the_new_files_use_lf` 的函式本體，改為對同一份檔案清單呼叫 `assert_committed_lf`；R-41-1 加入第三組授權的區塊，並把位置的核對改為「恰好三個改動的區塊、位置是 APP-2 的那三處」。可以修改的檔案與行在第 2.2 節逐一列出，其他都不行（CL-APP-22）。**C-1：需要**一次全新的 `core.autocrlf=true` checkout 的全套作為 PA-APP-C2 的證據，以主 checkout 的 `.venv` 執行，不 `pip install`、不連網。**`<synthetic>`：**本 DA 沒有異議，與 Run 3 事件 61 同類；判定屬派工者（Bindings 第 3.6 節）。不改變 accepted 語義、acceptor 已確認的文字或 G3；不重開已結案的 Ticket 或 Spec 的接受；不需要 acceptor；不是 E-DA/D2 |

## 1. 不是 E-DA/D2

Q-DA-EOL-1 是 Executor 的 routing signal：CL-APP-14 第 (i) 點（本 DA 寫的「其他行不改」，由 R-41-1 實作）與 PA-APP-C2（本 DA 在 phase acceptance 寫的條件）互相牽制，本 DA 在寫 PA-APP-C2 時沒有注意到 R-41-1 本身也讀工作目錄的位元組（worklog D-12、M4）。沒有 FA ruling 或 Reviewer finding（Lightweight，沒有 audit），本 DA 的先前決定沒有被推翻。(D1) 不成立：各選項的後果可以由兩個檢查各自的目的裁決（第 2.1 節）。

## 2. 裁決

### 2.1 選項的判斷

- **R-41-1 的目的**（CL-APP-14 第 (i) 點的防護）：證明 `tests/test_app_page.py` 除了授權的斷言之外，**內容**與 APP-2 的版本（`635b077`）相同。換行不是它要釘住的內容；`test_e8_the_new_files_use_lf` 才是換行的檢查。R-41-1 讀工作目錄的位元組、直接雜湊，使它在 `core.autocrlf=true` 的 checkout 中把換行當成內容，與 PA-APP-C2 衝突。
- **只做 (b)**：R-41-1 不再依賴換行，但 `tests/test_app_page.py` 的 LF 檢查仍讀工作目錄，PA-APP-C2 的四個檢查之一沒有完成。不足。
- **只做 (a)**：page 的 LF 檢查完成，但 R-41-1 仍雜湊工作目錄的位元組，在 page 檔是 CRLF 的 checkout 中仍失敗（M4）。不足。
- **(c) 其他**：`.gitattributes` 或 git config 被本 work item 的派工內容排除；改讀 `git show :path` 會使 R-41-1 看不到尚未 stage 的修改（測試在開發中應該看到工作目錄的內容），而且與 checkout 之外的行為（`assert_committed_lf` 的 D-5）不一致。不採用。
- **(a)＋(b)**：兩個檢查各自負責自己的目的，四個 LF 檢查都改為核對 Git 會儲存的位元組，R-41-1 釘住正規化之後的內容。採用。

### 2.2 授權的修改（CL-APP-22；只有下列各點，其他任何一行都不修改）

1. **`tests/test_app_page.py`**（第三處授權修改）：只有 `test_e8_the_new_files_use_lf` 的**函式本體**——APP-2 版本中的兩行
   ```
       for path in APP2_FILES + [ROOT / "tests" / "app_support.py", Path(__file__)]:
           assert b"\r\n" not in path.read_bytes(), path.name
   ```
   改為與另外三個檢查同一形式：函式內的 `from app_support import assert_committed_lf`，再對**同一份**檔案清單（`APP2_FILES + [ROOT / "tests" / "app_support.py", Path(__file__)]`）逐一呼叫 `assert_committed_lf(path)`。函式名稱、`def` 那一行、前後的空行與該檔其他任何行不變。檔案清單不得增減。
2. **`tests/test_app_results.py`**：只有 R-41-1 的區塊（第 1092～1112 行附近：上方的註解、`AUTHORIZED_LINES`、`test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` 的本體）：
   - (i) 讀檔後先把 `\r\n` 換成 `\n`（只換 CRLF 這一對；孤立的 CR 保留，所以它會使雜湊不符而失敗），之後的所有核對都在正規化的文字上進行；
   - (ii) `AUTHORIZED_LINES` 增加第三組：舊的是上面第 1 點的 APP-2 兩行（含縮排與換行），新的是第 1 點的新本體（逐字，與 `tests/test_app_page.py` 中實際寫入的相同）；
   - (iii) 保留「每一個新區塊恰好出現一次、舊區塊不存在」與「全部還原之後的 SHA-256 等於 `APP2_PAGE_TEST_SHA256`」兩項核對，`APP2_PAGE_TEST_SHA256` 的值不變；
   - (iv) 把 `changed == [1045, 1160]` 與「行數相同」兩項換成：以 `difflib.SequenceMatcher` 比較還原後與目前的行，非 `equal` 的 opcode **恰好三個**，在 APP-2 文字中的起始行分別是 1045、1160 與 `test_e8_the_new_files_use_lf` 本體的第一行（APP-2 的第 1448 行）；
   - 註解可以改為「三個授權的修改」；函式名稱可以不改（避免不必要的改動），若改名，只改這一個函式的名稱。
   - `tests/test_app_results.py` 的其他任何行不修改；`AUTHORIZED_LINES` 前兩組不變。
3. 已完成的部分（`tests/app_support.py` 的 `assert_committed_lf`；backend、results、e2e 三個 LF 檢查）**維持**，不需要再改。`app/`、`src/`、`.gitattributes`、git config、其他測試都不修改。

### 2.3 必要的證據

- **Mutation**（self-verification，記入 worklog）：(M5) 在正規化之後，`tests/test_app_page.py` 中任何一處授權以外的內容修改（例如改一個字元、增加一行）使 R-41-1 失敗；(M6) `tests/test_app_page.py` 的工作目錄改成 CRLF 而 `core.autocrlf=true` 時，R-41-1 與 page 的 LF 檢查都通過，`core.autocrlf=false` 時 page 的 LF 檢查失敗；(M7) page 的 LF 檢查對 staged 或 committed 的 CRLF blob 失敗（同 M2 的做法，不寫入 project repository 的 objects 或 index）；(M8) 孤立的 CR 使 R-41-1 與 page 的 LF 檢查失敗。
- **C-1：需要一次全新的 `core.autocrlf=true` checkout 的全套**，作為 PA-APP-C2「在 `core.autocrlf=true` 的 checkout 證明全套通過」的證據（主 checkout 只有部分檔案是 CRLF，不等於這個條件）。做法：`git -c core.autocrlf=true worktree add --detach <暫存路徑> <subject>`；核對 `git ls-files --eol` 顯示受影響的 APP 測試檔是 `i/lf w/crlf`；**以主 checkout 的 `.venv/Scripts/python.exe` 在該 worktree 中執行 `-m pytest -q`，不建立新的 venv、不 `pip install`、不連網**；記錄 `moto_copilot.__file__` 與 `app` 的匯入位置都在該 worktree（證明測的是 worktree 的程式）；結束後移除 worktree。另外重跑主 checkout 與 LF worktree（`core.autocrlf=false`）各一次。
- 三次全套都必須全數通過。全新的 CRLF checkout 中若有 PA-APP-C2 四個檢查與 R-41-1 **以外**的測試失敗，**不修改它**：停止並 route 至 Design Authority（它屬另一份 Spec 的測試，例如 Run 4 的已結案 Ticket，需要另外判定）。

### 2.4 `<synthetic>` 項目

Executor 的 transcript 中 1 則 `model` 為 `<synthetic>`、effort 為空的 assistant 項目，時間上對應網路中斷與 API error，是 harness 產生的錯誤訊息，不是模型的輸出；其餘 106 則都是 (`claude-opus-5-5`, `high`)。這與 Run 3 事件 61、64、67 記載的情形相同，那時 Orchestrator 把它排除在模型輸出的集合之外。**本 DA 沒有異議**：它不是另一個 model 或 effort 的輸出，所以不構成 Bindings 第 3.6 節所說的改變點。是否採用該 return 的 binding 判定屬派工者（Bindings 第 3.6 節），由派工者在紀錄中寫明並引用 Run 3 的先例；本 DA 不代為判定。

### 2.5 附帶觀察（給派工者）

worklog 第 3 節第 9 項寫「網路只有 worktree venv 的 `pip install`」。本 work item 的 Work Contract 與 Run 5 的限制都沒有授權連網；這次的 `pip install` 只下載公開的套件、沒有送出 repo 內容或私有資料，但它是對外的網路活動。派工者依本 work item 的派工內容判定它是否在範圍內並記錄；之後的驗證依第 2.3 節以主 checkout 的 `.venv` 執行，不再需要連網。這不是對 Executor 的 finding（Lightweight 沒有 audit），也不影響本 record 的裁決。

## 3. Requirements

| ID | 要求 | 位置 |
| --- | --- | --- |
| R-EOL-1 | 第 2.2 節第 1 點：`tests/test_app_page.py` 只改 `test_e8_the_new_files_use_lf` 的本體 | `tests/test_app_page.py` |
| R-EOL-2 | 第 2.2 節第 2 點：R-41-1 先正規化 CRLF、增加第三組授權區塊、以 `difflib` 核對恰好三個改動區塊的位置；其他行不改 | `tests/test_app_results.py` |
| R-EOL-3 | 第 2.3 節的 mutation M5～M8，記入 worklog；不寫入 project repository 的 objects 或 index | worklog |
| R-EOL-4 | 第 2.3 節的三次全套（全新的 `core.autocrlf=true` worktree、主 checkout、LF worktree），以主 checkout 的 `.venv`，不連網；記錄 `git ls-files --eol` 與匯入位置；四個以外的測試失敗時停止並 route 至 DA | worklog |
| R-EOL-5 | worklog：Q-DA-EOL-1 與 C-1 的處置引用本 record；`<synthetic>` 依第 2.4 節由派工者判定；第 2.5 節的觀察由派工者記錄。完成後 PA-APP-C2 是否滿足，由 DA 依 worklog 的證據確認（PA-APP-C2 的條件屬 phase acceptance） | worklog；派工者；DA |

## 4. Clarification（追加在 `derivation-spec-app.md` 第 13 節）

CL-APP-22，內容如第 2.2 節。

## 5. 是否改變 accepted 語義；escalation；authority

- **不改變 accepted 語義**（OC-1 的 intent、scope、constraints、acceptance semantics 不變）。CL-APP-22 擴大 CL-APP-14 第 (i) 點的授權（第三處修改），並把 R-41-1 的核對對象明確為內容（換行由 LF 檢查負責）；屬治理 §5.3 第 2 類。
- **不弱化任何檢查**：R-41-1 仍以 SHA-256 釘住 APP-2 的內容並要求恰好三個授權的改動；四個 LF 檢查都改為核對 Git 會儲存的位元組，涵蓋原本的情形並另外抓到 staged／committed 的 CRLF blob 與孤立的 CR（worklog D-3；R-EOL-3）。
- **不重開**已結案的 #40、#41 或 SPEC-APP 的 phase acceptance：修改的是它們的測試中與換行有關的部分，在 acceptor 指示的 Lightweight work item 內進行；SAPP-AC 的判定不變。
- **不改變** acceptor 已確認的文字或 G3。**不需要 acceptor**：acceptor 已以「開 Lightweight 處理」接受本 work item；本 record 在其範圍內。**Escalation：沒有**（第 1 節）。**不觸及 FM-6。**
- **Audit**：Bindings 第 5 節，Lightweight 預設不要求 independent audit；本 record 不要求（不涉及 H-1～H-4 的判定項目：只改測試的換行核對，只用 repo 自己的原始碼與合成資料）。worklog 照實標示「完成且依 policy 未要求 independent audit」。

## 6. 執行紀錄

讀過「讀過的證據」欄所列的檔案與段落。執行：`git branch --show-current`（`app-test-eol-fix`）；`git rev-parse --short HEAD`（`12a89b1`）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；`git log --oneline -4`；`git diff --stat b61646d..HEAD -- tests`；`git show 635b077:tests/test_app_page.py` 的第 1446～1450 行；限定在 `tests/`、`docs/` 的搜尋與閱讀。沒有執行 pytest；沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有網路、API 或 LLM 請求；沒有修改程式、測試、worklog、run record 或 FM-6 的檔案；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-app.md`，在 `app-test-eol-fix` 作本機 commit（SA-1），不 push。

Decision (Q-DA-EOL-1): 採 (a)＋(b)——R-41-1 先把 CRLF 正規化再核對 APP-2 的內容並接受第三組授權區塊（以 `difflib` 核對恰好三個改動區塊）；`tests/test_app_page.py` 只改 `test_e8_the_new_files_use_lf` 的本體為 `assert_committed_lf`；其他行不改；需要 mutation M5～M8 與三次全套（含全新的 `core.autocrlf=true` worktree，以主 checkout 的 `.venv`、不連網）；`<synthetic>` 本 DA 沒有異議、由派工者判定；不改變 accepted 語義、已確認的文字或 G3；不重開已結案的 Ticket；不需要 acceptor；沒有 escalation。
