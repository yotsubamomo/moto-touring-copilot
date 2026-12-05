# Worklog — E2D-2：E2 凍結資料的組裝程式（`experiments/e2_data/build_data.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | E2D-2（W-E2-DATA 的程式；G2-7），`derivation-e2-stage2-data.md` §3.6＋CL-S2-8 的 AC(6)，cycle 1 |
| Lane | **Lightweight，必須有 independent audit**（該 record 第 2 節與 §3.6「Audit：必須（H-3、H-2）」） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 247 是本次派工；同時有 DA 的續派，檔案不重疊。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | 見第 0 節：**H-2 涉及、H-3 涉及、H-4 涉及**；H-1 不涉及 |
| 狀態 | cycle 1：實作 `870d04c` 完成；fresh LF worktree 的完整 pytest `15841 passed in 481.23s`（第 8.4 節）：**DONE_WITH_CONCERNS**（第 10 節） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `c9e4c06`；工作期間 Orchestrator 與 DA 在同一 checkout 加了 `7052c35`～`7d1f1cc`（7 個 commit，只有 run record、`derivation-spec-wx.md` 第 16 節、SPEC-WX 的 SIA record 與 phase acceptance，都不是本 work item 的檔）。實作 commit 的 parent 是 `7d1f1cc` |
| 受審 subject | 實作 commit **`870d04c1338ccd51d8ea410fc4f0b6144984bebd`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 0. 高風險類別的涉及紀錄（`decision-20261117-high-risk-categories.md` 第 4 節第 1 項）

開始時依第 3 節的判定項目逐項記錄；結案前以最終 diff（`7d1f1cc..870d04c`：只有兩個新檔）重新判定，結果相同，沒有新增的類別。

| 類別 | 判定 | 依據（第 3 節的判定項目） |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 3.1 第 1～7 項都不符合：程式不讀環境變數、`.env` 或 secrets（AST 與執行時的測試，第 8.2 節）；沒有請求、端點、付費呼叫或憑證模組；`runner` 只用 `check_weather`，它不建立 transport 或 client（`-I` 的匯入測試：沒有載入 `anthropic`） |
| H-2 私有騎乘資料與位置 | **涉及** | 3.2 第 1 項「決定衍生輸出寫到哪裡的程式」：路線目錄與凍結資料檔含路段終點、`SegmentTowns` 的端點與加油站的座標（公開地標的路線、公開的站點，derivation §8 把 E2D-2 列為 H-2）；第 4 項（fixture 的座標）：測試的座標都是本檔手寫的合成值（22.013579°N、118.246802°E 附近的海面）。要保護的性質：標準輸出、錯誤訊息只有檔名、雜湊與計數；不寫進 `experiments/e2/freeze/`、`experiments/freeze/`；只開呼叫者給的路徑 |
| H-3 實驗與宣稱的誠信 | **涉及** | 3.3 第 2 項：E2 的凍結輸入（A3、A2 與 `check_weather` 讀的凍結資料檔與路線目錄）；模擬資料的標示（TI-61-2、NFR5）。derivation §8 列為 H-3 |
| H-4 決策關卡的 fail-closed 語義 | **涉及** | 3.4 第 3 項：日照、加油站營業時間、路況事件、天氣的缺漏與失敗的處理（`NO_SOURCE`、`SOURCE_ERROR`、沒有營業時間資料照原樣、沒有來源就沒有事件；讀不到或不一致時整份拒絕、不寫出） |

H-2、H-3 本來就使 independent audit 必須（derivation §3.6），判定不改變 assurance。

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1（＋SPEC-WX §6.5 為 SPEC-E2 v2）→ `derivation-e2-stage2-data.md` §3.6（E2D-2）＋§11 CL-S2-8。Lightweight work item，契約是 DA 的 derivation 與派工內容（Orchestrator，事件 247）。

