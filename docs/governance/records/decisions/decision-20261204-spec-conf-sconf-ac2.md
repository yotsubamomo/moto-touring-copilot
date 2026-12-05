# Decision record — SPEC-CONF 的 SIA-SCONF-01（SCONF-AC2 的整合證據）與 SIA-SCONF-02、SIA R2 的範圍

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261204-spec-conf-sconf-ac2`（2026-12-04） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（run record `run-20261127-oc1-run7.md` 事件 419）：SPEC-CONF v1 的 Spec Integration Audit（cycle 1、R1）回報 BLOCKING，請 DA 裁決 SIA-SCONF-01 的處置與歸屬、SIA-SCONF-02 的處置，以及 SIA R2 的範圍 |
| 契約 | OC-1 → SPEC-CONF v1（`derivation-spec-conf.md` §6.0、§6.5、§8、§9 SCONF-AC1～AC7、§10、§16～§23 的 CL-CONF-1～20）；治理 §4.4、§4.7、§5.3；orch-default v2.2 §5、§6；Bindings m9 第 4、5、7 節；`decision-20261117-high-risk-categories.md` §3、§4；前例 `decision-20261204-spec-kb-skb-ac2.md`（`derivation-spec-kb.md` §17 CL-KB-5～7、§18 CL-KB-8）與 `derivation-spec-ing.md` §19 CL-ING-11 |
| 受審的 SIA record | `docs/governance/records/audit/spec-SPEC-CONF-c1-r1.md`（agy、`Verdict: BLOCKING`；SHA-256 依 run record 事件 419 為 `689ad824…d7a1`，本 DA 沒有重算） |
| **結論** | **SIA-SCONF-01 成立**，是本 DA 的 derivation gap：§9 SCONF-AC2 寫了 Spec 層級的整合條件，§6 卻沒有任何 Ticket 的 AC 完整承擔它（CONF-5 AC(3) 只涵蓋其中一部分）。以 CL-CONF-21 新增 Formal Ticket **CONF-8**（SPEC-CONF 的第八張 Ticket），只新增 `tests/test_conf_integration.py` 與 worklog，作為 SIA cycle 1 R1 之後 targeted correction 的 worklog identity；CONF-8 依 orch-default §7 結案（含自己的 R1），之後派 **SIA cycle 1 的 R2**（不是新 cycle）。不採用擴充 `tests/test_app_product_entry.py`。CL-CONF-22 把 SCONF-AC2 寫成可核對的形式（條件不放寬、不增加），SCONF-AC1 改為 CONF-1～CONF-8。**SIA-SCONF-02**：`tests/test_app_product_entry.py` 不修改（accept-as-is）；正式入口全頁含「一週」的用語掃描由 CONF-8 AC(9) 承擔（CL-CONF-23）。**SIA R2 的範圍**見第 6 節與 CL-CONF-24。高風險類別：CONF-8 為 H-1（保守標示，測試面）、H-3。不改變 accepted 語義；在 OC-1 boundary 內；不需要 acceptor；沒有 escalation |

## 1. 讀過的證據

- 治理本文 §1.2、§2.1、§2.4、§2.5、§3.3～§3.6、§4.4～§4.7、§5.3；orch-default v2.2 §5、§6（含 Spec Integration Audit 段）；Bindings m9（全文）。
- `docs/governance/records/audit/spec-SPEC-CONF-c1-r1.md`（全文；Reviewer 的結論當作待驗證的主張）。
- `derivation-spec-conf.md`（全文，§1～§23）。`decision-20261204-issue86-qda.md`（以 Grep 定位 AC(3) 與第 6 節）、`decision-20261204-issue88-qda.md`（表頭與第 1～2 節）。
- 前例：`decision-20261204-spec-kb-skb-ac2.md`（全文）、`derivation-spec-kb.md` §17、§18、`derivation-spec-ing.md` §19、§20。
- run record `run-20261127-oc1-run7.md` 事件 413～419。
- `decision-20261117-high-risk-categories.md` §3、§4、§5（Grep 定位）。
- 程式與測試（工作樹）：`tests/test_app_product_entry.py`（全文）；`tests/product_synthetic.py`（第 1～160 行）；`tests/test_app_results.py`（第 11～300、840～910 行）；`tests/test_app_weather.py`（第 600～670 行）；`app/mtc_app/page.py`（第 336～415 行）；`app/mtc_app/results.py`（第 300～380、455～544 行與函式清單）；`app/mtc_app/texts.py`（第 415～449 行與天氣、出處常數）；`src/moto_copilot/plan/schema.py`（第 230～370 行）；`src/moto_copilot/plan/validate.py` 的 `validate_plan_response`；`src/moto_copilot/planner/evaluate.py`（第 695～745 行）；`src/` 中 `EV-*` 代號的位置（Grep）。

**證據的限制**：本 session 的 Bash 工具無法啟動（harness 在執行任何指令之前回報錯誤），所以本 DA **沒有**執行 `git`、`gh`、SHA-256 或任何測試；程式以工作樹的檔案閱讀。SIA record 的 C8 探針結果（`EVIDENCE_IDS`、`CITATIONS`、`GROUPS`）是 Reviewer 的主張，本 DA 以閱讀程式核對其合理性，但 **NOT VERIFIED**；第 3 節以它為基礎的字面期望值都附停止條件，由 CONF-8 的執行核對。沒有讀取、列出或搜尋 `data/` 或 `.env`；搜尋都指定 `docs/`、`src/`、`tests/`、`app/` 下的路徑。

## 2. SIA-SCONF-01：是否成立、缺口的性質、歸屬

### 2.1 是否成立

**成立。** 以閱讀 `tests/test_app_product_entry.py` 核對 Reviewer 的四點：

| SCONF-AC2 的部分 | 既有的斷言（`test_ac3_ac2_ac1_through_main_config`、`two_plans`） | 缺口 |
| --- | --- | --- |
| 合成世界經 `app/main.py --config` 完成來回行程 | 有（`via_main`、`config_argv`；一條單向＋一條來回） | — |
| PlanResult 通過 `validate_plan_response` | 沒有直接斷言（只由 `planner.assemble` 內部的保證隱含） | 直接斷言 |
| 規則 1～4 的 Evidence 依序是 `EV-DUSK`、`EV-STATION`、（沒有 `EV-ROAD`）、`EV-FORECAST`、`EV-AREA` | 沒有任何 `evidence` 的斷言 | 全部 |
| 天氣表的回程是規則 3 的範圍 | 只斷言 Dataframe 有 2 個、含「低降雨機率」、不含 UNKNOWN | 組名、各組涵蓋的路段、與 `in_rule3_range`／回程的對應 |
| 說明有知識庫的出處（KB-2） | `FakeClient.create` 對 `EXPLAIN_KB_SYSTEM` 固定回 `"cited_doc_ids": []`（第 144～145 行），只斷言 `explanation is not None` | 全部 |
| 畫面上的每一個時間、距離、百分比可追溯到 PlanResult | 沒有 | 全部 |

SCONF-AC2 是 §9 的 Spec 層級驗收條件，治理 §4.7 要求每條 Spec AC 有對應 evidence。以閱讀程式能說明「產品大概做得對」（Reviewer 的 C8 探針亦同），但探針不是 committed 的測試，之後的修改不會被抓到；把它當作證據等於降低 §9 的條件，DA 不得這樣做。

### 2.2 缺口的性質

**本 DA 的 derivation gap**，與 SPEC-ING（SING-AC2）、SPEC-KB（SKB-AC2）相同：§9 SCONF-AC2 寫定了條件，§6 的七張 Ticket 中只有 CONF-5 AC(3) 涵蓋其中的一部分（`main.py --config`、規則 1～4 有結果、天氣表依 CONF-4、規則 3 與天氣表一致、LM-6），而 §6.5 AC(3) 沒有要求 Evidence 的順序、知識庫出處、回程與規則 3 範圍的對應、畫面數值的追溯。§8 AB-1 列「以……端到端（CONF-5 AC(3)）證明接線」只說明 AB-1 的接線，不是 SCONF-AC2 的歸屬。所以 CONF-5 依它自己的 AC 結案是正確的，不是 CONF-5 的實作缺陷；SIA 也正確地沒有重開 CONF-5 的 finding（治理 §4.7）。

### 2.3 歸屬：新增 Formal Ticket CONF-8（CL-CONF-21）

| 選項 | 判斷 |
| --- | --- |
| (a) SPEC-CONF 內的新 Formal Ticket **CONF-8**，只新增 `tests/test_conf_integration.py` | **採用。** 與 ING-4（#89）、KB-3（#90）同形式；SCONF-AC2 是已接受的 OC-1 之下、SPEC-CONF 自己的驗收條件，由 DA 在 Spec 內 derive 一張 Ticket，屬治理 §5.3 第 2 類，不需要 acceptor。新檔不碰任何已結案 Ticket 的檔，回歸面最小，也不需要另一層「只限某函式本體」的允許清單 |
| (b) 授權擴充 `tests/test_app_product_entry.py` | 不採用。該檔是 CONF-5 已結案的證據，並已由 CL-CONF-16 加入 CONF-7 的 autouse fixture（把 `live_routing` 固定為 False，使它成為 DD-CONF-9 **False 分支**的證據）；SCONF-AC2 要證明的是**目前**的正式入口（CONF-7 之後 `live_routing` 是 True），放進同一個檔會與該 fixture 衝突，必須另開允許清單或改變既有 fixture 的作用範圍，回歸面較大。修改已結案 Ticket 的證據檔也等於改寫它的範圍（前例 `decision-20261204-spec-kb-skb-ac2.md` 第 3 節選項 (c)） |
| (c) 重開 CONF-5 | 不採用。CONF-5 依它自己的 AC 結案是正確的（第 2.2 節）；重開會改寫已結案 Ticket 的契約 |
| (d) 由 SIA 的 Reviewer 寫測試 | 不可行。Reviewer 不實作（治理 §2.3）；SIA 只核對證據 |

**與 SIA 流程的關係。** orch-default §6：SIA 的 finding 依 §5 路由，修正是契約內 rework，「派 Executor targeted correction（同一 Ticket worklog identity）、審後驗證」。SCONF-AC2 沒有任何既有 Ticket 承擔，所以本裁決以 CONF-8 作為這次 targeted correction 的 worklog identity。這**不是新 cycle**（治理 §4.5 的兩個起點都不成立：沒有 FA ruling，也沒有使 subject 或契約失效的 contract change）；CONF-8 結案之後派的是 **SIA cycle 1 的 R2**（`spec-SPEC-CONF-c1-r2.md`）。CONF-8 是 Formal Ticket，依 Bindings 第 5 節必須有自己的 independent audit（R1）；Ticket 的 R1 與 SIA 的 R2 是不同的 audit instance，不得互相取代或事後重新標示（治理 §4.7；SPEC-CONF 有八張 Ticket，不適用單 Ticket fast path）。

**規模。** 一個測試檔、一個情境（一條來回行程）加一個不經 AppTest 的對照，重用 CONF-5 的合成世界與 `via_main` 的做法；預期一個 execution unit 內完成。

## 3. CONF-8 的設計依據（CL-CONF-21 的理由）

1. **入口與 Snapshot Mode。** SCONF-AC2 寫「合成錨點與快照」，所以規劃在 Snapshot Mode。CONF-7 之後 `ConfiguredBackend.live_routing` 是 True、開關可以切換（DD-CONF-9、CL-CONF-16）。CONF-8 要證明的是目前的正式入口，所以**不**修補 `live_routing`，而是在按「規劃」之前把 Snapshot Mode 的開關打開；這也順帶證明 True 分支下 Snapshot Mode 的規劃不送出路線請求（network guard）。`app/main.py` 不修改（CL-CONF-16 (2)），它以 `load_backend(path, env_file=ENTRY_ENV_FILE)` 呼叫，`route_transport` 為 None 時後端建立真的 `valhalla_client`（不連網）；Snapshot Mode 不使用它。
2. **知識庫出處的字面期望值。** `tests/product_synthetic.py` 的 `kb_doc()` 只有一筆 `KB-SYN-RAIN`（`tags` `["rule_3_FAIL"]`、`road_names` `["合成公路"]`）；`test_app_product_entry.store_round_trip` 的路線道路名稱是「合成公路」「合成支線」。依 DD-KB-3 的計分，`query_terms` 含路線的道路名稱，「合成公路」命中 `road_names`，所以檢索結果是 `["KB-SYN-RAIN"]`（規則 3 是 PASS，`rule_3_FAIL` 不命中，不影響）。這與 SIA C8 探針的 `CITATIONS` 一致。腳本化的 EXPLAIN_KB 回覆因此引用 `KB-SYN-RAIN`，`citations` 的期望值取自 `kb_doc()` 的欄位（不取自 result）。執行結果不同時停止並回報 DA，不得改字面值或產品程式去配合。
3. **Evidence 的順序。** SCONF-AC2 的「規則 1～4 的 Evidence 依序是 `EV-DUSK`、`EV-STATION`、（沒有情境檔時沒有 `EV-ROAD`）、`EV-FORECAST`、`EV-AREA`」讀作 `result["evidence"]` 中屬於這五個代號的列，依出現順序恰好是 `EV-DUSK`、`EV-STATION`、`EV-FORECAST`、`EV-AREA`，而 `EV-ROAD` 不出現；其他列（`EV-ETA`、`EV-PROFILE`、`EV-ROUTE`）不屬規則 1～4 的工具，位置不在條件內。另外核對規則結果引用的 `evidence_ids` 都在 `evidence` 中（NFR1 的 Evidence 部分）、規則 1 引用 `EV-DUSK`、規則 4 沒有引用（`evaluate.py` 第 717、731 行：`EV-DUSK` 在暮光終有 Evidence 時加入；`EV-ROAD` 只在 `source_available` 時加入）。規則 2 的 `EV-STATION` 只在有計畫的加油站時引用（第 724～725 行），合成的短路線不保證有，所以不列為條件。
4. **回程是規則 3 的範圍。** 要證明兩件事：資料上 `in_rule3_range` 恰好是回程的路段（以不依賴 `in_rule3_range` 與 `mtc_app.results` 的方式判定回程），畫面上回程那一組的組名是 `T.TX_WX_GROUP_RETURN` 而且涵蓋的路段恰好是那些路段。只比對畫面與 `in_rule3_range` 會使「回程」本身沒有被證明；只看資料則沒有證明「天氣表」。
5. **畫面數值的追溯。** SPEC-APP 的 AC(11)（`tests/test_app_results.py::test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field`）已建立並經審查的讀法：每一個 `HH:MM`、`N%`、`N 公里` 都在由 PlanResult 欄位格式化而成的允許集合中，Metric 依標籤比對，候選表逐列比對。CONF-8 沿用這個讀法，並對天氣表逐格比對（DD-CONF-12 (6) 的「每一個顯示的值都來自 `WeatherSegment` 欄位」）。掃描範圍是「結果區」：Profile 區塊（BE-4，由保存區而不是 PlanResult 產生，其追溯由 SPEC-ING 的測試承擔）與表單的輸入值（騎士的輸入）不是計畫的輸出，以字面要求它們追溯到 PlanResult 不可能成立，也不是 SCONF-AC2 的目的；這是讀法的釐清，不是放寬（CL-CONF-22 (g)）。只有固定文字常數中、不是由 PlanResult 格式化的數字可以例外，必須逐一列出（與 `tests/test_app_weather.py` 第 640 行對 `70` 的處理同形式）。
6. **審查可重跑的對照。** agy 的沙箱封鎖 AppTest 的 loopback（SIA record NV-2），所以 Reviewer 無法自行執行 CONF-8 的 AppTest 或在其上做突變。CONF-8 另加一個不經 AppTest 的對照測試（`load_backend` → `new_context` → `run.start_plan`，與 SIA C8 探針同一條路徑），對結果套用同一個資料檢查函式，使 R1 與 SIA R2 可以在沙箱中重跑並做 M1～M3。它不是 SCONF-AC2 的證據（SCONF-AC2 要求 AppTest），只是審查的輔助。

## 4. 高風險類別（CONF-8）

- **H-3 涉及**（判定 3.3 第 3 項）：CONF-8 是 SCONF-AC2 這項驗收陳述的證據。新檔的 docstring 與 worklog 必須寫明：回覆是腳本化的，結果只顯示程式怎麼處理這些回覆，不是語言模型的行為；不是 AB-1 的實際執行、W-LIVE-2 或 E2 的結果，AB-1 不因此記為 PASS；路線是合成的，幾何不是所寫地點之間的實際道路；合成知識庫條目不是公開出處的摘要；Snapshot Mode 的結果是資料快照，不稱為即時或真實的執行。
- **H-1 涉及（保守標示，測試面）**（判定 3.1 第 1 項所涉程式的測試面）：測試經 `app/main.py --config` 執行持有金鑰讀取路徑的入口。CONF-8 不修改任何讀取憑證的程式，依判定項目本來可以記為不涉及；依 `decision-20261117-high-risk-categories.md` §4 第 2 項（無法完全確定時不得記為不涉及）保守標示，作用只是 R1 必須核對：`ENTRY_ENV_FILE` 一律換成 `tmp_path` 的 `.env`、只用假金鑰、假金鑰不出現在畫面、session state、標準輸出／錯誤，不開啟 repo 根目錄的 `.env`，沒有建立真的 Anthropic client。
- **H-2 不涉及**（判定 3.2 第 4 項的「可證明的合成資料」）：只用 `tests/product_synthetic.py` 等既有合成產生器在 `tmp_path` 產生的資料；不寫 GPX。AC 仍核對 LM-6 與 `data/`、`.env` 的禁令。
- **H-4 不涉及**（§3.4「只新增測試而不改產品程式的變更」）。

依 Bindings 第 5 節，Formal Ticket 的 R1 本來就必要；上述標示只決定 R1 必須看到的內容。

## 5. SIA-SCONF-02 的處置（CL-CONF-23）

- **`tests/test_app_product_entry.py` 不修改（accept-as-is）。** 理由：finding 是 Low、non-blocking；該檔是 CONF-5 已結案的證據，為一個 non-blocking 的詞表項目而把既有檔放進 CONF-8 的修改範圍，會增加回歸面並違反「只新增一個檔」的設計。產品文字中沒有「一週」（SIA C7），`tests/test_app_weather.py` 第 613～626 行已對天氣畫面與全部新文字掃描「一週」。
- **實質的涵蓋由 CONF-8 承擔**：CONF-8 AC(9) 對 `app/main.py --config` 規劃後的整頁（`page_strings` 的每一行）以 `check_wording` 的詞表**加上「一週」**與 CL-CONF-8 的警特報規則掃描，所以 SCONF-AC6「全頁的禁用說法掃描（E-7 的詞表加『一週』）」在正式入口有 committed 的證據。
- **Tracked item TI-CONF5-WORDING**（owner DA）：之後任何經授權修改 `tests/test_app_product_entry.py` 的 work item，順帶在 `check_wording` 的詞表加入「一週」。它不是新工作，不延長 cycle。
- SIA R2 不需要核對本項（non-blocking；治理 §4.4「新 non-blocking findings 不得延長 cycle」），只記錄 disposition 的去處。

## 6. SIA R2 的範圍（CL-CONF-24）

治理 §4.4：R2 MUST 驗證 blocking finding 真正解決、修正未引入回歸、修正直接產生或暴露的 blocking defects；MUST NOT 變成第二次全面 audit。據此：

1. **Audit instance 與位置**：SPEC-CONF v1 的 Spec Integration Audit，**cycle 1、R2**；record `docs/governance/records/audit/spec-SPEC-CONF-c1-r2.md`。`primary_reviewer` 依 Bindings 第 3.3 節（agy 是 preferred；agy 的 R2 是 fresh context，MUST 重讀 R1 record 與修正後的證據）。
2. **Subject**：CONF-8 依 orch-default §7 結案（含 P8）之後的整合 subject（記為 S2）；回歸比較的基準是 R1 的 subject `05ca4db`；SCONF-AC3 的 `<最終 subject>` 改為 S2（CL-CONF-22 (i)）。
3. **Pack**（只放路徑與識別）：R1 record；本 record；`derivation-spec-conf.md` §24（CL-CONF-21～24）；CONF-8 的 Issue、worklog、R1 record；run record 中 CONF-8 的結案區塊；派工者在主 checkout 取得的 `git diff --name-status 05ca4db..S2`、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 與派工者在乾淨 worktree 對 S2 的完整 pytest 輸出（agy 沙箱無法執行 git 與 AppTest，R1 的 NV-1、NV-2）。
4. **必須核對**：
   - (a) **SIA-SCONF-01 已解決**：CONF-8 已依 orch-default §7 結案（P1～P9，R1 closure record 存在）；S2 中的 `tests/test_conf_integration.py` 以閱讀逐項涵蓋 SCONF-AC2 依 CL-CONF-22 讀的 (a)～(g)（對照 CONF-8 worklog 的 AC → 測試名稱表）；派工者的完整 pytest 在 S2 通過，且該輸出含新檔的測試；Reviewer 能執行時重跑 CONF-8 AC(8) 的對照測試與 M1～M3（不能執行時寫 NOT RUN 與原因，不記為已驗證）。
   - (b) **沒有回歸**：`git diff --name-status 05ca4db..S2` 只有 `tests/test_conf_integration.py` 與 `docs/governance/records/**`（record-only paths，Bindings 第 7 節）；`src/`、`app/`、既有測試、`experiments/` 沒有差異；私有檔計數 0；完整 pytest 通過。若 `05ca4db..S2` 含其他 work item 的 commit（例如並行的 SPEC-DOC v3），派工者在 pack 中逐一列出並說明它們只改了哪些路徑；它們改到 `src/`、`app/` 或 `tests/` 時，派工者在派 R2 之前回報 DA。
   - (c) **修正直接暴露的 blocking defects**：只限新測試揭露的產品行為缺陷（CONF-8 的停止條件會使這種情形在 R2 之前就回到 DA）。
5. **不在 R2 範圍**：§4.7 範圍 1、3、5 與 SCONF-AC4、AC6、AC7 不重審；SCONF-AC1 只核對 CONF-8 的加入；SCONF-AC3、AC5 只以第 4 項 (b) 的 diff 與計數延伸到 S2；SIA-SCONF-02 只記錄 CL-CONF-23 的 disposition；新的 non-blocking findings 不延長 cycle。
6. **之後**：R2 沒有未解的 blocking → SIA closure，DA phase acceptance 引用 R1、R2 兩份 record（orch-default §7 P10）。R2 仍 blocking → exactly one Alternate Review（`spec-SPEC-CONF-c1-alt.md`），不得派 R3。

## 7. 對排程與後續工作的影響

- **順序**：CONF-8（Issue 建立後即可開始）→ CONF-8 R1 → P8 → 派工者完整 pytest → SIA cycle 1 R2 → DA phase acceptance（SPEC-CONF）→ W-LIVE-2 Phase B。
- **依賴**：CONF-1～CONF-7 已結案（run record 事件 418），CONF-8 可以立即開始。它只新增一個測試檔，可以與不修改該檔、也不修改 `src/`、`app/`、`tests/` 的其他 work item 並行（Bindings 第 6 節，並行度 2）；並行時各用自己的 worktree，完整 pytest 不共用同一個 checkout（事件 413 的 concern (1)）。
- **時程**：一個 execution unit；以 D-38（2026-12-16）與 D-39（12/12 功能截止）衡量，CONF-8 與兩次 audit 預期在 12/5～12/7 完成，SPEC-CONF phase acceptance 不晚於原定的 12/11。CONF-8 只寫測試，不屬 D-39 的功能變更。
- **受影響的 work items**：SPEC-CONF 的 SIA（cycle 1 R2）與 phase acceptance；W-LIVE-2 Phase B（等 phase acceptance）；SPEC-DOC v3（TI-CONF-DOC 不變；本裁決不增加文件工作）。
- **既有 evidence**：CONF-1～CONF-7 的結案與 audit 不重開；CONF-5 AC(3) 仍是 AB-1 接線的輔助證據，但 SCONF-AC2 的證據改為 CONF-8 的測試。SIA R1 record 的其他判定不受影響。AB-1、AB-5、AB-9 的實際執行仍屬 W-LIVE-2；本裁決不使任何 AB 記為 PASS。

## 8. CONF-8 的 Issue 內文草稿

由 Orchestrator 依 OC-1 §4.1、D-3 建立（新增 Issue 在已接受的契約內；以 `gh` 送出中文標題時依 `docs/agents/issue-tracker.md` 與既有做法核對編碼）。送出前掃描內文：不含座標、私有路徑或含使用者名稱的絕對路徑。下方 `<…>` 由 Orchestrator 填入。

---

**標題**：CONF-8 SCONF-AC2 的整合測試（SPEC-CONF v1）

**引用**：Spec 是 SPEC-CONF v1，`docs/governance/records/decisions/derivation-spec-conf.md`（commit `<建立 Issue 時本檔所在的 commit>`）；§16～§24 的 CL-CONF-1～24 是契約的一部分，本 Ticket 的契約是 §24 的 CL-CONF-21（下文全文）與 CL-CONF-22；DA 裁決 `docs/governance/records/decisions/decision-20261204-spec-conf-sconf-ac2.md`；所屬 Outcome Contract 是 OC-1；worklog `docs/governance/records/worklog/issue-<n>.md`。本 Ticket 是 SPEC-CONF Spec Integration Audit（cycle 1）R1 的 SIA-SCONF-01（`docs/governance/records/audit/spec-SPEC-CONF-c1-r1.md`）的 targeted correction；結案之後派 SIA cycle 1 的 R2。

**§6.0 共通規則（`derivation-spec-conf.md` §6.0 全文；最後一項的測試檔名依 CL-CONF-7 (1) 更正為 `tests/test_e2_runner.py`；本 Ticket 依 CL-CONF-21 的「§6.0 的讀法」讀）**

- Spec：SPEC-CONF v1，`docs/governance/records/decisions/derivation-spec-conf.md`（commit <建立 Issue 時本檔所在的 commit>）；所屬 Outcome Contract：OC-1。只能新增或修改該 Ticket 表中列出的檔與該 Ticket 的 worklog。
- **不得修改**：FM-6 的 16 個檔（`src/moto_copilot/contracts/`、`ingest/`、`pace/` 與 `experiments/e1_lite/` 下的 `.py`），也不得在 `src/moto_copilot/ingest/`、`pace/`、`contracts/`、`experiments/e1_lite/` 新增任何檔；`experiments/`（全部，含 `experiments/freeze/`、`experiments/e2/`、`experiments/pln_live/`）；兩個 `prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`、`planner/llm/privacy.py`、`planner/llm/steps.py`、`planner/llm/explain_kb.py`；`planner/` 的其他檔、`validator/`、`plan/`、`history/`、`kb/`、`sources/`、`routes/`、`routing/`（該 Ticket 表中明列者除外）；`app/ui0_*.py`、`app/mtc_demo/`（該 Ticket 表中明列者除外）；既有測試檔（該 Ticket 表中明列者除外）；`DESIGN.md`、`README.md`、`docs/`（該 Ticket 的 worklog 除外）、`prototype/`、`pyproject.toml`、`.streamlit/`、`.gitignore`。
- **私有資料**：不讀取、不列出、不搜尋 `data/`（含 `data/private/`）與 `.env`；不對任何名為 `data` 或 `.env` 的路徑使用 `ls`、`test`、`find`、`cat`、`stat`；不 `ls` repo 根目錄；要知道是否被追蹤只用 `git ls-files` 的計數；`cd` 或 `git worktree add` 失敗就停止。不讀 repo 外的資料夾（例如 E2 的路線快照與地標檔）。產品程式沒有預設的設定檔、保存區或資料路徑；**任何測試都不得使用 `data/` 之下、repo 之內或 repo 外既有資料夾的路徑**作為設定檔、資料檔、快照資料夾、保存區或 `.env`，一律用 `tmp_path`。
- **合成資料**：座標使用遠離台灣的合成值（例如緯度 10、經度 20 附近，或示範入口 DM-1 的絕對值 ≤ 1）；時間使用 2030 年的合成時刻；地名以「示範」或「合成」開頭；GPX 在測試執行時產生，**不得把 `.gpx` 檔加入 git**；預報快照、暮光終表、鄉鎮檔、路線快照都在測試中以既有的 `*_to_json`／建立函式產生合成內容。不得複製或改寫任何私有檔或 repo 外資料的內容作為 fixture。測試中的模擬資料不得被稱為真實資料。
- **憑證、網路與費用**：不讀真的 `.env` 或環境中的真金鑰；金鑰在測試中只用假字串（例如 `"sk-test-not-a-key"`），以 `monkeypatch.delenv`／`setenv` 控制環境；**不建立真的 Anthropic client**（`AnthropicTransport` 一律注入 `client_factory`）；不連網、不呼叫任何 API 或 LLM、不花錢；不執行 `experiments/` 下的腳本；不啟動對外連線的伺服器（HT-1 的實際啟動只聽 `localhost`，只在該 Ticket 明列時執行）。程式、log、標準輸出、例外訊息、`repr`、畫面與 worklog **都不得輸出金鑰**。
- 每一次搜尋都指定明確的路徑，不從 repo root 搜尋。
- 錯誤訊息、`repr`、標準輸出與 worklog 不含路徑、檔名、座標、鄉鎮名稱、金鑰、設定值或行程描述；`product` 與修改的 `app/` 檔不使用 `logging`、`print`（CLI 的標準輸出除外，只有 DD-CONF-16 列出的內容）。
- 用語依 DD-CONF-19 與 root `CLAUDE.md`：`ETA_safe` 不是百分位數；≥70% 的規則不是官方警特報；不宣稱比 Google Maps 準確；啟發式規則（含折返判斷）不描述為已驗證；隱私說明不宣稱檔案只留在使用者的電腦上；模擬資料不稱為真實。
- 完整的 pytest 通過（在位元等於 HEAD 的 checkout 上執行，PA-APP-C1）；`tests/test_e2_runner.py` 的 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 不修改且通過；`git diff --stat <Ticket 的基線>..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm` 是空的；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 是 0；worklog 列出 AC → 測試名稱，以及修改的每一個既有斷言。

**CL-CONF-21：CONF-8 SCONF-AC2 的整合測試（全文，與 `derivation-spec-conf.md` §24.1 逐字相同；不一致時以該小節為準）**

§6.0 全文適用，依下文「§6.0 的讀法」讀。

- **範圍**：以 `app/main.py --config` 的 AppTest 規劃一條合成來回行程，實作 §9 SCONF-AC2（依 CL-CONF-22 讀）；另加一個不經 AppTest 的對照（AC(8)）。只寫測試，不修改產品程式、`app/`、既有測試或其他檔。
- **檔**：只新增 `tests/test_conf_integration.py`（UTF-8、無 BOM、LF）與 worklog。可以**匯入**（不修改）`tests/test_app_product_entry.py`、`tests/test_app_results.py`、`tests/app_support.py`、`tests/product_synthetic.py`、`tests/test_product_route_tools.py`、`tests/test_routing_engine.py`、`tests/test_integration_pln.py` 與它們匯入的測試輔助（含 fixture，例如 `via_main`）；不得匯入名稱以 `test_` 開頭的物件，不得 `from … import *`（避免重複收集）。缺少的輔助寫在新檔內。
- **AC**：
  - (1) **世界與入口**：在 `tmp_path` 以 `test_product_route_tools.World` 與 `product_synthetic.store_template` 建立 CONF-5 的合成世界（ING-2 格式的合成保存區、KB-1 格式的合成詞彙表與知識庫 `product_synthetic.kb_doc()`、合成錨點、以 `test_app_product_entry.store_round_trip` 存入的來回快照、合成預報快照、暮光終表、鄉鎮檔），`road_events` 為 null（沒有情境檔），設定檔的 `planner` 是合成的上限與出處。AppTest 執行 `app/main.py`，`sys.argv` 為 `["main.py", "--config", <設定檔>]`；`moto_copilot.product.backend.ENTRY_ENV_FILE` 換成 `tmp_path` 中只含假金鑰的 `.env`，環境中設假金鑰；`load_backend` 只以包裝補上新檔的腳本化 `client_factory` 與合成時鐘（`test_app_product_entry.via_main` 的做法，可以直接使用該 fixture）；`st.cache_resource` 在測試前後清除。斷言 `load_backend` 被呼叫一次、回傳 `ConfiguredBackend`、`readiness() == ()`。**不修補** `ConfiguredBackend.live_routing`（CONF-7 之後為 True）；在按「規劃」之前以 `F.K_SNAPSHOT` 的開關開啟 Snapshot Mode；開關不能開啟時停止並回報 DA。
  - (2) **規劃**：自由文字是 `test_app_product_entry.TEXT_ROUND`，其他欄位同 `test_app_product_entry.fill`。腳本化 client 依 system 回覆：UNDERSTAND → `test_app_product_entry.understand("round_trip")`；`planner.llm.explain_kb.EXPLAIN_KB_SYSTEM` → `{"text": "計畫狀態：CONDITIONAL。", "cited_doc_ids": ["KB-SYN-RAIN"]}`；REPLAN → `{"changes": []}`；其他 system（含 `prompts.EXPLAIN_SYSTEM`）→ 測試失敗；每一個請求都記錄。按一次「規劃」之後：`S.OUTCOME` 是 `run.PlanOutcome`；`result_kind` 為 `plan`；`route.trip_type` 為 `round_trip`、`route.route_source` 為 `routing`；`adopted_conditions.data_mode` 為 `snapshot`；推薦候選的計畫狀態為 `CONDITIONAL`；全程沒有 socket 連線，沒有建立 `anthropic.Anthropic`（AC(10) 的 guard）。
  - (3) **Schema**：`plan.validate_plan_response(result) == []`（直接斷言）。
  - (4) **Evidence**：`ids = [row["evidence_id"] for row in result["evidence"]]` 沒有重複；`"EV-ROAD" not in ids`；`[i for i in ids if i in {"EV-DUSK", "EV-STATION", "EV-ROAD", "EV-FORECAST", "EV-AREA"}] == ["EV-DUSK", "EV-STATION", "EV-FORECAST", "EV-AREA"]`；每一個候選的每一條規則結果的 `evidence_ids` 都在 `ids` 中；推薦候選規則 1 的 `evidence_ids` 含 `"EV-DUSK"`；規則 4 的 `result` 為 `UNKNOWN`、`evidence_ids == []`。
  - (5) **天氣表的回程是規則 3 的範圍**：(a) 資料：推薦候選的 `weather` 非空、`seg_index` 依序是 0～n−1；以**不依賴** `in_rule3_range` 與 `mtc_app.results` 的方式決定回程的路段（例如以 PlanResult 的折返檢查點，或以 `routes`／`routing` 的公開函式對 `store_round_trip` 存入的路線計算去程的路段數；所用方式與理由寫進 worklog），斷言 `in_rule3_range` 在回程的路段恰好為 True、在去程恰好為 False，兩者都非空。(b) 畫面：試算結果 tab 的天氣區中，組名依序恰好是 `plan.texts.TX_OPT_OUTBOUND`（「去程」）與 `mtc_app.texts.TX_WX_GROUP_RETURN`，各接一個 Dataframe；兩個 Dataframe 的「區段」欄涵蓋的 `seg_index + 1` 集合分別等於 (a) 的去程與回程；每一列的每一格等於新檔自己依 DD-CONF-12 (2) 與 D-42（相鄰、`in_rule3_range` 相同、預報時段、時段長度、降雨機率、分類都相同才合併）組成的 run，以 `plan` 的格式化函式與 `mtc_app.texts` 的固定樣板把 `WeatherSegment` 欄位格式化的結果；不得以 `mtc_app.results` 的 `weather_row`、`weather_runs`、`weather_groups` 產生期望值。
  - (6) **畫面數值的追溯**：「結果區」是 AppTest 樹以 `walk` 的順序位於「規劃」按鈕（key `F.K_PLAN`）之後的全部節點（PG-1 的 (4)～(8)：進度、追問、路線區、過期提示與兩個 tab），加上按鈕之前、由結果決定的 PG-3 標籤與 U-9 說明。新檔先斷言結果區含路線確認區塊的距離 Metric、四張卡片的 Metric、`T.TX_CONF_OSM` 與兩個 tab 的全部 Table／Dataframe，而結果區以外沒有 Tab、Dataframe，也沒有路線區或卡片的 Metric（Profile 區塊的 Metric 依 BE-4 由保存區產生，不在範圍內）。對結果區沿用 `tests/test_app_results.py::test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field` 的規則，以該檔的 `allowed(result)` 為允許集合：每一個 `HH:MM`、`N%`、`N 公里` 都在允許集合中；每一個 Metric 依標籤比對（距離等於 `fmt_km(route.distance_m)`、餘裕在分鐘集合或「—」、其他在時間集合或「—」）；候選表（以欄名辨識）依該測試的方式逐列比對；天氣表依 AC(5)(b) 逐格比對；比對到的 token 總數大於 0。唯一允許的例外是逐字出現在畫面上的固定文字常數（`mtc_app.texts`、`plan.texts` 的模組常數）之中、不是由 PlanResult 格式化的 token：新檔以常數名稱逐一列出並斷言其出現次數。
  - (7) **知識庫出處（KB-2）**：EXPLAIN_KB 的請求至少一次；每一次的 payload 的 `kb_excerpts` 的 `doc_id` 依序字面等於 `["KB-SYN-RAIN"]`（DA 依 `kb_doc()` 的 `road_names` 與合成路線的道路名稱「合成公路」推得），每一項的鍵只有 `doc_id`、`excerpt`；`explanation.planner_text_status` 為 `attached`；`explanation.citations == [{"doc_id": "KB-SYN-RAIN", "title": "合成降雨機率說明", "locator": "合成章節"}]`，期望值由 `kb_doc()` 的條目欄位組成，不取自 result；畫面：試算結果 tab 有 `**出處**`（`T.LABEL_CITATIONS`），其後的 Markdown（去掉跳脫）含 `"- " + 標題 + T.TX_LIST_SEPARATOR + 位置`（以 `kb_doc()` 的欄位組成），`planner_text` 與 `T.TX_PLANNER_SUPPLEMENT` 都顯示；每一份 `user_text` 通過 LM-6（`serialized_problem`、`outgoing_problem` 都沒有問題）且不含 `kb_doc()` 條目的 `source.url`。
  - (8) **審查可重跑的對照（不經 AppTest）**：同一個世界與腳本化 client，以 `load_backend(<設定檔>, env_file=<tmp_path 的 .env>, client_factory=<腳本化>, clock=<合成時鐘>)` → `new_context` → `run.start_plan(<與 (2) 等值的 PlanForm，data_mode 為 snapshot>, ctx)`，對結果執行與 AppTest 測試共用的資料檢查函式（(3)、(4)、(5)(a)、(7) 的資料部分）；PlanForm 的組成方式寫進 worklog。這個測試不是 SCONF-AC2 的證據（SCONF-AC2 要求 AppTest），只是讓不能執行 AppTest 的審查環境可以重跑與做突變。
  - (9) **用語與金鑰**：規劃後整頁（`app_support.page_strings(at)` 的每一行）通過新檔的用語檢查：`test_app_product_entry.check_wording` 的詞表**加上「一週」**，以及 CL-CONF-8 的警特報規則（SCONF-AC6；CL-CONF-23）；假金鑰不出現在畫面、session state（含元件狀態）、標準輸出與標準錯誤。
  - (10) **隔離**：新檔的 autouse fixture 使用 `app_support` 的 network guard 與 client 計數（`apptest_socketpair`、`no_network_no_llm`），刪除開發者環境中的金鑰與端點變數，清空 `STUB`；另有一個測試確認 guard 生效。不開啟 repo 根目錄的 `.env`；不建立真的 Anthropic client（`client_factory` 一律注入）。除了 `tmp_path` 之下的檔，新檔自己的程式（模組層、fixture、測試函式）與情境執行期間不開啟 repo 中的其他資料檔；允許匯入的既有模組在匯入時、`tests/conftest.py` 在收集時的讀取不在此限（CL-KB-8 的同一讀法），但 `data/`、`.env` 與讀出金鑰值的禁令沒有例外。
  - (11) **突變**（在 repository 外的副本，只執行新檔）至少五個，都必須使 AppTest 測試失敗，M1～M3 也必須使 (8) 失敗：M1 KB-2 附加 `explanation.citations` 之處恆為空；M2 `planner/assemble.py` 的 Evidence 列使 `EV-AREA` 排在 `EV-FORECAST` 之前；M3 計算來回行程 `in_rule3_range` 的 planner 程式把去程與回程反轉；M4 `app/mtc_app/results.py` 天氣表「降雨機率」格顯示 `pop_pct + 10`；M5 `app/mtc_app/results.py` 的出發時刻卡片顯示的時刻加 1 分鐘。某個突變沒有使測試失敗時，加強測試使它失敗（不得把突變換成較弱的版本）；做不到時停止並回報 DA。worklog 記錄每個突變的改動與使測試失敗的斷言。
  - (12) **不修改與完整測試**：`git diff --name-status <派工 HEAD>..<結案 subject>` 只有新檔與 worklog；`src/`、`app/`、既有測試、`experiments/` 都不變；完整 pytest 通過（派工者在乾淨 worktree 的執行是正式證據），含 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`；worklog 列出 AC → 測試名稱，以及 SCONF-AC2（依 CL-CONF-22）的 (a)～(g) → 測試名稱。
  - (13) **用語（H-3）**：新檔的 docstring 與 worklog 寫明：回覆是腳本化的，結果只顯示程式怎麼處理這些回覆，不是語言模型的行為；不是 AB-1 的實際執行、W-LIVE-2 或 E2 的結果，AB-1 不因此記為 PASS；路線是合成的，幾何不是所寫地點之間的實際道路；合成知識庫條目不是公開出處的摘要；Snapshot Mode 的結果是資料快照，不稱為即時或真實的執行。
- **停止條件**：(4) 的順序或 (7) 的字面結果與執行結果不同；(5)(a) 找不到獨立的判定方式；(6) 有允許集合與列出的固定文字以外、不能追溯的 token；Snapshot Mode 的開關不能開啟；需要修改既有檔或產品程式才能寫成；或測試揭露產品行為的缺陷。都停止並回報 DA；不得改字面值、允許集合或產品程式去配合。
- **§6.0 的讀法**：§6.0「不得修改」對 CONF-8 另加 `src/` 全部、`app/` 全部與全部既有測試檔（只有新檔與 worklog 可以新增）；§6.0 的「合成資料」由 CONF-5 的既有合成產生器滿足（CL-CONF-3），本 Ticket 不寫 GPX；§6.0 最後一項的完整 pytest 依 AC(12)。
- **依賴**：CONF-1～CONF-7 結案（已滿足，run record 事件 418）。
- **高風險類別**：H-3（判定 3.3 第 3 項：驗收陳述的證據與其用語）；H-1（保守標示，測試面：判定 3.1 第 1 項所涉入口的測試；R1 核對 AC(9)、(10) 的金鑰與 `.env` 項）；H-2、H-4 不涉及（理由見 `decision-20261204-spec-conf-sconf-ac2.md` 第 4 節）。
- **結案**：依 orch-default §7，與 CONF-1～CONF-7 相同（含 R1）。CONF-8 的 R1 不是 SIA；SIA cycle 1 的 R2（CL-CONF-24）也不取代 CONF-8 的 R1。

**CL-CONF-22（全文，與 `derivation-spec-conf.md` §24 表中 CL-CONF-22 列逐字相同）**

**SCONF-AC1** 改為：CONF-1～CONF-8 依 orch-default §7 結案（CONF-6、CONF-7 已結案，沒有放掉，D-44）。**SCONF-AC2** 依下列讀，條件不放寬也不增加：(a)「合成的保存區＋……鄉鎮檔」＝CONF-5 的合成世界（`tests/product_synthetic.py`、`tests/test_product_route_tools.py` 的 `World`、`tests/test_app_product_entry.py` 的 `store_round_trip`），沒有情境檔；(b)「以 `app/main.py --config` 的 AppTest 完成一條來回行程」＝AppTest 執行 `app/main.py`、`sys.argv` 含 `--config`，在 Snapshot Mode 按一次「規劃」得到 `result_kind` 為 `plan`、`trip_type` 為 `round_trip` 的 PlanResult（CONF-7 之後的 `live_routing` 不修補，開關由測試開啟）；(c)「PlanResult 通過 `validate_plan_response`」＝直接斷言 `plan.validate_plan_response(result) == []`；(d)「規則 1～4 的 Evidence 依序是……」＝`result["evidence"]` 中屬於 `EV-DUSK`、`EV-STATION`、`EV-ROAD`、`EV-FORECAST`、`EV-AREA` 的列，依出現順序恰好是 `EV-DUSK`、`EV-STATION`、`EV-FORECAST`、`EV-AREA`，`EV-ROAD` 不出現；`EV-ETA`、`EV-PROFILE`、`EV-ROUTE` 的位置不在條件內；(e)「天氣表的回程是規則 3 的範圍」＝`in_rule3_range` 恰好在回程的路段為 True（回程以不依賴 `in_rule3_range` 的方式判定），而畫面上組名為 `TX_WX_GROUP_RETURN` 的表恰好涵蓋這些路段、「去程」的表恰好涵蓋其他路段；(f)「說明有知識庫的出處（KB-2）」＝`planner_text_status` 為 `attached`、`citations` 非空，每一筆可追溯到知識庫中被檢索的條目（同代號、同 `title` 與 `locator`、是送給 EXPLAIN 的 `kb_excerpts` 之一），而且顯示在畫面的「出處」之下；(g)「畫面上的每一個時間、距離、百分比可追溯到 PlanResult」＝CONF-8 AC(6) 的「結果區」中每一個 `HH:MM`、`N%`、`N 公里` 與每一個 Metric 都依 SPEC-APP AC(11)（`tests/test_app_results.py::test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field`）已審查的規則追溯到 PlanResult 的欄位，天氣表逐格追溯到 `WeatherSegment`（DD-CONF-12 (6)）；Profile 區塊（BE-4，由保存區產生，其追溯屬 SPEC-ING）與表單的輸入值（騎士的輸入）不是 PlanResult 的輸出，不在此條件內。SCONF-AC2 的證據是 CONF-8 結案 subject 中 `tests/test_conf_integration.py` 的 AppTest 測試；CONF-5 AC(3) 仍是 AB-1 接線的輔助證據，單獨不足以涵蓋 SCONF-AC2。**SCONF-AC3** 的 `<最終 subject>` 是 SIA cycle 1 R2 的 subject（CONF-8 結案之後）。**§10** 的順序改為：CONF-8 → R1 → SIA cycle 1 R2 → SPEC-CONF phase acceptance → W-LIVE-2 Phase B。AB-1 不因本項或 CONF-8 記為 PASS

---

## 9. 是否改變 accepted 語義；boundary；acceptor；escalation

- **不改變 accepted 語義。** CL-CONF-21 為 §9 已寫的 Spec 層級條件指定承擔的 Ticket；CL-CONF-22 只把 SCONF-AC2 的用詞寫成可以核對的形式，條件沒有放寬也沒有增加（「結果區」的讀法見第 3 節第 5 項：Profile 區塊與表單輸入不是 PlanResult 的輸出，SPEC-APP AC(11) 已用同一讀法並經審查與 phase acceptance）；SCONF-AC1 加入 CONF-8 是新增 Ticket 的必然結果；CL-CONF-23、CL-CONF-24 是 non-blocking finding 的 disposition 與治理 §4.4 對 R2 範圍的套用。沒有新增 Must，沒有改變 AB 的分配。這是 derived contract 的補充（治理 §5.3 第 2 類），SPEC-CONF 的版本不變。
- **Boundary**：在 OC-1 boundary 內；只新增一個測試檔與 worklog；不碰產品程式、`app/`、既有測試、FM-6、E1 與 E2 的凍結檔或私有資料；不連網、不花費。
- **Acceptor**：沒有需要 acceptor 的問題。不涉及 RB-1～RB-7（建立 Issue 在已接受的契約內；關閉 Issue 仍屬 RB-1，保留給使用者），不改變 accepted 語義。
- **Escalation：沒有。**
  - E-DA/D1 不成立：(a)～(d) 四個選項由 Bindings 第 4、5 節、治理 §2.3、§4.7、orch-default §6 與兩個前例明文裁決；字面期望值由 `kb_doc()` 的內容、DD-KB-3 與 `evaluate.py` 的程式確定地推得，並附停止條件。
  - E-DA/D2 不成立：SIA-SCONF-01 是經 route 的 Reviewer finding，但它沒有推翻或爭議本 DA 對同一問題的先前決定——本 DA 先前沒有裁決 SCONF-AC2 的證據歸屬（§8 AB-1 的 CONF-5 AC(3) 只說明 AB-1 的接線；「SCONF-AC2 的證據是 CONF-5 AC(3)」是事件 418 派工 pack 的陳述，不是 DA 的決定）。本 DA 同意 finding，缺口由本 DA 自己的 derivation 造成，在此補上；沒有仍有爭議的設計問題。

## 10. 執行紀錄

讀取見第 1 節。Bash 工具無法啟動，所以沒有執行任何指令或測試，**沒有 commit**、沒有計算 SHA-256（由派工者核對後提交）。寫入：本 record（新檔）與 `derivation-spec-conf.md` 末尾追加的 §24（只追加，沒有改動既有行）。沒有讀取、列出或搜尋 `data/` 或 `.env`，沒有讀 repo 外的資料夾；沒有網路、API 或 LLM 請求，沒有支出；沒有修改程式、測試、Issues 或其他 records；沒有派工任何 subagent。

Decision: SIA-SCONF-01 成立（本 DA 的 derivation gap：SCONF-AC2 沒有 Ticket 完整承擔）。以 CL-CONF-21 新增 Formal Ticket CONF-8，只新增 `tests/test_conf_integration.py`：經 `app/main.py --config` 的 AppTest 以 Snapshot Mode 規劃一條合成來回行程，直接斷言 `validate_plan_response(result) == []`、規則 1～4 的 Evidence 順序（`EV-DUSK`、`EV-STATION`、`EV-FORECAST`、`EV-AREA`，沒有 `EV-ROAD`）、`in_rule3_range` 恰好是回程且天氣表的回程組涵蓋這些路段、知識庫出處 `KB-SYN-RAIN` 經檢索、引用並顯示、結果區每一個時間、距離、百分比可追溯到 PlanResult，加上不經 AppTest 的對照與五個突變；含自己的 R1，之後派 SIA cycle 1 的 R2（範圍依 CL-CONF-24）。CL-CONF-22 寫定 SCONF-AC2 的讀法並把 SCONF-AC1 改為 CONF-1～CONF-8；CL-CONF-23：SIA-SCONF-02 accept-as-is，「一週」的全頁掃描由 CONF-8 承擔，TI-CONF5-WORDING。高風險類別 H-1（保守，測試面）、H-3。不改變 accepted 語義；在 OC-1 boundary 內；不需要 acceptor；沒有 escalation。
