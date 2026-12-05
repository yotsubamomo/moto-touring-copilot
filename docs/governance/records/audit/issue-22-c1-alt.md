# Issue #22 — cycle 1 / Alternate Independent Review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md` §4 IS-1～IS-7、§6.0 E-1～E-7、§6.6、§13 CL-E1-1～CL-E1-22）與適用 DA records 的 R-22-1～R-22-18、AR-22-1～AR-22-5 → Issue #22（E1-6） |
| Subject | BASE `46524b60fb2f8a69082875f034e003ddc52abffa`；HEAD `fdf027cc2d2d747be831dcdee3417ee45e187c61`（專用 worktree `C:/Users/yotsu/AppData/Local/Temp/cx22r2` 的 detached HEAD）。實作 commits `f81e7be`、`ebf86b2`、`5bca393`；R1 subject `e622df7` |
| Audit kind | **Alternate Independent Review，cycle 1（治理 §4.4 的 exactly one）；不是 R3，不是 Spec Integration Audit** |
| Role | `alternate_reviewer`（`gov-alternate-reviewer`；Bindings m3 O-5：Fable 5.2／`high`；E-AR 不採用） |
| 日期 | 2026-11-19 |
| 結論 | **R1-22-01：已解決。R2-22-01：成立、blocking、是 implementation defect（owner＝#22 Executor），不是 design／requirement 問題；未解。** |

## 1. Assurance

### (a) Context independence：四項 properties

1. **Independent context。** 本次是 fresh context 的 subagent 派工，沒有繼承 Executor、Primary Reviewer 或 Orchestrator 的對話。派工內容只有契約、subject、worklog 與 R1／R2 record 的路徑與識別。R1、R2 record 與 worklog 的結論都當作待驗證主張：兩項 finding 都由本 reviewer 自行讀原始碼、correction diff，並以自己寫的合成 probe 重現。
2. **Verifiable binding。** 由 dispatcher 依 Bindings 第 3.6 節核對本 assignment 全部 assistant 訊息的 (model, effort)，記在 `docs/governance/records/run/run-20261118-oc1-run3.md` §6 **本次 #22 Alternate Review 的派工事件**。本 reviewer 讀到的 run record 事件表只到事件 53（R2），尚無本次事件；不虛構事件號，也不自證 binding，見 NV-ALT-1。
3. **Autonomous access。** 自行讀取 worktree 的原始碼、測試、契約與 git 歷史，自行執行全套 pytest 與下列 probes。沒有讀取、列出或搜尋 `data/`、`.env`、`~/.codex/` 或任何憑證；沒有使用 `git status --ignored`；沒有網路或 GitHub 呼叫；沒有執行 `experiments/` 下任何腳本的入口（只在記憶體中載入受審模組並呼叫其函式，輸入全部合成）。
4. **Self-written record。** 本 record 由本 reviewer 以自己的 Write 寫入 Bindings 第 7 節的路徑。沒有修改實作、測試、契約、gates 或其他 record；沒有 stage 或 commit。

### (b) 實際 models

| Assignment | Model／effort | 證據 |
| --- | --- | --- |
| Executor | `claude-opus-5-5`／`high` | run record §6 事件 46、48、50、52（agentId `a8b81ab96546ec8aa`；事件 52 記載 225 則，集合只有一個元素） |
| Primary（R1、R2） | Codex `gpt-6.1-sol`／`high`／`workspace-write` | run record §6 事件 49（R1）、53（R2）的 `turn_context` 核對 |
| Alternate（本 review） | 有效 mapping `claude-fable-5-2`／`high` | dispatcher 在本次派工事件的核對；本 reviewer 讀到的版本尚無該欄（NV-ALT-1） |

三個 assignment 的 model 互不相同。Bindings m3 第 5 節沒有宣告任何 diversity 關係，本 record 不據此主張任何 assurance 加成；independence 的判定只依 (a)。

## 2. 範圍與閱讀

