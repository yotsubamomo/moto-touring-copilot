# Audit record — Issue #52（E2-6）：A1、A2 的執行與任務說明（R1，cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`，含 §5 DA 決定 GR-1～GR-5／EA-1～EA-3／RN-6～RN-8／DD-E2-4／DD-E2-5、§6.0、§6.6、§14 CL-E2-1～CL-E2-16，特別是 CL-E2-11（E2-6 AC(10)）、CL-E2-15（兩階段凍結）、CL-E2-16（E2-6 AC(11)））→ GitHub Issue #52（body UTF-8 SHA-256 `db292f54a6b6b1da2583fb3227e5f81b6bb99540f6e67550be43d48ced2dcd65`，與 `run-20261127-oc1-run7.md` §4 一致）；並含 DA decision records：`decision-20261127-issue50-rs-qda.md`、`decision-20261127-e2-aq-answers-qda.md`、`decision-20261120-e1-freeze-preparation.md`（§1.2 FM-6）、`decision-20261117-high-risk-categories.md`（§3～§5） |
| 受審 Subject | Worktree `ag52r1`，detached HEAD `2e829d1211c9a14f8ad0459f8d75bb9d05e131cc`（`2e829d1`）；BASE `169cf9c`；受審實作 commit **`cf9b48e`**（新增 `experiments/e2/prompts.py`、`experiments/e2/transport.py`、`experiments/e2/tools.py`、`experiments/e2/groups.py`、`tests/test_e2_groups.py`；無新 fixture）；`0fbcbf5` 僅新增 worklog `docs/governance/records/worklog/issue-52.md`（其餘介於 `169cf9c..2e829d1` 之並行 Ticket 與治理紀錄 commit 非本次受審物） |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**不是** Spec Integration Audit） |
| 角色 | Primary Independent Reviewer（`primary_reviewer`，agy） |
| 高風險類別 | **H-1**（新增付費 API 的呼叫點、端點、額度控制，判定 3.1 第 2、4 項）、**H-2**（送給語言模型的內容與工具輸出，判定 3.2 第 3 項）、**H-3**（E2 的提示與設定，判定 3.3 第 2 項） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 77 |
| 日期 | 2026-11-27（`+08:00`） |

---

## 1. Assurance（Bindings 第 5 節）

### (a) Context Independence 四項性質

1. **獨立啟動（Fresh context）**：本審查以 `--new-project` 啟動全新 agy 對話，與 Executor（`a8dda8baf88c91470`）無任何共用對話歷史或上下文；在獨立 git worktree `ag52r1` 內執行。
2. **依原始證據獨立判斷**：所有結論均由本審查者直接閱讀契約、產品傳輸／額度／隱私原始碼、四個受審模組與測試、`git diff`、`git show 222666a:DESIGN.md`，並親手執行目標測試、FM-6 指紋、`-I` 隔離匯入與獨立突變測試得出，未以 Executor worklog 之敘述代替證據。
3. **不修改受審物**：除自寫本 audit record（`docs/governance/records/audit/issue-52-c1-r1.md`）外，未修改、stage 或 commit 任何追蹤檔案；獨立突變測試與 pytest `--basetemp` 均在本審查者自用的 agy scratch 目錄執行。
4. **角色與派工機制**：依 Bindings m8（`run-20261127-oc1-run7.md` 事件 30 生效），agy 為首選 `primary_reviewer`。本次派工記於 `run-20261127-oc1-run7.md` 事件 77；**本次派工之 binding 證據由派工者於本審查回報後依 Bindings §3.3 (3) 核對並記入 run record，本審查者不自述 binding（見第 7 節 NOT VERIFIED）**。

### (b) Model Diversity

