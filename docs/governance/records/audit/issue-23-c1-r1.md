# Issue #23 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E1 v1（`decisions/derivation-spec-e1.md` §4、§5、§6.0、§6.7、§13）及 R-23-1～R-23-18 → Issue #23 |
| Subject | 本專用 worktree 的 detached HEAD `1a0f2443f616aebe86fbb38dbffc0f10ef682fee`；BASE `f9e38347d284bdf01fc4e19a993868052f45a92c`；實作 commit `f9985cc96df3004fe257672ce3bf58927b7cea34` |
| Audit kind | **Ticket independent audit, R1, cycle 1；not a Spec Integration Audit** |
| Role | `primary_reviewer`，Codex；日期 2026-11-19 |
| 結論範圍 | 受審程式、測試、worklog 與適用契約；不是 Ticket completion、SPEC-E1 phase acceptance、12/5 freeze acceptance 或正式 E1 Lite 的結果 |

## 1. Independence 與 model evidence

| Assurance | 本次證據及限制 |
| --- | --- |
| Independent context | 本次為 fresh Codex thread；沒有繼承 Executor 對話、沒有 resume。派工 pack 與 worklog 的主張均視為待查證；由磁碟、git、實際 pytest 與額外合成 probes 獨立判斷。沒有派 subagent。 |
| Verifiable binding | 依 Bindings m3 §3.3，由 dispatcher 核對本 thread 全部 rollout `turn_context` 的 model、effort、sandbox，並把 session、核對結果與本 record SHA-256 寫入 `run/run-20261118-oc1-run3.md` §6 的**本次 #23 R1 dispatch/binding event**。注意：此 HEAD 的 §6 最後一筆是 **事件 61（Executor）**，§5 frontier 第 9 列是「R1 進行中」；尚無本次 R1 的 event number 或已完成的 binding 欄位。不能引用事件 58（#22）或事件 61 當成本次 binding。回收時的核對屬 dispatcher，列為 NV-1；本 reviewer 不存取 worktree 外的 rollout。 |
| Autonomous access | 自主讀取本 worktree 的契約、原始碼、tests、git history/diff，自行跑兩次指定全套測試並建構反例。沒有讀取、列出或搜尋 `data/`、`.env`、憑證或 worktree 外路徑；沒有網路／GitHub 呼叫。 |
| Self-written record | 本 record 由 reviewer 自寫。唯一新增的非忽略檔案是本 record；未修改、stage 或 commit 其他檔案。合成 probes 與 pytest 產物只在允許的 worktree 內 `.venv/tmp`。dispatcher 應依 Bindings §3.3 原樣回收、核對 SHA-256，不改寫結論。 |
| Actual models／diversity | Executor：run record **事件 61** 核對 `claude-opus-5-5`／`high`，182 則模型 assistant 訊息；另 1 則 `<synthetic>` 是 harness 的 API 錯誤訊息。Primary：本 session 是 **Codex**；本 reviewer 沒有本次 dispatcher rollout 核對證據，精確 model／effort 為 NV-1。Bindings 的 qualification/mapping 記載 `gpt-6.1-sol`／`high`，那是預期 mapping，不能冒充本次觀測。**no model diversity claim**。 |

本 record 的技術判斷不依賴尚未回填的 binding；Orchestrator 採為正式 audit evidence 前仍須完成 NV-1。這項限制不是對實作新增的 finding。

## 2. Findings

### R1-23-01 — 封存目錄的禁止寫入未涵蓋全部子命令

