# Issue #27 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（docs/governance/records/outcome-contract.md，acceptor 接受 873e37a）→ SPEC-RTE v1（docs/governance/records/decisions/derivation-spec-rte.md，含 §13 CL-RTE-1～5）及 R-27-1、R-27-2 → Issue #27 |
| Subject BASE | b0978de423e6bfd17ce6bc57eb34819a545eea9f |
| Subject HEAD | f2dfa816499228047b8e957413e2ff2c028a302d（本 dedicated worktree 的 detached HEAD） |
| Implementation | 33a7d15ad26dc0f8c6a676175f9af1fa8b695188；後兩個 commit 只有 record-only delta |
| Audit kind | Ticket independent audit，R1，cycle 1；**不是 Spec Integration Audit** |
| Role | primary_reviewer（Codex，Bindings m3 O-6） |
| 日期 | 2026-11-20 |
| 結論 | 沒有 blocking 或 non-blocking implementation finding。AC(1)～(7)、R-27-1、R-27-2 在本合成資料範圍內成立；正式採用本 record 的 binding 核對仍由 dispatcher 完成，見 NV-27-BIND |

## 1. Independence 與 model evidence

| Assurance | 滿足方式及證據邊界 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread；沒有 Executor 對話或推理。自行讀取原始契約、程式、測試、diff、歷史與正式紀錄。worklog 與 run record 的結論均作為待核對主張，未作為本人的 verdict。 |
| Verifiable binding | 依 Bindings §3.3，由 dispatcher 核對本次 rollout 全部 turn_context 的 model、effort、sandbox，及本次存取與 self-written record。歷史 qualification 已見 docs/governance/binding-verification.md:39、:40 與 Bindings §8.2 #7；它不能代替本次核對。**本 HEAD 的 run record 尚無本次 R1 的 binding 欄位，故當次 binding 尚未自行驗證；NV-27-BIND。** |
| Autonomous access | 本人在指定 worktree 自主讀取檔案、git diff／log、執行兩輪完整 pytest 及額外 stdin 探測。沒有把 pack 當成 source access 的上限。沒有直接存取 worktree 外的檔案、私有資料或憑證，沒有連網、GitHub 呼叫或直接執行 experiments 腳本。 |
| Self-written record | 本 record 由本 reviewer 自己新增於指定 audit 路徑；沒有修改實作、測試、契約或其他紀錄，也沒有 stage／commit。交付前以 git status 核對只有本檔；dispatcher 仍須依 Bindings §3.3 原樣複製並核對 SHA-256，不由 Executor 改寫。 |
| 實際 model／model diversity | Executor：run record §6 事件 100（docs/governance/records/run/run-20261118-oc1-run3.md:197），agent a74830bdd49f7e76f，dispatcher 記錄全部 140 則 assistant 訊息只有（claude-opus-5-5, high）。Primary：本次為 Codex；當次精確 model ID／effort 的外部 rollout 證據待 dispatcher 轉錄。Bindings 的 qualified mapping 是 gpt-6.1-sol／high，**不將 mapping 或先前 audit 的觀測冒充本次 actual model evidence**。Alternate：本次未派。**no model diversity claim**。 |

本次派工的可見入口是 run record §5 frontier 第 15 列（:90，「實作完成，R1 進行中」）。§6 最後的事件 100 是 **Executor 實作派工與回報**，不是本次 R1 派工。指定 HEAD 尚未含本次 R1 事件，因此無現成事件號可如實引用；dispatcher 應在本次 R1 對應事件留下 binding、session、存取核對及 record hash。本 record 不捏造事件 101 或宣告當次 binding 已通過。除這項須由 dispatcher 完成的證據外，其餘 independence properties 由本次實際操作與 self-written record 支持；正式 audit gate 的採用須以四項全部成立為前提。

## 2. 範圍與契約閱讀

已讀 root CLAUDE.md、.claude/agents/gov-primary-reviewer.md、Bindings m3；治理 §2.3、§3.8、§4.1～§4.7，impl-default v2 §6～7、orch-default v2.2 §6～7；high-risk decision §5。角色 definition 的紀錄內容要求適用，末行格式依本次派工明確要求使用 Verdict: PASS／BLOCKING。

