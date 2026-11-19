# Issue #24 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，接受 commit `873e37a`）→ SPEC-RTE v1（`docs/governance/records/decisions/derivation-spec-rte.md`，Issue 引用 commit `457146d`，§3、§4、§6.0、§6.1）→ Issue #24，RTE-1 |
| Subject BASE | `71c4ae9b20f5bd7bffe32d4255823d8b47121280` |
| Subject HEAD | detached HEAD `7a306d175c078087aedba7a324e640d9f20e798e`，本次專用 worktree |
| Implementation commit | `5c3510914845092b9788f1277026901a1549f97f` |
| Audit kind | **Ticket independent audit，R1，cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex；Project Bindings m3 O-6） |
| 日期 | 2026-11-19 |
| 範圍 | `src/moto_copilot/routes/segmenting.py`、`routes/__init__.py` 的匯出、新測試 `tests/test_routes_segmenting.py`、worklog、適用契約與既有介面；AB-1、AB-4、AB-13 分配給 RTE-1 的部分 |

## 1. Assurance 與 independence

| (a) Independence property | 本次做法與證據 |
| --- | --- |
| Independent context | 本次是派工所指定的 fresh Codex thread，沒有 Executor 的對話或推理；worklog、run record 的結論全部作為待驗證主張。自行讀取實作、既有原始碼、契約、diff 與歷史，並重新執行測試與額外反例。沒有派 subagent。 |
| Verifiable binding | 依 Bindings §3.3，dispatcher 應核對本次 rollout 全部 `turn_context` 的 model／effort／sandbox、存取紀錄與原樣 record SHA-256，寫入 `docs/governance/records/run/run-20261118-oc1-run3.md` §6 的本次 **#24 R1 dispatch** 事件。**此 HEAD 尚無該事件／binding 欄位**：§6 最後是事件 **74**（第 171 行，Executor 派工與回收），§5 frontier 第 12 列（第 87 行）只寫「R1 進行中」。因此不能虛構本次事件編號或宣告 rollout 已核對；見 NV-BIND-24。qualification 已通過的既有證據在 Bindings §8.2 #7，不能取代當次核對。 |
| Autonomous access | 在此 worktree 自主讀取原始材料、`git log`、完整 `git diff 71c4ae9..7a306d1`，自行執行兩輪完整 pytest、AST、路徑字串檢查與合成探測。沒有把 pack 當成 source access 上限。 |
| Self-written record | 本檔由本 Reviewer 自行新增；沒有讓 Executor 代寫、修改、篩選或轉述 verdict。唯一新增檔案是本檔；未 stage／commit。Dispatcher 後續應原樣保存並核對 SHA-256。 |

| (b) 實際 model 證據 | 結論 |
| --- | --- |
| Executor | run record §6 **事件 74**：`gov-executor`，agentId `a4008569c64de5182`，dispatcher 觀測全部 98 則 assistant 訊息的集合為 (`claude-opus-5-5`, `high`)，符合。這是 repo 內的 dispatcher 證據引用；沒有開啟其 worktree 外 transcript。 |
| Primary | 本次執行者是 **Codex**。Bindings §8.2 #7 記載 qualified mapping 是 `gpt-6.1-sol`／`high`／`workspace-write`；這是有效 mapping，**不是本次實際 rollout model 的觀測證據**。此 HEAD 尚無本次 dispatcher 核對，故當次實際 model／effort 的外部核對為 NOT VERIFIED，由 NV-BIND-24 承接。 |
| Model diversity | **no model diversity claim（不主張 model diversity）**；不以其他 audit 的觀測值填補本次證據。Context independence 與 model diversity 分開陳述。 |

本 record 的技術 verdict 依已執行的審查作出；不能取代 dispatcher 對正式 audit binding 有效性的核對。四項 properties 中，當次 binding 的外部驗證仍待上述紀錄補足，沒有宣告已完成該驗證。

## 2. 契約、來源與 subject 核對