依治理 §4.4 與角色定義，本次只判斷 R2 之後仍在爭議中的 blocking：R2-22-01 是否成立、是否 blocking、owner 是否正確，以及 R1-22-01 是否確實已解決。沒有重跑完整 R1，沒有作 Final Adjudication、SIA、phase acceptance 或任何真實解封的決定。

讀過：Bindings m3 全文；`.claude/agents/gov-alternate-reviewer.md`；治理本文 §2.3～§2.5、§4.1～§4.6；Issue #22 原文（派工提供的檔案，本 reviewer 重算 SHA-256 為 `0ceb5ac5d71a4777ff54334aeb95a2e4943793a2c2c621512f007f3bddaa83f0`，等於派工所述）；`derivation-spec-e1.md` 的 IS-2、IS-5、IS-7、FM-8、§13 CL-E1-6、CL-E1-18、CL-E1-19、CL-E1-22；`decision-20261119-issue22-qda.md` 與 `decision-20261119-issue22-qda2.md` 全文；`decision-20261117-high-risk-categories.md` §3.3、§5；R1 record 與 R2 record 全文（R2 record 在 worktree 與主 checkout 的 SHA-256 都是 `dfc32de51fc63db5c7075a59717ea2ab8c2f2285f67aa86467d0a85131cf7be0`）；worklog `issue-22.md` §11、§12.1～§12.3、§12.5～§12.7；run record §6 事件 46～53 與 CP-2；`experiments/e1_lite/holdout_eval.py` 全文；`git diff e622df7..fdf027c -- experiments/e1_lite/holdout_eval.py` 全文；`tests/test_e1_holdout_eval.py` 的 helpers、fixtures、R-22-11、R-22-16 的故障替身與測試；`experiments/e1_lite/geometry.py` 中地標名稱的流向（`_check_landmarks`、`landmark_passes`、`select_segments`、`_identity`、`segment_rows`）；`freeze_manifest.py` 的 `parse_strict_json`。

## 3. 實際執行的檢查

全部在 worktree `cx22r2` 執行，Python 是 `.venv/Scripts/python.exe`（3.11.2）。Probe 腳本放在本 reviewer 的 session scratchpad（不在 repo、不在 worktree）；合成輸入與輸出都在 worktree 的 git-ignored `.venv/tmp/alt-22-*` 下。合成資料由既有 test helper 的公式與 E1-3 產生；這些數字都**不是 E1 Lite 的結果**。

| 檢查 | 結果 |
| --- | --- |
| `git rev-parse HEAD`、`git status --short`、`git log --oneline 46524b6..HEAD` | HEAD `fdf027c…`；唯一未追蹤檔是 R2 record；16 個 commits，實作 commits 為 `f81e7be`、`ebf86b2`、`5bca393` |
| `git diff --stat 46524b6..HEAD -- experiments tests src`；`git diff --stat e622df7..HEAD -- experiments tests src` | 整體只有 `holdout_eval.py`（+691）與 `test_e1_holdout_eval.py`（+1603）；correction 只改這兩檔（+520／−61） |
| `PYTEST_DEBUG_TEMPROOT=.venv/tmp .venv/Scripts/python.exe -m pytest -q -rxX` | **3583 passed in 148.91s**，exit 0；沒有 xfail／xpass／skip 摘要 |
| `grep -n -i "UnicodeEncodeError\|surrogate\|d800\|allow_nan\|_json_text\|TypeError" tests/test_e1_holdout_eval.py` | 無命中：沒有任何測試經過真正的序列化或編碼失敗 |
| Probe A／B：地標名稱含 JSON escape `\ud800`，HEAD 與 R1 原始碼（`git show e622df7:…` 在記憶體中載入）各以全新的合成工作區執行 API 與 CLI，再以同參數重跑 API 與 CLI | **重現 R2-22-01**，見 §5 |
| Probe A′：HEAD 的 API 例外內容 | `UnicodeEncodeError`，不是 `HoldoutRefused`，沒有 `stage`、`opened` 屬性；raise site `holdout_eval.py:606:evaluate → :494:_publish`；見 §5 |
| Probe C：同一包裝缺口的另一個入口（注入的非有限數，使 `allow_nan=False` 拋 `ValueError`） | HEAD：exit 1、`failed (ValueError)`；R1 原始碼：exit 2、完整階段陳述。見 §5 |
| Probe D：R1-22-01 的原探測（最底層 handle 寫入 128 bytes 後 ENOSPC），對 R1 原始碼（positive control）與 HEAD | R1 原始碼重現原 finding；HEAD 不再發生。見 §4 |
| Probe E：HEAD 的成功執行，以 audit hook 記錄封存目錄名稱的開啟模式 | 最終名稱只以 `r` 開啟；見 §4 |
| 交付前 `git status --short`、`git diff --exit-code`（worktree） | 仍只有 `?? docs/governance/records/audit/issue-22-c1-r2.md`；追蹤中的檔案沒有變更；`experiments/freeze/` 不存在 |

