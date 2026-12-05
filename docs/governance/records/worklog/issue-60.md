# Worklog — Issue #60（SRC-7）：氣象署的查詢參數（`sources/cwa.py`、`experiments/cwa_probe/probe.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | SRC-7（GitHub Issue #60），SPEC-SRC v2 的 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-src.md` 第 12 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 161 是本次派工；Bindings m9 的並行度 2，與 SRC-4（#61）並行。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-1**（判定 3.1 第 2 項：請求 URL 的決定方式）；依 SPEC-SRC §12.3 的標示。FM-6 不觸及 |
| 狀態 | cycle 1：實作完成（`6420b13`），self-verification 完成：**DONE_WITH_CONCERNS**（第 10 節）。DA 以 CL-SRC-13、CL-SRC-14（`92d5415`）裁決 C-1、C-2 在契約內；R1（`audit/issue-60-c1-r1.md`，agy）**PASS**，0 blocking、0 non-blocking。**本 worklog 已結案（第 13 節）**；Ticket 的 completion 由 Orchestrator 判定 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `776a851`。工作期間 Orchestrator 在同一 checkout 加了 record-only 的 commit（`d99a137`、`7710d4a`）。`git status --short`：SRC-4 的未追蹤檔（`src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`、`tests/fixtures/sources/forecast-synthetic-*.json`）與未追蹤的 `docs/review/ui-delta-review-20261120.zip`，都不 stage |
| 受審 subject | 允許集合的 commit **`0a184d8`**＋實作 commit **`6420b13`**（第 11 節）；本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-SRC v2 → Issue #60。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show cc88e6f:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-SRC v2＝v1＋第 12 節，`docs/governance/records/decisions/derivation-spec-src.md`（commit `cc88e6f`） | `26b787a9473007493d32849bbb8e2ecd8b5de59eed3032eaed95ec28bdb48ccd` |
| Acceptor 決定 | `decision-20261127-acceptor-authorizations.md`（D-3 等；本 Ticket 沒有網路） | `9ed13aee2f734bf7bee07e45618e52c465739c2890385040d0343b42fba10e7c` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.1、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #60：SPEC-SRC §5.0＋§12.3 的 SRC-7 表＋引用行 | Body UTF-8 SHA-256 `af33eb6307605de4ac02db38a18f73b2eed3021f18c400abbaa8c8d7098663f8`（派工與 run record 第 4 節所記）。**本 Executor 沒有讀取 Issue**（派工禁止 GitHub 與網路），以 SPEC-SRC §5.0、§12.3 的原文工作 |

適用的契約內容：§5.0 的禁令、不得修改的位置與共通的充分證據要求；§12.3 SRC-7 表（範圍、檔、AC(1)～(5)、依賴無、H-1 判定 3.1 第 2 項）；§12.2 的 DD-SRC-7（日期參數；SRC-7 在 `cwa.py` 中加入封閉的參數集合）、DD-SRC-9（允許集合一次加入 `forecast.py`、`dusk.py`、`stations.py`，由 SRC-7 進行）；§11 的 CL-SRC-1（允許集合的斷言只改該一行、前四個斷言不變）、CL-SRC-2～CL-SRC-4、CL-SRC-9、CL-SRC-10；§4.2（SRC-1 的介面）、§4.3（SRC-2 的工具）。

**派工的追加限制**：只改 Ticket 表列出的檔與本 worklog；允許集合的變更先以獨立 commit 提交；只以明確路徑 stage、用 `git commit --only`；測試全部合成、沒有網路、不讀 `.env`；fixtures 沒有真實的測站、座標或預報值；H-1 的突變證據只寫到 scratchpad 或 `tmp_path`；`tmp_path` 在 repo 之內或之外都必須通過（#56 的教訓）；FM-6 不變；私有資料閘門只用 `git ls-files` 計數；完整 pytest 在主 checkout 前景執行；實作與 worklog 分開 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不執行 `experiments/` 下既有的腳本（見 C-3）。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a937219d96e71b865`（`agent-a937219d96e71b865.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`，description「Executor: SRC-7 (#60)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 102 則}，只有一個元素。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改**（§12.3 列出的檔）：

- `tests/test_sources_fuel_val2.py`：只有 CL-SRC-1 那一個斷言的允許集合（commit `0a184d8`，2 行新增、1 行刪除）。
- `src/moto_copilot/sources/cwa.py`（274 → 365 行）：`fetch` 與 `_request_url` 增加六個 keyword-only 參數；新常數 `QUERY_NAMES`、`MAX_DATES`、`MAX_LIMIT`；新的內部檢查 `_check_time`、`_check_dates`、`_check_count`。
- `experiments/cwa_probe/probe.py`（644 → 691 行）：`--request` 的六個新部分、`REQUEST_PARTS`、`Request.query`、送出前以 SRC-1 的檢查核對新值。
- `tests/test_sources_cwa.py`（880 → 1184 行；169 → **343 個測試**）、`tests/test_cwa_probe.py`（1169 → 1323 行；88 → **101 個測試**）。

