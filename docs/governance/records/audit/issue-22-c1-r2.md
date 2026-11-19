# Issue #22 — cycle 1 / R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，AB-10、AB-11、AB-13、§4.2）→ SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md` §6.0、§6.6、§13 CL-E1-1～CL-E1-22）及適用 DA records 的 R-22-1～R-22-18、AR-22-1～AR-22-5 → Issue #22（E1-6） |
| Subject | 本專用 worktree 的 detached HEAD `fdf027cc2d2d747be831dcdee3417ee45e187c61`；BASE `46524b60fb2f8a69082875f034e003ddc52abffa` |
| Correction boundary | R1 subject `e622df732ed40b10c07d70d1436be59f1cedb225` → 本次 HEAD；implementation correction `5bca3932def6bd9c278e83721e84567e81c9520d` |
| Audit kind | **Ticket R2 closure review，cycle 1；not a Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 日期 | 2026-11-19 |
| 結論 | **R1-22-01 已解決；修正直接引入 R2-22-01（Medium，blocking），本次不能 closure。** |

## 1. Assurance

### (a) Context independence：四項 properties

1. **Independent context。** 本次是 fresh Codex thread；沒有繼承 Executor 或 R1 reviewer 的對話。依 Bindings §3.3 從磁碟重讀 `audit/issue-22-c1-r1.md`、修正後的程式、測試、worklog §11～§12 與 DA ruling。Executor 的 PASS、突變結果及 concern 分類均作為待核對主張。
2. **Verifiable binding。** Binding 由 dispatcher 依 Bindings §3.3 核對 rollout 的全部 `turn_context`、存取紀錄與 self-written record，記在 `docs/governance/records/run/run-20261118-oc1-run3.md` §6 **本次 #22 R2 派工／binding 事件**。受審 HEAD 的事件表只到 **事件 52**（Executor correction）；尚無本次 R2 的事件列，故不能虛構事件號或宣稱已完成 binding。事件 49 是 R1，50～52 是 correction／DA／Executor，均不能代替本次證據。此項須由 dispatcher 回收時完成，見 NV-R2-1；本 reviewer 不讀 worktree 外 rollout 自證。
3. **Autonomous access。** 自行讀本 worktree 的契約、原始碼、git 歷史、完整 correction diff，執行兩輪 full suite、額外合成 probes，並從 git 取出 R1 原始碼在記憶體比較同一錯誤路徑；沒有以 Executor 摘要代替原始證據。沒有讀取 worktree 外檔案、私有資料或憑證，沒有 network／GitHub calls。
4. **Self-written record。** 本 record 由本 reviewer 自行寫入指定路徑，沒有 subagent；沒有修改 implementation、tests、contract 或其他 record，沒有 stage／commit。依 Bindings §3.3，dispatcher 須原樣回收、核對 SHA-256 並記入上列本次派工事件，不得改寫結論。交付時 git 狀態見 §3。

### (b) Models 與 model diversity

| Assignment | 實際可引用的證據 |
| --- | --- |
| Executor | run record §6 事件 46、48、50、52；同一 `gov-executor`，agentId `a8b81ab96546ec8aa`。事件 52 記載全部 225 則 assistant 訊息的觀測集合只有 (`claude-opus-5-5`, `high`) |
| Primary | 本 reviewer 是 **Codex**。本次精確 model／effort／sandbox 依 dispatcher 在本次 R2 派工事件的全程 binding 核對；此受審 HEAD 尚無該欄，**NOT VERIFIED**。不以 qualification probe、R1 或其他 Ticket 的 model 代替 |

**no model diversity claim**。Bindings m3 本身也沒有宣告 diversity 關係。NV-R2-1 完成前，不得將本 record 當作已通過 binding gate 的正式產出；這不改變下列原始碼與合成重現的實質結果。

## 2. 範圍與契約閱讀

本次限於治理 §4.4 的三件事：R1-22-01 的 closure、correction regression，以及修正直接產生或暴露的 blocking defect。沒有重開第二次無限制 full audit，沒有作 SIA、phase acceptance 或真實解封決定。