所有 probe 都以替身封鎖 `socket.socket`／`socket.create_connection`，並同時以替換的 `read_gpx` 計數器與 audit hook 的 `open` 事件計數 GPX。

## 4. R1-22-01：已解決

**判斷：RESOLVED。** 與 R2 的結論一致，依據是本 reviewer 自己的核對，不是引用 R2。

- **原始碼。** `_publish`（`holdout_eval.py:486`～`:519`）：暫存名稱以 `"xb"` 建立（`:496`）；write、flush、`os.fsync` 在 `with handle:` 內，close 成功後才到 `os.link`（`:507`）；`os.link` 是最終名稱唯一的建立方式；失敗時只對本次建立的暫存名稱呼叫 `_remove_staging`（`:475`，檢查 `.partial` 結尾）；發布後以 E1-2 的規則 B 函式讀回核對（`:514`～`:518`）。IS-2 檢查四個名稱（`:252`～`:262`）。與 CL-E1-22 第 (1)～(4) 項及 R-22-14、R-22-15 相符。
- **Positive control。** 以 R1 的探測方式（替換 `Path.open` 對 `"xb"` 回傳的 handle，寫入 128 bytes 並 flush 後拋 ENOSPC）對 R1 原始碼執行：最終名稱 `e1-holdout-archive.json` 留下 128 bytes、不是合法的嚴格 JSON，CLI 卻寫 `no archive was written`。原 finding 在本 reviewer 的環境中重現，所以這個探測有能力抓到該缺陷。
- **HEAD。** 同一個探測對 HEAD：被故障的名稱是 `e1-holdout-archive.json.partial`；結束後封存目錄只有 `e1-holdout-opened.json`（319 bytes）——最終封存檔與暫存名稱都不存在。CLI exit 2，標準錯誤為 `failed after opening holdout GPX files (no archive was written; the opened record stays in the archive folder): holdout evaluation refused (write_failed): the archive could not be published`，與實際狀態相符。同參數重跑 API（`HoldoutRefused`，`stage=before_gpx`，`holdout_already_opened`）與 CLI（exit 2）：`read_gpx` 0 次、audit GPX open 0 次，開封紀錄位元組不變。
- **成功路徑。** HEAD 的成功執行：封存目錄恰有兩個最終名稱，`st_nlink` 都是 1；封存目錄名稱的開啟事件依序是 `e1-holdout-opened.json.partial`（`x`）、`e1-holdout-opened.json`（`r`）、`e1-holdout-archive.json.partial`（`x`）、`e1-holdout-archive.json`（`r`）——最終名稱從未以寫入模式開啟。
- **測試。** `test_r22_16ab`（write／flush／fsync／close）、`_16c`、`_16d`、`_16e`、`_16f`、`_16g`、`_17a`、`_17b`、`_17c` 與改寫後的 `test_r22_11d…[archive_write_failure]` 都包含在本次的 `3583 passed` 中。本 reviewer 讀過故障替身（`_FaultyHandle`、`_fault_on_staging`、`_link_fault`、`_unlink_fault`）：故障點在真正的暫存檔 handle 或 `os` 函式上，部分位元組確實寫入之後才拋錯，符合 R-22-16 對故障層級的要求。