- **Severity：Medium；blocking。Owner：#23 Executor。**
- 契約：`decision-20261119-issue22-qda.md:183` 的 **R-23-17** 明定「E1-7 的任何子命令都不寫入、不刪除、不移動封存目錄中的檔案」；`decision-20261119-issue22-qda2.md:139` 重申，沒有把這項義務縮為 `report`。涉及 H-2 的輸出位置邊界。
- 證據：`run_e1.py:287` 的 `_forbidden_places` 只有 frozen_dir、manifest 所在目錄及 experiments/freeze；`pace-geometry` 在 `:562` 用這個集合；`fetch-engine-times` 在 `:688`～`:705` 對 `out_path`、`snapshot_dir` 都只用這個集合，之後交給 `SnapshotStore` 寫快照。只有 `engine-pairs`（`:613`）及非 pace-only 的 `report`（`:913`）另外加入 archive 的 parent。
- 實際合成反例：由既有測試 helpers 完成 ingest → freeze → pace-geometry → E1-6 → engine-pairs，再呼叫 `w.fetch(w.engine(), snapshot_dir=w.archive_dir, out_path=w.archive_dir / 'engine-times.json')`。成功回傳 3 pairs，替身 transport 被呼叫 9 次；原有兩個封存最終檔之外，**新增 3 個 `SN-*.json` 和 `engine-times.json`**。再呼叫 `w.pace_geometry(out_path=w.archive_dir / 'pace-geometry.json')` 也成功，新檔存在、9 pace trips。這是正常合格輸入加上呼叫者提供的輸出位置，沒有竄改任何凍結／封存檔。
- `tests/test_e1_run.py:1511` 雖命名為 `no_subcommand_writes...`，實際只核對 report、engine-pairs，沒有測 pace-geometry 或 fetch 的 out／snapshot-dir。worklog D-23-4 與 R-23-17「全部滿足」的敘述因此超出證據。
- **Required fix：**補齊所有子命令對封存目錄（含其子目錄、解析後的別名）的輸出隔離，尤其 fetch 的快照目錄和時間檔、pace-geometry 的幾何檔；在開 GPX／送請求／寫任何輸出之前拒絕。辨識目錄所需的介面與檢查屬實作 HOW，不能靜默把 R-23-17 改成只有收到 archive 參數才適用。補上合成回歸測試，證明兩個封存最終檔與目錄內容不變，並修正 worklog 的證據對照。不要求修改已閉合的 E1-6。

### R1-23-02 — 已留下輸出時仍宣稱 nothing was written

- **Severity：Medium；blocking。Owner：#23 Executor。**
- 契約：高風險 decision `decision-20261117-high-risk-categories.md:134`（§5，H-3）要求每項結果與**狀態陳述**符合實際 evidence；SPEC-E1 §6.7 將結果與狀態陳述標為 H-3。這裡不是要求 E1-7 繼承 E1-6 的 atomic publication 設計。
- 證據：`run_e1.py:332` 的 `_write_once` 捕捉 writer／讀回的 OSError，卻沒有把「已嘗試建立／寫入輸出」納入 stage；`:191` 的 None stage 固定為 `refused (nothing was written)`。report 在 `:1002`～`:1005` 順序寫三個檔，只對第二、三個附加 `OUTPUT_PARTIAL`，也沒有替換前述否定句。底層 E1-2 `freeze_manifest.py:919`～`:921` 直接以 `xb` 寫入，write/close 失敗可以留下部分檔。
- 實際合成反例：只在記憶體中替換 `fm.write_text_once`，令第 1 個或第 2 個 report 輸出以 `xb` 寫前 10 bytes 後拋 OSError；其餘輸入、運算與 CLI main 都是真實程式。兩次 CLI 都 exit 2、stdout 空，輸出如下：

```text
第 1 檔失敗：
stderr = refused (nothing was written): write_failed: the public results (JSON) could not be written
實際 public files = {e1-results.json: 10 bytes}

第 2 檔失敗：
stderr = refused (nothing was written); some output files may have been written: write_failed: the public results (Markdown) could not be written
實際 public files = {e1-results.json: 39769 bytes, e1-results.md: 10 bytes}
```

- 影響：使用者被告知沒有輸出，實際卻有不完整的最終名稱；write-once 的下一次執行還會因 output_exists 拒絕。第二個訊息同時肯定和否定可能已有輸出。這是具體的失敗狀態誠信問題，不以「非零 exit」消除。
- **Required fix：**區分檢查階段與輸出已嘗試／部分成功階段，使 API/CLI 如實表達可能留下部分或已寫出的檔案；包括首次 writer 失敗及讀回核對失敗，不能在尚無充分證據時聲稱沒有輸出。保持訊息不帶私有值、不覆寫、不自動重試。補上 first/later-write、readback 失敗的合成測試，並核對共用 writer 其他呼叫點的 `no ... file was written` 說法。可以保留順序寫入；不指定 atomic transaction、回滾或修改 E1-2。

### Q-DA-23-1 — pace-geometry 的參考 GPX 與凍結列是否須一致