- **Executor**：`claude-opus-5-5` / `high`（依據 `run-20261127-oc1-run7.md` 事件 63、75；agentId `a8dda8baf88c91470`；派工者已完成 binding 核對，觀測 158 則全數符合）。
- **Primary Independent Reviewer（本審查）**：agy Gemini 4 Neon (Medium)。
- **判定**：實際使用不同供應商與模型家族；惟本次 agy session 之 binding 證據尚待派工者事後核對，於核對完成前 **no model diversity claim**（不自行宣稱已確立 model diversity）。

---

## 2. 範圍與變更核對

| 核對項目 | 指令與證據 | 結果 |
| --- | --- | --- |
| HEAD 與 commit 歷史 | `git rev-parse HEAD` → `2e829d1211c9a14f8ad0459f8d75bb9d05e131cc`；`git log --oneline 169cf9c..2e829d1` 確認實作 commit `cf9b48e` 與 worklog commit `0fbcbf5` | PASS |
| 受審實作 commit 檔案清單（E-8） | `git show --name-only --pretty=format: cf9b48e` 恰為 5 檔：`experiments/e2/groups.py`、`experiments/e2/prompts.py`、`experiments/e2/tools.py`、`experiments/e2/transport.py`、`tests/test_e2_groups.py`（無新增 fixture 檔） | PASS |
| Worklog commit 檔案清單 | `git show --name-only --pretty=format: 0fbcbf5` 恰為 1 檔：`docs/governance/records/worklog/issue-52.md` | PASS |
| 不得修改位置 | `git diff --name-only 169cf9c..2e829d1 -- src app experiments/e1_lite experiments/freeze DESIGN.md README.md pyproject.toml .gitignore CLAUDE.md AGENTS.md .claude experiments/e2/ANALYSIS_PLAN.md experiments/e2/bank.py experiments/e2/oracle.py experiments/e2/manifest.py experiments/e2/freeze_e2.py tests/fixtures/e2` → `''`（空） | PASS |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` → `Lines: 0` | PASS |
| Worktree 乾淨狀態（寫入本紀錄前） | `git status --short` → 無輸出 | PASS |

---

## 3. 獨立執行之檢查與結果

### 3.1 目標測試（前景執行）

依派工工具使用說明（Run 6 事件 35／Run 7 事件 23 觀測完整 pytest 在 agy shell 會停住，且 `.venv/tmp` 建目錄遇 `PermissionError`），僅執行本 Ticket 目標測試，全程前景執行，並傳入 `-p no:cacheprovider --basetemp=<agy scratch dir>`：

1. `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pytest_t1 tests/test_e2_groups.py`
   - 結果：**`132 passed in 4.42s`**（exit 0）。
2. `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>/pytest_t2 tests/test_e2_groups.py`
   - 結果：**`132 passed in 3.86s`**（exit 0；無任何 xfail、xpass、skip）。
3. 靜態掃描 `tests/test_e2_groups.py` 之 `xfail`、`pytest.mark.skip`、`pytest.skip`：
   - 結果：`XFAIL_SKIP_HITS: []`（0 筆）。
4. **完整測試套件（full suite）**：依派工說明未於本 session 執行（NOT RUN by Reviewer，見第 7 節），由派工者於獨立 worktree 補充並記入 run record。

### 3.2 FM-6 與 E1 凍結不變核對

以 worktree 內 `python` 呼叫 `moto_copilot.contracts.freeze_manifest` 核對 `experiments/freeze/FM-20261120-01.json`：

- `FM6_VIOLATIONS`: `[]`
- `FM6_CODE_MATCH`: `True`（`count: 16`）
- `FM6_PLAN_MATCH`: `True`（`experiments/e1_lite/ANALYSIS_PLAN.md` 規則 T 雜湊與 E1 清單一致）
- `FM6_MANIFEST_SHA`: `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`

### 3.3 全新 `-I` 隔離匯入（DD-E2-5、H-1）

以 `python -I -c` 僅將 `src/` 與 `experiments/e2/` 加入 `sys.path` 逐一與合併匯入四個模組，檢查 `sys.modules`：

| 匯入模組 | `anthropic`／HTTP client（`httpx`、`requests`、`urllib3`、`http.client`、`aiohttp`） | 載入之 `moto_copilot.*` 模組 |
| --- | --- | --- |
| `prompts` | `[]` | `[]`（純標準函式庫） |
| `groups` | `[]` | `contracts.*`、`plan.*`、`planner.{form,guard,llm.{budget,privacy,transport}}`（無 `tools`、`pace`、`sources`、`routing`、`routes`、`validator`） |
| `transport` | `[]` | `contracts.*`、`plan.*`、`planner.{form,guard,llm.{budget,transport}}`（`anthropic` 僅於 `_sdk_client` 內匯入） |
| `tools` | `[]` | `contracts.*`、`pace.table`、`plan.*`、`planner.{form,guard,profile,types}`、`sources.fuel`（無 `validator`、`planner.{evaluate,replan,assemble,run}`） |
| 四者合併 | `[]` | 上述之聯集；無 `anthropic`、無 HTTP client、無 `validator` |

### 3.4 TI 原文逐字比對（`git show 222666a:DESIGN.md` §4.2）

自 `git show 222666a:DESIGN.md` 擷取 `### 4.2 驗證規則` 至 `### 4.3` 之前，去除恰好兩則 `（2026-11-26 的現況註記：…）`（規則 5 列與規則 2 第 1 項）後，比對 `prompts.TI_SEGMENTS` 共 7 段：