契約核對包括 OC-1 AB-1、AB-4、AB-6、AB-10、AB-13；SPEC-RTE §3、§4（含 DD-RTE-1～3、SG-5、CS-1～4、§4.9、§4.10）、§6.0 E-1～7、§6.4、§8.1 SRTE-AC2、§13；五份指定 decision records 的 CL-RTE-1～5、R-27-1、R-27-2；SPEC-B1 的分類、配速與 ETA 介面及 SPEC-R1 共用路線介面；DESIGN 的路線目錄、Profile 更新與 ETA；SPEC-001 的 RI-1～3 與相關 S42／檢查點要求。Issue body 採用派工包原文，與 SPEC-RTE §6.0、§6.4 核對；body hash 引用 pack 及 run record §4 的 2e58012ef56089fb1a3e5a61a8bead2682b9ec9b4a0e383120cca075f6f050f9，沒有向 GitHub 查證遠端狀態。

實作及測試已全文閱讀：routes/rebuild.py、tests/test_routes_rebuild.py、tests/test_integration_rte.py；並核對 routes/__init__.py 的完整 delta。依賴以唯讀方式核對 segmenting.py 的 parser／切段／分類、checkpoints.py 的複製輸入／build_catalog／RC-3／validation、coverage.py 的取樣／計數／公開介面、pace.table 的 classify／build_pace_table／compute_eta、routing.source 的 AdoptedRoute／get_route、SnapshotStore 與 test_routing_engine 的 FakeEngine／plan／GPX helper。另讀 tests/conftest.py、pyproject.toml 與 mock fixture 來源說明，及 run record §6 事件 72～100、worklog issue-27 全文。

本 audit 驗證 #27 提供的跨 Ticket 合成鏈及 SRTE-AC2 證據，不替代四票結案後的 SPEC-RTE SIA、DA phase acceptance、G-PLN 接線或整個 OC-1 的驗收。

## 3. 實際指令與結果

所有指令 cwd 均為本 worktree。pytest 使用 PATH 上的 python；Get-Command python 顯示解析到本 worktree 的環境。未另指定環境執行檔、未覆寫 PYTEST_DEBUG_TEMPROOT。

| 檢查／指令 | 結果 |
| --- | --- |
| git status --short；git rev-parse HEAD；git rev-parse b0978de | 開始時乾淨；HEAD、BASE 分別等於本 record 檔首完整 SHA。檢查後、寫 record 前仍乾淨。 |
| git log --oneline b0978de..f2dfa81；git log --format='%h %s' --name-only b0978de..f2dfa81 | 33a7d15 是唯一實作 commit；0831acb 只新增 issue-27 worklog；f2dfa81 只改 run record。 |
| git diff b0978de..f2dfa81（以 subprocess 讀取完整 bytes），git diff --stat／--name-status b0978de..f2dfa81 | 完整 diff 126514 bytes，SHA-256 349a3d51a0ce8146b9e4e59b117c1d2e2a021809b8d76fe5cef9c21372383020。6 files，1774 insertions、1 deletion。程式及測試逐檔閱讀；run record delta 是 frontier 狀態與事件 100。 |
| git diff b0978de..f2dfa81 -- src/moto_copilot/routes/__init__.py | 只增加 4 個公開名稱的 import 與 __all__（+5）；既有 Spike 匯出保留。 |
| git diff --name-only b0978de..f2dfa81 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py src/moto_copilot/routes/segmenting.py src/moto_copilot/routes/checkpoints.py src/moto_copilot/routes/coverage.py experiments DESIGN.md README.md docs/spec docs/ui prototype | 無輸出。禁止路徑與 FM-6 範圍未變；沒有收編／修改 Spike。 |
| git diff --check b0978de..f2dfa81 | exit 0，無輸出。 |
| python -m pytest -q | exit 0；4790 passed in 230.05s (0:03:50)。 |
| python -m pytest -q -rxX | exit 0；4790 passed in 218.71s (0:03:38)；沒有 xfail／xpass／skip 結果。 |
| rg -n 'xfail\|skip\|skipif\|importorskip' tests；再以精確 pytest／unittest 標記式搜尋及 stdin AST 掃描 tests 下全部 .py | 寬搜尋只有 skipped 等敘述／函式名；精確標記搜尋無命中（rg exit 1＝沒有匹配）。AST 的 skip／skipif／xfail／importorskip attribute／import 清單為 []。 |
| stdin python -B -：git ls-tree -r --name-only b0978de -- tests 與變更名單交集 | 空集合；既有測試無變更。變更逐項限於 4 個實作／新測試檔與 docs/governance/records/。 |
| stdin python -B -：git ls-files -z 的結果只在記憶體內比對，僅輸出數量 | release-gate 私有路徑／副檔名匹配 0；全部 data 前綴匹配 0；key 副檔名匹配 0。沒有列出或開啟任何受禁路徑。 |
| stdin python -B -：四個程式／新測試檔的工作目錄及 git show HEAD:<path> SHA-256、CRLF 正規化比較 | git object hash 全部與 worklog §5 相同；checkout 是 CRLF，換為 LF 後逐 byte 等於 committed object。無邏輯內容差異，不把換行轉換誤判為 subject 改變。 |
| rg -n -i 'p90\|percentile\|google\|validated\|verified\|guarantee\|same road\|ridden the' src/moto_copilot/routes/rebuild.py tests/test_routes_rebuild.py tests/test_integration_rte.py；人工讀 worklog E-7／CL-RTE-2 相關文字 | 三個新檔沒有命中；worklog 的相關字詞用於限制與否定，不宣稱真實路線表現。 |
| 額外 stdin python -B - 探測 P1～P5（§8） | exit 0；64 次表頭失敗、16 次 builder 失敗的結果正確且原目錄不變；same route_id 幾何抽點案例可產生有效新目錄；合成點距與 GPX 的事前計數核對通過。 |

