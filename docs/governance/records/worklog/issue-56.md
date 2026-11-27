# Worklog — Issue #56（SRC-2）：氣象署結構探測工具（`experiments/cwa_probe/probe.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | SRC-2（GitHub Issue #56），SPEC-SRC v1 的第二張 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-src.md` 檔首與第 5 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 127 是本次派工；Bindings m9 的並行度 2，與 E2-9（#58）並行。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-1**（讀取憑證、送出請求，判定 3.1 第 1、2 項；另涉及第 3 項：持有憑證的程式寫出原始回應與摘要）、**H-3**（技術檢查的陳述，判定 3.3 第 3 項）；依 SPEC-SRC §5.2 的標示。H-2、H-4 依 DA 的標示不在本 Ticket（摘要只含合成資料測試；失敗即停止並明確回報，見第 8.6 節）。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `94693ef`，**DONE_WITH_CONCERNS**（第 10 節）；DA 以 CL-SRC-7～CL-SRC-10（`9dc4b77`）裁決 C-1、C-2、C-6、C-7；R1（`audit/issue-56-c1-r1.md`，agy）**BLOCKING**（R1-56-01）。cycle 2：targeted correction `e3be46e`（第 13 節），完整 pytest `13253 passed`：**DONE**；R2 尚未進行 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `195c8cc`；工作期間 Orchestrator、DA、E2-9 的 Executor 在同一 checkout 加了 commit（`384a7ee`、`c23583b`、`20b8570`、`ee0e70c`、`3bcc7b6`、`544b148`），都不碰本 Ticket 的檔。`git status --short` 在開始時只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`；之後出現 E2-9 未 commit 的 `experiments/e2/runner.py`、`tests/test_e2_runner.py`（已由 E2-9 commit），都不 stage |
| 受審 subject | cycle 1：`94693ef`（第 11 節）；cycle 2：`94693ef`＋修正 **`e3be46e`**（第 13 節），受審的狀態是 `e3be46e`。本 worklog 的各次更新都在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-SRC v1 → Issue #56。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-SRC v1，`docs/governance/records/decisions/derivation-spec-src.md`。派工時（`195c8cc`）的版本 `b278a6f237538bdd18377bb0334da865d793b6f5c95da8bbf2dcfea9fdf09624`（含 CL-SRC-1～CL-SRC-4）；工作期間 DA 以 `384a7ee` 追加 CL-SRC-5、CL-SRC-6（只關於 SRC-3 的情境檔，與 SRC-2 無關），現在是 `d236945cbdbc95315d2067e5ec851418d590f8690e833df68eb2d6ce3b3d73d9`。已讀兩者的差異（只有追加） | 見左 |
| Acceptor 決定 | `decision-20261127-acceptor-authorizations.md` 的 D-3（授權碼由 acceptor 填入 `.env`，網路只到氣象署）、D-13（W-SRC-PROBE：南投縣，最多 6 個請求）、D-14（變數名稱 `CWA_API_KEY`） | `ad42e6cbb33156623dd799aeb87db6bf243c8c4dbb2a68429b90e3cb91eb60e9` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.1、3.3、4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| SRC-1 | `src/moto_copilot/sources/cwa.py`（唯讀；`edba973` 以來沒有變更）；worklog `issue-55.md`；audit `audit/issue-55-c1-r1.md`（PASS） | `b7a4628d036f06af052248cc4693b1393e9d822e2f7840c1dffeedeb2cc9f57f` |
| Ticket | GitHub Issue #56：SPEC-SRC §5.0＋§5.2＋引用行 | Body UTF-8 SHA-256 `7727073e22d368a36896946cf1f08784ecc2a3203f58692313ed1091ca3ad5ea`（派工與 run record 事件 105、127 所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub；C-8），以 SPEC-SRC §5.0、§5.2 的原文工作 |

適用於 SRC-2 的契約內容：§4.1 的 DD-SRC-2（位置 `experiments/cwa_probe/`）、DD-SRC-3（只有探測工具從環境或 repo 根目錄 `.env` 讀**一個**指定名稱的變數，不印出、不寫入）、DD-SRC-4（授權碼只在 header，由 SRC-1 負責）；§4.3 的工具設計全文；§5.0 的禁令、不得修改的位置與共通的充分證據要求；§5.2 的範圍、AC(1)～(6)、排除、H-1、H-3；§11 的 **CL-SRC-2**（頂層 `success` 不是 `"true"`：摘要只記這個值，視為失敗並停止）、**CL-SRC-3**（探測的第一個請求核對 header 的授權碼、嚴格 JSON、沒有 User-Agent；不被接受時停止並 route 至 DA；SRC-1 現在不改，不得改成放在 URL）、**CL-SRC-4**（寫出原始回應前掃描授權碼的原樣與 URL 編碼；含有時不寫出、停止、固定訊息 `key_echoed`；AC(1) 增加對應案例）。

**派工的追加限制**：只新增 `experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py` 與本 worklog；每一個請求都經 SRC-1 的 client；任何時候都沒有網路（測試以替身的 opener 與合成回應）；不讀真實的 `.env`（`.env` 的路徑只以 `tmp_path` 下合成的 `.env` 測試，repo 根目錄是參數）；假的授權碼字串不出現在標準輸出、標準錯誤、摘要與原始檔名；合成回應的地名是公開的行政區名稱或明顯虛構；沒有私人地點的座標；突變的證據只寫到 scratchpad 或 `tmp_path`；不執行 `experiments/` 下既有的腳本；並行時只以明確路徑 stage 並用 `git commit --only`；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。W-SRC-PROBE 的真實執行（`--key-env-name CWA_API_KEY`、南投縣）不是本 work item。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a54fbc6e0a1ce7cc2`（`agent-a54fbc6e0a1ce7cc2.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`，description「Executor: SRC-2 (#56)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 66 則}，只有一個元素（第 11 節記錄結案前的再次觀測）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§5.2 列出的檔）：

- `experiments/cwa_probe/probe.py`：命令列（`--key-env-name`、`--request`（1～6 次）、`--raw-dir`、`--summary-out`）、送出前的檢查、授權碼的讀取、CL-SRC-4 的掃描、CL-SRC-2 的處理、§4.3 的結構摘要、停止與 CL-SRC-3 的回報。只匯入標準函式庫、`moto_copilot.contracts.freeze_manifest`（`parse_strict_json`）與 `moto_copilot.sources.cwa`（`CwaClient`、`CwaFailure`、`CwaResponse`、`DATASET_ID`）。
- `tests/test_cwa_probe.py`：37 個 AC 檢查（以 `test_ac[...]` 執行）、39 個突變（`test_mutation_each_mutant_is_caught[...]`）、突變框架本身的對照、網路與讀檔的防護等，collect 為 **81 個測試**。

**沒有修改**：`src/moto_copilot/sources/`（含 `cwa.py`、`__init__.py`、`fuel.py`）、`planner/`、`validator/`、`routes/`、`routing/`、`app/`；FM-6 的 16 個檔；`experiments/` 的其他目錄（`e1_lite/`、`freeze/`、`e2/` 等）；其他既有測試與 fixture；`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。沒有建立 `experiments/cwa_probe/results/`（它由 W-SRC-PROBE 的真實執行在寫出摘要時建立）。

**排除（§5.2）**：真實執行（W-SRC-PROBE）。也沒有做：回應的解析與快照（v2 的 SRC-4～SRC-6）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 全文；Implementation Profile §3～§5、§9；治理本文 §3.5、§3.7、§3.8；SPEC-SRC v1 全文（含 §11 CL-SRC-1～CL-SRC-4，以及工作期間追加的 CL-SRC-5、CL-SRC-6）；`decision-20261127-acceptor-authorizations.md` 的 §1、§2、§5；`decision-20261117-high-risk-categories.md` 的 §3.1、§3.3、§4、§5；run record 事件 105～128；SRC-1 的 `cwa.py`（唯讀）、worklog `issue-55.md`；`experiments/pln_live/live_check.py` 的 `.env` 讀法與安全的 argparse（同樣的 C3 做法）、`tests/test_pln_live.py` 的突變框架、`tests/test_sources_cwa.py` 的替身寫法；`contracts/freeze_manifest.py` 的 `parse_strict_json`、`rule_b_sha256`、`code_fingerprint`。
2. 撰寫 `probe.py`（第 6、7 節）。
3. 撰寫 `tests/test_cwa_probe.py`；第一次執行有 1 處失敗，是測試本身的問題（AST 的禁用名稱誤含 `requests`，那是模組的區域變數名稱；匯入的核對另外已排除 `requests` 模組），刪除該名稱後 `81 passed`。實作沒有因此修改。
4. Self-verification（第 8 節）：新測試、39 個突變與其被抓到的原因、命令列在不讀授權碼的路徑上的冒煙、FM-6、私有資料閘門、範圍、主 checkout 的完整 pytest。
5. 本機 commit（實作與測試），之後本 worklog 的 record-only commit。

