# Decision record — SPEC-CONF v1 的 Design Authority phase acceptance

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261204-spec-conf-phase-acceptance`（v1） |
| 日期 | 2026-12-04 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 424；HEAD `6205a90`，branch `oc1-run7-e2`） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；SPEC-CONF 分配到的部分：AB-1（只有接線）、AB-5（產品端）、AB-8（天氣部分）、AB-2、AB-10、AB-13（`derivation-spec-conf.md` §8） |
| Spec | **SPEC-CONF v1**＝`derivation-spec-conf.md` §1～§15（`b8ced6e`）＋ §16～§24 的 CL-CONF-1～CL-CONF-24 與其中的 tracked items（只附加；`b579eca`、`fdf85a0`、`2ff0770`、`ced08f1`、`a3fbcae`、`91fd475`、`9744942`、`c2f8d73`、`4437092`）。依 CL-CONF-22，SCONF-AC1 讀作 CONF-1～CONF-8 |
| Tickets | Formal：#82（CONF-1）、#83（CONF-2）、#84（CONF-3）、#85（CONF-4）、#86（CONF-5）、#87（CONF-6）、#88（CONF-7）、#95（CONF-8），八張都依 run record §8.1 結案。沒有 Lightweight 項目（§7）。CONF-6、CONF-7 沒有放掉（D-44：期限內照原計畫做） |
| 受審 subject | SIA cycle 1 R2 的整合 subject **`38dcd82`**（S2）；R1 的 subject `05ca4db`；BASE `b8ced6e`（SPEC-CONF v1 的 derivation commit） |
| **結論** | **接受（ACCEPT）SPEC-CONF v1 的 phase acceptance，沒有附加條件**，範圍見第 2 節。第 6 節指示 1、2 的核對由 Orchestrator 記錄；任一項不符時本 record 不生效。§9 的已知不涵蓋項目照舊記為 NOT COVERED（第 3 節）。**沒有任何 AB 因本 Spec 或本 record 記為 PASS**：AB-1、AB-5 另須實際執行的證據（W-LIVE-2），AB 的判定屬 W-OC1-JUDGE（第 5 節）。不改變 accepted 語義；沒有 escalation；不是 release authorization |

## 1. 裁決的依據

### 1.1 SIA 已 closure（治理 §4.7；orch-default §7 P10）

SPEC-CONF v1 的 Spec Integration Audit 是 cycle 1 的兩份 record，本 record 兩份都引用：

| Record | Subject | Verdict | 內容 | Binding（派工者核對） |
| --- | --- | --- | --- | --- |
| `docs/governance/records/audit/spec-SPEC-CONF-c1-r1.md`（R1，全面 audit） | `05ca4db`（BASE `b8ced6e`） | **BLOCKING** | SIA-SCONF-01（High，blocking：SCONF-AC2 的四項 Spec 層級斷言在 Ticket 測試的聯集中沒有證據）；SIA-SCONF-02（Low，non-blocking：`check_wording` 缺「一週」） | 事件 419：`init` model `gemini-4-neon-medium`、新對話 1 個、`promptLength` 13816 等於 pack 位元組、web 工具 0；SHA-256 `689ad824…d7a1` |
| `docs/governance/records/audit/spec-SPEC-CONF-c1-r2.md`（R2，closure review，範圍依 CL-CONF-24） | `38dcd82`（回歸基準 `05ca4db`） | **PASS** | (a) SIA-SCONF-01 已解決；(b) 沒有回歸；(c) 修正沒有暴露 blocking defect。blocking 0、non-blocking 0 | 事件 424：`init` model `gemini-4-neon-medium`、新對話 1 個、`promptLength` 12700 等於 pack 位元組、web 工具 0；SHA-256 `8cd16712…ba4b` |

兩份都是 agy `primary_reviewer`、fresh context，是獨立的 audit instance，不是任何 Ticket 的 R1／R3。R2 依治理 §4.4 重讀了 R1 record 與修正後的證據，沒有延長 cycle，沒有派 Alternate Review。SIA cycle 1 以 R1（BLOCKING）＋R2（PASS）closure。本 DA 沒有重算兩份 record 的完整雜湊（本 session 的 Bash 無法執行，見第 7 節），由 Orchestrator 依第 6 節指示 1 重算並記錄。

R1 涵蓋了 §4.7 的五個範圍：範圍 1 跨 Ticket invariants（CONF-1→CONF-5 的元件與 BE-3 就緒、CONF-2／CONF-7→`new_context` 的單一引擎、CONF-3 的 `_bind_route_tools`、CONF-3→CONF-4 的依路線工具與天氣表、CONF-6→CONF-5 的 CLI 介面、CONF-7 的節流與 User-Agent，H-1～H-4 逐項）PASS；範圍 2 只有 SCONF-AC2 未涵蓋；範圍 3 整合行為 PASS（非 AppTest 目標測試 783 passed，獨立突變 MUT-1～MUT-9 都被殺）；範圍 4 受 SIA-SCONF-01 與 NV-1、NV-2 限制；範圍 5 traceability 與 boundary PASS。R2 依 CL-CONF-24 只核對 SIA-SCONF-01 的修正、回歸與修正暴露的缺陷，不重審範圍 1、3、5 與 SCONF-AC4、AC6、AC7；這符合治理 §4.4、§4.7（closure review 不是第二次全面 audit）。

R1 範圍 5 與 R2 都確認 SPEC-CONF 不是 OC-1 最後一份未結的 Spec（SPEC-DOC v3 與 W-LIVE-2 仍未結），所以「全部 derived Specs 合起來涵蓋整個 boundary」的核對這次不觸發。本 DA 同意。

### 1.2 SIA 的 NOT VERIFIED 項目都已處理

| 項目 | 處理 | 依據 |
| --- | --- | --- |
| R1 NV-1：git（SCONF-AC3 的凍結路徑、SCONF-AC5 的私有檔計數、`test_ac6` 的 `git ls-files`） | 派工者補驗：`git diff --name-status b8ced6e..05ca4db` 在 `experiments/`、`planner/llm/`、`ingest/`、`pace/`、`contracts/` 上是空的；私有檔計數 0（事件 419）。`test_ac6_the_station_snapshot_is_the_tracked_file_of_the_package` 在派工者的完整套件中通過（`fs82`、`fs88`、`fs88p8`） | 事件 417～419 |
| R1 NV-2：AppTest 與完整套件 | 派工者在乾淨 worktree、Python 3.11.2 全新 venv：`fs88`（`6171bda`）`17371 passed`、`fs88p8`（`9603909`）`17371 passed` | 事件 417、418 |
| R1 NV-3、R2 NV-3：binding | 見 1.1 | 事件 419、424 |
| R2 NV-1：git（延伸 SCONF-AC3、AC5 到 S2） | 派工者：`05ca4db..38dcd82` 只有 `A tests/test_conf_integration.py` 與 `docs/governance/records/**`；逐 commit 的路徑中只有 `725ff4e` 新增該測試檔；`src/`、`app/`、既有測試、`experiments/` 沒有差異；私有檔計數 0 | 事件 423、424；R2 第 3 節 (b) |
| R2 NV-2：AppTest 與完整套件 | `fs95`（`2035bde`）`17377 passed`（1176 秒）、`fs95p8`（`81305f6`）`17377 passed`（1198 秒），都含 `tests/test_conf_integration.py` 的 6 個測試（含 AppTest 測試）；`81305f6..38dcd82` 只差 run record | 事件 422、423 |
| R1／R2 NV-4：真實設定、`.env`、API、預報、保存區、TI-CONF-E2KEY、真實 HTTPS／Valhalla 請求 | 照舊記為 NOT COVERED，見第 3 節 | — |

完整套件的證據在 `81305f6`，SIA 的 subject 是 `38dcd82`；兩者之間只有 run record 的變更（R2 第 3 節 (a) 3）。

### 1.3 SCONF-AC1～AC7 在 subject `38dcd82` 上成立

| 編號 | 判定 | 依據 |
| --- | --- | --- |
| SCONF-AC1（依 CL-CONF-22：CONF-1～CONF-8 依 orch-default §7 結案） | 成立 | run record §8.1 的八個結案區塊，P1～P8 都成立，P9 由 SIA 承擔：#82（`19799be`）、#83（`29a9659`＋`7014834`）、#84（`a69a786`＋`87a4d3f`）、#85（`54d904e`＋`ccae591`）、#86（`a2da0a6`＋`cdc357e`）、#87（`ff18db9`＋`e0e69d4`）、#88（`b16c15b`＋`6171bda`）、#95（`725ff4e`＋`2035bde`）。八份 Ticket R1 record 都是 `Verdict: PASS`（本 DA 讀了各 record 的 Verdict 行）。CONF-6、CONF-7 沒有放掉，所以 §6.6、§6.7 的「放掉時的揭露文字」不適用（第 4 節） |
| SCONF-AC2（依 CL-CONF-22 (a)～(g)） | 成立 | 證據是 CONF-8 結案 subject 中的 `tests/test_conf_integration.py::test_sconf_ac2_a_round_trip_through_main_config_in_snapshot_mode`（AppTest 執行 `app/main.py`、`sys.argv` 含 `--config`、在 Snapshot Mode 按一次「規劃」）。R2 以閱讀逐項判定 (a)～(g) COVERED，並重跑對照 (8) 與 M1、M2、M3、M3b，都被殺；CONF-8 的 R1 也逐項判定 (a)～(g) covered。AppTest 的實際執行由 `fs95`、`fs95p8` 證明。本 DA 讀了新檔的模組說明（第 1～27 行）：H-3 的用語（腳本化的回覆不是語言模型的行為、不是 AB-1、W-LIVE-2 或 E2 的結果、合成的路線與知識庫條目、Snapshot Mode 的結果是資料快照）都已寫明。CONF-5 AC(3) 仍是 AB-1 接線的輔助證據 |
| SCONF-AC3 凍結 | 成立 | `b8ced6e..05ca4db`：D-39 的凍結路徑（FM-6 的 `contracts/`、`ingest/`、`pace/`、`experiments/e1_lite/`；`experiments/freeze/`、`experiments/e2/`，含 `experiments/e2/prompts.py`）與 `planner/llm/`（含 `planner/llm/prompts.py`、`budget.py`、`transport.py`）的差異都是空的（事件 419）；凍結位元組測試 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在 R1 C5 通過，也在派工者的完整套件中通過；`05ca4db..38dcd82` 不碰 `src/`、`experiments/`（R2）。依 CL-CONF-22，`<最終 subject>` 是 `38dcd82`。EF-6 鍵集合在 HEAD 上不同是 §4 第 9 項預期的結果（TI-CONF-E2-VERIFY），E2 的重現以凍結 commit 為準，不是本項的未完成部分 |
| SCONF-AC4 憑證與付費 | 成立 | R1 C5（CL-CONF-10 的兩個守衛：`src/moto_copilot` 中 `SpendAuthorization` 的呼叫恰好一個，在 `product/backend.py`）、C7（`app/` 沒有 `open`、`os.environ`、`os.getenv`、`st.secrets`、`dotenv`）；CONF-5 AC(1) 的假金鑰全文掃描；CONF-8 AC(9)、AC(10)（假金鑰不出現在畫面、session state、標準輸出與錯誤；不開啟 repo 根目錄的 `.env`；`client_factory` 一律注入）。R2 不重審本項（CL-CONF-24），`05ca4db..38dcd82` 不碰 `src/`、`app/`，所以 R1 的判定延伸到 S2 |
| SCONF-AC5 隱私 | 成立 | 私有檔計數在 `05ca4db` 與 `38dcd82` 都是 0（事件 419、423）；合成的座標與 2030 年的時刻、只用 `tmp_path`（R1 範圍 2；CL-CONF-3 允許沿用已審查的合成 fixture）；畫面與 CLI 的輸出不含路徑、檔名或座標（`test_product_cli.py`、`test_app_product_entry.py`；CL-CONF-13 的追問遮蔽）；CONF-8 沒有寫 GPX |
| SCONF-AC6 用語 | 成立 | R1 C7：E-7 的詞表加「一週」與 CL-CONF-8 的警特報規則，對 `app/`（`ui0_*` 以外）、`product/`、`http_transport.py` 掃描 0 命中；`tests/test_app_weather.py` 對全部新文字與天氣畫面掃描含「一週」；正式入口規劃後整頁含「一週」的掃描由 CONF-8 AC(9) 承擔（CL-CONF-23）。SIA-SCONF-02 依 CL-CONF-23 accept-as-is（TI-CONF5-WORDING，第 4 節） |
| SCONF-AC7 fail closed | 成立 | R1：元件缺少時止於 BE-3 的 `readiness()`；`route_tools` 的錯誤是例外而不是 Outcome（MUT-7、MUT-8 被殺）；預報不涵蓋時是 UNKNOWN；Snapshot Mode：CONF-7 之後 `live_routing` 是 True，False 分支由 `tests/test_app_product_entry.py`（CL-CONF-16 的 fixture）、True 分支由 `tests/test_product_live_routing.py` 共同證明 DD-CONF-9。「沒有 CONF-7 時不能關閉」的條件仍由 False 分支證明；CONF-7 結案之後正式入口的開關可以切換，這是 DD-CONF-9 寫定的結果（第 6.1 節的限制） |

### 1.4 Ticket 的結案與 findings

| Ticket | R1 | Findings 與 DA concern 的處置 |
| --- | --- | --- |
| #82 CONF-1 | PASS（`issue-82-c1-r1.md`） | R1-82-01 accept-as-is → TI-CONF1-SCHEME5；R1-82-02 在 P8 更正；C-1、C-2 → CL-CONF-4、CL-CONF-5 |
| #83 CONF-2 | PASS（`issue-83-c1-r1.md`） | 沒有 finding；C-1 → CL-CONF-1（targeted correction `7014834`），C-2、C-3 → CL-CONF-2、CL-CONF-3 |
| #84 CONF-3 | PASS（`issue-84-c1-r1.md`） | 沒有 finding；C-1 → CL-CONF-6（`87a4d3f`）；O-1～O-3 → CL-CONF-7 |
| #85 CONF-4 | PASS（`issue-85-c1-r1.md`） | 沒有 finding；C-1、C-2 → CL-CONF-8、CL-CONF-9（`ccae591`） |
| #86 CONF-5 | PASS（`issue-86-c1-r1.md`） | R1-86-01 accept-as-is → TI-86-VIA-MAIN；C-1～C-3 → CL-CONF-10～CL-CONF-12；O-1 → TI-CONF-FUEL-FMT。AC(7) 的瀏覽器紀錄依 `decision-20261204-issue86-qda.md` §6.2 沿用、`form.py` 位元不變由派工者補驗 |
| #87 CONF-6 | PASS（`issue-87-c1-r1.md`） | R1-87-01 accept-as-is；C-1～C-3 → CL-CONF-13～CL-CONF-15（`e0e69d4`） |
| #88 CONF-7 | PASS（`issue-88-c1-r1.md`） | 沒有 finding；C-1～C-4 → CL-CONF-16～CL-CONF-20、TI-CONF-UA-DOC、TI-CONF-LIVE-DOC、TI-CONF-LIVE-RUN |
| #95 CONF-8 | PASS（`issue-95-c1-r1.md`） | 沒有 finding；CC-1～CC-5 由 R1 判定在契約內（CC-3 的 AC(10) 讀法依 CL-KB-8） |

SIA 的 findings：SIA-SCONF-01 由 CONF-8 解決，R2 確認關閉；SIA-SCONF-02 依 CL-CONF-23 處置。沒有待處置的 blocking 或 non-blocking finding。

### 1.5 未決的 design ambiguity

**沒有。** CL-CONF-1～CL-CONF-24 已處理 CONF-1～CONF-8 與 SIA 的全部 concerns。尚未關閉的 tracked items 都有 owner（第 4 節），沒有一項是 SCONF-AC 的未完成部分。

本 DA 讀程式時有一項觀察，不影響任何 SCONF-AC，也不重開任何已閉合的 finding：**DD-CONF-6 的理由寫「citations 已有 `source.url` 文字」，與程式不符。** PlanResult 的 `explanation.citations` 依 `plan/schema.py` 的 `CITATION` 只有 `doc_id`、`title`、`locator`；畫面（`app/mtc_app/results.py` 的 `render_explanation`）在「出處」下顯示標題與位置，不顯示出處網址或發布者。DD-CONF-6 的決定本身（不另外加出處網址的連結）不變；出處網址可以由 `doc_id` 在 KB-v1 中找到對應條目的 `source.url`，這是 W-LIVE-2 的 AB-9 證據已經採用的做法（`derivation-w-live-2.md` 第 4 節 AB-9 列、第 7.3 節第 6 步）。所以 KB phase acceptance 的 L1 C-4（`.txt` 出處網址）在介面上不會出現，只會出現在 W-LIVE-2 的紀錄中。這只是更正本 DA 先前理由中的一句事實陳述，不改變任何契約或 accepted 語義；文件的寫法交 SPEC-DOC v3（TI-CONF-CITE-DISPLAY，第 4 節），出處的顯示是否足以支持 AB-9 由 W-OC1-JUDGE 判定。

## 2. 接受的範圍

範圍是 subject `38dcd82` 中 SPEC-CONF 的程式與測試：

- `src/moto_copilot/product/`（`__init__.py`、`files.py`、`config.py`、`components.py`、`resolver.py`、`route_tools.py`、`keys.py`、`backend.py`、`__main__.py`）；
- CONF-3 在 `src/moto_copilot/planner/types.py`（`RouteTools`）、`planner/run.py`（`PlanContext.route_tools`、`_bind_route_tools`）、`planner/assemble.py`（`EV-ROUTE` 的 OSM 出處）的變更；CONF-7 在 `src/moto_copilot/routing/http_transport.py` 的節流與 User-Agent；
- CONF-4、CONF-5 在 `app/main.py`、`app/mtc_app/backend.py`、`form.py`、`page.py`、`session.py`、`results.py`、`texts.py`、`app/mtc_demo/backend.py` 的變更（SPEC-APP 的 DD-APP-3、BE-2、FI-6、FI-7、RS-14、E-9 的修訂，DD-CONF-1、DD-CONF-9、DD-CONF-12、DD-CONF-15）；
- 新測試：`tests/product_synthetic.py`、`test_product_files.py`、`test_product_components.py`、`test_product_resolver.py`、`test_planner_route_tools.py`、`test_product_route_tools.py`、`test_app_weather.py`、`test_product_backend.py`、`test_app_product_entry.py`、`test_product_cli.py`、`test_routing_throttle.py`、`test_product_live_routing.py`、`test_conf_integration.py`；
- 授權的既有測試修改：`tests/test_planner_kb.py` 的欄位順序斷言（CL-CONF-6）、`tests/test_app_page.py` 與 `tests/test_app_results.py` 的用語掃描、`_allowed`、`AUTHORIZED_LINES` 與 TI-APP-TEST-1（CL-CONF-8、CL-CONF-9、CL-CONF-11、§6.4）、`tests/test_planner_pln5.py` 的兩個守衛（CL-CONF-10）、`tests/app_support.py`（§6.5）、`tests/test_routing_transport.py` 的節流 fixture（CL-CONF-20）、CONF-7 對 `test_product_resolver.py`、`test_product_backend.py`、`test_app_product_entry.py` 的四個函式與一個 fixture（CL-CONF-16 第 3 項）、CONF-3 斷言 `EV-ROUTE` 的既有測試（worklog 逐一列出）。

**承接並在本 Spec 關閉的 tracked items**（§12 最後一列）：TI-APP-CONF-1、TI-ING-CONF、R-39-CONF-1、R-42-CONF-1、TI-APP-ERR-2 的 CONF 部分、CL-APP-13、CL-APP-18、CL-APP-20、TI-WX-APP 與 TI-SRC-HORIZON 的介面部分、TI-OSM-ATTR、TI-APP-TEST-1、TI-APP-PAGEDOC-1 與 TI-DOC-CODE-1 中 `app/` 的項目；另有 TI-KB-CONF（DD-CONF-6；第 1.5 節的觀察）、W-TGPX-TURN（CONF-6）、TI-RTE-THROTTLE 與 TI-LIC-UA 的程式部分（CONF-7，D-49；R1 範圍 1 第 6 項）。它們的證據是對應 Ticket 的 AC 與 R1 PASS；SIA 沒有逐項列出它們，本 DA 依 §12 的對照與 Ticket 的 AC 記為關閉，不另立 audit。

**不包括**：

- 真實檔案（設定檔、Rider Profile 檔、錨點檔、預報快照、暮光終表、鄉鎮檔、路線快照資料夾、保存區）的組裝與放置，以及以它們的執行（W-LIVE-2）；
- 文件的同步（SPEC-DOC v3）；
- SPEC-KB、SPEC-ING、SPEC-APP、SPEC-PLN、SPEC-R1 等其他 Spec 的檔中不屬於上列變更的部分（各自的 phase acceptance 不重開）；
- `38dcd82` 之後其他 work item 對上列檔的修改。這些修改由修改它的 work item 的 audit 承擔，不在本次接受的範圍內，也不因此重開本判定（見第 6 節指示 2）。

## 3. NOT COVERED（照原樣帶到之後，不得記為已涵蓋）

照 §9 的已知不涵蓋清單、CL-CONF-18 與 SIA R1、R2 的 (C) 清單：

1. 以真實檔案、真實 API、真實預報執行（W-LIVE-2）。CONF-5、CONF-8 的回覆都是腳本化的，只顯示程式怎麼處理這些回覆，不是語言模型的行為，也不是 AB-1、W-LIVE-2 或 E2 的結果；合成路線的幾何不是所寫地點之間的實際道路。
2. E2 路線快照的 `request_key` 是否等於產品對同一條 D-23 路線組成的請求（TI-CONF-E2KEY，NOT VERIFIED）。
3. PLANNER_ACQUIRE（R-1）：DD-CONF-10 的路線之後綁定是主程式的確定性實作，不是 PLANNER_ACQUIRE。
4. 跨縣市的規則 3（D-31；兩縣市的路線得到 `R3_AREA_UNMAPPED`，UNKNOWN）。
5. 即時路況（TDX）：產品中沒有情境檔時規則 4 是 UNKNOWN，計畫狀態最多 `CONDITIONAL`。
6. 多個瀏覽器 session 同時規劃時，共用同一個支出上限之外的行為（上限本身由 `SpendLedger` 的鎖保證，CL-PLN-20）。
7. Streamlit 在伺服器重新啟動之前保留的 `cache_resource`（重新讀設定要重新啟動）。
8. 真實的 HTTPS／Valhalla 路線請求（TI-CONF-LIVE-RUN）：CONF-7 的測試只用注入的 transport、`socket` 被封鎖；目前沒有任何 work item 被授權以真實錨點送出 `live` 請求。出發錨點必須是公開地標是資料規則，程式不檢查（CL-CONF-18）。

## 4. 帶到之後的 tracked items

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-CONF-E2KEY | 以 RB-7／acceptor 授權的明確路徑核對 E2 快照的 `request_key`；錨點檔必須與建立快照時的定義逐位相同，含公路代號本身（CL-CONF-2） | DA（W-LIVE-2；Phase A 第 5 步） |
| TI-CONF-LIVE2-FILES | W-LIVE-2 的真實檔案與明確路徑；鄉鎮檔必須是 1140318 版（CL-CONF-7 (2)）；FI-6 在截圖與 evidence 中只能是合成路徑或空白（CL-CONF-12）；出發錨點是公開地標（CL-CONF-18） | DA（W-LIVE-2） |
| TI-KB-ANCHOR | 錨點的座標由 W-LIVE-2 依授權的明確路徑寫成錨點檔；沒有座標的地點在產品中是 `routing_unavailable`；L2 新增地標的 Nominatim 查詢沒有執行（D-49 的上限只是授權範圍，不是已做） | DA（W-LIVE-2） |
| TI-CONF-LIVE-RUN | 之後要以 `live` 送出真實路線請求的 work item 須在 derivation 列出地點與錨點檔的明確路徑，交 acceptor 依 RB-7(3) 與 D-21 的形式確認 | DA；acceptor |
| TI-CWA-LIMIT | 產品不呼叫氣象署；W-LIVE-2 取得預報時照 D-3、D-14 的形式，請求上限 NOT VERIFIED | DA（W-LIVE-2） |
| TI-CONF-E2-VERIFY | 本 Spec 修改的 `planner/` 檔與新套件使 E2 的 EF-6 鍵集合在 HEAD 上不同；E2 的重現以凍結 commit 為準（與 TI-KB-E2-VERIFY、TI-ING-E2-VERIFY 一起寫明） | DA（SPEC-DOC v3） |
| TI-CONF-DOC | `DESIGN.md` §8（Algorithm 1 第 08 行：路線之後的確定性綁定，PLANNER_ACQUIRE 未做）、§9.1、§9.7、§10（`--config` 的啟動方式、設定檔與三個資料檔的格式、重新讀設定要重新啟動）、§12（規則 4 在產品中是 UNKNOWN、預報快照的期間）、README 的 How to Run；`docs/ui/UI_CR01_DELTA.md` 是否記錄天氣表與 Snapshot Mode 的差異 | DA（SPEC-DOC v3） |
| TI-CONF-UA-DOC | `DESIGN.md` §12 的 User-Agent 列改為現況（自 `b16c15b` 起送出 D-49 的字串並節流；E1、E2 以通用名稱取得的歷史照舊揭露） | DA（SPEC-DOC v3） |
| TI-CONF-LIVE-DOC | CONF-7 已結案，所以必須寫：`live` 模式把被引用的地標與出發錨點的座標（不含名稱、代號）送往 FOSSGIS e.V. 的公開 Valhalla 服務、出發錨點應是公開地標、新快照寫入設定的資料夾而不進 git、30 天內重用；不宣稱檔案或座標只留在使用者的電腦上 | DA（SPEC-DOC v3） |
| TI-CONF-FUEL-FMT | 「採用的條件」的出發油量以整數顯示，規劃使用輸入的一位小數值；`DESIGN.md` §12 揭露 | DA（SPEC-DOC v3） |
| TI-CONF-CITE-DISPLAY（本 record 新增） | 文件描述說明的出處時如實寫：畫面在「出處」下顯示條目的標題與位置；出處網址在知識庫檔中、可由 `doc_id` 對應，畫面不顯示網址或發布者（第 1.5 節）。不得寫成畫面顯示出處網址 | DA（SPEC-DOC v3）；AB-9 是否足夠由 W-OC1-JUDGE 判定 |
| R-2、R-3 的揭露文字 | CONF-6、CONF-7 沒有放掉，所以 §6.6、§6.7 的「放掉時的揭露文字」**不得**寫入文件；`DESIGN.md` §9.7 只揭露實際放掉的項目（R-1 依 D-44 的條件） | DA（SPEC-DOC v3） |
| R-1（W-PLN-ACQ） | 不是 PLANNER_ACQUIRE 的揭露照舊；是否在 12/11 結束時放掉依 D-44 | DA（SPEC-DOC v3）；acceptor 的 D-44 已給出條件 |
| TI-CONF5-WORDING | 之後任何經授權修改 `tests/test_app_product_entry.py` 的 work item，順帶在 `check_wording` 的詞表加入「一週」 | DA |
| TI-CONF1-SCHEME5 | 下次經授權修改 `tests/test_product_components.py` 時加入 `rows=None` 的五位數 `category_scheme` 變體 | DA |
| TI-86-VIA-MAIN | `via_main` 沒有 `--config` 時不攔截 `load_backend`（R1-86-01，accept-as-is）；下次經授權修改 `tests/test_app_product_entry.py` 時處理 | DA |
| 常設條件（不是新工作） | 之後修改相關檔的 work item 必須維持：CL-CONF-4 (2) 的 BE-4 逐案比對測試；CL-CONF-10 的兩個 SPEC-PLN 守衛；CL-CONF-15 的 CLI 測試（修改 `ConfiguredBackend._staged` 時照舊通過）；CL-CONF-9、CL-CONF-11 的 R-41-1 允許清單 | 修改它們的 work item；需要改時送 DA |

## 5. 與 OC-1 的關係

**沒有任何 AB 因本 record 記為 PASS。** 本 record 只確認 SPEC-CONF 分配到的部分有 evidence 並已接受；AB 的判定屬 W-OC1-JUDGE。

- **AB-1（只有接線）**：正式入口 ①～⑧ 的接線（設定與元件、路線解析、路線之後的天氣、日照、加油、路況、產品的 Planner、介面呈現狀態與來源）由 CONF-1～CONF-5 實作，SCONF-AC2 由 CONF-8 的 AppTest 證明，CONF-5 AC(3) 是輔助證據。這些都是合成資料與腳本化 transport 的結果。OC-1 第 3.2 節規定 AB-1 的證據是「依 `README.md` 的指令重現的操作紀錄（畫面擷取或 log），以及對應的 commit」，屬 W-LIVE-2 Phase B (b)；**AB-1 不因本 Spec 記為 PASS**。Snapshot Mode 的結果必須標示為資料快照，不得記為真實資料的執行。
- **AB-5（產品端）**：依抵達時間以預報快照判定規則 3（含 `weather`）、以暮光終表判定規則 1 的接線，預報涵蓋的限制與 UNKNOWN（CONF-3、CONF-4；SCONF-AC2 (d)、(e)）有 evidence。OC-1 另要求「至少一次以真實授權碼取得的預報回應紀錄」，屬 W-LIVE-2 Phase B 第 1 步；沒有時 AB-5 標示 BLOCKED，不得記為完成。
- **AB-8（天氣部分）**：DELTA §10、CR-C5、CR-C6 的天氣表（D-42 的方案 A）、去程的提醒、預報時段的說明、TI-SRC-HORIZON 的固定文字有 evidence（CONF-4；SCONF-AC2 (e)）。依 §8，連同 SPEC-ING（Profile 部分）與 SPEC-APP 既有的分配，AB-8 的全部分配現在都有 evidence；AB-8 的判定（含 UI Delta Review 的 acceptor 紀錄）屬 W-OC1-JUDGE。
- **AB-2**：正式入口以 SPEC-KB 的詞彙表解析行程描述並解析路線（CONF-1、CONF-2）有 evidence；FR1 的語意本身由 SPEC-PLN 涵蓋。
- **AB-10**：NFR1（天氣表逐格追溯到 `WeatherSegment`；結果區每一個時間、距離、百分比追溯到 PlanResult，SCONF-AC2 (g)；`EV-ROUTE`、`EV-AREA`、`EV-FORECAST`、`EV-DUSK` 的出處）；NFR2（設定與資料檔只在呼叫者的路徑；目標 GPX 的位元組只在記憶體；送往語言模型的內容經 LM-6 檢查；私有檔計數 0）；NFR4（缺漏時 UNKNOWN；元件缺少時不規劃）；NFR5（快照與模擬資料的標記）都有 evidence。NFR2 的「不送第三方」在 `live` 模式下取決於出發錨點是公開地標這條資料規則（CL-CONF-18），實際的 `live` 請求 NOT COVERED（第 3 節第 8 項）。
- **AB-13**：SPEC-CONF 的部分（派工者的完整 pytest `fs95p8` 17377 passed、私有資料檢查、SIA closure、本 phase acceptance）已完成。OC-1 的 AB-13 仍要等 SPEC-DOC v3 與 W-LIVE-2，以及最後的完整 pytest 與 release gate。

## 6. 給 Orchestrator 的指示

1. 以 `git show HEAD:docs/governance/records/audit/spec-SPEC-CONF-c1-r1.md | sha256sum` 與 `git show HEAD:docs/governance/records/audit/spec-SPEC-CONF-c1-r2.md | sha256sum` 重算兩份 SIA record 的雜湊，在 run record 中記錄完整值，並確認前綴分別等於事件 419 的 `689ad824…d7a1` 與事件 424 的 `8cd16712…ba4b`（後者也等於 agy worktree 中原檔的雜湊，Bindings 第 3.3 節 (1) 第 4 項 (b)）。任一項不相同時，本 record 不生效，回報 DA。
2. 在 run record 中記錄 `git diff --name-status 38dcd82 HEAD -- src app tests experiments pyproject.toml .streamlit` 的結果（HEAD 是 commit 本 record 時的 HEAD）。
   - 預期是空的（`6205a90` 與本 record 的 commit 都只改 `docs/governance/records/**`）。
   - 若不是空的，寫明是哪一個 work item 修改的，由該 work item 的 audit 承擔；若修改了第 2 節範圍內的檔（特別是 `src/moto_copilot/product/`、`app/`、`planner/run.py`、`routing/http_transport.py`），先送 SPEC-CONF 的 DA，因為 W-LIVE-2 Phase B 的預設條件依賴本 subject（`derivation-w-live-2.md` §5.3）。
3. 把本 record 與 SPEC-CONF 的 phase acceptance 記入 run record（SPEC-CONF 結案：P10 成立）。把 TI-CONF-E2-VERIFY、TI-CONF-DOC、TI-CONF-UA-DOC、TI-CONF-LIVE-DOC、TI-CONF-FUEL-FMT、TI-CONF-CITE-DISPLAY、R-2／R-3 揭露文字不適用、R-1 的揭露列入 SPEC-DOC v3 的輸入；TI-CONF-E2KEY、TI-CONF-LIVE2-FILES、TI-KB-ANCHOR、TI-CWA-LIMIT 列入 W-LIVE-2 的輸入；AB-1、AB-2、AB-5、AB-8、AB-10 的判定交 W-OC1-JUDGE。
4. 派 W-LIVE-2 Phase B 時，brief 必須含第 6.1 節「Snapshot Mode 的開關」一項的全文。
5. Issues #82～#88、#95 的關閉，以及 push、PR，都屬 RB-1，保留給使用者。
6. 本 DA 無法計算本 record 的 SHA-256（第 7 節）；commit 時由 Orchestrator 計算並記錄。

### 6.1 W-LIVE-2 Phase B 現在可以依賴的內容與限制

- **預設條件**：`derivation-w-live-2.md` §5.3 第 1 項「SPEC-CONF 的 phase acceptance 已完成」由本 record 滿足，條件是第 6 節指示 1、2 成立。Phase B 的 AB-1 證據對應的 commit 必須在第 2 節範圍內的檔上等於 `38dcd82`（指示 2）；否則依 §5.3 第 2 項的同一原則記為「在被取代的 subject 上」，由 DA 決定。
- **介面**：`moto_copilot.product.backend.load_backend(path, ...)` 與 `ConfiguredBackend` 的 BE-1、`readiness()`（BE-3 的代號加 `knowledge`）、`new_context`、`usage()`、`live_routing`；`app/main.py` 的 `--config`（`parse_known_args`，`st.cache_resource` 保留後端）；設定檔 `moto-app-config/1`、Rider Profile 檔 `moto-rider-profile/1`、錨點檔 `moto-anchors/1`（DD-CONF-2、DD-CONF-3）；金鑰依 D-43 只讀 `ANTHROPIC_API_KEY`；`SpendAuthorization` 只由設定檔的 `planner` 建立（DD-CONF-14），上限值由 Orchestrator 在 Phase B 之前核對。`load_backend` 在設定檔合格時建立一個 `ValhallaClient`，但建立時不連網（CONF-7 AC(6)：全部測試在 `socket` 被封鎖時通過）。
- **Snapshot Mode 的開關（必須寫入 Phase B 的 brief）**：CONF-7 結案之後 `ConfiguredBackend.live_routing` 是 True，正式入口的 Snapshot Mode 開關可以切換，而且**預設是關閉的**（`app/mtc_app/form.py` 的 `init_defaults`：`K_SNAPSHOT` 的初值是 `snapshot_fixed(...)`，`live_routing` 是 True 時為 False；CONF-8 的 AppTest 也是在按「規劃」之前自己開啟）。所以 `derivation-w-live-2.md` §7.3 第 5 步的「若 CONF-7 已使它可切換，**保持開啟**」讀作：**在按「規劃」之前把開關開啟，確認它是開啟的，並在擷取中記錄**。開關關閉時按「規劃」，產品會以 `live` 向 FOSSGIS e.V. 的公開 Valhalla 服務送出真實的路線請求，帶出被引用地標與出發錨點的座標；目前沒有任何 work item 被授權這樣做（TI-CONF-LIVE-RUN、CL-CONF-18）。若發現已在開關關閉時按了「規劃」，停止，不重試，如實記錄並回報 DA。這是對該步驟既有意圖（只用 Snapshot Mode，`derivation-w-live-2.md` 第 331 行）的釐清，不改變契約。(a) 的 `run_a.py` 以 `data_mode` `snapshot` 組成 `PlanForm`，不受此影響。
- **限制**：W-LIVE-2 不得修改第 2 節範圍內的任何檔；需要改時送 SPEC-CONF 的 DA。FI-6 保持空白（CL-CONF-12）。W-LIVE-2 的結果在 Snapshot Mode 下是資料快照的結果，畫面的「資料快照」標籤照舊，不稱為即時；以真實 API 的規劃才是語言模型的行為，腳本化的結果不得代替。說明的 `citations` 為空時，該次執行不是 AB-9 的證據（SPEC-KB phase acceptance 第 6.1 節）。

## 7. 是否改變 accepted 語義；escalation；本 DA 的作業

不改變。本 record 只依已接受的契約（§1～§24、CL-CONF-1～24）、acceptor 的決定（D-42、D-43、D-44、D-49）與 SIA、Ticket audit、派工者的證據作判定。第 1.5 節更正的是本 DA 先前理由中的一句事實陳述，DD-CONF-6 的決定不變；第 6.1 節的 Snapshot Mode 一項是 W-LIVE-2 既有步驟的讀法，不改變它的範圍或授權。**Escalation：沒有**：E-DA/D1 不成立，證據足以判定，沒有兩個後果實質不同而無法裁決的設計；E-DA/D2 不成立，本 DA 對 SPEC-CONF 的先前決定沒有被 FA ruling 或經 route 的 Reviewer finding 推翻或爭議（SIA-SCONF-01 指出的是測試證據的承擔者缺口，已由 CL-CONF-21 裁決並經 R2 確認）。Phase acceptance 不需要 acceptor；沒有只有 acceptor 能回答的問題。

本 session 的 Bash 無法執行（harness 回報 set-up 錯誤），所以本 DA 沒有執行測試、git 指令或雜湊計算；git 與測試的結果都引用派工者在 run record 中的證據，本 record 的 SHA-256 與兩份 SIA record 的完整雜湊記為 NOT VERIFIED（交 Orchestrator，第 6 節指示 1、6）。只用了 Read、Grep、Glob。讀過的檔：`derivation-spec-conf.md`（全文）；`audit/spec-SPEC-CONF-c1-r1.md`、`spec-SPEC-CONF-c1-r2.md`（全文）；`decision-20261204-spec-conf-sconf-ac2.md`（以 Grep 讀取章節與相關段落）；`decision-20261204-spec-kb-phase-acceptance.md`（全文，格式的範本）；run record `run-20261127-oc1-run7.md`（事件 416～424、§4 的 Issue 表、§8.1 中 #82～#88、#95 的結案區塊）；`issue-82-c1-r1.md`～`issue-88-c1-r1.md`、`issue-95-c1-r1.md` 的 Verdict 行，`issue-86-c1-r1.md` 的 AC(7) 列（以 Grep）；`decision-20261127-acceptor-authorizations.md` 的 D-42、D-43、D-44、D-49 列；`decision-20261117-high-risk-categories.md`（以 Grep 讀取 phase 相關行）；`outcome-contract.md` 的 AB-1、AB-2、AB-5、AB-8、AB-10、AB-13 列；`derivation-w-live-2.md`（以 Grep 讀取 SPEC-CONF、Phase B 相關行與 §7.3）；治理本文 §4.7 與第 140、500 行；orch-default v2.2 的 P10 列（以 Grep）；Bindings（以 Grep 讀取 phase acceptance 相關行）；`tests/test_conf_integration.py` 第 1～30 行；`app/mtc_app/results.py` 第 310～331 行；`app/mtc_app/form.py`（以 Grep 讀取 `K_SNAPSHOT`、`live_routing` 相關行）；`src/moto_copilot/plan/schema.py` 第 288～301 行；以 Glob 確認 `src/moto_copilot/product/` 的 9 個檔、13 個新測試檔、8 份 Ticket R1 record 與 8 份 worklog 存在。沒有讀取、列出或搜尋 `data/` 或 `.env`；每一次搜尋都指定 `docs/`、`src/`、`app/` 或 `tests/` 下的路徑；沒有網路、API 或 LLM 請求；沒有修改其他檔；沒有 stage 或 commit；沒有派工任何 subagent。

Decision: SPEC-CONF v1 phase acceptance — ACCEPT（沒有附加條件；引用 SIA cycle 1 的 closure：R1 `audit/spec-SPEC-CONF-c1-r1.md`（BLOCKING：SIA-SCONF-01、SIA-SCONF-02）與 R2 `audit/spec-SPEC-CONF-c1-r2.md`（subject `38dcd82`，`Verdict: PASS`，0 blocking、0 non-blocking）；雜湊交 Orchestrator 重算記錄，`38dcd82..HEAD` 在程式、測試路徑上的差異須為空或寫明歸屬，任一項不符時本 record 不生效）。CONF-1～CONF-8（#82～#88、#95）都已結案，八份 Ticket R1 都是 PASS；SCONF-AC1～AC7 在 `38dcd82` 上成立；§9 的已知不涵蓋項目與 TI-CONF-LIVE-RUN 照舊記為 NOT COVERED；沒有任何 AB 因本 record 記為 PASS，AB-1、AB-5 的實際執行屬 W-LIVE-2，AB 的判定屬 W-OC1-JUDGE；DD-CONF-6 理由中「citations 已有 `source.url`」的陳述更正（決定不變，TI-CONF-CITE-DISPLAY 交 SPEC-DOC v3）；W-LIVE-2 Phase B 的 brief 必須寫明 Snapshot Mode 開關在 CONF-7 之後預設關閉、按「規劃」之前必須開啟；文件的 tracked items 交 SPEC-DOC v3，真實檔案的 tracked items 交 W-LIVE-2；不改變 accepted 語義；沒有 acceptor 問題；沒有 escalation。
