# Issue #23 — cycle 1 R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，AB-10、AB-11、AB-13、§4.2）→ SPEC-E1 v1（`decisions/derivation-spec-e1.md` §6.0、§6.7、§13，CL-E1-1～24）及 R-23-1～R-23-21（含 `decision-20261119-issue23-qda.md`）→ Issue #23（使用派工提供的原文，不連 GitHub） |
| Subject | 本專用 worktree 的 detached HEAD `0749a9ddbe102fbb7aae89c5c1394af3be7c48de`；BASE `f9e38347d284bdf01fc4e19a993868052f45a92c`；R1 subject `1a0f2443f616aebe86fbb38dbffc0f10ef682fee`；實作 commits `f9985cc`、`8fd2789` |
| Audit kind | **Ticket R2 closure review, cycle 1；not a Spec Integration Audit** |
| Role | `primary_reviewer`，Codex；2026-11-19 |
| 審查邊界 | R1-23-01／02 的 required fixes、DA 對 Q-DA-23-1 的 CL-E1-24／R-23-19～21、修正回歸與直接暴露的 blocking defects。不重開完整 R1，不作 phase acceptance、正式 E1 執行或 Ticket completion 判定 |

## 1. Independence 與 actual model evidence

| Assurance | 滿足方式、證據與限制 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread；未 resume、未繼承 Executor 或 R1 對話。先從磁碟重讀 R1 record、DA record、修正 diff 與 source，再自行測試；worklog 一律視為待核對主張。沒有派 subagent。 |
| Verifiable binding | 依 Bindings m3 §3.3，dispatcher 須在 `run/run-20261118-oc1-run3.md` §6 的**本次 #23 R2 dispatch/binding event** 記錄本 thread 的 session、全部 rollout turn 的 model／effort／sandbox、存取核對及本 record 的回收 SHA-256。**受審 HEAD 的 §6 最後一筆是事件 64（Executor correction），尚無本次 R2 event number 或 binding 結果。** 事件 62 是 R1，不能當成本次證據；亦不能用事件 64 代替。此項由 dispatcher 回收時完成，列 NV-R2-1；本 reviewer 不讀 worktree 外 rollout。 |
| Autonomous access | 自主讀取本 worktree 內契約、原始碼、tests、git history/diff；自行執行兩次指定全套 pytest、額外 archive／failure probes 及記憶體內突變檢查。Pack 沒有限制可取得的 tracked evidence。沒有讀取私有 GPX、`data/`、`.env`、憑證或呼叫網路／GitHub。C-23-11 的 ancestor metadata 行為另於 §7 明列。 |
| Self-written record | 本 record 由 reviewer 自寫；唯一新增的非忽略檔案是本 record。沒有修改、stage 或 commit 其他檔案；額外合成資料、junction、pytest 產物只建立在本 worktree 的 `.venv/tmp`。Dispatcher 應依 Bindings §3.3 原樣回收並核對 SHA-256，不改寫結論。 |
| Actual models／diversity | Executor：run record **事件 64** 記錄 agentId `a3017e7848276ad0d`，模型訊息 (`claude-opus-5-5`, `high`) 244 則，另 1 則事件 61 已說明的 harness `<synthetic>` 網路錯誤；事件 61 是原實作的 182 則核對。Primary：本次為 **Codex**，精確 runtime model／effort 尚無本次 dispatcher 核對證據（NV-R2-1）。Bindings 的 `gpt-6.1-sol`／`high` 是 mapping／qualification，不能當成本次觀測。**no model diversity claim**。 |

技術 findings 如下；正式採用本 audit 前，Orchestrator 仍須完成 binding/access 核對。此限制沒有被當成 implementation finding。

## 2. R1 closure 與本次 finding

