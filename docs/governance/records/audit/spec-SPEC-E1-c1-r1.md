# SPEC-E1 — cycle 1 R1 Spec Integration Audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1，`docs/governance/records/outcome-contract.md`；acceptor 接受的 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` |
| Subject | 專用 worktree，detached HEAD；BASE `a3ba3724245c54823da53b9900a18d50a708c37c` → HEAD `f05c1a9d27ae7434a2a4a15b29720df8442ba96a` |
| Audit kind | **Spec Integration Audit of SPEC-E1, R1, cycle 1（not a Ticket audit）**；治理 §4.7 的獨立 audit instance |
| Role | `primary_reviewer`，Codex |
| 契約版本 | SPEC-E1 v1，含 §1–§9、§13 CL-E1-1～CL-E1-24、派工列出的 DA decisions／FA rulings、Issues #17～#23 的派工全文 |
| Governance | Minimal Operational Governance v2.2；Bindings m3（O-6）；impl-default v2；orch-default v2.2；`.claude/agents/gov-primary-reviewer.md` |
| 執行限制 | 只在本 worktree 自行取證；只建立本 record。沒有實作、修改測試、stage、commit、GitHub／網路呼叫、真實資料或正式 E1 Lite 執行 |

## 1. Assurance：independence 與 actual model 分開陳述

| Property | 滿足方式與可核對證據 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，只取得 bounded pack，沒有繼承 Executor 或既有 Reviewer 的對話。既有 audit、worklog 與 run record 的結論均當作待核對主張；以下判定由本 Reviewer 自行讀 source、歷史、測試與合成探測形成。 |
| Verifiable binding | 機制依 Bindings §3.3：dispatcher 核對本次完整 rollout 的全部 `turn_context`、fresh 身分、存取範圍及 record hash。**固定 subject 尚無本次 dispatch／回收的 binding event**：run record §5 frontier 第 10 列（`:76`）是「READY（SIA 進行中）」；§6 最後一個事件是 **68**（`:150`，七張 Ticket completion，SIA ready），並非本次 binding。引用 run record §1（`:30`）的 fresh SIA 派工機制及事件 68 作入口；**不虛構事件 69 或以先前 Ticket 的 binding 代替本次證據**。本次 return 後由 dispatcher 在同一 run record §6 補登實際 dispatch event 並完成核對，見 NV-SIA-1。 |
| Autonomous access | 在本 worktree 自主讀取 CLAUDE、Bindings、治理、完整契約、相關 source／tests／records；自行取得 git diff／log、重跑指定 checks 與記憶體合成 probes。未被 Executor 摘要限制，未取得 worktree 外資料。 |
| Self-written record | 本 Reviewer 直接建立此檔。回收前後由 dispatcher 依 Bindings §3.3 確認唯一新增檔案、原樣複製及 SHA-256；Executor 不代寫、改寫或篩選。本 record 的內容判定與 dispatcher 的 runtime 核對保持可區別。 |

**Actual model evidence。** Executor 的實際模型由 run record §6 的事件 4、9、20、30、40、46、61 及相關 correction events 記為 `claude-opus-5-5`／`high`；事件 61 所述 `<synthetic>` 網路錯誤訊息不是模型輸出證據。本次 Reviewer 是 Codex；run record `:30` 宣告的 preferred mapping 是 `gpt-6.1-sol`／`high`，但本次實際 exact model／effort／sandbox 的完整觀測須由 dispatcher 回收後記錄，Reviewer 未自行核對 worktree 外 rollout。**no model diversity claim**。沒有用 definition frontmatter、名義 mapping 或自稱證明 runtime binding。

本 record 的 PASS 是下述受審內容沒有 blocking finding 的判定；**NV-SIA-1 的既有 harness gate 未完成前，不得採用為 qualified formal audit closure**。這不是新增 acceptor checkpoint，也不是 implementation finding。

## 2. Scope 與契約來源

本次明確涵蓋治理 §4.7 的五個範圍（第 5 節逐項判定），以及 AP-1～13、RE-1～9、FM-1～8、IS-1～7、DD-E1-1～6、§6.0 E-1～7、七張 Ticket、§7 分配、SE1-AC1～6、§8.2 排除、§9 acceptor 事項及全部 24 項 clarifications。

主要原始材料：

- OC-1 §2–§6；SPEC-E1 與派工列出的全部 DA／FA records，特別是 `decision-20261119-issue18-qda1-escalated.md` §3.6、`decision-20261119-issue20-qda.md` §1.5、`decision-20261119-issue20-qda2-escalated.md` §7、`decision-20261119-issue21-qda.md`、`decision-20261119-issue22-qda.md` §5.3、`decision-20261119-issue22-qda3.md`、`decision-20261119-issue23-qda.md` §6。
- `DESIGN.md` §5、§6.1、§6.2；SPEC-E1 引用的契約與既有 `ingest`／`pace`／`routing` source。`experiments/cr01_checks/designate_holdout.py` **只讀 source**，沒有執行。
- first-run derivation §4 AB allocation、§6 gaps；SPEC-B1、SPEC-UI0、SPEC-R1 的 allocation 與介面。這不是 OC-1 最後一份未結 Spec，不執行／宣稱 whole-boundary closure。
- run record §6、§8.1，七份 worklog 的 evidence、correction、closure／tracked items，Ticket audit records 及其有效後續 disposition。沒有將單票 PASS 當作整合 PASS。
- BASE..HEAD 的 source／test 差異及當前檔案；14 個新增檔案＝1 份計畫、6 個程式模組、7 個測試檔。其餘 commits 只在 `docs/governance/records/**`。