直接閱讀 root `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3（尤其 §3.3、§5、§7），以及生效 package 的 `Minimal_Operational_Governance_v2.2_Candidate.md` §2.3、§3.8、§4.1～§4.7、`references/implementation-profiles/default-v2.md` §6～§7、`references/orchestrator-contracts/default-v2.2.md` §6～§7。最後一行採本次派工明確指定的 `Verdict: ...` 格式。

契約核對包括 OC-1 上列 AB 與 reserved authority、SPEC-E1 IS-1～IS-7、§6.0 E-1～E-7、§6.6 全部、§13 CL-E1-1～CL-E1-22、`DESIGN.md` §5 與 §6.2。下列 decision records 都在 `docs/governance/records/decisions/`，按對 #22 適用的條文閱讀：

- `decision-20261118-issue17-c171.md`：R-22-1～R-22-3，hash 規則 T／B。
- `decision-20261118-issue18-c181.md`：R-22-4，VerifiedFreeze。
- `decision-20261119-issue18-qda.md`：R-22-5，strict JSON、非有限數值。
- `decision-20261119-issue18-qda1-escalated.md`：R-22-6，E1-2 入口與 FG 語法。
- `decision-20261119-issue21-qda.md`：R-22-7、CL-E1-15～17。
- `decision-20261119-issue22-qda.md`：R-22-8～R-22-13、CL-E1-18～21、AR-22-1～AR-22-5。
- `decision-20261119-issue22-qda2.md`：完整重讀裁決 §3～§4，CL-E1-22、R-22-14～R-22-18；不爭議或改寫其發布方案。
- `decision-20261117-high-risk-categories.md`：§5 的 H-2／H-3 minimum checks。

產物核對：`experiments/e1_lite/holdout_eval.py` 的目前 source 與 correction diff；`tests/test_e1_holdout_eval.py` 的 helpers、觀測機制、新增故障測試及既有 AC 測試；`src/moto_copilot/contracts/freeze_manifest.py` 的 strict parser、hash 函式與原 writer；`geometry.py` 的地標名稱流向；R1 record、worklog 與 run record 事件 46～52。Issue body 使用派工提供的全文，不呼叫 GitHub。

## 3. 實際執行的檢查

全部命令在本 worktree，Python 一律使用 PATH 的 `python`；沒有以 `.venv/Scripts/python.exe` 執行命令，也沒有變更 `PYTEST_DEBUG_TEMPROOT`。下列 `.venv/tmp` 僅用作派工明確允許的合成輸入／輸出位置。

| 命令／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse 46524b6` | 與檔首完整 SHAs 相符 |
| `git log --oneline 46524b6..HEAD`、`git diff --stat 46524b6..HEAD` | 16 個 commits；implementation commits 為 `f81e7be`、`ebf86b2`、`5bca393`。整體只有兩個新增 implementation／test files，其餘是 `docs/governance/records/**` |
| `git diff e622df7..fdf027cc2d2d747be831dcdee3417ee45e187c61 -- experiments tests src` | correction 只改 `holdout_eval.py`、`test_e1_holdout_eval.py`；逐 hunk 核對。另以 Python `subprocess.check_output` 取得 `git diff 46524b6..fdf027cc2d2d747be831dcdee3417ee45e187c61 -- experiments tests src` 全文於記憶體核對範圍：2306 行；correction diff 794 行 |
| `git diff --name-only`／`--numstat`，分別比較 BASE、R1 至 HEAD，paths=`experiments tests src` | 整體新增 691／1603 行；correction 分別 +159/-40、+361/-21；只有上述兩檔 |
| `git diff --exit-code e622df7..HEAD -- src`；`git diff --exit-code 46524b6..HEAD -- src/moto_copilot/contracts/freeze_manifest.py` | 無輸出、exit 0；E1-2 與其他 src 模組沒有變更 |
| `git diff --exit-code 5bca393..HEAD -- experiments tests src` | 無輸出、exit 0；本次測試覆蓋最後 implementation commit 到受審 HEAD |
| `git diff --check 46524b6..HEAD` | 無輸出、exit 0 |
| `python -c` 檢查 `sys.executable`、既有 `PYTEST_DEBUG_TEMPROOT` 解析路徑是否在 `Path.cwd()` 內 | 兩項皆 `True`；未輸出或查閱 worktree 外位置 |
| `python -m pytest -q` | **3583 passed in 96.42s (0:01:36)**，exit 0 |
| `python -m pytest -q -rxX` | **3583 passed in 74.84s (0:01:14)**，exit 0；沒有 xfail／xpass／skip 摘要 |
| `rg -n -i -e xfail -e skip tests/` 與 `tests/**/*.py` 的 AST 檢查 | rg 只命中兩處一般文字／測試名稱的 `skipped`；不是 markers。AST 的 skip／skipif／xfail 屬性或相關匯入計數 **0** |
| `git ls-files --cached` 的輸出只在 Python 記憶體中作 gate pattern 比對 | `.env`、`*.key`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/` 命中總數 **0**；沒有印出或存取禁止路徑 |
| 明確檔案的 `Get-Content -Encoding UTF8`、`rg -n`、分段與行號閱讀；`git show e622df7:experiments/e1_lite/holdout_eval.py` | 覆蓋 §2；最初 PowerShell 預設解碼不正確的輸出已以 UTF-8 重讀，不以亂碼推論內容。沒有從 repo root 作遞迴內容搜尋 |
| 合成 encoding regression probe，`@' ... '@ \| python -` | 重現 R2-22-01；12 次 GPX reads，其中 3 個 holdout；opened record 存在；archive 與其 staging 不存在。同參數 API／CLI 重跑皆 GPX read=0、audit open=0、record bytes 不變 |
| R1／R2 相同輸入比較，`@' ... '@ \| python -` | R1 API=`HoldoutRefused(stage=holdout_opened)`、CLI exit 2 且有完整階段；R2 API=`UnicodeEncodeError`、stage=None、CLI exit 1，只印 exception type。詳 §5 |
| 發布後讀回位元組 probes，`@' ... '@ \| python -` | 替換最底層 `Path.read_bytes`，僅於讀回該 final 時回傳原 bytes 加一個空白，hash 函式保持真實。opened：`pace_only/opened_record_failed`，holdout reads=0；archive：`holdout_opened/archive_mismatch`，holdout reads=3。兩例 final 均保留；同參數 API／CLI 重跑均 GPX=0、opened bytes 不變 |
| `python -c` 檢查 `Path('experiments/freeze').exists()`（測試前、後） | 均 `False`；未建立該目錄 |
| `git status --short`（寫 record 前／交付時） | 寫入前為空；交付時只新增本 audit record，見末段 |
| `git diff --exit-code`（交付時）；讀回 record 首尾、`Get-FileHash -Algorithm SHA256` | tracked files 無修改；record 的 subject、kind、role 與最後一行格式正確；hash 供 dispatcher 原樣回收核對，不在檔內自嵌其 hash |

額外 probes 以既有 `test_e1_holdout_eval.base.__wrapped__`／E1-3 產生捏造 GPX、地標、trip manifest、freeze，放在本 worktree `.venv/tmp/r2-22-*` 下；以 `socket.socket`／`socket.create_connection` 替身拒絕網路。R1 source 以 `git show` 取得，僅在記憶體 module 載入函式，沒有覆寫 source 或執行 experiments 的腳本入口。沒有建立額外 reviewer script。這些數字全是合成檢查，**不是 E1 Lite 結果**。

## 4. R1-22-01 closure 與 CL-E1-22 核對

**R1-22-01：RESOLVED。** 原 finding 的核心是寫入 128 bytes 後失敗會留下最終名稱的部分 archive，且 CLI 卻說沒有寫出。現在 final 只由已完成 write／flush／fsync／close 的 staging 經 `os.link` 建立；真正寫入中途拋錯時，沒有建立 final，opened record 保留。下列測試已由本 reviewer 的兩輪 full suite 實際執行，不只是引用 worklog：

| 要求 | 證據與判定 |
| --- | --- |
| R-22-14／CL-E1-22 §3.2、§3.5：兩檔共用 staging publication | `holdout_eval.py:486` 的 `_publish`；`:496` 使用 `xb`；`:500`～`:503` 的 context manager 保證 close 成功後才到 `:507` 的 `os.link`；`:512` 移除 staging；`:514`～`:518` 用 E1-2 規則 B 真實讀回核對。JSON sorted keys、緊湊分隔、allow_nan=False、ensure_ascii=False、LF 由 `:522` 提供；CR 在 `:492` 拒絕。**已核對；文字／編碼例外的包裝另有 R2-22-01。** |
| 只移除本次建立的 `.partial`；final 不刪改 | `_publish` 在 `xb` 失敗時直接回報、不呼叫清除；只有取得本次 handle 後才有 cleanup。`_remove_staging:475` 檢查 suffix，唯一刪除呼叫在 `:480`。`test_r22_17c_...`（`:1072`）以 AST 與執行期 open/link/unlink spies 驗證 final 不以寫入／附加／更新模式開啟，沒有 rename／replace／move／truncate。符合 |
| R-22-15／IS-2：四個名稱任一存在即拒絕 | `holdout_eval.py:251`～`:262` 的四個 `lexists`，先於讀取 reference GPX。`test_r22_17b_...`（`:1373`）四例，API／CLI 的 GPX open/read 均為 0，既有 bytes 不變，沒有清除。符合 |
| R-22-16(a)(b)：partial write、flush、fsync、close | `test_r22_16ab_...`（`:1242`）四例。故障 handle 在真正寫 128 bytes 並 flush 後拋 ENOSPC，或已寫完整 bytes 後在 flush／fsync／close 拋 OSError；移除當下的真實檔案大小有斷言。final 與 staging 不存在、opened record 保留、CLI 正確；各例同參數 API／CLI 重跑 GPX=0。符合 |
| R-22-16(c)(d)：link 不支援／final 已出現／cleanup 失敗 | `test_r22_16c_...`（`:1258`）兩例、`test_r22_16d_...`（`:1271`）。不支援時沒有 final；final 競爭建立時既有 bytes 不變且訊息說明不是本次寫出；cleanup 失敗留下 128 bytes 的 staging 並回報殘留可能。各例保留 opened record，重跑 GPX=0。符合 |
| R-22-16(e)：archive 已發布、只有 staging 移除失敗 | `test_r22_16e_...`（`:1281`）：exit 0，stdout 恰為兩個 counts 與 rule-B SHA-256，stderr 恰一行固定 warning；final 可 strict parse，staging 與 final bytes 相同。符合 |
| R-22-16(f)：opened record 發布先於 holdout；hard link 能力檢查 | `test_r22_16f_...`（`:1298`）四例：partial write、partial write 加 cleanup failure、link 不支援、link 成功但 cleanup 失敗；全部 `pace_only`、holdout open/read=0。不能發布時不解封，沒有額外能力探測檔。符合 |
| R-22-16(g)：讀回不符 | `test_r22_16g_...`（`:1343`）回傳不同 digest；本 reviewer 又加上 §3 真正經 `Path.read_bytes` 改變讀回 bytes 的兩例。final 不刪改，階段及訊息正確，重跑拒絕。符合 |
| R-22-17(a)：成功輸出與 hash | `test_r22_17a_...`（`:1354`）：恰兩個 final，沒有 partial；兩檔 `st_nlink=1`、LF；順序 fsync→opened link→fsync→archive link；印出 hash 等於 final 的規則 B。符合 |
| R-22-18：worklog、E-1／E-2／E-6 | §11 的 NEEDS_DA 沒有私自實作，§12 明載 CL-E1-22 已裁決；逐項對應 R-22-14～17、新測試、既有測試變更理由與完整 3583-pass output。§12.5 列出要求的全部 mutation 類型，誠實記錄 67 種中 66 種被抓到，唯一 survivor 是連證據也偽造的 test mutation。原始 scratchpad 不在 worktree，重現性限制見 NV-R2-2；不把敘述當成獨立重跑。 |

新測試的故障點在真正 staging handle 或 os 函式；不是舊版在 writer 之前拋錯。`test_r22_11d_...[archive_write_failure]` 也已改為真正寫 128 bytes，且與 API／CLI 重跑計數相連。原 finding 的 required fix 已具備充分 closure evidence。

## 5. 新的 blocking finding：R2-22-01

**名稱：發布修正移除了序列化／UTF-8 編碼失敗的階段包裝，holdout 已開啟卻無法由 API／CLI 得知。**

- **Severity：Medium；blocking。** 違反已接受的 CL-E1-19(3)、R-22-10(c)（`decision-20261119-issue22-qda.md:105`、`:108`、`:129`），以及 R-22-14／CL-E1-22 §3.3 的失敗回報要求（`decision-20261119-issue22-qda2.md:63`、`:94`）。這是 correction 的直接 regression，不是新加一項 Unicode 輸入功能或全面 audit。
- **觸發。** 地標檔仍是 UTF-8／ASCII bytes，名稱含 JSON escape `\ud800`。現有 `fm.parse_strict_json` 與 `_landmarks` 接受它，E1-3 也能凍結其 bytes。沿用既有合成 fixture 的座標，只將第一個地標名稱改為 `"Synthetic " + chr(0xd800)`，用 `ensure_ascii=True` 寫輸入並更新合成清單的 landmark rule-B hash。未改任何計算函式、未注入假的 serialization exception。
- **實作原因。** `holdout_eval.py:606` 先求 `_json_text(archive)` 再 `_publish`；`:607` 只捕捉 `_PublishError`。`_publish:494` 的 `text.encode('utf-8')` 在包裝 OSError 的 try 之外。原 `e622df7` 在同一位置捕捉 `(OSError, ValueError, TypeError)`；`UnicodeEncodeError` 是 ValueError 的子類。correction 因此把原先有 stage 的失敗變成未包裝的例外，CLI 在 `:679`～`:681` 只印 type、exit 1。
- **實際影響。** 第一次執行已讀 9 個 pace 與 3 個 holdout，opened record 存在；final archive 與 archive staging 都不存在。API 拋 `UnicodeEncodeError`，沒有 `stage`；CLI 只說 `failed (UnicodeEncodeError)`，沒有 holdout 已開啟、沒有 archive、opened record 保留的必要陳述。沒有發現此例讓第二次讀取通過，亦沒有主張已實際外洩；重跑仍 before_gpx／0 GPX，不能抵銷狀態回報的明確契約違反。
- **Required fix／owner：#22 Executor。** 恢復發布邊界對實際 JSON 序列化、UTF-8 編碼失敗的安全包裝，使例外屬性與 CLI 如實保有當時階段及檔案狀態，且不回顯原始值／paths。補一個經真正 serialization／encoding 的 regression case，核對 opened record、兩個 archive 名稱、API stage、CLI 陳述及同參數 API／CLI 重跑 0 GPX。不能只放寬測試或直接轉成 generic CLI failure；不修改 E1-2、不清除紀錄、不自動重試。若選擇另定輸入字元限制而非修復既有錯誤回報，不由 reviewer 自行創造語法要求，需要 DA 判定。

可重現的核心命令（PowerShell；輸入、輸出皆合成且位於本 worktree）：

```powershell
@'
import sys, tempfile, shutil, io, json, socket
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout, redirect_stderr
sys.path.insert(0, str(Path('src').resolve()))
sys.path.insert(0, str(Path('tests').resolve()))
import test_e1_holdout_eval as t
root = Path(tempfile.mkdtemp(prefix='r2-22-encoding-',
                           dir=Path('.venv/tmp').resolve()))