讀取 `CLAUDE.md`、Bindings m3、`.claude/agents/gov-primary-reviewer.md`；治理 v2.2 §2.3、§3.8、§4.1～§4.7；impl-default v2 §6、§7；orch-default v2.2 的 audit dispatch、routing、completion predicates。本文採派工指定的最後一行 `Verdict: PASS`／`Verdict: BLOCKING` 格式。

核對 OC-1、SPEC-RTE §3／§4.1／§4.2／§4.9／§4.10／§6.0／§6.1；SPEC-R1 的共用介面與 CL-R1-5、CL-R1-7；SPEC-B1 CL-B1-4；高風險類別 record §3.2、§3.4、§5；SPEC-E1 phase acceptance §11；run record 事件 72～74；worklog 全文。另讀 `DESIGN.md` 的目標路線、契約 2、category scheme 與依賴，以及 SPEC-001 §7.11、相關 S 與 RI 條款。Issue 依派工附上的逐字內文審查；其提供的 SHA-256 與 run record §4 第 68 行相同。沒有查詢 GitHub。

原始碼核對包括 `routes/catalog.py` 的 Spike `build_route`、`ingest` 的參數／haversine／曲率、`GeoPoint`、`pace.classify`／`category_scheme`、`routing` 的 dataclass／`get_route`／snapshot 轉換／`nearest_on_shape`、契約常數與驗證介面，以及新測試使用的既有合成 helper。沒有另行啟動 `experiments/` 腳本或真實實驗；指定完整 pytest 包含既有 E1 的合成測試，不能當成 E1 Lite 執行結果。

實際指令與結果：

| 指令／檢查 | 結果 |
| --- | --- |
| `git status --short`；`git rev-parse HEAD` | 開始時工作目錄乾淨；HEAD 符合指定完整 SHA。 |
| `git rev-parse 71c4ae9`；`git rev-parse 5c35109` | 對應本 record 開頭的完整 BASE／implementation SHA。 |
| `git log --oneline 71c4ae9..7a306d1`；同區間 `git log --format='%h %s' --name-only` | 依序為實作 `5c35109`、worklog `9cde7f5`、run record `7a306d1`；後兩者只有 records。 |
| `git diff 71c4ae9..7a306d1`；另分別讀取新增檔全文與匯出／run record diff | 只有下列五個檔案，沒有其他實作 delta。 |
| `git diff --stat 71c4ae9..7a306d1` | 5 files changed，1181 insertions，2 deletions；如下。 |
| `git diff --exit-code 71c4ae9..7a306d1 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py experiments DESIGN.md README.md docs/spec docs/ui prototype` | exit 0，沒有輸出。 |
| `git diff --exit-code 71c4ae9..7a306d1 -- tests ':!tests/test_routes_segmenting.py'` | exit 0，沒有輸出；既有測試未修改。 |
| `git diff --name-only 5c35109..7a306d1 -- src tests experiments DESIGN.md README.md docs/spec docs/ui prototype` | 空；兩筆 record-only commits 沒有改變受測程式。 |
| `git diff --check 71c4ae9..7a306d1` | exit 0，沒有輸出。 |

```text
docs/governance/records/run/run-20261118-oc1-run3.md  |   3 +-
docs/governance/records/worklog/issue-24.md           | 213 +++++++
src/moto_copilot/routes/__init__.py                  |  21 +-
src/moto_copilot/routes/segmenting.py                | 259 ++++++++
tests/test_routes_segmenting.py                     | 687 +++++++++++++++++++++
5 files changed, 1181 insertions(+), 2 deletions(-)
```

worklog 的 stat 是 BASE 到 implementation commit；本次補核對到指定 HEAD 的完整 stat，record-only 差異均已識別。`__init__.py` 保留原來四個 Spike 名稱，只增加六個公開名稱與對應匯入。排除的 checkpoints、路線紀錄／`catalog_version`、coverage、RI 守門、鄉鎮對應均未加入本 Ticket。

