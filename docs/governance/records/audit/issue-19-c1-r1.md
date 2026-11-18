# Issue #19 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md` §4、§5、§6.0、§6.3、§13）及下列 DA records → Issue #19（E1-3） |
| Subject BASE | `255c79f47eddee1e2f2def07471eb63484982a1d` |
| Subject HEAD | `1b2c6ec7e14a5893b1d28d1448f55bc16436961f`，本專用 worktree 的 detached HEAD |
| Audit kind | **Ticket independent audit, R1, cycle 1；not a Spec Integration Audit** |
| Role | `primary_reviewer`，Codex；依 Bindings m3 O-6 派工 |
| 日期 | 2026-11-19 |
| 適用風險 | H-2、H-3，依 `decision-20261117-high-risk-categories.md` §5 |

## 1. Assurance、獨立性與 binding

本次從 fresh Codex thread 接受 bounded pack，沒有 Executor 的對話、推理或既定 verdict。Worklog 的結論均當作待驗證主張；本 record 的判斷來自自行閱讀原始碼、契約、Git 歷史、執行測試及額外探測。

| Independence property | 本次滿足方式與證據 |
| --- | --- |
| Independent context | Fresh thread；沒有 resume、沒有繼承 Executor context，也沒有派任何 subagent。入口是本次 operator／dispatcher 提供的 pack。 |
| Verifiable binding | 依 Bindings §3.3 的 Codex 機制，由 dispatcher 核對本 thread 的全部 `turn_context`、存取紀錄與自寫 record，並記入 `run-20261118-oc1-run3.md` §6 的**本次 #19 R1 dispatch 事件**。本 subject 的該節目前只到事件 34（第 116 行，Executor 的 CL-E1-14 修改），尚無本次 R1 的事件或 rollout 核對結果，故最終 binding 核對記為 **NV-1**；不把事件 34 誤稱為 R1 dispatch，也不虛構其後事件編號。 |
| Autonomous access | 在本 worktree 自行讀取契約、實作、tests、原始 evidence 與 Git 歷史，並執行 PATH 的 `python`。沒有存取其他 checkout、worktree 外路徑、`data/`、`.env` 或憑證，沒有 network／GitHub 呼叫。 |
| Self-written record | 此檔由本 Reviewer 自行建立；沒有修改 implementation、tests、contract、worklog 或 run record，也沒有 stage／commit。Dispatcher 應依 Bindings §3.3 核對僅新增此檔，原樣轉錄並比對 SHA-256；採用前完成 NV-1。 |

**Model diversity 與 context independence 分開陳述。** Executor 是 `claude-opus-5-5`／`high`：dispatcher 的實際觀測記在 run record §6 事件 30、32、34（第 112、114、116 行），agent `a285159dc8ceae1f5`。本 Reviewer 是 **Codex**；run record §1 的既定 mapping 是 `gpt-6.1-sol`／`high`，但本次 assignment 的實際 model ID、effort 與 sandbox 集合仍須 dispatcher 在本次 R1 事件記錄。本 Reviewer 不跨出 worktree 讀 rollout，也不把預定 mapping 當成已核對的實際 model。**no model diversity claim**，待 NV-1；此限制不取代下列 implementation 判斷。

## 2. Finding

### R1-19-01 — CLI 參數解析錯誤會回顯原始值

- **Severity：High；blocking。** Owner：#19 Executor；處置：targeted correction 後交 R2。
- **依據：** 本次 audit pack 明列 stdout 與 error messages 不含 `trip_id`、座標、日期或 paths；SPEC-E1 的 H-2 適用與高風險 record §5 要求檢查 log／例外；R-19-9 要求拒絕訊息不重複不合格值。OC-1 AB-10、§2.3 的私有資料限制適用。Worklog D-19-11、E-6 的「拒絕訊息只寫規則」主張未涵蓋以下正常 CLI 錯誤路徑。
- **原始碼證據：** `experiments/e1_lite/freeze.py:451` 的 `_parser().parse_args(argv)` 在 `try`（第 454 行）之前。`--research-number` 使用 `type=int`（第 436 行）；`--data-origin`、`--landmarks-basis` 使用預設 `choices`（第 442、446 行）。`argparse` 會自行印出含原始值的訊息並拋 `SystemExit`，不經第 460–465 行的安全錯誤處理。
- **Reviewer 自行重現：** 用 `python -` 在記憶體以 `importlib.util.spec_from_file_location` 載入本次 `freeze.py`，呼叫 `main(argv)`，以 `contextlib.redirect_stdout/redirect_stderr` 捕捉，捕捉 `SystemExit.code`。其餘 required arguments 皆提供合成 placeholder，包含 `--no-landmarks`；不開啟任何 input、不寫任何 output。分別改動以下參數，結果如下：

