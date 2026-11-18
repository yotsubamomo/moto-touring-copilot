# Worklog — Issue #17（SPEC-E1 E1-1）E1 Lite 分析計畫文件 `E1-AP-v1`

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #17（SPEC-E1 E1-1），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **cycle 1 R1 PASS（`audit/issue-17-c1-r1.md`，受審 subject `b6a66a9`，implementation `17809df`），沒有 finding；C-17-1～C-17-3 已由 `decision-20261118-issue17-c171.md` 裁決，#17 不需要修改（第 10 節）。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。** 以下為先前狀態：**Executor 工作完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(4) 都有證據（第 6 節），pytest `2307 passed`；concerns 都不阻擋本 Ticket（第 7 節）。Independent audit 尚未進行（第 8 節）。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run3-e1-rte`；BASE `a3ba372`（`a3ba3724245c54823da53b9900a18d50a708c37c`）；實作 commit **`17809df97753f9505325b172d45fab80f67af406`**（`17809df`）。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-18 |

## 1. Contract reference

- **Ticket**：Issue #17 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-17-body.md`）以 `sha256sum` 重算為 `5323ce915bc9ccae064a5d9b90d445242212649ce51ffcd6daa6a3172a481b3d`，等於派工內容所述 run record 第 4 節的值。內文是 SPEC-E1 第 6.0 節全文＋第 6.1 節全文＋引用行（SPEC-E1 v1，commit `f61768d`，第 4 節；OC-1）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md`）：第 4.1 節 AP-1～AP-13、第 4.1.1 節、第 4.1.2 節 AQ-1～AQ-3、第 4.2 節 RE-1～RE-9、第 5 節（G-2、G-13 與「凍結之後」一段）、第 6.0 節（禁令、E-1～E-7）、第 6.1 節（E1-1 的範圍、AC、排除、依賴、AB、高風險類別 H-3）。`git diff f61768d a3ba372 -- docs/governance/records/decisions/derivation-spec-e1.md` 為空：Issue 引用的 commit 與 BASE 的內容相同。`git diff --stat 354cf4f a3ba372 -- src tests experiments DESIGN.md docs/spec` 為空（SPEC-E1 引用 `354cf4f` 的內容，之後沒有程式或文件的變動）。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）§2.1 第 5 項、§4.2。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.3（H-3，判定第 2、4 項）、§5（Executor self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-af9e90040cf4cd064.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #17 E1-1」。
- Executor 自行觀測（`17809df` 之後、寫本 worklog 之前，以第 3.6 節的掃描方式）：agentId `af9e90040cf4cd064`，(`claude-opus-5-5`, `high`) 47 則，集合只有一個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個數字內，Orchestrator 採用本 return 前須自行核對全部 assistant 訊息。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3（全文）、Implementation Profile §3–§5、§9、治理 §3.5、§3.7、§3.8、SPEC-E1（全文）、Issue #17 原文（核對雜湊）、高風險類別 record §3.3、§5、`DESIGN.md` §6.1、§6.2（核對背景，沒有作為轉寫來源）、worklog `issue-15.md`（格式參考）、`docs/conventions/git-commit-rules.md`、`pyproject.toml`、`tests/conftest.py`、`contracts/schemas.py` 中 `trip_id` 的樣式（`^T\d{3}$`）。`experiments/` 只看了已追蹤檔案的清單，沒有讀或執行其中任何檔案。
2. 以 session scratchpad 的產生腳本（`gen_plan.py`，不在 repo 內）從 SPEC-E1 的表格列**機械地**取出 AP-1～AP-13 的「項目」「決定」兩欄、RE-1～RE-9 的「規則」欄與第 4.1.1 節的段落，套用第 4 節 D-17-2 的兩處編輯處理後寫成 `experiments/e1_lite/ANALYSIS_PLAN.md`；檔首、第 0 節（讀法、AQ 的現況）、第 4 節（凍結之後的順序）、第 5 節（用語與限制）是依 SPEC-E1 寫的固定文字。之後只以 Edit 在第 5 節「已知的污染」一句補上 `DESIGN.md` §6.2 的出處。取用列時檢查每一列以 ` | ` 切開恰為 4 欄（AP）或 2 欄（RE）。
3. 新增 `tests/test_e1_analysis_plan.py`（63 個案例）：以同樣的切法讀 SPEC-E1，逐項比對計畫（只允許 D-17-2 的封閉清單），另檢查 AC 列出的數值、AC(2) 的陳述、AC(3) 的禁止內容與 E-7 的用語。
4. 突變檢查（第 6 節 E-6）：32 種突變全部被測試抓到。
5. 全套 pytest：`2307 passed`（E-1）。
6. 依 SA-1 在 topic branch 作本機 commit `17809df`；commit 前以 `git diff --cached --name-only` 確認暫存的只有上列 2 個檔案，不含 `.env`、GPX、FIT、`data/` 或測試的暫存檔。
7. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有讀或執行 `experiments/` 下既有的任何檔案；沒有發出網路請求；沒有修改 `DESIGN.md`、`docs/spec/`、`docs/requirement/`、`docs/ui/`、`prototype/`、`app/` 或任何 decision／audit／run record。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-17-1 | AP 與 RE 各項以 `### <ID> <項目>` 標題加一段原文呈現，不用表格：AP-6 的決定含未跳脫的 `\|e\|`、`\|預測 − 實際\|`，放進 Markdown 表格會切壞欄位；段落形式可原樣保留 | HOW；不改變文字 |
| D-17-2 | **編輯處理的封閉清單**（測試 `EDITORIAL_SUBSTITUTIONS`）：(1) AP-11「見第 4.2 節 RE-1～RE-9」→「見本計畫第 3 節 RE-1～RE-9」（交叉引用改指本檔）；(2) RE-1「另加 `data/private/cr01/routing_c1_candidates.json` 的候選名稱」→「另加 C1 的候選地標名稱（版控外的私有清單；它的位置見 SPEC-E1 RE-1）」。其他每一項與 SPEC-E1 逐字相同 | (1) 原文的「第 4.2 節」在計畫中會指錯地方；(2) AC(3)「不含……私有檔名或路徑」。條件（acceptor 依 AQ-3 授權時另加 C1 的候選名稱）不變 |
| D-17-3 | AC(3) 的「不含任何 `trip_id`」讀作不含行程代號的**值**（契約 1 的 `^T\d{3}$`）；欄位名稱 `trip_id` 出現在 AP-12（「沒有 `trip_id`」）是 SPEC-E1 的原文。「日期時間（寫定日期除外）」讀作字面：除了檔首的寫定日期，計畫不含任何日期或時刻。因此 SPEC-E1 依據欄與 AQ 中的決定日期（例如 AQ-1 的指示日期、AP-5 依據欄的裁決日期）不轉寫，改以 SPEC-E1 的 ID 追溯；第 4 節的「不是 12/5 的條件」寫成「不是凍結本身的條件」 | AC(3)；同一 AC 把座標與日期時間並列，可見指的是值。依據欄不是計畫的條件（AC(1) 要的是「每一項都出現，數值與條件相同」），計畫第 0 節寫明每項的性質與依據見 SPEC-E1 同一 ID |
| D-17-4 | 計畫不轉寫 SPEC-E1 第 4.1 節的「性質與依據」欄，只在第 0 節指向它；AQ-1～AQ-3 以「事項／現況／對計畫的影響」三欄轉述第 4.1.2 節，去掉日期與私有路徑（D-17-2、D-17-3）；AQ-2 的「屬第 5.3 節的 contract change」寫成「屬 contract change（SPEC-E1 第 4.1.2 節 AQ-2）」（見 C-17-2） | 第 6.1 節範圍：轉寫的對象是 AP、RE、4.1.1 與「凍結之後」；AQ 要列的是現況 |
| D-17-5 | 第 4 節（凍結之後）把 SPEC-E1 第 5 節的一段拆成 1～5 的編號清單，順序與原文相同（測試核對），並加一句指向 G-13（解封的前提）的引用 | 第 6.1 節範圍「第 5 節『凍結之後』一段的執行順序」；G-13 是同一節的內容，只引用不轉述 |
| D-17-6 | 第 5 節「用語與限制」重述 AC(2) 要求的陳述，每句附出處（AP-2、AP-7、AP-10、AP-12、RE-8、第 1 節、`DESIGN.md` §6.2、SPEC-E1 E-7）。「啟發式門檻沒有驗證過」一句列出 AP-8 與 RE-2、RE-3、RE-5 的門檻；這是 AC(2) 與 E-7 要求的陳述，不是新的計畫內容 | AC(2)；E-7 |
| D-17-7 | 寫定日期是 `2026-11-18`：實作 commit `17809df` 的 committer date 是 `2026-11-18 20:21:14 +0800`，與檔首相同（AP-13「加入 commit 的日期」） | `git log -1 --format=%cd --date=iso 17809df` |
| D-17-8 | 測試直接讀已追蹤的 SPEC-E1 record 作為 oracle（不是在測試中複製一份）。SPEC-E1 若之後改版而計畫沒有跟著發布新版本，測試會失敗；這是 AP-13 想要的結果 | 讓 AC(1) 的「和 SPEC-E1 相同」可以機械核對 |