## 3. 親自執行的 commands 與結果

所有 Python 命令使用 PATH 的 `python`，沒有以顯式 `.venv` interpreter 命令替代。`sys.executable` 位於本 worktree；`PYTEST_DEBUG_TEMPROOT` 原值位於本 worktree 的 `.venv/tmp`，未覆寫。

| Command／check | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse a3ba372`、`git status --short` | HEAD／BASE 等於檔首；開始時工作目錄乾淨。 |
| `git log --oneline a3ba372..HEAD`；`git diff --stat a3ba372..HEAD -- src tests experiments`；`git diff --name-status a3ba372..f05c1a9 -- src tests experiments` | implementation/correction history 與派工的 commit 清單一致；14 個檔案均為新增，未修改既有 B1／R1 實作及既有測試檔。 |
| 以 Python `subprocess` 取得 `git diff a3ba372..f05c1a9` 及 `git diff a3ba372..f05c1a9 -- src tests experiments`，核對 changed paths；另自行分段讀 source、測試及 records | 全部 diff 23,956 行；source/test scoped diff 13,448 行。沒有超出 governance records 與上述 14 檔的變更。這些行數只是範圍識別，不作 correctness 證據。 |
| 對七個 final Ticket subjects 執行 `git merge-base --is-ancestor <subject> f05c1a9` 及 `git diff --name-only <subject>..f05c1a9 -- <該票兩個產物>` | 全部祖先檢查 exit 0；七組 diff 均為空。各 subject 見第 4 節。 |
| `python -m pytest -q` | 完整取得的重跑：**exit 0，3743 passed in 174.50s (0:02:54)**。更早一次同命令只保留了起始進度，未取回其完整結尾，故不引用其 completion／耗時；上述重跑提供完整 evidence。 |
| `python -m pytest -q -rxX` | **exit 0，3743 passed in 199.08s (0:03:19)**；沒有 skipped／xfail／xpass 統計。包含 B1／R1 integration tests 及 E1 真實程式的合成整合。 |
| `rg -n 'xfail\|pytest\.mark\.skip\|skipif\|pytest\.skip\|unittest\.skip\|importorskip' tests`（以各 alternative 搜尋） | 獨立搜尋 exit 1、無命中。另以 Python AST 掃描 `tests/**/*.py` 的相應 attributes／imports：24 個 Python 檔，標記使用數 **0**。 |
| PowerShell `$env:PYTHONPATH='src'; python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | **exit 0**；`data contracts v0.3`；`derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK`。 |
| `git ls-files -- data '*.gpx' '.env' '**/.env'`；另對 `git ls-files` 的回傳名稱在記憶體中核對 data-prefix、`.gpx`、`.env`、`.key` | 無命中，禁止 tracked path 數 **0**。只核對 git metadata，沒有讀取／列出私有目錄內容。 |
| Python `Path('experiments/freeze').exists()` | **False**；沒有建立該目錄。 |
| Python AST／指定路徑 `rg`：imports、GPX reader、writer、parser、network、用語、測試案例 | E1-2 僅 contracts／stdlib；E1-3 無 GPX reader；E1-6 沒有直接匯入 builder／pace／metrics；E1-7 不匯入 holdout_eval 或 cr01_checks；metrics／geometry 無 I/O／network。13 個新增 `.py` 均可 AST parse。 |
| Python：計畫 rule-T hash、計畫加入的 `git log --diff-filter=A --format=... -- experiments/e1_lite/ANALYSIS_PLAN.md` | hash 為 `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`，等於 CL-E1-1。加入 commit `17809df`，author date `2026-11-18T20:21:14+08:00`，與計畫寫定日期一致。 |
| Python：合成 FM-7 item 去掉 route_id 後交 `FrozenEntry.from_mapping` | `is_well_formed() == True`；`request_key`、`snapshot_id`、`sha256` 三欄逐值相同。沒有執行 E2／Demo 使用端。 |

額外搜尋中兩個推測的 HTTP transport 測試檔名不存在；沒有執行它們，也不記為測試通過。實際 routing source 與現存 E1 transport 測試依明確路徑核對。

### 獨立 probes（全部 SYNTHETIC — not an E1 Lite result）