```text
int exit= 2 stdout_empty= True payload_leaked= True
-: error: argument --research-number: invalid int value: 'T987'
choice exit= 2 stdout_empty= True payload_leaked= True
-: error: argument --data-origin: invalid choice: 'T987' (choose from 'real', 'synthetic')
basis exit= 2 stdout_empty= True payload_leaked= True
-: error: argument --landmarks-basis: invalid choice: '24.123,121.456' (choose from 'public12', 'public12+c1')
```

`T987` 與數字對都是本次捏造的 probe 值，沒有實際私人資料外洩的主張。錯把行程代號、位置或路徑放到參數的值時，stderr 會原樣保存它；這是可重現的 H-2 缺口。**AC(7) 字面上的 stdout 檢查通過；失敗的是跨路徑的 error-message 限制**，不能以 stdout 為空消除此 finding。

**Required fix：** 讓 CLI 的 parsing errors 也只報安全的參數／規則識別，不輸出 offending value、未知 arguments 的原文或含 path 的動態 program name。必須在 parser 印出訊息之前處理；只捕捉已印出訊息的 `SystemExit` 不足。新增針對 type conversion、choices、未知 arguments／多餘位置參數的 regression evidence，使用合成敏感形狀值，斷言 stdout 為空、stderr 無該值／paths、沒有任何檔案寫入；原有成功及拒絕測試維持通過。更新 worklog 的實際 coverage。這是契約內 implementation correction，無須以新設計取代既有訊息限制。

沒有其他 blocking finding；沒有需另列 disposition／owner 的 non-blocking finding。`git diff --check` 的 EOF 空白診斷列在第 4 節，未將它提升為未宣告的 gate。

## 3. 契約與審查範圍

自行核對下列來源，未把本 Ticket 當成 SPEC-E1 或 AB-11／AB-13 的整體驗收：

- `CLAUDE.md`、本次提供的 `AGENTS.md` 指示、`.claude/agents/gov-primary-reviewer.md`、Bindings m3（特別是 §1、§3.3、§5、§7）；生效 package 的 Minimal v2.2 §2.3、§3.8、§4.1–§4.7，impl-default v2 §6–§7，orch-default v2.2 §6–§7。
- OC-1 AB-10、AB-11、AB-13、§4.2；SPEC-E1 §4 的 DD-E1-5、DD-E1-6、FM-1–FM-8，§5 的 12/5 Gate，§6.0 E-1–E-7、§6.3 全部 AC／scope／exclusions／dependencies／high-risk、§13 CL-E1-1–CL-E1-14。
- `decision-20261118-issue17-c171.md`（R-19-1–3）；`decision-20261118-issue18-c181.md`（R-19-4–7）；`decision-20261119-issue18-qda.md`（R-19-8）；`decision-20261119-issue18-qda1-escalated.md`（FG-2–FG-8、R-19-9–11）；`decision-20261119-issue19-qda.md`（R-19-12–16）；`decision-20261119-issue19-c196.md`（R-19-17–19）。前者「檔名屬 HOW」已由 CL-E1-7 取代；兩份 #19 DA 裁決都在本次 R1 之前生效。
- 兩份 `decision-20261119-issue20-qda*.md` 中對 #19 的適用段落：沒有新要求；`margin_basis` 仍取自 pace header。
- `DESIGN.md` §5 的 private/public 列、契約 1–4、research 版本與凍結規則，§6.2；`contracts/freeze_manifest.py` 的公開 helpers、strict parser、格式與核對；`pace/table.py` 的建表／寫檔路徑；`ingest/segments.py` 的 `IngestParams`、`to_public`；E1-AP-v1 宣告；`designate_holdout.py` 的 FM-5 原始碼（**只讀，未執行**）。
- 本次全部 475 行 `freeze.py`、970 行 `test_e1_freeze.py`、worklog 全部及其後加更正；run record 的引用鏈、Issue creation hash、事件 30–34、#17／#18 dependency closure。

