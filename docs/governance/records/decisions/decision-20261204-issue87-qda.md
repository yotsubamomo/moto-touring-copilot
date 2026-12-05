# Decision record — CONF-6（#87）的 DA concern C-1、C-2、C-3

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261204-issue87-qda` |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（run record `run-20261127-oc1-run7.md` 事件 395，由 Orchestrator 寫入）：CONF-6（Issue #87）worklog §9 的 C-1、C-2、C-3。C-0（程序偏離）給 Orchestrator／acceptor，**不在本 record 裁決** |
| 契約 | OC-1 → SPEC-CONF v1（`derivation-spec-conf.md` §5 DD-CONF-1、DD-CONF-8、DD-CONF-15、DD-CONF-16、DD-CONF-18、DD-CONF-19、§6.0、§6.6、§16～§21）→ Issue #87；上游：SPEC-PLN 的 RN-1（`planner/run.py` 的 Outcome）、UN-2／UN-2a、UN-4、CQ-4～CQ-7（`planner/understand.py`）、`plan/texts.py` 的題目樣板；SPEC-R1 的 CL-R1-18、CL-R1-22（`routing/target_gpx.py`）；前例 `decision-20261204-issue86-qda.md`（CL-CONF-10～12 的形式） |
| 讀過的證據 | worklog `docs/governance/records/worklog/issue-87.md`（全文；當作待驗證的主張）；工作樹的 `src/moto_copilot/product/__main__.py`（全文）、`tests/test_product_cli.py`（第 150～215、380～580 行與測試函式清單）、`src/moto_copilot/product/backend.py`（第 1～300 行）、`product/resolver.py` 的 `GpxHolder`（以 Grep 定位）；`planner/run.py`（第 1～330 行）、`planner/understand.py`（第 1～80、190～466 行）、`planner/evaluate.py` 的 `PreparationFailed`、`plan/texts.py` 的題目樣板（第 153～205 行）、`routing/target_gpx.py`（第 65～80、120～295 行）；`derivation-spec-conf.md`（全文）；`decision-20261204-issue86-qda.md`（全文）；`decision-20261117-high-risk-categories.md`（以 Grep 查行程描述）；run record 的事件 369、371、391、393；Bindings m9 |
| 證據的限制 | 本 session 的 Bash 工具無法啟動（harness 在執行任何指令之前回報錯誤），所以本 DA **沒有**執行 `git show`、`git diff`、SHA-256 或任何測試。實作以**工作樹的檔案**閱讀；工作樹與 commit `ff18db9` 的位元相同、worklog 的 SHA-256 與 `17290 passed` 都是 Executor 的主張，本 DA **NOT VERIFIED**，由第 6 節 R1 的核對承擔 |
| **結論** | **C-2：題目中引用的行程描述片段不得出現在標準輸出**（§6.0、AC(3) 的字面與 H-2 的取向；AC(2) 以「遮蔽後的題目」照舊成立）。以 **CL-CONF-13** 寫定：CLI 只輸出允許清單中的題目——五個引用樣板以固定文字 `TX_CLI_QUOTE_HIDDEN` 取代引用、三個沒有引用的固定題目原樣、其他任何題目 → 全部不輸出、exit 4。**需要 targeted correction**（第 5 節）。**C-1：Executor 的對應接受**（`refuel_unsupported`、`break_blocked` → 2；`planner_unavailable`、`preparation_failed` → 4；標準錯誤只有種類），以 **CL-CONF-14** 寫定；不需要修正。**C-3：讀取 `ConfiguredBackend._staged` 接受**（同一套件內、唯讀、只在 `_held_bytes` 一處），不授權修改 `product/backend.py`；以 **CL-CONF-15** 寫定條件，correction 補一個 holder 不給位元組時的測試與一個 AST 固定。在 OC-1 boundary 內；不改變 accepted 語義；不需要 acceptor；沒有 escalation |

## 1. 問題

Executor 依 SPEC-CONF v1 實作 CONF-6（`ff18db9`：新檔 `product/__main__.py`、`tests/test_product_cli.py`、worklog），AC(1)～(5) 自我驗證 PASS，回報三項給 DA（worklog §9）：

- **C-1**：DD-CONF-16 的 exit code 只寫了「0 有 PlanResult、2 參數或設定錯誤、3 追問、4 程式錯誤」，沒有指定 `RefuelUnsupported`、`BreakBlocked`、`PlannerUnavailable`、`PreparationFailed`。
- **C-2**：休息地點、方向、長度的題目依 SPEC-PLN 引用行程描述的片段（`source_text`）。§6.6 AC(2)「標準輸出只有題目與選項」；§6.0 與 AC(3)「標準輸出、標準錯誤不含行程描述」。實作逐字印出題目；AC(3) 的掃描只涵蓋不引用片段的題目。
- **C-3**：為了在呼叫 Planner 之前拒絕 ≥ 總長的折返位置，CLI 讀了 CONF-5 後端的私有屬性 `ConfiguredBackend._staged`（`__main__.py:261`）。

## 2. C-2：題目中引用的行程描述（CL-CONF-13）

### 2.1 事實

- `plan/texts.py` 有五個引用樣板，各含恰好一個 `{source_text}`：`TX_BREAK_PLACE_QUESTION`（CQ-4）、`TX_BREAK_DIRECTION_QUESTION`、`TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN`、`TX_Q_DIR_PLACE`（CQ-5）、`TX_Q_BDUR`（CQ-6）。`source_text` 是行程描述的子字串（UN-2），只保證不含座標對、GPX 檔名與像路徑的字樣（UN-2a）；**不保證**不含鄉鎮名稱、地名或其他騎士自己寫的內容。
- CLI 一定有目標 GPX（`--gpx` 必填；空白路徑 → TX-CONF-GPX-UNREADABLE），也一定有行程類型（`--trip-type` 必填）。依 UN-4，有目標 GPX 時起點、終點、途經點都不使用（`via = []`），所以 CLI 中實際會出現的題目只有：CQ-4（地點，選項只有 `TX_OPT_TURNAROUND`（來回時）與 `TX_OPT_NO_BREAK`）、CQ-6（長度）、CQ-7 的 `TX_Q_DDUR`、`TX_Q_DINT`。CQ-1（`TX_Q_START`，選項含出發錨點與地標的名稱）、CQ-2（`TX_Q_ENTRY`）、CQ-3（`TX_Q_TRIP`）、CQ-5（方向）在 CLI 中不會出現。
- §6.0：「錯誤訊息、`repr`、標準輸出與 worklog 不含路徑、檔名、座標、鄉鎮名稱、金鑰、設定值或行程描述」；DD-CONF-16：「標準輸出、錯誤訊息不含路徑、檔名、座標或行程描述」；AC(3)：「標準輸出、標準錯誤不含路徑、檔名、座標、行程描述（掃描）」。

### 2.2 考慮過的做法

| 做法 | 判斷 |
| --- | --- |
| (a) 允許引用（題目逐字印出），把 §6.0／AC(3) 讀成「整段行程描述」 | **拒絕**。片段是行程描述的一部分；§6.0 的禁止沒有「整段」的限定，且同列禁止「鄉鎮名稱」，而 UN-2a 不排除片段中的鄉鎮名稱。CLI 的標準輸出會被重新導向到檔案、log 或 evidence（W-LIVE-2、Demo），不同於騎士自己的畫面。這個讀法要把 AC(3) 讀窄，而 (b) 可以同時滿足 AC(2) 與 AC(3) 的字面 |
| (b) 題目照樣板輸出，只把引用換成固定文字；不認得的題目不輸出 | **採用**。AC(2) 照舊成立（輸出的仍是題目與選項，只有題目與選項）；AC(3) 依字面成立；允許清單使 CLI 只輸出審查過的文字（fail closed） |
| (c) 只輸出題目的 `topic` 代碼或題數 | 拒絕：`topic` 不能區分地點、方向與預設間隔（都是 `other`），騎士無法知道缺什麼，偏離 DD-CONF-16「印出題目」 |
| (d) 在固定文字中加上「第 N 段休息」 | 拒絕：已經對上的休息不出題，N 與騎士描述中的順序不一致，會誤導；只為 CLI 增加複雜度 |

可用性的代價：騎士看不到題目指的是哪一句；但 CLI 本來就不互動（DD-CONF-16），騎士要改寫 `--text` 才能重跑，題目的種類（地點或長度）已足以指出缺的內容，騎士也知道自己寫了什麼。

### 2.3 CL-CONF-13：規則

1. **固定文字**（DD-CONF-18 的 CLI 文字，放在 `product/__main__.py`）：`TX_CLI_QUOTE_HIDDEN = "（這裡引用的行程描述不在命令列顯示）"`。
2. **題目的允許清單**（一個純函式，例如 `_question_text(text: str) -> str | None`；名稱由 Executor 決定）。樣板一律自 `moto_copilot.plan.texts` 匯入（DD-CONF-1 允許 `plan`），不得以字面值複製：
   - `text` **等於** `TX_Q_TRIP`、`TX_Q_DDUR`、`TX_Q_DINT` 之一 → 原樣。
   - 否則，對五個引用樣板 `TX_BREAK_PLACE_QUESTION`、`TX_BREAK_DIRECTION_QUESTION`、`TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN`、`TX_Q_DIR_PLACE`、`TX_Q_BDUR`：`prefix, suffix = template.split("{source_text}")`（必須恰好兩段，否則是程式錯誤）；`len(text) > len(prefix) + len(suffix)`、`text.startswith(prefix)`、`text.endswith(suffix)` 時符合。**恰好一個**樣板符合 → 回傳 `template.format(source_text=TX_CLI_QUOTE_HIDDEN)`。
   - 其他任何情形（`TX_Q_START`、`TX_Q_ENTRY`、未知的文字、引用是空字串、符合兩個以上的樣板）→ None。
   - 這個函式不取出、不回傳、不保存引用的片段（只做前綴與後綴的比較）。
3. **輸出是全有或全無**：先對每一題求出輸出的文字；任何一題是 None → 標準輸出**什麼都不寫**，標準錯誤 `TX_CLI_PROGRAM`，exit 4（有目標 GPX 時不應出現：那表示 UN-4 的前提不成立或出現了新的題目，屬程式錯誤）。全部允許 → 照現行格式（`{n}. {文字}`，選項 `   - {option}`）輸出，exit 3，不寫 JSON。
4. **選項原樣輸出**：選項是 `plan/texts.py` 的固定文字或詞彙表的名稱（CQ-4、CQ-5），不是行程描述；有目標 GPX 時只有 `TX_OPT_*`。
5. **其他輸出不變**：`RefuelUnsupported`、`BreakBlocked` 的 `messages`（引用片段）照舊不輸出（CL-CONF-14）；行程描述只出現在 `--json` 檔的 PlanResult 中（`adopted_conditions.free_text`、ConflictNotice 等），那是呼叫者指定的檔。
6. 模組說明的「the questions of a clarification」一段改寫為上述規則並引用 CL-CONF-13；用語照舊通過 DD-CONF-19 與 CL-CONF-8 的掃描。

## 3. C-1：沒有 PlanResult 的其他結果的 exit code（CL-CONF-14）

- **裁決：接受 Executor 的對應，不需要修正。**
  - `RefuelUnsupported`（UN-7：行程描述指定了加油地點）、`BreakBlocked`（休息無法排入）→ **exit 2**：原因在騎士的輸入（`--text` 是 CLI 的參數），重跑之前要改的是參數，屬 DD-CONF-16 的「參數錯誤」。
  - `PlannerUnavailable`（UNDERSTAND 沒有可用的輸出，含 API 錯誤、`privacy_block`、預算）、`PreparationFailed`（EV-1：路線目錄無法建立）→ **exit 4**：這次規劃沒有完成，原因不是可以由參數修正的輸入錯誤；DD-CONF-16 的 4 讀作「這次執行沒有完成」，不限於程式缺陷。標準錯誤的種類代碼使它與例外造成的 `TX_CLI_PROGRAM` 可以區分。
  - 四者的標準錯誤都只有 `TX_CLI_NO_RESULT`（「沒有產生 PlanResult：{kind}」，kind 是 `refuel_unsupported`、`break_blocked`、`planner_unavailable`、`preparation_failed`），**不輸出它們的 `message`／`messages`**：前兩者引用行程描述（CL-CONF-13 的同一理由），後兩者是固定文字但維持一致。
- **一併確認**（worklog §8 第 3 點）：`--json` 寫不進去 → 標準輸出照舊三行、標準錯誤 `TX_CLI_JSON_UNWRITABLE`、exit 2（參數錯誤），不顯示路徑。`FormBlocked` → exit 2（FM-2 代碼）。
- 依據：`test_outcomes_without_a_plan_result_show_only_their_kind`、`test_ac3_an_unwritable_json_path_is_reported_without_the_path` 已涵蓋（R1 核對）。

## 4. C-3：讀取後端的 holder（CL-CONF-15）

### 4.1 考慮過的做法

| 做法 | 判斷 |
| --- | --- |
| (a) 讀 `ConfiguredBackend._staged.get(ref)`（現狀） | **採用，附條件**。`__main__.py` 與 `backend.py` 同在 `product` 套件，底線屬性是套件內部的介面；只讀、不修改，`new_context` 之後照舊把位元組移入規劃自己的 holder（`backend.py` 第 235～243 行）。與 CONF-5 的耦合由 CLI 的測試在完整 pytest 中固定 |
| (b) 在 `product/backend.py` 增加公開的取用方法 | 不授權：CONF-5 已結案（事件 391）、R1 PASS；為一個只有 CLI 使用的取用方法重開已結案 Ticket 的檔，增加的審查多於收益 |
| (c) CLI 自己再開一次 GPX 路徑 | 拒絕：違反 DD-CONF-16「以 DD-CONF-8 讀 GPX」（只經 `read_target_gpx`），也可能讀到與 SHA-256 不同的內容 |
| (d) 不預先核對，讓 Planner 執行後由路線錯誤回報 | 拒絕：AC(1) 要求不合法的值是 PlanForm 的錯誤（exit 2），而且會為顯然不合法的輸入呼叫付費的 API |

### 4.2 CL-CONF-15：條件

1. `__main__.py` 對其他模組物件的私有屬性的存取**只有** `_held_bytes` 中的一次 `backend._staged`（Load；接著呼叫公開的 `GpxHolder.get`）；不得指派、刪除或呼叫其他私有屬性或方法（含 `_staged_ref`、`_plan_holder`、`_read_gpx`）。`_held_bytes` 的 docstring 引用 CL-CONF-15。
2. holder 沒有給出 `bytes`（`None`、型別不符，或屬性不存在而成為例外）→ 標準錯誤 `TX_CLI_PROGRAM`、exit 4、標準輸出為空、Planner 沒有被呼叫、沒有 JSON（現行程式已如此：第 292～294 行與 `main` 的例外處理；**缺測試**，由第 5 節補上）。
3. 合法性照舊完全取自 `routing.target_gpx.target_gpx_route_from_bytes(data, "round_trip", km)`（CL-R1-18、CL-R1-22 的同一條規則）；CLI 不自行計算總長。
4. **之後的 work item**：修改 `product/backend.py` 的 `_staged`（名稱、型別或保存的時點）的 work item（例如 CONF-7）必須使 `tests/test_product_cli.py` 照舊通過；需要修改 `__main__.py` 時，須另有 DA 裁決把它列入該 Ticket 的檔表。

### 4.3 觀察 O-1（不需要修正）

`routing.target_gpx._route` 在位置合法（`0 < m < 總長`）而沒有可用的軌跡點（`rider_turnaround_index` 回傳 None）時同樣回傳 `turnaround_unconfirmed`，CLI 因此會報 `turnaround_invalid`。在 `MIN_TOTAL_M = 1000`、終點距起點 ≤ 200 m 的條件下，來回軌跡必然有累計里程介於 0 與總長之間的中間點，這個情形實際上不會發生；接受現狀，worklog 記錄即可。

## 5. CONF-6 的 targeted correction（完整契約）

### 5.1 可以修改的檔

只限：`src/moto_copilot/product/__main__.py`、`tests/test_product_cli.py`、`docs/governance/records/worklog/issue-87.md`（追加，append-only）。不授權修改其他任何檔（含 `product/backend.py`、`plan/texts.py`）；§6.0 的全部禁止照舊。

### 5.2 `__main__.py`

1. CL-CONF-13 第 1～6 點（`TX_CLI_QUOTE_HIDDEN`、允許清單的純函式、全有或全無、選項原樣、模組說明）。`TX_CLI_QUOTE_HIDDEN` 可以（MAY）加入 `__all__`。
2. CL-CONF-15 第 1 點的 docstring。
3. 其他行為不變（C-1 的對應、`--json`、折返位置的核對、輸出格式）。

### 5.3 `tests/test_product_cli.py`（新增或修改；這是本 Ticket 自己的新檔）

| # | 測試 | 要求 |
| --- | --- | --- |
| T1 | 經腳本化 Planner 的實際流程 | 一筆休息 `place = None`、`duration_min = None`、`source_text` 是可辨識的合成片段（例如「合成哨兵休息片段甲」，在 `--text` 之中），`rest_policy = "none"`、來回：exit 3、標準錯誤為空、標準輸出**逐行等於** `"1. " + TX_BREAK_PLACE_QUESTION.format(source_text=TX_CLI_QUOTE_HIDDEN)`、`"   - 折返點"`、`"   - 不安排這段休息"`、`"2. " + TX_Q_BDUR.format(source_text=TX_CLI_QUOTE_HIDDEN)`；片段與 `--text` 全文都不在標準輸出與標準錯誤中；沒有 JSON。現行 `test_ac2_the_options_of_a_question_follow_it` 的逐字引用斷言改為遮蔽後的文字（可以併入 T1） |
| T2 | 允許清單的單元測試 | 五個引用樣板各以一個合成哨兵字串 `format` 後 → 結果等於 `template.format(source_text=TX_CLI_QUOTE_HIDDEN)`、不含哨兵；`TX_Q_TRIP`、`TX_Q_DDUR`、`TX_Q_DINT` → 原樣；`TX_Q_START`、`TX_Q_ENTRY.format(road_name="合成公路")`、任意合成文字、引用為空字串的樣板（`prefix + suffix`）→ None；另斷言五個樣板各恰好含一個 `{source_text}` |
| T3 | 全有或全無 | 以 `monkeypatch` 使 CLI 的允許清單不含 `TX_Q_BDUR`（T1 的第二題被拒、第一題允許）→ exit 4、標準輸出**為空字串**、標準錯誤等於 `TX_CLI_PROGRAM` 一行；再以不含 `TX_BREAK_PLACE_QUESTION` 重做一次 |
| T4 | AC(3) 的掃描 | `test_ac3_the_json_file_passes_validate_and_the_outputs_have_no_location`（或新的掃描測試）的「其他結束方式」加入 T1 的執行，`check_no_location` 以哨兵片段為 extra；`check_wording` 照舊 |
| T5 | CL-CONF-15 第 2 點 | 以 `monkeypatch` 使 `_held_bytes` 回傳 None（以及另一個非 `bytes` 的值）→ exit 4、`TX_CLI_PROGRAM`、標準輸出為空、`cli.steps() == []`、沒有 JSON |
| T6 | CL-CONF-15 第 1 點的 AST 固定 | `__main__.py` 的全部 `ast.Attribute` 中，`attr` 以底線開頭的恰好一個：`_staged`，`ctx` 是 `Load`，位在 `_held_bytes` 的本體之內 |

### 5.4 突變（現有 M1～M14 之外）

方法同 worklog §7.2（repo 外的副本，只改副本的 `__main__.py`）。

| # | 突變 | 必須失敗的測試 |
| --- | --- | --- |
| K1 | `_questions` 逐字輸出 `question["text"]`（不經允許清單） | T1、T4 |
| K2 | 允許清單對不認得的題目回傳原文（不拒絕） | T2、T3 |
| K3 | 逐題輸出、遇到被拒的題目才停止（已經寫出前面的行） | T3 |
| K4 | 把取出的引用片段（`text[len(prefix):len(text) - len(suffix)]`）放回樣板，而不是 `TX_CLI_QUOTE_HIDDEN` | T1、T2 |
| K5 | `_held_bytes` 不是 `bytes` 時略過核對、照常規劃 | T5 |
| K6 | `_held_bytes` 多讀一個私有屬性（例如改為 `backend._staged.get(backend._staged_ref)`） | T6 |

另以修改後的程式重跑 M1～M14，全部仍被抓到。

### 5.5 驗證與 worklog

- `tests/test_product_cli.py` 全部通過；`tests/test_product_cli.py tests/test_planner_pln5.py tests/test_product_components.py tests/test_product_backend.py tests/test_product_resolver.py` 通過。
- 完整 pytest **0 failed**，在位元等於最終 commit 的 checkout 上執行（§6.0、PA-APP-C1；派工者的全新 worktree 完整套件可以作為這一項的證據）；`tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 不修改且通過。
- `git diff --stat ff18db9..<最終 commit> -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm` 是空的；`git diff --name-only ff18db9..<最終 commit>` 只有第 5.1 節的三個檔（加上 Orchestrator 只改 records 的 commit）；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數是 0；兩個程式檔是 LF。
- worklog 追加：CL-CONF-13～15 的落實、T1～T6 的測試名稱、K1～K6 與 M1～M14 的結果、O-1 的記錄、目標與完整 pytest 的實際輸出、修改後兩個檔的 SHA-256。