| 原項目 | R2 判定 |
| --- | --- |
| R1-23-01（封存目錄禁寫不完整） | **RESOLVED。** `_check_output_folder` 同時檢查解析後的位置、forbidden places、E1-6 四個固定名稱及其 ancestor；geometry、pairs、engine-time、snapshot directory、report 兩個目錄都經過它。收到改名 archive 時，report／engine-pairs 仍另外禁止其 parent。既有新測試及額外 30 案例證明在 GPX／request／write 前拒絕，兩個 archive final files 與整棵合成 archive tree 不變。見 `run_e1.py:321`、`:330`、`:342`、`:635`、`:703`、`:778`、`:962`，`test_e1_run.py:1667`～`:1716`、`:1917`。 |
| R1-23-02（失敗訊息與已寫出內容不符） | **部分修正，仍未閉合。** report first/later-write、readback 與其他共用 writer 的已測案例，現在正確使用 `writing`，保留殘留檔、不重試；但 fetch 已寫出 snapshots 後，其共用 writer 仍宣稱沒有其他 output file。詳見 **R2-23-01**。 |
| Q-DA-23-1／C-23-4 | DA 事件 63、`decision-20261119-issue23-qda.md` 已以 CL-E1-24 處置；不再是未決 ambiguity。R-23-19～21 的實作、測試與紀錄核對見 §4。 |

### R2-23-01 — fetch 寫出快照後，時間檔失敗訊息仍否認其他輸出

- **Severity：Medium；blocking。Owner：#23 Executor。** 這是 R1-23-02 required fix 的未解部分，由 correction 新增的狀態文字直接產生，不是第二次全面 audit 的新偏好。
- **契約：**高風險 decision `decision-20261117-high-risk-categories.md:134`（§5，H-3：結果與狀態陳述須對應 evidence）；R1-23-02 required fix（包括共用 writer 其他呼叫點）；`decision-20261119-issue23-qda.md` §5 重申相同義務。
- **Source evidence：**`run_e1.py:218` 的 `NOTHING_EARLIER` 是 `no other output file of this run was written`；`:384` 只依 `earlier` 選這句或 `EARLIER_WRITTEN`。fetch 的 `:799`～`:813` 先經 `get_route`／`SnapshotStore` 產生快照，`:824`～`:825` 呼叫 `_write_once` 只傳 `context=(SNAPSHOTS_KEPT,)`，沒有修正預設 `earlier=0` 的語義。因此時間檔 writer 或 readback 失敗時，固定出現這句否定。
- **實際反例：**以既有 helpers 產生 9 pace／3 holdout／1 excluded 的 synthetic inputs，完成真實合成鏈到 pairs；指定一個**原先為空**的新 snapshot directory，以 `FakeEngine` 傳輸替身取得路線。只在記憶體注入時間檔 writer 的 OSError（寫 10 bytes 後拋出），另一次用正常 writer、只注入該時間檔 readback 的 OSError。兩次都經真實 `run.main` 的 fetch 分支，未跳過 routing／store／writer 控制流程：

```text
partial_write: exit 2; stdout 0 bytes; 新增 3 個 SN-*.json;
               engine-time file 10 bytes; writer 1 次; transport 9 次
stderr:
failed while writing an output file (see the notes for what may have been written); snapshots stored so far stay in the snapshot folder; no other output file of this run was written; the output file being written may exist, complete or in part; it was not removed: write_failed: the engine-time file could not be written completely

readback_failure: exit 2; stdout 0 bytes; 新增 3 個 SN-*.json;
                  engine-time file 1154 bytes; writer 1 次; transport 9 次
stderr:
failed while writing an output file (see the notes for what may have been written); snapshots stored so far stay in the snapshot folder; no other output file of this run was written; the output file was written but its bytes read back do not verify; it was not removed: write_failed: the engine-time file was written but does not verify
```