`git log` 與 `git diff 255c79f..1b2c6ec` 顯示只有 7 個變更路徑：新增實作與測試各一，另 5 個是 `docs/governance/records/**`。Implementation commits 為 `16a685d`、`06ba008`、`2d6aa2e`；`git diff --quiet 2d6aa2e..1b2c6ec -- experiments/e1_lite/freeze.py tests/test_e1_freeze.py` exit 0，最後的實作確實受到本次 audit coverage。沒有修改 closed E1-2、pace、ingest 或原有 integration tests。

## 4. 本 Reviewer 實際執行的檢查

所有 commands 均在此 worktree，以 PowerShell 執行；讀文字時用 UTF-8。沒有引用外部 checkout 的 interpreter，沒有改動 `PYTEST_DEBUG_TEMPROOT`，沒有直接執行任何 `experiments/` 腳本。

| 檢查／command | 實際結果 |
| --- | --- |
| `git status --short`；`git rev-parse HEAD`；`git rev-parse 255c79f` | 開始為乾淨；HEAD／BASE 如檔首。 |
| `git log --oneline 255c79f..1b2c6ec`、`git diff --stat`、`--name-status`、`--numstat`；上述 bounded diff 及 rework diff | 13 個 commits；7 路徑；tests delta 僅新增 `test_e1_freeze.py`，970 行；沒有既有 tests delta。 |
| `Get-Content -Encoding UTF8 <第 3 節所列來源>`，配合 `Select-Object` 分段；`rg -n` 對同一明確檔案與 `tests/` 搜尋 | 逐段核對契約、來源、順序、AC、worklog evidence。未從 repo root 遞迴搜尋。 |
| `python -c "import sys,os; print(sys.executable); print('PYTEST_DEBUG_TEMPROOT='+str(os.environ.get('PYTEST_DEBUG_TEMPROOT')))"` | interpreter 為本 worktree 內 `.venv/Scripts/python.exe`；TEMPROOT 為本 worktree 內 `.venv/tmp`。只依 PATH 使用 `python`，沒有另行指定 venv interpreter。 |
| `python -m pytest -q` | **exit 0；3362 passed in 102.31s (0:01:42)**。 |
| `python -m pytest -q -rxX` | **exit 0；3362 passed in 102.20s (0:01:42)**；沒有 xfail／xpass／skip 摘要。 |
| `rg -n 'skip\|xfail' tests/` 及 `python -` AST 掃描全部 `tests/**/*.py` 的 `skip`、`skipif`、`xfail` attributes | 文字命中只有一般敘述／測試名稱（例如 `skipped`）；AST `skip_xfail_AST=[]`，沒有 skip／xfail markers。 |
| `git ls-files --cached` 接記憶體內 Python path predicate，只輸出數量 | `.env`、`*.gpx`、`*.fit`、`*.key`、`data/raw/`、`data/private/`、`data/bmw/` 的 tracked forbidden path count **0**；沒有讀取或列出私人目錄。 |
| `git diff --check 255c79f..1b2c6ec` | **exit 2**：`tests/test_e1_freeze.py:970: new blank line at EOF.` 如實記錄，這不是本 Ticket 宣告的 required gate，也未影響測試。 |
| `python -` 記憶體內 CLI refusal probes（第 2 節） | 3 個 parsing refusal 均 exit 2、stdout 空，**全部回顯 payload，FAIL**。 |
| `python -` 呼叫 `_declared_plan_id` 的獨立 boundary probes | **141 checks PASS**：空前綴、全部 128 個 ASCII 前置字元、兩個非 ASCII 前置字元；合法／不合法後綴、數字延伸為 v12、重複 substring、invalid UTF-8。以 CL-E1-12／14 的條件核對，無 I/O。 |
| `python -` 對規則 T 及 FM-5 的獨立手算 oracle | `rule_t_sha256(b'a\r\r\nb') == SHA256(b'a\r\nb')`；`holdout_list_sha256(['T203','T201','T202']) == SHA256(b'T201,T202,T203')`；均 PASS。 |
| `python -` 重算 source／plan 規則 T fingerprints | `freeze.py`：`4ab6bc392267299d3c017d814b6fb5155dc5df3b6614207b02da1476b0cdc40d`；tests：`e80568d15c36d3dc55227aaa310e05390d712dfba39e450aab469eb93542e4fe`；plan：`1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`。與 worklog 最後版本／CL-E1-1 相同。 |
| `git show f61768d:docs/governance/records/decisions/derivation-spec-e1.md`，在記憶體截出 §6.0／§6.3，依 Issue 組合規則接 citation，計算 UTF-8 SHA-256 | 兩段以空行連接、citation 後**沒有檔尾 LF**時為 `e3ba169ee35973f0e869debffc2664d390c6c61e485e3f9e8e69f540f2dbd7a1`，與 pack 及 run record §4 第 58 行相同。初次加入檔尾 LF 的候選為 `2f155545…cd5bb`，不是 exact body；沒有把該候選當成 Issue。未呼叫 GitHub。 |
| `Path('experiments/freeze').exists()` | **False**。未建立該目錄或其中任何產物。 |