## 5. Artifacts

| 檔案 | 變更（`a3ba372` → `17809df`） | 已提交內容的 SHA-256（`git show 17809df:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| `experiments/e1_lite/ANALYSIS_PLAN.md` | 新檔：E1 Lite 分析計畫 `E1-AP-v1`（147 行） | `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf` |
| `tests/test_e1_analysis_plan.py` | 新檔：計畫與 SPEC-E1 的一致性測試（340 行，63 個案例） | `6eeac6cf1ae547bb6136f32af6e28118aa01889e364f48818428f954a0ebe2d4` |

`git diff --stat a3ba372 17809df`：2 files changed, 487 insertions(+)。沒有修改任何既有檔案。

### 5.1 AC(4)：計畫的每一段 ↔ SPEC-E1 的 ID

| 計畫的段落 | SPEC-E1 的來源 | 轉寫方式 |
| --- | --- | --- |
| 檔首（`plan_id: E1-AP-v1`、寫定日期、「讀取任何保留行程之後不改」、依據的 Spec、OC-1、Ticket、只有 E1 Lite） | 第 6.1 節 E1-1 範圍；AP-13；第 5 節 G-2 | 依範圍的要求寫 |
| 第 0 節 讀法、編輯處理 | —（D-17-2、D-17-3、D-17-4） | 說明文字，不是計畫內容 |
| 第 0 節 待 acceptor 的事項 AQ-1、AQ-2、AQ-3 | 第 4.1.2 節 AQ-1、AQ-2、AQ-3 | 轉述現況與影響（D-17-4） |
| 第 1 節 已寫定、原樣寫入計畫的項目 | 第 4.1.1 節 | 逐字 |
| 第 2 節 AP-1 資料範圍 … AP-13 計畫的版本與不變 | 第 4.1 節 AP-1 … AP-13（「項目」「決定」欄） | 逐字（AP-11 依 D-17-2 (1)） |
| 第 3 節 RE-1 … RE-9 | 第 4.2 節 RE-1 … RE-9；AP-11 | 逐字（RE-1 依 D-17-2 (2)） |
| 第 4 節 凍結之後的執行順序 1～5 | 第 5 節「凍結之後」一段；G-13 的引用 | 拆成清單，順序不變（D-17-5） |
| 第 5 節 用語與限制 | AP-2、AP-7、AP-10、AP-12、RE-8、第 4.1.1 節；第 6.0 節 E-7；第 6.1 節 AC(2) | 重述並附出處（D-17-6） |

## 6. Verification

### E-1 pytest（subject `17809df`）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出：

```text
........................................................................ [  3%]
........................................................................ [  6%]
........................................................................ [  9%]
........................................................................ [ 12%]
........................................................................ [ 15%]
........................................................................ [ 18%]
........................................................................ [ 21%]
........................................................................ [ 24%]
........................................................................ [ 28%]
........................................................................ [ 31%]
........................................................................ [ 34%]
........................................................................ [ 37%]
........................................................................ [ 40%]
........................................................................ [ 43%]
........................................................................ [ 46%]
........................................................................ [ 49%]
........................................................................ [ 53%]
........................................................................ [ 56%]
........................................................................ [ 59%]
........................................................................ [ 62%]
........................................................................ [ 65%]
........................................................................ [ 68%]
........................................................................ [ 71%]
........................................................................ [ 74%]
........................................................................ [ 78%]
........................................................................ [ 81%]
........................................................................ [ 84%]
........................................................................ [ 87%]
........................................................................ [ 90%]
........................................................................ [ 93%]
........................................................................ [ 96%]
........................................................................ [ 99%]
...                                                                      [100%]
2307 passed in 35.92s
```

這次執行在 commit 之前、工作目錄內容與 `17809df` 相同時（commit 前後兩個新檔的 SHA-256 相同，第 5 節）。`2244`（SPEC-E1 record 第 12 節在 `354cf4f` 記錄的數字；`354cf4f` → `a3ba372` 沒有程式或測試的變更）＋ `63`（新測試）＝ `2307`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`tests/test_e1_analysis_plan.py` 單獨執行：`63 passed`。測試後 `git status --short` 為空（commit 之後）。

### E-2 AC 對測試

測試檔：`tests/test_e1_analysis_plan.py`（以下省略檔名）。E-1 中全部 PASS。本 Ticket 沒有對應的 SPEC-001 S 編號或 SB2-T 編號。

| AC | 測試 | 結果 |
| --- | --- | --- |
| (1) AP-1～AP-13 與 RE-1～RE-9 每一項都出現，數值與條件和 SPEC-E1 相同 | `test_spec_e1_has_the_rows_this_plan_transcribes`；`test_every_ap_and_re_item_appears_exactly_once_in_spec_order`；`test_ap_item_title_and_decision_are_spec_e1_verbatim[AP-1…AP-13]`（13）；`test_re_rule_is_spec_e1_verbatim[RE-1…RE-9]`（9）；`test_editorial_substitutions_are_a_closed_list_that_really_applies`；`test_section_4_1_1_is_transcribed_verbatim` | PASS |
| (1) 列名的數值與條件：300 m、2 km（RE-2）、15 km（RE-3）、30 對（RE-4）、95%、120 m、100 m（RE-5）、100 m、50 m、連續 3 點、50%（AP-8）、`min_segments = 30`、`median_unweighted`（AP-4）、少於 3 趟只列趟數（AP-9）、H1 的判定與「嚴格小於」（AP-10）、「依建構方式」（AP-7） | `test_ac1_named_values_and_conditions_are_in_their_items[…]`（18 個案例，每一個都限定在所屬的項目內） | PASS |
| (2) 整趟不是門到門的總歷時；保守估計不是 P90；不和 Google Maps 比較；路線引擎的時間不是整趟比較；啟發式門檻沒有驗證過；已知的污染與「配速行程的數字不是事前預測」 | `test_ac2_statements_in_their_items[…]`（7）；`test_ac2_statements_in_the_limitations_section` | PASS |
| (3) 不含 `trip_id`、座標（地標座標也不列）、日期時間（寫定日期除外）、私有檔名或路徑 | `test_no_trip_id_values`；`test_no_coordinates`；`test_the_only_date_is_the_written_date_and_there_are_no_times`；`test_no_private_file_names_or_paths` | PASS（解讀見 D-17-3） |
| (4) worklog 附計畫的每一段 ↔ SPEC-E1 ID 的對照表 | 本 worklog 第 5.1 節 | 完成（文件，沒有測試） |
| 範圍：檔首寫明 `plan_id: E1-AP-v1`、寫定日期、「讀取任何保留行程之後不改」、Spec 與 Outcome Contract | `test_header_has_plan_id_date_invariance_spec_and_outcome_contract`；寫定日期等於 commit 日期（D-17-7，手動核對） | PASS |
| 範圍：列出 AQ-1～AQ-3 的現況（待 acceptor） | `test_aq_1_to_3_are_listed_as_pending_acceptor` | PASS |
| 範圍：第 5 節「凍結之後」的執行順序 | `test_post_freeze_steps_are_in_spec_e1_order_and_reserved_to_the_acceptor`（也核對 SPEC-E1 原文中的先後） | PASS |
| E-7 用語 | `test_p90_percentile_and_coverage_are_only_mentioned_as_negations`；`test_google_maps_and_navigation_are_only_mentioned_as_negations`；`test_no_claim_that_a_threshold_or_heuristic_is_validated`；`test_no_technical_check_number_is_written_as_an_e1_lite_result` | PASS |

### E-3 合成資料

本 Ticket 沒有測試資料：測試只讀兩份已追蹤的文件（計畫與 SPEC-E1 record）。突變檢查插入的字串（`T001`、`24.1234, 120.5678`、`2026-11-15`、`07:30`、`data/private/x.json`、`ride.gpx`、`MAPE 8.1%` 等）是為了證明測試會拒絕而虛構的，只在突變期間寫進工作目錄的計畫檔，結束後寫回原文（SHA-256 前後相同），沒有進 diff。計畫檔不含軌跡、座標（含地標座標）、行程代號、騎乘時間；唯一的雜湊是 `DESIGN.md` §6.2 已公開的保留清單雜湊（SPEC-E1 第 4.1.1 節原文）。

### E-4 沒有網路請求

產生腳本、測試與突變腳本只讀寫本機檔案；新測試沒有 import `socket`、`http`、`urllib` 或任何網路模組（只用 `re`、`pathlib`、`pytest`）。

### E-5 修改的既有測試

沒有修改任何既有測試。`tests/test_integration_b1.py`、`tests/test_integration_r1.py` 等既有測試在 E-1 中照常通過。

### E-6 高風險類別 H-3 的 self-verification（高風險 record §5 的清單）

這是 Executor 的 self-verification，不是 independent audit。

- **結果與狀態陳述對應實際 evidence。** 計畫不含任何實驗結果或數字結論（`test_no_technical_check_number_is_written_as_an_e1_lite_result`：百分比只有門檻 95% 與 50%）。本 worklog 的陳述只有 pytest 與突變檢查，都附輸出。沒有執行 E1 Lite、技術檢查或 `experiments/` 的任何腳本，也沒有這樣陳述。
- **凍結前沒有開啟保留行程的程式路徑。** 本 Ticket 只新增文件與讀兩份文件的測試，沒有讀 GPX 或 `data/` 的程式。
- **技術檢查、預覽或 Spike 的結果沒有寫成 E1 Lite 的結果。** 計畫第 5 節明寫 C2、試算與 M1 Spike 的數字不是 E1 Lite 的結果；計畫沒有轉寫 `DESIGN.md` §6.1 的 C2 與試算數字。
- **判定 3.3 第 4 項的宣稱符合用語規則**：保守估計只以否定的方式提到 P90／百分位數／覆蓋率；Google Maps 與一般導航只出現在否定句；門檻寫成沒有驗證過；沒有「已驗證」的宣稱（E-2 的 E-7 列）。
- **判定 3.3 第 2 項（分析計畫的內容）**：計畫與 SPEC-E1 逐項機械比對，只允許 D-17-2 的兩處編輯處理（E-2 的 AC(1) 列）。
- **突變檢查**（session scratchpad 的 `mutate_plan.py`：在工作目錄中改寫計畫檔、跑 `tests/test_e1_analysis_plan.py`、在 `finally` 中寫回原始位元組；結束後計畫檔的 SHA-256 仍是 `1465dbee…a79cf`，`git status --short` 只有兩個尚未 commit 的新檔）：

| 突變 | 結果 |
| --- | --- |
| RE-2 300 m → 250 m | 抓到（2） |
| RE-3 15 km → 10 km | 抓到（2） |
| RE-4 30 個 → 40 個 | 抓到（2） |
| RE-5 第一個 120 m → 150 m | 抓到（1） |
| AP-10「嚴格小於」→「小於或等於」 | 抓到（2） |
| AP-8 50% → 60% | 抓到（3） |
| AP-8 連續 3 點 → 2 點 | 抓到（2） |
| AP-4 `min_segments = 30` → 20 | 抓到（2） |
| AP-7 拿掉「依建構方式」的標示 | 抓到（2） |
| AP-3 加一句新內容 | 抓到（1） |
| AP-9 少於 3 趟 → 2 趟 | 抓到（2） |
| 第 4.1.1 節拿掉「已知的污染」 | 抓到（2） |
| 插入行程代號 `T001` | 抓到（1） |
| 插入座標 | 抓到（1） |
| 插入另一個日期 | 抓到（1） |
| 插入時刻 | 抓到（1） |
| 插入私有路徑 | 抓到（1） |
| 插入 GPX 檔名 | 抓到（1） |
| 刪除 AQ-3 列 | 抓到（1） |
| AQ-2 的現況改為「已決定」 | 抓到（1） |
| 凍結之後的第 2、3 步對調 | 抓到（1） |
| 加入「保守估計就是 P90」 | 抓到（1） |
| 加入「個人配速比 Google Maps 準確」 | 抓到（1） |
| 加入「50 m 門檻已驗證」 | 抓到（1） |
| 加入結果數字「MAPE 8.1%」 | 抓到（1） |
| `plan_id` 改為 v2 | 抓到（1） |
| 拿掉「讀取任何保留行程之後不改」 | 抓到（1） |
| AP-2 拿掉「不是門到門的總歷時」 | 抓到（2） |
| AP-1、AP-2 的標題對調 | 抓到（4） |
| 刪除 RE-9 | 抓到（2） |
| 撤銷 RE-1 的編輯處理（改成另一種寫法） | 抓到（2） |
| AP-6 的 `\|e\|` 改為 `e` | 抓到（1） |

32 種全部抓到。

- **需要私有資料才能核對的項目**：本 Ticket 沒有。AQ-3 中「C1 候選清單寫於讀取任何騎乘資料之前」的陳述照 SPEC-E1 寫為 NOT VERIFIED（required authority = acceptor，RB-7），本 Ticket 沒有核對它。

### 其他核對

- `git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。
- `git status --short`（commit `17809df` 之後）：空。
- 兩個新檔在工作目錄是 LF；`core.autocrlf` 是 `true`，git 提示之後 checkout 時會換成 CRLF（見 C-17-1）。測試讀檔時把 CRLF 換成 LF，所以在 CRLF 的 checkout 上同樣成立（SPEC-E1 record 的工作目錄本來就是 CRLF，`git ls-files --eol` 顯示 `w/crlf`，測試照常通過）。