- **Severity：Medium；non-blocking routing signal；不是 implementation 的 blocking finding。Owner／required authority：Design Authority。**
- 對應 C-23-4。`derivation-spec-e1.md:425` 的 CL-E1-21(2) 只裁決 E1-6 不需重建核對，明寫 E1-7 同類情形不在該列。`run_e1.py:570`～`:591` 從當下 GPX 產生幾何，而 `:936` 的 LOO 用已凍結的列；現有檢查綁定 trip_ids、角色、ingest_version，沒有綁 GPX 內容。相同檔名的 GPX 在重建後變動時，兩者可能描述不同資料。
- **Disposition：route 至 DA**，請就 E1-7 決定現有來源保證是否足夠，或是否須核對，並記錄理由與影響。reviewer 不自行增列 GPX hash／重建需求，也不把 E1-6 的豁免擴張給 E1-7；不另開 audit cycle。依治理 §3.8／orch-default P6，Orchestrator 在完成判定時須引用 DA 對此問題的處置。

## 3. 範圍、指令與實際結果

讀取範圍：root CLAUDE.md、`.claude/agents/gov-primary-reviewer.md`、Bindings m3；生效治理本文 §2.3、§2.4、§3.8、§4.1～§4.7，impl-default v2 §6～§7，orch-default v2.2 §6～§7；OC-1（尤其 AB-10／11／13、§4.2）；SPEC-E1 §4、§5、§6.0、§6.7、§13；派工列出的全部 decision records 中適用於 #23 的條文、高風險 §5；run record 與 #23 worklog；DESIGN §5、§6.1、§6.2；E1-1～E1-6 原始碼／計畫的適用段落、freeze_manifest、ingest 的開檔與選取介面、pace/metrics 契約、routing source/store/snapshot/valhalla/http_transport；新增程式與測試全文及相關既有測試。沒有重新裁決已閉合 Ticket。

| Check／實際指令 | 結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse f9e3834`、`git status --short` | SHA 如檔首；開始及 probes 後 tracked working tree 乾淨。最終只新增本 record（見末段核對）。 |
| `git log --oneline f9e3834..1a0f244` | 依序 f9985cc（實作＋測試）、384ae8f（worklog）、1a0f244（run record）；後兩筆只有 records。 |
| `git diff --stat f9e3834..1a0f244`、`git diff --name-status f9e3834..1a0f244`、`git diff f9e3834..1a0f244 -- experiments/e1_lite/run_e1.py tests/test_e1_run.py`、run record 的 diff | 4 個檔案；兩個實作／測試 diff 都從 /dev/null 新增，分別 1279／1646 行；其餘為 records。實際檔案逐段閱讀，未以摘要代替 source。 |
| `git diff --check f9e3834..1a0f244` | exit 0，沒有輸出。 |
| `python -m pytest -q` | **exit 0；3711 passed in 207.35s (0:03:27)**。 |
| `python -m pytest -q -rxX` | **exit 0；3711 passed in 198.61s (0:03:18)**；無 skip／xfail／xpass 摘要。 |
| `rg -n 'xfail\|skip' tests/`（實際使用 regex `xfail|skip`）＋對 tests 全部 `.py` 的 AST 掃描（skip、skipif、xfail attributes/imports） | rg 只有註解／一般測試名稱的兩處文字；AST matches `[]`。沒有 skip／xfail markers。 |
| inline `python -`：`sys.executable` 與 `PYTEST_DEBUG_TEMPROOT` | Python 為本 worktree 的 `.venv/Scripts/python.exe`，是透過 **PATH 的 python** 啟動；temporary root 為本 worktree `.venv/tmp`，未覆寫。沒有用顯式 .venv interpreter 指令。 |
| inline `python -`：取得 `git ls-files -z`，只在記憶體中計數禁止路徑，不列印其路徑、不開啟其內容 | `.env`／`.key`：0；`data/`／`.gpx`／`.fit`：0。 |
| `Path('experiments/freeze').exists()` | False；未建立該目錄。 |
| 兩個 inline `python -` 合成反例（下述重現方式） | R1-23-01：兩個子命令均可寫進 archive；R1-23-02：first/later writer 失敗時訊息與實際檔案不符。全部 socket 呼叫封鎖，routing 僅替身。 |
| 原始碼／record 的 `Get-Content -Encoding UTF8`、指定明確路徑的 `rg` 與 AST 閱讀 | 核對各 AC、R-23-*、高風險與 concerns，結果見下。初次 PowerShell 預設編碼顯示錯誤後改用 UTF-8 重讀；兩次不存在的檔名 lookup（routing/client.py、誤寫的 orch-default 路徑）失敗，之後讀實際 valhalla.py 與 default-v2.2.md，沒有使用那些失敗結果作證據。 |

受審檔的規則 T SHA-256（自行計算，與 worklog 所述相同）：

```text
run_e1.py       a119ad5b42681fb496243f1e83842d3008c5a5364e35edfb2fc1c52a8986c124
test_e1_run.py  d8296079c11487c8a75a56293f383c515146924d66dabf85c24ea9a1d9f26d79
```

反例使用 `tests/test_e1_run.py` 現有 helpers，經 `python -` 在記憶體 import，沒有從命令列執行 experiments 的腳本。位置為 `.venv/tmp/r1_probe_607ftgem`；GPX 是該 helper 產生的 9 pace／3 holdout／1 excluded，資料不是 E1 Lite 的結果。可重現的核心步驟如下（兩次實際 inline invocation 的等效合併寫法；不需網路）：

```python
import sys, tempfile, socket, contextlib, io
from pathlib import Path
sys.path[:0] = [str(Path('src').resolve()), str(Path('tests').resolve())]
import test_e1_run as t
def deny(*args, **kwargs):
    raise AssertionError('network forbidden')
