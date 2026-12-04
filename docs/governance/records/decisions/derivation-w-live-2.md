# Derivation record — W-LIVE-2：正式入口的真實端到端執行（AB-1、AB-5、AB-9 的實際執行證據）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-w-live-2`（v1，2026-12-04） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 399；HEAD `fc1edc8`，branch `oc1-run7-e2`） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；本項分配到 AB-1、AB-5、AB-9 的「實際執行的證據」（OC-1 §3.2） |
| 程式基線（派工時） | SPEC-CONF：CONF-1～CONF-5（#82～#86）結案；CONF-6（#87）在 targeted correction（工作樹有它未 commit 的 `product/__main__.py`、`tests/test_product_cli.py`）；CONF-7（#88）未開始；SPEC-CONF 的 SIA 與 phase acceptance 未做。SPEC-KB phase acceptance ACCEPT（`decision-20261204-spec-kb-phase-acceptance.md`）；SPEC-ING phase acceptance ACCEPT（`7270d48`）；W-ING-SEED 結案（保存區 `data/private/profile/`，`user-01`，run record 事件 383） |
| Lane | **Lightweight**，一個 work item、兩個階段（Phase A 不連網、不花錢；Phase B 氣象署請求與付費的規劃），兩階段之間由 Orchestrator 核對；結束後必須 independent audit（第 2、11 節） |
| **結論** | W-LIVE-2 不修改任何追蹤中的程式或測試，只組裝 repo 外的資料檔、執行已審查的程式並記錄。**依賴**：Phase A 的 A-1 段現在就可以做（只用 repo 外的公開資料，不需要 acceptor 的新答案）；A-2 段等 Q-LIVE-1、Q-LIVE-2；**Phase B 等 SPEC-CONF 的 phase acceptance**，12/12 結束前仍未完成時依第 5.3 節的替代條件執行（必要條件：CONF-1～CONF-5 結案、CONF-7 結案或依 D-44 放掉、沒有任何未結的工作修改正式入口路徑的檔）；**不等 CONF-6**（它只改 CLI）。路線用 D-23 的 R1（埔里酒廠 ↔ 武嶺，只在南投縣），Snapshot Mode 使用 W-E2-ROUTE 的既有快照；預報與暮光終在執行當天以 `experiments/cwa_probe/probe.py`（經 `sources.cwa.CwaClient`）送 3 個請求取得；配速是 `user-01`。AB-9 的 (a) 以 repo 外的啟動程式直接呼叫產品後端與 `planner.run.start_plan`（可留存 PlanResult、可讀 `usage()`），AB-1 的 (b) 在 Streamlit 正式入口以瀏覽器操作。支出依 D-45：子額度 US$3.00，每個行程的程式上限 min(US$2.40, 子額度剩餘)；(b) 的支出以該行程的上限計入（上界）。給 acceptor：Q-LIVE-1（RB-7，D-19 不適用）、親自事項 A-1（RB-3）；Q-LIVE-2、Q-LIVE-3 標有建議選項，D-19 適用。TI-CONF-E2KEY 仍 NOT VERIFIED，由 Phase A 的離線核對解決。在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation |

## 1. 依據

- **OC-1**：AB-1（Streamlit 上一條來回行程的 ①～⑧；證據「依 `README.md` 的指令重現的操作紀錄（畫面擷取或 log），以及對應的 commit」，Snapshot Mode 須標示 snapshot）；AB-5（「至少一次以真實授權碼取得的預報回應紀錄（不含授權碼）」）；AB-9（「至少一個合成的 Demo 情境中，Planner 使用知識庫的檢索結果，產生附來源的說明」；證據「可追溯到被檢索的知識庫條目與它的出處，以及 Planner 輸出中引用該出處的位置」）；§3.2（PASS 須有實際執行的證據；憑證、付費或私有資料授權未到位 → BLOCKED；證據來自 mock 或 self-test → 不是 PASS）；§2.3。
- **既有的 DA 紀錄**：`derivation-oc1-remaining.md` §2.2 L3（W-LIVE-2 的範圍 (a)、(b)）、§3.2（12/12）、§4 R-4、R-5；`derivation-spec-conf.md` §2「不屬於本 Spec」、§4 第 6、7 項、DD-CONF-2、DD-CONF-3、DD-CONF-7、DD-CONF-9、DD-CONF-11、DD-CONF-14、DD-CONF-15、DD-CONF-19、§7、§9 末段、§12 的 TI-CONF-E2KEY、TI-CONF-LIVE2-FILES、TI-KB-ANCHOR、TI-CWA-LIMIT、§16 CL-CONF-1、CL-CONF-2、§18 CL-CONF-7 (2)、§21 CL-CONF-12、§22 CL-CONF-13～15；`decision-20261204-spec-kb-phase-acceptance.md` §2（KB-v1、VOCAB-v1 的 SHA-256）、§5、§6.1；`derivation-spec-ing.md` DD-ING-7、DD-ING-8、DD-ING-10、§7、§20；`decision-20261204-ing-seed-qda.md`；`derivation-e2-run.md`（Lightweight 的付費執行與 CL-RUN-1 的金鑰做法）；`decision-20261128-e2-bank-s1-qda.md` §4（repo 外資料的 audit 規則）；`decision-20261128-w-pln-live.md` §2（付費執行的 lane）。
- **acceptor 的決定**（`decision-20261127-acceptor-authorizations.md`）：D-1、D-2（整體 US$30、程式上限 80%、跨次累計）、D-3、D-14（氣象署授權碼 `CWA_API_KEY`，網路只到氣象署）、D-4（RB-7 的明確路徑由 DA 列出、acceptor 確認）、D-17、D-18（日出日沒的回應可能涵蓋全部縣市；原始回應放 `../cwa-probe-raw/`）、D-19（委任的範圍與例外）、D-23（四條公開路線）、D-24（一般的 Rider Profile 值）、D-31（規則 3 一次一個縣市）、D-35、D-43（金鑰由產品從 acceptor 的 `.env` 只讀 `ANTHROPIC_API_KEY`，只在環境中沒有時）、D-44（R-1～R-3 在 12/11 結束時未完成可以放掉並揭露）、D-45（W-LIVE-2 子額度 US$3.00；程式上限 US$2.40；(a) 最多 3 個情境、(b) 最多 3 次規劃）、D-47（保存區 `data/private/profile/`，正式入口之後也使用這個位置）、D-49（只適用 CONF-7 的新路線請求；W-LIVE-2 不使用）、D-50、D-52（VOCAB-v1）、D-53（KB-v1 不補）。
- **程式**（只讀）：`app/main.py`；`src/moto_copilot/product/backend.py`（`load_backend`、`ENTRY_ENV_FILE`、`usage()`）、`resolver.py`、`files.py`、`components.py`（`COMPONENT_CODES`）、`__main__.py`（`_run` 的 PlanForm 組成）；`routing/request_key.py`、`routing/source.py`（`get_route`、`routing_params()`）、`routing/store.py`（`select_snapshot_mode` 沒有期限、只看 `request_key` 與 `freeway_check_method`）；`planner/llm/budget.py`（`ledger_for`、`SpendAuthorization`）、`planner/llm/privacy.py`、`planner/llm/explain_kb.py`；`sources/cwa.py`、`forecast.py`、`dusk.py` 的函式清單；`experiments/cwa_probe/probe.py` 的模組說明（只讀，沒有執行）；`kb/content/vocabulary-v1.json`。
- **紀錄**：worklog `20261128-e2-route.md`（四條路線的快照、`route_id`、SHA-256、`definitions` 取自 `landmarks.json`）、`20261128-e2-vocab-geo.md`（`landmarks.json` 的經緯度是 float）、`20261129-e2-wx.md`（`probe.py` 的請求形式與離線解析）、`20261128-src-probe-2.md`（`A-B0062-001;Date=` 的形式）、`20261128-rte-town-fetch.md`、`20261128-rte-town-convert.md`（鄉鎮檔是 1140318 版）、`issue-42.md`（瀏覽器檢查與 Streamlit 的啟動旗標）；run record 事件 370～398。

## 2. Lane determination