## 7. Concerns

| # | 內容 | 建議的 owner／authority | 是否阻擋 |
| --- | --- | --- | --- |
| C-17-1 | **狀態：已裁決——CL-E1-1（`decision-20261118-issue17-c171.md` 第 2 節；`derivation-spec-e1.md` 第 13 節）：計畫檔以規則 T（`crlf-to-lf`）計算，`E1-AP-v1` 的值是 `1465dbee…a79cf`；要求落在 E1-2、E1-3、E1-6、E1-7（R-18-\*、R-19-\*、R-22-\*、R-23-\*），#17 不需要修改。** 原內容：**計畫檔的 SHA-256 與換行。** FM-3 的 `analysis_plans.e1.sha256` 與 FM-8 第 (5) 項核對「計畫檔」的雜湊；FM-6 只對 `code.files` 規定「CRLF 換成 LF 之後的位元組」。本 repo 的 `core.autocrlf` 是 `true`，計畫檔在不同的 checkout 可能是 LF 或 CRLF，原始位元組的 SHA-256 會不同（已提交的 LF 內容是 `1465dbee…a79cf`）。若 E1-2／E1-3 以工作目錄的原始位元組計算，凍結清單的值會依 checkout 而變，核對可能在另一台機器上失敗。這不影響 E1-1 的內容 | Design Authority（E1-2、E1-3 是否對計畫檔套用與 FM-6 相同的正規化） | 否（E1-1） |
| C-17-2 | **狀態：已裁決——CL-E1-2（RE-1 的「（FM-4）」讀作 `landmarks` 段，FM-3；格式依 FM-4）、CL-E1-3（AQ-2 的「第 5.3 節」讀作治理 §5.3，第 1 類）（`decision-20261118-issue17-c171.md` 第 3 節；`derivation-spec-e1.md` 第 13 節）。#17 不需要修改，且不得為 CL-E1-2 修改計畫 RE-1 的轉寫。** 原內容：**SPEC-E1 的兩處引用。** (a) RE-1 寫「記入凍結清單（FM-4）」，而 `landmarks` 段的內容由 FM-3 定義（FM-4 是格式規則）；計畫照原文轉寫。(b) 第 4.1.2 節 AQ-2 寫「屬第 5.3 節的 contract change」，SPEC-E1 沒有第 5.3 節（可能是指治理 §5.3）；計畫改為指向 SPEC-E1 AQ-2 本身（D-17-4），不自行解讀。兩者都不改變任何條件 | Design Authority（知悉；是否需要更正 SPEC-E1） | 否 |
| C-17-3 | **狀態：已確認——`decision-20261118-issue17-c171.md` 第 4 節：D-17-2 (2) 與 D-17-3 中日期與「12/5」的處理符合 AC(1)、AC(3)；#17 不需要修改。其餘決定由 R1 審查（R1 PASS）。** 原內容：**AC(3) 與「逐字轉寫」的取捨。** D-17-2 (2) 以描述代替 RE-1 的私有路徑；D-17-3 不轉寫決定的日期、把「12/5」寫成「凍結本身」。這是 Executor 對 AC(1) 與 AC(3) 的一致讀法，條件與數值不變；若 DA 認為 RE-1 應保留路徑或日期應轉寫，只需修改計畫與 `EDITORIAL_SUBSTITUTIONS` | Design Authority（知悉）；R1 可核對 | 否 |