**沒有修改**：`src/moto_copilot/sources/__init__.py`、`sources/fuel.py`、SRC-4 的檔（`forecast.py`、`tests/test_sources_forecast.py`、`tests/fixtures/sources/`）、`planner/`、`validator/`、`routes/`、`routing/`、`app/`、FM-6 的 16 個檔、`experiments/e1_lite/`、`freeze/`、`e2/`、`experiments/cwa_probe/results/`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除**：任何真實請求（W-SRC-PROBE-2）；參數名稱對氣象署是否有效（W-SRC-APIDOC、W-SRC-PROBE-2 核對，NOT VERIFIED）；回應的解析（SRC-4、SRC-5）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首、第 2.5、2.6、3.1、3.4～3.6、7 節；治理 §3.5、§3.7、§3.8；Implementation Profile §3～§5、§9；SPEC-SRC 全文（含 §11、§12）；`decision-20261117-high-risk-categories.md` 第 3.1、5 節；run record 事件 160、161 與第 4 節的 Issue 雜湊；worklog `issue-55.md`（格式）、`issue-56.md`（第 13 節的 `tmp_path` 教訓）、`20261128-src-probe.md`、`20261128-src-stations.md`；`experiments/cwa_probe/results/probe-20261128-2.json` 的請求與 `sun` 欄位；audit `issue-55-c1-r1.md`、`issue-56-c2-r2.md` 的相關段落；原始碼與測試（唯讀，除了本 Ticket 的檔）：`cwa.py`、`probe.py`、`test_sources_cwa.py`、`test_cwa_probe.py`、`test_sources_fuel_val2.py` 的該測試、`tests/conftest.py`、`pyproject.toml`。
2. **先**改 `tests/test_sources_fuel_val2.py` 的允許集合並以獨立 commit `0a184d8` 提交（派工要求：SRC-4 的完整套件在它之前會失敗）。
3. 撰寫 `cwa.py` 與 `probe.py` 的變更（第 6、7 節）；跑既有的兩個測試檔，確認只有預期的盤點型斷言失敗（第 8.1 節）。
4. 撰寫新測試；self-verification（第 8 節）：H-1 的突變（`cwa.py` 在 scratchpad 的複本上 27 個；`probe.py` 在 `tmp_path` 的複本上 8 個）、`tmp_path` 在 repo 內外、FM-6、私有資料閘門、範圍、主 checkout 的完整 pytest。
5. 本機 commit（實作與測試），之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。`FAKE_KEY` 在 `test_sources_cwa.py` 是 `CWA-SYNTH0000-TEST-KEY0-FAKE00000001`，在 `test_cwa_probe.py` 是 `CWA-SYNTH-PROBE/FAKE+KEY=0001`（都是合成的）。時間與日期都是合成的 2031、2032 年；地名只有公開的縣市名稱「南投縣」「臺中市」。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 每個新參數的 URL 形式正確 | `test_sources_cwa.py::test_src7_ac1_each_new_parameter_has_its_url_form[15]`（`timeFrom`、`timeTo`、兩者相等、`Date` 一個與兩個、閏日、`CountyName` 一個與兩個、需要編碼的名稱、`limit` 1 與 10,000、`offset` 0 與大數、全部六個、再加 `locationName`／`elementName`：URL 逐字等於期望；`urlsplit` 的 scheme、host、path、沒有 fragment；`parse_qsl(strict_parsing=True)` 解出的名稱是 `format` 加 `QUERY_NAMES` 的子序列、值與輸入相同）；`test_src7_ac1_the_defaults_leave_the_names_out`；`test_src7_ac1_the_default_opener_accepts_the_new_query_and_nothing_else`（替身的 `HTTPSConnection`：路徑與查詢逐字、只連 `CWA_HOST`、沒有 tunnel、連線關閉）；`test_src7_ac1_sixty_two_dates_are_accepted`；`test_cwa_probe.py::test_src7_ac[src7 ac1 parts sent as given]`（五個 `--request`：opener 收到的 URL 等於 `cwa._request_url` 的結果；摘要的 `request` 只多出給了的部分） | PASS |
| (1) | 不合語法的值在送出之前拒絕 | `test_src7_ac1_a_time_outside_its_form_is_refused_before_sending[54]`（`time_from`、`time_to` × 27 種：缺秒、空白代替 `T`、小寫 `t`、`Z`、`+08:00`、小數秒、少一位、不存在的日期與時刻（2/29、4/31、13 月、24 時、60 分、60 秒、0 年）、全形與阿拉伯數字、前後空白、換行、`&limit=1`、逗號、`#`、已編碼的 `%3A`）；`test_src7_ac1_a_time_that_is_not_exactly_a_string_is_refused_before_sending[10]`（`datetime`、int、bytes、tuple、會改變文字形式的 `str` 子類別）；`test_src7_ac1_time_from_later_than_time_to_is_refused_and_equal_is_accepted`；`test_src7_ac1_dates_outside_their_form_or_over_62_are_refused_before_sending[18]`（含 63 個日期、不存在的日期混在合法日期中）；`test_src7_ac1_dates_that_are_not_a_tuple_of_exact_strings_are_refused_before_sending[7]`；`test_src7_ac1_a_county_name_with_a_comma_or_a_control_character_is_refused_before_sending[15]`（SRC-1 的 `BAD_VALUES`）；`test_src7_ac1_county_names_that_are_not_a_tuple_of_strings_are_refused_before_sending[7]`；`test_src7_ac1_limit_and_offset_outside_their_range_or_type_are_refused_before_sending[17]`（`limit` 0、-1、10,001、10⁶、`True`、`False`、1.0、`"1"`、`int` 子類別、tuple；`offset` -1、-10⁶、`True`、`False`、0.0、`"0"`、`int` 子類別）；`test_src7_ac1_a_bad_value_among_good_ones_sends_nothing`。每一案：opener 的呼叫次數 0；例外的 `str`、`repr`、`args`、traceback 不含授權碼、URL 的片段與該值，沒有 `__cause__`，也沒有未抑制的 `__context__`。探測工具：`test_src7_ac[src7 ac1 bad parts refused]`（57 種 `--request`：順序錯、重複、大小寫不同的名稱、不在集合中的名稱（`endpoint`、`key`、`format`、`Authorization`）、空值、不是純十進位的數（`01`、`+1`、空白、`1_0`、全形、`1.0`、`-1`、`00`、`1e3`、阿拉伯數字、`0x1`）、超出範圍、時間與日期的各種錯誤、63 個日期、名稱中的逗號與控制字元：exit 2、送出 0 次、沒有摘要與原始檔、環境沒有被問、`.env` 沒有被讀、錯誤訊息不含該 `--request`）；`test_src7_ac[src7 ac1 values SRC-1 refuses send nothing]`（只有 SRC-1 的檢查會拒絕的值（不存在的日期與時刻、時間的先後、`limit=10001`）放在第三個請求：**送出 0 次**） | PASS |
| (1) | 授權碼仍只在 header | `test_src7_ac1_on_the_wire_the_key_is_still_only_in_the_authorization_line`（真實的 `http.client` 寫進記憶體 socket 的位元組：請求行逐字、header 恰為 `Host`、`Accept-Encoding`、`Authorization`，授權碼在全部位元組中恰出現一次，沒有輸出）；`each_new_parameter_has_its_url_form` 的每一案（header 恰為 `{"Authorization": FAKE_KEY}`；URL 與解碼後的 URL 都沒有它）；`test_src7_ac2_every_combination_writes_only_the_closed_names_in_order`；探測工具：`test_src7_ac[src7 ac1 a part holding the key refused]`（`CountyName` 是授權碼或其 URL 編碼：在送出之前拒絕）、`parts sent as given` 的 `assert_no_key_anywhere`（標準輸出、標準錯誤、摘要、原始檔名與內容） | PASS |
| (2) | 參數名稱是封閉的，沒有任意的鍵值 | `test_src7_ac2_fetch_takes_exactly_the_closed_set_of_keyword_parameters`（`fetch` 與 `_request_url` 的參數逐一列出、六個新參數都是 keyword-only 且預設 `None`／`()`、沒有 `*args`／`**kwargs`；`cwa.QUERY_NAMES`、`MAX_DATES = 62`、`MAX_LIMIT = 10000`）；`test_src7_ac2_any_other_keyword_is_refused_before_sending[21]`（`foo`、駝峰式的 `timeFrom`／`Date`／`CountyName`、`format`、`key`、`Authorization`、`endpoint`、`url`、`host`、`query`、`params`、`headers` 等：TypeError、沒有呼叫）；`test_src7_ac2_the_new_parameters_cannot_be_given_by_position`；`test_src7_ac2_every_combination_writes_only_the_closed_names_in_order`（六個參數的全部 64 種組合：查詢的名稱恰為 `format` 加上給了的那些，依 `QUERY_NAMES` 的順序）；探測工具：`test_src7_ac[src7 ac2 closed set of parts]`（`REQUEST_PARTS == cwa.QUERY_NAMES`）與 `bad parts refused` 中不在集合的名稱 | PASS |
| (3) | SRC-1、SRC-2 的既有測試全部通過 | `tests/test_sources_cwa.py` 的既有 169 個、`tests/test_cwa_probe.py` 的既有 88 個都通過。**既有測試的改動只有三處盤點型的斷言**，見 D-60-9 與 C-1：`test_ac5_there_is_no_endpoint_parameter` 的 `fetch` 參數清單加上六個新名稱；`EXPECTED_CALLS` 以 `|=` 加入新的 9 種呼叫（原集合的文字不變）；`MUTANTS["H1 an order of names not checked"]` 的突變點改為新的順序檢查（標籤、意圖與檢查函式不變，仍被抓到）。其他既有測試一字未改 | PASS |
| (4) | 允許集合是 `{__init__, fuel, cwa, road_events, forecast, dusk, stations}.py`，前四個斷言不變 | `tests/test_sources_fuel_val2.py::test_e9_ast_sources_package_imports_only_its_fuel_module`（commit `0a184d8`：只改第 1386 行的允許集合，DD-SRC-9；第 1382～1385 行的四個斷言原樣）。`forecast.py` 已由 SRC-4 在工作目錄中建立時也通過 | PASS |
| (5) | 沒有網路 | 兩個測試檔的 autouse `no_network`（`socket.socket`、`create_connection`、`getaddrinfo` 一律失敗）；`test_src7_ac5_runtime_no_environment_and_no_file_access_with_the_new_parameters`（替身生效期間以全部新參數經假 opener 與預設 opener（記憶體 socket）各一次、三種拒絕：沒有環境、檔案的存取，沒有輸出）；探測工具的每一次執行都經替身 opener | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `CwaClient.fetch(dataset_id, *, location_names=(), element_names=(), time_from=None, time_to=None, dates=(), county_names=(), limit=None, offset=None)` | 檢查 → 組 URL → 呼叫 opener 一次。不合格的輸入在送出之前拋出 TypeError／ValueError，訊息固定、不重複該值 |
| 查詢的寫法 | `format=JSON`，之後只寫給了的，依序 `locationName`、`elementName`、`timeFrom`、`timeTo`、`Date`、`CountyName`、`limit`、`offset`（`cwa.QUERY_NAMES`） |
| `time_from`、`time_to` | 恰為 `str`、`YYYY-MM-DDThh:mm:ss`（ASCII 數字，沒有時區與小數秒），是存在的日期與時刻；兩者都給時 `time_from ≤ time_to`；原樣寫出（`:` 不編碼） |
| `dates` | `str` 的 tuple，1～62 個，每個恰為 `str`、`YYYY-MM-DD`、存在的日期；以逗號連接 |
| `county_names` | 與 `location_names` 相同的規則與編碼（UTF-8 百分比編碼，逗號保持原樣） |
| `limit`、`offset` | 恰為 `int`（不接受 `bool` 與子類別）；`limit` 1～10,000，`offset` ≥ 0；以十進位寫出 |
| `probe.py --request` | `<dataset_id>[;locationName=…][;elementName=…][;timeFrom=…][;timeTo=…][;Date=…][;CountyName=…][;limit=…][;offset=…]`；依 `REQUEST_PARTS` 的順序、每個最多一次；數字是純十進位（`0` 或沒有前導 0）；新部分的值在送出任何請求之前以 SRC-1 的 `_request_url` 核對；摘要的 `request` 只多出給了的部分（`timeFrom`、`timeTo`、`Date`、`CountyName`、`limit`、`offset`） |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-60-1 | **參數的型別**：時間與日期是字串（不是 `datetime`／`date`），數是 `int` | §12.3 以字串的形式（`YYYY-MM-DDThh:mm:ss`、`YYYY-MM-DD`）定義值；SRC-1 的名稱也是字串的 tuple |
| D-60-2 | **恰為 `str`／`int`**（`type(x) is str` 等），拒絕子類別與 `bool` | 子類別可以改寫 `__str__`／`__radd__`，把其他文字寫進 URL（測試的 `StrSub`、`IntSub`；突變 H1-12～H1-14）。比 `isinstance` 嚴格，fail closed；SRC-1 的名稱檢查不變（它經 `quote(",".join(...))`，不受子類別影響） |
| D-60-3 | **時間與日期除了語法也核對存在**（`datetime.fromisoformat`／`date.fromisoformat`），錯誤改寫成固定訊息並 `from None` | 「不合語法」的較嚴格讀法：不存在的日期送出去只會得到空的或錯的回應；固定訊息使拒絕不重複值（AC(1) 與 SRC-1 AC(4) 的精神） |
| D-60-4 | **`time_from > time_to` 拒絕**，相等接受 | 相同格式的字串，字典序就是時間順序；倒過來的區間不可能是有意的請求。§12.3 沒有寫，屬 HOW 且只會更嚴格（C-2） |
| D-60-5 | **時間、日期、數字不做百分比編碼**（`:` 保持原樣）；名稱照 SRC-1 的方式編碼 | 檢查後的值只含 ASCII 數字、`-`、`T`、`:`，`:` 在查詢中合法（RFC 3986 的 pchar）；寫成氣象署文件常見的形式。是否被氣象署接受由 W-SRC-PROBE-2 核對（NOT VERIFIED） |
| D-60-6 | **`offset` 沒有上限**；探測工具的數字最多 16 位 | §12.3 只寫「非負整數」；探測工具的 16 位只是語法的界線 |
| D-60-7 | **`dates` 的重複不拒絕** | 與 SRC-1 的名稱一致（重複的名稱也不拒絕）；§12.3 沒有要求 |
| D-60-8 | **探測工具：順序是 `REQUEST_PARTS` 的固定順序、每個最多一次**；新部分的值在送出任何請求之前以 SRC-1 的 `_request_url(dataset_id, **query)` 核對（不送出），`locationName`／`elementName` 仍用探測工具原本的檢查 | 沿用 SRC-2 原本的規則（`locationName` 在 `elementName` 之前、各一次）並延伸到新部分。送出前的核對使「只有 SRC-1 會拒絕的值」（例如 2/29）不會在已送出前面的請求之後才使執行中斷（`values SRC-1 refuses send nothing`；突變「SRC-1's check skipped」）。只核對新部分，使 SRC-2 原本對名稱的檢查與它的突變證據維持原狀 |
| D-60-9 | **既有測試的三處盤點型斷言依新介面延伸**（第 5 節 AC(3)） | `fetch` 增加參數（§12.3 的範圍）必然改變「參數清單恰為…」與「模組的呼叫恰為…」這兩個盤點；探測工具的順序檢查改寫，使原突變點的文字不存在。三處都只延伸、不放寬：原有的名稱與呼叫都還在清單中，原突變的意圖與檢查不變且仍被抓到（C-1） |
| D-60-10 | **摘要的 `request` 只在給了時才加入新鍵** | 沒有新部分的請求摘要與 SRC-2 完全相同（既有的「恰有欄位」測試不變）；CL-SRC-10：請求的識別屬框架欄位 |
| D-60-11 | 探測工具從 `cwa` 匯入內部函式 `_request_url` | 它的說明就是「`fetch` 的檢查，不送出」；不在 `cwa.py` 新增公開 API（§12.3 沒有要求）。`_https_get` 仍不被探測工具使用（既有 AST 測試） |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 既有測試與新測試