## 5. AC 表

測試都在 `tests/test_cwa_probe.py`，每一列是 `test_ac[<標籤>]` 的一個案例（檢查函式名稱見第二欄）。`FAKE_KEY` 是合成的 `CWA-SYNTH-PROBE/FAKE+KEY=0001`（含 `/`、`+`、`=`，使它的 URL 編碼與原樣不同）。每一次執行：repo 根目錄是 `tmp_path` 下的合成目錄（自己的 `.env`、`experiments/cwa_probe/results/`），環境是會記錄被讀名稱的合成 mapping，`--raw-dir` 在 `tmp_path` 下；讀取 `tmp_path` 以外任何檔案的動作會失敗（讀檔防護）。

| AC | 內容 | 檢查（`check_*`）與結果 | 判定 |
| --- | --- | --- | --- |
| (1) | 環境優先；有值時不讀 `.env` | `environment_value_is_used_and_dotenv_is_not_read`：三個請求的 header 都是 `{"Authorization": FAKE_KEY}`；讀取的檔案為空；環境只被問過 `CWA_API_KEY` 一次、沒有被列出（`.env` 中同名的另一個值不被使用） | PASS |
| (1) | 否則 repo 根目錄 `.env`，只用那一個變數 | `dotenv_is_read_for_the_one_variable_only`（`.env` 有註解、其他變數、前綴相同的 `CWA_API_KEY_OTHER`、`ANTHROPIC_API_KEY`、帶空白與引號的目標行：只讀了 `<root>/.env`，header 是目標值，其他值不出現在任何輸出）；`an_empty_environment_value_falls_back_to_dotenv`；`other_variables_never_make_a_key`（只有其他變數、大小寫不同的名稱、空值：`refused`，送出 0 次）；`no_dotenv_and_no_environment_is_refused` | PASS |
| (1) | 值不出現在標準輸出、標準錯誤、摘要與原始檔名 | `the_key_is_never_shown`：全部成功（exit 0、摘要與 3 個原始檔都在）、401、500、逾時、含授權碼文字的 `OSError`、BOM、`success = "false"`、兩種回顯，以及五種拒絕；`assert_no_key_anywhere` 對每一種形式（原樣、`quote`、保留 `/` 的 `quote`、兩者的小寫十六進位、JSON 的 `\/`）掃描標準輸出、標準錯誤、摘要、原始檔名與原始檔內容 | PASS |
| (1) CL-SRC-4 | 回顯授權碼的回應不寫出、停止、固定訊息 `key_echoed` | `a_reply_echoing_the_key_is_not_written_and_stops`：上述 6 種形式 ×（值中、鍵名中）＝12 案：exit 1，送出 1 次（共 3 個請求），`--raw-dir` 是空的，標準錯誤恰為 `key_echoed\n`，摘要中該回應只有 `request`、`status = key_echoed`；`a_unicode_escaped_echo_is_found`（以 JSON 的 `\uXXXX` 拼出的授權碼由解碼後的字串找到）；`a_later_echo_keeps_the_earlier_replies`（第 2 個回應回顯：第 1 個原始檔保留，第 2 個不寫，送出 2 次） | PASS |
| (1) 補充 | 含授權碼的 `--request`（會進 URL）在送出之前拒絕 | `a_request_holding_the_key_is_refused`（`locationName` 中原樣、`elementName` 中 URL 編碼） | PASS |
| (1) 補充 | `--key-env-name` 的檢查；Anthropic 的名稱拒絕 | `the_key_env_name_is_checked`（`ANTHROPIC_API_KEY`、小寫、`Anthropic_Base`、空、數字開頭、`-`、空白、換行、129 字元、缺少：exit 2，環境沒有被問、沒有讀檔） | PASS |
| (1) 補充 | SRC-1 拒絕的授權碼在送出之前拒絕，訊息不含值 | `a_key_refused_by_src1_is_refused_before_sending`（空白、Tab、非 ASCII、513 字元） | PASS |
| (1) 補充 | 其他參數被拒絕時不讀授權碼 | `refusals_do_not_read_the_key`（語法錯誤、7 個請求、缺 `--raw-dir`、`--summary-out` 不合格：環境沒有被問、`.env` 沒有被讀） | PASS |
| (2) | 語法不合時在送出之前拒絕 | `bad_requests_are_refused_before_sending`：25 種（空、小寫、位數、前後空白、結尾的 `;`、沒有 `=`、空值、空的名稱、順序相反、重複、未知的參數、大小寫不同的參數名、NUL、LF、零寬空白、DEL、BOM、全形字母）：exit 2，送出 0 次，訊息不重複輸入 | PASS |
| (2) | 超過 6 個在送出之前拒絕 | `more_than_six_requests_are_refused`（7 個：拒絕；0 個：拒絕；恰 6 個：送出 6 次、6 個原始檔） | PASS |
| (2) 補充 | 合格的請求依原樣送出 | `good_requests_are_sent_as_given`：opener 收到的 URL 等於 SRC-1 的 `_request_url` 對同一參數的結果；摘要的 `request` 欄逐字相同 | PASS |
| (3) | 任一請求失敗即停止，之後不送出（替身計數） | `each_failure_stops_the_run`：11 種（401、403、404、500、429、302、逾時、連線重設、BOM、重複的鍵、HTML）× 在第 1 或第 2 個請求：送出次數等於失敗的位置；摘要的 `stopped` 恰為 `{request, reason, note}`；失敗的那筆只有 `request`、`status`；之前的原始檔都在；exit 1；標準錯誤有原因與「route to the Design Authority」；`a_too_large_reply_stops_the_run`（20,000,001 位元組） | PASS |
| (3) CL-SRC-2 | `success` 不是 `"true"`：只記這個值，停止 | `success_not_true_is_recorded_and_stops`：12 種值（`"false"`、`false`、`true`、`"TRUE"`、`" true"`、`null`、`0`、`1.5`、物件、陣列、65 字元與含控制字元的字串：後四者記為 `{"type": ...}`）× 第 1 或第 2 個請求：送出次數等於位置；該筆恰為 `{request, status = success_not_true, success}`；原始回應有寫出；預報值不出現在摘要；`success_true_or_absent_is_a_reply`（`"true"` 或沒有 `success`、頂層是陣列：正常繼續） | PASS |
| (3) 補充 | 原始檔已存在、摘要失敗也停止 | `a_raw_file_that_exists_stops_the_run`（替身在第 2 次呼叫時先放一個同名檔：不覆寫，`raw_not_written`，送出 2 次）；`a_summary_defect_stops_the_run`（摘要函式拋出含授權碼文字的例外：`summary_error`，例外內容不出現） | PASS |
| (3) CL-SRC-3 | 拒絕清楚回報，route 至 DA，不得改放 URL | `cl_src_3_rejections_say_route_to_da_and_never_url`：`unauthorized`、`not_json`、`http_error`、`success_not_true` 的固定說明都含「Design Authority」「不得把授權碼改放在 URL」「之後的請求沒有送出」；說明的集合恰為 SRC-1 的 8 個原因加 4 個探測的原因 | PASS |
| (4) | `--raw-dir` 在 repo 之內、不是空的（以及不存在、是檔案）時在送出之前拒絕 | `raw_dir_is_outside_the_repository_existing_and_empty`：合成 repo 之內、之內的空目錄、repo 根目錄本身、**真實 repo 的 `src/`**（訊息為「inside the repository」，在讀取目錄內容之前就拒絕）、不存在、檔案、非空：exit 2，送出 0 次，環境沒有被問 | PASS |
| (4) | `--summary-out` 不在 `experiments/cwa_probe/results/` 之下或已存在時在送出之前拒絕 | `summary_out_is_a_new_json_file_in_results`：`cwa_probe/` 下、`results/sub/` 下、`.txt`、沒有副檔名、repo 根目錄、`results/../`、已存在（內容沒有被改）、`tmp_path` 的其他位置、真實 repo 的 `results/`、空字串：拒絕；`results/` 中新的絕對路徑：接受；`the_results_directory_is_made_when_missing` | PASS |
| (5) | 摘要恰有 §4.3 的欄位 | `the_summary_has_exactly_the_fields`：頂層恰為 `title`、`statement`、`requests_planned`、`requests_sent`、`stopped`、`replies`；成功的每一筆恰為 `request`、`status`、`size_bytes`、`sha256`、`key_tree`、`locations`、`elements`、`sun`；`size_bytes` 與 `sha256`（規則 B）等於原始位元組；標準輸出等於摘要檔；原始檔逐位元組等於回應 | PASS |
| (5) | 各欄位的值 | `the_summary_values`：7 個地點 → `count = 7`、前 5 個名稱與代號；元素「天氣現象」逐 3 小時 `{10800: 28}`、逐 12 小時 `{43200: 14}`、最早的 `StartTime` 與最晚的 `EndTime`；只有 `DataTime` 的「溫度」→ 時段為空、`null`；日出日沒的欄位名稱（`Date`、`SunRiseTime`…）與日期範圍（不依順序）；鍵的樹只有鍵名與型別、陣列取第一項；`period_distribution_and_mixed_times`（舊式小寫鍵、`YYYY-MM-DD HH:MM:SS`、無法解析的時間記為 `seconds = null`、帶與不帶時區的時間混在一起時不比較） | PASS |
| (5) | 地點名稱最多 5 個 | `at_most_five_locations_are_named`（0、1、5、6、7 個） | PASS |
| (5) | 不含授權碼、header、URL；不含數值以外的大段內容 | `no_url_header_key_or_values_in_the_summary`（沒有 `https://`、主機名、`datastore`、`format=JSON`、`Authorization`、`header`、預報值的標記、日出時刻、經緯度）；`long_or_odd_texts_are_not_kept`（超過 64 字元或含控制字元的名稱、代號、鍵名不保留） | PASS |
| (5) H-3 | 摘要的陳述 | `h3_statement_wording`：陳述含「技術檢查」「不是天氣預報」「不含任何預報數值」「不是官方警特報」「不是對產品或資料的驗證」「不是 E1 Lite 或 E2 的結果」「降雨機率 ≥70% 的規則不是官方警特報」；摘要中沒有 `P90`、「百分位」「已驗證」「驗證通過」`PASS`、「準確」等宣稱 | PASS |
| (5) 補充 | 無法輸出中文的主控台不使探測中斷 | `stdout_survives_a_console_without_cjk`（標準輸出改以 `\uXXXX` 印出；摘要檔仍是 UTF-8 的原文） | PASS |
| (6) | 測試全程沒有網路（替身 opener） | autouse `no_network`（`socket.socket`、`create_connection`、`getaddrinfo` 一律失敗）與 `test_ac6_the_network_guard_is_in_effect`；`every_request_goes_through_src1_and_the_stand_in`（每個呼叫的 URL 以 SRC-1 的端點開頭、不含授權碼，header 恰為 `Authorization`，逾時 30 秒）；`without_an_opener_the_client_uses_src1s_transport`（不給 opener 時，被替換的 `cwa._https_get` 收到 3 次呼叫：探測沒有自己的傳輸）；`the_probe_imports_no_network_module`（AST：匯入恰在允許清單內，沒有 `socket`、`ssl`、`urlopen`、`HTTPSConnection`、`print`、`logging` 等名稱，使用 `CwaClient`）；`test_ac6_the_read_guard_refuses_files_outside_tmp_path` | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| 命令列 | `PYTHONPATH=src .venv/Scripts/python.exe experiments/cwa_probe/probe.py --key-env-name <名稱> --request '<dataset_id>[;locationName=<名稱,…>][;elementName=<名稱,…>]'（1～6 次） --raw-dir <repo 之外、已存在的空資料夾> --summary-out experiments/cwa_probe/results/<新檔>.json`。exit 0：每個請求都得到已摘要的回應；1：停止；2：送出之前拒絕 |
| `run(argv=None, *, repo_root=REPO_ROOT, environ=None, opener=None, stdout=None, stderr=None)` | 程式本體；`repo_root`、`environ`、`opener` 只供測試（合成的 repo、環境與傳輸）；`main(argv)` 只呼叫 `run(argv)` |
| `check_requests`、`check_raw_dir`、`check_summary_out`、`check_key_env_name` | 送出之前的四項檢查（依此順序），失敗時 `Refused(code, text)`，`text` 是固定文字 |
| `load_key(name, repo_root, environ)` | 環境中該名稱的非空值，否則 `repo_root/.env` 中 `name=value` 的那一行（去掉引號）；沒有則 `None` |
| `key_forms(key)` | CL-SRC-4 掃描的形式：原樣；`quote`（`safe=""` 與保留 `/`）與 `quote_plus` 的結果，大寫與小寫十六進位；JSON 字串內文（含 `\/`） |
| `summarize_reply(response, data)` | §4.3 的一筆：`size_bytes`、`sha256`、`key_tree`、`locations`、`elements`、`sun` |
| 摘要 | `title`、`statement`（H-3）、`requests_planned`、`requests_sent`、`stopped`（`null` 或 `{request, reason, note}`）、`replies`（每筆有 `request` 與 `status`；`ok` 時另有上述 6 欄；`success_not_true` 時另有 `success`；其他狀態沒有其他欄） |
| 原始檔 | `<raw-dir>/<NN>-<dataset_id>.json`，以 `xb` 建立（存在就失敗） |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-56-1 | **檢查的順序**：`--request` → `--raw-dir` → `--summary-out` → `--key-env-name` → 讀授權碼 → 請求中是否含授權碼 → SRC-1 是否接受授權碼；任一失敗即以固定的一行拒絕（exit 2），不送出。參數被拒絕時不碰授權碼 | AC(2)、AC(4)「在送出之前拒絕」；與 `pln_live/live_check.py` 相同的做法：沒有必要就不讀憑證 |
| D-56-2 | **授權碼的讀取**：`environ.get(name)` 非空時使用；否則讀 `repo_root/.env`（UTF-8，容許開頭的 BOM），取第一行 `name=value`（去掉前後空白與引號）；空值視為沒有。不寫回環境變數（與 `pln_live` 不同：值直接交給 `CwaClient`） | DD-SRC-3、AC(1)；C3 的做法。`.env` 必須讀整個檔才能找到那一行，但只使用那一行（C-3） |
| D-56-3 | **`--key-env-name` 的語法**是環境變數名稱（`[A-Za-z_][A-Za-z0-9_]{0,127}`），而且**拒絕 `ANTHROPIC` 開頭的名稱** | §4.3 只寫「名稱」。誤把 Anthropic 的金鑰送到氣象署是 H-1 的外洩（第三方收到另一個憑證）；這個拒絕只會更嚴格，不影響 D-14 的 `CWA_API_KEY`（C-4） |
| D-56-4 | **`--request` 的語法**：`;` 分段；第一段是 SRC-1 的 `DATASET_ID`；之後依序最多一個 `locationName=`、最多一個 `elementName=`（順序固定、參數名大小寫須相同）；每個名稱以逗號分開、非空、不含 Unicode C 類字元（與 SRC-1 的檢查相同，所以 SRC-1 在送出時不會再拒絕）；至少 1 個、最多 6 個 | §4.3 的寫法 `<dataset_id>[;locationName=…][;elementName=…]`；AC(2) |
| D-56-5 | **請求中含授權碼（任一形式）時拒絕** | 授權碼若被誤打成地點或元素名稱，會進到 URL（DD-SRC-4 禁止）；更嚴格 |
| D-56-6 | **`--raw-dir`**：解析（resolve）後不得等於或位於傳入的 `repo_root` 與本檔所在的真實 repo 之內；必須是已存在的目錄且為空。原始檔名是 `<NN>-<dataset_id>.json`（`dataset_id` 已合語法，不可能含路徑分隔或授權碼），以 `xb` 建立 | §4.3「不存在才建立」「拒絕 repo 之內的位置」、AC(4)。兩個 repo 根目錄都檢查：測試用合成的根目錄時，真實 repo 仍被拒絕 |
| D-56-7 | **`--summary-out`**：相對路徑以 `repo_root` 為基準；解析後的上一層必須**恰為** `repo_root/experiments/cwa_probe/results/`（不接受子目錄），副檔名 `.json`，不存在；`results/` 不存在時在寫出摘要時建立 | §4.3 的路徑形式 `experiments/cwa_probe/results/<新檔>.json`；只接受直接在 `results/` 中的檔，較嚴格 |
| D-56-8 | **CL-SRC-4 的形式**：原樣、`quote`／`quote_plus`（`safe=""` 與 `safe="/"`）、十六進位大寫與小寫、JSON 字串內文（含 `\/`）；先掃描原始位元組，再掃描解析後的每一個字串（含鍵名），所以 `\uXXXX` 拼出的授權碼也會被找到。發現時不寫該回應、該筆摘要只有 `status = key_echoed`（不記大小或雜湊），標準錯誤恰為 `key_echoed`。另外在寫出與印出摘要之前，以同樣的形式掃描整份摘要；發現時兩者都不做（多一層防護；正常情況下不會發生） | CL-SRC-4「原樣，以及 URL 編碼後的形式」；JSON 跳脫與小寫十六進位是同一授權碼的其他寫法，較嚴格。`quote_plus` 對 SRC-1 接受的授權碼（沒有空白）與 `quote` 相同，保留只為完整（C-5） |
| D-56-9 | **CL-SRC-2 的值**：只有頂層是物件且有 `success` 時才判斷；值必須**恰為字串 `"true"`**（布林 `true`、`"TRUE"`、`" true"` 都視為不是）；記錄的值是 JSON 純量（字串需 ≤64 字元且不含控制字元），否則只記型別 `{"type": ...}` | CL-SRC-2 的原文；fail closed。只記型別是為了不把任意大的內容放進摘要（「不含任何數值以外的大段內容」） |
| D-56-10 | **`success` 不是 `"true"` 的回應仍寫到 `--raw-dir`**（在 CL-SRC-4 的掃描之後），摘要中只記那個值 | CL-SRC-2 只規定摘要與停止；原始回應是公開資料、在 repo 之外、不進 git；保留它讓 DA 依 CL-SRC-3 判斷失敗的原因。若 DA 認為不應寫出，只需刪掉寫出前的一個分支（C-1） |
| D-56-11 | **停止的條件**：SRC-1 的 `CwaFailure`（其原因）、`key_echoed`、`success_not_true`、`raw_not_written`（原始檔無法建立）、`summary_error`（摘要函式出錯，內容不保留）。每一個都停止並寫 `stopped = {request, reason, note}`；`note` 是固定的說明，含 SPEC-SRC §5.4 與 CL-SRC-3 的 routing（route 至 DA、不得改放 URL、之後的請求沒有送出）；標準錯誤一行原因（`key_echoed` 時恰為 `key_echoed`） | §4.3「任何失敗即停止」；CL-SRC-3「清楚回報拒絕」。摘要函式的錯誤也停止（fail closed），代價是一次真實執行可能因探測工具的缺陷而提早結束（C-2） |
| D-56-12 | **地點、元素與日出日沒資料的辨認**（鍵名不分大小寫）：地點＝有 `LocationName` 或 `CountyName` 的物件，代號取 `Geocode`；元素＝有 `ElementName` 的物件，其下有 `StartTime` 與 `EndTime` 的物件是一個時段；日出日沒資料＝有 `Date` 且有含 `sunrise` 或 `sunset` 的鍵的物件。時間以 `datetime.fromisoformat` 解析（`T` 或空白、有無時區）；時段長度以秒記；無法解析或帶與不帶時區混合時 `seconds = null`；最早、最晚在混合時是 `null` | §4.3 沒有寫回應的鍵名（真實結構是 W-SRC-PROBE 要取得的事實，SB-4）。這些鍵名是依公開文件的印象選的，**NOT VERIFIED**；不符時這些欄位會是 0 或空，但鍵的樹仍完整顯示結構（C-6） |
| D-56-13 | **只保留短的文字**：名稱、代號、鍵名、時間的文字最多 64 字元且不含控制字元，否則為 `null`（鍵名改為 `<omitted key N>`）；鍵的樹每個物件最多 200 個鍵、深度 40；元素最多 50 種 | 「不含任何數值以外的大段內容」 |
| D-56-14 | **摘要多出的欄位**：`title`、`statement`（H-3 的陳述）、`requests_planned`、`requests_sent`、`stopped` 與每筆的 `request`（資料集與送出的名稱，不是 URL）、`status`，以及 CL-SRC-2 的 `success` | §4.3 的列舉是每個回應的內容；請求的識別、狀態與停止原因是 §4.3「任何失敗即停止」、CL-SRC-2、CL-SRC-3、CL-SRC-4 所需；陳述是 H-3（判定 3.3 第 3 項）。AC(5)「恰有第 4.3 節的欄位」以這個讀法測試（C-7） |
| D-56-15 | **標準輸出**：寫出摘要檔之後，印出同一份文字；主控台無法編碼中文時改以 `\uXXXX` 印出，不中斷 | §4.3「也印在標準輸出」；避免 Windows 主控台的編碼錯誤在請求之後使探測失敗 |
| D-56-16 | **沒有自己的傳輸**：`opener` 原樣交給 `CwaClient`（`None` 時是 SRC-1 的 `_https_get`）；本檔不匯入 `socket`、`ssl`、`http`、`urllib.request` | 派工「每一個請求都經 SRC-1 的 client」；AC(6) |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 新測試與突變