R1-22-01 要求的修正（不留下部分的最終封存檔、陳述與狀態一致、經過真正 writer 的測試、同參數重跑 0 GPX）都有證據。沒有未解的部分。

## 5. R2-22-01：成立、blocking、implementation defect

### 5.1 是否成立：成立

**原因（讀 diff 確認）。** Correction 把兩個寫入點的 `except (OSError, ValueError, TypeError)` 改成 `except _PublishError`（`holdout_eval.py:579`、`:607`）。`_publish` 只把 `OSError` 轉成 `_PublishError`；`:494` 的 `text.encode("utf-8")` 不在任何 `try` 內，`:578`、`:606` 的 `_json_text(...)` 是呼叫 `_publish` 之前求值的引數，其例外也不是 `_PublishError`。因此 `e622df7` 會轉成 `HoldoutRefused(stage=…)` 的 `ValueError`（含其子類 `UnicodeEncodeError`）與 `TypeError`，在 HEAD 直接穿出 `evaluate`，CLI 落到 `:679`～`:681` 的通用分支，只印例外型別。`_PublishError` 的說明自己寫 kind `write` 涵蓋「or the text itself」，但 `_publish` 對文字只檢查型別與 CR。

**觸發是自然輸入，不是注入。** 地標檔是 ASCII bytes，名稱以 JSON escape 寫成 `"Synthetic \ud800"`。`parse_strict_json` 接受它，`_landmarks` 的 CL-E1-18 檢查通過（非空字串、不重複），E1-3 凍結同一份位元組（只雜湊、不解析）。名稱經 `geometry.landmark_passes` → `select_segments` → `_identity` 進入封存檔的 `trips[].segments[]`，所以到序列化之後、編碼時才失敗。本 reviewer 沒有替換任何計算或寫入函式。

**重現（HEAD 與 R1 原始碼，各自全新的合成工作區）。**

| | HEAD `fdf027c` | R1 原始碼 `e622df7` |
| --- | --- | --- |
| API | `UnicodeEncodeError`；不是 `HoldoutRefused`；沒有 `stage`、`opened` | `HoldoutRefused`，`stage=holdout_opened`，`reason=write_failed` |
| CLI | exit 1；`failed (UnicodeEncodeError)` | exit 2；`failed after opening holdout GPX files (no archive was written; the opened record stays in the archive folder): holdout evaluation refused (write_failed): the archive could not be created` |
| GPX | `read_gpx` 12 次（保留行程 3 次）；audit open 12（保留行程 3） | 相同 |
| 封存目錄 | 只有 `e1-holdout-opened.json`；沒有封存檔，沒有 `.partial` | 相同 |
| 同參數重跑 API／CLI | `before_gpx`／`holdout_already_opened`；exit 2；GPX 0 次；開封紀錄不變 | 相同 |

可重現的核心（Git Bash，worktree 根目錄；本 reviewer 實際執行過這一段，輸出為 `exit: 1 | stderr: 'failed (UnicodeEncodeError)' | stdout empty: True`、`read_gpx: 12 | holdout: 3`、`archive folder: ['e1-holdout-opened.json']`）：