- 改 `cwa.py` 之後、改測試之前：`tests/test_sources_cwa.py` 是 `2 failed, 167 passed`，失敗的正是兩個盤點型斷言（`test_ac5_there_is_no_endpoint_parameter`、`test_ac5_ast_no_environment_file_log_or_print_access`）。AST 的差異恰為 9 種新呼叫（`_DATE.fullmatch`、`_TIME.fullmatch`、`_check_count`、`_check_dates`、`_check_time`、`date.fromisoformat`、`datetime.fromisoformat`、`str`、`type`），沒有移除任何呼叫；沒有新的匯入（匯入的模組仍是原來的 10 個）。
- 改 `probe.py` 之後：`tests/test_cwa_probe.py` 只有兩個突變測試失敗——「order of names」（突變點的文字不存在）與「control characters allowed」（第一版把 `locationName`／`elementName` 也送進 SRC-1 的核對，使該突變成為等價突變）。後者以 D-60-8 的設計（只核對新部分）解決，**沒有改動該突變**；前者依 D-60-9 改突變點。
- 最後：`tests/test_sources_cwa.py` **`343 passed`**、`tests/test_cwa_probe.py` **`101 passed`**、`tests/test_sources_fuel_val2.py` 全數通過（三檔合計 `726 passed`，`-p no:cacheprovider`）。
- **`tmp_path` 的位置**（#56 的教訓）：兩個測試檔以 `--basetemp=<repo>/.pytest-src7-basetemp`（repo 之內）執行 `444 passed`，以 scratchpad 的 `--basetemp`（repo 之外）執行 `444 passed`；repo 之內的暫存資料夾在執行後刪除。
- 自己的檢查中發現並修正：探測工具的新突變「county names not checked by the probe」是等價突變（SRC-1 的核對會以 TypeError 拒絕），改為「county names not taken as a list of names」並以合法請求的檢查抓到；新增的 `AC_CHECKS.update` 不會進入既有 `test_ac` 的 parametrize（清單在定義時取值），改為另設 `test_src7_ac` 與 `test_src7_mutation_each_mutant_is_caught`，`AC_CHECKS.update` 保留，使既有的 `test_mutation_an_unchanged_copy_passes_every_check` 也在未突變的複本上跑新的檢查。

