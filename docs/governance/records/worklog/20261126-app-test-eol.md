# Worklog — TI-APP-EOL-1：APP 測試的 LF 檢查不受 checkout 換行設定影響（PA-APP-C2）

| 欄位 | 內容 |
| --- | --- |
| Work item | **TI-APP-EOL-1**，即 `decision-20261126-spec-app-phase-acceptance.md` §4.3 的條件 **PA-APP-C2** |
| Lane | Lightweight（Bindings 第 4 節「已結案工作之後的單點修正」；以 acceptor 的直接指示作為 Outcome Contract） |
| 狀態 | **回報 `DONE`**（第 10 節）。第一階段回報 `BLOCKED`（部分）：`tests/test_app_page.py:1449` 的檢查受 R-41-1 牽制（D-11、Q-DA-EOL-1）。DA 以 `decision-20261126-app-eol-qda.md`（CL-APP-22）裁決後，第二階段完成四個檢查與 R-41-1 的修改，三次全套（全新的 `core.autocrlf=true` worktree、主 checkout、LF worktree）都是 `10542 passed`。完成且依 policy 未要求 independent audit。PA-APP-C2 是否滿足由 DA 依本 worklog 確認（R-EOL-5） |
| Subject | branch `app-test-eol-fix`（自 `oc1-run5-app` 的 `b61646d` 建立）；變更 commits `91e3534ad24791ce50939ed85c4c0d32cfb2f51b`（`91e3534`）與 `8cb4a4e972b0fba8d382d030b0a28d6984fe1448`（`8cb4a4e`）。第一階段受驗的 subject 是 `8cb4a4e`。派工者之後另有 commit `3af535b`（只改 `docs/handoff/HANDOFF-2026-11-26.md`，不涉及 `app/`、`tests/`、`src/`）；DA 的 record-only commit `8712690`。第二階段的變更 commit **`c578557fe676202574117b6dc91707700cdfeec9`**（`c578557`），**是最終受驗的 subject**（第 10 節）。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-26 |

## 1. Contract reference

- **Acceptor 的直接指示**（2026-11-26，由派工者轉交）：對問題「要另開 Lightweight work item 處理 TI-APP-EOL-1 嗎？」，acceptor 回覆原文：
  > 開 Lightweight 處理
- **PA-APP-C2**（`docs/governance/records/decisions/decision-20261126-spec-app-phase-acceptance.md` §4.3，原文）：
  > **TI-APP-EOL-1** 要在 OC-1 的 release gate（合併進 `main`）之前解決：讓四個 APP 測試的 LF 檢查不受 checkout 換行設定的影響，並在 `core.autocrlf=true` 的 checkout 證明全套通過。做法屬該 work item 的設計，本 DA 不在此決定。可選的做法例如：改為核對 git 中的 blob；以 `.gitattributes` 對這些路徑指定 `eol=lf`；或比照 `tests/test_planner_pln2.py:1671` 先正規化。它修改已結案 Ticket 的測試，所以是新的 work item（Bindings 第 4 節「已結案工作之後的單點修正」）。承接方式有兩種：由之後獲准修改 APP 測試的 work item（例如 W-APP-CONF、G-ING）在其 derivation 中一併承接，或以 acceptor 的直接指示另開 Lightweight work item
- 派工內容的限制（由派工者轉交，本 worklog 遵守）：只改四個檢查（`tests/test_app_backend.py:1172`、`tests/test_app_page.py:1449`、`tests/test_app_results.py:1401`、`tests/test_app_e2e.py:1150`），以及它們需要的小 helper，helper 只能以新增的方式放進 `tests/app_support.py`；不加 `.gitattributes`、不改 git config、不改 `app/`、`src/` 或其他測試；不得弱化檢查，並以 mutation 證明 CRLF blob 仍會失敗；依賴 git 時要決定 checkout 之外的行為並說明理由，不得默默 skip。
- 檢查的本意（派工內容，保留）：新檔以 LF commit。

### 1.1 範圍與排除

- 範圍：`tests/app_support.py`（只新增：docstring 一條、`import os`、`import subprocess`、檔尾一節 helper）；四個檢查函式的本體；本 worklog。實際完成的是其中三個檢查（`tests/test_app_page.py` 的檢查見 D-11）。
- 排除：`.gitattributes`、任何 git config、`app/`、`src/`、`experiments/`、FM-6 檔案、其他測試（含 `tests/test_planner_pln2.py` 與 R-41-1）、治理檔案、`docs/handoff/`；測試檔中檢查函式以外的任何一行（helper 的 import 寫在函式內，所以檔首的 import 區不變）。不 push、不開 PR、不合併；不呼叫任何 API。

## 2. Executing role and binding reference