- 三個 snapshots 是本次 fetch 寫出的檔案，也是 §6.7 範圍 (c) 的輸出。「no other output file of this run was written」因此是假的；旁邊提到 snapshots 保留並不能消除矛盾。這個判斷不依賴真實資料、原子發布或檔案系統的假設。
- **測試缺口：**`tests/test_e1_run.py:1799` 使用已完成鏈的 `cws`，只斷言 writing、SNAPSHOTS_KEPT、沒有舊的 `no engine-time file was written`，沒有核對新增 `NOTHING_EARLIER` 是否如實。全套綠燈沒有涵蓋本反例。
- **Required fix：**共用 writer 的 stage／notes 必須如實區分時間檔前可能已寫出的 snapshots 與其他輸出，不能在已有快照時否認本次其他 output files。可限定否定句的範圍或改以符合事實的敘述；不指定新的 atomic／rollback 設計、不要求修改 routing 或 E1-2。補上空 snapshot directory 起跑、確實新增快照後時間檔 writer 與 readback 失敗的 API／CLI 合成回歸測試，核對完整訊息與實際保留檔案、無私有值、不覆寫、不重試。

沒有其他本次新增的 blocking 或 non-blocking finding；既有 concerns 的 disposition 見 §7。

## 3. 實際範圍、指令與結果

讀取治理：root `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3（尤其 O-6、§3.3、§3.6／3.7、assurance／records）、生效治理本文 §2.3／2.4、§3.8、§4.1～4.7，impl-default v2 §6／7，orch-default v2.2 §6／7。讀取 R1 record、run record 事件 61～64、worklog（尤其 §10）、OC-1 的適用條款、SPEC-E1 共通規則／E1-7／clarifications、派工列出的 DA records 中適用 R-23-* 條文、高風險 §5、DESIGN §5／§6.2。對 correction diff 的各呼叫點及回歸測試逐段讀 source，並核對 `ingest` rebuild／to_public、E1-5 trimmed_track／segment_rows、E1-2 hash／writer 與 routing store 的依賴行為；沒有重新審查已閉合模組。

| 實際指令／check | 結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse f9e3834`；`git log --oneline f9e3834..HEAD` | SHA 如檔首。原實作 `f9985cc`；修正 `8fd2789`；DA `f589913`；其餘為 records。 |
| `git diff --stat f9e3834..HEAD`；`git diff 1a0f244..0749a9ddbe102fbb7aae89c5c1394af3be7c48de -- experiments tests src` 的實際等價命令 `git diff 1a0f244..HEAD -- experiments/e1_lite/run_e1.py`，加 tests diff／source 閱讀 | Overall 7 檔；implementation 只有 run_e1.py 與 test_e1_run.py。Correction source +119/-33，tests +282/-1；其他只有 `docs/governance/records/**`。 |
| `git diff --name-status 1a0f244..HEAD -- experiments tests src`；`git diff --name-only f9e3834..HEAD -- src tests/test_integration_b1.py tests/test_integration_r1.py experiments/e1_lite/ANALYSIS_PLAN.md experiments/e1_lite/freeze.py experiments/e1_lite/metrics.py experiments/e1_lite/geometry.py experiments/e1_lite/holdout_eval.py` | 前者只有兩個受審檔；後者空。E1-1～E1-6、src、B1／R1 整合測試沒有被改動。 |
| `git diff --check f9e3834..HEAD` | exit 0，無輸出。 |
| **`python -m pytest -q`** | **exit 0；3743 passed in 108.03s (0:01:48)**。 |
| **`python -m pytest -q -rxX`** | **exit 0；3743 passed in 120.62s (0:02:00)**，沒有 skip／xfail／xpass 摘要。 |
| `rg -n 'xfail\|skip' tests/`（實際 regex `xfail|skip`）及 inline `python -` AST 掃描 tests 全部 `.py` 的 skip／skipif／xfail attributes／imports | rg 只有 test_routing_store.py 的一般測試名稱與 test_contracts.py 的說明文字；AST matches `[]`。沒有相關 markers。 |
| inline `python -` 核對 `sys.executable`、`PYTEST_DEBUG_TEMPROOT` | PATH 的 python 位於本 worktree；temporary root 是本 worktree `.venv/tmp`。沒有使用顯式 .venv interpreter 命令，沒有覆寫該環境變數。 |
| inline `python -`，只在記憶體計數 `git ls-files -z` 的禁止路徑 | tracked credential paths（.env／.key）0；tracked private/release-gate paths（data、GPX／FIT、requirement PDF／PNG）0；不列印、不開啟禁止路徑。 |
| inline `python -` 計算兩檔規則 T SHA-256；`Path('experiments/freeze').exists()` | hashes 如下；freeze directory 為 False，未建立。 |
| inline `python -`，合成 API fetch failure probe；其後兩個 CLI fetch failure probes | API 與 CLI 都重現 R2-23-01；CLI writer／readback 結果逐字列於 §2。socket 三入口封鎖，只有 FakeEngine。 |
| `New-Item -ItemType Junction`（target 與 alias 均明確位於本 worktree `.venv/tmp/r2_probe_z9h9_fcu`），然後 inline `python -` archive probes | **30/30 拒絕**：6 種輸出位置 × archive 本身／子目錄／`..`／junction／junction 子目錄。GPX reads 0、transport calls 0；兩個 final files 及整棵 archive tree 的名稱、目錄與 bytes 不變。junction 的 resolved target 確認等於 synthetic archive。 |
| inline `python -`，五種 CL-E1-24 記憶體內突變，直接呼叫既有測試函式 | **5/5 CAUGHT**：去掉 comparison、只比列數、允許 0.15 誤差、比對後重新 read_gpx、mismatch 仍寫 geometry；前四種／第五種各由對應的 route_id／微小位移／read-once 測試揭露。只替換 process 內函式，未改 source；每案還原，最後以 identity 確認原函式恢復。 |
| 指定檔案的 `Get-Content -Encoding UTF8`、`rg -n`／`rg --files docs/governance/records/decisions`、source／tests diff 閱讀 | 用於上述追溯。最初 PowerShell 非 UTF-8 顯示隨後以 UTF-8 重讀；兩個依 pack 簡寫成 20261118 的 issue18-qda lookup 不存在，已由實際 20261119 檔及 derivation 的引用解決；一個 PowerShell wildcard rg 路徑失敗後改讀明確檔案。不以失敗的 lookup 作證據。 |
| `git status --short --untracked-files=all` | 寫 record 前為空；最終核對只新增本 record。沒有 git mutation。 |