```bash
PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe - <<'EOF'
import io, json, shutil, socket, sys, tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path("src").resolve()))
sys.path.insert(0, str(Path("tests").resolve()))
import test_e1_holdout_eval as t
root = Path(tempfile.mkdtemp(prefix="alt-22-core-", dir=Path(".venv/tmp").resolve()))
class Factory:
    def mktemp(self, name):
        p = root / name
        p.mkdir()
        return p
base = (getattr(t.base, "__wrapped__", None) or t.base._get_wrapped_function())(Factory())
shutil.copytree(base, root / "case")
ws = t.Workspace(root / "case")
obj = json.loads(t._landmarks_bytes().decode("utf-8"))
obj["landmarks"][0]["name"] = "Synthetic " + chr(0xD800)
data = (json.dumps(obj, ensure_ascii=True) + "\n").encode("utf-8")   # ASCII bytes holding the escape \ud800
manifest, frozen, landmarks = t._freeze_with_landmarks(ws, "sur", data)  # E1-3 freezes these very bytes
argv = ["--manifest", str(manifest), "--frozen-dir", str(frozen), "--gpx-dir", str(ws.gpx),
        "--trip-manifest", str(ws.trips), "--landmarks", str(landmarks), "--archive-dir", str(ws.archive_dir)]
reads, real_read = [], t.he.read_gpx
def counting(path):
    reads.append(Path(path).name)
    return real_read(path)
def deny(*a, **k):
    raise AssertionError("network denied")
def in_ws(**kw):
    return t.REAL_EVALUATE(**{"repo_root": ws.repo, "now": t.EVAL_NOW, **kw})
out, err = io.StringIO(), io.StringIO()
with patch.object(t.he, "read_gpx", counting), patch.object(t.he, "evaluate", in_ws), \
        patch.object(socket, "socket", deny), patch.object(socket, "create_connection", deny):
    with redirect_stdout(out), redirect_stderr(err):
        rc = t.he.main(argv)
print("exit:", rc, "| stderr:", ascii(err.getvalue().strip()), "| stdout empty:", out.getvalue() == "")
print("read_gpx:", len(reads), "| holdout:", len([r for r in reads if r in t._holdout_names()]))
print("archive folder:", sorted(p.name for p in ws.archive_dir.iterdir()))
EOF
```

與 R2 的重現相比，本 reviewer 的做法有一處不同：R2 改寫既有清單的地標雜湊，這裡是讓 E1-3 重新凍結含該名稱的地標檔。兩種做法結果一致，所以 finding 不依賴改寫清單。

**R2 的陳述中本 reviewer 核對為正確的部分**：觸發條件、原因的兩個行號、R1／HEAD 的行為差異、首次執行的 12／3 次 GPX、封存目錄的狀態、重跑仍被拒絕。**沒有發現 R2 的陳述有誤。**

### 5.2 是否 blocking：是（Medium，維持）

依治理 §4.3，blocking 須依 accepted contract 或 operating scope 內的具體實質風險。本 finding 主張的是契約違反，而且成立：

- **CL-E1-19 第 (3) 項**（`derivation-spec-e1.md` §13；`decision-20261119-issue22-qda.md` §2.3 第 3 項）：「E1-6 的每一個失敗都屬於下列三種之一，例外（屬性）與 CLI 的標準錯誤都必須明確區分」；第三種涵蓋自第一次嘗試開啟保留行程起「之後的任何失敗（……封存檔寫入失敗等）。CLI 必須寫明保留行程已被開啟、沒有寫出封存檔、開封紀錄留在封存目錄」。HEAD 在這個失敗上兩者都沒有。
- **R-22-10 (c)**：三種失敗階段在 `HoldoutRefused` 上可區分。HEAD 拋出的不是 `HoldoutRefused`。
- **CL-E1-22 第 (3) 項／R-22-14**：封存檔的發布失敗屬「開啟了保留行程」，CLI 如實寫明是否沒有寫出封存檔。§3.5 第 1 項把 `allow_nan=False` 與 UTF-8 編碼寫成發布的一部分；這兩步的失敗就是發布失敗。
- 模組說明自己的陳述（「Every failure belongs to one of three stages…」）在 HEAD 不成立。

**本 reviewer 考慮過、但不足以推翻 blocking 的反方理由：**

