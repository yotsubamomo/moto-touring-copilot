# Issue #22 — cycle 1 / R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E1 v1（`derivation-spec-e1.md` §4、§5、§6.0、§6.6、§13）與下列 DA records → Issue #22（E1-6） |
| Subject | 此專用 worktree 的 detached HEAD `e622df732ed40b10c07d70d1436be59f1cedb225`；BASE `46524b60fb2f8a69082875f034e003ddc52abffa` |
| Audit kind | **Ticket independent audit, R1, cycle 1；not a Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 日期 | 2026-11-19 |
| 範圍 | 完整審查 #22 的實作、測試、worklog、適用 invariants、H-2／H-3 與 acceptance evidence；不作 Ticket completion、phase acceptance 或真實解封的決定 |

## 1. Assurance 與派工證據

### (a) Context independence 的四項 properties

1. **Independent context。** 本次是 fresh Codex thread 的 R1；沒有繼承 Executor 對話、推理或先前 reviewer context。派工 pack 只提供待審 subject、契約與 evidence 入口；worklog 的結論均當作待驗證主張。判斷來自自主讀檔、git 差異、兩次全套 pytest 與額外 fault injection。
2. **Verifiable binding。** 依 `docs/governance/project-bindings.md` §3.3，由 dispatcher 在回收本 record 前核對本次 rollout 的全部 `turn_context`（實際 model、effort、sandbox）、存取範圍及 self-written record，將結果記入 `docs/governance/records/run/run-20261118-oc1-run3.md` §6 **本次 #22 R1 派工／binding 事件**。此受審 HEAD 的事件表目前只到事件 48（實作修正），尚無本次 R1 的 binding 欄位；故不能杜撰事件號或宣稱已見核對完成，見 NV-1。事件 46、47、48 分別是 Executor、DA、Executor correction，不能代替本次 binding。這是既定派工機制中由 dispatcher 完成的核對，不由 reviewer 讀取 worktree 外的 rollout 自證。
3. **Autonomous access。** 自行取得本 worktree 的原始碼、完整新增檔、相關既有模組、git 歷史與差異；未將 coverage 限於 Executor 的摘要。未讀取任何 worktree 外檔案、私有資料或憑證，也未呼叫網路／GitHub。
4. **Self-written record。** 本 record 由本 reviewer 自行寫入指定路徑；沒有委派 subagent，沒有修改實作、測試、契約或其他 record，沒有 stage／commit。dispatcher 須依 Bindings §3.3 原樣回收並核對 SHA-256，不得改寫。最終 git 狀態核對見 §3。

### (b) 實際 models 與 model diversity

| Assignment | 可引用的證據與陳述 |
| --- | --- |
| Executor | run record §6 事件 46、48：agentId `a8b81ab96546ec8aa`，`gov-executor`，dispatcher 記錄全程觀測集合只有 (`claude-opus-5-5`, `high`) |
| Primary | 本 reviewer 是 **Codex**；精確的實際 model／effort／sandbox 由 dispatcher 依上列本次派工事件核對。Bindings 的 qualification model 或其他 Ticket 的觀測不代替本次證據 |

**no model diversity claim**：目前受審版本尚無本次 Primary 的 dispatcher binding evidence；不由產品名稱推斷或宣稱 model diversity。independence 與 diversity 分開陳述；NV-1 完成前，Orchestrator 不得把本 record 當成已通過 binding gate 的正式產出。

## 2. 契約、subject 與自主閱讀範圍