規則 T SHA-256（與 worklog §10 所指 correction 內容相同）：

```text
experiments/e1_lite/run_e1.py
14670f81f7176d80feb71ba60b2b8a2af741c68e0ccd34611e53b524d0cbb043
tests/test_e1_run.py
02199ef74ddd28660edc935e68ec438e2514bebc85cb4b3a51da4356b0387831
```

額外 probes 透過 `tests/test_e1_run.py` 的 `_build_inputs`、`Workspace`、`FakeEngine` 與既有測試函式，所有 inputs／outputs 只在 `.venv/tmp/r2_probe_z9h9_fcu`、`.venv/tmp/r2_mutation_*`。GPX、IDs、地標與時刻都由該測試的 synthetic generator 產生。沒有從命令列執行任何 experiments 腳本；只有派工允許的測試／記憶體內函式呼叫。額外 probes 對超出 worktree 的 `lexists` 候選直接回 False，避免執行 ancestor metadata 查詢；這不影響本次 archive 反例，因 archive marker／junction target 均在 worktree 內。兩次指定 pytest 按要求直接執行，未修改其 source 或設定。

## 4. CL-E1-24、R-23-19～21

| 要求 | 自行核對的結論 |
| --- | --- |
| R-23-19／CL-E1-24(1) | **PASS。** `run_e1.py:587` 使用既有 `build_rows(points, trip_id=entry['trip_id'], trip_role=PACE, route_id=entry.get('route_id'), params=params)`，與 `ingest/__main__.py:235` 的呼叫相同，接 `to_public`；params 為先核對 ingest_version 的 `IngestParams()`。`:645` 從 verified.derived_rows 依 trip_id 分組並保持原順序；canonical JSON 全列全欄相等、無 tolerance，不只比數量／加總。 |
| 一次讀取、不得 bypass | **PASS。** `:651` 每個 chosen pace entry 只 read_gpx 一次；先比較，再將同一 points 交 trimmed_track，後續 overlap／segments 都來自 tracks；無重新開檔。`test_r23_20_e_*` 的 counter／identity spy 與本次 reopen mutation 有效。 |
| mismatch refusal | **PASS。** `:656` 第一趟 mismatch 即 RunRefused(rebuild_mismatch, stage=pace_opened)，沒有 write、retry、skip 或放行；訊息只含固定規則、1 pace trip，無 ID／檔名／路徑／輸入值。位置與時間改動、route_id、0.1 最小可觀察列差皆有執行測試；CLI 檢查 stdout 空、stderr 不含私有值。 |
| R-23-20(a)～(e) | **PASS。** (a) 真實 synthetic chain 的 build_rows spy（`:527`）；(b) position/time／微小變動（`:1831`、`:1901`）；(c) 合法 route_id 改動（`:1850`）；(d) 只改空白／CRLF，幾何 bytes 相同（`:1861`）；(e) read-once／same-points（`:1874`）。均包含於兩次全套。沒有替身略過比較。 |
| R-23-21 | **紀錄與所需驗證成立。** worklog C-23-4 已標 CL-E1-24，§10.3 有 E-2 對照、§10.4 有五種必要突變及處理、§10.5 有完整全套輸出；本次獨立重跑全套與五種必要突變。Executor 原 scratchpad mutation logs 未讀取（NV-R2-3），不冒稱 independently reproduced 全部舊／新突變。 |
| 說明／效度聲稱 | **PASS。** module docstring `:38`～`:47`、helper docstring `:587` 說明綁定相同資料，明說不證明 GPX 真實性或 familiarity 效度；pace_geometry docstring 指向 module 說明。未新增 geometry provenance 欄位，也未修改 E1-6 的 CL-E1-21(2) 豁免。 |