1. *觸發輸入很不自然。* 真實地標名稱出現未配對代理字元的機率很低，這支持 Medium 而不是 High。但契約寫的是「每一個失敗」，而且同一個包裝缺口不只這一個入口：Probe C 以注入的非有限數使 `_json_text` 的 `allow_nan=False` 拋 `ValueError`，HEAD 同樣是 exit 1、`failed (ValueError)`，R1 原始碼則有完整的階段陳述。`allow_nan=False` 正是 R-22-5 與 CL-E1-22 §3.5 規定的防護，它一旦生效，結果就是這個沒有階段的失敗。（Probe C 是注入的故障，只用來界定 root cause 的範圍；本 reviewer 沒有找到讓非有限數進入封存內容的自然輸入，也沒有窮舉。）
2. *隔離仍然成立。* 核對為真：開封紀錄保留、重跑在開啟任何 GPX 之前被拒絕、沒有部分的封存檔、沒有殘留的暫存名稱、CLI 沒有回顯任何值。這也是 Medium 的理由。但 CL-E1-19 的階段陳述本身就是契約內容，目的是讓 acceptor 知道保留行程是否已被開啟（AR-22-1 與 AR-22-2、AR-22-5 的分界）；HEAD 在保留行程已開啟的情形下只說 `failed (…)`。
3. *通用分支在 R1 就存在。* 是，但 R1 的 subject 把這類失敗接成 `HoldoutRefused(stage=holdout_opened)`；改變行為的是 correction。這屬於治理 §4.4 R2 第 3 項「修正直接產生或暴露的 blocking defects」，R2 提出它沒有超出 closure review 的範圍。

另一項支持性的事實（屬同一缺陷的影響，不是新 finding）：HEAD 穿出的 `UnicodeEncodeError` 的 `object`／`args[1]` 是整份封存文字（合成執行中 96057 個字元，含全部保留行程代號）；`str(e)` 不含它，`repr(e)` 含它。受審範圍內唯一的呼叫者是 `main`，只印型別，所以**沒有外洩，本 record 不主張外洩**。`HoldoutRefused` 的設計是訊息與屬性都不帶值；這個未包裝的例外不具備這個性質。

本 Ticket 標示 H-3。依 `decision-20261117-high-risk-categories.md` §5 的最低核對範圍，「每項結果與狀態陳述都能對應到實際執行的 evidence」：保留行程已開啟的失敗狀態沒有對應的陳述。

### 5.3 Owner 與分類：#22 Executor 的 implementation fix；不是 design／requirement 問題

- 契約對這個失敗該怎麼回報已經寫定（§5.2 的條文），沒有需要 DA 補的語義。修正屬契約內的 HOW：讓兩個發布點上「文字本身」的失敗（序列化與 UTF-8 編碼）回到 CL-E1-19／CL-E1-22 的階段與陳述——開封紀錄的發布點屬「只開啟了配速行程」，封存檔的發布點屬「開啟了保留行程」——不回顯值；並補一個經過真正序列化／編碼路徑的 regression 測試（API 的階段、CLI 的陳述、封存目錄的狀態、同參數 API／CLI 重跑 0 GPX）。只需要改 CL-E1-22 §4.3 允許的三個檔，不需要修改 E1-2。這與 R2 寫的 required fix 一致，本 reviewer 同意，不另行設計做法。
- 開封紀錄的發布點（`:578`）有同一個結構缺口。該處的值來自已通過 E1-2 核對的凍結清單與時鐘，本 reviewer 沒有找到自然觸發，也沒有窮舉；它與封存檔的發布點經同一個函式，屬同一個 root cause，不是另一項 finding。
- **「另定地標 `name` 的字元限制」不能取代這項修正，也不是解決 R2-22-01 所必需。** 不能取代：Probe C 顯示同一缺口不經地標名稱也會出現。不必需：契約已要求每一個失敗都有階段。若有人要走這條路，它是 CL-E1-18 的語義變更，會連動 #23（R-23-15、R-23-16、SE1-AC4 要求 E1-6 與 E1-7 對同一組地標檔案例的接受與拒絕一致）與 G-10，**required authority = Design Authority**；Executor 與 Reviewer 都不得自行加上。R2 對這一點的判斷正確。

## 6. Routing 觀察（non-blocking，不延長本 cycle）

**O-ALT-22-01 — CL-E1-18 是否排除無法以 UTF-8 編碼的字串（契約語義，routing signal）。**