直接核對 `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3，以及生效 package 的 `Minimal_Operational_Governance_v2.2_Candidate.md` §2.3、§3.8、§4.1–§4.7、`references/implementation-profiles/default-v2.md` §6–§7 與 `references/orchestrator-contracts/default-v2.2.md`。紀錄的最後一行採用本次派工明確指定的 `Verdict: ...` 格式。

契約閱讀涵蓋 OC-1 AB-10、AB-11、AB-13、§4.2；SPEC-E1 的 IS-1–IS-7、FM-1–FM-8、AP-8、RE-1–RE-3／RE-6、G-10／G-13、§6.0 E-1–E-7、§6.6 全部與 §13 CL-E1-1–CL-E1-21；`DESIGN.md` §5、§6.2。以下 decision records 都在 `docs/governance/records/decisions/`，按其適用條文核對：

- `decision-20261118-issue17-c171.md`：R-22-1–R-22-3、規則 T／B。
- `decision-20261118-issue18-c181.md`：R-22-4、VerifiedFreeze。
- `decision-20261119-issue18-qda.md`：R-22-5、非有限數與嚴格解析。
- `decision-20261119-issue18-qda1-escalated.md`：R-22-6、FG 語法與清單入口。
- `decision-20261119-issue19-qda.md`、`decision-20261119-issue19-c196.md`：CL-E1-11–14，#22 沒有新增要求；合成清單仍由 E1-3 產生，archive 的 ID 取自核對過的內容。
- `decision-20261119-issue21-qda.md`：CL-E1-15–17、R-22-7。
- `decision-20261119-issue22-qda.md`：CL-E1-18–21、R-22-8–R-22-13、AR-22-1–AR-22-5。
- `decision-20261117-high-risk-categories.md`：H-2／H-3 定義與 §5 最低核對範圍。

原始碼與 evidence：完整閱讀 `experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py`、`docs/governance/records/worklog/issue-22.md`；核對 `freeze_manifest.py` 的嚴格解析、hash、核對順序、回傳值與 write-once 實作，`freeze.py` 的合成凍結入口與地標／計畫來源，`geometry.py` 的 trimming、overlap、landmark passes、segment selection／rows 與 `metrics.py` 的匯入及相關呼叫。另讀 `ingest` 的 `IngestParams`、`build_rows`、`read_gpx`、name/link/short-name checks、`tests/conftest.py`、`pyproject.toml`。上述既有模組只讀。

Issue 原文以本次 pack 提供者為準；run record §4 的 Issue #22 body hash 為 `0ceb5ac5d71a4777ff54334aeb95a2e4943793a2c2c621512f007f3bddaa83f0`，與 pack 相同。沒有查詢 GitHub；原始 body 檔 bytes 的獨立重算見 NV-4。

`git log --oneline 46524b6..e622df7` 核對到實作 commits `f81e7be`、`ebf86b2`、worklog commits `212c898`、`a7f414d`、DA commit `4700108` 及其他 record-only commits。`git diff 46524b6..e622df7` 的六個路徑只有新增實作／測試與 governance records；`git diff --numstat` 為 248/0、9/0、4/1、357/0、572/0、1263/0。核對兩個實作版本間的 diff 及 records delta，沒有更動 closed modules、既有其他測試、DESIGN 或 frozen baselines。新增實作／測試的完整內容亦直接從磁碟閱讀。

## 3. 實際執行的檢查

所有命令均在此 worktree 執行，Python 使用 PATH 上的 `python`，未指定其他 checkout 或 Python executable。未變更 `PYTEST_DEBUG_TEMPROOT`。

| 檢查／命令 | 實際結果 |
| --- | --- |
| `git status --short`、`git rev-parse HEAD`、`git rev-parse 46524b6` | 開始時乾淨；HEAD／BASE 等於檔首 SHAs |
| `git log --oneline 46524b6..e622df7`；`git diff --stat`／`--name-status`／`--numstat 46524b6..e622df7`；上述 records 與實作修正的 `git diff` | 變更範圍如 §2，無額外產品變更 |
| `git diff --check 46524b6..e622df7` | 無輸出，exit 0 |
| 以 `python -c` 比較 `sys.executable` 及 `PYTEST_DEBUG_TEMPROOT` 的 resolved path 是否位於 cwd | `python_inside_worktree=True`；`pytest_temp_inside_worktree=True` |
| `python -m pytest -q` | **3564 passed in 75.21s (0:01:15)**，exit 0 |
| `python -m pytest -q -rxX` | **3564 passed in 69.01s (0:01:09)**，exit 0；無 xfail／xpass／skip 摘要 |
| `rg -n -i 'xfail\|pytest\.skip\|pytest\.mark\.skip\|skipif\|unittest\.skip\|SkipTest' tests/`（實際以 regex alternation 搜尋）；另 `rg -n '\b(xfail\|skip\|skipif)\b' tests/`（同） | 兩者無命中，exit 1；tests/ 無這些標記 |
| `git ls-files -- '*.gpx' '*.fit' '*.key' '.env'` | 無輸出 |
| `python -` 讀取 `git ls-files --cached -z` 的記憶體內結果，只印 release-gate pattern 的計數 | `private_data_index_entries=0`、`gpx_fit_index_entries=0`、`credential_index_entries=0`；沒有列出或開啟私有目錄／憑證 |
| `Path('experiments/freeze').exists()` | `False`；未建立該目錄 |
| 明確檔案路徑的 `Get-Content -Encoding UTF8`、`rg -n` 與分段閱讀 | 覆蓋 §2；沒有從 repo root 作遞迴內容搜尋 |
| Reviewer 額外七種 preflight probes（下述） | 全部 PASS：每例 `read_gpx=0`、GPX `open=0`、archive／opened record 不存在 |
| Reviewer 寫入中途 ENOSPC probe（§4 重現命令） | **重現 R1-22-01**：exit code 2，opened record 存在，archive 殘留 128 bytes 且不是有效 JSON |

七種額外 probes 透過 `@' ... '@ | python -` 在記憶體載入既有 test helpers，以其 `base.__wrapped__`／E1-3 產生全新的合成工作區，再逐例複製。案例是：FM-3 header 值與清單不符；衍生表含非 pace 列；衍生列 ingest_version 不符；header trip set 不符；FM-6 缺檔；pace 項目名稱大小寫不等於實際列名；trip manifest 帶 BOM。修改表內容的案例同步更新其規則 B hash，避免僅測到 byte hash mismatch。各例呼叫既有 `refused()`，同時使用 audit hook 與替換的 `read_gpx` 計數器，斷言 before_gpx、兩個輸出檔不存在與訊息不含私有值。實際輸出依序是 `header_fm3`、`derived_nonpace`、`derived_ingest`、`header_trip_set`、`code_missing`、`pace_exact_name`、`trip_bom`，每例皆 `PASS; read_gpx=0; GPX open=0; archive/opened absent`。

所有 probe 的輸入／輸出都在 worktree 的 `.venv/tmp/r1-22-*` 暫存目錄，由現有 helper 公式生成；未儲存額外 reviewer script、未更動 tracked 檔案。合成暫存資料不構成 E1 Lite 結果。

## 4. Finding

### R1-22-01 — 封存寫入中途失敗會留下部分 archive，CLI 卻宣稱沒有寫出

- **Severity：Medium；blocking。** 明確違反 accepted contract 的失敗語義，故為 blocking；不是要求新增任意 durability／斷電保證。
- **契約：** `decision-20261119-issue22-qda.md:108`、`:109` 的 CL-E1-19 §2.3(3)–(4)，以及 `:134` 的 R-22-11(d)：archive 寫入失敗亦在範圍內，不能留下部分封存檔；opened record 存在、archive 不存在，CLI 如實回報。SPEC-E1 §13 CL-E1-19(4)、IS-5／FM-8 同適用。
- **實作證據：** `experiments/e1_lite/holdout_eval.py:485` 直接對最終 archive 路徑呼叫 `fm.write_text_once`；`:486`–`:487` 捕捉 OSError 後只轉成 `write_failed`。`src/moto_copilot/contracts/freeze_manifest.py:919`–`:920` 直接以 `xb` 建立該路徑並寫入 bytes；對已寫入部分內容後拋錯沒有原子發布保證。`holdout_eval.py:545` 的固定文字仍稱 `no archive was written`。
- **測試缺口：** `tests/test_e1_holdout_eval.py:977`–`:985` 的 `_archive_write_failure` 在呼叫真正 writer 之前即拋 OSError，沒有涵蓋建立檔案並寫入部分 bytes 後失敗；因此 `test_r22_11d_...` 的綠燈無法證明此分支的 archive 不存在。
- **獨立重現：** 保留 E1-2 writer 原樣，只替換最底層 archive file handle，使其寫入 128 bytes、flush 後拋合成 ENOSPC。所有 GPX 與凍結資料都由既有合成 helper／E1-3 建立，沒有用真實資料，也沒有執行 experiments 腳本入口。

可重現命令（PowerShell，repo 根目錄）：

```powershell
@'
import sys, tempfile, shutil, errno, io
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout, redirect_stderr
sys.path.insert(0, str(Path('src').resolve()))
sys.path.insert(0, str(Path('tests').resolve()))
import test_e1_holdout_eval as t
root = Path(tempfile.mkdtemp(prefix='r1-22-write-fault-',
                           dir=Path('.venv/tmp').resolve()))