以 `@' ... '@ | python -` 在記憶體載入受審 E1 模組及明示合成的 metrics helpers；計算期間封鎖 `Path.open`、`socket.socket`／`create_connection`。未寫出 probe、fixture 或實驗檔案，未執行其他 experiments 腳本。

| Probe | 輸入／assertions 與觀測 |
| --- | --- |
| P1：M1／LOO 一致性 | seeds 1、7、20、42，各 10 趟 × 40 段；`min_segments` 1、10、30。**120 folds** 的 scheme、每類 speed／stop_ratio、counted 均等於直接產品建表／loo_folds；計入折的 riding residual 最大差 **0.0**（要求 ≤1e-9）。 |
| P2：R1 P6／default 反例 | 重建 issue-20 R1 §3 P6 的 16 趟、min_segments=30 合法合成列：前五趟每趟 30 個 ok 段，其餘十一趟只有 suspect。契約 1 無違反；表頭 `(0.2, default)`，5 趟 compared、0 趟 within、`by_construction=False`。沒有把 default 稱為殘差導出，沒有因超過兩趟不成立而拒絕。R1 P4 的較小 default 反例亦依同一分支判讀；兩者不是成效證據。 |
| P3：loo_rule 來源 | 另一份 10 趟 × 40 段合成研究表：表頭 `(0.1, loo_rule)`，等於由 E1-4 的 riding residuals 呼叫 `pace.margin_from_residuals` 的結果。此數值僅供 source consistency assertion。 |
| P4：holdout list hash | `['T003','T001']` 的值等於 SHA-256(`b'T001,T003'`)。原始 designate_holdout.py `:41–44` 先排序再以逗號相接；算法一致，沒有試圖重建真實清單或 hash preimage。 |
| P5：兩個地標 loader 同一判準 | 同一組 **29 cases × 2 loaders**：正常、錯外形／空清單、缺四欄、空字串／錯型別、重複名稱、布林／字串／null 座標、超出範圍、duplicate JSON key、1e999、BOM／非 UTF-8、未配對代理碼位、兩個座標端點、成對 surrogate escape。接受／拒絕完全一致。此 probe 以記憶體 bytes 替代讀取並隔離 hash 層，僅證明 content 判準；實際 hash 與開檔前順序由 full-suite 整合／fault tests 另證。 |
| P6：CL-E1-24 逐欄完全比對 | 以 1,200 個合成 TrackPoint 經預設 IngestParams／build_rows／to_public 得 10 列：原列通過，第一列 **13 欄**各自改變（含極小數值差）及反轉列順序全部拒絕。起初較短的直線 probe 在兩端各裁 2 km 與最小段長規則後沒有列，assertion 因此失敗；僅延長合成輸入後重跑成功，未修改受審 source／tests，不把該初始失敗當實作 finding。 |

沒有以這些 probes 或 Executor 歷史 mutation 數量取代完整測試；未宣稱重新執行外部 scratchpad 的 mutations。

## 4. SE1-AC1：七張 Ticket 的有效 closure 與 final subject

run record §8.1 的 P1～P9 逐票有 records。自行核對依賴順序、契約／DA 決定、有效 audit disposition、worklog 更新及上述 owned-files delta；不是只接受「結案」二字。

| Ticket | 最後有效內容審查與 subject | Closure／後續 |
| --- | --- | --- |
| #17 / E1-1 | `issue-17-c1-r1.md` PASS，`b6a66a9` | CL-E1-1～3 不要求重改計畫；run events 6、8，worklog §10。 |
| #18 / E1-2 | `issue-18-c2-r1.md` PASS，`534d267` | cycle 1 R1→R2→Alternate→FA route DA；CL-E1-6／7 後合法 cycle 2。run events 19、21，worklog §12；非單純更名 reset。 |
| #20 / E1-4 | `issue-20-c1-r2.md` PASS，`9e1ec85` | R1-20-01／02 修正，CL-E1-8～10；run events 27、29，worklog §11。 |
| #19 / E1-3 | `issue-19-c1-r2.md` PASS，`dfa8db6` | R1-19-01 與 CL-E1-11～14 均有修正／decision；run events 37、39，worklog §13。 |
| #21 / E1-5 | `issue-21-c1-r1.md` PASS，`8ad3b24` | CL-E1-15～17；run events 43、45，worklog §11。 |
| #22 / E1-6 | `issue-22-c2-r1.md` PASS，`6034aaf` | cycle 1 R1→R2→Alternate→FA 授權實質 rework，CL-E1-22／23 後 cycle 2；run events 58、60，worklog §14。 |
| #23 / E1-7 | `issue-23-c1-alt.md` CLOSURE，`0749a9d` | R1→修正／CL-E1-24→R2→exactly one Alternate；事件 66 將 R2-23-01 改判 Low／non-blocking，事件 68 completion；worklog §11 保留不同結論，不覆寫 R2。 |

七組產物在上述 subjects 後均無 delta；最後兩輪全套測試覆蓋最終 HEAD。過往 runtime binding 的外部原始 rollout 未由本 Reviewer 重查；以同 worktree run events 所記 dispatcher 核對為持久 evidence 引用，不把當次尚未登記的 NV 留空當成已自證。