class Factory:
    def mktemp(self, name):
        p = root / name
        p.mkdir()
        return p
base = t.base.__wrapped__(Factory())
shutil.copytree(base, root / 'case')
ws = t.Workspace(root / 'case')
obj = t.fm.parse_strict_json(ws.landmarks.read_bytes())
obj['landmarks'][0]['name'] = 'Synthetic ' + chr(0xd800)
ws.landmarks.write_bytes((json.dumps(obj, ensure_ascii=True) + '\n').encode('utf-8'))
t._rewrite_manifest(ws, lambda m: m['landmarks'].update(
    sha256=t.fm.rule_b_file_sha256(ws.landmarks)))
reads = []
def count(path):
    reads.append(Path(path).name)
    return t.read_gpx(path)
def run(**kw):
    return t.REAL_EVALUATE(**{'repo_root': ws.repo, 'now': t.EVAL_NOW, **kw})
def deny(*a, **k):
    raise AssertionError('network denied')
out, err = io.StringIO(), io.StringIO()
with patch.object(t.he, 'evaluate', run), patch.object(t.he, 'read_gpx', count), \
     patch.object(socket, 'socket', deny), patch.object(socket, 'create_connection', deny):
    with redirect_stdout(out), redirect_stderr(err):
        rc = t.he.main(ws.argv())