**Lightweight。** 依 Bindings 第 4 節：W-LIVE-2 是執行已審查、已結案的程式並記錄，契約由本 record 寫定，一個 Executor 依序完成；不建立其他工作將依賴的新設計基線（設定檔與資料檔的格式已由 SPEC-CONF 定義，DD-CONF-2、DD-CONF-3），不修改任何追蹤中的程式、測試或文件（worklog 與一份氣象署結構摘要除外），沒有需要 Orchestrator 管理的多個 execution units。前例：W-PLN-LIVE-RUN、W-E2-PILOT、W-E2-RUN、W-E2-ROUTE、W-E2-WX、W-E1-RUN、W-ING-SEED 都是 Lightweight。

- **兩個階段**：Phase A（不連網、不花錢）與 Phase B（氣象署請求與付費的規劃）是同一個 work item 的兩個 cycle，同一份 worklog。Phase A 結束時 Executor 回報，Orchestrator 依第 11.2 節核對之後才派 Phase B。理由：Phase B 的請求與支出不可逆，Phase A 的失敗（例如快照沒有命中）必須在花錢之前發現。
- **不需要在花錢之前先 audit 工具**（與 W-PLN-LIVE 不同）：支出的上限由已審查的產品程式執行（`SpendAuthorization` 與 `SpendLedger`，上限值來自設定檔，DD-CONF-14）；本項新寫的 repo 外輔助程式不控制支出，只組裝檔案、做離線核對與呼叫產品的公開介面。上限值本身由 Orchestrator 在 Phase B 之前核對（第 11.2 節）。
- **Executor**：`gov-executor`（fresh context）。主 session 不擔任 Executor（需要瀏覽器與長時間的 Streamlit 操作，依 Bindings 第 3.5 節由 subagent 進行較適合；不是規則要求）。

## 3. Boundary determination

1. **在 OC-1 boundary 內。** W-LIVE-2 是 `derivation-oc1-remaining.md` §2.2 L3 已列出的項目，目的是 OC-1 §3.2 對 AB-1、AB-5、AB-9 要求的實際執行證據。不新增 Must，不恢復 Scope Reduction（單一 Planner、沒有 Google Maps、`ETA_safe` 不是 P90），不新增功能。
2. **Snapshot Mode。** 正式入口在 CONF-7 之前固定 Snapshot Mode（DD-CONF-9）；即使 CONF-7 結案，W-LIVE-2 也**只用 Snapshot Mode**、不送新的路線請求（D-49 的網路範圍屬 CONF-7 的產品功能，沒有授權 W-LIVE-2 送 Valhalla 或 Nominatim 的請求）。快照的路線是 W-E2-ROUTE 以路線服務的真實回應建立的（2026-11-28）；結果畫面標示「資料快照」，紀錄照實寫明（AB-1 的證據要求；`derivation-oc1-remaining.md` L3 已選定此做法）。
3. **AB-9 的「合成的 Demo 情境」的讀法（治理 §3.6-A，不是語義變更）。** 本 DA 讀作「情境——行程描述、日期與表單值——是為示範而寫的，不是騎士真實騎過的行程」。第 7.4 節的情境都是 DA 撰寫的公開路線情境；配速（`user-01`）、預報與暮光終（當天取得）、路線快照與知識庫是實際的資料與程式，Planner 以真實 API 執行（OC-1 §9.1 C-1：scripted model 的結果不算實際執行）。另一種讀法（連配速都用合成資料）不會改變知識庫的檢索與引用是否被實際執行，只會多一份合成保存區的工作；證據足以裁決，不是 E-DA/D1。AB-9 是否成立由 W-OC1-JUDGE 判定，引用本項。
4. **憑證（H-1，RB-3）。** Anthropic 金鑰只由產品的 `load_api_key`（D-43）在行程中讀取；氣象署授權碼只由已審查的 `probe.py` 的 `load_key`（D-3、D-14）讀取。Executor 不讀、不印、不設定任何金鑰。
5. **付費（RB-4）。** D-45 已授權子額度與程式上限；本 record 只分配到兩個行程並規定累計的方法（第 8 節），不超出 D-45。
6. **私有資料（H-2，RB-7）。** 唯一讀取的私有路徑是 `data/private/profile/`（由產品程式讀取，Executor 不列出、不開啟）。依 D-4，明確路徑須經 acceptor 確認（Q-LIVE-1）；D-47 確認了位置與「正式入口之後也使用」，但沒有以本項的明確路徑與結果的去處確認，所以仍提問，**required authority = acceptor**。
7. **能確立 boundary。** 需要 acceptor 的只有 Q-LIVE-1（RB-7）與 A-1（RB-3 的金鑰在 `.env` 中）；Q-LIVE-2、Q-LIVE-3 標有建議選項、D-19 適用。

## 4. 分配到的 Outcome Contract acceptance boundary 部分與證據

| AB | W-LIVE-2 提供的證據 | 不由 W-LIVE-2 提供 |
| --- | --- | --- |
| AB-1 | Phase B (b)：在 Streamlit 正式入口（`app/main.py -- --config`）以瀏覽器完成一條來回行程（R1）：行程描述與表單 → 路線快照上的實際道路路線（標示「資料快照」、OSM 出處）→ 依 `user-01` 配速的典型與保守 ETA → 暮光終、加油站、路況（UNKNOWN）、逐段降雨機率 → 規則 1～5 的判定與計畫狀態 → Planner（真實 API）的建議與說明 → 介面的狀態與來源。紀錄：畫面擷取或頁面文字（repo 外，worklog 記雜湊與 ①～⑧ 的對照）、執行的 commit、指令 | `README.md` 的指令（SPEC-DOC v3，TI-LIVE2-README）；AB-1 的判定（W-OC1-JUDGE） |
| AB-5 | Phase B 的氣象署取得：3 個請求的結構摘要（`experiments/cwa_probe/results/probe-<F>-live2.json`，不含授權碼與預報值）、原始回應的 SHA-256；正式入口以當天的預報快照依抵達時間判定規則 3、以暮光終表判定規則 1（畫面與 PlanResult 的 `EV-FORECAST`、`EV-DUSK`、`weather`） | 跨縣市（D-31）；即時取得（R-1） |
| AB-9 | Phase B (a)：至少一個情境的 PlanResult（repo 外的 JSON）中 `explanation.citations` 非空；worklog 記被引用條目的 `doc_id` 與出處網址、它們在 `kb-v1.json` 中的條目、說明文字中引用的位置；能由 PlanResult 重算時另記被檢索的全部條目（`planner.kb_query.query_terms` 與 `kb.store.search`）。(b) 的畫面中出現的出處也記錄 | 知識庫深度（TI-KB-DEPTH，D-53）；AB-9 的判定 |

**`citations` 是空的執行不是 AB-9 的證據**（SPEC-KB phase acceptance §6.1）：如實記錄，不以腳本化的結果代替；三個 (a) 情境都沒有引用時，AB-9 的實際執行記為「已執行、沒有產生附來源的說明」，由 W-OC1-JUDGE 判定（不是 BLOCKED：授權都已到位）。

## 5. 依賴與時點

### 5.1 不需要等待的

- **CONF-6（#87）**：只修改 `product/__main__.py` 與 `tests/test_product_cli.py`（CLI），不在正式入口的路徑上；W-LIVE-2 不使用 CLI。
- **SPEC-KB、SPEC-ING、W-ING-SEED**：都已完成。

### 5.2 Phase A

- **A-1 段**（雜湊核對、複製快照與鄉鎮檔、錨點檔、TI-CONF-E2KEY 的離線核對）：**現在就可以做**；只讀 repo 外的公開資料，不讀 `data/`、`.env`，不連網，不需要 acceptor 的新答案。在 HEAD 的 `git archive` 匯出上執行（第 7.2 節），所以不受其他 work item 未 commit 的修改影響，也可以與它們並行（只寫 repo 外的 `../live2-data/` 與自己的 worklog）。
- **A-2 段**（Rider Profile 檔、設定檔、以 `data/private/profile/` 的就緒核對）：等 Q-LIVE-1 與 Q-LIVE-2 的回答。

### 5.3 Phase B