- `REMOVED_NOTES_COUNT: 2`
- `TI_SEG[0]`（744 字元）～`TI_SEG[6]`（552 字元）：**7 / 7 皆為清理後 §4.2 原文之精確子字串（`True`）**。
- 段落邊界評估見第 6 節 C-1 與第 7 節 `RS-52-01`。

### 3.5 獨立突變測試（於 agy scratch 暫存複本執行）

將 `experiments/e2/`、`tests/test_e2_groups.py`、`tests/fixtures/` 複製至本審查者 scratch 目錄（不改動 worktree），對四個模組植入 14 項目標突變並執行 `pytest -q -x`：

| 突變 ID | 目標與植入缺陷 | 結果 |
| --- | --- | --- |
| `M01_ti_separator_changed` | `prompts.py`：`SYSTEM_SEPARATOR` 改為 `"\n\n---\n\n"` | SURVIVED (`rc=0`)（註：GR-3 僅要求三組使用同一固定分隔行，測試以 `P.SYSTEM_SEPARATOR` 驗證三組一致，非缺陷） |
| `M02_prompts_mentions_tool` | `prompts.py`：`A2_SYSTEM` 開頭加入 `get_route_catalog` | KILLED (`rc=1`) |
| `M03_schema_allows_no_answer_kind` | `prompts.py`：`EA1_OUTPUT_SCHEMA` 允許 `no_answer_kind` 為字串 | KILLED (`rc=1`) |
| `M04_transport_no_endpoint_check` | `transport.py`：停用 `_product._endpoint_allowed()` | KILLED (`rc=1`) |
| `M05_transport_tool_choice_any` | `transport.py`：`TOOL_CHOICE` 改為 `{"type": "any"}` | KILLED (`rc=1`) |
| `M06_transport_skip_budget_reserve` | `transport.py`：跳過 `self._ledger.reserve(worst)` | KILLED (`rc=1`) |
| `M07_transport_retry_1` | `transport.py`：`max_retries` 改為 `1` | KILLED (`rc=1`) |
| `M08_groups_a2_limit_11` | `groups.py`：`A2_MAX_MODEL_CALLS` 改為 `11` | KILLED (`rc=1`) |
| `M09_groups_refusal_as_invalid` | `groups.py`：API `refusal` 改映射為 `no_answer` (`invalid_output`) | KILLED (`rc=1`) |
| `M10_groups_skip_privacy_a2_tool_out` | `groups.py`：停用工具輸出之 `_check_object(content)` | KILLED (`rc=1`) |
| `M11_groups_skip_privacy_a1` | `groups.py`：停用 A1 之 `_check_texts(system, user_text)` | KILLED (`rc=1`) |
| `M12_tools_leak_coord_in_t1` | `tools.py`：T1 輸出加入 `end_lat` | KILLED (`rc=1`) |
| `M13_tools_floor_arrival_eta` | `tools.py`：T2 抵達時刻改用 `_floor_minute` | KILLED (`rc=1`) |
| `M14_tools_ceil_dusk` | `tools.py`：T3 民用暮光終改用 `_ceil_minute` | **SURVIVED (`rc=0`)**（見 Low `R1-52-01`） |