定位時曾猜測 routing/service.py，rg 報不存在，隨後以 rg --files src/moto_copilot/routing 找到並閱讀 source.py。最初一般 Get-Content 的顯示編碼不正確，後續以 UTF8 重讀。額外探測初版在 P1～P3 通過後，因過早替換 socket.socket，使後續標準函式庫 ssl 匯入失敗（TypeError，exit 1）；這是探測初始化錯誤，沒有網路呼叫。調整為先匯入 helper，再封鎖 socket，P4～P5 及 §8 的完整版本均 exit 0；不將初版 exit 1 算成產品 failure 或成功測試。

## 4. Findings 與逐項 acceptance

**Blocking findings：無。Non-blocking implementation findings：無。Required fix：無。** 未決的外部 binding 證據及真實資料範圍列於 §7，不以它們偽造 implementation finding 或 gate PASS。

下表 R＝tests/test_routes_rebuild.py，I＝tests/test_integration_rte.py；行號為本 subject 的檔案行號。列出的測試均在兩輪全套中通過。

| 契約 | 證據與獨立判斷 |
| --- | --- |
| AC(1)，RI-1／CS-1 | rebuild.py:240、:250 以純字串比較。R:201、:215 核對不同字元及專用 CategorySchemeMismatchError，R:221 確認 RI-1／RI-3 彼此無繼承關係。合格且不同的 scheme 得 RI-1，不是 RI-3。PASS。 |
| AC(2)，RI-2／CS-2 | rebuild.py:277、:293 使用 pace scheme 呼叫實際 build_catalog。R:245 的 test_ac2_ri2_the_rebuilt_catalog_uses_the_pace_tables_scheme_and_keeps_everything_else 核對參數、全部非 category 路段欄位、checkpoint、route 其餘欄位與舊目錄深複本；類別由 C1/C2/C3/C1/C1/C1 變成 C1/C1/C2/C1/C1/C1，逐段與 pace.classify 核對。R:274 依 RC-3、builder="rte-1" 重算版本，且新舊版本不同；R:282 及 I:272 的 compute_eta 成功，validate_route_catalog、validate_eta_output 均為 []。R:291 另有 one-way target_gpx。PASS，CL-RTE-5 相容。 |
| AC(3)，RI-3／CS-3 | rebuild.py:196、:210、:224、:283～:297；R:313、:337、:347、:367、:386、:396、:445 分別涵蓋缺幾何、不同 route_id、非 SG-5（11 例）、缺鍵／非 mapping、R01 trip demo、不可重建來源、7 類實際建置錯誤與建置前後 route_id 改變。實際 CatalogError／SegmentingError 與任意 builder Exception 均轉 RI-3；不回傳舊目錄或部分目錄，深複本未改。P1／P2 再涵蓋 KeyError、多重繼承模組型別、ExceptionGroup、TimeoutError。PASS。 |
| AC(4) | rebuild.py:280～:281 在合格且相同 scheme 回傳同一 catalog；R:453 的 test_ac4_the_same_scheme_returns_the_existing_catalog_and_does_not_rebuild 核對 is、builder 未呼叫、輸入 route／stations 可為 None、原紀錄未改。PASS。 |
| AC(5)，SRTE-AC2 證據 | I:296～:357 經 FakeEngine 寫入 pytest tmp_path 的 SnapshotStore，再由 Snapshot Mode 的 get_route 取得來回路線；I:367～:401 經合成 GPX bytes 的 get_route 取得單向／來回。實際 build_catalog → segment_route（RTE-1）→ checkpoints（RTE-2）→ compute_ridden_share（RTE-3）→ RI-1 → rebuild_catalog（RTE-4）→ compute_eta，沒有手寫中間 catalog／coverage／ETA。站在兩方向分別投影；國道服務區站與 200 m 外站未納入；waypoint 與 turnaround 的兩筆 break、各列累積 break_time_s、新類別配速及全部 validator 結果皆被核對。PASS，只是本 Ticket 的 SRTE-AC2 證據，不是 SIA closure。 |
| AC(6) | I:66 的 autouse sealed 拒絕 socket／DNS、拒絕 tmp_path 外寫入的 open／io.open；I:420 自測封鎖。Snapshot 路徑 I:357 只剩預期 JSON，target_gpx I:401 無檔；FakeEngine 沒有 transport I/O，Snapshot Mode 使用 refusing_transport，GPX store 是 Untouchable。R:56 同樣拒絕 socket。程式閱讀與兩輪執行相符。PASS；pytest 本身的 ignored caches 是本派工允許的例外。 |
| AC(7)，DD-RTE-1～3 | R:734 的 AST 測試核對 forbidden imports／calls／屬性；本人另全文讀 rebuild.py，只有標準庫 Mapping／Sequence、routing.AdoptedRoute、同套件 checkpoints 與 segmenting parser 的 import。無 pace／experiments／HTTP import，無 open、寫檔、logging 或對外請求。PASS。 |