- 角色：`executor`，由派工者以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據：見第 9 節（結案前的自我觀測；派工者在採用 return 前依 Bindings 第 3.6 節全程核對）。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m7（第 2.5、2.6、3.5、3.6、4、5、7 節）、Implementation Profile `default-v2` §3～§5、§9、治理本文 §3.7、`decision-20261126-spec-app-phase-acceptance.md` §4.3（全文）、四個檢查與 `tests/test_planner_pln2.py:1671` 的 `test_lf_line_endings`、`tests/app_support.py`、四個測試檔的 import 區與 autouse fixtures、`tests/test_app_backend.py` 的 `_status()`。
2. 確認起點：branch `app-test-eol-fix` 在 `b61646d`；`core.autocrlf=true`；`git ls-files --eol` 顯示 `tests/test_app_e2e.py` 是 `i/lf w/crlf`，其他三個測試檔與 `tests/app_support.py` 是 `i/lf w/lf`；`git ls-files -- 'data/*' '.env'` 的數量是 0。
3. 新增 `assert_committed_lf`（D-1），改四個檢查；scratch repo 的 mutation M1；commit `91e3534`。
4. 主 checkout 全套第一次：`1 failed, 10541 passed`，失敗是 R-41-1（D-11）。依規則停止 page 檢查的部分，commit `8cb4a4e` 還原 `tests/test_app_page.py`。
5. 主 checkout 全套第二次（`8cb4a4e`，`tests/test_app_e2e.py` 仍是 CRLF）：`10542 passed`。
6. 第一次建立的 dedicated worktree（在 `91e3534`）移除，以 `git -c core.autocrlf=false worktree add --detach C:/Users/yotsu/AppData/Local/Temp/eolgate 8cb4a4e` 重建，自己的 `.venv`（`jsonschema==4.26.0`、`pytest==9.2.0`、`streamlit==1.67.0`），`PYTEST_DEBUG_TEMPROOT` 設在 worktree 內：`10542 passed`。
7. 在該 worktree 執行 mutation M2、M3、M4；之後以 `git worktree remove --force` 移除（`git worktree list` 中不再有 `eolgate`，目錄已不存在）。
8. 中途派工者通知 session 曾因網路中斷出現 API error；本 Executor 的 context 沒有中斷，背景中的 LF worktree 全套已正常結束（第 5 節 V-3），所以沒有重跑。
9. 沒有 push、沒有開 PR、沒有合併；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或 holdout；沒有執行 `experiments/` 下任何腳本；**沒有任何 API 或 LLM 呼叫**；網路只有 worktree venv 的 `pip install`。搜尋都指定了 `tests/`、`docs/` 等明確路徑。