1. **預設條件：SPEC-CONF 的 phase acceptance 已完成**（`derivation-oc1-remaining.md` L3 的依賴）。理由：AB-1 的證據要對應一個 commit，而 CONF-7 會修改 `product/resolver.py`、`product/backend.py` 與 `routing/http_transport.py`；SPEC-CONF 的 SIA 也可能要求修改正式入口的檔。在正式入口的程式定案之後執行，證據才對應最後的程式。
2. **替代條件**（只在 2026-12-12 結束前 phase acceptance 仍未完成時使用；D-39 的功能截止）：以下全部成立時可以在當時的 HEAD 執行 Phase B——(a) CONF-1～CONF-5 結案；(b) CONF-7 結案，或依 D-44 在 12/11 結束時放掉；(c) 沒有任何已派工、未結案的 Ticket、correction 或 Lightweight 項目會修改正式入口路徑的檔（`app/`、`src/moto_copilot/product/` 中 `__main__.py` 以外的檔、`planner/`、`routing/`、`routes/`、`sources/`、`kb/`、`history/`）。Orchestrator 在派工前核對並記錄。之後若 SIA 或 phase acceptance 導致這些檔被修改，W-LIVE-2 的證據記為「在被取代的 subject 上」，由 DA 決定是否在子額度剩餘內重跑受影響的情境，或交 W-OC1-JUDGE 依差異判定；不寫成對最後程式的執行。
3. **另外的前提**：Phase A 通過並經 Orchestrator 核對（第 11.2 節）；Q-LIVE-1、Q-LIVE-2、Q-LIVE-3 已回答（後兩者可依 D-19）；A-1 完成；主 checkout 的 `git status --porcelain -- src app .streamlit` 是空的（`ENTRY_ENV_FILE` 只在主 checkout 指向 acceptor 的 `.env`，所以 Phase B 不能在匯出或其他 worktree 執行）；Phase B 期間不與任何修改 `src/`、`app/` 的工作並行。
4. **全部在同一天 F**：Phase B 的氣象署取得與全部規劃在同一天完成，規劃日期是 F+1（第 7.3 節）。排程上 F 是 12/12（`derivation-oc1-remaining.md` §3.2）；條件提早成立時可以提早。
5. **做不到時**：依 `derivation-oc1-remaining.md` §4 R-4、R-5 如實判定；不放寬任何 AB 的條件。

## 6. 檔案與明確路徑

`../` 指 repo 的上一層（與 repo 同層的資料夾）。repo 外的新資料夾 `../live2-data/` 由 Phase A 建立：執行前必須不存在，而且不在任何 git repository 之內（`git -C ../live2-data rev-parse --show-toplevel` 必須失敗）。

### 6.1 讀取

| 路徑 | 內容 | 性質 | 誰讀 | 核對 |
| --- | --- | --- | --- | --- |
| `../e2-freeze-data/geo/landmarks.json` | D-23 六個公開地標的 Nominatim 結果 | 公開（OSM、ODbL），repo 外 | Phase A 的程式 | SHA-256 `e1532a8151e9ef31fdf3230acb41b38f01279dd686d288bb24f699df01a34296` |
| `../e2-freeze-data/routes/SN-c91d69bf9d.json` | R1 埔里酒廠 ↔ 武嶺 的快照（`RS-c91d69bf9d`） | 同上 | 只複製 | `2a8ef69194804a1b5359ed037e8483fabb803e4bfb14957478a5ff5e9084aa8e` |
| `../e2-freeze-data/routes/SN-73512949c4.json` | R2 埔里酒廠 → 武嶺（`RS-73512949c4`） | 同上 | 只複製 | `dde73572c8fde2ccf971ecebb78f38c4968ab59c98881794378565f1c5ba7f0b` |
| `../e2-freeze-data/routes/SN-eedbf8303f.json` | R3 東勢區公所 ↔ 谷關（`RS-eedbf8303f`） | 同上 | 只複製 | `2f47c29ec49cf3c3a7574922ea7953ee62e3531450655b03348c1853e9d01aef` |
| `../e2-freeze-data/routes/SN-6db51cb5d6.json` | R4 嘉義車站 ↔ 阿里山車站（`RS-6db51cb5d6`） | 同上 | 只複製 | `3cb86255597142e45271e49434cf9498c4edbfe13dea86fc5c66b56591626c50` |
| `../src-boundary-raw/town-areas-20261128.json` | 鄉鎮檔（國土測繪中心 1140318 版；CL-CONF-7 (2)） | 公開，repo 外 | 只複製 | `4cb2270d36d7f09243e1bbd7f26d8a442a1b15248b903f71fea8bb06b05ffb77` |
| `src/moto_copilot/kb/content/vocabulary-v1.json`、`kb-v1.json` | VOCAB-v1、KB-v1 | 追蹤中 | 產品（設定檔指向） | `206d559ac84fc81474a96ae523d1485d1bbec3328e8c1be4659147da6ac9ad66`、`02fff4a8654d26d5ff60f1c9705187a92adcc5fdce359f565e2e7a5d57575a1c` |
| `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json` | 加油站快照 | 追蹤中 | 產品（固定路徑，DD-CONF-4） | 產品自己的 AC(6) |
| **`data/private/profile/`**（`store.json` 與它列出的 `pace/`、`rows/`、`gpx/` 檔） | `user-01` 保存區 | **私有（RB-7）** | **只由產品程式**（`history.ProfileStore` 的 `current()`、`tracks()`）；Executor 不列出、不開啟、不 `ls`／`stat` | Q-LIVE-1；`StoreBusy`／`StoreInconsistent` → 停止 |
| `.env`（repo 根目錄） | `ANTHROPIC_API_KEY`、`CWA_API_KEY` | **憑證（RB-3）** | 只由產品的 `load_api_key`（Anthropic，D-43）與 `probe.py` 的 `load_key`（氣象署，D-14）各讀自己的一行 | Executor 不讀、不列出、不 `cat`／`test` |

**不讀**：`data/` 的其他任何路徑（`data/bmw/`、`data/private/e1_freeze/`、`data/private/reserved_hashes.json`、保留行程）；`../e2-freeze-data/` 中上表以外的檔；E2 的凍結資料與留存（`../e2-freeze-data/run-data/`、`../e2-run-output/`）。

### 6.2 寫入（全部在 repo 外，除非另外寫明）

| 路徑 | 內容 | 階段 |
| --- | --- | --- |
| `../live2-data/routes/SN-*.json` | 上表四個快照的位元複本（複製後再核對 SHA-256）；E2 的凍結資料夾本身不被產品開啟 | A-1 |
| `../live2-data/towns/town-areas-20261128.json` | 鄉鎮檔的位元複本 | A-1 |
| `../live2-data/anchors.json` | `moto-anchors/1`，`anchors_version` `ANCH-v1`，`LM-01`～`LM-06` 六個代號；每個值由程式從 `landmarks.json` 解析後原樣寫出（`json` 模組，同一個 float，不四捨五入、不經人工轉寫）；不含公路代號（第 12 節 NV-6） | A-1 |
| `../live2-data/rider-profile.json` | `moto-rider-profile/1`，依 Q-LIVE-2 的答案（建議：D-24 的值、`version` `LIVE2-PROFILE-v1`、`start_anchor` null） | A-2 |
| `../live2-data/config-a0.json` | `moto-app-config/1`；`planner` null；其他鍵見第 7.1 節 | A-2 |
| `../cwa-probe-raw/live2/` | 氣象署 3 個原始回應（`probe.py` 寫出；執行前建立為空資料夾） | B |
| `experiments/cwa_probe/results/probe-<F>-live2.json` | **進 git**：`probe.py` 的結構摘要（不含授權碼、不含預報值；前例 W-SRC-PROBE、W-E2-WX） | B |
| `../live2-data/forecast/forecast-<F>-F-D0047-021-023.json` | `moto-forecast-snapshot/1`（`parse_forecast` ×2 → `merge` → `write_snapshot`） | B |
| `../live2-data/dusk/dusk-<F>.json` | `moto-dusk-table/1`（`parse_dusk_table` → `write_table`） | B |
| `../live2-data/config-a.json`、`config-b.json` | 與 `config-a0.json` 相同，加上預報、暮光終的路徑與 `planner`（第 8 節的上限） | B |
| `../live2-data/scripts/` | 本項的輔助程式（第 7.2、7.3 節）；SHA-256 記入 worklog | A、B |
| `../live2-data/evidence/a/` | (a) 每個情境的 PlanResult JSON 與一行摘要、`usage()` 的輸出 | B |
| `../live2-data/evidence/b/` | (b) 的畫面擷取（若工具能存檔）或頁面文字、Streamlit 伺服器的標準輸出與錯誤 | B |
| `../live2-data/logs/` | 各步驟的標準輸出與錯誤、離線核對的結果（不含座標、金鑰） | A、B |
| `docs/governance/records/worklog/<開始日>-live2.md` | **進 git**：worklog（第 10 節的內容限制） | A、B |

