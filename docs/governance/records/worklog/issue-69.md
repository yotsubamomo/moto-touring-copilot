# Worklog — Issue #69（SRC-8）：參數名稱的修正與鄉鎮層級的預報資料集（`sources/cwa.py`、`experiments/cwa_probe/probe.py`、`sources/forecast.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | SRC-8（GitHub Issue #69），SPEC-SRC v2 的 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-src.md` 第 13 節 CL-SRC-17～CL-SRC-19 與 SRC-8 表；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 183 是本次派工；Bindings m9 的並行度 2，與 SRC-6（#63）在同一 checkout 並行。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-1**（判定 3.1 第 2 項：請求 URL 的決定方式；授權碼的位置不變）、**H-4**（判定 3.4：`A-B0062-001` 的時間區間在送出之前拒絕；`level` 的對照決定快照能否用於規則 3）；依 SRC-8 表的標示。FM-6 不觸及 |
| 狀態 | cycle 1：實作完成（`8fba294`），self-verification 完成：**DONE_WITH_CONCERNS**（第 10 節；C-1 交 DA）。Independent audit（R1）尚未進行 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `03e645a`；開始工作時 HEAD 已是 `7973fa3`（其間 `b31f25b`、`8a06498`、`7973fa3` 是 Orchestrator 與 DA 的 record-only commit）。`git status --short`：SRC-6 的未追蹤檔（`src/moto_copilot/sources/stations.py`、`tests/test_sources_stations.py`，工作期間另出現 `docs/governance/records/worklog/issue-63.md`）與未追蹤的 `docs/review/ui-delta-review-20261120.zip`，都不 stage、不修改 |
| 受審 subject | 實作 commit **`8fba294`**（第 11 節）；本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-SRC v2 → Issue #69。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show 7973fa3:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-SRC v2，`docs/governance/records/decisions/derivation-spec-src.md`（CL-SRC-17～19 與 SRC-8 表在 `dd04cba` 追加；之後沒有變更） | `c527fdd50a93f5a04b726c89c1b2c5c7387eb2b391fa7b634cbbf6047eba1c96` |
| 證據 | W-SRC-APIDOC worklog，`docs/governance/records/worklog/20261128-src-apidoc.md`（`2d02c17`）第 3.3 節 | `f94814a0d34edd7950788fbd243c6c5d428640657da078dac7c48affa4a214f7` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.1、3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #69：SPEC-SRC §5.0＋SRC-8 表＋引用行 | Body UTF-8 SHA-256 `150329624da83bb9507069dbd0d400ed780ebfa3ca161ec7943beb0726516af7`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止 GitHub 與網路），以 SPEC-SRC §5.0 與 `dd04cba` 中 SRC-8 表的原文工作 |

適用的契約內容：§5.0 的禁令、不得修改的位置與共通的充分證據要求；SRC-8 表（範圍 (1)～(4)、檔、AC(1)～(6)、依賴無、H-1 判定 3.1 第 2 項、H-4 判定 3.4）；CL-SRC-17（名稱是 `LocationName`、`ElementName`；§4.2 的小寫是規格的錯誤；已存的探測摘要不改）、CL-SRC-18（暮光終以 `Date` 取得；`A-B0062-001` 拒絕 `time_from`／`time_to`；預報資料集的時間語法不變）、CL-SRC-19 (2)（`DATASETS` 加入 44 個 `township` 代號；`F-D0047-093` 不使用；說明改為引用本條）與 (3)（W-SRC-PROBE-2 的三個請求）；§11、§12、§13 的 CL-SRC-1～CL-SRC-16（特別是 CL-SRC-13 對既有測試的原則、CL-SRC-14 (4) 呼叫者傳入恰為 `str` 的值、CL-SRC-15 合成資料寫在測試檔內）。