**12 / 14 突變被捕捉（KILLED）**；`M01` 屬契約空間內之預期行為；`M14` 暴露 T3 民用暮光終次分鐘捨去缺乏測試案例（實作 `tools.py` L272 正確，記為 Low non-blocking `R1-52-01`）。暫存複本已於執行後移除。

---

## 4. AC(1)～(11) 逐條核對（含 CL-E2-11、CL-E2-16）

| AC | 契約要求 | 原始碼與測試核對證據 | 判定 |
| --- | --- | --- | --- |
| AC(1) | TI 與 `DESIGN.md`（`222666a`）§4.2 對應段落逐字相同（去現況註記，以固定期望文字比較），不含題目資訊或工具數值；三組 system 中 TI 位置與分隔行相同（A3 以包裝 transport 證明） | `prompts.py` L56-122；`transport.py` L276-302；`test_e2_groups.py` L304-439；獨立 `git show 222666a:DESIGN.md` 比對 7/7 段逐字吻合（段落邊界見 `RS-52-01`） | PASS（段落邊界送 DA `RS-52-01`） |
| AC(2) | A1 請求沒有 `tools`；A1 路徑不匯入 `tools.py`、`pace`、`sources`、`routing`、`routes`（AST） | `groups.py` L54-70、L243-260；`prompts.py` L37-41；`test_e2_groups.py` L471-521；獨立 `-I` 匯入確認 | PASS |
| AC(3) | A2 工具定義恰為 T1～T6；工具輸出不含座標、折線、檔名或騎乘日期時間（`outgoing_problem` 與鍵檢查）；A2 路徑不匯入 `validator`，不呼叫 `planner` 的 `evaluate`、`replan`、`assemble`（AST） | `tools.py` L60-80、L131-150、L254-406；`test_e2_groups.py` L525-749；獨立 `-I` 匯入與突變 `M12`、`M13` KILLED（T3 次分鐘捨去覆蓋缺口記為 Low `R1-52-01`） | PASS（附 Low `R1-52-01`） |
| AC(4) | 三組請求參數 `model`、`effort`、`max_tokens` 相同，無 `thinking`、取樣參數、停止序列、fallback；A2 `tool_choice` 為 `auto` | `transport.py` L54-71、L86、L117-127；`test_e2_groups.py` L753-780；突變 `M05`、`M07` KILLED | PASS |
| AC(5) | A2 第 11 次模型呼叫前停止，結果為 `no_answer`（`turn_limit`） | `groups.py` L84、L284-315（第 10 次回覆仍要求工具時不執行工具直接跳出並回傳 `turn_limit`）；`test_e2_groups.py` L784-815；突變 `M08` KILLED | PASS |
| AC(6) | EA-2：合法 JSON 為 `plan` 或 `refusal`；不合法 JSON、schema 不符、`max_tokens` 為 `no_answer` 對應子類；API `refusal` 為 `refusal`（`model_refusal`）；基礎設施失敗拋停止例外 | `groups.py` L91-108、L179-214、L243-315；`transport.py` L89、L243-274；`test_e2_groups.py` L819-913；突變 `M09` KILLED（schema 不符為 `invalid_output` 驗證見 C-2） | PASS |
| AC(7) | 帳本：A1、A2、A3 用同一 `SpendAuthorization` 共用總額；總額＋最壞情況超過上限時不送出（client 計數 0） | `transport.py` L166-238、L304-316；`test_e2_groups.py` L948-1021；突變 `M06` KILLED | PASS |
| AC(8) | `ANTHROPIC_BASE_URL` 指向其他主機時不建立 client | `transport.py` L184-198、L213-217（呼叫 `_product._endpoint_allowed()` 與 `_product._client_endpoint_ok()`）；`test_e2_groups.py` L1025-1050；突變 `M04` KILLED | PASS |
| AC(9) | 全部只用腳本化 client，沒有網路 | `test_e2_groups.py` L108-139（autouse `no_network_no_llm` 封鎖 socket 並以計數假模組取代 `anthropic`）、L1054-1097；`transport.py` L111-114（`anthropic` 僅於 `_sdk_client` 內匯入）；獨立 `-I` 匯入確認 | PASS |
| AC(10) CL-E2-11 | A1、A2 每一個 EA-1（加上 `group`、`status_origin`）通過 `oracle.ea1_violations`；API `refusal` → `model_refusal` 空欄位；不合法 JSON／schema 不符／`max_tokens`／`turn_limit` → `no_answer` 空欄位；JSON 宣告拒答 `no_answer_kind = null`；schema 的 `rule_results` 四鍵必填 | `prompts.py` L126-171；`groups.py` L118-136、L179-214；`test_e2_groups.py` L831-944；突變 `M03` KILLED | PASS |
| AC(11) CL-E2-16 | A1、A2 system 文字與 TI 不列舉個別工具名稱或數目；工具僅經 API `tools` 參數；`prompts.py` 不出現 T1～T6 任一工具名稱；之後加入 T7、T8 不須修改 `prompts.py` | `prompts.py` 全文確認無任一 T1～T6 名稱或工具數目；`test_e2_groups.py` L443-467；突變 `M02` KILLED（`A2_SYSTEM` L208 列舉 6 項資料領域之輕微措辭觀察記為 Low `R1-52-02`） | PASS（附 Low `R1-52-02`） |