**不寫入** `data/` 的任何路徑（不按「更新 Profile」、不上傳 GPX，`user-01` 不變；產品讀取時也不會建立 `store.lock`）；不修改任何追蹤中的檔（上表兩個進 git 的檔除外）。

## 7. 執行契約

### 7.1 設定檔的內容（DD-CONF-2；相對路徑以設定檔所在的 `../live2-data/` 解析）

```json
{"format": "moto-app-config/1",
 "rider_profile": "rider-profile.json",
 "anchors": "anchors.json",
 "vocabulary": "../moto-touring-copilot/src/moto_copilot/kb/content/vocabulary-v1.json",
 "knowledge": "../moto-touring-copilot/src/moto_copilot/kb/content/kb-v1.json",
 "profile_store": "../moto-touring-copilot/data/private/profile",
 "route_snapshots": "routes",
 "town_areas": "towns/town-areas-20261128.json",
 "forecast": "forecast/forecast-<F>-F-D0047-021-023.json",
 "dusk": "dusk/dusk-<F>.json",
 "road_events": null,
 "planner": null}
```

- `../moto-touring-copilot/` 是 repo 本身（以 `../live2-data/` 為起點）；repo 的資料夾名稱不同時改用對應的相對路徑，寫法照 DD-CONF-2（不展開 `~`、環境變數或萬用字元）。
- `config-a0.json`：`forecast`、`dusk` 指向尚不存在的檔（Phase A 的就緒核對預期它們不就緒）；`planner` null。
- `config-a.json`、`config-b.json`：`planner` 是 `{"cap_usd": <第 8 節的值>, "reference": "docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md"}`（D-45 所在的紀錄）。
- `road_events` null：規則 4 是 UNKNOWN，計畫狀態最多 `CONDITIONAL`（DD-CONF-11 (4)；`DESIGN.md` §4.2）。這是已知的產品限制，照實記錄，不寫成路況良好。

### 7.2 Phase A（不連網、不花錢）

**A-1 段**（現在可以做）

1. 前置：記錄 `git rev-parse HEAD`；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 必須是 0；記錄 `git diff --stat 1b3b0d5 HEAD -- src/moto_copilot/routing src/moto_copilot/routes`（W-E2-ROUTE 所用程式之後的差異，只作紀錄）。
2. 以 `git -c core.autocrlf=false archive HEAD src` 匯出到 session 的 scratchpad，逐檔核對等於 tree 的 blob（前例 `20261128-e2-route.md` 第 3 節、`20261129-e2-wx.md` 第 8.5 節）。
3. 建立 `../live2-data/`（第 6 節的條件）；核對第 6.1 節前六列的 SHA-256，任一不符就停止；複製四個快照與鄉鎮檔，再核對複本的 SHA-256。
4. `../live2-data/scripts/build_anchors.py`：讀 `landmarks.json`，寫出 `anchors.json`（第 6.2 節）；以 `product.files.load_anchors` 讀回成功；標準輸出只有計數與 SHA-256，不印座標。
5. `../live2-data/scripts/check_e2key.py`（**TI-CONF-E2KEY 的核對**）：在載入產品之前把 socket 的連線函式換成丟出例外；以 `sys.path` 只含匯出的 `src`（加標準函式庫與 `.venv` 的 site-packages）、`python -I` 執行；讀 VOCAB-v1（`kb.vocabulary.load_vocabulary`）、`anchors.json`（`load_anchors`）、`SnapshotStore(../live2-data/routes)`，建構 `ProductResolver`（`start_anchor=None`），對四條路線各呼叫一次 `resolver(route_request, "snapshot")`：R1 `round_trip` LM-01 → LM-02、R2 `one_way` LM-01 → LM-02、R3 `round_trip` LM-03 → LM-04、R4 `round_trip` LM-05 → LM-06，`via` 都是空的，`kind` 都是 `landmark`、`entry_ref_id` 都是 null。**期望**：每一條都得到 `ResolvedRoute`，`route.route_id` 依序等於 `RS-c91d69bf9d`、`RS-73512949c4`、`RS-eedbf8303f`、`RS-6db51cb5d6`。標準輸出只有路線代號、`route_id` 與成立／不成立。另核對 `../live2-data/routes/` 的檔案集合與雜湊在執行前後相同（沒有寫入）。
6. 寫 worklog（A-1 段），回報。

**A-2 段**（Q-LIVE-1、Q-LIVE-2 回答之後）

7. 寫 `rider-profile.json`（以 `product.files.load_rider_profile` 讀回）與 `config-a0.json`（以 `product.config.load_config` 讀回）。
8. `../live2-data/scripts/check_ready.py`：同樣在匯出上、socket 被封鎖；`load_backend(config-a0.json, env_file=None)`（**不傳 `env_file`**：不讀 `.env`）；`readiness()` 必須**恰好**是 `("planner", "sources", "rule3")`（BE-3 的順序；`profile`、`vocabulary`、`pace`、`resolver`、`knowledge` 都就緒）。標準輸出只有代號清單、`pace` 的版本字串（`user-01`）與知識庫的條目數，不印配速表的任何數值、行程代號或雜湊。
9. 寫 worklog（A-2 段），回報；Orchestrator 依第 11.2 節核對。

### 7.3 Phase B（同一天 F）

0. 前置：主 checkout；記錄 HEAD；`git status --porcelain -- src app .streamlit` 是空的；私有檔計數 0；第 5.3 節的條件已由 Orchestrator 記錄。若 HEAD 的 `src/` 與 Phase A 的匯出不同，先在主 checkout 以同一程式重跑第 5 步（`check_e2key.py`，socket 封鎖），必須全部成立。檢查環境中是否已有 `ANTHROPIC_API_KEY` 只看「是否存在」，不讀值；若存在，記錄「產品使用環境中的值」（D-43 的規則），不清除、不覆寫。
1. **氣象署（Q-LIVE-3）**：記錄開始時刻 T0（整秒，+08:00）；建立空的 `../cwa-probe-raw/live2/`；在 repo 根目錄、前景執行一次：

   ```bash
   PYTHONPATH=src .venv/Scripts/python.exe experiments/cwa_probe/probe.py --key-env-name CWA_API_KEY \
     --request 'F-D0047-021;ElementName=3小時降雨機率' \
     --request 'F-D0047-023;ElementName=12小時降雨機率' \
     --request 'A-B0062-001;Date=<F+1>' \
     --raw-dir "../cwa-probe-raw/live2" \
     --summary-out experiments/cwa_probe/results/probe-<F>-live2.json
   ```

   合計 3 個請求、各一次、不重試；只連 `opendata.cwa.gov.tw`；exit code 不是 0 就停止。日出日沒的回應可能涵蓋全部縣市（公開資料，D-17 的前例）。