**R-27-1、CL-RTE-1／3／4。** rebuild.py:124 的 reader 包裝不按呼叫者 Exception 型別判斷來源；所有表頭／目錄協定讀取在包裝內，只有純 str／內建標記離開 reader；rebuild.py:107、:240、:259 的公開包裝移除 cause／context，包含呼叫端本來就在 except 中的情境。R:172～:196 核對確切模組型別、固定 reason、不含合成 secret 的 str／repr／args／formatted traceback、兩個 chain 欄位為 None；R:576、:609、:617、:657、:668、:680 涵蓋 in／[]／bool／__class__／字串子類別、目錄、幾何、站的讀取及 caller-raised module-type exceptions。R:691 證明 KeyboardInterrupt 不被攔截。P1、P2 補核對 contains=True 後 getitem 的 KeyError 與模組多重繼承型別，及帶 notes／chain 的 builder 失敗。缺鍵（含 Mapping 內部把 KeyError 變 False）仍是 RI-3；讀不到表頭或目錄絕不成為相同、RI-1 或重建的依據。判準是這些後置條件及 RI-1／RI-3／回傳目錄的區分，沒有另創 reason-code 分類要求。PASS。

**R-27-2、CL-RTE-2。** I:103～:115 的軌跡由公式產生，P4 實算相鄰點最大 haversine 距離：T901 11.801316 m，T902／T903 39.999998 m，未列出的 T999 25 m，均 ≤50 m。I:174、:188、:197 以獨立 haversine 及每 ≤10 m 的位置、45 m／60 m margin 核對 D／Z／L；N 用 leg 長度事先求得並避開 100 m 整倍數。I:336～:346 在呼叫 coverage 前由 D／L／Z 決定 (n,N)=(32,63)，結果依 RS-6 為 50；T999 若參與會改變回程計數，實際未使用。I:384～:393 在 100 的斷言前逐 leg 核對 D、L，P5 另實跑兩條 GPX，分別 (32,32,100)、(64,64,100)。沒有一般性的 route reverse／same-road assertion，沒有對真實軌跡密度或表現作宣稱。PASS。

**CS-4 與排除。** R:227 的測試實證 compute_eta 自己會接受舊 scheme，守門才拒絕；I:406 證明缺幾何時沒有結果可交 ETA。G-PLN 每次 ETA 前的接線尚非 #27 範圍；沒有把此測試當成產品端到端保護已完成。trip demo 重建、G-E2 檔案格式／凍結、FM-6 與全部禁止修改路徑保持排除。

## 5. E-1～E-7 與 high-risk minimum checks