## 4. Decisions and assumptions（方法與理由）

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **核對 Git 會儲存的位元組，不核對 checkout 的位元組。** 新增 `tests/app_support.py` 的 `assert_committed_lf(path, root=ROOT)`；backend、results、e2e 三個檢查對原本相同的檔案清單逐一呼叫它（page 的檢查見 D-11）。對 Git work tree 中的檔案，它檢查三件事：(1) 工作目錄除了 CRLF 之外沒有 CR（沒有孤立的 CR）；(2) `git add` 會儲存的內容恰好是把 CRLF 換成 LF 之後的位元組，即 `git hash-object -- <path>`（套用該 checkout 的 filters 與 autocrlf）等於 `git hash-object --no-filters --stdin` 對 LF 位元組的結果；(3) 已追蹤的檔案，index entry 是 `i/lf`（`git ls-files --eol`），而且 staged blob（`git show :<path>`）沒有 CR。 | 檢查的本意是「新檔以 LF commit」。Commit 取自 index，所以 (3) 直接核對將被 commit 的內容；(2) 核對下一次 `git add` 會放進 index 的內容。這個組合比 `tests/test_planner_pln2.py:1671` 更強：pln2 允許工作目錄有 CRLF 而不問 `git add` 會不會原樣儲存；這裡在 `core.autocrlf=false` 的 checkout 中，工作目錄的 CRLF 仍會失敗（第 5 節 M1-B2、M3a）。 |
| D-2 | 不採用 `.gitattributes`，也不改 git config。 | 派工內容明文排除。 |
| D-3 | **不弱化的論證。** 原檢查（工作目錄沒有 `\r\n`）會失敗的每一種情形，新檢查也會失敗，只有一個例外：工作目錄是 CRLF、而 Git 在 `git add` 時會把它存成 LF（`core.autocrlf=true`，即本機的 checkout）。這正是 PA-APP-C2 要排除的誤判，因為該情形下 commit 的是 LF。另一方面，新檢查對孤立的 CR、staged 或已 commit 的 CRLF blob（即使工作目錄是 LF）也會失敗，原檢查對這些都會通過。 | 第 5 節 M1、M2、M3 逐項證明。 |
| D-4 | **未追蹤的檔案**：只檢查 (1) 與 (2)，這就是 `git add` 會採用的內容；不 skip。所以在 `core.autocrlf=true` 下，新建的 CRLF 檔會通過（`git add` 會存成 LF），在 `core.autocrlf=false` 下會失敗。 | 本意是 commit 的位元組；四個檢查涵蓋的檔案目前都已追蹤，這個分支只在新增檔案、尚未 `git add` 時用到（M1-D1～D3）。 |
| D-5 | **在 Git checkout 之外**（找不到 `git` 程式，或 `git rev-parse --is-inside-work-tree` 以 128 與「not a git repository」結束）：工作目錄的位元組必須完全沒有 CR，否則失敗。其他任何 Git 錯誤（非預期的 return code 或訊息）都使檢查失敗。沒有任何情形會 skip。 | 在 checkout 之外沒有 blob 可讀，唯一能核對的就是檔案本身；這等於原本的檢查再加嚴（任何 CR 都不行），所以在那種環境下行為不會比現在弱，也不會默默通過 CRLF 檔。不選擇「checkout 之外一律失敗」，因為那會讓一份 LF 的原始碼副本（例如 `git archive` 的輸出）無故失敗，而這不是本檢查要防的事；不選擇 skip，因為派工內容禁止，而且會讓 CRLF 檔在那種環境下通過。附帶說明：既有的 `tests/test_app_backend.py` 的 `_status()`（`git status`，`check=True`）與 `tests/test_planner_pln2.py` 的 `test_lf_line_endings` 已經要求 Git checkout，所以全套在 checkout 之外本來就不會全數通過；本 work item 不改變那些測試（範圍之外）。 |
| D-6 | Helper 只執行唯讀的 Git 指令（`rev-parse`、`hash-object` 不加 `-w`、`ls-files`、`show`），不寫任何 object 或 index。 | 測試不應改動 repository。 |
| D-7 | 修改的三個測試檔中，helper 以函式內的 `from app_support import assert_committed_lf` 取得，不改檔首的 import 區。 | 派工內容要求只改四個檢查；函式內 import 讓 diff 完全落在四個檢查函式內。 |
| D-8 | `tests/test_app_e2e.py` 在主 checkout 的工作目錄是 CRLF（`i/lf w/crlf`）；修改時**保留它的 CRLF**（以 CRLF 寫入新的幾行），commit 時由 `core.autocrlf=true` 存成 LF。commit 後的 blob 經 `git show HEAD:tests/test_app_e2e.py` 核對沒有 CR，`git ls-files --eol` 仍是 `i/lf w/crlf`。 | 派工內容要求主 checkout 的全套在該檔仍是 CRLF 的狀態下執行，不得以重新 checkout「修好」它；「LF in everything you write」由 commit 的位元組滿足。另外三個測試檔與 `tests/app_support.py` 在工作目錄本來就是 LF，以 LF 寫入。 |
| D-9 | (2) 的已知限制：`core.autocrlf=true` 而 index 中的 blob 已含 CR 時，`git add` 依 Git 的「index 已有 CRLF 就不轉換」規則會原樣儲存 CRLF，但 `git hash-object` 可能仍算出 LF 的結果（M1-A4 觀測到 (2) 通過）。這種情形由 (3) 的 `i/lf` 檢查抓到（M1-A3、A4 失敗），所以整體結果正確。 | M1 的實際觀測。 |
| D-11 | **`tests/test_app_page.py:1449` 的檢查不修改，該部分 BLOCKED（required authority = Design Authority）。** 第一個 commit `91e3534` 也改了這個檢查，主 checkout 的全套因此得到 `1 failed, 10541 passed`，失敗的是 `tests/test_app_results.py::test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`。該測試（R-41-1，CL-APP-14 (i)）把 `tests/test_app_page.py` 釘在 APP-2 版本（`635b077`）的 SHA-256 加上兩行授權的修改；任何其他修改都使它失敗。要改 page 的 LF 檢查，就必須改 R-41-1 的 `AUTHORIZED_LINES`／行號（另一個測試，派工內容禁止），或由 DA 另定 CL-APP-14 的授權範圍。這屬於修改既有 invariant，依 `gov-executor` 的規則停止該部分。第二個 commit `8cb4a4e` 把 `tests/test_app_page.py` 還原為 `b61646d` 的內容（`git diff b61646d..HEAD -- tests/test_app_page.py` 為空）。 | 主 checkout 第一次全套的實際結果（第 5 節 V-1）；CL-APP-14 (i) 的檢查原文見 `tests/test_app_results.py` 的 R-41-1 段落。 |
| D-12 | 附帶發現：R-41-1 本身也讀 `tests/test_app_page.py` 的**工作目錄位元組**計算 SHA-256，所以當該檔在工作目錄是 CRLF 時，它與 page 的 LF 檢查會一起失敗（第 5 節 M4 實測）。它不在 PA-APP-C2 列出的四個檢查之內，本 work item 不修改它。 | M4 的實際觀測。 |
| D-10 | 第一次以 shell heredoc 寫 helper 時，工具把 `\\r` 轉成了真正的 CR 位元組（`git ls-files --eol` 顯示 `w/-text`）。發現後以 `git show HEAD:tests/app_support.py` 還原該檔，改以 Write 工具寫出的 scratch 檔套用修改，並確認 commit 前五個檔都是 `i/lf`、helper 原始碼沒有 CR。 | 過程紀錄；沒有進入任何 commit。 |

## 5. Verification（self-verification）