全套 pytest 的完整逐行輸出在本次工具執行紀錄；以上保留 commands、完整終端 summary 與 exit codes。125 個新增 freeze cases 都包含在 3362 個 passed 中，既有 `test_integration_b1.py`、`test_integration_r1.py` 也在兩次完整 suite 內通過。

## 5. AC 與 DA requirements 逐項判定

表中測試名稱均指 `tests/test_e1_freeze.py`；PASS 僅指本 Ticket 的合成驗證範圍。

| 契約 | 獨立核對與 evidence | 結論 |
| --- | --- | --- |
| AC(1) 三個檔案與 E1-2 全部核對，固定 min/method | 第 108–121 行 fixture 寫合成 GPX，以 `read_gpx`、`build_rows` 建九趟 pace rows。`test_ac1_synthetic_freeze_writes_three_files_that_pass_every_e1_2_check`、`test_ac1_research_pace_values_equal_the_pace_table_header`、`test_ac1_min_segments_and_method_are_not_parameters`、`test_ac1_freeze_against_the_real_repository_code_and_plan` 通過。實作先用 `build_pace_table`／validator 預檢，第 402 行呼叫 `create_pace_table(kind='research', min_segments=30)`，第 407 行比對寫出表頭／類別，第 421 行用 E1-2 self-check。沒有可調 min/method 參數。 | PASS |
| AC(2) 非 pace、集合不同、holdout 重疊寫入前拒絕 | `test_ac2_*` 各拒絕案例以 `refused()` 比對所有 output bytes 未變、`written is False`。實作第 161–178 行先核對角色、集合，第 180–191 行核對 private/public／pair／版本；皆在第 398 行首次寫入之前。 | PASS |
| AC(3)、SB2-T13 不覆寫 | `test_ac3_*` 包含 research-01／001 同號、既有 derived／manifest、第二次呼叫；既有 bytes 不變。第 214–224 行先拒絕，第 398、402、415 行均 create-only helpers；沒有以覆寫解決 collision。 | PASS |
| AC(4) FM-5／count／無 trip_id | `test_ac4_holdout_list_hash_comes_from_the_trip_manifest_holdout_entries`、空 holdout count 測試、`test_ac4_written_manifest_contains_no_trip_id` 通過。自行閱讀 `designate_holdout.py` 的 sorted + comma join + UTF-8 SHA-256，與 E1-2 相同；額外手算 probe 相同。清單只記 hash/count，掃描包含所有合成 IDs。 | PASS |
| AC(5) 不 import／call GPX reader | `test_ac5_the_script_neither_imports_nor_calls_a_gpx_reader` 的 AST 封閉匯入清單與 `test_ac5_at_run_time_only_the_listed_inputs_are_opened` 的 open spy 通過；自行讀全部 imports／calls，沒有 GPX／XML reader。`ingest.segments` 的 package initialization 載入既有函式定義，不等於本腳本呼叫 reader。 | PASS |
| AC(6)、CL-E1-13 | `test_ac6_*`、合成位置拒絕 tests 通過；第 198–203 行同時檢查 caller repo 與程式所在 repo，manifest 或兩表目錄在 freeze 子樹即在寫入前拒絕；manifest 保留 `synthetic`。用 `real` 的相關 tests 在後續錯誤前拒絕，沒有真正產生 real freeze。 | PASS |
| AC(7) stdout | `test_ac7_standard_output_is_trip_counts_and_sha256_only` 斷言恰五行 counts／hashes；`test_ac7_a_refusal_prints_nothing_on_standard_output_and_no_value` 及 R-19-11／12／13 CLI tests 通過。 | stdout PASS；整體錯誤訊息限制 **FAIL，R1-19-01** |
| R-19-1、R-19-2、R-19-3(a–c) | `test_r19_1_table_hashes_are_rule_b_of_the_written_files`、`test_r19_2_the_research_table_is_written_by_create_pace_table`、`test_r19_3a_*`／`3b_*`／`3c_*` 通過。計畫以 T；兩表寫出後讀回以 B；landmarks 以 B；manifest 自身以 T。新增 derived／manifest UTF-8 LF-only，pace 既有 writer 在 Windows 的 CRLF 明確保留並按 B 雜湊。CRLF manifest 副本 self-check 通過，原輸出不改寫。 | PASS |
| R-19-4、R-19-5、R-19-6（修訂後）、R-19-7 | `test_r19_4_public_table_is_one_key_of_to_public_rows`、`test_r19_5_r19_7_private_table_of_another_shape_writes_nothing` 及 AC(1) 通過。公開表恰 `{'derived_segments': rows}`，列恰 `to_public`，沒有 start_time，n_rows 等於列數；兩表同一 out_dir；input 多鍵／缺鍵／非 object list／duplicate keys 寫入前拒絕。 | PASS |
| R-19-8、CL-E1-6 | `test_r19_8_*` 通過；private table 與 trip manifest 都經 E1-2 的 `parse_strict_json`，NaN、Infinity、1e999、-1e999、duplicate keys 寫入前拒絕，訊息不回顯原 JSON。 | PASS |
| R-19-9、FG-2–FG-8、R-19-10 | `test_r19_9_every_manifest_value_comes_from_its_source` 與 `test_r19_9_*`、真實 tracked code／plan 的 AC(1) test 通過。兩個檔名由 E1-2 helpers 得到；header 各值由 pace；derived ingest_version 與列唯一值／IngestParams 常數相等；plan path 由 FG-7；code.files 由 fingerprint；landmarks 名稱固定且只讀 bytes、不解析內容。`freeze.py` 符合 FG-8。第 386 行預檢 E1-2 的整份 manifest 格式，未把 caller 目錄／來源檔名填入清單。 | 取值來源 PASS；通用錯誤訊息缺口見 R1-19-01 |
| R-19-11(a–c) | `test_r19_11b_a_landmark_file_with_another_name_writes_nothing`、`test_r19_11b_a_plan_outside_the_fg7_path_writes_nothing`、`test_r19_11b_rows_with_another_ingest_version_write_nothing` 與兩版本案例通過；API 與 CLI 的這些 runtime refusals 都無輸出／原值。AC(4) 掃描保留。 | 指定案例 PASS |
| R-19-12、R-19-13、CL-E1-11 | `test_r19_12_*`、`test_r19_13_*` 通過。第 391 行逐字元比對 `<manifest_id>.json`，第 393 行與**同一個** created_at 的 +08:00 日期比對；clock 僅讀一次；UTC 跨日依 +08:00；所有位置／兩種 origin 都適用。 | PASS |
| R-19-14、R-19-15、CL-E1-12 | `test_r19_14_*`、欄位來源 test、相關 CLI tests 通過。FG-7 檢查之後第 258 行只讀一次，宣告與 hash 用同一 bytes；strict UTF-8，恰一次 substring，一個 ASCII 空白、合法 vN 與後綴邊界；caller plan_id 不同即拒絕。來源 code 與測試均重讀核對，另有 141 個獨立 grammar probes。 | 行為與指定測試 PASS；突變執行原始 evidence 見 NV-3 |
| R-19-16 | Worklog §10.3／§10.5–10.10 追加更正 D-19-8、C-19-1／2／3、執行方式、E-1／E-2／E-5；模組說明不宣稱確認角色或確認真實 holdout hash。 | 紀錄要求 PASS；D-19-11 的 error coverage 主張須隨 finding 修正 |
| R-19-17、R-19-18、CL-E1-14 | 第 239–245 行先 count，再檢查前一字元，兩次出現仍拒絕；`test_r19_17_*` 六個 sole occurrence refusals 與 `test_r19_18_*` 六個合法邊界通過，舊 two-occurrence case 保留；真實 plan 仍被接受。獨立前置字元 probes 覆蓋全部 ASCII 與非 ASCII。 | 行為與指定測試 PASS；突變 execution 見 NV-3 |
| R-19-19 | Worklog §11.2–11.7 追加更正 D-19-15、C-19-6，列 E-2、E-1 與突變；檔首／docstring 明寫 preceding-character rule。實作／tests 規則 T hashes 與 §11.3 相同。 | PASS |