## 8. Audit status

- **Required**：Formal lane，每張 Ticket 的 independent audit 必須執行（Bindings 第 5 節；治理 §4.1）；E1-1 標示 H-3，R1 record 須依高風險 record §5 寫明對 H-3 的核對。
- **進度**：尚未進行。由 Orchestrator 依 Bindings 第 3.3、3.7 節派工；受審 subject 是 `17809df`（本 worklog 的 commit 是 record-only path）。
- 本 worklog 第 6 節是 self-verification，不是 audit。

## 9. Remaining work

- Independent audit（R1）與之後的流程：Orchestrator。
- C-17-1、C-17-2、C-17-3：Design Authority 知悉或裁決（不阻擋本 Ticket）。
- 不屬本 Ticket：AQ-1～AQ-3 的決定（acceptor）；以真實資料凍結計畫的 SHA-256（SPEC-E1 第 5 節 G-11，BLOCKED，acceptor）；`DESIGN.md` §6.2「其餘項目尚未寫定」的同步（G-DOC）。
- 本節是 `0090e2f` 時的狀態；目前的剩餘工作見第 10.5 節。

## 10. R1 結果與結案前的紀錄更新（record-only）

本節依 Orchestrator 的派工（HEAD `91e0c6f`，即 `d879690` 的下一個 commit）追加，只修改本 worklog。計畫檔、測試與其他檔案沒有修改。