### 8.2 H-1 的突變證據

**`cwa.py`（scratchpad 的複本）**：腳本 `…/scratchpad/src60/mutate.py`（SHA-256 `7c5785fe37c79c341361ff85423e45c63a42e653fd2e082e378d0fdd6a9e90e9`）把 `src/moto_copilot/`、`tests/test_sources_cwa.py`、`tests/conftest.py`、它的合成 mock dataset 與 `pyproject.toml` 複製到 `…/scratchpad/src60/work/`，只在**複本**上逐一套用突變，以 `PYTHONPATH=<複本的 src>` 執行 `pytest -x -q tests/test_sources_cwa.py`，之後還原。核對：複本匯入的是複本的 `cwa.py`；未突變的複本 `343 passed`；結束時複本與主 checkout 的 `cwa.py` 都是 `655f82db801cfcda70e50d303f38b453f66031da64770ba309bd1687d57c902a`。**主 checkout 的檔從未被突變。** 結果：**27 個全部被抓到**（`mutation-results.json`，SHA-256 `90573bd31e91502ad49ccf7fc2a9188686e97b109b014aa665feb1bb79ab3dd5`）。其中 5 個（H1-01、02、05、06、17）在 `-x` 下先被 AST 的呼叫清單抓到；為確認行為的測試本身也抓得到，以 `recheck.py`（`020683728122256f6ae4ba0883e2a7c955613f3f90f4d856db3288028168ed1f`）不停在第一個失敗、並排除兩個盤點型測試重跑全部 27 個：**27 個全部仍被抓到**（每個 1～34 個失敗；未突變 `341 passed, 2 deselected`；`recheck-no-ast-results.json`，`5843e84235469eba27485f0e6e6fa3d2f7451c50f62d8acf08a8d7bef5435497`）。這些檔不進 git。