| Evidence | 判斷 |
| --- | --- |
| E-1 | worklog:71～:146 有完整 4790 passed 輸出；本人在同一 implementation content 重跑兩次均全數通過；無 skip／xfail marker。 |
| E-2 | worklog:148 起逐項列 AC／CS／RI 與測試；本人依 §4 的實際程式及測試核對，未只接受表格 PASS。 |
| E-3 | worklog:187 起的產生方式與兩個新測試檔相符：0°N／0°E 附近的公尺公式、sine 曲線、捏造站與 trip IDs、手寫合成衍生路段值；mock R01 由 tests/conftest.py 的明示 mock dataset 而來。diff 無真實騎乘或站資料來源。 |
| E-4 | worklog:196 的無網路方式與實際 FakeEngine／Snapshot Mode／GPX bytes／socket seal 相符。本人沒有連網。 |
| E-5 | worklog:200 附 BASE..33a7d15 的實作 stat；本人再核對 BASE..最終 HEAD，後續只有 record-only delta；既有測試交集為空、禁止路徑無變更。兩輪全套涵蓋 integration_b1、integration_r1、e1_run、routes_pace_eta 及已結案 RTE 模組測試。FM-6 指紋範圍未受影響。 |
| E-6 | worklog:215 的 H-4／H-2 self-verification 與突變表有記錄，且明分 self-verification／audit。本人依下表做獨立檢查。沒有修改源碼或重演其外部 scratchpad 突變，亦不宣稱已重現那 18 個突變；本 verdict 依本人的 source、tests、diff 與 P1～P5。 |
| E-7 | 新程式、例外說明、新測試與 worklog 的相關文字符合限制：數值只說明合成案例行為；不稱門檻／投影為真實驗證，不稱 ETA 為 P90，不宣稱優於導航，不把 ridden_share_pct 解釋成實際騎過同一條道路。 |

| 高風險類別（decision-20261117-high-risk-categories.md §5） | 最低核對結論 |
| --- | --- |
| H-4 | 缺漏、非 SG-5、無法讀取、幾何不符、不可重建來源、建置失敗等本模組失敗分支均有明確 RI-3 或 RI-1 測試，沒有成功預設值、舊目錄 fallback 或部分目錄；P2 含 TimeoutError。混用舊類別／新配速在提供的守門介面被拒絕，成功重建再算 ETA。Plan status、Planner 改寫、規則 5、外部 routing 採用策略非本變更範圍，沒有冒稱完成；G-PLN 接線繼續由 TI-RTE-PLN-1 承接。 |
| H-2 | 追蹤名單的 release-gate 匹配數為 0；diff／fixtures／worklog／本 record 的座標、軌跡與時間可追溯合成公式及捏造值；沒有私人檔案或第三方 payload。重建函式不讀寫檔／請求／log，caller exceptions 的輸出及 chain 已測。隱私裁切、出發錨點代換沒有在此變更，不以本次 audit 聲稱這些機制完成。沒有觀察到真實私有資料外洩；真實表現仍 NOT VERIFIED。 |

## 6. Executor concerns C-27-1～C-27-7 的 disposition

來源：worklog:259～:269；run record §6 事件 100。以下是本 reviewer 的判斷，不沿用 Executor 的「都不阻擋」作結論。