## 5. R1 PASS determinations 的回歸核對

下列 PASS 是 bounded regression 結論，不表示整票 closure；R2-23-01 是另有契約依據的 H-3 blocking。

| 項目 | 結論與實際 evidence |
| --- | --- |
| AC(1) | **PASS。** `test_ac1_the_synthetic_chain_from_gpx_to_the_report` 加入真實 comparison spy 後通過；9 pace／3 holdout／1 excluded、ingest → E1-3 → E1-2 → geometry → E1-6 → FakeEngine fetch → report 完整經過。兩種比較、五組、熟悉度層、AP-7、H1、engine 欄、not-compared 原因／計數與 synthetic 標題／data_origin 的既有斷言保留。CLI 四子命令測試也通過。 |
| AC(2) | **PASS。** `test_ac2_*`、`test_r23_3_*`：manifest／兩凍結表／plan／code／geometry／archive tamper 與 user- 拒絕仍在 report output 前；T/B 換行規則不變。 |
| AC(3) | **PASS。** `test_ac3_*`：不同目錄兩次結果 bytes 相同，write-once／no-overwrite 保持。 |
| AC(4) | **PASS（有效產物）。** `test_ac4_*`：公開 JSON／Markdown 不含 IDs、座標、私有時間／檔名／路徑／pass order；保留 provenance hashes／snapshot IDs／AP-12 notes；private details 分目錄。archive 隔離已補齊。 |
| AC(5) | **PASS。** `test_ac5_*` 的 open hook／counter 證明只開指定 pace，沒有 holdout GPX 參數；新比較沒有引入非 pace 讀取或第二次開檔。 |
| AC(6) | **PASS。** `test_ac6_*`：兩個 landmark positions、31 pairs pre-request refusal、30 pairs 各一次、不重試、無 endpoint／URL 參數／env 讀取，設定 env 不改端點。routing 依賴沒有修改，無真實 network。 |
| AC(7) | **PASS。** 四個 main 的 stdout 仍只有 counts／SHA-256；拒絕時 stdout 空，argument errors 不 echo values。R2-23-01 發生在 stderr，另屬 H-3。 |
| R-23-1～6 | **PASS。** E1-2 T/B functions、UTF-8 LF strict JSON／finite values、verify_freeze 回傳的 header/categories/rows、manifest 檢查與 E1-3 來源保持。新 comparison 直接使用 verified rows，未自行再讀兩表。 |
| R-23-7～11 | **PASS。** domain error fail closed、AP-7 兩分支／margin_basis／同一批 rows/trip_ids/min_segments、計畫引用及 no guarantee notes 未改；對應 `test_r23_7_*`、`test_r23_8_to_11_*`、`test_r23_9_*` 及 AP-7 測試均通過。 |
| R-23-12～14 | **PASS。** familiarity null refusal、不造第三層；engine counts-only 小格／三趟有誤差／同組 segments／CL-E1-15 引用保持，對應 tests 通過。 |
| R-23-15／16／18 | **PASS。** landmarks strict shape／hash／surrogates／paired escape、before-side-effect refusal、無 holdout_eval／cr01 imports 的既有測試通過；沒有擴張來源或 network payload。 |
| R-23-17 | **PASS。** archive format／binding、opened record 不是 archive 的既有測試，加上全部輸出隔離的新測試與 30 額外 alias probes。沒有移動、刪除、修改 archive 內容。 |
| E1-1～E1-6、既有模組 | **無修改、無觀察到的回歸。** git diff 如 §3；全套包含 B1／R1 既有整合測試，均通過。未以 R2 重新裁決已閉合票。 |