---

## 5. 高風險類別 H-1、H-2、H-3 最低核對（`decision-20261117-high-risk-categories.md` §5）

### 5.1 H-1（憑證、機密與付費呼叫）
- **無憑證與無 `.env` 讀取**：受審 5 檔中無憑證值，無讀取 `.env` 或印出 `ANTHROPIC_API_KEY` 之程式；`test_rn8_the_trace_holds_requests_replies_and_tool_calls_and_no_secret` 驗證 trace 不含金鑰樣式或授權 header；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0。
- **無網路與 `anthropic` 延遲匯入**：測試路徑全程封鎖 socket 並以計數假模組取代 `anthropic`（計數 0）；`anthropic` 僅於 `transport.py` L113 `_sdk_client` 函式內匯入，全新 `-I` 匯入四個模組不載入 `anthropic` 或任何 HTTP client。
- **端點固定、無重試、無 fallback**：`transport.py` 固定使用產品常數 `API_URL = "https://api.anthropic.com"`、`MAX_RETRIES = 0`、`TIMEOUT_S = 120.0`，每次呼叫前檢查 `ANTHROPIC_BASE_URL`（`_product._endpoint_allowed()`）、建立與重用 client 時檢查 `client.base_url`（`_product._client_endpoint_ok()`），無重試、無 fallback。
- **額度控制**：`ToolTransport` 強制要求 `SpendAuthorization`，共用產品 `ledger_for(authorization)` 帳本；每次呼叫前以 `worst_case_usd(system, _sent_text(messages, tools))` 在帳本鎖下保留，超出即回傳 `TransportFailure("budget")` 且不送出；`try/finally` 保證每條失敗或成功路徑皆結束保留（`in_flight = 0`）。測試僅將 `SpendAuthorization` 與假 `client_factory` 搭配，無任何能送出真實請求之物件。
- **未驗證項目**：最壞情況 256 token 保留是否涵蓋 Anthropic API 針對工具定義額外加入之輸入 token（NOT VERIFIED，見 C-5 與第 7 節）。