2. **離線解析**：`../live2-data/scripts/parse_cwa.py`（socket 封鎖）：`sources.forecast.parse_forecast` 解析兩個預報回應（`fetched_at` ＝ T0）、`merge`、`write_snapshot`；`sources.dusk.parse_dusk_table`（`fetched_at` ＝ T0）、`write_table`。核對：預報的 `level` 是 `township`；3 小時的資料涵蓋 F+1 的 06:00～21:00；暮光終表有「南投縣」的 F+1。不成立就停止（不重新取得）。標準輸出只有代碼、計數、時段的起訖與 SHA-256。以程式掃描（程式以 `probe.py` 的 `load_key` 取得授權碼、只輸出命中次數；前例 W-SRC-PROBE-2 第 10 節）確認摘要、快照與暮光終表沒有授權碼。
3. **就緒（不花錢）**：以 `config-a0.json` 加上預報與暮光終的路徑寫出暫時的設定，`load_backend(..., env_file=None)` 的 `readiness()` 必須恰好是 `("planner",)`。
4. **(a) AB-9 的情境（付費，程式行程 1）**：寫 `config-a.json`（`cap_usd` ＝ 第 8 節的 C_a）；在 repo 根目錄執行 `PYTHONPATH=src .venv/Scripts/python.exe ../live2-data/scripts/run_a.py --config ../live2-data/config-a.json --out ../live2-data/evidence/a`。`run_a.py` 的內容限於：`load_backend(config, env_file=ENTRY_ENV_FILE)`（產品依 D-43 讀金鑰；`ENTRY_ENV_FILE` 由產品自己決定）；`readiness()` 不是空的就結束（不規劃）；依序執行第 7.4 節的 S-A1、S-A2、S-A3，每一個以 `product/__main__.py` `_run` 的同一方式組成 `PlanForm`（`target_gpx_ref` 與 `target_gpx_turnaround_km` 都是 None、`data_mode` `snapshot`）、`backend.new_context(request_id=<uuid4>, now=backend.now())`、`planner.run.start_plan(form, ctx)`；PlanResult 先以 `plan.validate_plan_response` 核對再寫出 JSON；追問不回答（記錄題目的種類，該情境結束）；每個情境之後輸出一行：情境代號、結果類別、計畫狀態或路線錯誤代碼、`explanation.citations` 的 `doc_id` 清單、`backend.usage()` 的計數與估計金額。`PlannerUnavailable`、`PreparationFailed`、例外、或 Planner 的 `api_error`、`privacy_block`、`model_mismatch`、`budget` 類的結果 → 不執行其餘情境。不印行程描述以外的輸入、不印座標、不印金鑰；不使用 `logging`。
5. **(b) AB-1 的 Streamlit（付費，程式行程 2）**：寫 `config-b.json`（`cap_usd` ＝ C_b）；啟動（前例 `issue-42.md` 第 7 節）：

   ```bash
   STREAMLIT_BROWSER_GATHER_USAGE_STATS=false PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py \
     --server.headless true --server.address localhost --server.port <未使用的連接埠> --browser.gatherUsageStats false \
     -- --config ../live2-data/config-b.json
   ```

   伺服器的標準輸出與錯誤導到 `../live2-data/evidence/b/`。以內建瀏覽器只開啟 `http://localhost:<port>`。核對頁面沒有 TX-APP-NOT-READY；Snapshot Mode 開關是開啟的（`live_routing` 是 False 時固定開啟；若 CONF-7 已使它可切換，**保持開啟**）；FI-6（目標路線 GPX 的路徑）保持空白；**不按「更新 Profile」、不上傳任何檔**。依第 7.4 節的 S-B1 填表並按「規劃」；追問時依情境的定義回答一次，第二次追問就結束該次規劃。結果出來後擷取（或以唯讀的 JavaScript 取得頁面文字）：表單與輸入、路線確認區塊（「資料快照」、OSM 出處）、ETA、天氣表與規則 3、規則 1～5 與計畫狀態、說明與出處、來源。S-B2、S-B3 只依第 7.4 節的條件使用。結束後停止伺服器並確認行程已終止。
6. **離線整理**：(a) 每個 PlanResult 的 `explanation.citations` 對照 `kb-v1.json` 的條目與出處；能由 PlanResult 取得 `query_terms` 所需的欄位時，以 `planner.kb_query.query_terms` 與 `kb.store.search(kb, terms, limit=3)` 重算被檢索的條目（取不到時寫 NOT VERIFIED，不推測）。(b) 每個畫面檔或頁面文字檔的 SHA-256 與 ①～⑧ 的對照。以程式掃描（產品的 `load_api_key` 載入、只輸出命中次數）確認 evidence、logs、worklog 沒有 Anthropic 金鑰；以第 2 步的方式確認沒有氣象署授權碼。
7. 寫 worklog（Phase B），回報；Orchestrator 把支出記入 run record（第 8 節）並派 audit（第 11 節）。

### 7.4 情境（DA 撰寫；公開路線；Executor 不得自行改寫或新增）

共通：規劃日期 F+1；資料模式 Snapshot Mode；沒有目標路線 GPX；出發油量 100。

| 代號 | 用途 | 行程型態 | 行程描述 | 最早出發 | 最晚抵達 | 條件 |
| --- | --- | --- | --- | --- | --- | --- |
| S-A1 | (a) | 來回 | 「從埔里酒廠出發，騎到武嶺，再原路回到埔里酒廠。」 | 08:00 | 17:00 | 一定執行 |
| S-A2 | (a) | 單向 | 「從埔里酒廠騎到武嶺，單程。」 | 09:00 | 15:00 | S-A1 之後照常執行 |
| S-A3 | (a) | 來回 | 同 S-A1 | 13:00 | 18:30 | S-A2 之後照常執行 |
| S-B1 | (b) | 來回 | 同 S-A1 | 08:00 | 17:00 | 一定執行 |
| S-B2 | (b) | 來回 | 「來回：埔里酒廠到武嶺。」 | 08:00 | 17:00 | 只在 S-B1 的結果是路線錯誤（`routing_unavailable`、`snapshot_missing`）或追問兩次而沒有 PlanResult 時 |
| S-B3 | (b) | 來回 | 同 S-A1 | 13:00 | 18:30 | 只在 S-B1 或 S-B2 已有 PlanResult 時，作為第二個示範；可以不做 |

- 追問的回答：只回答情境表中已有的資訊（行程型態、起訖點、時間、油量）；其他種類的追問（例如休息的地點）選「不指定」或等同的選項；沒有這種選項就結束該次規劃。
- 每一次「規劃」（含追問之後的繼續）都算在 D-45 的次數內：(a) 最多 3 個情境、(b) 最多 3 次。

## 8. 支出（D-45）

| 項目 | 規則 |
| --- | --- |
| 子額度 | US$3.00（D-45），在 D-1 的 US$30 之內。W-LIVE-2 到目前的累計：US$0.00 |
| 每個程式行程的上限 | `cap_usd` ＝ min(US$2.40, US$3.00 − W-LIVE-2 已計入的累計, US$30.00 − 整體已計入的累計)；寫入該行程的設定檔，Orchestrator 在啟動前核對 |
| (a) 的計入 | C_a ＝ min(2.40, 3.00 − 0) ＝ **US$2.40**。計入值＝`run_a.py` 最後一次輸出的 `usage()` 估計金額（依 token 數與 `budget.py` 的價格表的估計，不是帳單） |
| (b) 的計入 | C_b ＝ min(2.40, 3.00 − (a) 的計入值)。頁面不顯示 `usage()`（DD-CONF-14 (3)），Streamlit 行程結束後無法取得它的帳本，所以 **(b) 一律以 C_b 全額計入**（上界，不是估計值也不是帳單） |
| 累計與停止 | Orchestrator 在 run record 記錄每個行程的計入值與累計；累計達 US$3.00 或整體達 US$30 時不再執行任何付費步驟（D-1 的 US$24 提醒照舊）。程式的上限由 `SpendLedger` 在每次呼叫之前以最壞情況檢查；`budget` 的停止不重試、不繞過 |
| 次數 | (a) ≤ 3 個情境、(b) ≤ 3 次規劃（D-45）；之外的任何真實呼叫都不在授權內 |
| 之後的重跑 | 第 5.3 節第 2 項的重跑只能用子額度的剩餘，由 DA 另行指示；剩餘不足時不執行，交 W-OC1-JUDGE |

以 W-PLN-LIVE-1 的實測（每次規劃約 US$0.02 以下）推估，(a) 的估計約 US$0.1 以下；但 (b) 以上限計入，所以帳面上 W-LIVE-2 的累計會接近 US$2.4～2.5。acceptor 若之後提供 Anthropic 主控台的實際金額，可以記錄在 run record 作對照，不取代本規則。

## 9. 停止條件

任何一項成立：停止受影響的步驟，**先回報，不另外做診斷性的讀取或請求**（R1-WSEED-01 的教訓），route 至派工者；需要時 Orchestrator 轉 DA。