**SE1-AC1：PASS。** 這是本地 records 的治理 completion 核對，未向 GitHub 查詢 Issue 平台的即時 open／closed 狀態。

## 5. 治理 §4.7 五個範圍的結論

### 5.1 跨 Ticket invariants

**PASS（程式／合成範圍）。**

- **manifest → freeze → verify**：E1-3 `freeze.py:352–394` 先完成來源／角色／計畫／code／格式檢查；`:398–421` 依序 create-only 寫三檔並自我核對。E1-2 `freeze_manifest.py:865–889` 核對 FM-8 全鏈並回傳同次 bytes 的表頭／類別／列；E1-6 `:603–607`、E1-7 `:424–431` 都使用它，沒有另外解析凍結兩表。規則 T／B、封閉語法、strict JSON 在各 consumer 共用；CL-E1-1／4／6／7 成立。
- **研究表只由 pace 建立**：freeze `:148–192`、`:365–367` 排除混入／交集／集合不符。E1-6 全次不呼叫四個 builder：runtime test `test_e1_holdout_eval.py:1647–1663` 依函式物件身分替換所有已載入名稱，補足 CL-E1-20 的 indirect-call 範圍。report 用 holdout 列作預測輸入，訓練列仍是 `verified.derived_rows`（`run_e1.py:1029–1030`）。
- **archive 與 opened record 分離**：E1-6 `:602–644` 在全部 IS-2／IS-3 checks、pace-only reads 後，先以 `.partial`／flush／fsync／close／link／讀回 hash 發布 opened record，才到 `:647–649` 嘗試 holdout。四個固定名稱任一存在即前置拒絕；最終名稱不刪除／覆寫。E1-7 `:538–553` 只接受 `e1-holdout-archive/1`，opened record 不可當 archive，亦不修改 staging names。
- **跨 producer／consumer 不覆寫**：E1-3、E1-6、E1-7 使用 create-only；E1-7 `:315–346` 對全部輸出（含快照目錄）拒絕已辨識封存目錄及子目錄／別名。`test_ac3_each_output_is_written_once`、E1-6 publication/fault/re-run tests、`test_r1_23_01_*` 通過。未知未來封存目錄與 crash durability 的既有操作限制仍追蹤，見第 7 節。
- **CL-E1-24 provenance**：E1-7 `:587–599`、`:645–674` 對同一次 read_gpx 的點重建、轉 public、逐欄逐列無 tolerance 比對，再由同一點集合產生幾何。不同 GPX 時間／位置或 route_id 被拒，僅 whitespace／換行改變通過；不是 GPX 真實性或 familiarity 效度驗證。

### 5.2 Spec-level AC coverage 與 allocated boundary parts

| AC | 判定 | 最終 evidence |
| --- | --- | --- |
| SE1-AC1 | **PASS** | 第 4 節七張 Ticket 的完整 closure／subject 核對。 |
| SE1-AC2 | **PASS** | `test_e1_run.py:527–578` 的 `test_ac1_the_synthetic_chain_from_gpx_to_the_report`：9 pace、3 holdout、1 excluded；真的呼叫 ingest CLI rebuild → E1-3 → E1-2 → pace-geometry → E1-6 → engine-pairs → fetch-engine-times → report。`:542–545` 的 spy 轉呼叫 real build_rows，沒有略過 CL-E1-24；`:546` 核對 opened record。只有 routing transport 是 stand-in；中間的表／geometry／archive／report 由實際程式生成。full-suite 通過。 |
| SE1-AC3 | **PASS** | 第 5.1 節隔離／write-once chain；E1-3 無 GPX reader；E1-7 `_pace_entries:563–578` 經 load_manifest／select_pace_trips／check_pace_entries。E1-6 IS-2 拒絕案例的 GPX open/read counters 為 0；excluded／other 不 open／stat（測試 `:844`）；只有 E1-6 有 holdout GPX 入口，report／metrics 不讀 GPX。 |
| SE1-AC4 | **PASS** | P1、P3、P4、FM-7 probe；`test_r20_8b_*`；`test_r23_9_*` 證明 report 取凍結列、表頭 trip_ids／min_segments；CL-E1-24 tests `test_e1_run.py:1831–1914` 及 P6；地標同組判準 P5、`test_r22_20_*`／`test_r23_15_16_18_*`。CL-E1-8 的 classified/null 列在契約 1 validator 可合法、E1 卻須明確報錯，**沒有記成 validator 已排除此形狀**。 |
| SE1-AC5 | **PASS** | E1-1 tests、計畫原文／hash／日期核對；AP-7 三段說明與 report JSON／Markdown 的 loo_rule／default tests（`:1187–1232`，另 `:1581` holdout default 說明）；熟悉度整數運算／heuristic 限制。全部新增程式、測試及 worklog 的用語依最新 clarification 判讀；歷史錯誤主張有明示更正，不用舊段落覆蓋後續裁決。 |
| SE1-AC6 | **PASS（依 CL-E1-7 的 evidence 標準）** | E1-2 語法及四處拒絕 tests；E1-3 R-19-9～11 的欄位來源／無輸出拒絕 tests；實際 E1-3 生成 manifest 的 E2E；公開表 whitelist／stdout privacy tests（`test_e1_run.py:760`、`:581`；freeze／holdout CLI tests）。合成 GPX 來自近赤道零經線的人工軌跡、placeholder times／invented IDs，無真實行程對應。routing transport 全程 stand-in，相關 tests 封鎖 socket；沒有真實 request。 |