### 10.1 R1

- Record：`docs/governance/records/audit/issue-17-c1-r1.md`（cycle 1 R1，Ticket independent audit，**不是** Spec Integration Audit），角色 `primary_reviewer`（Codex，Bindings O-6）。主 checkout 中該檔的 SHA-256 `1de37d532cc48811fdc3323555b3fad1adea6ea4b10a9c49269b1f0d8238b5fb`，等於 run record 第 6 節事件 6 記錄的值。
- 最後一行：`Verdict: PASS`。Blocking findings 0、non-blocking findings 0；不需要 Executor 修正。
- **最終的受審 subject**：`b6a66a9fe3d7e965277d0ef192f83dc447c8606c`（`b6a66a9`），BASE `a3ba372`；**implementation commit `17809df97753f9505325b172d45fab80f67af406`**（`17809df`）。`17809df` → `b6a66a9` 之間只有 record-only paths（`0090e2f` 的本 worklog、`b6a66a9` 的 run record），R1 第 3 節已核對。
- R1 的 binding：Executor 不核對 Reviewer 的 binding；run record 第 6 節事件 6 記錄 dispatcher 的核對（thread `01a1eea0-816f-7ee2-8a36-baac6588e1bb`，`turn_context` 集合 {(`gpt-6.1-sol`, `high`, `workspace-write`)}，符合）。R1 record 第 7 節 NV-1 寫的「dispatcher 核對 NOT VERIFIED」是受審 snapshot 中尚無事件 6 的情形；事件 6 是它要求的那一筆。
- R1 的 NOT VERIFIED：NV-2（私有資料的事實、正式 E1／E2 NOT RUN；required authority = acceptor）；NV-3（本 worklog 第 6 節 E-6 的 32 次突變的原始執行過程：產生腳本與突變腳本在 session scratchpad，不在受審產物內，Reviewer 沒有重跑）。NV-3 是對附加證據的界限說明，R1 的結論不依賴它；本節不補提供或改寫第 6 節的突變表。