## 6. R1 必須做的核對（除了一般的 Ticket audit）

1. **C-2／CL-CONF-13**：`_questions` 的每一條輸出路徑都經過允許清單；五個引用樣板與三個固定題目自 `plan.texts` 匯入（不是字面值複本）；比對是前綴＋後綴＋非空引用＋恰好一個樣板；被拒時標準輸出為空、exit 4；`TX_CLI_QUOTE_HIDDEN` 逐字等於第 2.3 節第 1 點；T1 的哨兵片段不出現在任何標準輸出或標準錯誤中（reviewer 自行以不同的合成片段再跑一次 T1 型的情境）。
2. **C-1／CL-CONF-14**：四種結果的 exit code 與標準錯誤逐字符合第 3 節；`messages` 不輸出（以含哨兵的 `messages` 建立的結果核對）。
3. **C-3／CL-CONF-15**：T5、T6 存在並通過；`__main__.py` 對私有屬性的存取只有 `_held_bytes` 中的 `backend._staged`；`product/backend.py` 與 `ff18db9` 位元相同。
4. **範圍**：`ff18db9..<最終 commit>` 只改第 5.1 節的三個檔；worklog 是追加（刪除行數 0）。
5. K1～K6 與 M1～M14 有實際的結果（reviewer 至少自行重做 K1、K3）。
6. **H-2**（判定 3.2 第 1 項）與 **H-3**（判定 3.3 第 4 項：折返判斷不描述為已驗證；`TX_CLI_QUOTE_HIDDEN` 與模組說明不含 DD-CONF-19 禁止的說法、不宣稱資料只留在使用者的電腦上）照原本的標示審查。