- `tests/test_cwa_probe.py`：**`81 passed`**（主 checkout、既有的 `.venv`，`-p no:cacheprovider`，約 6 秒）。
- 第一次執行的失敗與修正見第 4 節第 3 項（測試本身）。
- **突變**（H-1 28 個、H-3 11 個，共 39 個）：測試檔中的 `MUTANTS`，每一個把 `probe.py` 的一處改寫後寫到 `tmp_path`，載入該複本，執行對應的 AC 檢查並斷言它失敗；`test_mutation_an_unchanged_copy_passes_every_check` 證明未改寫的複本通過全部 37 個檢查（框架本身沒有誤判）。**主 checkout 的 `probe.py` 從未被修改。** 結果：**39 個全部被抓到**。
- 被抓到的**原因**另以 scratchpad 的腳本逐一記錄（`…/scratchpad/src56/why_caught.py`；結果 `…/scratchpad/src56/mutation-why.json`，不進 git）：38 個由該檢查的斷言抓到，且斷言就是該突變要破壞的性質（例如「no scan before writing」由 `outcome.code == 1` 與 `raw == {}` 抓到）。兩點說明（C-9）：(1)「control characters allowed」在探測自己的檢查拿掉後，由 SRC-1 在送出前拋出的 `ValueError` 抓到（第二道防線；行為是程式中斷而不是固定的拒絕，仍沒有送出）；(2)「the key written into the summary」由寫出前的整份摘要掃描（D-56-8）擋下，因此是以「exit 不是 0、沒有摘要」被抓到，不是以授權碼出現被抓到。