| # | 突變 | # | 突變 |
| --- | --- | --- | --- |
| H1-01 | 時間不檢查形式 | H1-15 | `timeFrom` 的名稱寫錯 |
| H1-02 | 不存在的時刻被接受 | H1-16 | `timeTo` 帶 `time_from` 的值 |
| H1-03 | `time_from` 晚於 `time_to` 被接受 | H1-17 | 日期以 `;` 連接 |
| H1-04 | 63 個日期被接受 | H1-18 | `offset` 沒有寫進查詢 |
| H1-05 | 日期不檢查形式 | H1-19 | `limit` 寫在 `CountyName` 之前 |
| H1-06 | 不存在的日期被接受 | H1-20 | `fetch` 丟掉 `limit` |
| H1-07 | 縣市名稱不檢查 | H1-21 | `fetch` 接受任意的關鍵字（`**extra`） |
| H1-08 | 縣市名稱不編碼 | H1-22 | 給了 `limit` 時授權碼也進 URL |
| H1-09 | `limit` 超過 10,000 被接受 | H1-23 | 拒絕的訊息重複該值 |
| H1-10 | `limit` 0 被接受 | H1-24 | 拒絕時連帶解析器的例外（沒有 `from None`） |
| H1-11 | 負的 `offset` 被接受 | H1-25 | 帶時區的時間被接受 |
| H1-12 | `bool` 或 `int` 子類別被接受 | H1-26 | 時間的 `:` 被編碼（URL 形式改變） |
| H1-13 | `str` 子類別被接受為時間 | H1-27 | 預設 opener 接受其他主機（SRC-1 的回歸） |
| H1-14 | `str` 子類別被接受為日期 | | |

