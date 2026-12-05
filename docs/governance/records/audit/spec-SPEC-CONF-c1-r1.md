# Spec Integration Audit Record — SPEC-CONF v1（Cycle 1, R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ **SPEC-CONF v1**（`docs/governance/records/decisions/derivation-spec-conf.md`：§3 lane、§4 boundary、§5 DD-CONF-1～19、§6 Tickets CONF-1～CONF-7 與 §6.0 共通規則、§8 分配之 AB 部分、§9 SCONF-AC1～AC7 與已知不涵蓋清單、§10、§12 tracked items、§13，及 §16～§23 的 CL-CONF-1～CL-CONF-20、TI-CONF-UA-DOC、TI-CONF-LIVE-DOC、TI-CONF-LIVE-RUN）→ DA 決定 `decision-20261203-issue82-qda.md`、`-issue83-qda.md`、`-issue84-qda.md`、`-issue85-qda.md`、`-issue85-qda-2.md`、`decision-20261204-issue86-qda.md`、`-issue87-qda.md`、`-issue88-qda.md` → GitHub Issues **#82**（CONF-1）、**#83**（CONF-2）、**#84**（CONF-3）、**#85**（CONF-4）、**#86**（CONF-5）、**#87**（CONF-6）、**#88**（CONF-7）；acceptor 決定 **D-42**（Q-CONF-3）、**D-43**（Q-CONF-1）、**D-44**（Q-REM-3）、**D-49**（Q-CONF-2）（`decision-20261127-acceptor-authorizations.md`）；高風險類別 `decision-20261117-high-risk-categories.md` §3–§5；上游介面 `decision-20261204-spec-kb-phase-acceptance.md` 與 SPEC-ING phase acceptance |
| 受審 Subject | detached HEAD `05ca4db`（專用 git worktree `agsiaconf`）；**BASE** `b8ced6e`（SPEC-CONF v1 derivation commit）。各 Ticket 最終 audit subject（run record §8.1）：#82 `19799be`；#83 `29a9659`＋`7014834`；#84 `a69a786`＋`87a4d3f`；#85 `54d904e`＋`ccae591`；#86 `a2da0a6`＋`cdc357e`；#87 `ff18db9`＋`e0e69d4`；#88 `b16c15b`＋`6171bda` |
| Audit 種類 | **Spec Integration Audit of SPEC-CONF v1, R1 (full independent audit), cycle 1**（治理 §4.7；獨立 audit instance，**不是**任何 Ticket audit，亦不重開已閉合的 Ticket finding） |
| 角色 | `primary_reviewer`（agy，Minimal Operational Governance v2.2，Project Bindings m8／m9 O-7） |
| Run Record 引用 | `docs/governance/records/run/run-20261127-oc1-run7.md`（**事件 418** 為本次派工；事件 30 為 Bindings m8 生效；事件 334–418 與 §8.1 為 CONF-1～CONF-7 之執行、R1、派工者完整套件與結案紀錄） |
| 高風險類別 | **H-1**（憑證與付費）、**H-2**（私有騎乘資料與位置；送往語言模型與路線服務的內容）、**H-3**（宣稱與用語）、**H-4**（fail closed） |
| 審查日期 | 2026-12-04（`+08:00`） |

---

## 1. Assurance（Independence 與 Model Diversity）

### (a) Context Independence 四項 Properties（治理 §2.3）

1. **Independent context**：本審查以全新 agy 對話搭配 `--new-project` 啟動，未繼承 Executor、Design Authority 或前次審查之對話脈絡；僅以 dispatch pack 為入口，自行讀取契約、原始碼、測試與紀錄形成獨立判斷。
2. **Verifiable binding**：依 Project Bindings m8（run record 事件 30）與 m9 O-7，agy 為 preferred `primary_reviewer`。本次派工（run record **事件 418**）的 session 層級 binding 證據由派工者於本審查返回後依 Bindings §3.3 (3) 核對並記入 run record；本審查者記為 **NOT VERIFIED（pending dispatcher，見第 5 節 NV-3）**。
3. **Autonomous access**：本審查者僅在專用 git worktree（`agsiaconf`，無 `data/` 與 `.env`）內自行讀取追蹤中的檔案、執行非 AppTest 的目標 pytest、AST／用語掃描與非 AppTest 整合探針，並於自身 agy scratch 目錄下的暫存副本執行定向整合突變測試。未讀取或搜尋 worktree 以外之任何 repo 路徑，未接觸 `data/`、`.env`、任何憑證或網路服務，未執行 `experiments/` 下任何腳本。
4. **Self-written record**：本檔 `docs/governance/records/audit/spec-SPEC-CONF-c1-r1.md` 由本審查者親自寫入，為本 worktree 內唯一新增的檔案；未修改、未 stage 亦未 commit 任何其他檔案。