| # | 突變（H-1） | # | 突變（H-1，續；H-3） |
| --- | --- | --- | --- |
| H1-01 | `.env` 中任何變數都被使用 | H1-15 | 先讀授權碼再檢查參數 |
| H1-02 | 環境有值仍讀 `.env`（標籤沒有 `H1` 前綴） | H1-16 | 不給 opener 時用自己的傳輸 |
| H1-03 | 環境被整個列出 | H1-17 | 容許 7 個請求 |
| H1-04 | 名稱不分大小寫 | H1-18 | 失敗不停止 |
| H1-05 | 印出授權碼 | H1-19 | `success = "false"` 不停止（CL-SRC-2） |
| H1-06 | 授權碼寫進摘要 | H1-20 | `success` 的值不記錄（CL-SRC-2） |
| H1-07 | 授權碼進原始檔名 | H1-21 | 名稱的順序不檢查 |
| H1-08 | 寫出前不掃描（CL-SRC-4） | H1-22 | 容許控制字元 |
| H1-09 | 只掃描原樣（沒有 URL 編碼） | H1-23 | `--raw-dir` 在 repo 之內也接受 |
| H1-10 | 沒有小寫十六進位 | H1-24 | 只檢查傳入的 `repo_root`（真實 repo 不檢查） |
| H1-11 | 不掃描解析後的字串 | H1-25 | `--raw-dir` 非空也接受 |
| H1-12 | `key_echoed` 之後繼續送出 | H1-26 | 原始檔以 `wb` 覆寫 |
| H1-13 | 含授權碼的請求照送 | H1-27 | `--summary-out` 任何位置的 `.json` 都接受 |
| H1-14 | 接受 Anthropic 的名稱 | H1-28 | 已存在的摘要檔也接受 |
| H3-01 | 陳述改稱是天氣預報 | H3-07 | 失敗記為 `ok` |
| H3-02 | 拿掉「≥70% 的規則不是官方警特報」 | H3-08 | 停止時 exit 0 |
| H3-03 | 陳述改稱「已驗證通過」 | H3-09 | 時段長度算錯（分鐘） |
| H3-04 | 鍵的樹保留預報值 | H3-10 | 最早的開始取最後一筆 |
| H3-05 | 顯示 7 個地點名稱 | H3-11 | 日出日沒的日期不排序 |
| H3-06 | 摘要含請求的 URL | | |