1. `cd`、`git archive` 或任何路徑失敗；`../live2-data/` 已存在或在 git repository 之內。
2. 私有檔計數不是 0；任何輸出、檔或 worklog 中出現金鑰（掃描命中）、座標、GPX 檔名、`data/` 之下的檔名或行程代號。
3. 第 6.1 節任一 SHA-256 不符。
4. TI-CONF-E2KEY：四條路線任一沒有得到期望的 `route_id`（`snapshot_missing`、`routing_unavailable` 或不同的 `route_id`）。**不**修改錨點、不改用其他座標、不送新的路線請求、不修改 E2 的資料；交 DA。
5. Phase A 的就緒不是恰好 `("planner", "sources", "rule3")`；Phase B 第 3 步不是恰好 `("planner",)`；第 4 步或 (b) 的頁面顯示不就緒；`StoreBusy`、`StoreInconsistent`。
6. `probe.py` 的 exit code 不是 0；解析失敗；預報不是 `township`、不涵蓋 F+1 的 06:00～21:00；暮光終表沒有南投縣的 F+1。不重新取得；交 DA。
7. 第 5.3 節的條件不成立；主 checkout 的 `src/`、`app/`、`.streamlit/` 有未 commit 的修改。
8. 累計支出或次數達到第 8 節的界限；`budget` 停止；`api_error`、`privacy_block`、`model_mismatch`、`unexpected_stop`、`PlannerUnavailable`、`PreparationFailed` 或任何例外（記錄類別，不重試）。
9. 頁面上 Snapshot Mode 不是開啟的、或有任何對 `localhost` 以外的頁面操作的需要；瀏覽器工具不可用。**不以 AppTest 或其他方式代替 (b)**，回報後由 Orchestrator 與 acceptor 決定（例如 acceptor 親自操作頁面、Executor 記錄）。
10. 任何需要讀取第 6.1 節以外的私有路徑或 `.env` 的情形。

## 10. 紀錄：什麼進 git、什麼不進

**進 git**（worklog 與 `experiments/cwa_probe/results/probe-<F>-live2.json`）：HEAD 與匯出的 tree；指令（路徑以 repo 相對或 `../` 的形式，不含 OS 使用者名稱）；輔助程式的 SHA-256；第 6.1 節的雜湊核對結果；四條路線的 `route_id` 與成立／不成立；就緒的代號清單；`pace_version`（`user-01`）；氣象署：資料集代碼、請求數、HTTP 狀態、回應的大小與 SHA-256、預報的 `level`、時段的起訖、地點與時段的計數；各情境：結果類別、計畫狀態或路線錯誤代碼、規則 1～5 的 PASS／FAIL／UNKNOWN 與原因代碼、Evidence 的代號與 `source_type`、`explanation.citations` 的 `doc_id` 與出處網址（KB-v1 是公開的出處）；token 計數與估計金額；evidence 檔的 SHA-256 與 ①～⑧ 的對照；NOT VERIFIED 與停止的原因。

**不進 git、不進 log 或文件**（依 Q-LIVE-1 的答案；建議 (A)）：

- 任何金鑰或它的片段；`.env` 的任何內容。
- 座標、折線、地標位置（錨點檔、快照、PlanResult 的 waypoints 與路線）；原始的氣象署回應（公開資料，但依 D-18 的前例留在 repo 外）。
- `data/private/profile/` 的任何內容或由它導出的數值：配速表與類別門檻、行程代號、檔名、雜湊、涵蓋度摘要的數字、**ETA 與各路段的時刻**（由騎士的配速算出）。
- PlanResult JSON、畫面擷取、頁面文字、Streamlit 的伺服器輸出（留在 `../live2-data/evidence/`；Q-LIVE-1 (B) 時，只有 (b) 的結果畫面擷取可以依 (B) 的範圍進 git）。
- 送往 Anthropic 的請求與回應的內容；行程描述以外的使用者輸入路徑（FI-6 保持空白，CL-CONF-12）。

**用語**（root `CLAUDE.md`、DD-CONF-19）：`ETA_safe`／保守估計不稱為 P90 或任何百分位數；「高降雨機率提醒」與 ≥70% 的規則不稱為官方警特報；不宣稱個人配速比 Google Maps 準確；折返判斷與其他啟發式規則不描述為已驗證；隱私的說明不宣稱檔案只留在使用者的電腦上（Planner 的輸入會送往 Anthropic，氣象署請求會送往氣象署）；Snapshot Mode 的結果標示「資料快照」，預報與暮光終寫成「當天取得的快照」，不寫成即時資料；Rider Profile 若是 D-24 的值，寫明「一般的重型機車，不是騎士的車」；W-LIVE-2 不是 E1 Lite 或 E2 的結果。

## 11. Assurance

### 11.1 高風險類別與 audit

`decision-20261117-high-risk-categories.md`：**H-1**（產品讀取金鑰、付費呼叫與上限、`probe.py` 讀授權碼）、**H-2**（產品讀取 `data/private/profile/`；evidence 的去處；送往 Anthropic 與氣象署的內容）、**H-3**（實際執行的宣稱、Snapshot Mode 的標示、NOT RUN／NOT VERIFIED 的如實記錄）**涉及**；H-4 不涉及（不修改任何判定的程式）。所以 **Phase B 結束後必須 independent audit**（Bindings 第 5 節觸發條件），涵蓋 Phase A 與 Phase B，worklog 不得寫成「依 policy 未要求 audit」。

- **Reviewer 的選擇**：evidence 與輔助程式在 repo 外；依 `decision-20261128-e2-bank-s1-qda.md` §4 的前例，agy 的 sandbox 不能讀 worktree 之外的路徑時改用 Claude 的 Reviewer path，替代與證據由 Orchestrator 依 Bindings 第 3.3 節 (4) 記錄。
- **Reviewer 可以唯讀**：worklog；`experiments/cwa_probe/results/probe-<F>-live2.json`；`../live2-data/`（設定檔、Rider Profile 檔、輔助程式、logs、evidence、預報快照、暮光終表、快照與鄉鎮檔的複本——只算雜湊與讀非地理欄位）；`../cwa-probe-raw/live2/`（只算雜湊）。**不得**讀 `data/`、`.env`，不得把座標、ETA 或涵蓋度摘要的數字寫進 audit record；需要保存區內容才能核對的項目記為 NOT VERIFIED（RB-7）。
- Audit 的核對至少包含：第 9 節的停止條件是否被遵守；輔助程式只做第 7.2、7.3 節列出的事（沒有其他網路、沒有讀其他路徑、沒有印出金鑰或座標）；設定檔的 `cap_usd` 等於第 8 節的值；請求數與主機；`check_e2key.py` 的結果與 SHA-256；PlanResult 通過 `validate_plan_response`；`citations` 與 KB-v1 的對照；worklog 與 evidence 的掃描；用語。

### 11.2 Orchestrator 的核對（不是 audit）

- **Phase A 之後**：worklog 只有第 10 節允許的內容（沒有 64 位十六進位字串以外的私有識別、沒有使用者路徑、沒有座標）；四條路線全部成立；A-2 的就緒等於期望；`git status` 沒有 `data/` 路徑；私有檔計數 0。
- **Phase B 之前**：第 5.3 節的條件（記錄採用的是預設條件或替代條件）；`config-a.json` 的 `cap_usd`、`reference`；Q-LIVE-1～3 與 A-1 已完成；主 checkout 乾淨。
- **(b) 之前**：`config-b.json` 的 `cap_usd` ＝ min(2.40, 3.00 − (a) 的計入值)。
- **Phase B 之後**：把 (a)、(b) 的計入值與累計記入 run record；確認 `experiments/cwa_probe/results/` 只多一個檔、worklog 只改自己；派 audit。

## 12. NOT VERIFIED（本 record 寫成時）