**派工的追加限制**：只改 SRC-8 表列出的 6 個檔與本 worklog；兩個 `prompts.py`、FM-6、`experiments/e2/` 不變；不連網、不讀 `.env`；SRC-6 的 `sources/stations.py`、`tests/test_sources_stations.py` 不碰；只以明確路徑 `git commit --only -- <paths>`；`.git/index.lock` 存在時等待、不刪；H-1、H-4 的突變證據只寫到 scratchpad 或 `tmp_path`；`tmp_path` 在 repo 之內或之外都必須通過；私有資料閘門只用 `git ls-files` 計數；commit 前跑完整 pytest；實作與 worklog 分開 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不執行 `experiments/` 下既有的腳本；不 `cd` 進 `docs/` 的子資料夾。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `afb061e49423ed228`（`agent-afb061e49423ed228.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`，description「Executor: SRC-8 (#69)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 157 則}（實作 commit 之後），只有一個元素。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改**（SRC-8 表列出的檔）：

- `src/moto_copilot/sources/cwa.py`（365 → 379 行）：查詢的名稱 `LocationName`、`ElementName`；`QUERY_NAMES`；新常數 `SUN_DATASET_ID`；`_request_url` 對 `A-B0062-001` 的時間區間拒絕；模組說明。
- `experiments/cwa_probe/probe.py`（691 → 696 行）：`REQUEST_PARTS`、`_LIST_PARTS` 的前兩個名稱；`check_requests` 取值的名稱；摘要 `request` 的鍵；`--help` 與說明。
- `src/moto_copilot/sources/forecast.py`（620 → 672 行）：`DATASETS` 加入 44 個代號；表上方的註解與模組說明改為引用 CL-SRC-19 (2)。解析、合併、查詢與快照的程式**沒有改**。
- `tests/test_sources_cwa.py`（1184 → 1356 行；343 → **395 個測試**）、`tests/test_cwa_probe.py`（1323 → 1479 行；101 → **112 個測試**）、`tests/test_sources_forecast.py`（924 → 1063 行；210 → **272 個測試**）。

**沒有修改**：`src/moto_copilot/sources/__init__.py`、`fuel.py`、`dusk.py`、SRC-6 的檔（`stations.py`、`tests/test_sources_stations.py`）、兩個 `prompts.py`、`planner/`、`validator/`、`routes/`、`routing/`、`app/`、FM-6 的 16 個檔、`experiments/e1_lite/`、`freeze/`、`e2/`、`experiments/cwa_probe/results/`（CL-SRC-17 (3)：已存的摘要不改）、`tests/fixtures/`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除**：任何真實請求（W-SRC-PROBE-2）；氣象署是否接受 `LocationName`、`ElementName` 的篩選（W-SRC-PROBE-2 的離線核對 CL-SRC-19 (4)，NOT VERIFIED）；南投縣以外的鄉鎮資料集的回應結構（CL-SRC-19 (2) 的假設）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首、第 2.5、2.6、3.4～3.6、5、7 節；治理 §3.7、§3.8；Implementation Profile §3～§5、§9；SPEC-SRC 的 §4、§5.0～§5.2、§11、§12、§13（含 `dd04cba` 的 CL-SRC-17～19 與 SRC-8 表）；`decision-20261117-high-risk-categories.md` 第 3.1、3.4、4、5 節；W-SRC-APIDOC worklog（全文，取第 3.3 節的表）；worklog `issue-60.md`（格式與突變的做法）；run record 事件 182～185 的列；原始碼與測試（唯讀，除了本 Ticket 的檔）：`cwa.py`、`probe.py`、`forecast.py` 與三個測試檔、`tests/conftest.py`、`pyproject.toml`、`contracts/freeze_manifest.py` 的 FM-6 函式。
2. 改 `cwa.py`、`probe.py`、`forecast.py`（第 6、7 節）；跑三個既有測試檔，確認失敗的只有預期的斷言（第 8.1 節）。
3. 改既有測試中記錄規格錯誤的斷言（第 5 節 AC(5) 與第 8.1 節的清單），以及三處被範圍必然改變的斷言（C-1）。
4. 撰寫新測試；self-verification（第 8 節）：`DATASETS` 與 worklog 第 3.3 節的表以獨立腳本交叉核對；H-1、H-4 的突變（`cwa.py`、`forecast.py` 在 scratchpad 的複本上 27 個；`probe.py` 在 `tmp_path` 的複本上 7 個）；`tmp_path` 在 repo 內外；FM-6；私有資料閘門；範圍；主 checkout 的完整 pytest。
5. 本機 commit（實作與測試），之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。`FAKE_KEY` 在 `test_sources_cwa.py` 是 `CWA-SYNTH0000-TEST-KEY0-FAKE00000001`，在 `test_cwa_probe.py` 是 `CWA-SYNTH-PROBE/FAKE+KEY=0001`（都是合成的）。地名只有公開的行政區名稱（南投縣、仁愛鄉、22 個縣市名）與氣象署的元素名稱；預報回應是 SRC-4 的合成回應（虛構的地點、`99` 開頭的代碼、2031 年）；時間與日期是合成的 2031、2032 年，唯一例外是 W-SRC-PROBE-2 計畫的請求字串（C-5）。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 給 `location_names`、`element_names` 時 URL 恰含 `LocationName=`、`ElementName=`，不含小寫的名稱 | `test_sources_cwa.py::test_src8_ac1_the_names_are_written_as_LocationName_and_ElementName[5]`（`F-D0047-089`、`-091`、`-021`、`-023`、`A-B0062-001`：URL 逐字；`parse_qsl(strict_parsing=True)` 恰為 `format`、`LocationName`、`ElementName`；不分大小寫時每個名稱只出現一次，而那一次是首字大寫的）；`test_src8_ac1_no_combination_ever_writes_a_lowercase_name`（兩個名稱 × SRC-7 的六個參數，256 種組合：名稱恰為給了的那些，依 `QUERY_NAMES` 的順序，區分大小寫）；`test_src8_ac1_on_the_wire_the_names_and_the_key_header`（真實的 `http.client` 寫出的位元組：請求行逐字，沒有 `locationName`／`elementName`）；`test_src8_ac1_the_closed_names_and_no_lowercase_literal_in_the_code`（`QUERY_NAMES` 逐一；模組中非 docstring 的字串常數沒有小寫的名稱，`LocationName=`、`ElementName=` 各一次；Python 的參數名稱不變）；既有的 `test_ac1_the_url_is_exactly_the_endpoint_the_dataset_id_and_the_query[5]`、`test_ac1_on_the_wire_the_key_is_only_in_the_authorization_line`、`test_src7_ac1_each_new_parameter_has_its_url_form[kwargs14]`、`test_src7_ac1_on_the_wire_the_key_is_still_only_in_the_authorization_line`、`test_src7_ac2_fetch_takes_exactly_the_closed_set_of_keyword_parameters`（改為新名稱，第 8.1 節） | PASS |
| (1) | 值的編碼與檢查照舊 | `test_src8_ac1_the_value_checks_are_unchanged_for_both_names[15]`（SRC-1 的 `BAD_VALUES` 對兩個名稱：送出之前拒絕、訊息乾淨）；`the_names_are_written_as…` 的 UTF-8 百分比編碼逐字；SRC-1、SRC-7 既有的編碼與拒絕測試全部通過（例如 `A%20B`、`x%2Fy%26z%3D1`） | PASS |
| (1) | 授權碼仍只在 header | `the_names_are_written_as…`（header 恰為 `{"Authorization": FAKE_KEY}`，URL 與解碼後的 URL 都沒有它）；`on_the_wire_the_names_and_the_key_header`（header 恰為 `Host`、`Accept-Encoding`、`Authorization`，授權碼在全部位元組中恰出現一次）；`test_src8_ac6_no_environment_no_file_and_no_output` | PASS |
| (2) | `A-B0062-001` 與 `time_from`／`time_to` 的組合在送出之前拒絕 | `test_src8_ac2_a_time_range_for_a_b0062_001_is_refused_before_sending[18]`（`time_from`、`time_to`、兩者 × 合法的時間、日期形式 `2031-12-01`、空字串、不是時間的文字、int：一律 ValueError、opener 呼叫 0 次、固定訊息、不重複值也不含資料集代號；`_request_url` 也拒絕，所以探測工具的送出前核對也擋住）；`test_src8_ac2_one_time_bound_with_the_other_none_is_refused_too`；`test_src8_ac2_the_dataset_check_comes_first_and_the_refusal_is_whatever_the_other_values`（其他值也不合格時仍是這個拒絕，送出 0 次） | PASS |
| (2) | `dates` 照常接受 | `test_src8_ac2_a_b0062_001_with_dates_and_the_other_parameters_is_accepted`（62 個日期、`time_from=None`／`time_to=None` 明示、加上 `CountyName`／`limit`／`offset`、不給參數：URL 逐字；`SUN_DATASET_ID == "A-B0062-001"`）；既有的 `test_src7_ac1_sixty_two_dates_are_accepted` | PASS |
| (2) | 預報資料集的 `time_from`／`time_to` 照常接受 | `test_src8_ac2_other_datasets_keep_time_from_and_time_to[7]`（`F-D0047-089`、`-091`、`-021`、`-023`，以及 `A-B0062-002`、`A-B0061-001`、`O-A0001-001`：接受，URL 逐字；SRC-7 的先後與形式檢查照舊）；SRC-7 既有的時間測試全部通過 | PASS |
| (3) | 探測工具接受新名稱、拒絕舊名稱，順序與「各一次」的規則照舊 | `test_cwa_probe.py::test_src8_ac[src8 ac3 new names sent as given]`（三個請求：opener 收到的 URL 等於 `cwa._request_url` 的結果、含 `LocationName=`／`ElementName=`；摘要的 `request` 恰為 `LocationName`、`ElementName` 的鍵，摘要中沒有小寫的鍵；沒有授權碼）；`test_src8_ac[src8 ac3 old names and a sun time range refused]`（27 種 `--request` × 放在第一個或第三個：小寫與其他大小寫的名稱、`ElementName` 在 `LocationName` 之前、重複、`timeFrom` 在 `LocationName` 之前、空值、逗號、控制字元、`A-B0062-001` 的 `timeFrom`／`timeTo`：exit 2、送出 0 次、沒有摘要與原始檔、環境沒有被問、`.env` 沒有被讀、訊息不含該 `--request`、拒絕的是那一個請求；對照組：只有兩個好的請求時送出 2 次）；`test_src8_ac[src8 ac3 request parts renamed]`（`REQUEST_PARTS == cwa.QUERY_NAMES`、前兩個是新名稱）；`test_src8_ac[src8 ac3 the plan requests pass]`（CL-SRC-19 (3) 的三個請求：`check_requests` 的結果逐一、以替身送出恰 3 次、URL 逐字、沒有 `LocationName`／`CountyName`／`limit`／`offset`／時間）；既有的 `BAD_REQUESTS`、`check_good_requests_are_sent_as_given`、SRC-7 的 `--request` 測試（改為新名稱，第 8.1 節） | PASS |
| (4) | `DATASETS` 恰為 46 個代號（2 個 `county`＋44 個 `township`），與 worklog 第 3.3 節的表逐一相同（測試中寫出整張表） | `test_sources_forecast.py::test_src8_ac4_datasets_is_exactly_the_46_ids_of_the_apidoc_table`（`APIDOC_TOWNSHIP_TABLE`：第 3.3 節的 22 列〔縣市、3 天、1 週〕，依原表的列順序寫出；`DATASETS ==` 由它組成的 dict；46、2、44；3 天恰為 001～085 每隔 4、1 週恰為 003～087 每隔 4；元素與時段長度一致）；`test_src8_ac4_ids_outside_the_table_are_still_unknown[9]`（`F-D0047-093`、偶數、`-088`／`-090`／`-092`、`-000`、多一位、小寫、前置空白：`unknown_dataset`）；另以獨立腳本從 worklog 第 3.3 節的 Markdown 表解析出 22 列並與 `DATASETS` 比對：相等（第 8.2 節） | PASS |
| (4) | 以一個新代號的合成回應呼叫 `parse_forecast`，`level` 是 `township` | `test_src8_ac4_a_synthetic_reply_of_a_new_id_is_parsed_as_township[44]`（每一個新代號：`level == "township"`、`for_rule3 is True`、`sources` 的代號、雜湊、元素與時段長度；同一回應以縣市代號解析是 `county`、`for_rule3 is False`，`level` 只由代號決定）；`test_src8_ac4_the_nantou_pair_merges_queries_and_round_trips_as_township`（`F-D0047-021`＋`-023` 合併、`pop_for` 與縣市層級的相同數值得到相同的結果、快照寫出與讀回仍是 `township`）；`test_src8_h4_a_township_and_a_county_snapshot_are_never_merged_or_mixed`；`test_src8_h4_a_township_reply_that_does_not_fit_its_id_is_refused_whole[5]`（元素不符、時段長度不符、`success` 不是 `"true"`：整份拒絕）；`test_src8_the_module_cites_cl_src_19_and_no_longer_says_township_ids_come_later` | PASS |
| (5) | 既有測試中斷言小寫名稱的部分改為新名稱，worklog 逐一列出；其他既有測試不改 | 第 8.1 節的清單。**另有三處不含小寫名稱、但被範圍必然改變的既有斷言**（C-1，交 DA）：`test_sources_forecast.py` 的兩處（`F-D0047-001` 已在表中；「每個資料集都是 `county`」）與 `test_sources_cwa.py` 的「`Location` 不出現在程式中」 | PASS（C-1 待 DA 判讀） |
| (6) | 兩個 `prompts.py`、FM-6、`experiments/e2/` 不變；不連網 | `git diff --name-only` 只有本 Ticket 的 6 個檔（第 8.5 節）；FM-6 的指紋與清單相同（第 8.3 節）；三個測試檔的 autouse `no_network`；`test_src8_ac6_no_environment_no_file_and_no_output`（替身生效期間經假 opener 與預設 opener〔記憶體 socket〕各一次、一個拒絕：沒有環境、檔案的存取，沒有輸出）；探測工具的每一次執行都經替身 opener | PASS |

## 6. 介面

| 名稱 | SRC-8 之後 |
| --- | --- |
| 查詢的寫法 | `format=JSON`，之後只寫給了的，依序 `LocationName`、`ElementName`、`timeFrom`、`timeTo`、`Date`、`CountyName`、`limit`、`offset`（`cwa.QUERY_NAMES`）。`fetch` 的 Python 參數名稱不變（`location_names`、`element_names`） |
| `cwa.SUN_DATASET_ID` | `"A-B0062-001"`：`time_from` 或 `time_to` 不是 `None` 時，`fetch` 與 `_request_url` 在其他任何檢查之前以 ValueError 拒絕（固定訊息 `time_from and time_to are not accepted for the sunrise and sunset dataset; give dates`） |
| `probe.py --request` | `<dataset_id>[;LocationName=…][;ElementName=…][;timeFrom=…][;timeTo=…][;Date=…][;CountyName=…][;limit=…][;offset=…]`；小寫的 `locationName`、`elementName` 不是部分的名稱，拒絕；摘要的 `request` 是 `{"index", "dataset_id", "LocationName", "ElementName"}` 加上給了的 SRC-7 部分 |
| `forecast.DATASETS` | 46 個：`F-D0047-089`、`-091` 是 `county`；`F-D0047-001`～`-087` 的單號是 `township`，`4k+1` 是 3 天（`3小時降雨機率`、3 小時），`4k+3` 是 1 週（`12小時降雨機率`、12 小時）；`F-D0047-093` 不在表中 |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-69-1 | **`A-B0062-001` 的拒絕放在 `_request_url`，在 `dataset_id` 的檢查之後、其他任何檢查之前** | `fetch` 與探測工具的送出前核對（`check_requests` 呼叫 `_request_url`）都經過它，所以 `probe.py` 不需要另寫一份；放在其他檢查之前，使拒絕的原因不取決於其他值是否合格，訊息固定（CL-SRC-18 (2)「送出之前，固定訊息」） |
| D-69-2 | **「給了」＝不是 `None`**，不論值與型別（空字串、日期形式、int 都拒絕） | CL-SRC-18 (2)「給了 `time_from` 或 `time_to` 就在送出之前拒絕」；`None` 是兩者的預設值（SRC-7），也是「沒有給」的唯一表示。以 truthiness 判定會讓 `""` 通過（突變 C-11） |
| D-69-3 | **只對恰為 `A-B0062-001` 的代號拒絕**；其他非預報的代號（例如 `A-B0062-002`）照 SRC-7 接受 | CL-SRC-18 只寫 `A-B0062-001`；SRC-7 沒有把參數綁定到資料集（W-SRC-APIDOC 第 6 節「非 mismatch」一列），不擴大拒絕的範圍。以前綴比對的突變（C-13）被抓到 |
| D-69-4 | **拒絕的訊息不含資料集代號** | 與 SRC-1、SRC-7 一致：訊息是固定文字、不重複輸入；代號是呼叫者給的值 |
| D-69-5 | **`DATASETS` 逐列寫出**（不以迴圈產生），每一對加上縣市名稱的註解，依代號排序 | 可逐一對照 worklog 第 3.3 節；測試中的整張表另依原表的列順序寫出（南投縣在第一列），兩者以 dict 相等比對，順序不影響 |
| D-69-6 | **`forecast.py` 的說明**：刪去「鄉鎮的代號在 W-SRC-PROBE-2 之後以 clarification 加入；之前沒有快照可以是 `township`」，改為 CL-SRC-19 (2) 的內容（44 個代號的形式、結構是假設、由 W-SRC-PROBE-2 以南投縣核對、`parse_forecast` 拒絕不符的回應、`F-D0047-093` 不在表中）。既有 AC(5)、AC(7) 測試檢查的句子都保留 | CL-SRC-19 (2)「`forecast.py` 檔中…的說明由 SRC-8 改為引用本條」 |
| D-69-7 | **既有測試中記錄規格錯誤的斷言改為新名稱**（第 8.1 節），其中 `BAD_REQUESTS` 原本以 `F-D0047-089;LocationName=南投縣` 斷言「大小寫不同的名稱被拒絕」，改為以小寫 `locationName` 斷言同一件事 | SRC-8 AC(5)；兩者都是名稱的拼法 |
| D-69-8 | **被範圍必然改變、但不含小寫名稱的三處既有斷言**依 CL-SRC-13 的原則延伸（保持「恰為」、原有的保護不放寬），見 C-1 | AC(4) 使 `F-D0047-001` 進入表中、使表中有 `township`；AC(1) 使程式中有 `LocationName` 這個含 `Location` 的字串。這三處不改，AC(1)、AC(4) 就無法達成 |
| D-69-9 | 探測工具的測試以 W-SRC-PROBE-2 計畫的請求字串（含 2026-12-01～2027-01-31 的 62 個日期）核對 `check_requests` 並以替身送出 | 這是關鍵路徑上下一個 work item 的輸入；只是請求的文字，不是資料，也沒有網路（C-5） |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 既有測試與新測試

- 改三個產品檔之後、改測試之前：三個測試檔是 `55 failed, 599 passed`。失敗的分類：`test_sources_cwa.py` 9 個（URL 與 `QUERY_NAMES` 逐字斷言小寫名稱 8 個，與 `test_ac5_the_module_has_no_switch_for_tls_redirects_or_proxies` 1 個）；`test_cwa_probe.py` 43 個（`REQUESTS3` 等以小寫名稱組成請求，使幾乎所有執行在送出之前被拒絕；以及依賴它的突變測試）；`test_sources_forecast.py` 3 個（`F-D0047-001` 不在表中、每個都是 `county`、說明的一句換行）。說明的那一句以調整換行解決，**沒有改該測試**。
- **既有測試的改動，逐一**（`git diff -U0` 中被刪除的既有行全部列出）：

| 檔 | 位置（改前的行） | 改動 | 類別 |
| --- | --- | --- | --- |
| `test_sources_cwa.py` | 250～254（`test_ac1_the_url_is_exactly…` 的 4 個參數） | `locationName=`／`elementName=` → `LocationName=`／`ElementName=` | 小寫名稱（AC(5)） |
| 同 | 268、270（同一測試的期望 `parse_qsl` 結果） | `("locationName", …)`／`("elementName", …)` → 新名稱 | 小寫名稱 |
| 同 | 292～293（`test_ac1_on_the_wire_the_key_is_only_in_the_authorization_line` 的請求行） | 同上 | 小寫名稱 |
| 同 | 895（SRC-7 段的 `QUERY_NAMES` 常數，供 `fetch_takes_exactly…` 與 `every_combination…` 比對） | 前兩個名稱改為新名稱 | 小寫名稱 |
| 同 | 951（`each_new_parameter_has_its_url_form` 的最後一個參數） | 同上 | 小寫名稱 |
| 同 | 989（`src7_ac1_on_the_wire…` 的期望查詢） | 同上 | 小寫名稱 |
| 同 | 816 之後**加 4 行**（`test_ac5_the_module_has_no_switch_for_tls_redirects_or_proxies`；沒有刪除任何行） | 斷言 `code.count("LocationName") == 2`，之後只把 `'LocationName='`、`'LocationName'` 這兩個字面值從待掃描的程式文字中拿掉，其餘的禁止清單（含 `Location`）照舊掃描 | **C-1 (c)** |
| `test_cwa_probe.py` | 46（`REQUESTS3`） | `;locationName=` → `;LocationName=` | 小寫名稱 |
| 同 | 371、414（授權碼在請求中被拒絕的兩個檢查） | 同上；`;elementName=` → `;ElementName=` | 小寫名稱 |
| 同 | 460～466（`BAD_REQUESTS`） | 每一個小寫名稱改為新名稱（順序、重複、空值、控制字元的案例意義不變）；`"F-D0047-089;LocationName=南投縣"`（大小寫不同被拒絕）改為 `"F-D0047-089;locationName=南投縣"`（D-69-7） | 小寫名稱 |
| 同 | 494～495、504～507（`check_good_requests_are_sent_as_given` 的請求與期望摘要） | 請求與摘要的鍵改為新名稱 | 小寫名稱 |
| 同 | 699（`check_the_summary_has_exactly_the_fields` 的鍵集合） | 同上 | 小寫名稱 |
| 同 | 1176（SRC-7 段的註解） | 同上 | 小寫名稱 |
| 同 | 1184、1198、1201、1212（SRC-7 的請求、摘要與 `SRC7_BAD_REQUESTS` 的兩個順序案例） | 同上 | 小寫名稱 |
| 同 | 1268～1269（`check_src7_request_parts_are_the_closed_set`） | 同上 | 小寫名稱 |
| `test_sources_forecast.py` | 370（`test_ac2_a_dataset_outside_the_closed_table_is_a_failure` 的參數） | `"F-D0047-001"` → `"F-D0047-093"`（CL-SRC-19 (2) 明示不使用的代號；其他 4 個參數不變） | **C-1 (a)** |
| 同 | 605～606（`test_ac5_every_known_dataset_is_county_and_township_cannot_be_claimed`） | 名稱改為 `test_ac5_the_two_county_datasets_are_county_and_township_cannot_be_claimed_from_them`；第一個斷言 `{level for …} == {"county"}` → `{代號 for … if level == "county"} == {SHORT, LONG}`（仍是「恰為」）。之後的 5 行（縣市的來源不能組成 `township` 的快照、快照檔把 `level` 改成 `township` 被拒絕）不變 | **C-1 (b)** |

  沒有刪除任何既有測試、沒有新增 skip／xfail；`test_cwa_probe.py` 中合成回應的鍵（第 751～825 行的 `locationName`、`elementName`：探測工具不分大小寫擷取的**回應**鍵，不是查詢的名稱）**沒有改**；`MUTANTS`、`SRC7_MUTANTS` 的突變點都沒有改，全部仍被抓到。
- 最後：`tests/test_sources_cwa.py` **`395 passed`**、`tests/test_cwa_probe.py` **`112 passed`**、`tests/test_sources_forecast.py` **`272 passed`**；加上 `tests/test_sources_fuel_val2.py`，四檔合計 **`1061 passed`**（`-p no:cacheprovider`）。
- **`tmp_path` 的位置**：四檔以 `--basetemp=<repo>/.pytest-src69-basetemp`（repo 之內）執行 `1061 passed`，以 scratchpad 的 `--basetemp`（repo 之外）執行 `1061 passed`；repo 之內的暫存資料夾在執行後刪除。
- 自己的檢查中發現並修正：(1) `check_src8_old_names_and_a_sun_time_range_are_refused_before_sending` 的第一版對突變「小寫的部分名稱保留」無效——好的請求也一起被拒絕，結果同樣是 exit 2；加上對照組（只有好的請求時送出 2 次）與「被拒絕的是那一個請求」（`--request <n>` 或名稱檢查的固定訊息）之後被抓到。(2) 只以 SRC-8 的測試重跑突變時，F-09（縣市快照也 `for_rule3`）沒有被 SRC-8 的測試抓到（既有測試抓得到）；在 `a_synthetic_reply_of_a_new_id…` 加上縣市快照 `for_rule3 is False` 之後也被抓到。(3) `nantou_pair…` 的第一版直接比較兩個 `PopResult`，時段的 `dataset_id` 不同而失敗；改為比較值、狀態與時段的起訖與數值，並另斷言時段的代號是南投縣的兩個。

### 8.2 `DATASETS` 與 worklog 第 3.3 節的交叉核對

腳本 `…/scratchpad/src69/crosscheck.py`（SHA-256 `14939386e85bf0ba5802324fc84ce30d3a7ddbd76af80a4e6a1e92bf0fd16a40`，`-I` 執行）以正規式從 `docs/governance/records/worklog/20261128-src-apidoc.md` 的「發現 2」表中解析出 **22 列、22 個縣市**，組成期望的 46 項 dict，與 `PYTHONPATH=src` 匯入的 `forecast.DATASETS` 比對：**相等**。測試中的 `APIDOC_TOWNSHIP_TABLE` 是手寫的同一張表，兩者都等於 `DATASETS`，所以三者（worklog、測試、程式）一致。腳本不進 git。

### 8.3 H-1、H-4 的突變證據

**`cwa.py`、`forecast.py`（scratchpad 的複本）**：腳本 `…/scratchpad/src69/mutate.py`（SHA-256 `55eacb38a974cc02bee1b7bcd071dfdbfe0704ea366931aca0a3b08f33989eaf`）把 `src/moto_copilot/`、`tests/test_sources_cwa.py`、`tests/test_sources_forecast.py`、`tests/conftest.py`、它的合成 mock dataset 與 `pyproject.toml` 複製到 `…/scratchpad/src69/work/`，只在**複本**上逐一套用突變，以 `PYTHONPATH=<複本的 src>` 在複本中執行 `pytest -x -q <該測試檔>`，之後還原。核對：複本匯入的是複本的模組（`copy_imports`）；未突變的複本 `395 passed` 與 `272 passed`；主 checkout 的 4 個檔在前後的 SHA-256 相同（`repo_unchanged: true`），還原後的複本與主 checkout 相同。**主 checkout 的檔從未被突變。** 結果：**27 個全部被抓到**（`mutation-results.json`，SHA-256 `314675d653202052176fc4743cd05e7b94367528eedc7e086afb7c2763267abd`）。為確認 SRC-8 的新測試本身也抓得到（不只是既有的逐字或盤點型斷言），以 `recheck_src8.py`（`e35740ea414f05f964747627116e10ce020e3580b30ab95525b12f9a8fbd4c17`）只執行 `-k src8` 的測試、不停在第一個失敗，重跑全部 27 個：**27 個全部仍被抓到**（每個 1～44 個失敗；未突變 `52 passed` 與 `62 passed`；`recheck-src8-only-results.json`，`d7d93118508c3daf294eb0676912ddc7c2624a1b3b65aebb52a21db648007bd3`）。這些檔不進 git。

| # | 類別 | 突變 | # | 類別 | 突變 |
| --- | --- | --- | --- | --- | --- |
| C-01 | H-1 | `LocationName=` 寫成小寫 | C-15 | H-1 | 拒絕的訊息重複 `time_from` 的值 |
| C-02 | H-1 | `ElementName=` 寫成小寫 | C-16 | H-4 | 拒絕移到 opener 呼叫之後（先送出再拒絕） |
| C-03 | H-1 | 新名稱之外也送出小寫的 `locationName=` | C-17 | H-4 | 拒絕只在 `fetch`（`_request_url` 不拒絕，探測工具的送出前核對失效） |
| C-04 | H-1 | `QUERY_NAMES` 留著小寫 | F-01 | H-4 | 南投縣 3 天的代號標為 `county` |
| C-05 | H-1 | `ElementName` 的值不編碼 | F-02 | H-4 | 縣市層級的 `F-D0047-089` 標為 `township`（縣市預報被當成鄉鎮） |
| C-06 | H-1 | 給了地點名稱時授權碼也進 URL | F-03 | H-4 | 加入 `F-D0047-093` |
| C-07 | H-4 | `A-B0062-001` 的拒絕被刪除 | F-04 | H-4 | 少了 `F-D0047-087` |
| C-08 | H-4 | 只拒絕 `time_from` | F-05 | H-4 | 3 天的代號配上 12 小時的元素與長度 |
| C-09 | H-4 | 只拒絕 `time_to` | F-06 | H-4 | 1 週的代號配上 3 小時的長度 |
| C-10 | H-4 | 兩者都給才拒絕 | F-07 | H-4 | `F-D0047-023` 寫成 `-024` |
| C-11 | H-4 | 以 truthiness 判定（`""` 通過） | F-08 | H-4 | 3 天的代號配上 12 小時的長度 |
| C-12 | H-4 | 對所有資料集拒絕時間區間 | F-09 | H-4 | 縣市快照也 `for_rule3`（回歸） |
| C-13 | H-4 | 以前綴 `A-B0062` 比對 | F-10 | H-4 | 快照不檢查來源的 `level`（回歸） |
| C-14 | H-4 | 代號寫錯（`A-B0062-01`） | | | |

**`probe.py`（`tmp_path` 的複本）**：`tests/test_cwa_probe.py` 的 `SRC8_MUTANTS`，沿用 SRC-2、SRC-7 的框架（每個突變寫到 `tmp_path` 的複本、載入、執行對應的檢查並斷言失敗）：**7 個全部被抓到**——小寫的部分名稱保留（H-1）、小寫的名稱也被接受（H-1）、任何大小寫的名稱都被接受（H-1）、地點名稱沒有傳給 `fetch`（H-1）、元素名稱沒有傳給 `fetch`（H-1）、SRC-1 的送出前核對被略過使 `A-B0062-001` 的時間區間被送出（H-1／H-4）、摘要保留舊的鍵（H-3）。既有的 43＋8 個突變也都仍被抓到；`test_mutation_an_unchanged_copy_passes_every_check` 在未突變的複本上通過全部檢查（含 4 個新的）。

### 8.4 FM-6 與 E1 凍結（§5.0）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（工作目錄，含本 Ticket 的變更）：`code_fingerprint(".")` 與 `experiments/freeze/FM-20261120-01.json` 的 `code.files` **完全相同**（16 個檔，`sources/` 不在其中）；`manifest_violations` 是 `[]`。

### 8.5 主 checkout 的完整 pytest

- 主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；2026-11-28 13:12:26 開始、13:26:09 結束（+08:00）。當時 HEAD 是 `5b596f8`（Orchestrator 在工作期間加了 #64 的 record-only commit），本 Ticket 的 6 個檔是工作目錄中的變更，SHA-256 與之後的實作 commit `8fba294` 中的檔逐一相同（第 11 節）。工作目錄中另有 SRC-6 未追蹤的 `src/moto_copilot/sources/stations.py`、`tests/test_sources_stations.py`，也在這次執行中。
- 以背景指令執行，等到結束通知後才 commit。
- 結果：**`14895 passed in 820.72s`**，exit 0；沒有失敗、沒有錯誤。輸出檔 `…/scratchpad/src69/full-pytest.txt`（SHA-256 `d8e72f667057bdac89fcc741717de1a15f203409c4f47beafdd1aa3444f76bab`，不進 git）。
- 沒有新增 xfail／skip；既有測試的改動只有第 8.1 節所列。

### 8.6 範圍

- 實作 commit 只有 `src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`、`experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`、`src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`——都是 SRC-8 表列出的檔；以 `git commit --only -- <6 個路徑>` 提交。本 worklog 在之後的 record-only commit。
- 兩個 `prompts.py`、`experiments/e2/`、FM-6 的檔不在 diff 中。
- 換行：6 個檔在工作目錄與 index 都是 LF（`git ls-files --eol`）。

### 8.7 H-1、H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **H-1**：diff 與新測試中沒有憑證值，只用合成的 `FAKE_KEY`；沒有讀 `.env`，沒有設定或印出任何真實的授權碼。授權碼仍只在 `Authorization` header（opener 收到的參數、真實 `http.client` 寫出的位元組、256 種名稱組合的 URL；突變 C-06）。端點仍是常數、沒有端點參數；查詢的名稱仍是封閉的 8 個，只改了前兩個的拼法；新的拒絕訊息是固定文字，不含值、URL 或授權碼（突變 C-15）。探測工具不讀其他變數，舊的名稱在讀授權碼之前被拒絕（環境沒有被問）。付費呼叫：不涉及。`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- **H-4**：`A-B0062-001` 的時間區間在送出之前一律拒絕，不以錯誤的形式送出（突變 C-07～C-17）；`level` 由封閉的代號對照決定，縣市層級的代號不會被當成鄉鎮（F-02），鄉鎮的快照不能混入縣市的來源（F-10、`never_merged_or_mixed`）；元素或時段長度與代號不符的回應整份拒絕（`does_not_fit_its_id…`），不回傳部分的資料、不補值。
- 未驗證：氣象署是否以 `LocationName`、`ElementName` 篩選（CL-SRC-17 (1) 的推測）；南投縣以外的鄉鎮資料集的回應結構——都由 W-SRC-PROBE-2 與 W-E2-WX 核對，**NOT VERIFIED**。

### 8.8 用語、私有資料與外部活動

- 用語：新增的文字沒有「官方」「警特報」、`ETA_safe`、百分位數、Google Maps 或折返的陳述；`forecast.py` 的 `NOTE` 與既有 AC(7) 檢查的句子沒有改動；探測工具的 `STATEMENT` 沒有改動。
- 合成資料：沒有新增 fixture 檔；預報回應沿用 SRC-4 測試檔內的合成回應（CL-SRC-15）；沒有測站、座標、真實預報值、GPX 或騎乘資料。沒有讀 `../cwa-probe-raw/`。
- **沒有網路請求、沒有 API 或 LLM 呼叫、沒有 GitHub 的讀寫**；沒有讀、列出或搜尋 `data/`，沒有讀 `.env`；搜尋都指定明確路徑；沒有執行 `experiments/` 下的腳本（探測工具只由測試以 `importlib` 載入，與 SRC-2、SRC-7 相同）；沒有 `cd` 進 `docs/` 的子資料夾。

## 9. Audit status

Formal：每票 independent audit 必要（治理 §4；Bindings 第 5 節），H-1、H-4（SRC-8 表：Independent R1，第一階段紀錄 R-S2；R1 的 subject 是 SRC-8 的實作 commit）。尚未進行；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 中的檢查都是 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| ID | 內容 | 對象 |
| --- | --- | --- |
| C-1 | **[DA] AC(5)「其他既有測試不改」與範圍的衝突**：三處既有斷言不含小寫的名稱，但 AC(1)、AC(4) 使它們不可能原樣通過——(a) `test_ac2_a_dataset_outside_the_closed_table_is_a_failure` 以 `F-D0047-001` 為「不在表中」的例子，而它正是 AC(4) 要加入的代號：改為 `F-D0047-093`（CL-SRC-19 (2) 明示不使用）；(b) `test_ac5_every_known_dataset_is_county…` 斷言表中只有 `county`：改名並把第一個斷言改為「`county` 的代號恰為 `F-D0047-089`、`-091`」（仍是恰為；之後的 5 行不變）；(c) `test_ac5_the_module_has_no_switch_for_tls_redirects_or_proxies` 禁止程式中出現 `Location`（防止讀取重新導向的 `Location` header），而 `LocationName` 含這個字串——原本只因為規格錯誤的小寫拼法才通過：加 4 行，斷言 `LocationName` 恰出現 2 次、只把這兩個字面值拿掉再掃描，`Location` 在其他地方仍被禁止。三處都依 CL-SRC-13 的原則（盤點或文字掃描型的斷言隨範圍延伸、保持恰為、不放寬原有的保護），其他既有測試只改了小寫名稱的拼法（第 8.1 節）。本 Executor 認為這是 AC(5) 唯一可行的讀法、不改變結果，所以沒有停止；若 DA 認為需要明文，可以 CL 記錄 | DA（判讀）、Reviewer |
| C-2 | [DA，說明] `A-B0062-001` 以外、也不是預報資料集的代號（例如 `A-B0062-002`）仍接受 `time_from`／`time_to`（D-69-3）；CL-SRC-18 只規定 `A-B0062-001`。拒絕的判定是「不是 `None`」，不論值與型別（D-69-2） | DA |
| C-3 | 氣象署是否以 `LocationName`、`ElementName` 篩選 **NOT VERIFIED**（CL-SRC-17 (1)）；由 W-SRC-PROBE-2 的離線核對（CL-SRC-19 (4)(a)）確認。回應仍含全部元素時依該條記錄並 route 至 DA | W-SRC-PROBE-2 |
| C-4 | 南投縣以外的 42 個鄉鎮代號的回應結構是假設（CL-SRC-19 (2)），只有 `F-D0047-021`、`-023` 由 W-SRC-PROBE-2 核對；不符時 `parse_forecast` 以 `structure` 整份拒絕（`does_not_fit_its_id…`） | W-SRC-PROBE-2、W-E2-WX |
| C-5 | [Reviewer] `test_cwa_probe.py` 的 `check_src8_the_plan_requests_pass_the_checks` 以 W-SRC-PROBE-2 計畫的請求字串核對（含 2026-12-01～2027-01-31 的 62 個日期與 `F-D0047-021`、`-023`），不是合成的 2031 年；它是請求的文字、不是資料，只經 `check_requests` 與替身 opener（D-69-9） | Reviewer |
| C-6 | 並行：完整 pytest 時工作目錄中有 SRC-6（#63）未 commit 的 `stations.py`、`tests/test_sources_stations.py`，全部通過；本 Executor 沒有修改或 stage 它們。SRC-6 commit 之後，完整套件需要在含兩者的已 commit 狀態再確認一次（派工者） | Orchestrator |

Remaining work：independent audit（R1）；之後 W-SRC-PROBE-2 依 CL-SRC-19 (3) 使用本 Ticket 之後的 `probe.py`（它的依賴是 SRC-8 的 audit closure）。

## 11. Artifacts、commit 與最終驗證

| Commit | 內容 |
| --- | --- |
| `8fba294` | `src/moto_copilot/sources/cwa.py`、`experiments/cwa_probe/probe.py`、`src/moto_copilot/sources/forecast.py`、`tests/test_sources_cwa.py`、`tests/test_cwa_probe.py`、`tests/test_sources_forecast.py`（6 個檔） |
| 本 worklog 的 commit | `docs/governance/records/worklog/issue-69.md`（record-only） |

- 受審的狀態是 **`8fba294`**（父 commit `e52d2ac`；`7973fa3..e52d2ac` 是 Orchestrator 與 Reviewer 對 #64 的 record-only commit `70003f5`、`45d6f6c`、`5b596f8`、`e52d2ac`，只改 `docs/governance/records/` 之下的 3 個檔）。`git diff --name-only e52d2ac 8fba294` 只有上列 6 個檔。
- 實作 commit 中的 SHA-256（`git show 8fba294:<path> | sha256sum`，LF；與完整 pytest 開始時工作目錄中的檔逐一相同）：

| 檔 | SHA-256 |
| --- | --- |
| `src/moto_copilot/sources/cwa.py` | `cb98e277124e5cfb67577cdfa68894ae335a239a91d4383a4822663915f31bf0` |
| `experiments/cwa_probe/probe.py` | `989284302e403eaad975c0b13221ba6883043308818a14d81ce5d677316b02d5` |
| `src/moto_copilot/sources/forecast.py` | `4c635eab3008bb3d28c09e000ffb976c8ba41be0a7df200e1424885882e08fa1` |
| `tests/test_sources_cwa.py` | `3cae576757ad6468238516fbd128ead3c16abf9328c51e387616b334fcc313c2` |
| `tests/test_cwa_probe.py` | `3a456414508d89a9780d8d2a6561d723beb80fad1ccfab9c6670049f7cc694c1` |
| `tests/test_sources_forecast.py` | `a2f522766a10e9ad1e3feaf09db08dae650641161b8769daba6c26ffd6fb07d8` |
- 最終驗證：第 8.1 節（四個相關測試檔 `1061 passed`；`tmp_path` 在 repo 內外各 `1061 passed`）、第 8.2 節（`DATASETS` 與 worklog 第 3.3 節相同）、第 8.3 節（突變 27＋7 個全部被抓到）、第 8.4 節（FM-6 不變）、第 8.5 節（完整 pytest）。

## 12. 沒有做的事

- 沒有送出任何真實請求，沒有讀 `.env`，沒有網路、API、LLM 或 GitHub 呼叫。
- 沒有修改 `sources/__init__.py`、`fuel.py`、`dusk.py`、SRC-6 的檔、兩個 `prompts.py`、`experiments/e2/`、`experiments/cwa_probe/results/`、run record、Issue。
- 沒有 push、沒有開 PR、沒有在 `main` 上 commit。

## 13. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（run record 事件 190 之後，HEAD `c374d2f`）；上文沒有改動。與檔首「狀態」列或第 10 節不一致時以本節為準。

### 13.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-69-c1-r1.md`（commit `b6dd471`，SHA-256 `da2adf774eecf0ca812b6a9cdf052155319f5adf409aa015cf875c1ee018db2f`）；`primary_reviewer`：agy `gemini-4-neon-medium`（fresh，worktree `ag69r1`，detached HEAD `05e04e9`，BASE `e52d2ac`）。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 0。Reviewer 自行核對 subject 的檔案範圍與 6 個檔的 SHA-256、換行（與本 worklog 第 11 節逐一相符）；目標測試兩輪（`779 passed`，沒有 skip／xfail）；SRC-8 AC(1)～(6)、CL-SRC-17～21 與 H-1、H-4 的最低核對範圍；以及 16 項獨立的 H-1／H-4 突變（`cwa.py`、`probe.py`、`forecast.py`，16 項都被抓到）。
- Reviewer 記為 NOT VERIFIED 的項目：agy 派工與 Executor 的 binding 證據（由派工者核對，run record 事件 190）；完整 pytest（agy sandbox 中不執行；本 worklog 第 8.5 節的 `14895 passed` 是 Executor 的證據，乾淨狀態的完整套件由派工者在 P8 之後執行）；氣象署是否以 `LocationName`、`ElementName` 篩選（C-3）；南投縣以外 42 個鄉鎮資料集的實際回應結構（C-4）；私有騎乘資料（SRC-8 不需要）。
- **最終受審 subject：實作 commit `8fba294`**（`src/moto_copilot/sources/cwa.py`、`experiments/cwa_probe/probe.py`、`src/moto_copilot/sources/forecast.py`、`tests/test_sources_cwa.py`、`tests/test_cwa_probe.py`、`tests/test_sources_forecast.py`）。R1 之後沒有 correction，subject 不變：`git diff --quiet 8fba294 c374d2f -- <這 6 個檔>` 成立。之後屬本 work item 的 commit 只有 `docs/governance/records/` 下的紀錄；其間交錯的 SRC-6（`c7d29f9`）、DA（`1721588`）與 run record 的 commit 不屬本 subject。

### 13.2 Concerns 的最終狀態

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-SRC-20：within contract**。三處沒有小寫名稱、但在 AC(1)、AC(4) 之下不可能原樣通過的既有斷言（`F-D0047-001` → `F-D0047-093`；「每個資料集都是 `county`」→「`county` 的代號恰為 `F-D0047-089`、`-091`」；`Location` 的文字掃描只拿掉 `LocationName` 的兩個字面值）依 CL-SRC-13 的原則延伸，在 AC(5) 之內。R1 以 diff 與第 8.1 節核對沒有其他刪除或放寬。不需要 correction | `derivation-spec-src.md` §13 CL-SRC-20（commit `1721588`）；`issue-69-c1-r1.md` 第 3 節 |
| C-2 | **由 DA 寫定為 CL-SRC-21：within contract**。只對 `A-B0062-001` 拒絕 `time_from`／`time_to`（CL-SRC-18 (2)）；`None` 以外的任何值都算有給，是 fail closed 的方向。之後若要使用其他資料集的時間參數，先以 W-SRC-APIDOC 的文件核對，再由 DA 以 clarification 決定。不需要 correction | `derivation-spec-src.md` §13 CL-SRC-21（commit `1721588`） |
| C-3 | **Within contract（NOT VERIFIED）**（R1 判定）：氣象署是否以 `LocationName`、`ElementName` 篩選，由 W-SRC-PROBE-2 的離線核對確認（CL-SRC-19 (4)(a)）。見 TI-69-1 | `issue-69-c1-r1.md` 第 5、7 節 |
| C-4 | **Within contract（NOT VERIFIED）**（R1 判定）：南投縣以外 42 個鄉鎮代號的回應結構是 CL-SRC-19 (2) 寫明的假設；`parse_forecast` 對不符的回應整份拒絕（fail closed）。見 TI-69-2 | 同上 |
| C-5 | **Acceptable（within contract）**（R1 判定）：探測工具的測試使用 W-SRC-PROBE-2 計畫的請求字串（公開的資料集代號、元素名稱與日期文字），沒有私有資料、憑證或氣象署的回應資料，只經 `check_requests` 與替身 opener | `issue-69-c1-r1.md` 第 5 節 |
| C-6 | **交派工者確認**（R1 判定 within contract）：受審 commit `8fba294` 只含 SRC-8 的 6 個檔，不含 SRC-6 的檔；SRC-6 已在 `c7d29f9` commit，乾淨狀態的完整套件由派工者在 P8 之後執行並記入 run record | `issue-69-c1-r1.md` 第 5 節；run record 事件 190 |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 13.3 Tracked items 與 NOT VERIFIED（不在本 Ticket 執行，owner 如列）

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-69-1（C-3） | **NOT VERIFIED**：氣象署是否以 `LocationName`、`ElementName` 篩選。W-SRC-PROBE-2 的 (a)、(b) 請求（`F-D0047-021;ElementName=3小時降雨機率`、`F-D0047-023;ElementName=12小時降雨機率`）的回應中，每個地點的 `WeatherElement` 是否只有所篩選的元素——是，則 M-1 的修正被確認；否則記錄並 route 至 DA，但不停止，資料仍可用（CL-SRC-19 (4)(a)） | W-SRC-PROBE-2 的 Executor；不符時 DA |
| TI-69-2（C-4） | **NOT VERIFIED**：鄉鎮層級資料集的回應結構。W-SRC-PROBE-2 以南投縣的 `F-D0047-021`、`-023` 經 `parse_forecast` 離線解析核對（CL-SRC-16 的步驟）；其他 42 個代號在 W-E2-WX 取得時由 `parse_forecast` 的拒絕把關。被拒絕（`structure`、`unsuccessful`）時依 CL-SRC-16 (3) 停止並 route 至 DA，Executor 不修改 `forecast.py` | W-SRC-PROBE-2、W-E2-WX 的 Executor；被拒絕時 DA |
| TI-69-3（CL-SRC-18、CL-SRC-21） | W-SRC-PROBE-2 的 (c) 請求以 `Date` 的 62 個日期（2026-12-01～2027-01-31）送出 `A-B0062-001`，不給 `time_from`／`time_to`（否則在送出之前被拒絕）；是否恰有 22 個縣市、每個 62 個日期，依 CL-SRC-19 (4) 記錄 | W-SRC-PROBE-2 的 Executor（資訊） |
| TI-69-4（C-6） | 乾淨狀態（含 SRC-6 的 `c7d29f9`）的完整 pytest | 派工者（run record） |

### 13.4 Remaining work

- Executor 的工作已完成。完整 pytest 由派工者在 P8 之後執行；本節沒有修改程式或測試，也沒有執行完整套件。結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；W-SRC-PROBE-2 的依賴（SRC-8 的 audit closure）由 Orchestrator 判定；push、PR、合併保留給 acceptor（RB-1）。
- Binding：本節由同一個 Executor assignment 續接（agentId `afb061e49423ed228`）；自我觀測：寫本節時該 agent 的 `.jsonl` 是 {(`claude-opus-5-5`, `high`): 172 則}，只有一個元素；正式核對以派工者為準。沒有使用 bounded assignment，沒有 escalation 或替代。
- 本節沒有網路、API、LLM 或 GitHub 呼叫；沒有讀 `data/` 或 `.env`；沒有執行任何腳本。本節的 commit 只含本 worklog。