- 事實：CL-E1-18 第 (3) 項只要求 `name`、`source` 是非空字串；第 (5) 項引用的 CL-E1-6 列出重複的鍵、非有限數、非 UTF-8、BOM。以 escape 寫成的未配對代理字元不在其中，`parse_strict_json` 也接受。所以依現行條文，這樣的地標檔合格、通過 IS-2，卻必然在保留行程開啟之後才失敗。
- 影響：R2-22-01 修正之後，這個失敗會被如實回報，但那一次保留行程的讀取已經用掉；而缺陷在開啟任何 GPX 之前，就能從已核對的地標位元組判定。CL-E1-18 第 (7)、(8) 項的用意是不合格的地標檔在讀取保留行程之前被發現。
- 這是契約是否足夠的問題，依治理 §4.2 是 routing signal，**不是對 implementation 的 blocking finding**，本 reviewer 不自行補寫 requirement。**Required authority = Design Authority**（是否把這類字串列為 CL-E1-18 的不合格、E1-6 與 E1-7 是否一致適用、G-10 產生時是否核對）。時點上與 #23 尚未開始、W-E1-RUN 尚未執行有關，由 Orchestrator 依治理 §2.4 route；它不是已接受的新工作。

**C-R2-22-01（目錄 fsync，R2 記為 Low、non-blocking）。** 不在本次待判的 blocking 之內，本 reviewer 沒有重新審查，也沒有發現需要改變其分類的證據；R2 的 disposition 與 owner 不變。

## 7. 逐項判斷與 required authority

| 項目 | 判斷 | Required authority／下一步 |
| --- | --- | --- |
| R1-22-01 | **已解決**（§4） | 無 |
| R2-22-01 | **成立；Medium、blocking；implementation defect；未解**（§5） | 依治理 §4.4，Alternate Review 後仍未解的問題進 **Final Adjudication**（Final Adjudicator）。修正的 owner 是 **#22 Executor**；修正本身不需要 Design Authority。本 finding 主張契約違反，且本 Ticket 屬 H-3：處置的邊界見治理 §4.5 與 `decision-20261117-high-risk-categories.md` §5，由 Final Adjudicator 適用，本 record 不作裁決 |
| 以地標 `name` 的字元限制代替修正 | 不能取代、也非必需（§5.3） | 若要採用：**Design Authority** |
| O-ALT-22-01 | 契約語義的 routing signal；non-blocking | **Design Authority** |
| C-R2-22-01 | 未重新審查；維持 R2 的 non-blocking disposition | 依 R2 record §7 |

本 reviewer 沒有發現 R2 之後有其他 blocking。沒有提出 capability escalation（E-AR 不採用；證據與分析足以判定兩項 finding）。

## 8. NOT VERIFIED

| ID | 事項 | Required authority／處置 |
| --- | --- | --- |
| NV-ALT-1 | 本 assignment 全程的 model／effort binding。證據是本 subagent 的 transcript，不在本 reviewer 可核對的範圍；讀到的 run record 尚無本次派工事件 | **dispatcher／Orchestrator**：依 Bindings 第 3.6 節核對全部 assistant 訊息後記入 run record §6 的本次事件；核對完成前，本 record 不得被當作已通過 binding gate 的產出 |
| NV-ALT-2 | 真實 GPX、真實行程對照表、真實凍結清單與地標檔、真實封存目錄的行為（hard link、fsync）、任何 E1 Lite 結果。沒有 RB-7 授權，也沒有嘗試取得 | **acceptor**（RB-7、G-13、AR-22-1～AR-22-5）；真實執行 **NOT RUN** |
| NV-ALT-3 | 真實地標檔是否可能含無法編碼的字串、真實資料是否可能使非有限數進入封存內容。G-10 尚未執行（BLOCKED，acceptor） | **acceptor**（G-10）；語義部分見 O-ALT-22-01（Design Authority） |
| NV-ALT-4 | worklog §12.5 的 67 種 mutation 的原始腳本與逐項輸出（在 Executor 的 scratchpad，不在 repo）。本 reviewer 沒有重跑，也沒有以它作為任何判斷的依據 | **Executor／Orchestrator**，需要時提供 |
| NV-ALT-5 | AC(1)～AC(7)、R-22-1～R-22-13 的逐項 regression。不在 Alternate Review 的範圍；本 reviewer 只確認全套 3583 個測試通過，其餘依 R1、R2 record | 無（非本次範圍） |

VERDICT: UNRESOLVED (R2-22-01)