以 `python -X utf8 -` 讀取 `git show 7a306d1:<path>` 的 bytes 並計算 SHA-256：segmenting 為 `2a9ee8f825e8ce4fd928091ef1f06456b3272116e4ba8cff37b586f4195273ce`，新測試為 `5c99de7fadf1e35ceac3c6c8be01037c8f8c266446170b6dbb89d153fc5c8b2c`，均與 worklog 相同。本 Windows checkout 的磁碟 bytes 是 CRLF；正規化 CRLF→LF 後逐 byte 等於 git blob，沒有內容變更。未將換行差異當成實作差異。

## 3. 自行執行的 tests 與額外探測

先以 PATH 上的 `python -c` 檢查 `Path(sys.executable).is_relative_to(Path.cwd())`、既有 `PYTEST_DEBUG_TEMPROOT` 解析後是否在 cwd：兩者都是 `True`，Python 是 3.11.2。沒有改 PATH 或覆寫 `PYTEST_DEBUG_TEMPROOT`；所有指令都在本 worktree 執行，未使用指定 executable path。

```text
python -m pytest -q
3888 passed in 217.47s (0:03:37)
exit 0

python -m pytest -q -rxX
3888 passed in 220.66s (0:03:40)
exit 0
```

兩輪輸出都是全部進度點號與上述摘要，沒有失敗、skip、xfail 或 xpass 摘要。新檔的 145 個案例包含在兩輪完整 suite 中；既有 SPEC-B1、SPEC-R1、SPEC-E1、`tests/test_integration_b1.py`、`tests/test_integration_r1.py`、`tests/test_e1_run.py`、`tests/test_routes_pace_eta.py` 均通過。

`rg -n 'skip|xfail' tests` 只有 `test_contracts.py:1157` 的說明文字及 `test_routing_store.py:330` 的函式名稱 `...being_skipped`；另用 `python -X utf8 -` 對 `tests/**/*.py` 做 AST 掃描，`skip`／`skipif`／`xfail`／`importorskip` attributes 為 **0**。沒有以文字中出現 skipped 誤判為 skip marker。

額外探測均由 stdin 的 `python -X utf8 -` 執行，沒有建立腳本或 fixture，也沒有修改受審檔案：

1. 載入新測試的合成 helper，逐一對 `ERROR_CASES` 的 **33** 種輸入呼叫 `segment_route`，核對 `SegmentingError.reason`；呼叫前後以 `dataclasses.asdict` 的本機表示比較（避免 NaN equality 問題）。結果：全部明確錯誤、無結果，輸入未改變。沒有輸出點的表示。
2. 只在該探測行程的記憶體內把 `segmenting.curvature_deg_per_km` 分別替換為回傳 `None`、NaN、Infinity、字串、True；以正常來回路線呼叫 `segment_route`。**5/5** 得到 `UNCLASSIFIABLE_SEGMENT` 或 `INVALID_CURVATURE`，沒有預設類別；隨即恢復原函式。這不是修改 source 的 mutation test。
3. 對 seed 1～20，以 `walk(120 + seed * 10, seed)` 的公式生成 **20** 條新合成折線，逐一呼叫 `segment_route`、`assert_matches_spike`、`assert_leg_structure`，並核對每段 `pace.classify`：全部成立。過程封鎖 `socket.socket`、`create_connection`、`getaddrinfo`。
4. 在探測行程內確認 dataclass `repr` 含 `GeoPoint`／`end_lat` 欄位、tuple 內的 segment dict 可以修改：C-24-2、C-24-3 是實際性質，未將回傳物件或座標寫入 log。
5. 自行 AST 列出 segmenting 的 imports：`__future__`、`math`、`re`、`collections.abc`、`dataclasses`、`..contracts.schemas`、`..ingest`、`..ingest.geometry`、`..routing`；禁用 I/O call names／attributes 皆為空。與完整 suite 中 AC(8) 的較廣 AST／獨立匯入子行程測試共同核對 DD-RTE-1、DD-RTE-3。
6. 檢查極大門檻：c1=0，c2 為 8、308、309、4301 個 ASCII `9`；前兩者解析與切段分類成功，309 位者解析成功但切段拋 `OverflowError`；4301 位者解析拋 Python 的整數字串位數限制 `ValueError`。詳見 R1-24-N01。