for name in ('socket', 'create_connection', 'getaddrinfo'):
    setattr(socket, name, deny)
root = Path(tempfile.mkdtemp(prefix='r1_probe_', dir=Path('.venv/tmp').resolve()))
t._build_inputs(root, t.PACE_IDS)
w = t.Workspace(root)
w.chain(through='pairs')
before = set(w.archive_dir.iterdir())
f = w.fetch(w.engine(), snapshot_dir=w.archive_dir,
            out_path=w.archive_dir / 'engine-times.json')
print(sorted(p.name for p in set(w.archive_dir.iterdir()) - before))
w.pace_geometry(out_path=w.archive_dir / 'pace-geometry.json')
w.sha['engine_times'] = f.engine_times_sha256
w.engine_times = w.archive_dir / 'engine-times.json'
w.snapshots = w.archive_dir
writer = t.fm.write_text_once
def partial_failure(path, text):
    with Path(path).open('xb') as stream:
        stream.write(text.encode('utf-8')[:10])
    raise OSError('synthetic write failure')
t.fm.write_text_once = partial_failure
try:
    w.report()
except t.run.RunRefused as error:
    print(t.run.stage_text(error))
    print((w.public_out / t.run.RESULTS_JSON).stat().st_size)
finally:
    t.fm.write_text_once = writer