### (b) Model Diversity 與實際模型

- **Executors（#82～#88）**：依 run record 事件 344～418 及各 worklog 記載，均以 `gov-executor`（`claude-opus-5-5`／`high`）派工（Executor 之正式 binding 證據由派工者記於 run record，屬本審查 subject 之外）。
- **Primary Independent Reviewer（本 SIA）**：agy，**Gemini 4 Neon (Medium)**（本次派工 run record 事件 418 之 session 層級 binding 證據待派工者於返回後核對並記入 run record）。
- **判定**：因本次派工與 Executor 之正式 binding 證據尚未由本審查者驗證（屬派工者職責），依規則記為 **no model diversity claim**。

---

## 2. 審查範圍與執行之檢查

### 2.1 讀取的契約、紀錄、原始碼與測試

- 治理與契約：`.claude/agents/gov-primary-reviewer.md`、`docs/governance/project-bindings.md`、`Minimal_Operational_Governance_v2.2_Candidate.md`（§2.5–§5.4，含 §4.7）、`docs/governance/records/outcome-contract.md`、`docs/governance/records/decisions/derivation-spec-conf.md`（全文 §1–§23）、`decision-20261127-acceptor-authorizations.md`（D-29～D-58，含 D-42、D-43、D-44、D-49）、`decision-20261204-spec-kb-phase-acceptance.md`。
- Run record 與 Worklog：`docs/governance/records/run/run-20261127-oc1-run7.md`（§6 事件 352–418、§8.1 #82～#88 結案區塊）、`docs/governance/records/worklog/issue-86.md`。
- SPEC-CONF 程式碼：`src/moto_copilot/product/` 全部 9 檔（`__init__.py`、`files.py`、`config.py`、`components.py`、`resolver.py`、`route_tools.py`、`keys.py`、`backend.py`、`__main__.py`）、`src/moto_copilot/routing/http_transport.py`、`src/moto_copilot/planner/types.py`（`RouteTools` 與 `check_tool_evidence`）、`src/moto_copilot/planner/run.py`（`PlanContext`、`_bind_route_tools`、`_plan`）、`src/moto_copilot/planner/assemble.py`（`_SOURCE_ROUTING`、`evidence`）、`app/main.py`、`app/mtc_app/backend.py`、`form.py`、`page.py`、`session.py`、`results.py`、`texts.py`、`app/mtc_demo/backend.py`。
- 測試檔：`tests/product_synthetic.py`、`tests/test_app_product_entry.py`（全文）、`tests/test_product_live_routing.py`（全文）、`tests/test_product_route_tools.py`、`tests/test_app_weather.py`、`tests/test_planner_pln5.py`（CL-CONF-10 守衛）。

### 2.2 自行執行的指令與結果

所有 pytest 均於前景執行並帶入 `-p no:cacheprovider --basetemp=<agy scratch 子目錄>`。依派工與環境限制，**未執行** `tests/test_app_*.py`、`tests/test_ing_integration.py`、`tests/test_product_live_routing.py::test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off` 與完整 `python -m pytest -q` 套件（AppTest loopback 於本沙箱被封鎖且完整套件曾停住，見第 5 節 NV-2，執行證據由派工者於乾淨 worktree 之完整套件 `fs88` `17371 passed` 與 `fs88p8` `17371 passed` 提供）。