## 4. Issue #24／SPEC-RTE §6.1 逐項 AC

以下 PASS 限於本 Ticket 指定的合成驗收行為；極大整數的額外邊界見 R1-24-N01，不概括為已證明任意大小整數皆可使用。

| AC | 自行核對的測試與實作證據 | 結論 |
| --- | --- | --- |
| (1) 切段 | `test_ac1_a_segment_ends_at_the_first_point_where_the_sum_reaches_1000_m`、尾段測試、單段測試、`test_ac1_the_cut_matches_the_spike_build_route_segment_by_segment`、exact 1000／300 測試（`tests/test_routes_segmenting.py:181`、194、203、212、234）。`segmenting.py:195` 的 `_cut` 每段重新累加 haversine，首次 ≥1000 切開，尾段 ≥300 獨立、較短併入，單段不併。逐段 Spike 對照長度與兩個終點欄位，另有 20 條探測。exact 測試僅在測試行程把 haversine 取到 1e-6 m，以隔離浮點漂移；未改產品門檻，其他 Spike 對照使用原 haversine。 | PASS |
| (2) 來回 | `test_ac2_a_round_trip_is_cut_per_leg_and_no_segment_crosses_the_turnaround`、`test_ac2_a_synthetic_target_gpx_round_trip_through_get_route`、`test_ac2_a_synthetic_route_snapshot_round_trip_through_snapshot_mode`（248、267、292）。前者明確為 1020／480／1020／480 m；GPX 實際經 `get_route` 且共用折返點；snapshot 先以 FakeEngine 建合成快照，再以 Snapshot Mode／refusing transport 經 `get_route`。逐 leg 核對連續 `seg_index`、各段終點、未改點序與最後未取位邊界等於 leg 長度；沒有跨折返點。 | PASS |
| (3) 分類 | `test_ac3_every_class_equals_pace_classify_of_the_segment_curvature`（315）、三類混合、exact c1／c2（333）、grid（347）。測試實際匯入 `pace.classify`，以原始點及未取位長度重算 curvature，核對 6 組 scheme × 3 種折線；80→C2、250→C3，並核對相鄰浮點值及 c1=c2。實作只重用 ingest，不匯入 pace。 | PASS；極大整數另見 N01 |
| (4) 解析 | `test_ac4_a_well_formed_scheme_gives_its_thresholds`（376）、pace 自產 scheme（382）、`BAD_SCHEMES`（387）及非字串測試（430）。指定的 80／250、spike0、前導零、逆序、缺欄、全形／混合 Unicode、尾端 LF／CRLF、非字串均涵蓋；regex `fullmatch` 加 `[0-9]` 不接受其他字元。錯誤沒有結果。 | PASS；runtime 整數位數限制另見 N01 |
| (5) 錯誤無部分結果 | `test_ac5_broken_input_is_an_error_with_no_partial_result`（502）33 種，含回程才有短 leg／零長度／壞點；其他非 route、`get_route` failure、缺曲率、壞 threshold 測試（358、365、511、517）。涵蓋 <2 點、零長度、非有限／越界座標、trip／不明 source、leg 數目／方向與 trip_type 不符。整個函式只有最後 `segmenting.py:258` 才回傳，無 generator／外部寫入，前面已建立的區域 records 不會回傳。另以記憶體探測確認不修改輸入、無效曲率沒有 fallback。 | PASS |
| (6) SG-6 | `test_ac6_rounding_follows_sg6`（541）、契約 2 驗證（562）、deterministic／typed（579）。正長度取一位小數，累計取位後的長度，終點六位；boundary 使用 `along[end]`（`segmenting.py:252`）而非 rounded segment sum。raw boundary 與 `cumulative_m` 同一逐點加總；最後邊界精確等於該 leg 加總。契約 2 測試用的簡化 routes／checkpoints 只作 segment schema 核對，不充當 RTE-2。 | PASS |
| (7) 例外不含座標 | `test_ac7_error_messages_do_not_contain_coordinates`（604）8 種情形核對特定座標的 repr、3～6 位小數與前綴、NaN，並核對 reason 及 cause／context。source／trip type／direction 等未驗證原始輸入不放入訊息；route_id 通過固定 pattern 後才引用。閱讀所有 raise 路徑未見座標插入。 | PASS |
| (8) imports／I/O | `test_ac8_segmenting_does_not_import_pace_experiments_or_http_and_does_no_io_or_logging`（644）、`test_ac8_importing_segmenting_loads_neither_pace_nor_a_network_module`（670）；另自行 AST 掃描與 source 閱讀。沒有 forbidden imports、open、寫檔或 logging call。 | PASS |