## 7. 是否改變 accepted 語義；boundary；acceptor；escalation

- **不改變 accepted 語義。** OC-1 的 intent、scope、constraints、acceptance semantics 不變；B2（CLI 先行）不變。CL-CONF-13 依 §6.0、DD-CONF-16 與 AC(3) 的字面寫定 CLI 輸出題目的方式，比 Executor 的讀法嚴格，AC(2) 照舊成立；CL-CONF-14 補上 DD-CONF-16 沒有列出的對應；CL-CONF-15 是實作的條件。都屬治理 §5.3 第 2 類（DA 的 Spec 細節）。SPEC-PLN、SPEC-R1 不修改，phase acceptance 不重開。
- **Boundary**：在 OC-1 boundary 內（`derivation-spec-conf.md` §4 第 1、7 項）。沒有新的支出、網路、憑證或私有資料範圍；行程描述不是 RB-7 的私有騎乘資料，§6.0 的禁止是 DA 的規則，本裁決只維持它的嚴格讀法，不需要 acceptor 的範圍決定。
- **不需要 acceptor**：沒有 RB-1～RB-7 的事項，沒有需要 acceptor 回答的問題。C-0（Executor 的一次 Grep 以 repo 根目錄為路徑）屬 Orchestrator／acceptor 的程序事項，本 record 不處理。
- **Escalation：沒有。** E-DA/D1 不成立：C-2 的兩種主要做法後果不同，但 §6.0、DD-CONF-16、AC(3) 的原文與 UN-2a 的範圍足以裁決（第 2.2 節）；C-1 只有一種與 DD-CONF-16 的四個代碼相容而不新增代碼的合理對應；C-3 的四種做法中只有 (a) 同時符合 DD-CONF-8、DD-CONF-16、AC(1) 與 Ticket 的檔表。E-DA/D2 不成立：本 DA 對這些問題沒有被 FA ruling 或 Reviewer finding 推翻或爭議的先前決定。