## 6. Correction 的 E-1～E-7 與 H-1／H-2／H-3

| Evidence | 核對 |
| --- | --- |
| E-1 | Worklog §10.5 有完整 3743 passed 輸出；本次兩次指定全套皆 3743 passed，無 skip／xfail markers。 |
| E-2 | §10.3 對照 R1 fixes、R-23-19／20 測試齊備，原 AC 對照保留；**R1-23-02「全部如實」的主張被本次反例否證**，測試表存在不代表 closure。 |
| E-3 | 新案例沿用 0N/0E 附近合成鋸齒、2000 年 placeholder times、虛構 IDs／landmarks，25m／40s／5cm 變動皆來源可追溯。未加入私人軌跡、真實 IDs 對應或真實騎乘時間，沒有嘗試碰撞真實 holdout hash。 |
| E-4 | test_e1_run autouse fixture 封鎖 socket／create_connection／getaddrinfo；fetch 傳輸替身。額外 probes 同樣封鎖，沒有 real service／network calls。 |
| E-5 | Correction 唯一修改的既有 test 函式是 AC(1) 加 monkeypatch spy，理由記於 §10；其餘為新增 tests。Worklog 也說明較早版本 engine-time binding test 的修補。B1／R1 既有 tests 未改且全數通過。 |
| E-6 | §10.4／10.6 有 self-verification，未冒稱 independent audit；本次重跑五種必要突變全抓到。Archive 隔離已解；**H-3 仍有 R2-23-01**。 |
| E-7 | module／public rendering／worklog 及 wording test 未把保守估計寫為 P90／percentile／coverage 保證，沒有宣稱比 Google Maps 準、沒有宣稱 heuristics 已驗證、沒有把 synthetic／C2／Spike 當 E1 Lite 結果。失敗狀態另有 finding。 |

| 高風險類別 | 最低核對結論 |
| --- | --- |
| H-1 | Diff／新增紀錄未見憑證值；tracked env/key 計數 0；固定 rule／type 訊息不印 header／payload／憑證。endpoint／env／30 pairs／no-retry 測試保持；未呼叫付費 API，沒有新增額度授權。真實服務 NOT RUN。 |
| H-2 | 禁止 tracked paths 計數 0；synthetic 來源可追溯。payload 只用 landmark 位置，隱私裁切與錨點代換既有測試保持；same-points comparison 未引入外送 GPX。四子命令 archive 輸出位置邊界已解，public/private 分目錄；私有資料事實仍 NOT VERIFIED。 |
| H-3 | Freeze 檢查先於 GPX、非 pace 隔離、synthetic 標記、NOT RUN、AP-7／H1／heuristic 限制保持；CL-E1-24 拒絕階段正確。**失敗狀態仍 FAIL：R2-23-01**，不能以 exit 2、全套通過或已移除 nothing-was-written 舊句當作完成。 |

## 7. Concerns、NOT VERIFIED 與後續