SG-2 保持重複點的測試在第 226 行；SG-3 沒有參數可改 IngestParams 的測試在第 220 行；匯出與四個 Spike 名稱保留在第 682 行。Scope (d) 的 leg direction／first index／段數／未取位邊界／原點列皆有回傳與核對。

## 5. E-1～E-7 與 H-2／H-4 最低核對

| Evidence | 本次結論 |
| --- | --- |
| E-1 | worklog 第 63～125 行有全套完整輸出（3888 passed；加 `-p no:cacheprovider` 只停用快取，不改測試選取）；本次用派工指定的 PATH python 執行兩個完整指令，均 3888 passed。沒有 xfail／skip markers。 |
| E-2 | worklog 第 127～148 行逐條映射 AC 與 SG ID，與實際測試 assertions 核對一致；本 record §4 補上 Reviewer 的結論。RTE-1 沒有把 RTE-2 的 S21／S41、RTE-4 的 RI-1～RI-3 整體標成已完成；S38 的切段部分受 AC(2) 覆蓋。 |
| E-3 | 新測試第 70～113 行以 0°N／0°E 為原點，公式產生直線、波浪、固定公式 walk；第 139～145 行產生合成 TrackPoint 時間。目標 GPX helper `test_routing_engine.py:1603`、1608 使用該檔第 89～96 行的合成座標；snapshot 由 FakeEngine（181、220、247）合成。錯誤 placeholder 的來源已在 worklog 第 150～154 行說明，沒有真實行程／站點的對應。 |
| E-4 | 新測試第 57～65 行 autouse 封鎖 socket；GPX 用 refusing transport，Snapshot Mode 讀 pytest 暫存的合成快照；FakeEngine 是傳輸替身。產品 segmenting 完全沒有 I/O。未呼叫真實 routing service。 |
| E-5 | 完整 HEAD diff、禁止路徑與既有測試 diff 都已核對；全 suite 保持通過。FM-6 的 contracts 四個檔案、ingest／pace／experiments 都未變；routing 與 catalog.py 未變。依 SPEC-RTE §4.10 不影響凍結時點，FG-6 ingest_version 未變；FG-8 不直接適用 routes 新檔，但以 regex 核對 `segmenting` 符合 `[a-z_]+([0-9][a-z_]*)?`。 |
| E-6 | worklog 第 174～186 行分開記錄 H-2／H-4 self-verification；本次獨立核對如下。50 個 source mutations 的逐次執行沒有可存取原始紀錄，不以其聲稱代替本次 tests，見 NV-MUT-24。 |
| E-7 | 閱讀新程式、新測試、worklog 及完整 diff：沒有把幾何啟發式說成經真實資料驗證，沒有產品真實路線表現／P90／官方警特報／導航準確度的宣稱。模組第 34～37 行明載曲率分類未以真實路線核對。合成測試數字只代表程式行為。 |

**H-2（逐項）：**