**DA 指向本 SIA 的附加證據均已納入。** issue18 escalated §3.6 以「欄位 grammar＋producer source＋E2E」判 manifest 隱私；不是搜尋任何可被解讀為座標的數字。issue20 qda／escalated 指定的 R1 P4／P6、AP-7 分支、同批 LOO、CL-E1-8 均如上。issue21 的 null familiarity 前置停止、路線欄位以 covered trips 判小格、同一組段比較、AP-8 捨去小數與未驗證措辭均有 tests；**ridden_share_pct 的取整未由此決定**。issue22 §5.3 指定的地標格式、opened-before-holdout、無 holdout_eval import、同案例接受／拒絕一致均核對；CL-E1-23 亦涵蓋。issue23 §6 的 rebuild 比較、兩類數字與凍結列同源及 AB-10 NFR1 接線成立；真實 GPX 結果不在此 PASS 內。

| SPEC-E1 §7 分配 | Coverage／目前證據狀態 |
| --- | --- |
| AB-11 的程式、計畫、manifest format／verify、E1 archive 機制 | SE1-AC1～6 與第 5.1 節有對應證據。共用 container／FM-7 完成；E2 的內容與使用端未涵蓋。 |
| AB-11 的真實 freeze manifest＋commit（G-11） | 分配與 traceability **存在**，但 **NOT RUN／NOT VERIFIED／BLOCKED**；這是 §7 明列的 blocked work item、§8.2 明確排除，不是上述合成 AC 通過就可關閉。**AB-11 的 E1 部分不得記 PASS**。 |
| AB-10 NFR1／2／4／5 的 E1 部分 | 數字由 manifest／archive／snapshots 追溯；CL-E1-24 綁定 pace geometry。公開彙總、私有明細分流、route 只送公開地標；unknown／untimed／route failure 不補值；synthetic title／data_origin。程式與合成 evidence **PASS**；真實 provenance／版控外位置／授權仍 NOT VERIFIED。 |
| AB-13 的 E1 部分 | pytest 與 private-data metadata gate **PASS**；本 SIA 的內容判定見最後一行，採用仍受 NV-SIA-1。**DA phase acceptance 尚未執行**，本 record 不代行、不宣告 AB-13 整體 PASS。 |

分配各部分均有 explicit coverage map 或明列 blocked obligation；沒有把尚無證據的 allocation 寫成已驗收。

### 5.3 整合行為

**PASS（合成範圍）。** 真實程式 E2E 及四個 CLI 子命令測試通過；兩個不同輸出目錄的 report JSON／Markdown bytes 相同（`test_e1_run.py:727`）。manifest、研究表、derived、plan、code、geometry、archive 的 tampering 都在 report 輸出前停止；沒有回退其他版本。規則 T 的 CRLF／LF 正規化與規則 B 的 byte sensitivity 分開測試。

AP-3 的兩端排除、五組／兩種時間／熟悉度分層、同一母體比較、未比較原因、AP-9 小格、H1 嚴格小於與 holdout 不判假設，均由 metrics tests 與實際 report 整合驗證。CL-E1-17 只以不同 trips 數決定路線欄位小格；route mismatch／failure 同時離開 engine 與 M1 的母體。null familiarity／domain errors 使整份輸出前置停止，不另設第三層、不略過、不改記未比較。

E1-6 publication fault tests 覆蓋真正的 write／flush／fsync／close／link／read-back 及實際序列化／編碼失敗；失敗階段區分 before_gpx／pace_only／holdout_opened，opened record 保留並阻止同參數重跑。E1-7 的依序寫出失敗進 writing 階段。沒有新增 crash 保證，也未以本次 SIA 重開已由 Alternate 合法分類的 R2-23-01。

### 5.4 最終 subject 的 verification／audit coverage

**PASS。** 14 個產物全屬七張 Ticket 的既有 audit coverage；逐票 owned-files diff 為空。HEAD 的差異已由本次兩輪 3,743 cases、source／AST／獨立 probes 及跨 Ticket E2E 覆蓋。沒有用已閉合的早期 subject 測試代替最後 HEAD，也沒有新增程式／測試讓受審內容在審後改變。歷史 raw rollout／mutation scratchpad 未越界取得，界限見第 8 節。

### 5.5 Traceability 與 boundary 符合性