**寫入時點與 fail-closed 的範圍。** 第 339–394 行先完成語義檢查、建表與 contract 3 驗證、manifest draft 驗證，才從第 398 行依 DD-E1-5 寫 derived → research → manifest。`refused()` 的 input／identity／existing-output cases 證明拒絕時沒有建立或更改任何 output。Self-check 使用 E1-2 的 manifest hash／FM-8／landmarks 函式，失敗拋明確例外，不回傳 `FreezeResult`、不回退。`test_a_written_pace_table_that_differs_from_the_checked_one_is_reported`、`test_self_check_failure_is_reported_as_after_writing` 亦通過。

實作不是三檔 filesystem transaction：第一筆寫入後的 I/O／self-check 失敗會留下新檔並報 `written=True`，不刪改凍結檔（worklog D-19-12）；不將這些殘留檔誤記為成功 freeze。本次沒有在所有 I/O／並行競爭情形下證明「磁碟完全無殘留」；上面的 no-partial-files 判定限於契約所列、寫入前可判定的不合格輸入，不擴張成未測的交易性保證。

## 6. E-1–E-7、H-2／H-3 與 concerns

| Evidence requirement | 核對結果 |
| --- | --- |
| E-1 | Worklog §6、§10.6、§11.5 有各 subject 全套 pytest 的完整輸出；本 Reviewer 對最終 subject 兩次重跑，均 3362 passed；無 skip／xfail。 |
| E-2 | Worklog 的 AC(1–7)、R-19-1–11、§10.5、§11.4 對照表與實際 test names／assertions 一致；未把這些案例當成 parsing error 的完整 coverage，新增反例見 R1-19-01。 |
| E-3 | 合成 fixture 的 `_track`／`_gpx_text`、module fixture、Setup 原始碼可追溯：0° 附近的公式軌跡、2000 年 placeholder 時間、T1xx／T2xx／T301 捏造代號。沒有公開地標座標，也沒有嘗試逼近真實保留清單 hash。新 diff 的座標／時間都來自此生成器。 |
| E-4 | freeze test 的 autouse `no_network` fixture 把 `socket.socket`／`create_connection` 換成失敗替身；production imports 沒有 routing／network client。測試及 probes 沒有 network requests。 |
| E-5 | 相對 BASE 沒有改任何既有 test file；本票 rework 對新 tests 的調整理由逐項列在 §10.8，原拒絕／bytes 不變 assertions 保留。B1／R1 integration suites 兩次全通過。 |
| E-6 | Worklog 有 H-2／H-3 self-verification、36／46／52 個 mutation 的結果與兩個等價 survivors 的說明。獨立核對 source 後，CL-E1-14 前後所述等價理由成立；沒有為了重跑突變修改受審檔。原始 mutation execution 尚屬 NV-3。H-2 的 error coverage 發現實際缺口。 |
| E-7 | 新程式／tests 沒有 P90／percentile／coverage／比 Google 更準／啟發式已驗證的宣稱；worklog 明確把 synthetic numbers 與真實 E1 Lite 分開，正式凍結維持 BLOCKED。沒有將 technical check／Spike 當作 E1 結果。 |