**`probe.py`（`tmp_path` 的複本）**：`tests/test_cwa_probe.py` 的 `SRC7_MUTANTS`，沿用 SRC-2 的框架（每個突變寫到 `tmp_path` 的複本、載入、執行對應的檢查並斷言失敗）：**8 個全部被抓到**——SRC-1 的核對在送出前被略過（H-1）、非純十進位的數被接受、重複的部分被接受、任意的部分名稱被接受、新值沒有被掃描授權碼、新部分沒有傳給 `fetch`、縣市名稱沒有拆成清單（H-1）、摘要沒有記錄新部分（H-3）。既有的 43 個突變也都仍被抓到（含改了突變點的「order of names」）；`test_mutation_an_unchanged_copy_passes_every_check` 在未突變的複本上通過全部 45 個檢查（含 5 個新的）。

### 8.3 FM-6 與 E1 凍結（§5.0）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（工作目錄，含本 Ticket 的變更）：`code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` **完全相同**（16 個檔，`sources/` 不在其中）；`rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` 等於清單的值；`FM-20261120-01.json` 的 rule T 雜湊 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`；`manifest_violations` 是 `[]`。

### 8.4 主 checkout 的完整 pytest

- 主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；2026-11-28 11:44:40 開始、11:52:27 結束（+08:00）。當時 HEAD 是 `7710d4a`（含允許集合的 `0a184d8`），本 Ticket 的四個檔是工作目錄中的變更，內容與之後的實作 commit `6420b13` 相同（`cwa.py` 的 SHA-256 都是 `655f82db…902a`）。工作目錄中另有 SRC-4 未追蹤的檔（`src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`、`tests/fixtures/sources/forecast-synthetic-*.json`），也在這次執行中。
- 以前景指令啟動，180 秒後 harness 自動轉為背景；等到結束通知後才 commit。
- 結果：**`21 failed, 13909 passed in 464.82s`**，exit 1。輸出檔 `…/scratchpad/src60/full-pytest.txt`（SHA-256 `82ef1241f23d9993087a60e92abaa557ef10d45dc646a8a393657c0d8995861a`，不進 git）。
- **21 個失敗全部在 `tests/test_sources_forecast.py`**（SRC-4 進行中、未 commit 的檔；`grep` 失敗清單中不屬該檔的是 0 個）。依派工，只回報、不修正（C-5）。本 Ticket 的測試（`test_sources_cwa.py`、`test_cwa_probe.py`）與 `test_sources_fuel_val2.py` 都在 13,909 個通過的測試中；除了 SRC-4 的檔，沒有其他失敗。
- 沒有新增 xfail／skip；既有測試的改動只有 D-60-9 的三處。

### 8.5 範圍

- 允許集合的 commit 只有 `tests/test_sources_fuel_val2.py`；實作 commit 只有 `src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`、`experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`——都是 §12.3 列出的檔。本 worklog 在之後的 record-only commit。
- 換行：四個檔在工作目錄與 index 都是 LF（`git ls-files --eol`）。

### 8.6 H-1 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- diff 與新檔中沒有憑證值：只用合成的 `FAKE_KEY`；沒有讀 `.env`，沒有設定或印出任何真實的授權碼。
- 授權碼仍只在 `Authorization` header：opener 收到的參數、真實 `http.client` 寫出的位元組、64 種參數組合的 URL 都證明；新的值不能把授權碼帶進 URL（突變 H1-22）；探測工具在新部分含授權碼（原樣或 URL 編碼）時在送出之前拒絕。
- 端點與 URL 的決定（判定 3.1 第 2 項）：端點仍是常數、沒有端點參數；查詢的名稱是封閉的 8 個，`fetch` 沒有 `**kwargs`，任何其他名稱是 TypeError；值只能是檢查過的文字（`type is str／int`、固定的正規式、名稱的編碼），不能另加參數（`&`、`#`、`=` 都被拒絕或編碼）；預設 opener 對新 URL 仍只連 `CWA_HOST`。
- 例外不輸出憑證或值：每一個拒絕都以 `assert_refused_cleanly` 掃描（授權碼、URL 的片段、該值、例外鏈）。
- 付費呼叫：不涉及。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 未驗證：氣象署是否接受這些參數名稱與值的寫法（`timeFrom`、`timeTo`、`Date`、`CountyName`、`limit`、`offset`；`:` 不編碼）——§12.3 寫定名稱，DD-SRC-7 的 W-SRC-APIDOC 與 W-SRC-PROBE-2 核對，**NOT VERIFIED**。

### 8.7 用語、私有資料與外部活動