| Concern | 判斷、disposition 與 owner |
| --- | --- |
| C-27-1 | **契約內，無需新增 DA ruling。** CL-RTE-3 §3(3) 已明定 RTE-4 缺鍵／非 SG-5 是 RI-3；CL-RTE-4 §3(4) 要求 unreadable input fail closed。檢查函式雖不執行 rebuild，仍可用 RI-3 表示無法提供合格目錄；另造第三型別不是已接受要求。Reviewer 在本 R1 處置。 |
| C-27-2 | **契約內，無需新增 DA ruling。** §13 明定與先前文字衝突時 clarification 優先；不合 SG-5 的 pace header 依 CL-RTE-3 為 RI-3，即使兩邊都寫 curv-mock。R:367 的 mock 對照覆蓋此情境；不要求讓它繞過檢查。Reviewer 處置。 |
| C-27-3 | **現有實作符合 CS-3 明寫的 route_id 檢查；不把它提升為完整幾何等價驗證。** P3 確認同 ID 但手工改過點列仍可建新目錄；它不證明原幾何仍相同。AC(2) 的不變證據針對同一路線與相同其他建置輸入，三條實際 get_route 整合均成立。若 G-PLN 要新增對快照／折線內容的核對或保存規則，需 DA 在 G-PLN 設計；不在本 R1 自行新增 requirement，也不要求 #27 correction。Owner：DA／G-PLN（TI-RTE-PLN-1）。 |
| C-27-4 | **明確排除。** CS-4、§6.4 排除及 TI-RTE-PLN-1 已分配主程式每次 ETA 前接線；compute_eta 自己不比較符合 SPEC-B1 CL-B1-5。Owner：DA／G-PLN；沿用 tracked item，不阻擋 #27。 |
| C-27-5 | **已知介面限制，無本票新增契約違反。** RTE-2 的紀錄是 dict，本票沒有寫入；CS-2／AC(4) 又要求相同時原物件回傳，沒有新增全域 immutable／guard 後防修改的契約。整合者須管理後續修改；若改介面由 DA／G-PLN 決定。Owner：DA／G-PLN；不要求本票改動。 |
| C-27-6 | **可接受的測試維護取捨，不列 finding。** 兩檔保留各自合成幾何與 pace rows，使 integration 不依賴 rebuild unit-test helper；重複不破壞 AC，沒有必要修改既有測試或引入新 fixture framework。Owner：後續測試維護者；本次無 required fix。 |
| C-27-7 | **維持 NOT VERIFIED。** NV-RTE-2 的真實路線類別、coverage 與個人配速表現不能由合成測試推出。Owner／required authority：acceptor（RB-7，真實請求另需明確指示）；不阻擋合成範圍 Ticket。 |

本次沒有發現影響 #27 完成的未決 design ambiguity；不需為 reason-code 分類、同字串的非 SG-5 表頭或測試重複再 route DA。G-PLN／G-E2／G-SRC 後續設計與既有 tracked items 不因本 R1 成為已接受的新工作。

## 7. NOT VERIFIED 與剩餘 authority

| ID | 未驗證事項與原因 | Required authority／後續 |
| --- | --- | --- |
| NV-27-BIND | 本次 R1 的 exact actual model／effort／sandbox、rollout 全程存取、fresh dispatch 證據及原樣複製 hash；它們由 dispatcher 核對，受禁的外部 rollout 未讀。指定 HEAD 只有 frontier 的 R1 進行中，沒有本次派工事件 binding。 | dispatcher／Orchestrator 依 Bindings §3.3，在本次 R1 事件記錄並驗證；不符時不能把此產出當合格 formal audit，依 R-PR 處理。若變更 mapping，authority＝acceptor。這是採用 record 的前提，非 implementation finding。 |
| NV-RTE-2／C-27-7 | 真實路線、真實騎乘軌跡、真實點距與效能／準確度；本次僅用合成資料，不得取得私有資料或發出真實請求。 | acceptor，RB-7 及真實請求授權；不以本次 PASS 宣稱任何真實表現。 |
| NV-27-MUT | Executor 外部 scratchpad 的原始 mutation script／逐次 log 未取閱；本次禁止修改受審程式，不重演其歷史 mutation run。 | 若需額外核對，由 Executor 提供範圍內可供閱讀的原始 evidence，dispatcher 核對歷史執行。E-6 的記錄義務已核對，本 R1 的獨立測試及探測不依靠該 mutation 計數。 |

後續 SPEC-RTE SIA 與 DA phase acceptance 尚非本 audit，未執行，不能由此 record 標 PASS；authority 依既有 run 的 Orchestrator 派工及 DA 職責。G-PLN 接線、G-E2 凍結、真實資料驗證亦未在此完成。

## 8. 額外 stdin 探測 P1～P5（可重現）

以下程式以 PowerShell here-string 管線交給 python -B - 執行，未存成腳本。只使用 worktree 內合成 helper；替換 builder 僅發生在該次 Python process 的記憶體，finally 還原，沒有修改 source。assert_clean／raises_in_both 的逐欄位內容已另行閱讀，見 R:172～:196。

~~~python
import sys, socket, dataclasses
sys.stdout.reconfigure(encoding='utf-8')
sys.path[:0] = ['src', 'tests']
import test_routes_rebuild as t
import test_integration_rte as i
from moto_copilot.routes import rebuild as r