**PASS（本次應查的 allocation consistency）；whole-boundary coverage 現在不適用。** OC-1 → first-run §4 的 AB allocation／§6 G-E1 → SPEC-E1 §7／§8／§13 與 DA／FA → §6.1～6.7 → Issues #17～#23／run §4、§8.1 → source／tests／worklogs／audit records 的引用鏈完整。pack 的七份 Issue 全文與 Spec 的各 Ticket／共通規則作語義核對，沒有透過網路核對平台 bytes。

SPEC-B1 §7 承擔產品的研究版本不可覆寫／holdout 拒絕；SPEC-R1 §7 承擔 snapshot normal／strict 機制，不含 manifest format／E2 Runner；SPEC-UI0 §7 承擔 skeleton 的模擬標示與隱私文字。SPEC-E1 重用這些介面、補上實驗 container／E1 執行鏈，沒有重新定義它們。相同 NFR 在不同模組的適用不是互相競爭的 ownership；沒有觀察到此 allocation 引入的矛盾或歧義重疊。

first-run §6 的 G-RTE、G-E2、G-REG、G-DOC，以及 G-CON／G-ING／G-RREQ／G-SRC／G-VAL／G-PLN／G-KB／G-APP 等剩餘工作，未被本 record 關閉。部分範圍的狀態須由後續 DA derivation 判定；沒有從「原始表格未 ready」推論其永遠 blocked。未擴張 Must、未恢復 Scope Reduction、未要求 E1 Oracle、未作 acceptor-reserved decision。

## 6. E-1～E-7 與 H-1／H-2／H-3 最低核對

| 項目 | 整合層判定 |
| --- | --- |
| E-1／E-2 | 各 worklog 有對應階段的完整 pytest 輸出及 AC→test mapping；本次重新取得最終 HEAD 兩輪完整成功結果。七票最新 evidence 與 Spec AC 的承接見第 4、5 節。 |
| E-3／E-4 | 新 fixture／generator 的位置、時間、IDs、地標與 routing replies 有合成來源說明；沒有 holdout hash preimage 搜尋。E1 tests autouse socket guard，routing 用 FakeEngine transport；CLI 測試亦替換實際傳輸入口，沒有真實 network。 |
| E-5 | BASE..HEAD 的七個新測試檔，未改既有 B1／R1 tests；各票內 correction 的測試調整在 worklog E-5／追加節留有理由。完整 regression 通過。 |
| E-6 | 各票有相應 H 類別 self-verification。此 SIA 自行取得整合 evidence，不把 Executor 的 self-verification／mutation 表當 independent verdict；未重跑 scratchpad 原始 mutations。 |
| E-7 | 保守估計非 P90／percentile／coverage guarantee；不宣稱個人配速勝過 Google Maps／一般導航；啟發式不稱已驗證；C2／Spike／試算／synthetic 不冒充 E1 Lite。計畫的 AP-7／AP-8 原文依 CL-E1-9／10／15 讀，計畫不需改版。 |
| H-1 | diff／新程式與紀錄未見憑證值或 credential header；tracked `.env`／`.key` 數 0。run_e1 無 endpoint／URL／env 參數，使用 routing 固定 endpoint（`run_e1.py:792–794`；routing valhalla `:39`）。超過 30 pairs 在任何 request 前拒絕、不抽樣、不重試，僅輸出計數／hash。真實付費與外部呼叫數為 0，沒有新增費用授權。 |
| H-2 | git metadata gate 通過；人工合成 inputs 可追溯，沒有真實騎乘資料。GPX 角色選取、兩端裁切及 excluded／holdout 隔離由既有 ingest 與新 tests 覆蓋；E1 不新增出發錨點代換，該產品邊界留給 G-RREQ／G-RTE。第三方 request positions 僅兩地標；trace_attributes 的 shape 來自引擎回覆，不是私有 GPX。公開 results 不含行程識別／座標／行程時間／檔名／路徑／經過順序；manifest 的 canonical file／plan/code path、manifest_id 日期與 created_at 按 FM／clarifications 的明定語義處理。 |
| H-3 | 每項 PASS 對應已執行的合成／靜態 evidence；正式執行維持 NOT RUN。只在 E1-6 開封紀錄發布後讀 holdout；不重建配速表。AP-7 default 明示 preset、loo_rule 不作最多兩趟保證；H1 只用 pace LOO，揭露開發數字與污染。publication failures 如實陳述；既有非阻擋 wording／durability 限制仍有 disposition。 |

沒有證據主張真實資料已外洩；此句不是以 synthetic tests 證明所有未來真實操作安全，也不宣稱檔案只留在使用者電腦。

## 7. Findings、既有 non-blocking disposition 與逐票 tracked items

**本 SIA 沒有新增 blocking 或 non-blocking finding。** 沒有以相同舊證據重開已閉合 Ticket findings。以下保留既有合法 disposition／follow-up，不是新一輪要求：