## 8. 受影響的 work items 與 evidence

- **CONF-6（#87）**：targeted correction（第 5 節），之後 R1（第 6 節）。
- **CONF-7（#88）**：CL-CONF-15 第 4 點（修改 `backend.py` 的 `_staged` 時 CLI 測試照舊通過；需要改 `__main__.py` 時另有 DA 裁決）。
- **SPEC-CONF 的 SIA**：核對 CL-CONF-13～15 的落實；SCONF-AC5「CLI 的輸出不含路徑、檔名或座標」以 T1、T4 為證據之一。
- **SPEC-DOC v3**：README／`DESIGN.md` §10 寫 CLI 的用法時，說明追問的題目不顯示引用的行程描述、exit code 的意義（CL-CONF-14）；不描述折返判斷為已驗證。
- **既有 evidence**：worklog §7.2 的 M1～M14 與 §7.5 的完整 pytest 針對 `ff18db9`；correction 之後由第 5.5 節的新結果取代（AC(2)、AC(3) 的證據必須重做；AC(1)、(4) 的測試照舊）。

## 9. 執行紀錄

只用 Read、Grep（每次都指定明確的路徑：`docs/governance/`、`src/moto_copilot/`、`tests/test_product_cli.py`）讀取上列證據。嘗試以 Bash 執行唯讀指令一次，harness 在執行之前即回報錯誤，**沒有執行任何指令**，因此沒有 `git show`／`git diff`、沒有 SHA-256、沒有測試（見表頭「證據的限制」列）。沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；沒有讀憑證；沒有執行 `experiments/` 的腳本；沒有網路或 API 請求，沒有支出；沒有修改實作、測試、worklog、Issues 或其他人的檔；沒有 checkout、reset、stash 或 commit；沒有派工 subagent。本 record 與 `derivation-spec-conf.md` §22 由 Orchestrator 核對後 commit。