def refuse(*a, **k): raise AssertionError('network forbidden')
socket.socket = socket.create_connection = socket.getaddrinfo = refuse
class RI1Key(r.CategorySchemeMismatchError, KeyError): pass
class RI3Key(r.CatalogRebuildError, KeyError): pass
factories = [lambda: KeyError(t.SECRET), lambda: ValueError(t.SECRET),
             lambda: r.CategorySchemeMismatchError('caller', t.SECRET),
             lambda: r.CatalogRebuildError('caller', t.SECRET),
             lambda: RI1Key('caller', t.SECRET), lambda: RI3Key('caller', t.SECRET),
             lambda: ExceptionGroup(t.SECRET, [ValueError(t.SECRET)]), lambda: TimeoutError(t.SECRET)]
class Header(dict):
    def __init__(self, phase, factory):
        super().__init__(t.PACE_HEADER); self.phase = phase; self.factory = factory
    def __contains__(self, key):
        if self.phase == 'contains': raise self.factory()
        return True
    def __getitem__(self, key): raise self.factory()
cat = t.old_catalog(); before = t.records(cat); calls = []; real = r.build_catalog
try:
    def spy(*a, **k): calls.append(1); return real(*a, **k)
    r.build_catalog = spy
    for factory in factories:
        for phase in ['contains', 'getitem']:
            header = Header(phase, factory)
            for call in [lambda: r.check_category_scheme(cat, header),
                         lambda: r.rebuild_catalog(cat, header, t.ROUTE, **t.INPUTS)]:
                t.raises_in_both(r.CatalogRebuildError, call)
    assert calls == [] and t.records(cat) == before
    print('P1 PASS: 64 header calls; no build; original unchanged')
    for factory in factories:
        def fail(*a, **k):
            error = factory(); error.add_note(t.SECRET)
            try: raise LookupError(t.SECRET)
            except LookupError as cause: raise error from cause
        r.build_catalog = fail
        t.raises_in_both(r.CatalogRebuildError, lambda: r.rebuild_catalog(cat, t.PACE_HEADER, t.ROUTE, **t.INPUTS))
    assert t.records(cat) == before
    print('P2 PASS: 16 build failures with notes and chain; original unchanged')
finally:
    r.build_catalog = real
other = dataclasses.replace(t.ROUTE, legs=(dataclasses.replace(t.ROUTE.legs[0], points=t.ROUTE.legs[0].points[::2]), t.ROUTE.legs[1]))
fresh = r.rebuild_catalog(cat, t.PACE_HEADER, other, **t.INPUTS)
assert fresh.route['route_id'] == cat.route['route_id'] and t.records(cat) == before
assert t.validate_route_catalog([fresh.route], list(fresh.route_segments), list(fresh.checkpoints)) == []
print('P3 PASS: same route_id with differently sampled synthetic geometry builds valid catalog')
for trip_id, track in i.TRACKS.items():
    spacing = max(i.haversine_m(a.lat, a.lon, b.lat, b.lon) for a, b in zip(track, track[1:]))
    assert spacing <= 50
    print('P4', trip_id, round(spacing, 6), 'm PASS')
for kind, points in [('one_way', i.OUT), ('round_trip', i.OUT + i.GPX_BACK)]:
    route = i.get_route(i.TargetGpxRequest(kind, data=i.eng.gpx(points)), store=i.Untouchable(), client=i.ValhallaClient(i.eng.refusing_transport))
    listed = [i.TRACKS[x] for x in ['T901', 'T902', 'T903']]
    counts = [i.samples_of(leg.points) for leg in route.legs]
    assert all(i.condition_d(leg.points, listed) and i.condition_l(leg.points) for leg in route.legs)
    value = i.compute_ridden_share(route, ['T901', 'T902', 'T903'], i.TRACKS)
    assert (value.n_counted, value.n_samples, value.ridden_share_pct) == (sum(counts), sum(counts), 100)
    print('P5', kind, counts, (value.n_counted, value.n_samples, value.ridden_share_pct), 'PASS')
~~~

實際輸出（exit 0）：

~~~text
P1 PASS: 64 header calls; no build; original unchanged
P2 PASS: 16 build failures with notes and chain; original unchanged
P3 PASS: same route_id with differently sampled synthetic geometry builds valid catalog
P4 T901 11.801316 m PASS
P4 T902 39.999998 m PASS
P4 T903 39.999998 m PASS
P4 T999 25.0 m PASS
P5 one_way [32] (32, 32, 100) PASS
P5 round_trip [32, 32] (64, 64, 100) PASS
~~~

Verdict: PASS