| # | 項目 | 何時、如何解決 |
| --- | --- | --- |
| NV-1 | **TI-CONF-E2KEY**：以 `landmarks.json` 原值寫成的錨點檔，產品對 R1～R4 組成的 `request_key` 是否等於 W-E2-ROUTE 建立快照時的鍵。依據的推理（未執行）：`request_key` 只含 `trip_type`、各地點的 `ref_id`／`entry_ref_id` 與定義的指紋、固定的 `routing_params()`；W-E2-ROUTE 的 `definitions` 是 `landmarks.json` 的 `{lat, lon}`（float），產品的 `definitions` 是錨點檔的原值（CL-CONF-2）；VOCAB-v1 的前 9 項與 E2 的詞彙相同。仍可能不同的原因：數值或 JSON 型別在轉寫中改變、`freeway_check_method` 在 `1b3b0d5` 之後改變 | Phase A 第 5 步；Phase B 第 0 步（HEAD 改變時） |
| NV-2 | 四個快照、`landmarks.json`、鄉鎮檔仍存在且雜湊與紀錄相同 | Phase A 第 3 步 |
| NV-3 | `user-01` 保存區仍然一致（不是 `StoreBusy`／`StoreInconsistent`）；它的內容（RB-7） | A-2 第 8 步的就緒；內容對 Reviewer 維持 NOT VERIFIED |
| NV-4 | acceptor 的 `.env` 仍有有效的 `ANTHROPIC_API_KEY` 與 `CWA_API_KEY` | A-1（acceptor 確認）；Phase B 的實際結果 |
| NV-5 | 真實模型在 EXPLAIN 是否回傳非空的 `cited_doc_ids`（`explain_kb.py` 的說明：未以真實 API 測試） | Phase B (a)、(b) |
| NV-6 | 真實模型的 UNDERSTAND 是否把情境的描述解析為 `LM-01`、`LM-02`（地標），而不是公路 `RD-01`（錨點檔沒有公路代號，W-E2-ROUTE 也沒有公路的快照；解析成公路時是 `routing_unavailable`） | Phase B；S-B2 是唯一的備用 |
| NV-7 | `A-B0062-001;Date=<單一日期>` 的回應能被 `parse_dusk_table` 解析（W-SRC-PROBE-2 用的是 62 個日期）；F 當天的 3 小時預報涵蓋 F+1 的 06:00～21:00 | Phase B 第 2 步 |
| NV-8 | 內建瀏覽器能否把畫面擷取存成檔（`issue-42.md` 的擷取只在對話中檢視）；不能時以頁面文字檔為 evidence | Phase B 第 5 步 |
| NV-9 | 規劃日期在 F+1、執行在 F 時，產品對日期沒有其他限制（以 `backend.now()` 為 `now`） | Phase B |
| NV-10 | 氣象署的請求次數限制（TI-CWA-LIMIT）；3 個請求不預期觸及 | 維持 NOT VERIFIED |
| NV-11 | 實際的帳單金額（第 8 節只有估計與上界） | 維持 NOT VERIFIED；acceptor 可另外提供 |
| NV-12 | AB-1 證據中「依 `README.md` 的指令」：README 目前沒有 `--config` 的指令（SPEC-DOC v3 補上） | TI-LIVE2-README |

## 13. 給 acceptor 的問題與親自事項

D-19 的適用依 `decision-20261127-acceptor-authorizations.md` §9 第 2、3 項。

**A-1（親自事項；RB-3，D-19 不適用：憑證由 acceptor 親自處理）**：確認 repo 根目錄的未追蹤 `.env` 仍有 `ANTHROPIC_API_KEY`（E2 在 12/3 使用過）與 `CWA_API_KEY`（W-E2-WX 在 11/29 使用過）兩行，Phase B 當天有效；需要輪替時由 acceptor 親自填入。只回答「是／否」，不提供值。Agents 不讀、不檢查 `.env`。

**Q-LIVE-1（W-LIVE-2 的私有資料範圍與 evidence 的去處；RB-7(1)、(3)；D-4；D-19 不適用：明確路徑須由 acceptor 確認，且涉及私有資料導出內容的去處）**

> W-LIVE-2 要讓產品程式在 Phase A 的就緒核對與 Phase B 的規劃中讀取保存區 `data/private/profile/`（`store.json` 與它列出的配速表、路段表與 16 趟配速行程的 GPX；Agent 不列出、不開啟；不寫入、不上傳、不按「更新 Profile」）。`data/` 的其他路徑一律不讀。結果中由你的配速算出的 ETA、各路段時刻與 Profile 的涵蓋度摘要，會出現在 PlanResult、畫面擷取與頁面文字中。送往 Anthropic 的是通過 LM-6 隱私檢查的 Planner 輸入（行程描述、表單值、規則結果、由配速算出的時間等；不含座標、檔名或路徑）。要怎麼處理？
> - (A) 確認上述讀取；PlanResult、畫面擷取、頁面文字與伺服器輸出都留在 repo 外的 `../live2-data/evidence/`（不進 git），Reviewer 可以唯讀該資料夾；git 只收 worklog（計數、狀態、規則結果、來源類別、出處的 `doc_id` 與公開網址、token 數與估計金額、檔案雜湊）與氣象署的結構摘要 (Recommended)
> - (B) 同 (A)，另外授權把 (b) 的結果畫面擷取（含 ETA 與各路段時刻；裁掉 Profile 的涵蓋度摘要區）放進 git 的 `docs/acceptance/live2/`，供 README／DESIGN 引用（push 即公開）
> - (C) 不授權：AB-1、AB-9 的實際執行記為 BLOCKED，AB-5 依 `derivation-oc1-remaining.md` R-4 另行判定

理由：(A) 使由騎乘資料導出的數值不進入公開的 repo，同時保留可供 audit 與向老師展示的本機證據；(B) 讓 Final Handover 的文件可以直接附畫面，但 ETA 由你的配速算出，push 之後公開。

**Q-LIVE-2（Rider Profile 的值；D-19 適用：建議選項不需要 acceptor 提供內容，不屬 §9 第 2 項的例外；前例 D-24）**

> 正式入口需要 Rider Profile 檔（油箱、油耗、預留油量、加油與休息的時間、出發錨點）。W-LIVE-2 用哪一組值？
> - (A) D-24 的一般值（油箱 17 L、油耗 5.5 L／100 km、預留 20%、加油 10 分、每 90 分休息 10 分），出發錨點 null（行程從公開地標埔里酒廠出發，不需要你的住家附近的座標）；紀錄寫明「一般的重型機車，不是騎士的車」 (Recommended)
> - (B) 你自己的車的值（請提供數字；檔案留在 repo 外，數字不進 git）；出發錨點仍是 null
> - (C) 其他（請說明）

**Q-LIVE-3（W-LIVE-2 的氣象署請求；D-3 的形式；D-19 適用：網路範圍的問題，前例 D-20～D-22、D-27；不涉及憑證的取得或輸入）**

> AB-5 需要至少一次以真實授權碼取得的預報回應紀錄，正式入口也需要當天的預報快照與暮光終表。要怎麼取得？
> - (A) 在 Phase B 當天（F），以已審查的 `probe.py` 執行一次、3 個請求：南投縣鄉鎮預報 3 小時（`F-D0047-021`）與 1 週（`F-D0047-023`）、日出日沒（`A-B0062-001`，日期 F+1，回應可能涵蓋全部縣市）；授權碼只由程式從環境或 `.env` 讀 `CWA_API_KEY`，只放在 header；只連 `opendata.cwa.gov.tw`；每個請求一次、不重試；原始回應存在 repo 外的 `../cwa-probe-raw/live2/`；只有不含授權碼與預報值的結構摘要進 git (Recommended)
> - (B) 同 (A)，但另加臺中市的兩個請求（`F-D0047-073`、`-075`），以便 R1 不能用時改用 R3（東勢區公所 ↔ 谷關）；合計 5 個請求
> - (C) 不送請求：正式入口沒有預報快照與暮光終表，不能規劃；AB-1、AB-5 依 R-4 判定

理由：(A) 只取 R1 所在的一個縣市與規劃日期一天，請求最少；R1 不能用的主要原因（NV-1、NV-6）也會使 R3 不能用，所以 (B) 的備用價值低。

**已由既有決定涵蓋、不再提問**：支出（D-45）；Anthropic 金鑰的讀取方式（D-43）；保存區的位置（D-47）；詞彙表（D-50、D-52）；知識庫維持 KB-v1（D-53）；路線（D-23 的 R1、R2，`derivation-oc1-remaining.md` L3 已選 D-23 的公開路線）。