Evidence 的原始輸出在 Executor 的 scratchpad（`C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/eol/`：`main-pytest-91e3534.txt`、`main-pre.txt`、`main-pytest.txt`、`lf-pre.txt`、`lf-pytest.txt`、`m1.out`、`m2.out`，以及 mutation 腳本 `mutation_m1.py`、`mutation_m2_m3.sh`）。Scratchpad 不在 repo 內，可能被清除；下列摘錄是結果的紀錄。

| # | 方法 | 結果 |
| --- | --- | --- |
| V-1 | 主 checkout，`91e3534`，`.venv/Scripts/python.exe -m pytest -q` | `1 failed, 10541 passed in 551.82s`。`FAILED tests/test_app_results.py::test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`（`AssertionError: assert '6b2fa9082d6b...0cf89a24ed51d' == '7ffad655527a...d87670515ba98'`）。成因見 D-11；**不記為通過** |
| V-2 | **主 checkout**，`8cb4a4e`，`core.autocrlf=true`，`tests/test_app_e2e.py` 仍是 CRLF（沒有重新 checkout）。執行前（2026-11-26T14:44:47+08:00）的 `git ls-files --eol tests/test_app_*.py tests/app_support.py`：`app_support.py i/lf w/lf`、`test_app_backend.py i/lf w/lf`、**`test_app_e2e.py i/lf w/crlf`**、`test_app_page.py i/lf w/lf`、`test_app_results.py i/lf w/lf`。`git status --short` 只有本 worklog 與 `docs/review/ui-delta-review-20261120.zip`（皆未追蹤，不在 `app/`、`tests/`）。執行後 e2e 仍是 `i/lf w/crlf` | **`10542 passed in 321.56s (0:05:21)`** |
| V-3 | **LF worktree**：`git -c core.autocrlf=false worktree add --detach C:/Users/yotsu/AppData/Local/Temp/eolgate 8cb4a4e`；自己的 `.venv`（`jsonschema 4.26.0`、`pytest 9.2.0`、`streamlit 1.67.0`；沒有安裝本專案）；`PYTEST_DEBUG_TEMPROOT=C:/Users/yotsu/AppData/Local/Temp/eolgate/.pytest-tmp`。執行前（2026-11-26T14:52:16+08:00）四個 APP 測試檔都是 `i/lf w/lf`；之後的 git 指令的有效 `core.autocrlf` 仍是 `true`（只影響 checkout） | **`10542 passed in 273.02s (0:04:33)`** |
| V-4 | 改動後的四個檢查單獨執行（主 checkout，commit 前） | `4 passed` |
| V-5 | R-41-1 與 page 檢查在還原後單獨執行（主 checkout） | `2 passed` |
| V-6 | `git diff --stat b61646d..8cb4a4e` | `tests/app_support.py` +67；`tests/test_app_backend.py`、`tests/test_app_e2e.py`、`tests/test_app_results.py` 各 +4／−1；`tests/test_app_page.py` 沒有差異。`tests/app_support.py` 的 diff 沒有任何刪除行 |
| V-7 | Commit 後 `git show HEAD:tests/test_app_e2e.py` 的 CR 數 | 0（blob 是 LF） |

### 5.1 Mutation

**M1：scratch repository 中的 helper**（`mutation_m1.py`；`git init` 在 scratchpad 內新建、不在任何 repo 之下，結束時整個目錄刪除，`scratch removed: True`）。全部符合預期：

| Case | 預期 | 結果 |
| --- | --- | --- |
| A1 committed CRLF blob（`i/crlf`），工作目錄 CRLF，autocrlf=false | FAIL | FAIL（git add would store a CR） |
| A2 committed CRLF blob，工作目錄 LF（未 stage），autocrlf=false | FAIL | FAIL（`i/crlf`） |
| A3 同 A2，autocrlf=true | FAIL | FAIL（`i/crlf`） |
| A4 committed CRLF blob，工作目錄 CRLF，autocrlf=true | FAIL | FAIL（`i/crlf`；見 D-9） |
| B1 committed LF，工作目錄 LF | pass | pass |
| B2 committed LF，工作目錄 CRLF，autocrlf=false | FAIL | FAIL（git add would store a CR） |
| B3 committed LF，工作目錄 CRLF，autocrlf=true（本機的情形） | pass | pass |
| B4 孤立的 CR | FAIL | FAIL（a lone CR） |
| C1 staged（未 commit）CRLF blob，工作目錄 LF | FAIL | FAIL（`i/crlf`） |
| D1／D2／D3 未追蹤：LF／CRLF＋false／CRLF＋true | pass／FAIL／pass | pass／FAIL／pass |
| E1／E2 Git work tree 之外：LF／CRLF | pass／FAIL | pass／FAIL（a CR outside a Git work tree） |

**M2：真實檢查對 staged／committed CRLF blob**（LF worktree，`mutation_m2_m3.sh`）。以 worktree index 的**複本**（`GIT_INDEX_FILE`）與 scratch object 目錄（`GIT_OBJECT_DIRECTORY`，`GIT_ALTERNATE_OBJECT_DIRECTORIES` 指向 repo 的 objects）把 CRLF blob 放進 index，所以 repo 的 objects 與 index 都沒有被寫入：