class Factory:
    def mktemp(self, name):
        p = root / name
        p.mkdir()
        return p
base = t.base.__wrapped__(Factory())
shutil.copytree(base, root / 'case')
ws = t.Workspace(root / 'case')
real_open = Path.open
class FailAfterPrefix:
    def __init__(self, handle): self.handle = handle
    def __enter__(self): return self
    def __exit__(self, *args): return self.handle.__exit__(*args)
    def write(self, data):
        self.handle.write(data[:128])
        self.handle.flush()
        raise OSError(errno.ENOSPC, 'synthetic disk full')
def open_with_fault(path, *args, **kwargs):
    handle = real_open(path, *args, **kwargs)
    if path == ws.archive and args and args[0] == 'xb':
        return FailAfterPrefix(handle)
    return handle
def evaluate_in_workspace(**kwargs):
    return t.REAL_EVALUATE(**{**ws.kwargs(), **kwargs})
out, err = io.StringIO(), io.StringIO()
with patch.object(Path, 'open', open_with_fault), \
     patch.object(t.he, 'evaluate', evaluate_in_workspace):
    with redirect_stdout(out), redirect_stderr(err):
        rc = t.he.main(ws.argv())
print('exit_code:', rc)
print('stdout_empty:', not out.getvalue())
print('stderr:', err.getvalue().strip())
print('opened_record_exists:', ws.opened_record.exists())
print('archive_exists:', ws.archive.exists())
print('archive_size:', ws.archive.stat().st_size)
try:
    t.fm.parse_strict_json(ws.archive.read_bytes())
    print('archive_strict_json: valid')