### 5.2 H-2（私有騎乘資料與位置、送往第三方之內容）
- **私有資料閘門**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0；測試資料全部來自 E2-2 合成 fixture（0°N 0°E 附近座標、虛構站名「合成加油站甲」等）與測試檔內手寫合成配速表（`T901`、`T902`）及腳本化回應。
- **送出前隱私檢查**：`groups.py` L248、L280-281、L266 在送出前以產品 `planner.llm.privacy`（`text_problem`、`serialized_problem`、`outgoing_problem`）檢查 system、user 文字、工具定義與每一個工具輸出；不通過時拋出 `GroupStop("privacy_block")` 且不送出（突變 `M10`、`M11` KILLED）。
- **工具輸出不含私密欄位**：`tools.py` 僅輸出距離（公里三位小數）、類別、檢查點代號與名稱、規劃日期之時刻、油量與路況事件，不含座標、折線、檔名、路徑、`station_ref`、`trip_id` 或騎乘日期時間（12 題 × 10 種呼叫 = 120 個輸出驗證通過；突變 `M12` KILLED）。

### 5.3 H-3（E2 的提示與設定、實驗誠信）
- **TI 逐字轉寫**：7 段內容與 `git show 222666a:DESIGN.md` §4.2（去兩則現況註記後）逐字相同，不含題目答案或工具數值；三組以同一分隔行與位置附加 TI（段落邊界確認見 `RS-52-01`）。
- **設定一致性與凍結紀律**：`MODEL`、`MAX_TOKENS`、`EFFORT`、`A2_MAX_MODEL_CALLS` 與 `manifest.SETTINGS` 及產品常數完全一致；`prompts.py` 不含 T1～T6 名稱，後續加入 T7／T8 不須修改 `prompts.py`（AC(11)）。
- **用語規則（E-7）**：四個模組與測試檔均遵守用語規則——不將保守估計稱為 P90 或百分位數（僅於禁止句出現）、不將 PoP ≥ 70% 稱為官方警特報、不與 Google Maps 比較、明寫 10 次上限為 MVP 設定未經驗證、明寫腳本化回應非真實模型行為且非 E2 結果。

---

## 6. Executor Concerns（C-1～C-11）評估