### 10.2 C-17-1～C-17-3 的處置

Decision record `docs/governance/records/decisions/decision-20261118-issue17-c171.md`（v1，Design Authority；run record 第 6 節事件 5），另在 `docs/governance/records/decisions/derivation-spec-e1.md` 追加第 13 節 CL-E1-1～CL-E1-3。第 7 節的表已在各列前加上狀態。

| # | 處置 | #17 是否需要修改 |
| --- | --- | --- |
| C-17-1 | CL-E1-1（record 第 2 節）：已追蹤或會進版控的檔案（程式、計畫檔、凍結清單自身）以規則 T（`crlf-to-lf`）計算；依契約不進版控的檔案與路線快照以原始位元組（規則 B）；E1 新寫的檔案只用 LF。`E1-AP-v1` 的規則 T 值是 `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`（等於第 5 節已提交內容的 SHA-256） | 否（record 第 2.3 節最後一段：計畫檔沒有雜湊的計算） |
| C-17-2 | CL-E1-2（RE-1 的「（FM-4）」讀作 `landmarks` 段，FM-3；格式規則依 FM-4）、CL-E1-3（AQ-2 的「第 5.3 節」讀作治理 §5.3 的 contract change，第 1 類，須經 acceptor）（record 第 3 節） | 否；**不得為 CL-E1-2 修改計畫 RE-1 的轉寫**（record 第 3 節第 1 點）。計畫 RE-1 維持逐字轉寫 |
| C-17-3 | 確認 D-17-2 (2) 與 D-17-3 中日期與「12/5」的處理符合 AC(1)、AC(3)（record 第 4 節） | 否 |