- 以 `git ls-files -z` 的輸出在記憶體內比對 Bindings release gate 的 `.env`、`*.gpx`、`*.fit`、`data/raw/*`、`data/private/*`、`data/bmw/*`；只輸出計數，**0 違反**。沒有列印、走訪、讀取或搜尋私有資料目錄與檔案。
- 新增 diff／fixture／治理紀錄中的幾何與時間可追溯到上述合成公式。沒有憑證值；沒有送往第三方的產品請求。新程式沒有檔案、HTTP、log 路徑，錯誤訊息不含座標。
- 隱私裁切與錨點代換不在本變更中，禁止路徑未變；不新增這些機制的驗收要求。回傳座標是 DD-RTE-3 與契約 2 明訂的輸出，保存仍屬呼叫者。C-24-2 不是已實際外洩的證據。
- 真實騎乘資料與真實路線上的行為沒有驗證，見 NV-REAL-24；不以合成測試冒充。

**H-4（逐項）：**

- 曲率 None、NaN、Infinity、非數字，scheme 損壞、點／leg／route 不合法、零長度／取位後為零，均明確錯誤，沒有 C1 fallback、略過壞 leg 或部分成功。既有 tests 加 §3 的額外探測涵蓋這些路徑。
- 本純計算模組不取得外部資料，沒有 timeout／過期快取的分支；不回傳 PASS、計畫狀態或 ETA。Planner 改寫規則結果、規則 5 輸出關卡不屬本 Ticket。沒有改動 routing 採用條件；上游 RouteFailure 在 segmenting 被拒絕，未轉成可用結果。
- R1-24-N01 的 extreme threshold 仍以錯誤終止，沒有 fail-open 或錯誤 ETA；因此不主張 H-4 blocking defect。

## 6. Executor concerns 的獨立判斷

| Concern | 判斷、disposition、owner／authority |
| --- | --- |
| C-24-1：route_id／GeoPoint 檢查較字面 SG 嚴 | **契約內，non-blocking。** SG-1 明訂輸入是 `get_route` 的 AdoptedRoute；SPEC-R1 的實際輸出是合法 ID 與 `GeoPoint`（`routing/source.py:75`、85、272～290；GPX 路徑亦受 AC(2) 驗證）。契約 2 的 segment 必須帶合法 ID。拒絕手工構造的不合型別物件沒有排除契約中的有效輸入，且避免未驗證文字出現在例外。Disposition：維持，不要求 DA 放寬或重作設計。 |
| C-24-2：預設 repr 含座標 | **契約內，non-blocking。** 已在記憶體內確認；`segmenting.py:81`、98 的 dataclass 沒有自行 log／例外輸出，DD-RTE-3 明允許輸出路段終點與幾何。Disposition：維持；追蹤呼叫者不得把 repr 放進 log／LLM／例外畫面，owner = RTE-2／G-PLN 的整合者與 DA。現在沒有證據顯示資料已外洩，不要求本 Ticket 加 `repr=False`。 |
| C-24-3：segments 內 dict 可變 | **契約內，non-blocking。** frozen dataclass 只保護欄位指定，不承諾 deep immutability；規格沒有禁止 tuple 內 dict。此函式未就地修改輸入。Disposition：維持；下游要修改時自行複製並驗證，owner = RTE-2 Executor；不在本 review 新增不可變資料結構需求。 |
| C-24-4：額外 curvatures／boundary_point_indices | **契約內，non-blocking。** `segmenting.py:82`～112 的附加資料是同次計算的曲率與既有點的邊界索引，沒有增加契約 2 segment 欄位（測試第 554 行精確核對七個鍵），沒有新增 I/O、方法參數或採用規則。Disposition：維持，RTE-2 使用此明確介面；無須 DA ruling。 |

以上四項都不構成要求 DA 補設計才能完成 RTE-1 的 ambiguity；owner 的下游提醒不是新的 Must 或本 cycle 的延長。

## 7. Findings

### R1-24-N01 — 極大整數門檻在解析成功後，分類仍會因 float 轉換而失敗