| ID／來源 | Severity／disposition | Owner 與 required authority |
| --- | --- | --- |
| R2-23-01，Alternate §3.3；run 事件 66 | **Low／non-blocking**。整則訊息已列出 snapshots 與可能的 time file；建議進一步明寫否定句範圍及空快照目錄 regression，不是目前 closure 的 required fix。若採改進，須在真實 freeze 前另行安排。 | #23 Executor（內容 owner）；Orchestrator routing；接受新 follow-up 依治理 §1.2，不能由本 SIA 自行加入工作。 |
| O-ALT-1，worklog #23 §11.3 | **Low／non-blocking，record-only**。requests_sent 在零 transport calls 的 early failure 也可能出現；既有 disposition 不要求修正、不延長 cycle。 | #23 Executor（措辭維護／知悉）；若日後要求變更，由 DA／Orchestrator 依原 scope routing。 |
| C-R2-22-01，FA §3.6、#22 c2 R1 §7 | **Low／non-blocking，tracked operational limitation**。file fsync 不等於 directory-entry crash durability；不要求本 cycle 新增 directory fsync，不宣稱任意斷電後的保證。 | Orchestrator 帶入 W-E1-RUN；DA 決定需宣稱的 operating envelope；acceptor 決定真實目錄、驗證及故障處置。 |
| C-23-10／C-23-11 | 既有 non-blocking 操作限制；不能事先辨識尚未包含 E1-6 四個名稱的未來 archive folder；目前 ancestry 檢查只詢問固定名稱。 | acceptor（W-E1-RUN 的專用空封存目錄及目錄安排）；#23 Executor 說明。 |

逐票 remaining items／NOT VERIFIED 的承接（相關歷史 NV 編號以各票 record 為準，不混用其他票同號 NV）：

| Ticket | 剩餘／轉交項目 | Owner／required authority 與本 SIA 處置 |
| --- | --- | --- |
| #17 | AQ-1～3、W-E1-FREEZE、私有事實 NV-2；G-DOC；歷史 mutation NV-3 | 私有範圍／資料／正式執行＝**acceptor**；G-DOC＝DA／Orchestrator；原 mutation evidence＝Executor／Orchestrator。計畫轉寫、CL-E1-1 接線及交 SIA 的 AC 部分已核對，沒有把 AQ 視為已答覆。 |
| #18 | C-18-3；C-18-4／5；NV-3／4 | 真實來源／freeze＝**acceptor**；grammar 未來版本限制＝**DA**，不得由 Executor 放寬；歷史 mutation＝Executor／Orchestrator。#19 的來源、#22／23 的 parser／grammar 重用本次已核對；E2 使用端及其他平台仍未驗證，owner DA／後續使用端。 |
| #19 | C-19-3／4、NV-R2-2；C-19-5；NV-R2-3 | 角色是否已確認、真實 hash／freeze＝**acceptor**；執行指令文件同步＝G-DOC 的 **DA／Orchestrator**；原 mutation＝Executor／Orchestrator。CL-E1-11～14 來源一致性屬本次已驗證的程式 evidence。 |
| #20 | NV-R2-2／3／5、C-20-4、前提 B、TI-E1-AP7 | 真實 margin 分支及結果＝**acceptor**；歷史 mutations＝Executor／Orchestrator；#21／23 接線與 JSON／Markdown 本次已驗證；TI-E1-AP7＝**DA**，計畫日後改版時依 CL-E1-9 改寫，不能在讀 holdout 後再改分析標示。 |
| #21 | C-21-8／NV-2、NV-3、TI-E1-AP8、TI-E1-RTE-1 | 真實 familiarity／geometry／效能＝**acceptor**；歷史 mutations＝Executor／Orchestrator；AP8 日後改版＝**DA**；ridden_share_pct rounding／SPEC-001 5.5／S42 一致性＝**G-RTE derivation 的 DA**，仍未決、未涵蓋。R-22-7、R-23-12～14 的 E1 接線已核對。 |
| #22 | AR-22-1～5、NV-2／3／4、C-R2-22-01、C-22-6 | 真實執行、再次讀 holdout、讀後修改／再凍結、清除／移動 archive/opened/staging、換封存目錄、缺 archive 的處理＝**acceptor**；歷史 mutations＝Executor／Orchestrator。archive consumer、landmark consistency／整合的合成部分已核對；phase acceptance＝**DA**，仍待作。durability 依上表保留。 |
| #23 | C-23-3／6／9／10／11、C-23-8、R2-23-01、O-ALT-1、各 real-data／scratchpad／Issue-bytes NV | 真實 expected hashes 的保存、版控外輸出與 snapshots、實際 GPX 比對、服務／規模／filesystem＝**acceptor**；C-23-8＝TI-E1-AP7 的 **DA**；兩個 wording observations 依上表；原 mutation／Issue bytes＝Executor／dispatcher **Orchestrator**。 |

歷史 Reviewer binding NV，由各票最後 dispatch／回收事件（6、19、27、37、43、58、65／66 等）留下 dispatcher 核對；本次仍不重查外部 rollout。沒有把上述 informational／future work 自動升格成新 accepted requirement。