except ValueError:
    print('archive_strict_json: INVALID')
'@ | python -
```

本次實際執行的結果：

```text
exit_code: 2
stdout_empty: True
stderr: failed after opening holdout GPX files (no archive was written; the opened record stays in the archive folder): holdout evaluation refused (write_failed): the archive could not be created
opened_record_exists: True
archive_exists: True
archive_size: 128
archive_strict_json: INVALID
```

**影響與界線。** 最終 archive 路徑存在但內容不完整，與失敗宣告及 R-22-11(d) 不同；opened record 仍在，並沒有因此打開未授權的重跑路徑。這不是「已實際外洩」的 finding，重現資料完全合成；不主張真實磁碟已發生 ENOSPC，也不要求讀取真實行程。

**Required fix／owner：#22 Executor。** 補齊 archive 在建立後、write／flush／close 失敗的處理與測試，使最終可見狀態和 accepted failure contract 一致；測試必須經過真正的 writer，在部分 bytes 已寫入後故障，核對 opened record 保留、最終 archive 狀態、CLI 陳述，以及同參數 API／CLI 重跑的 GPX 計數為 0。不可只改訊息而忽略「不寫出部分封存檔」，也不能以刪除 opened record、自動重跑或覆寫既有 archive 修正。

此 record 不選定發布／儲存方案，也不授權修改已結案的 E1-2。若 `write_text_once` 的既有語義與 CL-E1-19「不刪除、移動或改寫」使修正需要超出 #22 的範圍，**required authority = Design Authority**，先協調契約／HOW／允許修改範圍；不得由 Executor 自行放寬要求。真實資料已解封後的任何處置仍屬 AR-22-1–AR-22-5，與本次合成 rework 分開。

其他 blocking findings：無。新的 non-blocking findings：無。

## 5. AC(1)–AC(7) 的獨立核對

下列測試都包含在兩次 `3564 passed` 中；不是只引用 worklog 的 PASS。

| AC | 原始碼、測試與判定 |
| --- | --- |
| (1) 合成執行、IS-5 全欄位、契約 1、role | `test_ac1_a_synthetic_run_writes_the_archive_with_every_is5_field` 核對封閉頂層鍵、hash、版本、holdout count/hash、時間、來源；`test_ac1_the_holdout_rows_pass_contract_1_private_public_and_pair` 核對私有／公開／pair 三個 validators、所有 role=holdout 且列等於 frozen IngestParams 的 build_rows；`test_ac1_familiarity_and_segments_are_e1_5_results_against_the_pace_trips` 核對 overlap、公開 RE-6 列與 subtrack points；另有無地標與 route_id 測試。**正常流程符合。** |
| (2) 所有拒絕先於 GPX | `evaluate:433`–`:447` 全部檢查先於 reference GPX；`FREEZE_TAMPERING`、`TRIP_MANIFEST_CASES`、ingest version、count/hash、intersection、pace-role、archive exists、名稱、subfolder、missing file、真 hard link、symlink/reparse/directory metadata doubles、8.3／別名案例均核對。`refused:328` 同時清空並檢查 audit hook 的 GPX open events 與 read_gpx calls=0，且兩個輸出不存在／既有 bytes 不變。加上 §3 七種 probes。**符合。** |
| (3) excluded／其他角色不 open／stat | `_check_entries:321` 起只比較未開啟項目的 source 文字，對 selected entries 查 short name／lstat；`test_ac3_excluded_and_other_entries_are_never_opened_or_stat_ed` 觀察 os.stat、os.lstat、short_name、audit open、read_gpx；包含表外 pace。開檔順序恰為 table pace 後 holdout，每檔一次。`test_ac3_only_the_research_tables_pace_trips_are_references` 核對 AP-8 reference 集合。**符合。** |
| (4) 第二次拒絕、first archive 不變 | `test_ac4_a_second_run_is_refused_before_any_gpx_and_the_archive_is_unchanged`、CLI second-run test 與競爭建立 archive 的測試；既有 bytes 不變、GPX=0。**符合既有輸出與重跑防護；不抵銷 R1-22-01。** |
| (5) builders 不 import／call、凍結檔不變 | AST 測試核對本模組無四個 builders／直接 pace／metrics import；`_replace_builders:1067` 依物件 identity 掃所有 sys.modules namespaces，執行期測試在五處核對綁定數，且獨立 called list 為空，可捕捉被 except 吞掉的呼叫。snapshot test 核對所有既有 bytes 不變，僅多 archive 與 opened record。**依 CL-E1-20 符合。** |
| (6) stdout／errors、輸出位置 | 正常 stdout 精確三行：兩個 count、規則 B archive SHA-256；CLI refusals、GPX／contract errors 與五類 argparse errors 均不回顯 trip_id、座標、時間、檔名、路徑。`_SafeArgumentParser` 使用固定 prog 並只回報已知 options；一般 exception 不印 error.message。輸出目錄必須已存在且避開 frozen／manifest directories 與 experiments/freeze；snapshot 只有兩個新檔。**隱私與位置符合；部分寫入的錯誤狀態宣告不符，見 R1-22-01。** |
| (7) data_origin 由 manifest 帶入 | `test_ac7_data_origin_comes_from_the_manifest` 使用互相獨立的合成 workspace，核對 synthetic 與僅為測試改標 real 的 manifest → opened/archive/title；沒有以刪除 archive 重跑。**符合。** |

## 6. DA 要求、IS 與 concerns

| 要求 | 獨立核對結果 |
| --- | --- |
| R-22-1 | `read_manifest` 回傳規則 T hash → common → opened/archive；`_json_text` 使用 allow_nan=False＋LF，E1-2 writer 使用 UTF-8 bytes；archive 規則 B hash 由 writer 回傳。hash/LF 測試通過 |
| R-22-2 | `verify_landmarks_file` 在 GPX 前核對 null／明確無檔、存在、raw-byte hash；重讀的 bytes 再雜湊後才解析。missing／tampering／verify 後變更測試通過 |
| R-22-3 | CRLF manifest 的規則 T hash 與 LF 相同；地標一 byte 變更與 null 卻給檔皆拒絕、GPX=0 |
| R-22-4 | `reference_ids = verified.pace_header['trip_ids']`，沒有自行重讀 tables；spy 測試三個 E1-2 calls，清單及兩表各 read 一次；替換 VerifiedFreeze header 的測試證明 reference 來自回傳值。E1-6 不需計算配速，故無另取 categories／derived rows 的第二條讀檔路徑 |
| R-22-5 | manifest/tables 經 E1-2，trip／landmarks 經 fm.parse_strict_json；BOM、duplicate keys、NaN、1e999 與寫出 allow_nan=False 規則成立；嚴格 parser 源碼也拒絕 ±Infinity、溢位、非 UTF-8 |
| R-22-6 | 清單只由 read_manifest＋verify_freeze 讀取／核對，不繞過 CL-E1-7；新增模組名稱符合 FG-8；測試 base 的 manifests 由 E1-3 產生，negative cases 明確在其後施加 tampering |
| R-22-7 | 在 GPX 前拒絕空 trip_ids；使用 VerifiedFreeze double 單獨觸發；archive 每趟 familiarity 僅 familiar／unfamiliar；null 注入無 archive |
| R-22-8 | 空地標清單拒絕，無 provisional 規則；兩層 closed keys、非空唯一 name、source 與座標型別／範圍符合 CL-E1-18 |
| R-22-9 | 28 類 negative contents 經 refused() 證明 GPX=0、兩輸出不存在；端點／整數接受，倒轉清單不改 trips 結果；source 不複製至 archive |
| R-22-10 | 配速讀完後、首次 holdout 嘗試前寫 opened record；lexists 對兩個檔檢查；三個 stages 與既有檔不刪改成立。**archive 中途 write failure 的最終狀態與陳述不符，R1-22-01** |
| R-22-11 | (a) 兩檔與 opened exact keys／LF／metadata；(b) 只有 opened 的 API／CLI 拒絕；(c) pace parse failure 不碰 holdout；(d) holdout parse／contract／寫入前拋錯均阻止重跑；(e) opened record 競爭建立後寫入失敗不碰 holdout。**(d) 寫入已開始後的失敗未成立，R1-22-01** |
| R-22-12 | identity-based replacement 實際涵蓋 sys.modules 的所有直接綁定；五處計數與 called list 都有 assert，AST 保留；符合 |
| R-22-13 | worklog §4 D-22-9/11/13、§7 concerns、§10 E-2／E-1／mutation/self-verification 已更新；修改測試的理由逐項記錄。mutation 原始 evidence 的可核對性見 NV-2；本次新發現的失敗路徑須隨 rework 更新 evidence |

IS-1／IS-2／IS-3 的隔離順序、選擇與入口符合本 Ticket 範圍；IS-4 使用 frozen IngestParams 與 E1-5，不建表；IS-5 正常封存符合，但失敗完整性有 R1-22-01。IS-6／IS-7、G-10／G-13 在 docstring／worklog 清楚保留真實執行與 E2 的先後條件，沒有以程式自行判斷或授權解封。沒有新增 E2 欄位、路線引擎呼叫或報告。

**C-22-6。** module docstring、D-22-8 與實際 archive 的 keys／排序／trips.overlap／segments.rows／points 一致；opened record 是另一個 format，沒有混入 archive。此介面供 #23 Executor／Orchestrator 承接，#23 依 R-23-17 不把 opened 當 archive。#23／SIA 整合尚未執行，本 Ticket 不代為判 PASS；有介面語義疑義仍 route DA。

**AR-22-4 test change。** diff 確認 AC(7) 由刪除已完成 archive 後再跑，改成從尚未執行的 base fixture 建立另一份獨立合成 workspace。這測試 data_origin 的兩種輸入來源，沒有測試或建議繞過同一真實評估的 opened record，也沒有授權另選真實 archive dir 再讀。

| Acceptor-reserved | 程式與文字是否代決定 |
| --- | --- |
| AR-22-1 真實執行與再次執行 | 無；明寫 acceptor、OC-1 §4.2／G-13；本次僅合成 |
| AR-22-2 holdout 已開後允許再讀 | 無；失敗後留 opened record，未自動重試；是否再讀屬 acceptor |
| AR-22-3 holdout 已開後改 code／發布新 freeze | 無；未修改 closed code／真實 freeze，未宣稱可重新凍結 |
| AR-22-4 刪／移兩檔或換目錄 | 無；實作沒有這些清理／重跑指示；獨立合成 AC(7) workspace 不構成真實豁免 |
| AR-22-5 無 archive 時的報告處置 | 無；本模組不產生報告，未把失敗記為保留行程結果 |

## 7. E-1–E-7 與 H-2／H-3 最低核對

| Evidence | 核對 |
| --- | --- |
| E-1 | worklog §10.5 有 3564 passed 的完整進度輸出；本 reviewer 兩輪重跑同為 3564 passed，無 xfail／skip |
| E-2 | worklog §6／§10.4 逐條映射 AC 與 R-22；本 record §5／§6 以最終測試獨立核對。寫入中途錯誤的充分證據不成立，不能因綠燈宣告全部失敗路徑 PASS |
| E-3 | `_track`、`_holdout_track`、`_gpx_text`、`_landmarks_bytes` 的生成公式可追溯；0 度附近折線、2000 年佔位時間、捏造代號／地標，沒有公開地標來源被冒用，沒有嘗試匹配真實保留清單 hash。diff 未含真實軌跡或私有檔名對應 |
| E-4 | 新測試 autouse fixture 替換 socket.socket／create_connection，程式及所用路徑無網路傳輸；沒有 network／GitHub tool calls；自訂 probes 僅本機 helper／I/O |
| E-5 | BASE 到 HEAD 無其他既有測試變更；修正本 Ticket 測試的理由見 worklog §10.3，實際 diff 與理由一致，未降低 quality floor；兩輪 full suite 包含 B1／R1 integration |
| E-6 | worklog 明列 H-2／H-3 self-verification 與指定七類追加突變；本次獨立核對如下。37／51 突變之原始輸出不在 worktree，見 NV-2；其敘述不當成 independent audit |
| E-7 | code／test／worklog 將合成數字標為非 E1 Lite 結果，未宣稱 P90、覆蓋率、優於導航或門檻已驗證；未把 C2／Spike／試算當正式結果；真實執行 NOT RUN |

**H-2。** git index 的禁止 pattern 計數為 0；review diff／fixture／新紀錄中的位置／時間來源皆為可追溯合成公式。GPX 只開 table pace 與 holdout，excluded／其他項目的 open/stat/short-name counters 已檢查。archive 與 opened record 僅寫呼叫者提供目錄，沒有第三方傳輸。私有整趟列以 IngestParams 頭尾 trimming、subtrack points 取自同一 trimmed track，測試核對與既有 build_rows／geometry 的一致性；此 Ticket 不改隱私裁切演算法，也沒有出發錨點代換或外送路線路徑，後兩者為不適用，不虛稱新增驗證。真實 GPX／8.3 行為見 NV-3。未發現實際私有資料外洩。

**H-3。** 讀 holdout 前需通過 FM-8 與全部 preflight，先留 write-once opened record；成功／失敗後同目錄都拒絕再次 GPX 讀取；不建立配速表且凍結目錄 bytes 不變。結果宣告可對應本次測試 evidence，合成與正式執行分開。**部分 archive failure 及其不實的「no archive was written」陳述構成 R1-22-01**；因此此高風險失敗路徑未達契約，不能以全套綠燈略過。其餘受限制用語符合。

## 8. NOT VERIFIED、required authority 與後續

| ID | 未驗證事項／原因 | Required authority／處置 |
| --- | --- | --- |
| NV-1 | 本次 Primary 的 rollout model／effort／sandbox 全程 binding、存取稽核與原樣回收 hash；證據位於 worktree 外，且受審 HEAD 事件表未追加本次派工欄 | **dispatcher／Orchestrator**：依 Bindings §3.3 在 run §6 本次 #22 R1 派工事件記錄並核對；未完成不得採用為有效正式 audit。reviewer 不越界自讀 rollout，也不虛報已完成 |
| NV-2 | worklog 的 37／51 種 mutation 執行原始腳本／輸出在 Executor scratchpad，不在本 worktree；本 reviewer未重跑未追蹤突變，也未以修改 source 的方式重演 | **Executor／Orchestrator** 提供可引用原始 evidence，若後續需要核對；本次以實際 full suite、源碼與額外 probes 判斷。此限制不另延長 cycle，也不取代 R1-22-01 的修正 |
| NV-3 | 真實 trip manifest、holdout／pace GPX、真實資料完整性／長度／實際 8.3 名稱、真實執行是否會寫入失敗與正式 archive／E1 Lite 結果；均需私有資料且本次無 RB-7 授權 | **acceptor**；真實執行 **NOT RUN**，G-10／G-13 及 AR-22-1–AR-22-5 不由此 audit 決定 |
| NV-4 | pack 所附 Issue body 的原始 UTF-8 檔案 bytes 不在本 worktree，未獨立重算其 hash；run §4 與 pack hash 一致，但不冒充取得 GitHub 原文 | **dispatcher／Orchestrator** 保留建立 Issue 時的 body hash evidence；本次以供給全文審查，禁止 network 仍遵守 |

後續為 #22 Executor targeted correction 與必要的 DA routing（見 R1-22-01），之後由 Primary 作 R2 closure review；不是新增全面審查或 SIA。本次不改變 accepted semantics，不批准任何真實資料的清理、再讀或重新凍結。

交付前執行 `git status --short`，唯一項目為 `?? docs/governance/records/audit/issue-22-c1-r1.md`；`git diff --exit-code` 無輸出、exit 0，所有 tracked 檔案不變。以 `python -` 讀回本 record，UTF-8 解碼成功、最後一行為指定 verdict；`experiments/freeze/` 仍不存在。沒有 stage 或 commit。

Verdict: BLOCKING