| 項目 | 判定 | 審查依據 |
| --- | --- | --- |
| **C-1**（TI 的段落邊界） | **Design Authority routing signal（`RS-52-01`，須於 12/5 凍結前處理）；非 blocking finding** | **契約未精確固定段落邊界**：SPEC-E2 GR-2 列舉概念項目（「規則表中規則 1–5 的 PASS 與 UNKNOWN 條件、計畫狀態表、規則 2 的第 1–6 項與規則 3 的分類與範圍」，去現況註記），未逐段指明是否納入：(a) 規則 2、3 的引導句（現行納入）；(b) 計畫狀態表前的「由 Validator 決定」一句與「符號」「期限」兩段（現行不納入）；(c) 規則 3 的「預報的時段與鄉鎮」條列（注意 SPEC-E2 §2 引用表列有「規則 3 的分類、範圍與鄉鎮的規則」，GR-2 則寫「規則 3 的分類與範圍」，現行不納入）。Executor 的 7 段選取合理且逐字忠於 `222666a` 原文；但因 `prompts.py`（含 `TI`）於 12/5 第一階段凍結後不得修改（CL-E2-15 (2)、CL-E2-16 (2)），須由 **Design Authority** 於 12/5 前裁決確認現行 7 段或指定調整邊界 |
| **C-2**（schema 不符分類為 `invalid_output`） | **Within contract** | 核對產品 `src/moto_copilot/planner/llm/steps.py` L22-25（LM-2），JSON 解析失敗與 schema 不符均歸 `invalid_output`；`output_validation_error` 屬 A3 規則 5／V-9 關卡，A1／A2 無此關卡。符合 AC(6) 與 CL-E2-11 (c) |
| **C-3**（`privacy_block` 不在 RN-6 清單） | **Within contract（交接 E2-7）** | GR-5 要求送出前隱私檢查，失敗時以 `GroupStop("privacy_block")` 停止且不送出符合 fail-closed 原則；E2-7 的 Runner 須捕捉並決定其與 RN-6／`metrics.STOP_REASONS`（如 `frozen_defect`）之對應 |
| **C-4**（重用產品 transport 兩個底線函式） | **Within contract** | 重用 `_product._endpoint_allowed` 與 `_product._client_endpoint_ok` 避免複製端點規則造成分歧；`src/` 在 EF-6 範圍內，若日後改名將被測試立即捕捉 |
| **C-5**（最壞情況預估是否涵蓋 API 工具定義額外輸入） | **NOT VERIFIED（required authority = acceptor）** | `transport.py` 已計入 `messages`、`tools`、`tool_choice` JSON 之 UTF-8 位元組＋256 保留 token，且帳本受 CL-PLN-19 第 2 點保護（超估即停帳本）；實際 API 額外開銷須於 Pilot（`W-E2-PILOT`）驗證 |
| **C-6**（未以真實模型測試工具與提示） | **NOT VERIFIED（required authority = acceptor）** | 屬 §6.6 明確排除項目（Pilot BLOCKED）；程式說明與測試均如實揭露 |
| **C-7**（§6.0 字面 vs AC(7)/(8) 測試中建立 `SpendAuthorization`） | **Within contract** | 測試僅將 `SpendAuthorization` 與假 `client_factory` 搭配，並有 autouse socket 封鎖與假 `anthropic` 模組計數器（0），未建立任何可送出請求之物件，滿足 AC(7)、AC(8) 與 H-1 |
| **C-8**（未自 GitHub 讀回 Issue #52） | **Within contract** | 派工禁止網路與 GitHub；派工 pack 附 Issue #52 原文且 UTF-8 SHA-256 與 run record §4 一致 |
| **C-9**（A2 既有 assistant 回覆不再做隱私檢查） | **Within contract** | API 工具迴圈要求原樣回傳 `assistant` content（含不透明 `thinking` signature）；所有我方輸入（system、user、工具定義、工具輸出）均於送出前完成隱私檢查 |
| **C-10**（`prompts.py` 屬 12/5 第一階段凍結） | **資訊確認（與 `RS-52-01` 連動）** | 任何由 `RS-52-01`（或 `R1-52-02`）引發之 `prompts.py` 修改均須於 12/5 前完成 |
| **C-11**（給 E2-7 之介面交接） | **資訊確認（交接 E2-7）** | 介面完整清楚；E2-7 並須一併處理 C-3 之 `privacy_block` 對應 |

---

## 7. Findings、Routing Signals 與 NOT VERIFIED

### Blocking Findings
- **無（0 件）。**

### Design Authority Routing Signals（非 blocking finding）

| ID | 事項與具體 Ambiguity | 契約依據 | Required authority |
| --- | --- | --- | --- |
| **RS-52-01** | **TI（`prompts.TI_SEGMENTS`）自 `DESIGN.md`（`222666a`）§4.2 摘錄之確切段落邊界（C-1）**：GR-2 僅以概念名稱指定轉寫範圍，未明定規則 2／3 引導句、計畫狀態表前一句、「符號」與「期限」段、以及規則 3「預報的時段與鄉鎮」條列（SPEC-E2 §2 與 GR-2 措辭略有差異）是否納入。因 `prompts.py` 將於 12/5 第一階段永久凍結（CL-E2-15 (2)、CL-E2-16 (2)），請 DA 於 12/5 前確認現行 7 段邊界（`prompts.py` L62-106）為定案，或裁定調整範圍 | SPEC-E2 §2、§5.2 GR-2、§6.6 AC(1)、§14 CL-E2-15 (2)、CL-E2-16 (2) | **Design Authority**（須於 12/5 第一階段凍結前） |