- M2a：stage `tests/app_support.py` 的 CRLF blob（`i/crlf`）→ `3 failed, 1 passed`。backend、results、e2e 三個檢查都以 `('app_support.py', b'i/crlf  w/lf ...')` 失敗；page 的檢查（未修改，讀工作目錄）通過。
- M2b：stage 四個測試檔各自的 CRLF blob → `3 failed, 1 passed`。三個檢查各自以自己的檔名失敗；page 的檢查通過（它看不到 blob，D-11 的剩餘缺口）。
- 對照：不重導、真實 index → `4 passed`。
- 清理：scratch 目錄刪除；五個 CRLF blob（`2d9ca12…`、`d48cf29…`、`e730738…`、`684d7f9…`、`8af55b8…`）以 `git cat-file -e` 核對都**不在** project repository；worktree 的 `git status --porcelain -- app tests` 為空。

**M3：真實檢查對 `core.autocrlf=false` 下的 CRLF 工作目錄**：把 worktree 的 `tests/test_app_e2e.py` 改成 CRLF（`i/lf w/crlf`）。以環境變數 `GIT_CONFIG_COUNT`/`KEY_0`/`VALUE_0` 使有效的 `core.autocrlf=false` → `1 failed, 3 passed`（e2e：`git add would store a CR`）；有效值 `true` → `4 passed`。之後以 `git show HEAD:` 還原（`i/lf w/lf`）。

**M4：剩餘的 checkout 依賴**：把 worktree 的 `tests/test_app_page.py` 改成 CRLF（`core.autocrlf=true`）→ `2 failed, 3 passed`：page 的 LF 檢查與 R-41-1 都失敗，另外三個檢查通過。之後還原（`i/lf w/lf`）。

結論：三個改過的檢查在 CRLF blob（staged 或 committed）、`git add` 會原樣儲存的 CRLF、孤立 CR 與 checkout 之外的 CRLF 都會失敗，只在 Git 實際會存 LF 的情形通過。page 的檢查與 R-41-1 仍依賴 checkout 的換行。

## 6. Artifacts

| 產物 | 版本 |
| --- | --- |
| `tests/app_support.py`（新增 `assert_committed_lf` 一節與 `os`、`subprocess` import、docstring 一條） | `91e3534` |
| `tests/test_app_backend.py`、`tests/test_app_results.py`、`tests/test_app_e2e.py` 的 LF 檢查 | `91e3534` |
| `tests/test_app_page.py`：在 `91e3534` 修改，`8cb4a4e` 還原為 `b61646d` 的內容 | `8cb4a4e` |
| 本 worklog | record-only commit（本檔之後的 commit） |
| Dedicated worktree `eolgate`（兩次建立） | 都已移除 |

## 7. Audit status

- Lightweight；Bindings 第 5 節：預設不要求 independent audit，本 work item 也沒有觸發條件（acceptor 沒有要求；DA 沒有裁決要求；不涉及高風險類別 H-1～H-3：只改測試，只用合成資料與 repo 自己的原始碼）。
- **完成且依 policy 未要求 independent audit。** 這不是 audit PASS。第 5 節是 Executor 的 self-verification，不是 formal audit。
- 沒有任何 API 呼叫（Anthropic 或其他），沒有付費動作。

## 8. Remaining work 與 concerns

| ID | 內容 | Owner | Required authority |
| --- | --- | --- | --- |
| **Q-DA-EOL-1** | **（阻擋）** PA-APP-C2 要求四個檢查都不受換行設定影響，但 `tests/test_app_page.py:1449` 的檢查一改，`tests/test_app_results.py::test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`（R-41-1，CL-APP-14 (i)）就失敗，因為它把 `tests/test_app_page.py` 釘在 APP-2 的 SHA-256 加兩行授權的修改。**請 DA 裁決**：(a) 是否授權 `tests/test_app_page.py` 的第三處修改（把它的 LF 檢查改為呼叫 `assert_committed_lf`，與另外三個相同），並同時授權修改 R-41-1 的 `AUTHORIZED_LINES` 與 `changed == [1045, 1160]`（R-41-1 在本派工中屬「其他測試」，不得修改）；(b) 是否也讓 R-41-1 不受換行影響（例如在計算 SHA-256 前先把 CRLF 正規化成 LF，或改讀 `git show :tests/test_app_page.py`），因為 M4 證明它本身在 page 檔是 CRLF 時也會失敗；(c) 或其他做法。在裁決之前，PA-APP-C2 只部分滿足：在 `tests/test_app_page.py` 的工作目錄是 CRLF 的 checkout（例如以 `core.autocrlf=true` 重新 checkout 它），全套仍有兩項會失敗 | DA（裁決）；Orchestrator／派工者（傳遞） | Design Authority |
| C-1 | 全新的 `core.autocrlf=true` checkout（所有檔案都是 CRLF）的全套：**NOT RUN**。V-2 只證明主 checkout 現在的狀態（只有 e2e 是 CRLF）。M4 已顯示至少 page 的檢查與 R-41-1 在那種 checkout 會失敗；PA-APP-C2 列出的四個以外是否還有其他依賴換行的測試，NOT VERIFIED。建議在 Q-DA-EOL-1 裁決後，以 `git -c core.autocrlf=true worktree add` 的 checkout 跑一次全套 | DA（決定是否列為 release gate 的證據）；之後的 Executor | Design Authority |
| C-2 | Helper 需要 `git` 程式（在 Git work tree 中）。這與既有的 `_status()`、pln2 的 `test_lf_line_endings` 相同，不是新增的環境需求；checkout 之外的行為見 D-5 | 無需處置（記錄） | — |
| C-3 | PA-APP-C1 仍有效：在 Q-DA-EOL-1 解決之前，記錄 SPEC-APP 的全套 gate 仍須依 C1 的做法。V-2 是主 checkout 在其現況下的結果，不等於 fresh clone | Orchestrator（記錄）；acceptor（release gate） | Orchestrator；acceptor |