- 用語：沒有降雨機率、警特報、`ETA_safe`、百分位數、Google Maps 或折返的陳述；探測工具的 `STATEMENT`（含「降雨機率 ≥70% 的規則不是官方警特報」）沒有改動。合成的回覆沒有寫成氣象署的資料或任何實驗結果。
- 合成資料：沒有新增 fixture 檔；測試中的時間與日期是 2031、2032 年，地名只有公開的縣市名稱；沒有測站、座標、預報值、GPX 或騎乘資料。
- **沒有網路請求、沒有 API 或 LLM 呼叫、沒有 GitHub 的寫入**；沒有讀、列出或搜尋 `data/`，沒有讀 `.env`；搜尋都指定明確路徑。
- 執行了 `experiments/cwa_probe/probe.py --help` 一次（見 C-3）。

## 9. Audit status

Formal：每票 independent audit 必要（治理 §4；Bindings 第 5 節），H-1。尚未進行；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 中的檢查都是 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| ID | 內容 | 對象 |
| --- | --- | --- |
| C-1 | **[DA／Reviewer] AC(3)「既有測試全部通過」的讀法**：`fetch` 增加參數（§12.3 的範圍）使既有的兩個盤點型斷言（參數清單、模組的呼叫清單）不可能原樣通過；探測工具的順序檢查改寫，使一個既有突變的突變點文字不存在。三處都只延伸（D-60-9；原名稱與呼叫都保留、`EXPECTED_CALLS` 以 `|=` 加入、突變的標籤與檢查不變且仍被抓到），其他既有測試一字未改。本 Executor 認為這是 AC(3) 唯一可行的讀法（與 CL-SRC-1 修訂允許集合的情形同類），不改變結果，所以沒有停止；若 DA 認為需要明文，可以 CL 記錄 | DA（判讀）、Reviewer |
| C-2 | **[DA] §12.3 沒有寫、本 Executor 加上的較嚴格規則**：`time_from > time_to` 拒絕（D-60-4）、時間與日期必須存在（D-60-3）、恰為 `str`／`int`（D-60-2）、探測工具的數字必須是純十進位（D-60-8）。都是 fail closed、不放寬任何條款；若 W-SRC-PROBE-2 需要其中被拒絕的寫法，需要 CL | DA |
| C-3 | **偏離派工的一項**：為確認 `--help` 的文字可以顯示，在主 checkout 執行了一次 `PYTHONPATH=src .venv/Scripts/python.exe experiments/cwa_probe/probe.py --help`（exit 0），違反派工「不執行 `experiments/` 下既有的腳本」。影響：argparse 的 help 在 `run()` 的第一步就結束，在讀環境、`.env`、授權碼或建立 client 之前；沒有網路、沒有寫檔（輸出導到 `/dev/null`）。如實記錄，由 Orchestrator 判斷 | Orchestrator |
| C-4 | 參數名稱與值的寫法對氣象署是否有效 NOT VERIFIED（第 8.6 節最後一項）；由 W-SRC-APIDOC、W-SRC-PROBE-2 核對。不被接受時依 CL-SRC-8 停止並 route 至 DA，`cwa.py` 需要新的 Ticket 或 CL | W-SRC-APIDOC、W-SRC-PROBE-2 |
| C-5 | 並行：完整 pytest 的 21 個失敗全部在 SRC-4 未 commit 的 `tests/test_sources_forecast.py`（第 8.4 節）；本 Executor 沒有修改或 stage 它們。SRC-4 完成後，完整 pytest 需要在含兩者的狀態再確認一次 | Orchestrator、SRC-4 |

Remaining work：independent audit（R1）；之後依 §12.5 由 W-SRC-PROBE-2 使用本 Ticket 的參數。

## 11. Artifacts、commit 與最終驗證

| Commit | 內容 |
| --- | --- |
| `0a184d8` | `tests/test_sources_fuel_val2.py`：CL-SRC-1 的允許集合加入 `forecast.py`、`dusk.py`、`stations.py`（DD-SRC-9；AC(4)） |
| `6420b13` | `src/moto_copilot/sources/cwa.py`、`experiments/cwa_probe/probe.py`、`tests/test_sources_cwa.py`、`tests/test_cwa_probe.py`（4 個檔，631 行新增、35 行刪除） |
| 本 worklog 的 commit | `docs/governance/records/worklog/issue-60.md`（record-only） |

- 受審的狀態是 **`6420b13`**（BASE `776a851`；其間 `d99a137`、`7710d4a` 是 Orchestrator 的 record-only commit）。`git diff --name-only 7710d4a 6420b13` 只有上列 4 個檔。
- 最終驗證：第 8.1 節（三個相關測試檔 `726 passed`；`tmp_path` 在 repo 內外各 `444 passed`）、第 8.2 節（突變 27＋8 個全部被抓到）、第 8.3 節（FM-6 不變）、第 8.4 節（完整 pytest，失敗只在 SRC-4 的檔）。

## 12. 沒有做的事

- 沒有送出任何真實請求，沒有讀 `.env`，沒有網路、API、LLM 或 GitHub 呼叫。
- 沒有修改 `sources/__init__.py`、`fuel.py`、SRC-4 的檔、run record、Issue。
- 沒有 push、沒有開 PR、沒有在 `main` 上 commit。

## 13. 結案（P8）

依 Orchestrator 的 P8 指示（R1 PASS 之後）。本節只更新本 worklog；沒有改動任何程式、測試或其他紀錄。