### Non-blocking Findings（2 件，皆為 Low）

| ID | Severity / Blocking | 證據 | 契約依據 | 所需修正與 Disposition / Owner |
| --- | --- | --- | --- | --- |
| **R1-52-01** | **Low**（non-blocking） | `tests/test_e2_groups.py` L662-672 `test_ac3_t3_t4_t6_give_the_tl_inputs` 所測之 `DB-02` 民用暮光終為整分（`17:30:00+08:00`），未涵蓋含非零秒數（如 `17:30:45+08:00`）之案例；本審查獨立突變 `M14_tools_ceil_dusk` 將 `experiments/e2/tools.py` L272 `_floor_minute(dusk)` 改為 `_ceil_minute(dusk)` 後，目標測試 `132 passed` 存活（`rc=0`）。實作本身（`tools.py` L272 `_floor_minute(dusk)` 與 L283 `_ceil_minute`/`_floor_minute`）完全正確 | SPEC-E2 §6.6 AC(3)、D-52-10 | **Required fix**：於 `tests/test_e2_groups.py` 補一筆具非零秒數之 `DuskInput`（及 `StationInputs` 營業時間）測試案例，驗證暮光終與結束營業捨去、開始營業進位。<br>**Disposition**：本 cycle 保留不延長 cycle（實作無缺陷，僅邊界測試覆蓋缺口）；於日後經授權之測試維護時補上。<br>**Owner**：Executor／Orchestrator |
| **R1-52-02** | **Low**（non-blocking） | `experiments/e2/prompts.py` L208 `A2_SYSTEM` 寫「取得路線、時間、日照、加油站、油量與路況的資料與計算結果」——雖不含任何工具名稱或數目、完全符合 AC(11)（CL-E2-16 (3)）之字面與測試要求，且加入 T7（天氣）、T8（知識庫）時工具仍由 API `tools` 參數提供、不致無法運作；但該句僅列舉 v1 之 6 項領域而未涵蓋天氣與知識庫，而 `prompts.py` 將於 12/5 凍結 | SPEC-E2 §14 CL-E2-16 (2)、(3)、E2-6 AC(11) | **Required fix**：（選用）若 DA 因 `RS-52-01` 於 12/5 前開啟 `prompts.py` 調整，可順帶將該句改為不列舉領域之一般化敘述（如「取得行程規劃所需的資料與計算結果」）；若未開啟則維持現狀不影響功能。<br>**Disposition**：本 cycle 保留不延長 cycle；交由 DA 處理 `RS-52-01` 時一併評估。<br>**Owner**：Design Authority／Orchestrator |

### NOT VERIFIED

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 agy R1 派工之 binding 證據 | 依 Bindings §3.3 (3) 與派工說明，由派工者於本審查回報後核對 session log 並記入 run record；本審查者不自述 binding | Orchestrator（dispatcher） |
| 完整 repository pytest 套件於 `2e829d1` 之執行 | 依派工工具說明（Run 6 事件 35／Run 7 事件 23：完整套件於 agy shell 會停住），本審查者僅於前景執行目標測試 `tests/test_e2_groups.py`（132 passed）；完整套件結果由派工者於獨立 worktree 補充並記入 run record | Orchestrator（dispatcher） |
| 最壞情況預估是否涵蓋 Anthropic API 對工具定義之額外輸入 token（C-5），以及真實模型下提示／工具／SDK 回應轉換之行為（C-6） | 本 Ticket 禁止真實 API 呼叫與網路連線；Pilot（`W-E2-PILOT`）屬 §6.6 排除項目且 BLOCKED（RB-4） | acceptor |

---

Verdict: PASS