（上表的編號只為閱讀；權威清單是測試檔 `MUTANTS` 的 39 個標籤。）

### 8.2 FM-6 與 E1 凍結（§5.0「FM-6 的指紋不變」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（主 checkout，工作目錄含本 Ticket 未 commit 的兩個新檔）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同**；`experiments/cwa_probe/` 不在 FM-6 的範圍內 |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |

### 8.3 命令列的冒煙（不讀授權碼的路徑）

在主 checkout 以 `PYTHONPATH=src .venv/Scripts/python.exe experiments/cwa_probe/probe.py` 執行三次，都在讀取授權碼之前結束（D-56-1），所以真實的 `.env` 沒有被讀，也沒有送出任何請求：`--help`（exit 0）；只有 `--key-env-name CWA_API_KEY --raw-dir x --summary-out y`（`refused: at least one --request is required`，exit 2）；未知的參數 `--bogus <文字>`（`refused: unrecognized, missing or invalid arguments (values not shown); see --help`，exit 2，沒有重複輸入的文字）。

### 8.4 主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；2026-11-28 04:24:47 開始、04:32:17 結束（+08:00）。當時 HEAD 是 `20b8570`，工作目錄有本 Ticket 未 commit 的兩個新檔（內容與之後的實作 commit 逐位元組相同：SHA-256 在執行前後與 commit 中都一樣），以及 E2-9 未 commit 的 `experiments/e2/runner.py`、`tests/test_e2_runner.py`（之後由 E2-9 commit 為 `ee0e70c`）；它們的測試也在這次執行中。
- 結果：**`13232 passed in 448.73s (0:07:28)`**，exit 0；輸出中 `failed`、`error`、`skipped`、`xfail` 的計數是 0。輸出檔 `…/scratchpad/src56/full-pytest.txt`（SHA-256 `66bf77ddeece4baa8af0340efce93a702429cab7083c923907bb5474de7abfda`，不進 git）。
- 沒有新增 xfail／skip；既有測試沒有修改。
- 執行方式：以前景指令啟動，180 秒後 harness 自動轉為背景（C-10）；等待其結束後才 commit。
- 之後 SRC-3 的修正（#57 K-1）在工作目錄修改了 `src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py`（未 commit，不是本 Ticket 的）；本 Ticket 的檔與它們不相依，上述結果不涵蓋那些修改。

### 8.5 範圍

- `git show --name-only 94693ef`：只有 `experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`，都是 §5.2 列出的檔；本 worklog 在之後的 record-only commit。
- 不得修改的位置（§5.0 的清單、`src/moto_copilot/sources/`、`pyproject.toml`、`.gitignore`、`CLAUDE.md`、`AGENTS.md`、`.claude`）：本 Executor 沒有改動；工作目錄中其他未 commit 的修改屬 E2-9 與 SRC-3 的 Executor，沒有 stage。
- 換行：commit 中是 LF（`git ls-files --eol`：`i/lf`）。
- commit 的 diff 中，合成的假授權碼字串只出現在測試檔的常數定義（1 處）；沒有任何真實的憑證值。

### 8.6 H-1、H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-1（讀取憑證、送出請求；寫出回應與摘要）**
- diff 與新檔中沒有憑證值：測試只用合成的 `FAKE_KEY`、`OTHER_VALUE` 與明顯虛構的字串；沒有讀真實的 `.env`（讀檔防護使 `tmp_path` 以外的讀取失敗；命令列的冒煙都在讀授權碼之前結束），沒有設定或印出任何真實的授權碼。
- 只讀一個變數（AC(1)：環境只被問過該名稱、沒有被列出；`.env` 只使用那一行）；值不出現在標準輸出、標準錯誤、摘要、原始檔名與原始檔內容（CL-SRC-4），以 6 種形式掃描；拒絕訊息是固定文字。
- 端點：探測沒有端點或 URL 的參數，也沒有自己的傳輸；每個請求都經 SRC-1（固定端點、授權碼只在 header、不跟隨重新導向、TLS 驗證、不讀環境變數，SRC-1 的 audit PASS）。誤用的防護：含授權碼的請求、Anthropic 的變數名稱都在送出之前拒絕。
- 送出的數量：最多 6 個、每個一次、任一失敗即停止（AC(2)、AC(3)；SRC-1 沒有重試）。氣象署開放資料不計費，沒有付費呼叫。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**（第 11 節記錄 commit 之後的再次核對）。
- 未驗證：氣象署是否接受 header 的授權碼、嚴格 JSON、沒有 User-Agent 的請求（CL-SRC-3，W-SRC-PROBE 的第一個請求核對）；真實回應是否回顯授權碼（本工具在真實執行中掃描）。

**H-3（技術檢查的陳述）**
- 摘要的 `statement` 寫明它是結構的技術檢查，不是天氣預報、不含預報數值、不是官方警特報、不是驗證、不是 E1 Lite 或 E2 的結果，降雨機率 ≥70% 的規則不是官方警特報；有測試與 3 個突變。
- 摘要不含任何預報值、日出時刻或經緯度（只有鍵名、型別、名稱、代號、時段長度、時間範圍）；有測試與突變。
- 本 Ticket 沒有任何真實的執行結果：測試的回應全部是合成的；本 worklog 沒有把任何結果寫成氣象署的資料。W-SRC-PROBE：**NOT RUN**。

**H-4（不在 DA 的標示中；資訊）**：失敗、`success` 不是 `"true"`、回顯、無法寫出、摘要錯誤都停止並明確回報原因，不補值、不以預設結果繼續。

### 8.7 用語、私有資料與外部活動