| # | 指令 / 檢查 | 結果 |
| --- | --- | --- |
| C1 | `git rev-parse HEAD; git log --oneline b8ced6e..05ca4db`、`git diff --name-status b8ced6e..05ca4db`、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | 失敗（exit 1：`fatal: not a git repository: .../moto-touring-copilot/.git/worktrees/agsiaconf`；worktree `.git` 指向沙箱外主 checkout）。所有 git 檢查記為 **NOT VERIFIED（pending dispatcher，見第 5 節 NV-1）** |
| C2 | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pt1 tests/test_product_resolver.py tests/test_product_backend.py tests/test_product_components.py tests/test_product_route_tools.py tests/test_product_cli.py tests/test_routing_throttle.py tests/test_routing_transport.py` | **`1 failed, 511 passed in 116.86s`**。唯一失敗為 `tests/test_product_components.py::test_ac6_the_station_snapshot_is_the_tracked_file_of_the_package`（第 555 行呼叫 `git ls-files --error-unmatch` 於沙箱回傳 exit 128，同 C1；該測試第 550–551 行之檔案路徑與 SHA-256 `b9282ad8…65d1` 核對均已通過，且該測試於派工者 `fs82`／`fs88`／`fs88p8` 全數通過） |
| C3 | 同 C2 加上 `-rxX`（`--basetemp=<scratch>\pt2`） | **`1 failed, 511 passed in 97.75s`**（同上 1 筆沙箱 git 失敗；**0 xfailed、0 xpassed、0 skipped**） |
| C4 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt3 tests/test_product_files.py tests/test_planner_route_tools.py tests/test_product_live_routing.py -k "not test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off"` | **PASS**：**`269 passed, 1 deselected in 13.95s`**（0 xfailed、0 xpassed、0 skipped） |
| C5 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt4 tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes tests/test_planner_pln5.py::test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization tests/test_planner_pln5.py::test_e9_nothing_outside_planner_llm_imports_it` | **PASS**：**`3 passed in 2.96s`**（凍結提示位元組與 CL-CONF-10 兩項守衛通過） |
| C6 | xfail／skip 標記掃描（12 個 SPEC-CONF 測試檔） | **PASS**：`HITS: []` |
| C7 | 獨立 AST 與用語掃描（`src/moto_copilot/product/`、`app/` 非 `ui0_*`、`src/moto_copilot/routing/http_transport.py`、核心 7 套件反向匯入、`product/__main__.py` 私有屬性） | **PASS**：`product/` 禁用匯入與 `print` 為 `[]`；核心套件匯入 `product` 為 `[]`；`app/` 的 `open`/`print`/`os.environ`/`os.getenv`/`st.secrets`/`dotenv`/`logging` 及非 `main.py` 匯入 `product` 為 `[]`；`product/__main__.py` 唯一底線屬性存取為第 321 行 `backend._staged`（CL-CONF-15）；E-7 禁用詞＋「一週」＋CL-CONF-8「警特報」掃描 `WORD_HITS: []`、`ALERT_HITS: []` |
| C8 | 非 AppTest `ConfiguredBackend` 來回行程整合探針（以合成世界、無情境檔、腳本化 client 回傳 `cited_doc_ids: ["KB-SYN-RAIN"]` 呼叫 `start_plan` 與 `mtc_app.results.weather_groups`） | **PASS**：`VALID: []`；`EVIDENCE_IDS: ['EV-ETA', 'EV-PROFILE', 'EV-ROUTE', 'EV-DUSK', 'EV-STATION', 'EV-FORECAST', 'EV-AREA']`；`CITATIONS: [{'doc_id': 'KB-SYN-RAIN', 'title': '合成降雨機率說明', 'locator': '合成章節'}]`；`GROUPS: [('去程', 1), ('回程（規則 3 的範圍：折返點之後的全部回程）', 1)]` |
| C9 | 獨立整合層突變測試（`<scratch>\run_mutations.py`，於 `<scratch>\mut_work2` 完整暫存副本執行並先確認 BASELINE PASS，完成後已清除） | **BASELINE PASS**（`1 passed, 46 deselected in 2.00s`）；**9／9 KILLED（均為 `rc=1` 斷言失敗）**：<br>• **MUT-1**（`product/backend.py:268` `new_context` 改建新 `ValhallaClient` 不共用 `self._engine`）→ KILLED（`test_product_live_routing.py`）<br>• **MUT-2**（`product/backend.py:268` `start_anchor` 改傳 `None`）→ KILLED（`test_product_backend.py`）<br>• **MUT-3**（`product/backend.py:273` `route_tools` 改傳 `None`）→ KILLED（`test_product_backend.py`）<br>• **MUT-4**（`product/resolver.py:224` `live` 分支改走 `snapshot_mode=True`）→ KILLED（`test_product_live_routing.py`）<br>• **MUT-5**（`product/resolver.py:296` 公路目的地改送公路自身錨點而非進入端錨點）→ KILLED（`test_product_live_routing.py`）<br>• **MUT-6**（`product/route_tools.py:145` 暮光終 `data_mode` 改用 `form.data_mode` 而非 `"snapshot"`）→ KILLED（`test_product_route_tools.py`）<br>• **MUT-7**（`planner/run.py:521` `_bind_route_tools` 移除綁定後 `_check_configuration`）→ KILLED（`test_planner_route_tools.py`）<br>• **MUT-8**（`planner/run.py:535-538` `_bind_route_tools` 移至 `prepare_route` 之後）→ KILLED（`test_planner_route_tools.py`）<br>• **MUT-9**（`routing/http_transport.py:140` `WIRE_USER_AGENT` 改為 `""`）→ KILLED（`test_routing_throttle.py`） |

---

## 3. 治理 §4.7 五個審查範圍之逐項結論

### 範圍 1：跨 Ticket Invariants（Cross-Ticket Seams & High-Risk Classes）— **PASS**

1. **CONF-1 → CONF-5 接縫（元件與 BE-3 就緒）**：`product/components.py:80-81, 348-352` 定義 `COMPONENT_CODES`（BE-3 七項接 `knowledge`），`pace` 每次 `readiness()` 重查；`product/backend.py:196-203` 結合 `self._planner is None` 回傳依 `COMPONENT_CODES` 排序的缺漏清單，`app/mtc_app/page.py:329-333` 先查 `TX_APP_MISSING` 再查 `TX_CONF_MISSING`（`knowledge` → 「說明用的知識庫」）。`ConfiguredBackend.profile_summary()` 恆回傳 `None`（`product/backend.py:205-207`），由頁面以 `app` 側 BE-4 讀 `profile_store()`（CL-CONF-4 (3)）。
2. **CONF-2／CONF-7 → `new_context` 接縫（路線解析與單一引擎）**：`product/backend.py:298-304, 339-341` 於設定檔合格時只建立一個 `ValhallaClient`（預設延遲匯入 `routing.http_transport.valhalla_client`），並以同一個 `clock` 與 `profile.start_anchor` 傳入每次 `new_context` 建立的 `ProductResolver`（`product/backend.py:267-269`）；`product/resolver.py:178-181, 213-228` 在 `snapshot` 模式不帶 `positions`、不呼 `clock`、不建網路物件，在 `live` 模式無引擎時回傳 `routing_unavailable`，有引擎時依 CL-CONF-17～19 傳入 `positions`（公路用進入端錨點、回程反向）與 `now=clock()`。突變 MUT-1、MUT-2、MUT-4、MUT-5 全數被殺。
3. **CONF-3 → `planner/run.py` 接縫（路線後工具綁定）**：`planner/types.py:933-952` 定義 `RouteTools`；`planner/run.py:387-388` 將 `route_tools` 置於 `PlanContext` 最後一欄（`knowledge` 之後，預設 `None`）；`planner/run.py:508-538` 於 `_resolve` 成功後、`prepare_route` 之前呼叫一次 `_bind_route_tools`，以 `dataclasses.replace` 取代四項佔位並重執行 `_check_configuration`（CL-PLN-16、TL-5），失敗即以固定訊息例外向上傳（非 Outcome）。突變 MUT-3、MUT-7、MUT-8 全數被殺。
4. **CONF-3 → CONF-4 接縫（依路線工具 → 天氣表）**：`product/route_tools.py:142-155` 以 `segment_route`、`map_segments`、`dusk_for_route(..., data_mode="snapshot")`、`station_inputs(..., evidence=True)`、`events_for`/`no_source`、`build_rule3_input` 建構 `RouteTools`；`app/mtc_app/results.py:455-542` 讀取 `candidate["weather"]`，依 `in_rule3_range` 分組與相鄰相同值合併（D-42），`null` 顯示 `UNKNOWN`（不為低降雨機率），必附 `TX_CONF_HORIZON`，路線確認區塊在 `route_source == "routing"` 最後附 `TX_CONF_OSM`（`results.py:265-267`），與 `planner/assemble.py:149` 的 `EV-ROUTE` OSM 出處一致。突變 MUT-6 被殺。
5. **CONF-6 → CONF-5 接縫（CLI 與後端介面）**：`product/__main__.py:315-321, 334-363` 使用同一 `load_backend` 與 `read_target_gpx`，AST 確認（C7）唯一私有屬性存取為第 321 行 `_held_bytes` 中的 `backend._staged`（CL-CONF-15），且追問輸出經白名單遮蔽 `source_text`（`__main__.py:256-291`，CL-CONF-13）。
6. **CONF-7 → `http_transport.py` 接縫（節流與 User-Agent）**：`routing/http_transport.py:68-70, 75-112, 133-141, 153-160` 將每個真實 HTTPS 請求導經 `THROTTLE.run(host, ...)`（`MIN_INTERVAL_S = 1.0`，`threading.Lock` 序列化、同主機間隔 ≥ 1 秒）並覆寫 `User-Agent` 為固定 `WIRE_USER_AGENT = "moto-touring-copilot (+https://github.com/yotsubamomo/moto-touring-copilot)"`（D-49）。突變 MUT-9 被殺。
7. **高風險類別（H-1～H-4）**：
   - **H-1**：`product/keys.py:28-44` 只讀 `ANTHROPIC_API_KEY`、不回傳值；`SpendAuthorization` 在 `src/` 中僅於 `product/backend.py:293` 建立一次（C5 通過）；`app/` 不讀環境變數或 `.env`（C7）。
   - **H-2**：無預設資料路徑；GPX 僅存記憶體 `GpxHolder`；`app/mtc_app/form.py:176-185` 使 `SUBMITTED.gpx` 僅存 SHA-256；`live` 路線請求僅送公開錨點座標（`test_product_live_routing.py:278-285`）；送往語言模型的內容經 `planner.llm.privacy` 檢查。
   - **H-3**：全程式與文字常數通過 E-7＋「一週」＋CL-CONF-8 掃描（C7）；`EV-ROUTE` 與 `TX_CONF_OSM` 出處一致。
   - **H-4**：缺漏元件止步於 BE-3；`route_tools` 失敗為例外非 Outcome；預報未涵蓋為 `UNKNOWN`；`null` 天氣不顯示為低降雨機率；ER-1 攔截例外清除結果只顯 `TX_APP_INTERNAL`。

### 範圍 2：Spec-level AC Coverage（SCONF-AC1～AC7、分配之 AB 部分與已知不涵蓋清單）— **FAIL（SCONF-AC2 未完整涵蓋）**

#### (A) SCONF-AC1～AC7 逐項判定

| 編號 | 判定 | 證據與說明 |
| --- | --- | --- |
| **SCONF-AC1** | **COVERED** | Run record §8.1 全部七張 Ticket（#82 CONF-1～#88 CONF-7）結案區塊 P1～P8 成立，無任何放掉（CONF-6、CONF-7 均依 D-44 完成並 R1 PASS）。 |
| **SCONF-AC2** | **NOT COVERED（部分缺口 → Blocking Finding SIA-SCONF-01）** | 逐項核對 `tests/test_app_product_entry.py::test_ac3_ac2_ac1_through_main_config`（L366-378）與 `two_plans`（L381-436）：<br>• 合成世界（ING-2 保存區、KB-1 詞彙表與知識庫、錨點、快照、預報、暮光終、鄉鎮檔）經 `app/main.py --config` 完成來回行程：已具備（執行由派工者 `fs88`／`fs88p8` 提供）。<br>• `PlanResult` 通過 `validate_plan_response`：由 `planner.assemble.plan_result`（AS-7）隱含保證，測試本身未另行斷言。<br>• **缺口 1**：規則 1～4 的 Evidence 順序（`EV-DUSK`、`EV-STATION`、無情境檔時無 `EV-ROAD`、`EV-FORECAST`、`EV-AREA`）在 `tests/test_app_product_entry.py` **完全未斷言**（`test_product_route_tools.py` 僅於單向非 `main.py` 測試部分 Evidence 鍵，未驗證該順序）。<br>• **缺口 2**：天氣表的回程是規則 3 的範圍——`two_plans` L406-409 僅斷言 `len(frames) == 2` 與文字含「低降雨機率」，**未斷言**回程群組標題 `TX_WX_GROUP_RETURN` 或回程路段 `in_rule3_range` 對應。<br>• **缺口 3**：說明有知識庫的出處（KB-2）——**明確未涵蓋**：`FakeClient.create`（`tests/test_app_product_entry.py:144-145`）固定回傳 `"cited_doc_ids": []`，導致 `explanation["citations"]` 為空，畫面上從未渲染或驗證任何知識庫出處。<br>• **缺口 4**：畫面上的每一個時間、距離、百分比可追溯到 `PlanResult`——在 `tests/test_app_product_entry.py` **完全未斷言**（`test_app_weather.py:629` 僅以示範結果核對天氣區）。<br>（註：C8 探針已確認**產品程式本身**在回傳 `cited_doc_ids: ["KB-SYN-RAIN"]` 時能正確產生上述 Evidence 順序、知識庫出處與天氣分組；缺口在於 Spec 層級整合測試證據本身，詳見 SIA-SCONF-01。） |
| **SCONF-AC3** | **PARTIALLY VERIFIED（git 部分 NOT VERIFIED，pending dispatcher）** | 凍結提示位元組測試 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 通過（C5）；`planner/llm/` 之 CL-CONF-10 兩項守衛通過（C5）。惟 `git diff --name-status b8ced6e..05ca4db`（核對 D-39 凍結路徑、`planner/llm/` 不變及列出其他非 SPEC-CONF commits 的檔案）因沙箱無法執行 git 記為 **NOT VERIFIED（NV-1，pending dispatcher）**；`TI-CONF-E2-VERIFY` 屬已知 tracked item。 |
| **SCONF-AC4** | **COVERED** | 閱讀 `product/keys.py`、`product/backend.py`、`app/` 與測試（C2–C5、C7）：測試全程無真實 Anthropic client、無網路；假金鑰不輸出；`app/` 不讀環境變數或 `.env`（C7）；`src/` 僅 `product/backend.py:293` 在設定檔 `planner` 存在時建立 `SpendAuthorization`（C5）。 |
| **SCONF-AC5** | **PARTIALLY VERIFIED（git 部分 NOT VERIFIED，pending dispatcher）** | 合成座標（10°N, 20°E 附近或 ≤1°）與 2030 年時刻、僅用 `tmp_path`、畫面與 CLI 輸出不含路徑／檔名／座標（`test_product_cli.py`、`test_app_product_entry.py`、C2–C4）。惟 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0 因沙箱無法執行 git 記為 **NOT VERIFIED（NV-1，pending dispatcher）**。 |
| **SCONF-AC6** | **COVERED（附 Low non-blocking SIA-SCONF-02）** | 本審查者對 `app/`（非 `ui0_*`）、`src/moto_copilot/product/`、`src/moto_copilot/routing/http_transport.py` 執行 E-7 詞表＋「一週」＋CL-CONF-8 掃描結果為 0 命中（C7），且 `tests/test_app_weather.py:542, 613-626` 對全部新文字與天氣畫面含「一週」掃描。惟 `tests/test_app_product_entry.py:351-355` 的 `check_wording` 漏列「一週」（記為 Low non-blocking **SIA-SCONF-02**）。 |
| **SCONF-AC7** | **COVERED** | BE-3 缺漏元件止步於 `readiness()`（`app/mtc_app/session.py:145-148`、`product/backend.py:196-203`）；`route_tools` 錯誤為例外非 Outcome（`planner/run.py:508-522`、C4）；預報未涵蓋為 `UNKNOWN` 非 `PASS`（`test_product_route_tools.py:343-378`、C2）；Snapshot Mode：CONF-7 完成後，`live_routing = False` 分支由 `tests/test_app_product_entry.py`（CL-CONF-16 autouse fixture 固定為 False）覆蓋，`live_routing = True` 分支由 `tests/test_product_live_routing.py`（`test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off` 等）覆蓋，兩分支共同符合 DD-CONF-9 與 CL-CONF-16（AppTest 執行由派工者 `fs88`／`fs88p8` 提供）。 |

#### (B) 分配到的 OC-1 Acceptance Boundary 部分（`derivation-spec-conf.md` §8）

- **AB-1（僅接線）**：程式接線已由 CONF-1～CONF-5 實作，但作為端到端接線證據的 **SCONF-AC2** 存在測試覆蓋缺口（SIA-SCONF-01），尚未完整涵蓋；實際執行屬 W-LIVE-2。
- **AB-5（產品端）**：`ProductRouteTools` 與 `results.render_weather` 之接線與預報涵蓋限制已由 CONF-3、CONF-4 涵蓋（真實授權碼回應屬 W-LIVE-2）。
- **AB-8（天氣部分）**：DELTA §10、CR-C5、CR-C6、TI-SRC-HORIZON 已由 CONF-4 涵蓋。
- **AB-2**：正式入口以詞彙表解析與路線解析已由 CONF-1、CONF-2 涵蓋。
- **AB-10**：NFR1 畫面全面可追溯性在正式入口整合測試上受 SIA-SCONF-01 影響；NFR2／NFR4／NFR5 已由程式與現有測試涵蓋（git 私有資料 gate 屬 NV-1）。
- **AB-13**：待 SIA-SCONF-01 關閉與 SIA closure 後交 DA phase acceptance。

#### (C) 已知不涵蓋清單（NOT COVERED — 依 §9 與派工明確不記為已涵蓋）

以下項目均明確記為 **NOT COVERED**：
1. 以真實檔案、真實 API、真實預報執行（W-LIVE-2）。
2. E2 路線快照的 `request_key` 是否與產品請求相同（TI-CONF-E2KEY，NOT VERIFIED；屬 W-LIVE-2）。
3. `PLANNER_ACQUIRE`（R-1）。
4. 跨縣市的規則 3（D-31）。
5. 即時路況（TDX）。
6. 多個瀏覽器 session 同時規劃時共用支出上限之外的行為（上限本身由 `SpendLedger` 鎖保證）。
7. Streamlit 於伺服器重啟前保留的 `cache_resource`。
8. 真實 HTTPS／Valhalla 請求（**TI-CONF-LIVE-RUN**）。

#### (D) 已知 Tracked Items（非 Finding）

`TI-CONF-E2-VERIFY`、`TI-CONF-DOC`、`TI-CONF-UA-DOC`、`TI-CONF-LIVE-DOC`（以上均屬 SPEC-DOC v3）、`TI-CONF-FUEL-FMT`、`TI-CONF1-SCHEME5`、`TI-86-VIA-MAIN`、`TI-KB-ANCHOR`、`TI-CONF-LIVE2-FILES`、`TI-CWA-LIMIT`、`R-1`。

### 範圍 3：整合行為 — **PASS（產品行為）／BLOCKING（整合測試證據缺口見 SIA-SCONF-01）**

- 非 AppTest 目標測試 511＋269＋3＝783 項通過（另 1 筆沙箱 git 失敗，見 C2–C5），無 xfail／skip。
- C8 非 AppTest 來回行程整合探針證實 `load_backend` → `new_context` → `start_plan` → `ProductResolver` → `ProductRouteTools` → `LlmPlanner`（含 KB 檢索與引用）→ `mtc_app.results.weather_groups` 全鏈路整合運作正確。
- C9 獨立整合層突變測試 9／9 KILLED（`rc=1`），驗證 `product/backend.py`、`product/resolver.py`、`product/route_tools.py`、`planner/run.py`、`routing/http_transport.py` 關鍵跨 Ticket 接縫均受現有測試保護。

### 範圍 4：最終 Subject 的 Verification 與 Audit Coverage — **PARTIAL（受 SIA-SCONF-01 與 NV-1/NV-2 限制）**

- 七張 Ticket（#82～#88）皆已完成 R1 PASS 與 P8 worklog 結案（run record §8.1）。
- 派工者於乾淨 worktree（Python 3.11.2 全新 venv）執行完整套件：`fs88`（`6171bda`）`17371 passed`、`fs88p8`（`9603909`）`17371 passed`（run record 事件 417、418）。
- 惟本 SIA 發現 `SCONF-AC2` 的四項 Spec 層級斷言在既有 7 張 Ticket 的測試聯集中未被涵蓋（SIA-SCONF-01），故最終 subject 的 Spec 層級 verification coverage 尚未完整。

### 範圍 5：Traceability 與 Boundary 符合性 — **PASS（不改變 accepted 語義）**

- 契約鏈 OC-1 → SPEC-CONF v1（含 CL-CONF-1～CL-CONF-20）→ 8 份 DA decision records → Issues #82～#88 → D-42、D-43、D-44、D-49 完整可追溯；未擴張 Must、未恢復 Scope Reduction、未改變 accepted 語義。
- **非 OC-1 最後一份未結 Spec**：SPEC-DOC v3（DOC-12、DOC-13 與其 SIA）與 W-LIVE-2 Phase B 仍未結案，故治理 §4.7「全部 derived Specs 合起來涵蓋整個 acceptance boundary」之最終核對本次不觸發。

---

## 4. Findings

| ID | Severity | Blocking | 依據條款 | 證據與說明 | 必要修正 / Disposition 與 Owner |
| --- | --- | --- | --- | --- | --- |
| **SIA-SCONF-01** | **High** | **Blocking** | `derivation-spec-conf.md` §9 **SCONF-AC2**；治理 §4.7（每條 Spec AC 須有對應 evidence 與 PASS／FAIL 判定） | `tests/test_app_product_entry.py::test_ac3_ac2_ac1_through_main_config`（L366-378）與 `two_plans`（L381-436）未涵蓋 SCONF-AC2 的四項明確要求：<br>1. **KB 出處未測**：`FakeClient.create`（L144-145）固定回傳 `"cited_doc_ids": []`，使 `explanation["citations"]` 恆空，未在 `app/main.py --config` 畫面驗證知識庫出處（KB-2）。<br>2. **規則 1～4 Evidence 順序未測**：`two_plans` 未檢查 `result["evidence"]` 依序含 `EV-DUSK`、`EV-STATION`、（無情境檔時無 `EV-ROAD`）、`EV-FORECAST`、`EV-AREA`。<br>3. **天氣表回程＝規則 3 範圍未測**：`two_plans` L406-409 僅斷言 `len(frames) == 2`，未驗證回程群組標題 `TX_WX_GROUP_RETURN` 與回程路段 `in_rule3_range` 對應。<br>4. **畫面數值全面可追溯未測**：未驗證畫面上每一個時間、距離、百分比可追溯到 `PlanResult`（且 `validate_plan_response(result) == []` 未於測試中直接斷言）。<br>（註：此為 Spec 層級整合測試證據缺口，非重開 CONF-5；C8 探針確認產品程式本身行為正確。） | **必要修正**：比照 SPEC-ING（ING-4）與 SPEC-KB（KB-3）前例，經 **Design Authority** 裁決歸屬（新增專屬整合測試 Ticket 如 `tests/test_conf_integration.py`，或授權擴充 `tests/test_app_product_entry.py`），補齊以 `app/main.py --config` AppTest 驗證 SCONF-AC2 全部六項條件之測試，並以派工者乾淨 worktree 完整 pytest 通過後進入 R2。<br>**Required authority**：Design Authority（決定測試歸屬與檔案範圍）。 |
| **SIA-SCONF-02** | **Low** | **Non-blocking** | `derivation-spec-conf.md` §9 **SCONF-AC6**（全頁禁用說法掃描：E-7 詞表加「一週」） | `tests/test_app_product_entry.py:351-355` 的 `check_wording` 檢查 `("P90", "百分位", "分位數", "Google Maps", "只留在", "這台電腦", "已驗證")` 與 CL-CONF-8，**遺漏「一週」**。因 `tests/test_app_weather.py:542, 613-626` 已針對全部新文字與天氣畫面含「一週」掃描，且本審查者 C7 掃描 `app/`（非 `ui0_*`）、`product/`、`http_transport.py` 確認 0 處含「一週」，不構成產品用語違規。 | **Disposition**：於處理 SIA-SCONF-01 時一併補上「一週」（或 accept-as-is 留待下次經授權之測試維護）。<br>**Owner**：Executor／Design Authority。 |

---

## 5. NOT VERIFIED 項目

| ID | 項目 | 原因 | Required Authority |
| --- | --- | --- | --- |
| **NV-1** | 所有 git 檢查：`git rev-parse HEAD`、`git diff --name-status b8ced6e..05ca4db`（SCONF-AC3 之 D-39 凍結檔與 `planner/llm/` 不變核對、非 SPEC-CONF commits 之檔案清單）、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0（SCONF-AC5 私有資料 gate），以及 `test_ac6_the_station_snapshot_is_the_tracked_file_of_the_package` 內的 `git ls-files --error-unmatch` | agy 沙箱無法存取位於 worktree 以外之主 checkout `.git/worktrees/agsiaconf`（exit 1／128） | Orchestrator／派工者（於主 checkout 補驗並記入 run record） |
| **NV-2** | AppTest 測試執行（`tests/test_app_*.py`、`tests/test_ing_integration.py`、`tests/test_product_live_routing.py::test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off`）與完整 `python -m pytest -q` 套件 | agy 沙箱封鎖 loopback socket 且完整套件曾停住；依派工指示不執行，執行證據由派工者乾淨 worktree 完整套件 `fs88`（`6171bda`，`17371 passed`）與 `fs88p8`（`9603909`，`17371 passed`）提供 | Orchestrator／派工者 |
| **NV-3** | 本次派工（run record 事件 418）與 Executors 之正式 binding 證據 | 依 Bindings §3.3 (3)，由派工者於本審查返回後核對 session log 與 transcript 並記入 run record | Orchestrator／派工者 |
| **NV-4** | 真實設定檔、真實 `.env`、真實 API、真實預報與暮光終、私有騎乘資料保存區、TI-CONF-E2KEY 及真實 HTTPS／Valhalla 路線請求（TI-CONF-LIVE-RUN） | 超出合成資料 SIA 範圍並受 RB-3、RB-4、RB-7 保護（屬 W-LIVE-2 或未來另行授權之 work item） | Acceptor |

---

Verdict: BLOCKING