## 8. NOT VERIFIED／NOT RUN、12/5 Gate 與必要 authority

| ID | 狀態、原因 | Owner／required authority |
| --- | --- | --- |
| NV-SIA-1 | 本次精確 model／effort／sandbox、fresh 身分與全部 turn 的 access/binding、record 回收 hash **NOT VERIFIED by this reviewer**；固定 HEAD 的 run §6 到事件 68，當次完整 assignment 尚未結束。 | **dispatcher／Orchestrator**：return 後依 Bindings §3.3 補本次 dispatch event，核對唯一新增檔案、完整 rollout 與原樣轉錄 hash；不符不得採用此 record。禁止要求 Reviewer 讀 worktree 外 rollout。 |
| NV-SIA-2 | 真實 16 pace／4 holdout／1 excluded 的角色、role confirmation、真實清單 hash、AQ-1／2／3 決定、私有 C1 清單的事前性、真實研究表／derived／landmarks／manifest／commit 及公開授權 **NOT VERIFIED**。沒有讀取私有資料，也未嘗試取得。 | **acceptor**（RB-7、OC-1 §4.2；W-E1-DATA／SCOPE／LM／FREEZE，A-2～A-6）。 |
| NV-SIA-3 | 正式 pace LOO、holdout 解封／archive、真實 engine requests／responses、最後 report、E1 Lite 任何數字 **NOT RUN**；真實 GPX 的 CL-E1-24 比對、規模效能、實際 filesystem／hard-link／fsync／crash、目錄版控外性 **NOT VERIFIED**。 | **acceptor**（W-E1-RUN、SPEC-R1 NV-1、AR-22-1～5、A-7／8）。GPX 在 pace-geometry 與 E1-6 之間不變亦屬該執行條件。不能將合成結果當作真實成效／heuristic 效度。 |
| NV-SIA-4 | 七票 Executor 與既有 Reviewers 的外部 mutation runner／逐次 raw logs 及 runtime rollout，未在本 worktree 重現或取得。 | 原 evidence owner＝**Executor／各 Reviewer**；引用、合法回收與保存＝**Orchestrator**。本次 verdict 使用自己取得的 checks，不依賴外部 mutation 數量。 |
| NV-SIA-5 | GitHub 當前狀態及 Issue body 原始 bytes 的 hash **NOT VERIFIED**。本次使用 pack 全文及 run §4 相同識別作語義核對，沒有 network／GitHub 呼叫。 | **dispatcher／Orchestrator** 保存原始建立 evidence；不要求網路，不據此推論 Issue 被修改。 |
| NV-SIA-6 | E2 archive extension／Oracle／Runner、FrozenEntry 使用端、產品 ridden_share_pct／routes、全 OC-1 boundary／release、其他平台 runtime 行為及文件同步未在本次實作／驗收。 | 相應 **DA／後續 work item owner**；真實資料或執行授權仍為 **acceptor**。DA phase acceptance 是下一步，不由 Reviewer 代行。 |

**12/5 Gate 的事實狀態：**

- **G-1**：七票已依 records 結案；本次 SIA 已完成內容審查，dispatcher qualification 與 DA phase acceptance 尚待完成，故不宣稱 G-1 全部 PASS。
- **G-2／G-3**：計畫寫定／commit 日期與格式／verify／freeze 程式的合成驗證已有證據。本次沒有建立真實 freeze。
- **G-4～G-13 的真實事項全部未執行、未驗證或未 ready，不記 covered**，依 §8.2 保留給 acceptor／所列前提。精確區別：G-5 待 AQ-1 決定；**G-6 沒有新裁決即維持排除、不擋 freeze**；G-7 回歸仍屬 G-REG；G-8～G-11 真實資料與 freeze BLOCKED；**G-12 本機 commit 已足紀錄要求，若要對外 push 需 RB-1**，本次沒有真實 freeze commit 可核對；**G-13 是之後解封的條件，非 12/5 E1 freeze 本身條件**，須 G-E2 定義 extension 或 acceptor 另作 contract change。這些區別沒有被籠統的 BLOCKED 掩蓋。
- 凍結之後的所有正式執行、E1 Lite 數字、E2、G-DOC 與 §8.2 其他項目沒有被此 SIA 合成 PASS 取代。**AB-11 的 E1 真實 freeze 部分維持 BLOCKED；AB-13 的 phase acceptance 尚未完成。**

本 record 不作設計決定、資料授權、解封、acceptance 或 release。後續如要採用本次 audit，先完成 NV-SIA-1 的 dispatcher gate，再依既有流程交 Design Authority phase acceptance。

交付前自行執行 `git status --short`、`git diff --exit-code` 及 record UTF-8／必要欄位／末行檢查：只有本 audit record 是新增檔，tracked diff 為空（exit 0），必要欄位與末行正確。沒有修改其他受審檔案。

Verdict: PASS