- 用語：模組、測試與本 worklog 沒有把結構摘要寫成預報、警特報、驗證或實驗結果；沒有 `ETA_safe`、百分位數、Google Maps、折返的陳述。
- 合成資料：回應的地名只有公開的行政區名稱（南投縣、埔里鎮、魚池鄉、仁愛鄉、竹山鎮、水里鄉、信義鄉、國姓鄉）；代號（`SYN0000`…）、經緯度（`1.25`、`2.5`）、預報值（`VALUE-SENTINEL-…`）與日期（2031 年）都是虛構的；沒有私人地點的座標、GPX 或騎乘資料。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：autouse fixture 使 socket 的連線與名稱解析失敗；每一次執行都給替身的 opener（或替換 SRC-1 的 `_https_get`）。沒有呼叫 GitHub。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `src/`、`tests/`、`experiments/`、`docs/` 下的明確路徑。沒有執行 `experiments/` 下既有的腳本（只執行了本 Ticket 新增的 `probe.py` 的三個不讀授權碼的路徑）。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-1、H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-SRC 的 SIA 在 SRC-1～SRC-3 結案之後。
- W-SRC-PROBE 依 SPEC-SRC §5.4 在 SRC-1、SRC-2 的 audit closure 之後；它本身另需 independent audit。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| C-1 | **`success` 不是 `"true"` 的回應有寫到 `--raw-dir`**（D-56-10）。CL-SRC-2 只規定摘要只記這個值並停止，沒有說原始回應是否寫出；我選擇寫出（公開資料、在 repo 之外、方便依 CL-SRC-3 判斷原因）。若 DA 的意思是失敗的回應一律不寫，是一個分支的修改 | **Design Authority**（CL-SRC-2 的讀法；不阻擋） |
| C-2 | **摘要函式的錯誤也停止**（D-56-11，fail closed）：若真實回應的形狀使摘要函式出錯，W-SRC-PROBE 會在該請求停止，之後的請求不送出；原始回應已在 `--raw-dir`。D-13 限制每個請求一次、不重試，所以重跑需要 DA／acceptor 的決定 | Design Authority（W-SRC-PROBE 的執行；資訊） |
| C-3 | **`.env` 的讀取**必須讀整個檔才能找到那一行；程式只使用 `--key-env-name` 那一行，其他行不被使用、不出現在任何輸出（AC(1) 的讀法） | Reviewer |
| C-4 | **拒絕 `ANTHROPIC` 開頭的 `--key-env-name`**（D-56-3）與**含授權碼的請求**（D-56-5）是 §4.3 沒有寫的額外防護，只會更嚴格 | Reviewer |
| C-5 | **CL-SRC-4 的形式**比「原樣與 URL 編碼」多了小寫十六進位、JSON 跳脫與解析後字串的掃描（D-56-8）；`quote_plus` 對 SRC-1 接受的授權碼與 `quote` 相同（沒有空白），沒有獨立的突變 | Reviewer |
| **C-6** | **地點、元素、日出日沒的辨認所用的鍵名是 NOT VERIFIED**（D-56-12：`LocationName`／`CountyName`、`Geocode`、`ElementName`、`StartTime`／`EndTime`、`Date`＋含 sunrise／sunset 的鍵，不分大小寫）。真實結構是 W-SRC-PROBE 要取得的事實；鍵名不符時，摘要的 `locations`、`elements`、`sun` 會是 0、空或 `null`，但 `key_tree` 仍完整列出鍵與型別，所以 SB-4 所需的事實仍可從摘要取得；只有「每個元素的時段長度的分布」在鍵名不符時無法得到（例如只有 `DataTime` 的元素在合成案例中時段為空）。W-SRC-PROBE 之後若需要不同的辨認規則，屬 v2 的 derivation 或一次修正 | **Design Authority**（W-SRC-PROBE 的結果解讀；資訊） |
| C-7 | **AC(5)「恰有第 4.3 節的欄位」的讀法**（D-56-14）：除了 §4.3 列舉的每個回應的內容，摘要另有請求的識別、狀態、停止原因與 CL-SRC-2 的值，以及 H-3 的 `title`、`statement`；測試以「恰為這些鍵」核對 | Reviewer；必要時 Design Authority |
| C-8 | **Issue #56 的內文沒有讀回**（派工禁止網路與 GitHub）；以 SPEC-SRC §5.0、§5.2 的原文與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-9 | **突變的兩點說明**（第 8.1 節）：「control characters allowed」由 SRC-1 的第二道檢查抓到；「the key written into the summary」由整份摘要的掃描擋下 | Reviewer（資訊） |
| C-10 | **完整 pytest 被 harness 移到背景**（第 8.4 節）：以前景指令啟動，180 秒後 harness 自動轉為背景；結果由完成通知與輸出檔取得 | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | W-SRC-PROBE（SRC-1、SRC-2 的 audit closure 之後；`--key-env-name CWA_API_KEY`、南投縣、最多 6 個請求） | Orchestrator；acceptor 已確認（D-13、D-14） |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `94693ef`；SHA-256 是 `git show 94693ef:<path> | sha256sum`，LF）：
  - `experiments/cwa_probe/probe.py`（630 行）：`41c827f74729dc9a71ae91e0d3a2b4e7735d638f1d448bdaec838a758ce64a7b`
  - `tests/test_cwa_probe.py`（1091 行，81 個測試）：`5a93f72fec63a523d59407ba1875f9184265748a891cfcf3f739a35a5b951183`
- 新增：本 worklog `docs/governance/records/worklog/issue-56.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`94693ef`（parent `544b148`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、E2-9 或 SRC-3 的檔，或任何 `.env`、GPX、`data/` 的檔案。
- commit 之後：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 結案前的 binding 自我觀測（第 2 節的方式，commit 之後）：agentId `a54fbc6e0a1ce7cc2`，{(`claude-opus-5-5`, `high`): 86 則}，只有一個元素；沒有派工 subagent。
- 證據（scratchpad，不進 git）：`…/scratchpad/src56/full-pytest.txt`、`…/scratchpad/src56/why_caught.py`、`…/scratchpad/src56/mutation-why.json`；`…` 是本 session 的 scratchpad 目錄 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad`。

## 12. 沒有做的事

- 沒有發出任何網路請求；沒有 API 或 LLM 呼叫；沒有讀真實的 `.env`；沒有設定或印出任何真實的授權碼。
- 沒有修改 `src/moto_copilot/sources/`（含 SRC-1 的 `cwa.py`）、其他程式、既有測試、`DESIGN.md`、`README.md`、FM-6 的任何檔或 `experiments/` 的其他目錄；沒有建立 `experiments/cwa_probe/results/`。
- 沒有實作回應的解析與快照（v2）；沒有執行 W-SRC-PROBE。
- 沒有修改或讀取 GitHub Issue #56；沒有修改 run record。
- 沒有執行 `experiments/` 下既有的腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 確認的讀法列在第 10 節。

## 13. Cycle 2：R1-56-01 的 targeted correction（CL-SRC-9）與 tmp_path 位置的測試修正

### 13.1 依據與範圍

- 派工：Orchestrator，run record 事件 135（HEAD `621a48e`），以及同一 cycle 的追加（dispatcher 在 `cf5fb17` 的 LF worktree 以 repo 內的 `PYTEST_DEBUG_TEMPROOT` 執行時，`tests/test_cwa_probe.py` 有 35 個失敗；run record `f33ca55`）。
- 契約：SPEC-SRC §11 CL-SRC-7～CL-SRC-10（DA，commit `9dc4b77`）；`derivation-spec-src.md` 現在的 SHA-256 `a037d13a489041ea428af83e7db99af600ab2e3219eebd9ec801b855edde9848`（`git show a45108e:<path>`，LF）。已讀全文。
- Finding：`docs/governance/records/audit/issue-56-c1-r1.md`（agy R1，BLOCKING；SHA-256 `7982291d275b53b70b2763ae6013602ad5ad0ed9254dd188a0fa1b7b7039f4d0`）的 **R1-56-01**（High，blocking）：找不到假設的鍵名時 `_locations` 回傳 `{"count": 0, "first": []}`、`_elements` 回傳 `[]`、元素內沒有 `StartTime`／`EndTime` 時 `periods` 是 `[]`，與「找到了、但是 0」無法區分；測試反而斷言 `count == 0`；Reviewer 的突變 M6 存活。已讀該節全文。本 Executor 沒有寫、改或篩選 audit record。
- 範圍：只有 `experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py` 與本 worklog。

### 13.2 修正

`probe.py`（`git diff --numstat`：17 行新增、3 行刪除）：

- `_locations`：回應中沒有任何物件有 `LocationName`／`CountyName` 鍵時回傳 `None`（JSON `null`）。
- `_elements`：沒有任何物件有 `ElementName` 鍵時回傳 `None`；元素中沒有任何同時有 `StartTime` 與 `EndTime` 的項目時，該元素的 `periods` 是 `None`（`earliest_start`、`latest_end` 原本就是 `None`）。
- `_sun` 不變（原本就回傳 `None`）。摘要的欄位集合不變（AC(5)、CL-SRC-10）：`locations`、`elements`、`sun` 的鍵一律存在，值在找不到時是 `null`。
- 模組說明加一段：`key_tree` 是權威的輸出（CL-SRC-9），依假設鍵名擷取的欄位找不到時是 `null`，不是 0 或空清單。
- 其他行為沒有改變（檢查、停止、掃描、寫出、陳述都相同）。

`tests/test_cwa_probe.py`（85 行新增、7 行刪除）：