| Concern | Disposition／owner |
| --- | --- |
| C-23-10（尚未產生 E1-6 四個名稱的未來 archive folder） | **Non-blocking operational limitation，維持追蹤；owner acceptor／W-E1-RUN。** DA §5 明列四固定名稱辨認為允許的 HOW。空資料夾還沒有 archive 狀態，不能從本次規則推知未來用途；這不豁免已有 marker 或明確 archive input 的隔離。真實執行指定專用空 archive directory，不能把 synthetic checks 當真實位置確認。無新 required fix，不延長 cycle。 |
| C-23-11（ancestor metadata checks） | **確認，non-blocking；owner Executor（HOW 說明）、acceptor（W-E1-RUN 目錄安排）。** `run_e1.py:326`～`:328` 對 resolved folder 全部 parents 到 drive root 詢問四個固定名稱的 lexists；不列目錄、不讀檔內容、不增加 network payload。可能因上層 marker 而保守拒絕，沒有發現可藉此寫進 archive。這是受審程式的 metadata 行為，不是 reviewer 存取 worktree 外內容的授權；額外 probes 已截住 worktree 外 metadata 候選。指定 pytest 直接執行原測試，會經過這個 ancestor 查詢程式，不能把整段測試宣稱為「完全沒有 ancestor metadata checks」。不新增實作 gate，不延長 cycle。 |
| 既有 C-23-1／2／5／8 | R1 對 routing imports、no-engine-times、engine 分層的契約內判定無受 correction 影響；未來 plan AP-7 維持 TI-E1-AP7，owner DA。 |
| 既有 C-23-3／6／9 | 真實 hash evidence 保存、版控外位置、真實 service／規模與實際檔案系統等維持 W-E1-RUN／acceptor；未宣稱驗證。C-23-4 由 DA 裁決並實作；C-23-7 依序寫入本身不構成 finding，狀態誠信仍見 R2-23-01。 |

| NOT VERIFIED | 原因與 required authority／owner |
| --- | --- |
| NV-R2-1：本次 dispatch actual model／effort／sandbox／全程 access／record 回收 hash | 受審 run record 尚無本次 R2 event；不能存取 worktree 外 rollout。**Dispatcher／Orchestrator** 依 Bindings §3.3 在本次 R2 dispatch/binding event 回填並核對；不符不得採為 qualified audit。沒有以 R1 event／qualification 冒充。 |
| NV-R2-2：真實 GPX comparison、roles／holdout hash、landmarks 來源、freeze/readiness、真實輸出位置、服務與效能／持久性 | 沒有私有資料或真實執行授權；本次只用合成資料／替身。Required authority **acceptor**（RB-7、OC-1 §4.2、W-E1-RUN，含 AR-22-1～5 與 G-4～G-13／E2 前提）。正式 E1 Lite **NOT RUN**；不宣稱 GPX 真實性或 familiarity／heuristic 效度。 |
| NV-R2-3：Executor 全部 mutation 原始 logs／工具 | Worklog §10.4 指向 worktree 外 scratchpad，依禁令未讀取；本次只 independently reproduced 五種必要突變，沒有證實其餘全部原始執行主張。Required evidence owner **Executor／Orchestrator**；本次 finding 不依賴該主張。 |
| NV-R2-4：原 GitHub Issue body 的精確 bytes hash | Pack／run record 提供 `20ed0a5f159e02c7f99b291bf00666e510b3f31dcc5f1221506c93d5aa8986f2`，無合法可讀原始 body file，按禁令沒有 GitHub／network 呼叫。使用 pack 全文與 tracked contract 作語義核對，未重算或聲稱 independently verified 原 bytes；required evidence owner **dispatcher／Orchestrator**。 |

後續依治理 §4.4：本次仍有 blocking，交 Orchestrator 派 **exactly one Alternate Independent Review**；不開 R3、不由本 reviewer 修改實作或代行 DA／acceptor。Binding 核對仍由 dispatcher 完成。本 record 不構成 Spec Integration Audit 或 Ticket completion。

Verdict: BLOCKING