**H-2 最低核對：** tracked forbidden paths 數量 0；diff、fixtures、records 的新數字／時間／軌跡由合成來源可追溯。Manifest 封閉語法及來源測試都有；清單不含 trip IDs，公開版衍生表移除 start_time。兩張表本身仍有 trip_id，不能因名為 public 就宣稱可以自動發布；是否進版控屬 A-6／G-11，程式沒有 Git 操作。輸出只到 caller 指定的既有目錄，合成 freeze 目錄拒絕與僅三個 output 的 tests 通過。無送第三方的程式路徑，符合本票的 NFR2 適用範圍。隱私裁切由上游 `build_rows` 處理；既有 `tests/test_ingest.py:41` 的兩端裁切測試包含於通過的 suite，本票沒有新增錨點代換或路線座標處理，該部分不適用，不虛列已驗證新的 mapping。Parsing errors 的訊息仍不符合限制，見 R1-19-01。

**H-3 最低核對：** 角色／集合／holdout 隔離、不覆寫、hash 規則、identity 與 frozen-value provenance 都有 source 及合成 evidence；本腳本沒有讀取 holdout GPX 的路徑。宣稱只限執行過的合成驗證；正式 E1 Lite NOT RUN、G-4／G-8–G-11 BLOCKED，沒有以舊實驗數字冒充。E1-AP-v1 的 AP-7 文字依 CL-E1-9／10 解讀，#19 不另行改版，也不由 frozen coefficient 推論統計保證。