- 新增 `check_cl_src_9_assumed_key_names_not_found_are_null`（`test_ac[ac5 cl-src-9 not found is null]`）：只有 `StationName`、`MetricName` 的合成回應（R1 第 2.1 節的形狀加上 `StationId`、`ObsTime`、`Value`）：直接呼叫 `summarize_reply`，以及經完整執行，`locations`、`elements`、`sun` 都是 `null`；鍵的集合仍恰為 AC(5) 的集合；`key_tree` 完整列出 `Stations` 的鍵與型別；摘要中沒有 `"count": 0`、`"elements": []`、`"periods": []`。
- 新增 `check_cl_src_9_found_keys_give_their_counts`（`test_ac[ac5 cl-src-9 found keys counted]`）：鍵名找到時是計數的值；**找到而值為 0 的情形是 `0`**（`startTime` 等於 `endTime` 的時段 → `{"seconds": 0, "count": 1}`）；找到了元素但其中沒有時段時，該元素列出而 `periods` 是 `null`。
- 更新 `check_at_most_five_locations_are_named`（0 個地點 → `locations is None`）、`check_the_summary_values`（只有 `DataTime` 的元素 `periods is None`；日出日沒回應的 `elements is None`）、`check_long_or_odd_texts_are_not_kept`（沒有時段的元素 `periods is None`）、`check_the_summary_has_exactly_the_fields`（逐項核對時容許 `null`）。
- 新增 4 個突變（共 43 個）：找不到地點時寫成 `{"count": 0, "first": []}`（＝Reviewer 的 M6）；找不到元素時寫成 `[]`；找不到時段時寫成 `[]`；拿掉找不到地點的分支。
- **tmp_path 的位置**（追加）：原因是探測正確地拒絕位於 `REPO_ROOT`（本檔所在的真實 repo）之內的 `--raw-dir`，而測試以 `tmp_path` 作 `--raw-dir`，所以 `tmp_path` 在 repo 內時被拒絕。只改測試、不改探測的拒絕：`World` 另建 `tmp_path/real-repo/src`，每一次執行期間把探測模組的 `REPO_ROOT` 換成它（與既有的讀檔防護在同一個 context 中，結束後還原）；原本「真實 repo 的 `src/`」的案例改用這個替身（因為它是空目錄，拿掉 `REPO_ROOT` 檢查的突變現在會被接受而被抓到，比原本更直接）。另新增 `check_the_true_repository_is_refused_as_raw_dir`（`test_ac[ac4 the true repository as raw dir]`）：不換 `REPO_ROOT`，斷言 `REPO_ROOT` 等於測試檔所在的 repo 根目錄，且以真實 repo 的 `src/` 作 `--raw-dir` 時以「inside the repository」拒絕、送出 0 次、環境沒有被問——不論 `tmp_path` 在哪裡都成立。

### 13.3 Self-verification

- `tests/test_cwa_probe.py`：**`88 passed`**（39 個 AC 檢查、43 個突變與其他）：
  - 預設的 temp root：`88 passed in 6.41s`，exit 0（`…/scratchpad/src56/probe-default-temp.txt`，SHA-256 `386ac86185550a40403bc0982560156111ff8f48075cc96ec429ee582095ef78`）。
  - `--basetemp=.venv/tmp/basetemp-check`（repo 之內、被 git 忽略；`git check-ignore`：`.gitignore:18:.venv/`）：`88 passed in 5.07s`，exit 0（`…/scratchpad/src56/probe-basetemp-in-repo.txt`，SHA-256 `52b509344ee14c0bb1265a2838078866bc009894c7b388416da072565175cfed`）。第一次嘗試因上層的 `.venv/tmp` 不存在，pytest 無法建立 basetemp（`3 passed, 85 errors`，`FileNotFoundError`，不是測試的失敗）；建立 `.venv/tmp` 之後重跑如上。之後 `.venv/tmp/basetemp-check` 與 `.venv/tmp` 都已刪除，`git status` 沒有新增項目。
- 突變被抓到的原因（`…/scratchpad/src56/mutation-why-c2.json`，SHA-256 `ea34997489822c9be4b45b571ce3d1a1984964da5e4c9d356092faeee7620368`）：43 個全部；4 個 CL-SRC-9 的突變分別由 `direct["locations"] is None …`、`entry["elements"] == [...]`（`periods` 是 `null`）、`entry["locations"] is None` 的斷言抓到；「only the given root checked」由替身 repo 的案例抓到（`code == 2` 不成立）。
- FM-6：本修正只改 `experiments/cwa_probe/` 與 `tests/`，不在 FM-6 的範圍內（第 8.2 節的結果不變）。私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0（第 13.5 節）。沒有網路、沒有讀 `.env` 或 `data/`。
- 完整 pytest：第 13.5 節。中間的一次完整執行（04:45:44～04:53:25，`13252 passed`）是在 tmp_path 的修正之前，已被第 13.5 節的執行取代。

### 13.4 Concerns 的處置

| # | 處置 | 依據 |
| --- | --- | --- |
| C-1 | **在契約內**：`success` 不是 `"true"` 的回應仍寫出原始檔 | CL-SRC-7 |
| C-2 | **在契約內**：任何停止都不重送；之後只有 (a) 修正程式後離線重新產生摘要，或 (b) 經 acceptor 確認的新請求；Agents 不得自行重跑 W-SRC-PROBE | CL-SRC-8 |
| C-6 | **鍵名未驗證可以接受**；找不到時必須是缺少或 `null`，不是 0：R1-56-01 指出原實作不符，**本 cycle 已修正**（第 13.2 節）；v2 以 `key_tree` 與原始回應為準 | CL-SRC-9；R1-56-01 |
| C-7 | **讀法正確** | CL-SRC-10 |
| C-3、C-4、C-5、C-9 | R1 判為 within contract | R1 第 3 節 |
| C-8、C-10 | 不變（資訊） | — |
| C-11（新） | **「找到了、但數目是 0」對 `locations.count` 不會發生**：依 D-56-12，一個地點就是一個有地點名稱鍵的物件，所以鍵名找到時 `count` 至少是 1；同理，時段的項目由 `StartTime`／`EndTime` 定義。因此「找到而值為 0」的測試以時段長度 0 秒（`seconds: 0`）表示，`locations` 在鍵名找到時的最小值 1 也有測試。沒有改變 D-56-12 的辨認規則 | Reviewer（資訊） |

### 13.5 完整 pytest、commit 與 binding

- **完整 pytest**（主 checkout、既有的 `.venv`，`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`）：2026-11-28 04:54:31 開始、05:02:16 結束（+08:00），當時 HEAD `a45108e`（之後的 `100bafd`、`fa30069` 只改 run record），工作目錄中本 Ticket 的兩個檔與 commit `e3be46e` 逐位元組相同（SHA-256 在執行前與 commit 中相同），其他只有本 worklog 與未追蹤的 zip：**`13253 passed in 463.60s (0:07:43)`**，exit 0；`failed`、`error`、`skipped`、`xfail` 的計數 0。輸出檔 `…/scratchpad/src56/full-pytest-c2b.txt`（SHA-256 `3369f1162edb08bdd7eb631f5a81823ad01a6d1358926b27ef0df9b2445b41af`）。以前景指令啟動，180 秒後 harness 轉為背景，等待其結束後才 commit（C-10）。
- **Commit**（本機，不 push）：修正 `e3be46e`（parent `fa30069`，`git commit --only -- experiments/cwa_probe/probe.py tests/test_cwa_probe.py`）；本 worklog 的更新是之後的 record-only commit（hash 由 return 記錄）。沒有 stage zip 或其他檔。
- 檔的 SHA-256（`git show e3be46e:<path> | sha256sum`，LF）：`experiments/cwa_probe/probe.py` `bc90235295f8ff9c7d64e46f6f8bb2897407fc6413c3177d9ac73e38107a4e10`（之前 `41c827f7…4a7b`）；`tests/test_cwa_probe.py` `80799c26e96f4b02d5736fdfe78d58cf442479a13a87487494ea81ab939ea89f`（之前 `5a93f72f…1183`）。
- `git show --name-only e3be46e`：只有上述兩個檔。commit 之後 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0。
- Binding：同一 agent（`a54fbc6e0a1ce7cc2`）續接；自我觀測（commit 之後）{(`claude-opus-5-5`, `high`): 127 則}，只有一個元素；沒有派工 subagent；沒有網路，沒有讀 `.env` 或 `data/`。