Decision: CONF-6 #87 — C-2：題目中引用的行程描述片段不得出現在標準輸出（§6.0、DD-CONF-16、AC(3) 的字面；AC(2) 以遮蔽後的題目成立），以 CL-CONF-13 寫定允許清單（五個引用樣板以 `TX_CLI_QUOTE_HIDDEN`「（這裡引用的行程描述不在命令列顯示）」取代引用、`TX_Q_TRIP`／`TX_Q_DDUR`／`TX_Q_DINT` 原樣、其他題目全部不輸出並 exit 4，全有或全無，選項原樣），需要 targeted correction；C-1：接受 `refuel_unsupported`／`break_blocked` → 2、`planner_unavailable`／`preparation_failed` → 4、標準錯誤只有種類（CL-CONF-14），不需要修正；C-3：接受同一套件內唯讀的 `ConfiguredBackend._staged`（只在 `_held_bytes` 一處），不授權修改 `product/backend.py`（CL-CONF-15），correction 補 holder 不給位元組的測試與 AST 固定；O-1（合法位置而沒有可用軌跡點）實際上不會發生，接受；correction 只改 `__main__.py`、`tests/test_product_cli.py` 與 worklog 追加，T1～T6、突變 K1～K6 加 M1～M14、完整 pytest 0 failed；在 OC-1 boundary 內；不改變 accepted 語義；不需要 acceptor；沒有 escalation。