`derivation-spec-e1.md` 第 13 節不含 `| AP-`、`| RE-` 開頭的列、4.1.1 節標題或 `凍結之後（M4` 開頭的段落，所以 `tests/test_e1_analysis_plan.py` 以 SPEC-E1 作 oracle 的比對不受影響（下方 pytest）。

### 10.3 pytest（HEAD `91e0c6f`，寫本節之前）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出：

```text
........................................................................ [  3%]
........................................................................ [  6%]
........................................................................ [  9%]
........................................................................ [ 12%]
........................................................................ [ 15%]
........................................................................ [ 18%]
........................................................................ [ 21%]
........................................................................ [ 24%]
........................................................................ [ 28%]
........................................................................ [ 31%]
........................................................................ [ 34%]
........................................................................ [ 37%]
........................................................................ [ 40%]
........................................................................ [ 43%]
........................................................................ [ 46%]
........................................................................ [ 49%]
........................................................................ [ 53%]
........................................................................ [ 56%]
........................................................................ [ 59%]
........................................................................ [ 62%]
........................................................................ [ 65%]
........................................................................ [ 68%]
........................................................................ [ 71%]
........................................................................ [ 74%]
........................................................................ [ 78%]
........................................................................ [ 81%]
........................................................................ [ 84%]
........................................................................ [ 87%]
........................................................................ [ 90%]
........................................................................ [ 93%]
........................................................................ [ 96%]
........................................................................ [ 99%]
...                                                                      [100%]
2307 passed in 31.54s
```