## 14. 結案（P8）

依 Orchestrator 的 P8 要求（R2 PASS 之後；record-only，HEAD `dbece42`）。本節只記錄已發生的結果，不改變第 1～13 節。

### 14.1 Audit 的結果

| Round | Reviewer | 紀錄 | Verdict | Findings |
| --- | --- | --- | --- | --- |
| R1，cycle 1（Ticket independent audit；不是 SIA） | `primary_reviewer`：agy，`gemini-4-neon-medium` | `docs/governance/records/audit/issue-56-c1-r1.md`，commit `621a48e`，SHA-256 `7982291d275b53b70b2763ae6013602ad5ad0ed9254dd188a0fa1b7b7039f4d0` | **BLOCKING** | **R1-56-01**（High，blocking：找不到假設鍵名時寫成 `0`／`[]`，違反 CL-SRC-9）；non-blocking 0、routing signals 0；H-1 通過，H-3 待 R1-56-01 修正後覆核 |
| R2，cycle 2（closure review） | `primary_reviewer`：agy，`gemini-4-neon-medium` | `docs/governance/records/audit/issue-56-c2-r2.md`，commit `dbece42`，SHA-256 `f10bd66cb3428e689366fd2a1014a2dba0e6d0439addfd83df456ea7b9bc4486` | **PASS** | R1-56-01 **CLOSED**；新增 blocking 0、non-blocking 0、routing signals 0；H-1、H-3 無回歸；C-11 判為 within contract |

- 兩次 audit 的 session 層級 binding 證據由派工者依 Bindings 第 3.3 節核對並記入 run record（audit record 記為待派工者核對；本 Executor 沒有核對它）。
- R2 的 NOT VERIFIED（原文的要點）：完整 pytest（Reviewer 只執行 `tests/test_cwa_probe.py`，`88 passed`；完整套件由派工者在 `dbece42` 執行並記入 run record）；agy 的 session binding（派工者）；在 worktree 內以 repo 內的 `--basetemp` 執行（agy sandbox 的限制，Reviewer 改在逐字複本中以 repo 內 basetemp 完成，`88 passed`）；氣象署的真實回應（W-SRC-PROBE）；Issue #56 的遠端內文（Orchestrator）。
- 本 Executor 沒有寫、改或篩選 audit record；上表依其原文轉記。

### 14.2 最終的受審 subject

**`e3be46e`**＝實作 commit `94693ef`（新增 `experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`）＋ cycle 2 的修正 `e3be46e`（同兩個檔，R1-56-01 與 tmp_path 位置）。之後的 `aded49a`、`e019fac` 與本節的 commit 只改本 worklog（record-only，Bindings 第 7 節）；`git diff --quiet e3be46e dbece42 -- experiments/cwa_probe tests/test_cwa_probe.py` 成立（`e3be46e` 之後沒有 SRC-2 的程式或測試變更）。

| 檔 | SHA-256（`git show e3be46e:<path> \| sha256sum`，LF） |
| --- | --- |
| `experiments/cwa_probe/probe.py` | `bc90235295f8ff9c7d64e46f6f8bb2897407fc6413c3177d9ac73e38107a4e10` |
| `tests/test_cwa_probe.py` | `80799c26e96f4b02d5736fdfe78d58cf442479a13a87487494ea81ab939ea89f` |

Executor 在 `e3be46e` 的工作目錄狀態上的完整 pytest：`13253 passed`（第 13.5 節）。

### 14.3 Concerns 的最後狀態

| # | 最後狀態 | 依據 |
| --- | --- | --- |
| C-1 | **在契約內**（`success` 不是 `"true"` 的回應仍寫出原始檔） | CL-SRC-7 |
| C-2 | **在契約內**；轉為 tracked item TI-56-2 | CL-SRC-8 |
| C-3 | **在契約內**（`.env` 讀整檔、只用那一行） | R1 第 3 節 |
| C-4 | **在契約內**（拒絕 `ANTHROPIC*` 名稱與含授權碼的請求） | R1 第 3 節 |
| C-5 | **在契約內**（額外的掃描形式；`quote_plus` 沒有獨立突變） | R1 第 3 節 |
| C-6 | **已解決**：鍵名未驗證可以接受；找不到時是 `null`（R1-56-01 於 cycle 2 修正，R2 CLOSED）；轉為 tracked item TI-56-3 | CL-SRC-9；R2 第 3.1 節 |
| C-7 | **在契約內**（AC(5) 的讀法正確） | CL-SRC-10 |
| C-8 | **資訊**：Issue #56 的遠端內文沒有讀回；R1、R2 也記為 NOT VERIFIED，required authority = Orchestrator | R1、R2 第 5、6 節 |
| C-9 | **在契約內**（資訊；縱深防禦抓到的兩個突變） | R1 第 3 節 |
| C-10 | **資訊**：每次完整 pytest 都由 harness 在 180 秒後轉到背景，結果以完成通知與輸出檔取得，等待結束後才 commit | 第 8.4、13.5 節 |
| C-11 | **在契約內**（`locations.count` 在鍵名找到時至少是 1；「找到的 0」以 0 秒時段測試） | R2 第 3.3 節 |

### 14.4 交接的 tracked items（W-SRC-PROBE）

| ID | 內容 | 對象 | 依據 |
| --- | --- | --- | --- |
| TI-56-1 | 第一個真實請求核對氣象署是否接受 `Authorization` header 的授權碼、嚴格 JSON（沒有 BOM 或重複的鍵）與沒有 User-Agent 的請求。被拒絕時（`unauthorized`、`not_json`、`http_error`、`success_not_true` 等）探測停止，摘要的 `stopped.note` 與標準錯誤寫明 route 至 DA；**不得把授權碼改放在 URL**，SRC-1 不放寬 | W-SRC-PROBE；Design Authority | CL-SRC-3、DD-SRC-4（另見 TI-55-2） |
| TI-56-2 | **任何停止之後都不重送**（含 `summary_error`）：已送出的請求不重送，之後的請求不送出，已寫出的原始回應留在 `--raw-dir`，route 至 DA。之後只有 (a) DA 認定是摘要程式的錯誤時，以新的 work item 修正並經 audit，再以離線方式（只讀已保存的原始回應，不連網、不讀授權碼）重新產生摘要；或 (b) 需要新的請求時先經 acceptor 確認（超出 D-13）。Agents 不得自行重跑 W-SRC-PROBE | W-SRC-PROBE；Design Authority；acceptor | CL-SRC-8、D-13 |
| TI-56-3 | **`key_tree` 是權威的輸出**：`locations`、`elements`、`sun` 是依未驗證的假設鍵名擷取的方便欄位，找不到時是 `null`（不是 0）；v2 的格式（SRC-4～SRC-6）以 `key_tree` 與原始回應為準，不以這些欄位為準 | W-SRC-PROBE 的結果解讀；v2 的 derivation | CL-SRC-9 |

另：W-SRC-PROBE 依 SPEC-SRC §5.4 與 D-13、D-14 執行（`--key-env-name CWA_API_KEY`、南投縣、最多 6 個請求、每個一次、網路只到 `opendata.cwa.gov.tw`），本身另需 independent audit；CL-SRC-4 的回顯掃描在真實執行中進行（TI-55-3 已由本 Ticket 實作）。

### 14.5 仍然 NOT RUN 或待決的事（不屬本 Ticket）

- 對氣象署的任何真實請求：NOT RUN（W-SRC-PROBE）。
- 回應的解析與快照（SRC-4～SRC-6）：v2 尚未 derive。
- Ticket 的 completion：由 Orchestrator 判定（含 `dbece42` 的完整套件與 agy 的 binding 核對）。

### 14.6 Binding 與紀錄

- 同一 agent（`a54fbc6e0a1ce7cc2`）續接，只修改本 worklog；自我觀測（寫本節時）{(`claude-opus-5-5`, `high`): 132 則}，只有一個元素；沒有派工 subagent，沒有網路，沒有讀 `.env` 或 `data/`。
- 本節的 commit 以 `git commit --only -- docs/governance/records/worklog/issue-56.md`；hash 由 return 記錄。