### 13.1 Audit 的結果

| 項目 | 內容 |
| --- | --- |
| Record | `docs/governance/records/audit/issue-60-c1-r1.md`（commit `fd60b5b`；SHA-256 `045d3d6d04791a82c41addd9309e7817a6b86ecf0944b64304160edc0be1abe9`，工作目錄與 commit 中相同） |
| 種類 | Ticket independent audit，R1，cycle 1 |
| Reviewer | `primary_reviewer`：agy `gemini-4-neon-medium`（Medium）；conversation `91bfe135-9fca-4421-99b5-f5b1e5174365`；session 層級的 binding 由派工者核對（Run 7 事件 175），本 worklog 不自述 |
| 契約 | SPEC-SRC v2 §5.0、§11、§12（`cc88e6f`）與 §13 CL-SRC-13、CL-SRC-14（`92d5415`） |
| Verdict | **PASS**；blocking 0、non-blocking 0 |
| 獨立核對（record 第 2 節，摘要） | AC(1)～(5) 與 H-1（判定 3.1 第 2 項）逐項 PASS；CL-SRC-13：`git diff 776a851..6420b13` 中既有測試的改動只有三處盤點型斷言、原項目全部保留；CL-SRC-14：W-SRC-PROBE-2 所需的 `A-B0062-001` 2026-12-01～2027-01-31（62 個日期）與對應的 `timeFrom`／`timeTo` 都被 `cwa._request_url` 與 `probe.check_requests` 接受；Reviewer 在自己的複本上另做了突變 |

### 13.2 最終的受審 subject

- **`0a184d8`**：`tests/test_sources_fuel_val2.py` 的允許集合（CL-SRC-1 的單一斷言；DD-SRC-9）。
- **`6420b13`**：`src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`、`experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`。
- 之後 `a97305a` 與本節的 commit 只改本 worklog（record-only，Bindings 第 7 節）。`git diff --quiet 6420b13 fd60b5b -- src/moto_copilot/sources/cwa.py experiments/cwa_probe/probe.py tests/test_sources_cwa.py tests/test_cwa_probe.py tests/test_sources_fuel_val2.py` 成立：`6420b13` 之後沒有 SRC-7 的程式或測試變更。其間交錯的 SRC-4（`626c407`）、DA（`7519dff`、`92d5415`、`c0c6a1c`）與 run record 的 commits 不屬本 subject。
- 完整套件：第 8.4 節的 21 個失敗都在當時 SRC-4 未 commit 的檔；SRC-4 在 `626c407` commit 之後，派工者記錄的完整套件是 `13930 passed`（Run 7 事件 169）。`pt6061` 的完整套件（事件 175「待」）由派工者記錄，本 Executor 沒有再跑。

### 13.3 Concerns 的最後狀態

| ID | 最後狀態 | 依據 |
| --- | --- | --- |
| C-1 | **Closed — within contract**（AC(3) 的讀法：盤點型斷言隨範圍延伸，原項目不刪） | DA 的 CL-SRC-13（`92d5415`）；R1 核對完整 diff 並以突變佐證 |
| C-2 | **Closed — within contract**（更嚴格的 fail-closed 拒絕；不阻擋 W-SRC-PROBE-2） | DA 的 CL-SRC-14（`92d5415`）；R1 獨立驗證 62 個日期與時間區間被接受 |
| C-3 | **Closed — procedural deviation, no security impact**（`probe.py --help` 一次） | Orchestrator 記於 Run 7 事件 164；R1 獨立核對 `run()` 的第一步即結束，在讀環境、`.env`、授權碼、建立 client、網路與寫檔之前，同意不另立 finding |
| C-4 | **Open — tracked item（NOT VERIFIED）**，見第 13.4 節 | R1 判為 within contract（record 第 6 節 NOT VERIFIED） |
| C-5 | **Closed — external to the #60 subject** | SRC-4 commit `626c407` 後完整套件 `13930 passed`（Run 7 事件 169）；R1 同此判斷 |

### 13.4 交接的 tracked item

| ID | 內容 | 核對的時點與 owner |
| --- | --- | --- |
| **C-4** | 氣象署是否接受新參數的名稱（`timeFrom`、`timeTo`、`Date`、`CountyName`、`limit`、`offset`），以及 `timeFrom`／`timeTo` 的值中 `:` 不做百分比編碼的寫法（D-60-5）。本 Ticket 沒有網路，**NOT VERIFIED** | **W-SRC-APIDOC**（API 文件中的參數名稱與形式）與 **W-SRC-PROBE-2**（真實請求）核對。文件的形式與 §12.3 不同、或請求不被接受時，依 CL-SRC-8、CL-SRC-14 停止並 route 至 Design Authority；`cwa.py` 的修改需要新的 Ticket 或 CL |

### 13.5 Binding 與紀錄

- 本節由同一個 Executor assignment 續接（agentId `a937219d96e71b865`）。自我觀測：該 agent 的 `.jsonl` 在寫本節時是 {(`claude-opus-5-5`, `high`): 125 則}，只有一個元素；正式核對以派工者為準（Run 7 事件 175 記為單一值）。
- 沒有使用 bounded assignment，沒有 escalation 或替代。
- 本節沒有網路、API、LLM 或 GitHub 呼叫；沒有讀 `data/` 或 `.env`；沒有執行任何腳本。