- **Severity：Low；non-blocking。**
- **依據：** SG-4 的分類與 `pace.classify` 一致、SG-5 的 ASCII 整數解析；不是新增精度或效能要求。
- **證據：** `src/moto_copilot/routes/segmenting.py:131` 回傳 Python int，`:147` 卻對門檻執行 `math.isfinite`；Python 對過大的 int 在此會嘗試轉 float。`pace/table.py:110`～114 直接比較，沒有這個限制。
- **自行重現：** stdin Python 探測使用正常的合成單向 route，`scheme = 'curv-tercile-0-' + '9' * 309`。`parse_category_scheme` 成功；`pace.classify(0.0, *thresholds)` 是 `C2`；`segment_route` 是 `OverflowError: int too large to convert to float`。308 位數同類輸入成功。另 4301 位數輸入在 `int(...)` 就因 Python 3.11 的 4300 位預設限制拋 ValueError，顯示 runtime 位數限制尚未明文處置。
- **影響與分類理由：** 這是極端門檻下的可用性／錯誤一致性缺口。沒有證據顯示正常 ingest／pace 生成的配速表會產生此門檻；程式停止且沒有部分輸出、沒有預設類別、沒有座標洩漏或錯誤 ETA。指定 AC 的正常／錯誤案例均通過，因此不把此低風險邊界提升為 blocking。
- **建議修正：** 對已通過解析的 Python int，不用強制 float 轉換判斷有限性；保持 finite float 與壞型別的拒絕，補上解析成功後也能分類的整數邊界案例。若選擇限制 scheme 的數值／位數或擴大超長整數支援，先 route **Design Authority** 明定範圍與拒絕語義，不自行把 Python runtime 的限制當成 SG-5 的新規則。
- **Disposition：** 記為後續 hardening 建議，不延長本 audit cycle，不宣告已修復。**Owner = Design Authority**（確認是否承接數值範圍議題）；經合法接受的修正由 Executor 執行。這項建議尚未成為新 work item。

沒有 blocking finding。沒有將 C-24-1～C-24-4 重複列成缺陷。

## 8. NOT VERIFIED 與 authority

| ID | 未驗證項目、原因 | Required authority／承接者 |
| --- | --- | --- |
| NV-BIND-24 | 此 HEAD 的 run record 尚無本次 R1 dispatch event、session／rollout 的當次核對或 record 的原樣保存 hash；不能從 worktree 內自行證明 model／effort 全程符合 mapping。未讀 worktree 外 rollout 或 credential。不能以本 record 的技術 PASS 代替正式 binding gate。 | **Dispatcher／Orchestrator**，依 Bindings §3.3，在回收本 record 時寫入本次 #24 R1 dispatch 事件與 model／effort／sandbox 全程集合、存取核對、SHA-256。若不符合，依既有 replacement policy 處理；不是對實作要求 targeted correction。 |
| NV-REAL-24 | 真實目標 GPX、私有騎乘資料、保留行程與 routing-engine 真實折線上的分類表現（SPEC-RTE NV-RTE-2）；本次未讀、未取得、未執行。只以合成資料證明程式行為。 | **acceptor**（RB-7；另有需要時的網路／正式執行授權）。不阻擋本 Ticket 合成 AC。 |
| NV-MUT-24 | Executor 聲稱 50 個 source mutations、1 個等價存活者；原始逐次 mutation 記錄不在此 worktree 可取得範圍，Reviewer 也不得改動 source 重新做突變。沒有獨立重現該數量。E-6 的必要失敗行為已由閱讀與實際 tests／記憶體探測核對。 | **Executor／dispatcher** 若要將該 mutation 數量作為可重現的額外證據，承接其原始記錄；不需要 acceptor 提供私有資料，也不據此否定已執行 tests。 |

本次沒有對 checkpoints、coverage、RI 守門、鄉鎮對應、真實 E1／E2、端到端 MVP、整個 AB 或 Spec phase acceptance 作 PASS 判定。本 Ticket audit 不兼作 SIA；後續依既定流程另外進行 SPEC-RTE 的整合審查與 phase acceptance。除允許的 pytest 快取外，交付僅本檔，未修改／stage／commit 其他檔案。

Verdict: PASS