```

實際另以 `run.main` 呼叫 report、將 repo_root 指向相同 synthetic repo、用新的 public/private 目錄，分別在第 1／2 次 writer 呼叫注入同一錯誤，捕捉 stdout/stderr；結果逐字列於 R1-23-02。注入只作用於本 probe process，未修改 source/tests。

## 4. Acceptance criteria 核對

下列 PASS 指指定的 criterion 與所列測試行為，不代表整張 Ticket closure；R1-23-01、R1-23-02 是另有明確契約依據的 blocking 缺陷。

| AC | 自行核對的 evidence 與判斷 |
| --- | --- |
| (1) 端到端合成整合 | **PASS（合成流程）**。`test_ac1_the_synthetic_chain_from_gpx_to_the_report`（test_e1_run.py:527）真正執行 ingest CLI rebuild（開檔 hook 證明只開 pace）、E1-3、E1-2、pace-geometry、E1-6、engine-pairs、fetch 替身、report；9／3／1，非手寫中間表。兩種比較、all/C1/C2+C3/C2/C3、all/familiar/unfamiliar、AP-7、H1、engine column、未比較原因與趟數、synthetic title/data_origin 都有斷言。`test_ac1_the_command_line_runs_the_four_subcommands` 另經 main；E1-6 的兩個封存最終檔存在。 |
| (2) tamper／user- 拒絕 | **PASS**。`:655` 的 10 tamper cases 包含 manifest、兩表、plan、code 改動及新增、geometry、archive，另含 engine-time/snapshot；停止前 public/private 無輸出、report 無 GPX opens。兩個 user- 測試（`:666`、`:678`）覆蓋清單指向 user- 及研究檔中放 user table；FM-8 的 exact code file 集合／逐檔 hash 經 E1-2。R-23-3 的 T/B 換行規則另有測試，不能把純 CRLF 改存的 T 檔當作 tamper。 |
| (3) byte-identical rerun | **PASS**。`:722` 同輸入、不同 public/private 目錄，JSON／Markdown（及私有明細）bytes 和 digests 相同；`:734` 已有輸出不覆寫。report 不使用執行當下時間；created_at 取 manifest。 |
| (4) public privacy／provenance／說明 | **PASS（正常有效產物）**。`:755` 同查 JSON/Markdown 不含 trip IDs、座標值/keys、GPX/私有檔名/路徑、地標順序，日期只容許 manifest created_at；包含 manifest_id、T hash、archive B hash、實際使用的 snapshot_ids 及 AP-12 notes。`:787` 私有明細含逐趟資料，兩目錄互異且不互包；`:796` 檢查 report 的禁止輸出位置。這些正常輸出測試不覆蓋 R1-23-01 的其他子命令，也不覆蓋 R1-23-02 的失敗狀態。 |
| (5) pace-only GPX isolation | **PASS**。`:815` open audit hook、read_gpx spy、stat/lstat spy 證明只開指定 pace，非 pace 不開也不 stat；來源經 ingest 三介面，所有要求 trip_id 都必須是 pace。`:840` 核對 CLI/API 無 holdout GPX 參數；report/engine-pairs/fetch 無 GPX 參數。AST 和子程序 import 檢查沒有 holdout_eval/cr01 import。 |
| (6) routing 邊界 | **PASS（指定的請求／端點條件）**。`:902` payload 位置只有兩個地標，trace_attributes 只送引擎自己的 shape，status 為空物件；`:966` 31 pairs 在任何 transport call 前停止；`:975` 30 pairs 各一次、500 不重試；`:991` 逾時類 transport error 不重試。`:1005` API/CLI 無 endpoint/URL 參數且 AST 無 env 讀取，`:1028` 9 種 env 值下所有 URL 仍是 VALHALLA_ENDPOINT。實際 client 建構未傳 endpoint；routing 的 normal mode/reuse、one_way 與不可變 snapshot store 介面亦已讀。全部測試使用 transport double；真實服務 NOT RUN。 |
| (7) stdout | **PASS**。四個 main 的每一行均斷言只含標籤加 count／64 hex SHA-256，stderr 空；拒絕與 argparse 錯誤的 stdout 無私有值，未知值不 echo。R1-23-02 在 stderr，仍屬另行適用的 H-3 狀態義務。 |

## 5. R-23-1～R-23-18 核對

| 條款 | 結果與 evidence |
| --- | --- |
| 1 | **PASS**。`_verify_freeze` 使用 E1-2；loaded.sha256 為 T；幾何、archive、landmarks、snapshot 使用 E1-2 的 B functions。沒有另造 hash 規則。 |
| 2 | **PASS**。`_json_bytes`/`_text_bytes` 統一 UTF-8 LF、sort_keys、allow_nan=False；公開兩格式及私有 geometry/details 寫入一次。 |
| 3 | **PASS**。`:696` plan/code/manifest 改 CRLF 仍產生 byte-identical public tables；`:713` geometry/archive 改 CRLF 即停止。 |
| 4 | **PASS**。研究 header/categories/derived_rows 只用 `verify_freeze` 回傳；沒有二次讀取兩表自行解析。 |
| 5 | **PASS（E1-7 自行解析的 JSON）**。`_strict_json` 統一 `parse_strict_json`；`:1112` 對 geometry/archive/pairs/engine-times 的 1e999 拒絕，landmarks/trip manifest 另有 duplicate/BOM/非有限案例。snapshot 透過 SPEC-R1 的 SnapshotStore 原有 parser/validation 讀取並驗 B hash；沒有改 routing module。 |
| 6 | **PASS**。凍結清單只經 E1-2；run_e1.py 檔名符合 FG-8；合成 freeze 經 E1-3，否定測試為觸發 user-/hash 不符而明確改寫輸入。CL-E1-7 的封閉語法不被繞過。 |
| 7 | **PASS**。`:1158` 注入 E1-4 domain error 後 report 在任何輸出前停止、不改列未比較；正常流程直接呼叫 metrics/geometry，錯誤由 guard 回報固定型別，未洩漏原訊息。 |
| 8 | **PASS**。`:1182`／`:1209` AP-7 mark/note 取 E1-4，只在 pace×loo_rule 標 by_construction；default 帶預設值／少於 8 折／非由資料導出說明，兩資料集使用 verified header。沒有把最多兩趟寫成保證。 |
| 9 | **PASS**。`:1230` spy 證明 verified rows、header trip_ids、min_segments=30；coeff/basis 由同一表頭。沒有可調相關 CLI／env，公開摘要等於 E1-4。 |
| 10 | **PASS**。兩分支的 AP-7 notes 以 ID 引用 E1-AP-v1、CL-E1-9，說明選取條件不保證計數；沒有寫 plan path/date。 |
| 11 | **PASS**。9 trips 的 loo_rule 與 7 trips 的 default 研究表均由 E1-3 實際產生；AC(1) 落在 loo_rule；default 用 pace-only。 |
| 12、13 | **PASS**。`:1131` pace-geometry null familiarity 不寫幾何；`:1140` geometry/archive null/缺漏/未知 label 在任何 report output 前停止，不造第三層。 |
| 14 | **PASS**。`:1262` 2 trips/3 segments 只有 counts，`:1270` 3 trips 有按段手算 MAPE/signed error；`:1285`～`:1323` error/mismatch 同時不進 engine 和 M1，report 正常鏈也有三趟可比較格。只有 dataset×time definition；描述引用 CL-E1-15。 |
| 15、16 | **PASS**。兩個讀 landmarks 的子命令先 verify_landmarks_file、再對同 bytes 核 B hash/strict parse；CL-E1-18 的 28 類否定例在開 GPX／request／output 前拒絕；端點、整數、順序不變測試通過。`run_e1` 不 import holdout_eval/cr01（AST＋fresh subprocess），source 不寫進輸出。 |
| 17 | **FAIL：R1-23-01**。archive format 及 binding 檢查通過，opened record 不是 archive，report 不需要 opened/partial 檔；但全部子命令不寫封存目錄的要求沒有成立。 |
| 18 | **PASS**。三個 surrogate 拒絕例包含 name 高/低代理及 source，兩子命令皆在任何副作用前拒絕；paired escapes/non-ASCII 接受，與 E1-6 相同案例。 |

CL-E1-1～23 其餘主要約束：1～7 的 normalization／shape／finite JSON／封閉字串經 E1-2 和上述輸入檢查；8 domain errors不改記；9～10 AP-7 已列；11～14 manifest_id/plan_id/合成 freeze 位置由 E1-3 生產者和 E1-2 綁定，未改閉合實作；15～18 熟悉度與地標已列；19～23 封存／opened／partial 邊界與不匯入 E1-6 已核對，publication 演算法仍屬 E1-6，不任意移植到 E1-7。IS-6 的 E2 前提及真實解封授權不因本次測試解除。

## 6. E-1～E-7 與 H-1／H-2／H-3 最低核對

| Evidence requirement | 判斷 |
| --- | --- |
| E-1 | Worklog §6 有原全套 3711 passed 的完整進度/結尾輸出；本 reviewer 另跑兩次指定指令且均 3711 passed。無 skip/xfail markers。 |
| E-2 | Worklog 的 AC/R 對照表存在；上述逐條獨立核對。**R-23-17 的覆蓋主張不足**，見 R1-23-01；全套綠燈不取代反例。 |
| E-3 | 新測試內的 GPX 產生器、0N/0E 附近鋸齒、2000 年佔位時間、虛構 IDs/地標/道路/版本可追溯到 helper；沒有真實 ride data，沒有嘗試碰撞真實 holdout hash；diff 只有兩個新 source/test 及 records。沒有憑證值或真實軌跡新增。 |
| E-4 | test_e1_run 的 autouse fixture 封鎖 socket/socket.create_connection/getaddrinfo；routing 回覆由 FakeEngine/Recorder，CLI 替換唯一真實 transport。額外 probes 同樣封鎖三入口；沒有任何 real routing/network call。 |
| E-5 | 未修改既有 tests；全套包含 test_integration_b1.py/test_integration_r1.py，全數通過。 |
| E-6 | Worklog 記有 H-1/H-2/H-3 self-verification，沒有冒稱 audit；reviewer 的獨立核對見下表。48 種 mutation 的外部原始 evidence 不在 worktree，未以該主張取代本次 checks（NV-4）。 |
| E-7 | 逐讀 module notes、public rendering、metrics 的 AP-7/H1 notes、worklog，及執行 wording tests；沒有把保守估計稱為 percentile/coverage 保證、沒有聲稱 personal pace 或 engine 比 Google Maps 準、沒有把 heuristic thresholds 寫為已驗證，沒有把 C2/Spike/合成值寫成 E1 Lite 結果。H-3 仍有另見 R1-23-02 的失敗狀態問題。 |

| 高風險類別 | 最低核對結論 |
| --- | --- |
| **H-1** | 新 diff/source/records 未見憑證值；git 追蹤 .env/.key 數 0。錯誤僅固定 rule/type，不印任意 header/payload/value；argparse 也不 echo。CLI 無 endpoint/config URL，程式不讀 env，client 預設常數，env 反例測試通過；所讀 http_transport 不走 proxy/redirect、固定 timeout、無 retry。RE-4 上限 30 pairs 在 request 前檢查。沒有付費 API 呼叫；未將它解讀成新的付費額度。真實服務行為 NV-3。 |
| **H-2** | 禁止 tracked data/GPX/FIT/key/env 計數全 0，合成來源可追溯。ingest/geometry 的隱私裁切使用 frozen IngestParams（現有 test_trim_removes_the_requested_distance_from_both_ends、test_trimmed_track_is_the_track_build_rows_cuts_into_segments 等均通過）；E1-7 不外送 GPX/子軌跡，只用兩個 landmarks 代換位置，body 與 service-own shape 有測試；正常 public tables 僅彙總，私有明細分目錄。**輸出位置的封存隔離 FAIL（R1-23-01）**。沒有證據顯示實際私有資料外洩；沒有取得任何私有資料來查證。 |
| **H-3** | 凍結檢查先於 pace GPX；非 E1-6 沒有 holdout GPX 入口，report 不開 GPX、不網路；synthetic 產物都標題/data_origin 明示，未執行部分 NOT RUN。AP-7 branch 標示、AP-9、小格、AP-10 的開發數字/污染說明、H1 只 pace 等均有執行 evidence。**失敗狀態陳述 FAIL（R1-23-02）**。真實 G-4～G-13 及正式 E1 不記 PASS；thresholds 只是事前啟發式，效度未驗證。 |

## 7. Executor concerns C-23-1～C-23-9

| Concern | 獨立判斷／處置／owner |
| --- | --- |
| C-23-1 routing 額外 imports | **本次視為契約內 HOW，沒有新 design requirement。** DD-E1-2 限定使用目的 RE-4/RE-5，沒有像 IS-4 那樣明訂封閉的「不得匯入」清單。EngineRouteRequest、ValhallaClient 是 get_route normal-mode 的既有參數型別/依賴；AdoptedRoute/RouteFailure 為回傳型別；http_transport 只在 fetch 的 CLI 分支 import 以實現明訂的真實 transport 邊界。用途沒有擴張，也沒有 oracle import 限制。owner Executor；無需為這些名稱另裁決。 |
| C-23-2 --no-engine-times | **契約內 HOW。** AP-12 明訂未執行部分 NOT RUN；分析計畫與 SPEC-E1 §5 順序先有 report --pace-only，取得真實 engine times 在之後。此選項須明確二選一，不偽造值或把 engine 標為已比較；有 engine 的完整 AC(1) 仍實際測到。不是免除完整報告／正式執行的驗收。owner Executor；本次不要求 DA。 |
| C-23-3 expected hashes 的保存 | 前一步 stdout hash 由呼叫者明確傳入，這是既有 hash 綁定的 HOW；真實執行的證據保存由 acceptor 的 W-E1-RUN 紀錄承擔（NV-2）。不另增 gate。 |
| C-23-4 GPX／凍結列一致性 | **Q-DA-23-1**；CL-E1-21 明確未裁決 E1-7 的同類情形，required authority DA。不能自行新增核對，亦不能宣稱來源一致性已證實。 |
| C-23-5 engine 分層 | **依現有 CL-E1-17(3)／R-23-14，當前實作符合。** 它明訂 dataset×time definition，且不得自行增加 groups/familiarity/MAE。DESIGN 的兩種整趟比較已有規定的分層；本次未發現必須覆寫該 CL 的證據。若要改 engine 分層是 DA 的新設計工作；不是本次 finding。 |
| C-23-6 版控外保證 | 真實的私有輸出／snapshots 目錄位置由 W-E1-RUN 指定並確認，不能以合成暫存目錄通過取代（NV-2/3，owner acceptor）。契約沒有要求為此呼叫 git；但這也**不豁免 R-23-17 的封存目錄禁寫**，見 R1-23-01。 |
| C-23-7 三個輸出依序寫 | 沒有把 E1-6 的 CL-E1-22 atomic publication 擴張為 E1-7 AC；**順序寫入本身不是 finding**。然而現有訊息不只警告 partial，還聲稱 nothing written，首次失敗甚至無 partial 警告，故 **R1-23-02 blocking**。owner Executor。 |
| C-23-8 未來 plan 版本的 AP-7 文字 | 現在 R-23-10 明訂引用 E1-AP-v1/CL-E1-9，現況符合；未來計畫改版隨 TI-E1-AP7 由 DA 處理，不預先實作，也不宣稱未來版已適用。Disposition：維持原 tracked item；owner DA。 |
| C-23-9 真實規模／service／檔案系統 | **NOT VERIFIED／正式 E1 NOT RUN**，所需 authority acceptor（NV-2/3）。合成 nt filesystem/transport 成功不代表真實執行證據。 |

## 8. NOT VERIFIED 與後續 authority

| ID | 未驗證項、原因與 required authority |
| --- | --- |
| NV-1 | **本次 dispatch 的精確 model/effort/sandbox、全部 turn 的 binding/access 核對及回收 hash。** 本受審 HEAD 未包含該 event，不能讀 worktree 外 rollout。Required authority／owner：**dispatcher（Orchestrator）**，依 Bindings §3.3 回收本 record 時追加本次 R1 event；有效 mapping 不符不得把本 record 當作 qualified formal audit。沒有把過去 qualification 或 Executor event 當本次實際 model 證據。 |
| NV-2 | **私有資料事實及真實 freeze/readiness。** 真實 roles/16 pace/4 holdout/排除、holdout hash 對應、GPX 內容、私有地標及來源、資料範圍、回歸檢查、真實研究表/manifest/commit 與版控外位置均未讀取，G-4～G-13 不由 synthetic Ticket 滿足。Required authority：**acceptor**（RB-7、OC-1 §4.2；含 AR-22-1～5、E2 archive 前提）。 |
| NV-3 | **真實 E1 Lite、真實 routing response、真實規模效能與實際營運目錄故障/持久性。** 本次無網路、無正式資料，沒有任何 E1 Lite 數字，也沒有驗證 heuristic threshold 效度。Required authority：**acceptor**（W-E1-RUN、SPEC-R1 NV-1）；正式 E1 **NOT RUN**。 |
| NV-4 | **Executor 的 48 mutations 原始工具／原始輸出。** 依 worklog 位於本 worktree 外的 session scratchpad，未存取、未重跑；本次只驗證受審 tests 和獨立 probes，不宣稱獨立證實 48/48。Required evidence owner：Executor／Orchestrator；若要作 gate evidence，由其提供可合法讀取的原始證據；本次 verdict 不依賴此項。 |
| NV-5 | **原 Issue body bytes 的 SHA-256。** pack 與 run record §4 提供同一 `20ed0a5f159e02c7f99b291bf00666e510b3f31dcc5f1221506c93d5aa8986f2`；沒有 scratchpad 原始 body file，依禁令未呼叫 GitHub。曾從當前 derivation §6.0/§6.7 加引用行重建 LF 字串，得到 `13450bf5a12c34ebf63da613609d496f799c6011acf38dfaa7a9d629db0e688e`，調整段落末端換行亦未得到原 hash；**這不能證明原 Issue 被修改，也不記為 finding**。原始位元組一致性 required evidence owner：dispatcher（Orchestrator）；本次使用 pack 明示的 Issue 全文及實際契約條文作語義核對。 |

後續：由 Orchestrator 回收本 record、核對 NV-1；R1-23-01／02 交 #23 Executor targeted correction，Q-DA-23-1 交 DA。修正後依既有流程 R2 scoped closure review；不由本 reviewer 修改實作、不啟動 SIA、不裁決真實資料授權。

最終檔案與限制核對：reviewer 只建立本 audit record；未 stage/commit；沒有讀取 worktree 外 repo／資料／憑證，沒有執行真實 experiments、網路或 GitHub 呼叫。測試與 probes 的全部數字只是合成程式行為 evidence，不是 E1 Lite 的結果。

Verdict: BLOCKING