與第 6 節相同的 2307 個案例；測試前後 `git status --short` 為空。

### 10.4 Audit status（更新第 8 節）

- Required（Formal，H-3）：cycle 1 R1 **PASS**（第 10.1 節）。沒有 R2 或 Alternate Review 的需要（沒有 finding）。
- 本 R1 不兼作 Spec Integration Audit；SPEC-E1 的 SIA 與 Design Authority phase acceptance 在七張 Ticket 結案之後另行進行。
- Ticket closure 由 Orchestrator 依 orch-default §7 判定；本 worklog 不宣告 closure。

### 10.5 Tracked items 與 owner

| 項目 | 內容 | Owner／authority |
| --- | --- | --- |
| AQ-1 | 正式 E1 Lite 之前的資料範圍檢查是否仍要執行；要執行時，排除規則在讀取保留行程之前定案，計畫改為新版本（AP-13） | **acceptor**（待決定；執行時 RB-7） |
| AQ-2 | 被排除的那 1 趟是否在凍結前重新裁決；沒有新裁決時維持排除；凍結後改變屬治理 §5.3 的 contract change（CL-E1-3） | **acceptor**（待決定） |
| AQ-3 | 地標清單是否納入私有的 C1 候選地標；地標座標的來源（SPEC-E1 G-10） | **acceptor**（待決定；RB-7 或網路請求的指示） |
| CL-E1-1 的實作要求 | R-18-\*、R-19-\*、R-22-\*、R-23-\*（`decision-20261118-issue17-c171.md` 第 2.3 節）：E1-2（#18）、E1-3（#19）、E1-6（#22）、E1-7（#23） | 各 Ticket 的 Executor；派工時把該 record 與 `derivation-spec-e1.md` 第 13 節列為契約引用：Orchestrator |
| SPEC-E1 SIA 的範圍 | SE1-AC2、SE1-AC4 包含 CL-E1-1；SE1-AC5 包含 E1-1 AC(1)（計畫與 SPEC-E1 一致） | Orchestrator（派工）、SIA reviewer |
| R1 NV-2 | 私有資料的事實（真實行程對照表的角色與雜湊、C1 候選清單、正式凍結與正式執行）NOT VERIFIED／NOT RUN | **acceptor**（RB-7、OC-1 §4.2） |
| W-E1-FREEZE（G-11） | 以真實資料產生凍結清單時，`analysis_plans.e1.sha256` 以規則 T 記錄 `E1-AP-v1` 的值；A-6 授權規則 B 的檔案進版控時的處理見 decision record 第 6 節 | **acceptor**（BLOCKED，RB-7、A-6）；commit 前派 DA 核對：Orchestrator |
| G-DOC | `DESIGN.md` §6.2「其餘項目尚未寫定」與 §9.1、§10 的同步（建議 RV-E1-1～RV-E1-3） | SPEC-E1 phase acceptance 之後的 G-DOC 工作；Design Authority／Orchestrator |

本 Ticket 沒有 Executor 的剩餘工作。