## 14. Tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| TI-CONF-E2KEY | 本 record 第 7.2 節第 5 步的離線核對解決；不成立時停止並交 DA（不修改 E2 的資料） | DA（W-LIVE-2） | Phase A |
| TI-CONF-LIVE2-FILES | 本 record 第 6、7.1 節列出全部檔與明確路徑：**本 record 關閉其「列出」的部分**；實際的組裝由 Phase A、B 完成 | DA | 本 record |
| TI-KB-ANCHOR | W-LIVE-2 只為 D-23 的六個地標建立錨點；公路（`RD-01`～`RD-08`）與 L2 新增的地標（`LM-07`～`LM-11`）沒有錨點，正式入口對它們是 `routing_unavailable`，屬 CONF-7／SPEC-DOC v3 的揭露 | DA（SPEC-DOC v3） | SPEC-DOC v3 |
| TI-LIVE2-README | AB-1 的證據要求「依 `README.md` 的指令」：SPEC-DOC v3 在 README 寫入與本 record 第 7.3 節第 5 步相同形式的啟動指令（設定檔的格式與資料檔的取得方式以說明呈現，不放私有路徑）；How to Run 的「實際跑過」由 SPEC-DOC v3 依 AB-12 處理 | DA（SPEC-DOC v3） | SPEC-DOC v3 |
| TI-LIVE2-DOC | `DESIGN.md` §11 只寫 W-LIVE-2 的真實執行所得：路線是 Snapshot Mode、預報與暮光終是當天的快照、規則 4 是 UNKNOWN、Rider Profile 的來源、支出的計入方法；不寫成 E1／E2 的結果 | DA（SPEC-DOC v3） | SPEC-DOC v3 |
| TI-LIVE2-SUPERSEDED | 依第 5.3 節第 2 項在替代條件下執行時，之後正式入口路徑的檔若被修改，證據的效力由 DA 決定是否重跑或交 W-OC1-JUDGE | DA | Phase B 之後 |
| TI-CWA-LIMIT | 維持 NOT VERIFIED（NV-10） | DA | — |
| AB-1 與 Snapshot Mode | AB-1 的「不得記為真實資料的執行」與 Snapshot Mode 的讀法：W-LIVE-2 照實標示路線是快照、Planner 是真實 API、配速是實際資料、預報是當天取得的快照；判定屬 W-OC1-JUDGE | DA（W-OC1-JUDGE） | W-OC1-JUDGE |

## 15. 是否改變 accepted 語義；escalation

**不改變。** W-LIVE-2 只執行已接受的程式，依已接受的 AB 取得證據；情境、檔案的組裝與支出的計入方法都是 DA 在已接受範圍內的實作決定（治理 §5.3 第 2 類）。第 3 節第 3 項是 AB-9 文字的讀法，不改變它的條件；第 8 節的上界計入比 D-45 的要求更保守，不放寬任何授權。

**Escalation：沒有。** E-DA/D1 不成立：(a) 的執行方式（啟動程式或 Streamlit）、(b) 的支出計入、路線的選擇（R1 或 R3）、Phase B 的時點，後果都可以由 AB 的文字、D-45 與程式的介面裁決；AB-9 的讀法兩種的後果只差在配速資料的來源，不影響知識庫的實際整合是否被證明。E-DA/D2 不成立：本 DA 先前對 W-LIVE-2 的安排（`derivation-oc1-remaining.md` L3、`derivation-spec-conf.md` §7）沒有被 FA ruling 或 Reviewer finding 推翻或爭議。

## 16. 受影響的 work items 與 evidence

- **W-LIVE-2**：本 record 是它的契約（Lightweight；worklog `docs/governance/records/worklog/<開始日>-live2.md`）。
- **SPEC-CONF**：不修改；它的 phase acceptance 是 Phase B 的預設前提（第 5.3 節）。CONF-7 若結案，W-LIVE-2 仍只用 Snapshot Mode。
- **SPEC-DOC v3**：TI-KB-ANCHOR、TI-LIVE2-README、TI-LIVE2-DOC。
- **W-OC1-JUDGE**：AB-1、AB-5、AB-9 的判定引用 W-LIVE-2 的 worklog 與 audit；第 3 節第 3 項、第 4 節的 `citations` 規則、TI-LIVE2-SUPERSEDED、AB-1 與 Snapshot Mode。
- **Run record**：支出的累計（第 8 節）、Orchestrator 的核對（第 11.2 節）、Reviewer 的替代紀錄。
- **既有 evidence**：E2 的凍結資料與結果不受影響（W-LIVE-2 只讀快照與地標檔的複本，不修改 `../e2-freeze-data/`）；W-ING-SEED 的保存區只被讀取。

## 17. 執行紀錄

讀過：Bindings m9（全文）；`derivation-oc1-remaining.md`（全文）；`derivation-spec-conf.md`（全文，含 §16～§22）；`decision-20261204-spec-kb-phase-acceptance.md`（§1～§2 的雜湊、§5～§7）；`decision-20261127-acceptor-authorizations.md`（全文，D-1～D-53）；`outcome-contract.md`（§2.3、§3）；`derivation-spec-ing.md`（§5、§7～§13、§20）；`derivation-e2-run.md`（全文）；`decision-20261128-w-pln-live.md`（lane 段）；`decision-20261128-e2-bank-s1-qda.md` §4；run record（§3～§5、§7、事件 370～398）；worklog `20261128-e2-route.md`（全文）、`20261128-e2-vocab-geo.md`、`20261129-e2-wx.md`、`20261128-src-probe-2.md`、`20261128-e2-data-run.md`、`issue-42.md`、`20261128-rte-town-fetch.md`、`20261128-rte-town-convert.md`（以 Grep 讀相關段落）；`README.md`、`DESIGN.md`（以 Grep 讀入口與 How to Run 的段落）；第 1 節列出的程式與 `experiments/cwa_probe/probe.py` 的模組說明。每一次搜尋都指定 `docs/governance/records/`、`src/`、`experiments/`、`README.md` 或 `DESIGN.md` 下的路徑。

本 session 的 Bash 無法執行（harness 回報 set-up 錯誤），所以本 DA 沒有執行任何 git 指令、測試、雜湊計算或程式；只用了 Read、Grep、Glob、Write。第 6.1 節的雜湊全部取自既有紀錄（worklog 與 SPEC-KB phase acceptance），沒有重新計算。沒有讀取、列出或搜尋 `data/`（含 `data/private/`）與 `.env`，沒有對任何名為 `data` 或 `.env` 的路徑執行任何指令；沒有讀 repo 外的資料；沒有執行 `experiments/` 下的腳本；沒有網路、API 或 LLM 請求，沒有支出；沒有修改本 record 以外的任何檔；沒有 stage 或 commit；沒有派工任何 subagent。

Decision: W-LIVE-2 derived — Lightweight，一個 work item 兩個階段（Phase A：repo 外的檔案組裝與 TI-CONF-E2KEY、就緒的離線核對，不連網不花錢；Phase B：同一天以 `probe.py` 送 3 個氣象署請求取得南投縣預報與暮光終，之後 (a) 以 repo 外啟動程式執行 S-A1～S-A3 留存 PlanResult 作為 AB-9 的證據、(b) 在 Streamlit 正式入口以瀏覽器執行 S-B1（最多 3 次）作為 AB-1 的證據），路線是 D-23 的 R1／R2 與 W-E2-ROUTE 的既有快照（Snapshot Mode），配速是 `user-01`；A-1 段現在可以做，A-2 段等 Q-LIVE-1、Q-LIVE-2，Phase B 預設等 SPEC-CONF phase acceptance（12/12 結束前未完成時依第 5.3 節的替代條件），不等 CONF-6；支出依 D-45（每個行程上限 min(2.40, 子額度剩餘)，(b) 以上限全額計入）；結束後必須 independent audit（H-1、H-2、H-3；Claude Reviewer path 讀 repo 外 evidence）；acceptor：A-1（RB-3）與 Q-LIVE-1（RB-7）D-19 不適用，Q-LIVE-2、Q-LIVE-3 D-19 適用，皆建議 (A)；TI-CONF-E2KEY 等 12 項 NOT VERIFIED 列於第 12 節；在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation。