| 層 | 檔案 | 識別（SHA-256 是 `git show c9e4c06:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| 本 work item 的契約 | `derivation-e2-stage2-data.md`（最後修改 `5243a08`）：§1、§2、§3.6、§3.7、§8、§11 CL-S2-1～CL-S2-9 | `8188cef0c92799dc10cfc94bf54a5ddefac44c4c7794486fbd2920b993b36670` |
| 上位的 Spec | SPEC-E2，`derivation-spec-e2.md`：BK-3、BK-5、BK-6、CL-E2-13、CL-E2-16、CL-E2-23 | `95428563e2b5a22ece3b60b47f7ba8a32cb431f71fa6b8c85ca890c1ee37d256` |
| `weather` 的格式 | SPEC-WX，`derivation-spec-wx.md`：§6.5（WX-5）、CL-WX-3、CL-WX-10、CL-WX-16 | `c9e4c06`：`a69e3f8fc796b7fdccef48a88c2fe629f65da75132d567ad83e21f9b627963ee`；`870d04c`：`a9e3cc16afbaa09ae1a20404d58ce9c7ebbedd6fdee8b141e03c83c4f18cd7ef`（`03a42dd` 加了第 16 節「Spec 層級驗收」，§6.5 與 CL-WX-3、10、16 沒有改；SWX-AC14 允許 `EV-DUSK` 的縣市名稱，與本程式一致） |
| 輸入的許可 | `decision-20261128-spec-src-phase-acceptance.md` 第 6、7 節（暮光終表、站點快照；TI-61-2） | `34ba578dcdcfafde252405e3b326e18e58e54aa620779b87914baec7f584ea15` |
| 第一階段的凍結 | `decision-20261128-spec-e2-phase-acceptance.md` R-S1～R-S9（EF-6、FM-6、兩個 `prompts.py`、設定檔不變） | `b6e34d3d5c0fe844bf683869f65c74c44afc43ef100af1ea6c326398c76698e0` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3～5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| E2 的模組（唯讀，EF-6） | `experiments/e2/runner.py`（`check_weather`）、`bank.py`、`freeze_e2.py`、`tools.py` | `7282d5ab…4888`、`fbfb7889…a8a6`、`408187db…00ba`、`e0a9f762…b47b` |
| 已結案的讀寫者 | `issue-67.md`（WX-4：`dusk_county_names`、`dusk_for_route`、`make_forecast_evidence`、`build_rule3_input`；TI-67-2）、`issue-68.md`（WX-5：`weather_inputs`、`check_weather`；TI-68-2）、`issue-61.md`（TI-61-2） | — |

`c9e4c06..870d04c` 之間，除了上列 `derivation-spec-wx.md` 的第 16 節，上列的契約檔都沒有變更（`git diff --quiet` 逐檔核對）。

**§3.6 的 AC**（原文的要點）：(1) 合成的輸入組出的路線目錄與凍結資料檔通過 `bank.py` 的檢查與 `freeze_e2.py` 的重建比較（BK-6）；(2) 每一種 `origin` 與每一種情境（沒有來源、封路、模擬預報）各有案例；(3) 不判定任何規則、不修改產品的輸出；(4) log 與標準輸出只有計數與雜湊，沒有座標；(5) 不連網、不讀環境變數、只讀呼叫者給的路徑；**(6)**（CL-S2-8）每一個寫出的凍結資料檔以 `runner.check_weather`（對它的題目與路線目錄）核對通過；匯入 `runner` 只用 `check_weather` 與 `product_rule3_input`，不修改它們。

**派工的追加限制**：只用合成資料建立與測試（真實檔的執行是 W-E2-DATA-RUN）；不讀 `../e2-freeze-data/`、`../cwa-probe-raw/`、`../src-boundary-raw/`、`../src-stations-raw/`；第一階段的凍結（`7519dff`）不變：EF-6（含 `experiments/e2/*.py`）、兩個 `prompts.py`、設定檔、FM-6；突變只在 scratchpad 或 `tmp_path`；`tmp_path` 在 repo 內外都要通過；私有資料閘門只用 `git ls-files` 的計數；完整 pytest 在 fresh LF worktree；用語：模擬的資料不稱為真實、缺的資料是 UNKNOWN 不是預設值、≥70% 的提醒不是官方警特報；實作與 worklog 分兩個 commit（`git commit --only`）；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId **`a5f3698d521a93dbe`**（`agent-a5f3698d521a93dbe.meta.json`：`agentType` 是 `gov-executor`，`pickedEffortModel` 是 `claude-opus-5-5`，description「Executor: E2D-2 build_data」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在 worklog commit 之前觀測到 {(`claude-opus-5-5`, `high`): 189 則}（在實作 commit 之後、本 worklog 定稿之前讀取），只有一個元素，等於事件 247 的 mapping（`gov-executor`，O-1）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§3.6 列出的兩個檔）：

- `experiments/e2_data/build_data.py`（698 行）：`write_catalog`、`make_catalog`、`station_list`、`write_bundle`、`make_bundle`、`check_bundle`、`questions_of`、`read_questions`、`read_catalog_file`、`read_station_snapshot`、`read_town_areas`、`read_segment_towns`、`read_forecast`、`read_road_scenario`、`read_dusk_table`、`bundle_text`、`parse_options`、`main`；型別 `BuildRefused`、`Written`；常數 `CATEGORY_SCHEME`（`curv-tercile-70-215`）、`STATIONS_SHA256`、`SIMULATED_FORECAST_SOURCE`、`NO_WRITE_DIRECTORIES` 等。
- `tests/test_e2_data_build.py`（1086 行）：46 個測試函式，collect 為 **56 個測試**。合成的輸入全部寫在測試檔中，沒有新的 fixture 檔；另讀已追蹤的 `tests/fixtures/e2/E2-PROFILE-v1.json`（Pilot 的跨檔核對用）。

**沒有修改**：EF-6（`src/moto_copilot/` 與 `experiments/e2/` 下的 `.py`）、FM-6 的 16 個檔、兩個 `prompts.py`、設定檔、`runner.py`、`bank.py`、`freeze_e2.py`（只讀、只匯入）、既有測試與 fixture、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub。

**排除**：真實檔的執行（W-E2-DATA-RUN）；題目與 `bundle_id` 的對應、模擬的預報與路況情境檔的內容、`rule3_table`、CL-SRC-30 的期間核對、BK-5 的加油站營業時間條件（需要 Profile 與題目設計，屬 W-E2-BANK 並由凍結時的 `bank_data_violations` 核對）；CL-S2-1、CL-S2-9 的逐題核對（W-E2-BANK）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9（檔首、第 2.5～2.6、3.4～3.7、4、5、7 節）；`derivation-e2-stage2-data.md` 全文；SPEC-E2 的 BK-1～BK-7、CL-E2-13、CL-E2-16、CL-E2-23；SPEC-WX §6.5、CL-WX-3、CL-WX-10、CL-WX-16；SPEC-SRC phase acceptance 第 6、7 節；`issue-67.md`、`issue-68.md` 的 TI-67-2、TI-68-2，`issue-61.md` 的 TI-61-2；高風險類別 record 第 3、4 節；E2D-1 的 worklog（版面）。原始碼（唯讀）：`experiments/e2/runner.py`（`check_weather`、`product_rule3_input`、`frozen_rebuild`）、`bank.py`（BK-5、BK-6 的檢查與讀取）、`freeze_e2.py`（`strict_route`、`no_waypoints`、`_rebuild`、`catalog_record`）、`tools.py`（`weather_inputs`、`tl_inputs`）、`manifest.py`（`bundle_file_name`）；產品的 `routes.build_catalog`、`routes.towns`、`sources.stations`、`sources.dusk`、`sources.forecast`、`sources.road_events`、`planner.weather`（`dusk_county_names`、`dusk_for_route`）、`planner.rule3_provider`、`planner.types` 的 TL 型別；`tests/test_e2_runner.py` 的合成世界（測試的寫法）。
2. 撰寫 `build_data.py` 與測試（第 6、7 節）。
3. Self-verification（第 8 節）：新測試、39 個突變（兩輪）（scratchpad 的複本）、`tmp_path` 在 repo 內外、與相鄰的 E1／E2 測試一起執行、FM-6、EF-6、私有資料閘門、範圍；fresh LF worktree 的完整 pytest。
4. 本機 commit（實作與測試）`870d04c`，之後本 worklog 的 record-only commit。

## 5. AC 表

測試都在 `tests/test_e2_data_build.py`；`[n]` 是 parametrize 的案例數。合成世界（`make_world`）：路線 A（單向 5 km）、B（來回 3 km）；鄉鎮 `99900001`（合成南縣，y < 15 m）、`99900002`（合成北縣）；站 ST-A1～ST-E1（ST-C1 在 55 km 外、沒有營業時間；ST-D1 是國道服務區；ST-E1 的營業中是 `3`）；暮光終：南縣 12/10 17:31、12/11 `-`，北縣 12/10 17:29:30、12/11 17:30，沒有 12/12；七個 bundle（第 6 節的表）。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 路線目錄通過 `bank.read_catalog`、`catalog_violations`，以 `freeze_e2._rebuild`（凍結腳本第 6 步：該路線第一個 bundle 的站清單、`catalog_version` 的名稱）重建後 canonical 相同；`runner.frozen_rebuild` 對該路線每個 bundle 給同一個 `catalog_version` | `test_ac1_catalogs_pass_bank_and_the_freeze_scripts_rebuild_comparison` | PASS |
| (1) | 凍結資料檔通過 `bank.read_bundle`、`bundle_violations`；全部題目做成 Pilot 檔後 `bank.pilot_data_violations` 為空（BK-3 的天氣來源、BK-5 的路況與營業時間、BK-6 的一路線一份站清單、站點快照版本、目錄的加油站都在清單中） | `test_ac1_bundles_pass_bank_read_bundle_and_the_cross_file_checks` | PASS |
| (1) | 站清單是整份 FP-1 清單，FP-2／FP-3 由 `build_catalog` 決定；`station_list` 等於 SRC-6 的 TL-2 清單（合成與已追蹤的快照）；已追蹤的快照的 SHA-256 是 `b9282ad8…65d1` 且能建立目錄；`CATEGORY_SCHEME` 等於 `FM-20261120-01.json` 中唯一的 `category_scheme`；同一輸入兩次位元相同（LF、最後換行） | `test_ac1_the_catalog_uses_the_product_station_rules`；`test_ac1_station_list_is_the_tl2_list_for_the_synthetic_and_the_tracked_snapshot`；`test_ac1_the_tracked_station_snapshot_has_the_contract_sha256_and_builds_a_catalog`；`test_ac1_category_scheme_is_the_e1_freezes`；`test_ac1_the_same_inputs_give_the_same_bytes` | PASS |
| (2) | `origin` 每一種：真實預報（`EV-FORECAST` 是 `snapshot`、氣象署的出處、`snapshot_at` 是最早的取得時刻）；模擬預報（`origin` `simulated`、`source_type` `simulated`、`simulated = true`、沒有時間欄位、出處是 `SIMULATED_FORECAST_SOURCE`（含「不是中央氣象署的預報」）；同一 bundle 的暮光終與站點仍是 `real`） | `test_ac2_real_forecast_is_a_snapshot_with_the_cwa_source`；`test_ac2_simulated_forecast_is_marked_simulated_and_never_called_real` | PASS |
| (2) | 情境每一種：沒有來源（`source_available` false、沒有事件、沒有 Evidence、`real`）；封路、管制（情境檔的模擬事件、`EV-ROAD` `simulated`、`origin` `simulated`）；路況的拒絕（有封路而沒有情境檔、沒有封路而給情境檔、種類、日期、路線不符、多出的種類）；同一 bundle 的題目必須一致（日期、天氣來源、路線、封路情境）[4]；題目檔的拒絕（BK-2 不符、重複的代號、不是物件、沒有題目、BOM） | `test_ac2_no_source_scenario_has_no_events_no_evidence_and_is_not_simulated`；`test_ac2_closure_and_control_scenarios_have_the_simulated_events_of_the_scenario_file[2]`；`test_ac2_road_event_refusals`；`test_ac2_questions_of_one_bundle_must_agree[4]`；`test_ac2_question_file_refusals` | PASS |
| (2) H-4 | 暮光終：有值（路線終點所在縣市；`snapshot`，`snapshot_at` 是回應的取得時刻）、該日沒有可用的值是 `SOURCE_ERROR`、表中沒有該日或該縣市是 `NO_SOURCE`，都沒有 Evidence、沒有預設時刻；沒有營業時間資料的站保持 `null` | `test_ac2_dusk_known_source_error_and_no_source_are_kept_as_the_product_gives_them`；`test_ac2_dusk_of_a_county_that_is_not_in_the_table_is_no_source`；`test_ac2_station_hours_without_data_stay_null` | PASS |
| (3) | 每一項等於產品函式的輸出（`dusk_for_route`、`station_inputs`、`events_for`、`snapshot_to_json`、`make_forecast_evidence`、`SegmentTowns` 檔、CL-WX-3 的 `EV-AREA`）；程式中沒有判定的函式（`validator`、`judge_rule*`、`pop_for`、`segment_weather`、`evaluate`、`build_rule3_input`、`compute_eta`、`oracle`、`requires_refuel`、`product_rule3_input`）；匯入的模組恰為列出的 21 個；鍵是 BK-5 的封閉鍵；輸入不被修改 | `test_ac3_every_item_is_the_product_functions_output_as_returned`；`test_ac3_the_program_has_no_judging_function_and_writes_no_judgement`；`test_ac3_the_bundle_keys_are_the_closed_bk5_keys`；`test_ac3_the_inputs_are_not_changed` | PASS |
| (4) | 命令列的標準輸出只有檔名、SHA-256 與計數（正規式全行比對）；不含座標的片段、`tmp` 路徑、合成名稱、站或鄉鎮代號、情境代號、題號；拒絕時標準輸出是空的，標準錯誤是固定的原因（7 種）；例外的訊息與 `repr` 不含值 | `test_ac4_command_line_prints_the_file_its_sha256_and_counts_only`；`test_ac4_refusals_print_a_fixed_reason_without_values`；`test_ac4_messages_and_reprs_of_refusals_have_no_value` | PASS |
| (5) | autouse fixture：socket 的連線與 `getaddrinfo` 使測試失敗；`os.environ`、`os.getenv` 被替換成會失敗的物件時，兩個子命令完整執行；以 `io.open` 記錄開啟的路徑，全部是呼叫者給的檔或快照目錄、輸出目錄中的檔；`python -I`、只有 `SYSTEMROOT` 的環境匯入時沒有載入 `anthropic`、`httpx`、`requests`、`urllib3`、`aiohttp`、`logging`；模組文字沒有 `environ`、`getenv`、`socket`、`urllib`、`http`、`logging`、`argparse`、`subprocess`、`__import__`、`importlib`、`exec`、`eval` | `test_the_network_guard_is_in_effect`；`test_ac5_the_program_reads_no_environment_variable_while_running`；`test_ac5_the_program_opens_only_the_callers_paths`；`test_ac5_a_fresh_isolated_import_loads_no_network_client`；`test_ac5_the_module_text_has_no_environment_network_or_log_use` | PASS |
| (6) | 每一個寫出的 bundle 對全部題目與各自的題目、兩份目錄通過 `runner.check_weather`，每一題 `product_rule3_input` 都建得出；另一條路線的 `SegmentTowns`、另一份鄉鎮快照的 `SegmentTowns`（`EV-AREA` 的版本不符）被 `check_weather` 拒絕而沒有寫出；`check_weather` 以該 bundle 的題目、bundle 與目錄呼叫一次；AST：`runner` 只用 `check_weather`，沒有對 E2 模組的屬性賦值，`check_weather` 就是 `runner.check_weather`、`runner` 是 `experiments/e2/runner.py`；宣告的預報來源與題目的 `weather_origin` 不同時拒絕；`county` 的快照拒絕 | `test_ac6_every_written_bundle_passes_check_weather_for_its_questions_and_catalog`；`test_ac6_segment_towns_of_another_route_are_refused_by_check_weather_before_writing`；`test_ac6_segment_towns_of_another_township_snapshot_are_refused_by_check_weather`；`test_ac6_check_weather_is_called_on_the_bundle_questions_and_catalog`；`test_ac6_runner_is_used_for_check_weather_only_and_is_not_changed`；`test_ac6_the_declared_forecast_origin_must_be_the_questions_weather_origin`；`test_ac6_a_county_forecast_snapshot_is_refused` | PASS |
| 補充 | BK-6：不是由該路線與 bundle 的站清單重建得出的目錄（另一份站點快照、改了名稱）拒絕；不符合 BK-6 的目錄檔（檔名、`route_source`、不是 JSON）拒絕；每個輸入的 SHA-256 都比對（8 個＋目錄步驟的 1 個；格式錯誤 3 種；情境檔與雜湊必須一起給）；產品讀取器拒絕的輸入（6 種＋不成功的暮光終回應）；`fetched_at` 的格式 [3]；空的 `EV-AREA` 出處 [2]；路線快照；`route_id`、`bundle_id` 的語法；讀不到的檔；寫出只一次（原檔不變）、不寫進兩個凍結目錄（含其下層）、不建立輸出目錄；寫出前以 `bundle_violations` 拒絕（`bundle_format`、沒有檔）；寫出後以 `bank.read_bundle` 讀回不同時是 `self_check`（`written = True`）；兩層的不覆寫各自成立；命令列的用法錯誤 [7] 與預報、路況選項的組合 | `test_bk6_a_catalog_that_is_not_the_rebuild_of_its_inputs_is_refused`；`test_bk6_a_catalog_that_does_not_conform_is_refused`；`test_inputs_every_sha256_is_compared`；`test_inputs_that_the_product_readers_refuse_are_refused`；`test_writing_is_once_and_never_into_the_freeze_folders`；`test_the_written_file_is_read_back_by_bank`；`test_a_bundle_that_does_not_conform_is_refused_before_writing`；`test_both_layers_refuse_an_existing_output_file`；`test_command_line_usage_errors[7]`；`test_command_line_bundle_forecast_and_road_event_options` | PASS |

## 6. 介面與輸出

| 名稱 | 作用 |
| --- | --- |
| `write_catalog(*, snapshot_dir, route_id, name, stations_path, stations_sha256, out_dir) -> Written` | 步驟 1（BK-6）：`freeze_e2.strict_route` 讀快照（規則 B 的檔案雜湊、request key、目前的國道檢查方法）→ `routes.build_catalog(route, "curv-tercile-70-215", stations=<整份 FP-1 清單>, station_snapshot_version=…, waypoints=freeze_e2.no_waypoints(route), name=name)` → `freeze_e2.catalog_record`；`bank.catalog_violations` 為空；`freeze_e2.catalog_text` 以 `write_text_once` 寫出 `catalog-<route_id>.json`；以 `bank.read_catalog` 讀回比對 |
| `write_bundle(*, bundle_id, questions_path, …, forecast_origin, road_events_path=None, …, out_dir) -> Written` | 步驟 2（BK-5）：讀並核對每個輸入 → `questions_of` → `make_bundle` → `check_bundle` → `write_text_once` 寫出 `bundle-<bundle_id>.json` → `bank.read_bundle` 讀回比對 |
| `make_bundle(...) -> dict` | `dusk`：`dusk_for_route(table, dusk_county_names(areas, route_segments), plan_date, data_mode="snapshot")`、`origin` `real`；`stations`：`station_inputs(snapshot, plan_date, evidence=True)`、`real`；`road_events`：`events_for` 或 `no_source`（D-5）；`weather`：`snapshot_to_json` 的物件、`segment_towns_to_document`、`make_forecast_evidence`、CL-WX-3 的 `EV-AREA` |
| `check_bundle(bundle, questions, catalog, route)` | `bank.bundle_violations`；BK-6 的重建比較（bundle 自己的站清單與版本、目錄的名稱）；`runner.check_weather(questions, {bundle_id: bundle}, {route_id: catalog})` |
| `main(argv)` | 子命令 `catalog`、`bundle`；選項各一次、手寫的解析（D-9）；`--forecast-real` 與 `--forecast-simulated` 恰給一個；`--road-events` 與它的雜湊一起給；標準輸出一行：檔名、`sha256=`、計數；拒絕 exit 2（`build_data: refused: <rule>: <固定訊息>`），其他例外 exit 1 只印型別 |

標準輸出的計數：目錄是 `route_segments`、`checkpoints`、`fuel_station_checkpoints`、`stations_offered`；bundle 是 `questions`、`stations`、`stations_without_hours`、`road_events`、`civil_dusk`（`known`／`NO_SOURCE`／`SOURCE_ERROR`）、`weather_origin`、`forecast_locations`、`segments`。

測試的七個 bundle：

| bundle | 路線 | 題目（情境、日期） | 預報 | 路況 | 暮光終 |
| --- | --- | --- | --- | --- | --- |
| DB-01 | A | Q01（無）、Q02（`low_fuel`），12/10 | 真實 | 沒有來源 | 17:31 |
| DB-02 | A | Q03（`closure`） | 真實 | 封路（模擬） | 17:31 |
| DB-03 | A | Q04（`rule3_alert`） | **模擬** | 沒有來源 | 17:31 |
| DB-04 | B | Q05（無） | 真實 | 沒有來源 | 17:29:30（北縣） |
| DB-05 | B | Q06（`control`、`missing_forecast`） | 真實 | 管制（模擬） | 17:29:30 |
| DB-06 | A | Q07（`missing_dusk`），12/11 | 真實 | 沒有來源 | `SOURCE_ERROR` |
| DB-07 | A | Q08（`missing_dusk`），12/12 | 真實 | 沒有來源 | `NO_SOURCE` |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **路線快照的讀法與「沒有途經點」**：用 `freeze_e2.strict_route`（凍結腳本與 W-E2-FREEZE 的同一個讀法）與 `freeze_e2.no_waypoints`（每個方向一個空清單）；`build_catalog` 由本程式自己呼叫，檔的形式用 `freeze_e2.catalog_record`／`catalog_text`。所以凍結時的重建（`_rebuild`）必然以同一組函式比較 | §3.6 (1)；BK-6；CL-E2-13 |
| D-2 | **站清單是整份快照的 FP-1 清單**，不先篩選「該路線的站」：沿線與否是 `build_catalog` 的 FP-2、FP-3（篩選會是本程式的判定）。`catalog_version` 不含站清單，所以結果與「只給沿線站」相同；bundle 因此帶著全部的站與它們當日的營業時間（同一路線的 bundle 都是同一份清單，BK-6） | §3.6 (1)「站清單取自已追蹤的 `stations-cpc-20261128.json`」；(3)「只組裝，不判定」。C-3 交 DA 確認 |
| D-3 | **題目的讀法**：題目檔是有 `questions` 清單的物件（W-E2-BANK 的草稿；正式 `Q..` 與 Pilot `P.` 都接受），每一題都要通過 `bank.question_violations`、代號不重複；選出 `bundle_id` 相同的題，它們必須同一路線、行程型態、日期與天氣來源，封路與管制的情境相同。bundle 的日期、路線、天氣來源取自題目，不另外輸入 | CL-S2-8「對它的題目與路線目錄」；§3.7「`bundle_id` 與題目的對應由 W-E2-BANK 的草稿決定」；BK-3、BK-5 |
| D-4 | **預報來源要宣告兩次**：命令列以 `--forecast-real` 或 `--forecast-simulated` 給檔，必須等於題目的 `weather_origin`；真實的 `EV-FORECAST` 是 `snapshot`＋`FORECAST_SOURCE`，模擬的是 `simulated`＋`SIMULATED_FORECAST_SOURCE`（「模擬的鄉鎮降雨機率（人工編寫的測試情境，不是中央氣象署的預報）」） | TI-61-2、TI-67-2、NFR5；H-3（程式無法由內容分辨真假，只能要求呼叫者明確宣告並交叉核對） |
| D-5 | **路況**：題目沒有 `closure`／`control` 時不接受情境檔（`no_source`、`origin` `real`）；有時必須給情境檔，`events_for` 在該路線該日的事件種類必須恰為題目所列，否則不寫出 | §3.6 (2)；BK-5（不使用「有來源、沒有事件」）；`bank._road_events_violations`（沒有來源時不是 `simulated`） |
| D-6 | **`EV-AREA`**：`source_type` `snapshot`、`snapshot_at` 是鄉鎮快照 `source.retrieved` 的 00:00（+08:00）、`version` 是快照的 SHA-256、`coverage` 是 `TX_EV_AREA_COVERAGE`、`simulated` false；**出處文字由呼叫者給**（`--area-source`，W-E2-DATA-RUN 給 CL-WX-3 的「內政部國土測繪中心 鄉鎮市區界線（1140318 版）」），因為版本字樣無法由快照的欄位可靠地推出，也避免合成的測試快照被寫成國土測繪中心的資料 | CL-WX-3、CL-WX-10、TI-67-2 |
| D-7 | **`SegmentTowns` 讀 W-E2-ROUTE 寫出的檔**（`segment_towns_from_json`，雜湊由呼叫者給），不在本程式重新對應；與目錄、鄉鎮快照是否一致完全交給 `check_weather`（`matches` 與 `build_rule3_input` 的 `EV-AREA` 版本核對），使 CL-S2-8 的核對是唯一而且必要的關卡（突變 H3-05、H3-06、H3-12） | §3.3 (4)；CL-S2-8、CL-S2-9 (2) |
| D-8 | **暮光終回應讀不到時拒絕**（不寫成 `SOURCE_ERROR` 的 bundle）：凍結的輸入是已核對雜湊的檔，讀不到表示輸入錯誤；某一天沒有可用的值仍是產品的 `SOURCE_ERROR`，沒有該日或該縣市是 `NO_SOURCE`。`fetched_at` 由呼叫者給，必須是 `YYYY-MM-DDTHH:MM:SS+08:00`（BK-5 的 Evidence 時間形式） | §3.6 (2)；H-4（fail closed，不補值） |
| D-9 | **命令列不用 `argparse`**（它建立 help formatter 時讀 `COLUMNS`）；改為手寫的解析，與 E2D-1 相同 | AC(5) |
| D-10 | **`check_weather` 的例外以 `except Exception` 接住**，不引用 `runner.RunnerRefused`：CL-S2-8 的字面是「只用這個函式與 `product_rule3_input`」；任何例外都是拒絕（fail closed） | CL-S2-8 |
| D-11 | **輸入只讀一次**：目錄檔以 `bank.catalog_violations` 與 `read_catalog` 的同一規則從位元組讀（`read_catalog_file`），寫出的檔才用 `bank.read_catalog`／`read_bundle` 讀回 | AC(5)；§3.6 (3) |
| D-12 | **匯入 E2 模組的方式**：與 `tests/test_e2_runner.py` 相同（暫時把 `experiments/e2` 放進 `sys.path`，`metrics`、`report` 先移開再放回，#51 C-5）；匯入 `bank`、`manifest`、`freeze_e2`、`runner`，只讀，不賦值 | §3.6 (3)；CL-S2-8 |
| D-13 | **不寫進 `experiments/e2/freeze/`、`experiments/freeze/`**（含下層），與 `freeze_e2.write_catalog` 相同；沒有再擴大到整個 repo，因為 `tmp_path` 在 repo 內的執行也必須通過 | BK-5、BK-6；派工的 `tmp_path` 規則。C-5 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

- 沒有讀取 `../e2-freeze-data/`、`../cwa-probe-raw/`、`../src-boundary-raw/`、`../src-stations-raw/`、任何真實的路線快照、路線目錄、鄉鎮快照、預報或暮光終回應。測試的輸入都在測試檔中手寫。
- 讀了兩個已追蹤的檔：`src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`（雜湊與能否建立目錄；合成路線在海上，沒有沿線的站）與 `experiments/freeze/FM-20261120-01.json`（`category_scheme`）。

### 8.2 新測試與突變

- `tests/test_e2_data_build.py`：**`56 passed`**（主 checkout、既有的 `.venv`，`-p no:cacheprovider`）。第一次執行的 2 個失敗都是測試本身（目錄步驟的雜湊測試寫到已有目錄的輸出位置、`bundle_id` 參數重複）。
- **`tmp_path` 的位置**：預設的位置（repo 之外）`56 passed`；以 `--basetemp tests/.basetemp-e2d2`（repo 之內，執行後刪除）`56 passed`。
- **與相鄰的測試一起執行**（E2 模組以名稱匯入、`metrics` 的同名問題）：`test_e1_run`、`test_e1_holdout_eval`、`test_e2_bank`、`test_e2_data_build`、`test_e2_data_town_oracle`、`test_e2_freeze`、`test_e2_metrics`、`test_e2_runner`、`test_e2_groups`、`test_e2_oracle`、`test_e2_manifest` 一起：`2301 passed in 134.37s`（54 個測試的版本）。
- **突變**：`…/scratchpad/e2d2/mutate.py`（SHA-256 `ae8b5619da9e4e8c493227c05a9a0afa780838556580fea0430c56f39eaf1e41`）以 `git ls-files` 列出 `src/`、`experiments/e2/`、`experiments/freeze/`、`tests/conftest.py`、`tests/fixtures/contract_v02/`、`tests/fixtures/e2/E2-PROFILE-v1.json`、`pyproject.toml`，加上本 work item 的兩個檔，共 94 個檔複製到 scratchpad（`…/e2d2/work/`；拒絕 `data/`、GPX、FIT、`.env`），只在**複本**的 `build_data.py` 上逐一套用一項突變（每個要替換的字串在檔中恰出現一次），執行 `pytest -x -q tests/test_e2_data_build.py`，之後還原並斷言位元相同。**主 checkout 的檔案從未被修改。** BASE `56 passed`；M00（匯入時拋例外）被抓到，證明測試載入的是複本；複本的 SHA-256 等於實作 commit 的 `build_data.py`（`f20e919f…b6dc`）。
- 第 1 輪（54 個測試）：39 個突變中 35 個被抓到；沒有被抓到的 4 個：H3-11（寫出前不做 `bundle_violations`：寫出後的讀回仍會拒絕，但檔已寫出）、H4-08 與 H4-14（兩層的「不覆寫」互為備援）、H4-04（見下）。加入 `test_a_bundle_that_does_not_conform_is_refused_before_writing`（`bundle_format`、`written` 為 false、沒有檔）與 `test_both_layers_refuse_an_existing_output_file`（`_target` 與 `_write_once` 各自拒絕、原檔不變）後重跑。
- **第 2 輪（56 個測試）：39 個突變中 38 個被抓到。** 唯一沒有被抓到的 **H4-04 是等價的突變**：它拿掉「有封路而沒有情境檔」的拒絕並換成空的情境，但下一道核對（`events_for` 沒有該種類的事件）以同一個原因 `road_events` 拒絕、也不寫出，可觀察的行為相同。證據：`…/scratchpad/e2d2/mutation-results.json`（SHA-256 `1408f4df5610c806cbab012d32a5b62dfd21d8e899f8d14c3c1a5ad4a31887ec`）、第 1 輪 `mutation-results-round1.json`（`38ebb8b923e46253ff73c6487cc7bda760b73110c6015fa0cc02ba54f6ce1415`）。這些檔不進 git。

| # | 突變（H-3） | # | 突變（H-4） |
| --- | --- | --- | --- |
| H3-01 | 模擬預報用氣象署的出處文字 | H4-01 | 未知的暮光終給預設時刻 |
| H3-02 | 模擬預報的 `EV-FORECAST` 是 `snapshot` | H4-02 | 沒有營業時間資料的站給全日 |
| H3-03 | `weather.origin` 永遠是 `real` | H4-03 | 讀不到的暮光終回應變成 `SOURCE_ERROR` |
| H3-04 | 不比較宣告的來源與 `weather_origin` | H4-04 | 有封路而沒有情境檔時當作沒有來源（**等價**） |
| H3-05 | 不呼叫 `check_weather`（CL-S2-8） | H4-05 | 不比較事件的種類 |
| H3-06 | 忽略 `check_weather` 的拒絕 | H4-06 | 沒有封路的題目忽略給了的情境檔 |
| H3-07 | 不做 BK-6 的重建比較 | H4-07 | 不比較輸入的 SHA-256 |
| H3-08 | 另一個 `category_scheme` | H4-08 | 寫出前不檢查檔是否存在 |
| H3-09 | 篩選站清單（只取前 2 站） | H4-09 | 不擋兩個凍結目錄 |
| H3-10 | 模擬的路況事件標為 `real` | H4-10 | 建立不存在的輸出目錄 |
| H3-11 | 寫出前不做 `bundle_violations` | H4-11 | `fetched_at` 不核對格式 |
| H3-12 | `EV-AREA` 的版本取自 `SegmentTowns` | H4-12 | 題目不以 BK-2 核對 |
| H3-13 | `EV-AREA` 的時間不是取得日 | H4-13 | 接受重複的題號 |
| H3-14 | 取用其他 bundle 的題目 | H4-14 | 以覆寫的方式寫出 |
| H3-15 | 同一 bundle 的題目不必一致 |  |  |
| H3-16 | 不做寫出後的讀回 |  |  |
| H3-17 | 使用 `runner` 的其他名稱 |  |  |
| H3-18 | 真實預報用模擬的出處文字 |  |  |

| # | 突變（H-2 與獨立性） | # | 突變（H-2 與獨立性） |
| --- | --- | --- | --- |
| H2-01 | 標準輸出印出路徑 | H2-04 | 標準輸出印出站名 |
| H2-02 | 標準輸出印出站的緯度 | H2-05 | 讀環境變數 |
| H2-03 | 拒絕訊息帶出路徑 | H2-06 | 開啟不是呼叫者給的檔（`pyproject.toml`） |
| IN-01 | 匯入 `logging` |  |  |

### 8.3 FM-6、EF-6 與兩個 `prompts.py`

| 核對 | 結果 |
| --- | --- |
| `freeze_manifest.code_fingerprint(<fresh worktree>)` 與 `experiments/freeze/FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| 兩個 `prompts.py`：`git diff --name-only 7519dff 870d04c -- experiments/e2/prompts.py src/moto_copilot/planner/llm/prompts.py` | 空（0 個檔） |
| EF-6（`experiments/e2/manifest.py` 的 `CODE_DIRECTORIES` 是 `src/moto_copilot`、`experiments/e2`） | `experiments/e2_data/` 不在其中；`git diff --name-only 7d1f1cc 870d04c` 只有本 work item 的兩個新檔，沒有 `src/` 或 `experiments/e2/` 的檔；`runner.py`、`bank.py`、`freeze_e2.py` 在 `c9e4c06..870d04c` 沒有變更 |

### 8.4 完整 pytest（fresh LF worktree）

- **權威的執行**：以 `git -c core.autocrlf=false worktree add --detach C:/Users/yotsu/AppData/Local/Temp/e2d2wt 870d04c` 建立的 fresh worktree（repo 之外的短路徑）；`git ls-files --eol` 兩個新檔都是 `i/lf w/lf`，worktree 的 `git status --short` 是空的。
- 環境：離線的 venv（`.venv/Scripts/python.exe -m venv --without-pip …/scratchpad/e2d2/venv`），`main-venv.pth` 指向主 `.venv` 的 `Lib/site-packages`；以該 venv 核對 jsonschema 4.26.0、pytest 9.2.0、streamlit 1.67.0。預設的 temp root（repo 之外）。
- 指令（cwd 是 worktree）：`…/e2d2/venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；2026-11-28T19:07:12+08:00 開始、19:15:14 結束。結果：**15841 passed in 481.23s (0:08:01)**，exit 0；輸出中沒有 FAILED、ERROR、skipped、xfail。輸出檔 `…/scratchpad/e2d2/full-pytest.txt`（SHA-256 `a33ee6942357c65f63434747eed2f784cb2b0684714a34b5f51ad4ca26aae0a3`，不進 git）。
- 執行之後 worktree 的 `git status --short` 仍是空的；以 `git worktree remove` 移除，`git worktree list` 中已沒有它（沒有執行 `git worktree prune`；清單中其他的 worktree 不是本 work item 的）。
- 沒有新增 xfail／skip；既有測試沒有修改。

### 8.5 範圍與換行

- `git diff --name-only 7d1f1cc 870d04c`：只有 `experiments/e2_data/build_data.py`、`tests/test_e2_data_build.py`（§3.6 列出的兩個檔）；本 worklog 在之後的 record-only commit。
- 換行：commit 中是 LF（`git ls-files --eol`：兩個檔都是 `i/lf`；LF worktree 中是 `w/lf`）。

### 8.6 H-2、H-3、H-4 的 self-verification

**H-2**
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 測試的座標都是手寫的合成值：22.013579°N、118.246802°E 起算的公尺偏移（海面；選在 SRC-6 的站點範圍內，使合成的站能在路線旁），代號 `999xxxxx`，名稱 `合成…`；沒有取自真實的界線、路線、站點或私人地點。站點快照的資料集文字是 `convert_cpc` 固定的格式文字，資料不是中油的。
- 輸出：標準輸出只有檔名、雜湊與計數；錯誤是固定的原因；只開呼叫者給的路徑；不寫進兩個凍結目錄（AC(4)、AC(5)；H2-01～H2-06、H4-09）。路線目錄與 bundle 依契約含座標，W-E2-DATA-RUN 寫到 `../e2-freeze-data/`（版控外）。

**H-3**
- 模擬的預報標為 `simulated`（`origin`、`EV-FORECAST` 的 `source_type`、`simulated`、沒有時間、出處明說不是氣象署的預報）；真實的才用氣象署的出處文字（H3-01～H3-03、H3-18）。模擬的路況事件標為 `simulated`（H3-10）。
- 宣告的來源與題目的 `weather_origin` 交叉核對（H3-04）；`check_weather` 是寫出前的必要關卡（H3-05、H3-06、H3-12）；BK-6 的重建比較（H3-07～H3-09）；寫出後讀回（H3-16）；`runner` 只用 `check_weather`（H3-17）。
- 沒有任何 E2 的結果；本 work item 沒有執行真實資料（W-E2-DATA-RUN 才執行）。

**H-4**
- 缺的資料照產品的 UNKNOWN 形式保留：暮光終 `NO_SOURCE`／`SOURCE_ERROR`、沒有 Evidence；沒有營業時間資料是 `null`；沒有來源就沒有事件（H4-01～H4-06）。
- 讀不到、雜湊不符、格式不符、題目不一致時整份拒絕、不寫出；不覆寫、不建立目錄（H4-07～H4-14）。

### 8.7 私有資料、憑證與外部活動

- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；沒有在 repo root 執行 `ls`；搜尋都指定 `src/`、`tests/`、`docs/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（只匯入 `experiments/e2/` 的模組；scratchpad 的突變腳本是本 Executor 自己寫的）。突變腳本的複製清單來自 `git ls-files`，並拒絕 `data/`、GPX、FIT、`.env`。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：autouse fixture 使 socket 的連線與名稱解析失敗；沒有建立 `SpendAuthorization` 或任何 client。沒有呼叫 GitHub。沒有憑證。

## 9. Audit status

- **Required**：independent audit 一次（`derivation-e2-stage2-data.md` §2、§3.6：H-3、H-2），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。**
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-1** | **模擬預報的快照與 `EV-FORECAST` 仍帶著氣象署的格式文字**：SRC-4 的快照 `note` 是固定的文字（「降雨機率是氣象署預報中…」，`snapshot_from_json` 要求完全相同），`make_forecast_evidence` 的 `version` 寫成「`<dataset_id>` 回應 SHA-256 `<sha256>`」（`dataset_id` 必須是氣象署的代號）。本程式能標的都已標為模擬（`origin`、`source_type`、`simulated`、出處文字），但這兩處的文字不是本程式能改的（產品格式、EF-6 凍結）。W-E2-BANK 手寫模擬快照時可讓 `sha256` 明顯不是回應的雜湊（例如全 0）；是否需要更多處理請 DA 判斷（TI-61-2 的範圍） | **Design Authority**（資訊／判斷；不阻擋本程式） |
| C-2 | **`EV-AREA` 的出處文字由呼叫者給**（D-6）：W-E2-DATA-RUN 的派工內容應寫明 CL-WX-3 的字串「內政部國土測繪中心 鄉鎮市區界線（1140318 版）」 | Orchestrator（W-E2-DATA-RUN 的派工） |
| **C-3** | **站清單是整份快照**（D-2）：若 DA 的「該路線的站清單」是指先篩選的子集，需要改；結果的 `catalog_version` 與檢查點不受影響（站清單不在 RC-3 的雜湊中），只影響 bundle 的大小與 A3、A2 讀到的清單 | **Design Authority**（確認） |
| C-4 | **暮光終回應讀不到時拒絕**（D-8），不寫成 `SOURCE_ERROR`；`fetched_at` 由 W-E2-DATA-RUN 依 W-SRC-PROBE-2（run3）的紀錄給，本 work item 沒有讀那份紀錄的真實值 | Orchestrator（W-E2-DATA-RUN 的派工；資訊） |
| C-5 | **輸出位置只擋兩個凍結目錄**（D-13），沒有擋整個 repo；把座標寫進 repo 內其他未追蹤位置不會被程式拒絕，靠 W-E2-DATA-RUN 依 §2 寫到 `../e2-freeze-data/` | Reviewer；Orchestrator（資訊） |
| C-6 | **不在本程式的核對**：BK-5 的加油站營業時間條件、CL-SRC-30 的期間、`rule3_table` 與 `weather` 的一致（CL-S2-9）、CL-S2-1 的逐題判定屬 W-E2-BANK／凍結腳本；本程式只做 §3.6 與 CL-S2-8 的核對 | W-E2-BANK 的 Executor（資訊） |
| C-7 | **真實資料沒有執行**：真實快照、預報、暮光終與站點的組裝結果、耗時與 bundle 的大小 **NOT VERIFIED**（W-E2-DATA-RUN 執行，並對每個 `bundle_id` 記錄 `check_weather` 的結果，CL-S2-8 (2)） | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | W-E2-DATA-RUN（依賴 W-E2-ROUTE、W-E2-WX、W-E2-BANK 的題目草稿） | Orchestrator |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts 與 commit

- 新增（實作 commit `870d04c`；SHA-256 是 `git show 870d04c:<path> | sha256sum`，LF）：
  - `experiments/e2_data/build_data.py`：`f20e919fed6734c4f2d3b64688ed6f706d91273dc37c3285f084c3fd8045b6dc`
  - `tests/test_e2_data_build.py`：`83c185d70bd23af793500bc2e147f39be48835c2bdbd5a5212abd1c1ecdc8c78`
- 新增：本 worklog `docs/governance/records/worklog/20261128-e2d2-build-data.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`870d04c1338ccd51d8ea410fc4f0b6144984bebd`（parent `7d1f1cc`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -m … -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record，或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有執行真實資料、沒有產生任何真實的路線目錄或凍結資料檔（W-E2-DATA-RUN）。
- 沒有修改 EF-6、FM-6、`runner.py`、`bank.py`、`freeze_e2.py`、兩個 `prompts.py`、設定檔或任何治理檔案。
- 沒有 independent audit（第 9 節）；本 worklog 的 PASS 是 self-verification 的結果，不是 audit 的 verdict。
- 沒有 push、PR 或 GitHub 寫入。

## 13. Correction（cycle 2，R1-E2D2-01）

| 欄位 | 內容 |
| --- | --- |
| 依據 | R1 record `docs/governance/records/audit/20261128-e2d2-build-data-c1-r1.md`（commit `57b2065`，SHA-256 `0ba41c407098d166b079a6b13b92b11a9e001479ae99293af3b68faff23a5cf0`）：**R1-E2D2-01**（Medium、blocking、H-3）；run record 事件 252、253（HEAD `194683f`）；DA 的 CL-S2-10 (3)（`derivation-e2-stage2-data.md` §11，commit `dd2d19e`，`194683f` 時的 SHA-256 `2e5725b40a15d1e79f41b832614e3c4a5562b03dc66106e07f30ef11039f6157`） |
| 範圍 | 只有 `experiments/e2_data/build_data.py`、`tests/test_e2_data_build.py` 與本 worklog（本節之上的內容沒有改動） |
| 角色與 binding | 同一個 Executor（agentId `a5f3698d521a93dbe`，續派）；自我觀測 {(`claude-opus-5-5`, `high`): 211 則}（本節定稿之前讀取），只有一個元素。沒有 bounded assignment、沒有其他 subagent |
| Correction commit | **`589cc9c6cf9a1791d93c53827f6d8413e952de6c`**（parent `194683f`） |

### 13.1 修正

- **R1-E2D2-01**：`SIMULATED_FORECAST_SOURCE` 由 cycle 1 的「模擬的鄉鎮降雨機率（人工編寫的測試情境，不是中央氣象署的預報）」改為 CL-S2-10 (3) 寫定的「**E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）**」（逐字）；模組說明的對應文字同步改寫（指向 CL-S2-10 (3)）。cycle 1 的 commit `870d04c` 早於 CL-S2-10（`dd2d19e`）。
- 測試 `test_ac2_simulated_forecast_is_marked_simulated_and_never_called_real`：拿掉部分比對（「模擬」「不是中央氣象署的預報」的 `in`），改為對寫出的 `EV-FORECAST.source` 與常數各做一次**全字串**相等的比對，另保留「不等於真實預報的出處」。

### 13.2 CL-S2-10 的其他條件（本程式能控制的部分）

| CL-S2-10 (3) 的條件 | 本程式 | 證據 |
| --- | --- | --- |
| 凍結資料檔的 `weather.origin = simulated` | `_weather_record` 寫入宣告的來源（`--forecast-simulated` → `simulated`） | 同一測試的 `weather["origin"] == "simulated"`；突變 H3-03 |
| `EV-FORECAST.source_type = simulated`、`simulated = true` | `_FORECAST_SOURCE_TYPE[SIMULATED] = "simulated"`，由 `make_forecast_evidence` 產生（`simulated = true`、沒有時間欄位） | 同一測試；突變 H3-02 |
| `source` 的固定文字 | 本次修正 | 同一測試的全字串比對；突變 H3-01、H3-19、H3-20 |
| 題目的 `weather_origin = simulated` | 本程式**不設定**題目的 `weather_origin`（題目由 W-E2-BANK 寫）；它讀題目的值，必須等於宣告的來源，否則拒絕（`weather_origin`），寫出前 `check_weather` 再核對一次 | `test_ac6_the_declared_forecast_origin_must_be_the_questions_weather_origin`；突變 H3-04 |
| (4) 快照的 `note` | 本程式不改它（產品的固定文字，照 CL-S2-10 (4) 保留）；本程式的標準輸出與訊息都不含 `note` | AC(4) 的測試 |

本程式中沒有其他與 CL-S2-10 不同的固定文字：真實預報的出處仍是產品的 `FORECAST_SOURCE`（CL-S2-10 不涉及），`EV-AREA` 的出處由呼叫者給（D-6、C-2）。CL-S2-11 確認了 D-2（整份站點快照，C-3 結束）；程式不需要修改。

### 13.3 Verification（self-verification）

- `tests/test_e2_data_build.py`：**`56 passed`**（預設 temp root）；`--basetemp tests/.basetemp-e2d2`（repo 之內，執行後刪除）**`56 passed`**。
- **突變（第 3 輪，以修正後的程式重跑全部）**：`…/scratchpad/e2d2/mutate.py`（SHA-256 `2e31395d42d6a84b5176b7246688980c7a96e7da03b7eab7b8178355b8a76ed2`）新增 **H3-19**（接受另一個出處文字：cycle 1 的文字）與 **H3-20**（只差「E2 」字首的文字），其餘 39 個突變照舊。複本的 `build_data.py` SHA-256 `737c2159…7bc6` 等於 `589cc9c` 的檔；BASE `56 passed`；M00 被抓到。結果：**41 個突變中 40 個被抓到**（H3-01、H3-19、H3-20 都被 `test_ac2_simulated_forecast_is_marked_simulated_and_never_called_real` 抓到）；唯一沒有被抓到的仍是等價的 **H4-04**（第 8.2 節）。證據 `…/scratchpad/e2d2/mutation-results.json`（SHA-256 `baa500ec99690b8ff7284fe8d41ca189cd02b1649e5b2f2d902c9943f1a82d2b`）；第 2 輪的結果移到 `…/e2d2/round1/mutation-results-round2.json`。不進 git。
- **完整 pytest（fresh LF worktree）**：`git -c core.autocrlf=false worktree add --detach C:/Users/yotsu/AppData/Local/Temp/e2d2c2 589cc9c`；`git status --short` 空、兩個檔 `i/lf w/lf`；離線 venv（同第 8.4 節，jsonschema 4.26.0、pytest 9.2.0、streamlit 1.67.0），預設 temp root；2026-11-28T19:29:30+08:00 開始、19:37:36 結束：**15841 passed in 484.49s (0:08:04)**，exit 0，沒有 FAILED、ERROR、skipped、xfail。輸出 `…/scratchpad/e2d2/c2-full-pytest.txt`（SHA-256 `53610be927462a1e33ad5185f9cab5922ebd4f096ccafbcdc881c68e66ba8567`）。之後 worktree 的 `git status --short` 仍空，以 `git worktree remove` 移除；沒有執行 `git worktree prune`。
- 範圍：`git diff --name-only 194683f 589cc9c` 只有兩個檔（10 行增、7 行刪）；EF-6、FM-6、兩個 `prompts.py`、`runner.py` 沒有變更。私有資料閘門 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。沒有網路、API、LLM 或 GitHub 的呼叫；沒有讀 `data/`、`.env` 或 repo 外的凍結資料。

### 13.4 狀態

- R1-E2D2-01：已修正，等待 R2 的 closure review（由 Orchestrator 派工）。本節是 Executor 的 self-verification，不是 audit。
- 第 10 節的 C-1 由 CL-S2-10 (2)、(4) 處理、C-3 由 CL-S2-11 確認（DA 的裁決，本 Executor 只轉述其結論，不改上文）；其他 concerns 照舊。
- 沒有 push、PR 或 GitHub 寫入。