print('first_exit:', rc)
print('first_stderr:', err.getvalue().strip())
print('first_gpx_reads:', len(reads))
print('holdout_reads:', len(set(reads) & t._holdout_names()))
print('opened_exists:', ws.opened_record.exists(),
      'archive_exists:', ws.archive.exists(),
      'archive_staging_exists:', t._partial(ws.archive).exists())
'@ | python -
```

實際輸出（§3 的第一次 probe）：

```text
first_exit: 1
first_stderr: failed (UnicodeEncodeError)
first_gpx_reads: 12
holdout_reads: 3
opened_exists: True archive_exists: False archive_staging_exists: False
api_rerun: before_gpx holdout_already_opened
api_rerun_gpx_read: 0 audit_gpx_open: 0 record_unchanged: True
cli_rerun: 2 refused (no GPX file was opened): holdout evaluation refused (holdout_already_opened): the opened record exists: the holdout trips were opened before, and they are read only once
cli_rerun_gpx_read: 0 audit_gpx_open: 0 record_unchanged: True
```

上面核心命令展示首次執行；實際 probe 另以相同 `ws.kwargs()`／`ws.argv()` 重跑 API／CLI，清空 read counter 與既有 audit hook，結果列於輸出的後五行。第二個獨立 probe 將 `git show e622df7:experiments/e1_lite/holdout_eval.py` 的 source 載入記憶體，對 R1／R2 各用全新合成 workspace、同樣修改地標名稱，得到：

```text
R1 api exception=HoldoutRefused stage=holdout_opened
R1 cli exit=2 stderr=failed after opening holdout GPX files (no archive was written; the opened record stays in the archive folder): holdout evaluation refused (write_failed): the archive could not be created
R2 api exception=UnicodeEncodeError stage=None
R2 cli exit=1 stderr=failed (UnicodeEncodeError)
```

因此這不是單憑新測試缺席推論的 finding，也不是要求擴大 CL-E1-22。它直接回歸 R1 已具備的三階段錯誤回報。

## 6. AC、舊 R-22 要求與邊界的 regression check

| 範圍 | R2 判定與依據 |
| --- | --- |
| AC(1) | 既有 `test_ac1_*` 實際通過：IS-5 欄位、私有／公開／成對 contract 1、全部 trip_role=holdout、E1-5 familiarity／segments、無地標與 route_id。archive 結構／值的計算未被 correction 改動。既有正常流程 PASS 維持 |
| AC(2) | `test_ac2_*` 的 manifest／freeze／ingest version／count/hash／角色交集／名稱／link 拒絕實際通過；preflight 邏輯保留，另加四名稱檢查。counter 仍同時核對 read_gpx 與 audit open=0。既有 PASS 維持 |
| AC(3) | excluded／其他角色不 open／stat 的觀測測試、只以 research table 的 pace trips 作 reference 均通過；correction 未動選擇邏輯。既有 PASS 維持 |
| AC(4) | 第二次執行與 competing final bytes 不變的測試通過；新故障案例全部有同參數 API／CLI 0-GPX rerun。§5 額外錯誤也未繞過 opened record。既有防護 PASS 維持 |
| AC(5) | AST 與 identity-based builder replacement、frozen folders snapshot 測試通過；src、E1-2、geometry／metrics／freeze 等既有模組未改。既有 PASS 維持 |
| AC(6) | 正常 stdout 仍精確三行，CLI argument／既有失敗訊息不回顯值，輸出限呼叫者 archive dir；cleanup warning 只在 stderr。隱私與位置測試 PASS 維持；失敗階段回報另有 R2-22-01，不能稱整體 failure contract PASS |
| AC(7) | data_origin 仍由 manifest 帶入 opened／archive，兩份獨立合成 workspace 測試通過；未以刪檔重跑測試取代。既有 PASS 維持 |
| R-22-1～3 | hash 仍用 E1-2 T／B，CRLF manifest 等價、地標 bytes 改變／null 不符在 GPX 前拒絕的測試通過；發布後 hash 額外核對見 §4 |
| R-22-4～6 | VerifiedFreeze 回傳內容仍是唯一表內容來源；E1-2 入口、strict JSON／1e999、FG-8 與 E1-3 合成 freeze 的測試通過；correction 未新增 parser 或重讀 tables |
| R-22-7～9 | 非空 references、familiar／unfamiliar、CL-E1-18 closed keys 與 invalid landmarks preflight 測試通過；原計算與驗證邏輯未改。§5 是新 writer 的錯誤包裝 regression，不自行擴寫 landmark grammar |
| R-22-10～11 | 正常 opened record 時點／鍵集合、pace-only／holdout failure、拒絕重跑及最終檔不刪改維持；原 write failure 缺口已補。**所有失敗都可識別階段**這一項因 R2-22-01 回歸，不能以目前測試全綠宣稱完整符合 |
| R-22-12～13 | AST 與所有已載入命名空間的四個 builder function identity 替換測試仍通過，沒有弱化；worklog 已追加修正與 E-2，實際 source 與紀錄的既有修改理由一致 |

**AR-22-1～AR-22-5 均未被 code 或 texts 代決定。** 沒有真實執行、失敗後自動再讀、重凍結、刪改 final、換真實封存目錄或無 archive 時捏造報告。新增 `unlink` 只針對 CL-E1-22 已授權的本次 staging 名稱；真實殘留清理仍依 DA §4.4 屬 acceptor。沒有 E2 archive 內容、route engine time acquisition 或報告 scope expansion；IS-6／IS-7、G-13 仍保留。

## 7. Directory fsync concern

**C-R2-22-01 — Low，non-blocking limitation；不是目前已證明的契約違反。**

- **證據。** `holdout_eval.py:503` 只 fsync staging file；`:507` 建立 final link、`:480` unlink staging 後，沒有 directory fsync。`worklog/issue-22.md:506` 披露此點。CL-E1-22 §3.2 的明訂流程確實只要求對檔案 fsync；R1-22-01 也明確沒有要求任意斷電 durability 保證。
- **判斷。** 程序被強制終止而留下 staging 名稱，與電源／系統故障時 directory entries 是否持久化，是不同問題。不能把通過 file fsync／link／read-back 的證據，延伸成「斷電後 opened record 必定存在」；若目錄項遺失，IS-2 的存在檢查本身也無法證明曾經開封。這是未驗證的操作限制，不能只用「有殘留就拒絕」涵蓋所有 crash 情境。本次沒有做 crash／power-loss 試驗，也沒有證據顯示真實檔案系統已遺失紀錄。
- **Required fix。** 目前 Ticket 不要求追加實作；不自行加入跨平台 directory fsync requirement，也不以此推翻 CL-E1-22。限制應保留於 W-E1-RUN 的 evidence，不能作 durability PASS 宣稱。
- **Disposition／owner。** tracked operational limitation，**Design Authority** 在 W-E1-RUN／相關 SIA 承接時釐清如需宣稱的 crash operating envelope；真實封存目錄選擇、驗證及任何故障後再執行／殘留處置由 **acceptor** 決定。這不是已接受的新工作，不延長本 cycle；目前 blocking 只來自 R2-22-01。

## 8. E-1～E-7、H-2／H-3

| Evidence | 修正的獨立核對 |
| --- | --- |
| E-1 | worklog §12.4 有完整 progress 與 3583-pass output；本 reviewer 兩輪各 3583 passed，沒有 markers 或 skip／xfail |
| E-2 | worklog §6、§10.4、§12.3 的 AC／R-22 對測試映射存在；實際測試與 source 對得上。§4 確認原 finding closure；§5 的未涵蓋 regression 不能由既有綠燈抵銷 |
| E-3 | tests 的 `_track`／`_holdout_track` 公式、0 度附近折線、2000 年佔位時間、捏造 trip codes／地標可追溯；correction 不新增真實座標／真實 trip 對應。reviewer probes 只沿用此公式，沒有嘗試匹配真實 holdout hash |
| E-4 | 本 Ticket autouse fixture 封鎖 socket；新 publication code 沒有 network 路徑；額外 probes 也封鎖 socket。沒有 network tools／GitHub calls |
| E-5 | 舊檔案未被 correction 修改，只有本 Ticket test 變更；worklog §12.3 逐項說明 race reason 更精確、增加 staging 斷言、真正 partial write、AST 邊界調整。兩輪 full suite 包含既有 B1／R1 integration tests |
| E-6 | worklog §12.5～§12.6 有 H-2／H-3 self-verification 及指定 mutation 列表；實際 fault tests 涵蓋真正 I/O 路徑。原始 mutation 執行 evidence 不在 worktree，見 NV-R2-2；沒有把 Executor 自驗當作 audit |
| E-7 | 模組說明／worklog 的合成數字未冒充正式結果；沒有 P90、優於導航、門檻已驗證等新宣稱。真實執行仍 NOT RUN；§5 的 phase reporting 違反另明列，沒有以此混同正式實驗結果 |

**H-2 minimum checks。** git index gate 的禁止 pattern 計數為 0；diff、fixtures、records 的新增位置／時間內容均來自上述合成來源，沒有發現私有資料實際外洩。新增 staging 與 final 均在同一呼叫者 archive dir；CLI 仍不回顯 paths／trip values。隱私裁切與點取樣的既有測試隨 full suite 通過，correction 未動其實作；本 Ticket 不做錨點代換／第三方 routing，該部分不適用，不虛稱新增 coverage。真實版控外位置／hard link 能力仍 NOT VERIFIED。

**H-3 minimum checks。** freeze verification 與 IS-2 先於任何 GPX，opened publication／驗證／移除 staging 成功先於 holdout。失敗後 final／opened 不刪改，rerun 防護有 counters 與 bytes 比較。試算、Spike、合成與正式結果維持區分。**R2-22-01 是「已開啟 holdout 的失敗狀態」無法對應必要陳述的具體 regression**；因此未達完整 H-3 failure reporting contract。Directory durability 不因合成 file-I/O evidence 被標成 PASS。

## 9. NOT VERIFIED 與 routing

| ID | 事項／原因 | Required authority／處置 |
| --- | --- | --- |
| NV-R2-1 | 本次 Primary 全程 model／effort／sandbox binding、存取稽核與原樣回收 hash；證據在 worktree 外，受審 run record 只有到事件 52 | **dispatcher／Orchestrator**：在 §6 本次 #22 R2 派工事件追加 evidence，依 Bindings §3.3 完成核對；未完成不得採用為已通過 binding 的正式 audit。reviewer 不越界讀 rollout |
| NV-R2-2 | worklog §12.5 的 67 種 mutation 原始腳本／逐項輸出位於 Executor scratchpad，不在本 worktree；本 reviewer沒有修改檔案來重跑它們 | **Executor／Orchestrator**：若需要逐項重現，提供可引用原始 evidence。本次判斷來自 source、兩輪 full suite、真正 read-back probes 與實際 regression 重現，不由突變數量保證完整性 |
| NV-R2-3 | 真實 GPX／trip manifest／holdout 清單、真實 freeze、真實 archive、E1 Lite／E2 結果；本次沒有私有資料授權 | **acceptor**（RB-7、G-13、AR-22-1～5）；真實執行 **NOT RUN**。不以合成資料替代真實 acceptance evidence |
| NV-R2-4 | 真實封存目錄的版控外位置、hard link／fsync 行為、電源／系統故障後 directory entry durability | **acceptor**（W-E1-RUN）；如需界定超過已明訂流程的 crash 保證，required authority = **Design Authority**，見 C-R2-22-01 |
| NV-R2-5 | Issue body 原始 UTF-8 檔不在 worktree，未獨立重算 body hash，也未向 GitHub 取得 | **dispatcher／Orchestrator** 保留建立時原始 bytes／hash 證據；本次使用派工全文，其所述 hash 與 run §4 一致。不呼叫任何網路服務 |

本次 **R1-22-01 已解決**，但有修正直接引入的 **R2-22-01 blocking**。依治理 §4.4，後續由 Orchestrator 派 **exactly one Alternate Independent Review**；不開 R3／R4，不由本 reviewer 修改 implementation 或自行重開 cycle。C-R2-22-01 的 non-blocking disposition 不延長 cycle；真實執行及所有 acceptor-reserved 決定均未授權。

交付前核對 `git status --short`：唯一新增項目為 `?? docs/governance/records/audit/issue-22-c1-r2.md`；沒有其他 tracked／untracked 變更，沒有 stage／commit。pytest caches 與明確允許的合成暫存資料留在 git-ignored 位置。

Verdict: BLOCKING