## 9. Binding（Bindings 第 3.6 節，自我觀測）

- agentId `af6e1d09ebc805d77`：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-af6e1d09ebc805d77.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description`「Executor: Lightweight TI-APP-EOL-1」，`model`／`pickedEffortModel` 是 `claude-opus-5-5`。
- 結案前（本 worklog commit 之前）的觀測：(`claude-opus-5-5`, `high`) 106 則；另有 1 則 `model` 為 `<synthetic>`、effort 為空的 assistant 項目，時間上對應派工者所說的網路中斷與 API error，是 harness 產生的錯誤訊息，不是模型輸出。所以模型輸出的集合只有一個元素。是否把該項視為改變點，由派工者依第 3.6 節判定。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內。
- 沒有 escalation、沒有替代；沒有使用 bounded assignments。

## 10. 第二階段：依 DA 裁決實作（`decision-20261126-app-eol-qda.md`，CL-APP-22）

同一 work item、同一 worklog identity、同一 Executor context（agentId `af6e1d09ebc805d77`）；起點是 branch `app-test-eol-fix` 的 `8712690`（DA record-only commit）。

### 10.1 Contract reference 與派工者的決定

- **Q-DA-EOL-1** 由 `docs/governance/records/decisions/decision-20261126-app-eol-qda.md` 裁決：採 (a)＋(b)，R-EOL-1～R-EOL-5；`derivation-spec-app.md` §13 追加 CL-APP-22。第 8 節的 Q-DA-EOL-1 因此**結案**。
- **C-1** 由同一 record §2.3 處置：需要一次全新的 `core.autocrlf=true` checkout 的全套，以主 checkout 的 `.venv` 執行，不 `pip install`、不連網（R-EOL-4）。已執行，結果見 10.4，C-1 **結案**。
- **派工者的決定一：`<synthetic>`**（派工者原文的轉述，判定屬派工者，Bindings 第 3.6 節）：transcript 中唯一的 `<synthetic>` 項目是 harness 在網路中斷時產生的 API error 訊息，與 Run 3 事件 61、64、67 的先例相同；派工者判定它**不是改變點**，本 Executor 的 binding 仍是 (`claude-opus-5-5`, `high`)。DA record §2.4 對此沒有異議。
- **派工者的決定二：網路**（同上）：第一階段在 `eolgate` worktree venv 的 `pip install` 在派工範圍內——原派工內容明文允許「no network beyond `pip install` in the worktree venv」，與 Run 3～5 的 review worktree 做法相同，只連到套件索引下載三個固定版本的套件。第二階段的 R-EOL-4 三次全套都沒有任何網路活動。（DA record §2.5 的觀察由派工者以此記錄。）

### 10.2 實作（commit `c578557`）

- **R-EOL-1**：`tests/test_app_page.py` 只改 `test_e8_the_new_files_use_lf` 的本體（APP-2 的第 1448～1449 行，兩行改為六行）；`def` 行與其他每一行不變。新本體：docstring 一行、函式內的 `from app_support import assert_committed_lf`、空行、`files = APP2_FILES + [ROOT / "tests" / "app_support.py", Path(__file__)]`、`for path in files:`、`assert_committed_lf(path)`。檔案清單與 APP-2 相同。
- **R-EOL-2**：`tests/test_app_results.py` 只改 R-41-1 的區塊：註解改為三處授權修改並說明換行的分工；`AUTHORIZED_LINES` 加入第三組（舊：APP-2 的兩行；新：上述本體，逐字；套用腳本在寫入後以 `exec` 取出 `AUTHORIZED_LINES[2]` 並斷言它等於 page 實際寫入的新舊兩段）；函式內讀檔後 `.replace("\r\n", "\n")`（孤立 CR 保留）；保留「每個新區塊恰好一次、舊區塊不存在」與 SHA-256（`APP2_PAGE_TEST_SHA256` 不變）兩項核對；`changed == [1045, 1160]` 與行數相同的核對換成 `difflib.SequenceMatcher(None, restored.split("\n"), current.split("\n"), autojunk=False)`，非 `equal` 的 opcode 的 APP-2 起始行必須恰好是 `[1045, 1160, 1448]`。函式名稱不改（record §2.2 允許）。
- `tests/app_support.py` 與 backend、results、e2e 三個已轉換的 LF 檢查沒有改動。
- `git diff --stat b61646d..HEAD -- tests`：`tests/app_support.py` +67；`tests/test_app_backend.py` 5（+4／−1）；`tests/test_app_e2e.py` 5（+4／−1）；`tests/test_app_page.py` 8（+6／−2）；`tests/test_app_results.py` 26（+20／−6）；共 101 insertions、10 deletions。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-13 | 新本體以 `files = …` 再 `for path in files:`，不沿用 APP-2 的 `for path in APP2_FILES + [...]:` 原行。 | 若保留那一行，`SequenceMatcher` 會把它配成 `equal`，第三處修改就變成兩個非 `equal` 區塊（1448 的 insert 與 1449 的 replace），與 R-EOL-2 的「恰好三個、起始於 1448」矛盾。改成兩行後，第三處是單一的 `replace`（APP-2 1448～1449 → 目前 1448～1453），檔案清單與呼叫方式不變（R-EOL-1「同一份檔案清單、逐一呼叫」）。核對：`git show 635b077:tests/test_app_page.py` 與目前檔案的非 `equal` opcode 是 `replace 1045`、`replace 1160`、`replace 1448-1449→1448-1453`。 |
| D-14 | R-41-1 以 `split("\n")` 切行，不用 `splitlines()`。 | `splitlines()` 會把孤立的 CR 也當成換行；以 `\n` 切行，孤立 CR 留在行內，與正規化「只換 CRLF」一致。孤立 CR 本來就會先使 SHA-256 不符（M8）。 |
| D-15 | 本體加 docstring 一行，與另外三個已轉換的檢查同一形式。 | record §2.2 第 1 點「與另外三個檢查同一形式」；它是函式本體的一部分，已逐字寫入第三組授權區塊。 |

### 10.3 Mutation M5～M8（R-EOL-3）

在 LF worktree `C:/Users/yotsu/AppData/Local/Temp/eollf`（`c578557`，`core.autocrlf=false` 建立）執行，主 checkout 的 `.venv`；只跑 page 的 LF 檢查與 R-41-1；每次 mutation 後以 `git show HEAD:` 還原（每次都確認 `i/lf w/lf`）。M7 以 index 複本與 scratch object 目錄進行（同 M2），project repository 的 objects 與 index 都沒有被寫入：兩個 CRLF blob（`0144ebb…`、`2d9ca12…`）以 `git cat-file -e` 核對都不在 project repository；scratch 目錄已刪除；結束時 worktree 的 `git status --porcelain -- app tests` 為空。腳本與輸出：scratchpad 的 `mutation_m5_m8.sh`、`m5.out`、`m5-redo.out`。

| Case | 預期 | 結果 |
| --- | --- | --- |
| 對照（未修改） | 2 passed | `2 passed` |
| M5a 授權區塊以外改一個字元（第一次：第 10 行 `annotations` → `annotationz`） | R-41-1 失敗 | **無效的 mutation**：該行是 `from __future__ import …`，改字使模組無法 import，pytest 以 collection error 中止，R-41-1 沒有執行。改用 M5a′ |
| M5a′ 授權區塊以外改一個字元（第 3 行 module docstring：`Headless` → `Headlesz`） | R-41-1 失敗 | `1 failed, 1 passed`（R-41-1 失敗，LF 檢查通過） |
| M5b 授權區塊以外加一行（第 20 行之後 `# added`） | R-41-1 失敗 | `1 failed, 1 passed`（R-41-1 失敗） |
| M5c 第三組授權區塊被改（檔案清單多一個檔） | R-41-1 失敗 | `1 failed, 1 passed`（R-41-1 失敗） |
| M5d 同 M5a 的無效 mutation，加 CRLF | — | 同 M5a，collection error，改用 M5d′ |
| M5d′ CRLF 工作目錄（`i/lf w/crlf`）加上 M5a′ 的一字元修改 | R-41-1 失敗（正規化之後仍抓到） | `1 failed, 1 passed`（R-41-1 失敗） |
| M6a page 檔工作目錄 CRLF（`i/lf w/crlf`），有效 `core.autocrlf=true` | 兩者都通過 | `2 passed` |
| M6b 同上，有效 `core.autocrlf=false`（環境變數 `GIT_CONFIG_*`） | page 的 LF 檢查失敗，R-41-1 通過 | `1 failed, 1 passed`（`test_e8_the_new_files_use_lf` 失敗） |
| M7 staged CRLF blob：`tests/test_app_page.py`（`i/crlf w/lf`） | page 的 LF 檢查失敗，R-41-1 通過 | `1 failed, 1 passed` |
| M7 staged CRLF blob：`tests/app_support.py`（`i/crlf w/lf`） | page 的 LF 檢查失敗，R-41-1 通過 | `1 failed, 1 passed` |
| M8 孤立的 CR（第 3 行 docstring 中；CR 1、CRLF 0） | 兩者都失敗 | `2 failed` |