| Executor concern | 本次獨立處置 |
| --- | --- |
| C-19-2 | 依 CL-E1-13，整組合成輸出不得進 freeze 子樹，已確認的設計；現行 code／tests 符合，不是多加未授權需求。 |
| C-19-3 | 依 `decision-20261119-issue19-qda.md` §4.2，只讀角色／代號；不查 provisional status 正確。真實角色確認與 holdout hash 證明屬 G-4，留給 acceptor，NV-2。 |
| C-19-4 | 真實資料執行 NOT VERIFIED／正式凍結 BLOCKED；不阻擋本 Ticket 合成實作驗收，但不能因此標 AB-11 完成。 |
| C-19-5 | 長期 How to Run 的 `PYTHONPATH=src` 文件工作屬 G-DOC，owner 為該 work item Executor／Orchestrator；本票排除，維持 tracked follow-up，不延長 cycle。本 Reviewer 未執行該真實凍結 command。 |

C-19-1、C-19-6 已由 R1 前的兩份 DA records 裁決，現行 code 符合 CL-E1-11–14；本次沒有新 design ambiguity 需要自行裁定。

## 7. NOT VERIFIED 與後續 authority

| ID | 未驗證項目／原因 | Required authority／後續 |
| --- | --- | --- |
| NV-1 | 本次 R1 全部 rollout 的 model／effort／sandbox／fresh dispatch／access 核對、record 原樣轉錄 SHA-256 與只新增本檔的 dispatcher 檢查。固定 subject 的 run record 只到事件 34，當次 R1 事件尚未記入；Reviewer 禁止到 worktree 外取得 rollout。 | **dispatcher／Orchestrator**，依 Bindings §3.3 在本次 #19 R1 dispatch 事件記錄並引用本 record；不符即不得採為有效 audit。這不是 implementation 缺陷，也不是擅自宣告 binding 已通過。 |
| NV-2 | 真實 pace／holdout 角色確認、真實保留清單 hash、真實資料的 provenance、參數與清單數值可公開的授權、真實 freeze 三檔及 G-4／G-8–G-11。需要私人 GPX／對照表，未授權且本票排除；沒有嘗試取得。 | **acceptor**（RB-7、OC-1 §4.2）；正式凍結維持 BLOCKED，正式 E1 Lite NOT RUN。 |
| NV-3 | Executor mutation runner 與逐次原始 execution logs 在 worktree 外 scratchpad，未追蹤於本 subject。本次核對 worklog 的 mutation 記載、survivor 理由與相關測試，但沒有自行重跑或宣稱見過原始 execution。 | **Executor／Orchestrator** 若需進一步採信該歷史執行證據，提供符合 boundary 的原始引用；不授權 Reviewer 出界，也不以此代替本次兩次全套 pytest／141 probes。 |

後續應由 Orchestrator 派 Executor 針對 **R1-19-01** 修正，再派 R2 closure review。本 record 不作 Ticket closure、Spec phase acceptance、Spec Integration Audit 或真實凍結的接受。

寫完後以 `git status --short` 核對只有 `?? docs/governance/records/audit/issue-19-c1-r1.md`；`git diff --exit-code` 為 0，沒有 tracked file 變更。以 `Get-Content -Tail 3` 與 Python 核對最後一行為所列 verdict，`experiments/freeze/` 仍不存在；以 `Get-FileHash -Algorithm SHA256` 確認 record 可供 dispatcher 原樣比對（採用時應對最終 bytes 重算）。

Verdict: BLOCKING