「committed」的 CRLF blob 由 M1-A1～A4 在 scratch repository 實際 commit 驗證（第 5.1 節）；M7 的 staged blob 就是下一次 commit 會取的內容。

### 10.4 三次全套（R-EOL-4）

三次都以主 checkout 的 `D:\nchu\2026\AIoT\git_repository\moto-touring-copilot\.venv\Scripts\python.exe -m pytest -q`，subject `c578557fe676202574117b6dc91707700cdfeec9`；沒有建立新的 venv、沒有 `pip install`、沒有網路。主 `.venv` 沒有安裝本專案（`pip show moto-copilot`：not found），程式由 `pyproject.toml` 的 `pythonpath = ["src"]` 與 `tests/app_support.py` 的 `app/` 路徑從各自的 checkout 匯入。

| # | Checkout | `--eol` 與匯入位置 | 結果 |
| --- | --- | --- | --- |
| 1 | **全新的 `core.autocrlf=true` worktree**：`git -c core.autocrlf=true worktree add --detach C:/Users/yotsu/AppData/Local/Temp/eolcrlf c578557`；`PYTEST_DEBUG_TEMPROOT=C:/Users/yotsu/AppData/Local/Temp/eolcrlf/.pytest-tmp` | 執行前（2026-11-26T15:30:00+08:00）：`tests/app_support.py`、`test_app_backend.py`、`test_app_e2e.py`、`test_app_page.py`、`test_app_results.py` 全部 **`i/lf w/crlf`**；追蹤中的檔案 457／519 是 `w/crlf`（`.py` 145／145）。以觀察用的 pytest plugin（scratchpad `probe/eolprobe.py`，只在 session 結束時印出 `__file__`）跑一個測試：`moto_copilot` → `C:\Users\yotsu\AppData\Local\Temp\eolcrlf\src\moto_copilot\__init__.py`；`mtc_app` → `…\eolcrlf\app\mtc_app\__init__.py`；`mtc_demo` → `…\eolcrlf\app\mtc_demo\__init__.py`；`app_support` → `…\eolcrlf\tests\app_support.py`；rootdir `C:\Users\yotsu\AppData\Local\Temp\eolcrlf`。執行後 `git status --porcelain -- app tests src` 為空 | **`10542 passed in 548.96s (0:09:08)`**。沒有任何失敗，所以 R-EOL-4 的「四個以外的測試失敗則停止」沒有發生 |
| 2 | **主 checkout**（`core.autocrlf=true`） | 執行前（2026-11-26T15:39:56+08:00）：`tests/test_app_e2e.py` **`i/lf w/crlf`**，其他四個 `i/lf w/lf`；`git status --short` 只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`；執行後 e2e 仍是 `i/lf w/crlf` | **`10542 passed in 537.26s (0:08:57)`** |
| 3 | **LF worktree**：`git -c core.autocrlf=false worktree add --detach C:/Users/yotsu/AppData/Local/Temp/eollf c578557`；`PYTEST_DEBUG_TEMPROOT=C:/Users/yotsu/AppData/Local/Temp/eollf/.pytest-tmp` | 執行前（2026-11-26T15:49:22+08:00）：五個檔都是 `i/lf w/lf`；追蹤中的檔案 0／519 是 `w/crlf`；匯入位置都在 `C:\Users\yotsu\AppData\Local\Temp\eollf\`（同上的 probe） | **`10542 passed in 563.63s (0:09:23)`** |

兩個 worktree 都已以 `git worktree remove --force` 移除（`git worktree list` 不再有 `eolcrlf`、`eollf`、`eolgate`；目錄已不存在）。原始輸出：scratchpad 的 `crlf-pre.txt`、`crlf-pytest.txt`、`main2-pre.txt`、`main2-pytest.txt`、`lf2-pre.txt`、`lf2-pytest.txt`。

### 10.5 Audit status、API 與剩餘事項

- **完成且依 policy 未要求 independent audit**（Bindings 第 5 節；DA record §5 也不要求）。這不是 audit PASS；第 5、10 節是 Executor 的 self-verification。
- **沒有任何 API 或 LLM 呼叫**；沒有付費動作。第二階段沒有任何網路活動。沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或 holdout；沒有執行 `experiments/` 腳本；搜尋與閱讀都在 `tests/`、`docs/` 內。
- 第 8 節的狀態更新：Q-DA-EOL-1 結案（10.1）；C-1 結案（10.4 第 1 列）；C-2 不變（記錄）；C-3：PA-APP-C1 是否解除、PA-APP-C2 是否滿足，由 **DA** 依本 worklog 確認（R-EOL-5），release gate 屬 **acceptor**（RB-1）。
- 新的 concern：無。

### 10.6 Binding（自我觀測，第二階段結束、本 worklog commit 之前）

agentId `af6e1d09ebc805d77`：(`claude-opus-5-5`, `high`) 168 則；`<synthetic>`（effort 空）1 則，即 10.1 派工者已判定不是改變點的那一則；沒有新的 `<synthetic>` 或其他 model。這是自我觀測；派工者在採用 return 前依 Bindings 第 3.6 節全程核對。
