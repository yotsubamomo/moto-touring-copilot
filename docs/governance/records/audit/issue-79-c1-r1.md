# Audit Record — Issue #79（ING-1）：讀取上傳的檔、行程清單的格式與合併規則（`history/reading.py`、`history/ledger.py`）— Cycle 1 R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-ING v1（`docs/governance/records/decisions/derivation-spec-ing.md` §5 DD-ING-1～5、DD-ING-9～11、DD-ING-14；§6.0 共通規則；§6.1 ING-1；§9；§12；以及 `decision-20261203-issue79-qda.md`（`cdc79ba`）追加之 §16 CL-ING-1～3）→ GitHub Issue #79（body UTF-8 SHA-256：`8395d38dc4c0a9b41cdbc3672f4ad7029ebdcc0118f6441215c40e4df80ebab9`，與 run record §4 一致）；高風險類別依 `decision-20261117-high-risk-categories.md` §3–§5 |
| Subject | Worktree detached HEAD `6beefdb`；BASE `bfed5e1`；受審實作 commits：`583f894`（新增 `src/moto_copilot/history/__init__.py`、`src/moto_copilot/history/reading.py`、`src/moto_copilot/history/ledger.py`、`tests/history_synthetic.py`、`tests/test_history_reading.py`、`tests/test_history_ledger.py`）與 R1 前之 targeted correction `50c62a2`（依 CL-ING-1／CL-ING-2 修改 `src/moto_copilot/history/ledger.py` 與 `tests/test_history_ledger.py`）；worklog commits `cb78288`、`6beefdb`（`docs/governance/records/worklog/issue-79.md`） |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（含 cycle 1 內 R1 前依 DA 裁決所做之 CL-ING-1／CL-ING-2 targeted correction；**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（agy，Minimal Operational Governance v2.2；Bindings m8／m9 O-7） |
| Run record | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 330 為本次派工；事件 326 為 ING-1 派工；事件 328 為 DA 裁決；事件 30 為 Bindings m8 生效） |
| 日期 | 2026-12-03 |

## 1. Assurance（Bindings 第 3.3、3.7、5 節）

### (a) Context independence 四項 properties

1. **Independent context**：本審查於全新 agy conversation 以 `--new-project` 啟動，未繼承 Executor 或派工者對話；僅以 bounded pack 作為入口，自行讀取契約、原始碼與測試形成獨立判斷。
2. **Verifiable binding**：agy 自 Bindings m8（run record 事件 30）起為 preferred `primary_reviewer`（O-7）。本次派工（run record 事件 330）與 Executor（事件 326）之正式 binding 證據由派工者於 `docs/governance/records/run/run-20261127-oc1-run7.md` 核對並記錄（Bindings §3.3 (3)）；本審查者記為 **NOT VERIFIED**（待派工者核對）。
3. **Autonomous access**：本審查者於專用 git worktree 內自行讀取契約、原始碼、重用之 `ingest/` 模組與測試，執行目標 pytest、獨立 `python -I` 匯入閉包核對、邊界值探測，並於 agy scratch 目錄複本執行 10 項獨立突變測試；未讀取 worktree 以外之 repo 路徑，未接觸 `data/`、`.env`、任何憑證或網路服務，未執行 `experiments/` 下任何腳本。
4. **Self-written record**：本檔 `docs/governance/records/audit/issue-79-c1-r1.md` 由本審查者自行寫入，為本 worktree 內唯一新增之檔案，未修改、未 stage 亦未 commit 任何既有檔案。

### (b) Model diversity

- **Executor**：依 run record 事件 326、328 與 worklog §2 宣告為 `gov-executor`（`claude-opus-5-5`／`high`；正式 binding 核對由派工者於 run record 記錄）。
- **Primary Reviewer**：agy，Gemini 4 Neon (Medium)（session 層級 binding 證據由派工者於 run record 事件 330 記錄）。
- **結論**：雙方宣告分屬不同模型家族，惟正式 binding 核對尚未由本審查者驗證（屬派工者職責），依規則記為 **no model diversity claim**。

## 2. 審查範圍與執行之核對

### 2.1 工作樹檔案與 SHA-256 核對

確認 `src/moto_copilot/history/` 僅含 `__init__.py`、`reading.py`、`ledger.py`（另含 `__pycache__`），並以 `Get-FileHash -Algorithm SHA256` 記錄六個 ING-1 檔案之雜湊：

- `src/moto_copilot/history/__init__.py`：`A00E9DCF8EA73C71E4D4BB56725987DF6684F231DD45E243F4B49F1B99AB62E2`
- `src/moto_copilot/history/reading.py`：`D6E456AB6E1A1A15BFEDF71601FAFAA57ECD6C0D8D5798E9640222EB364365DF`
- `src/moto_copilot/history/ledger.py`：`FD8448CCCA79C82447DD2F6CD26907105682BAACA341B54B5540C7636F2BF456`
- `tests/history_synthetic.py`：`0957114A095BFFED348422EA84C85F7BFB4DAE92848DEE372D585364BEEA6FE6`
- `tests/test_history_reading.py`：`2A9EAF3D1DBC11E9F8A347E765C8DAE7C28DAFFF23C92448E3A0F89FC8EC6D5F`
- `tests/test_history_ledger.py`：`2BB6B62A4C3C30DC8CCBC8AFDD49A2773C9431E7A7521BAEAC47B6CFDABD4F68`

### 2.2 目標測試執行（前景、使用 agy scratch `--basetemp`）

依派工之工具使用說明（agy sandbox 內完整套件曾停住且 `.venv/tmp` 可能觸發 `PermissionError`），未執行完整 pytest 套件（完整套件結果由派工者於 run record 另行提供）；僅於前景執行 ING-1 目標測試，全程帶入 `-p no:cacheprovider --basetemp=<agy scratch>`：

1. `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pytest_r1_a tests/test_history_reading.py tests/test_history_ledger.py`
   - 結果：**`153 passed in 2.02s`**，exit 0。
2. `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pytest_r1_b tests/test_history_reading.py tests/test_history_ledger.py`
   - 結果：**`153 passed in 1.78s`**，exit 0（無 xfail、無 xpass、無 skip）。
3. `Select-String -Path 'tests/test_history_reading.py','tests/test_history_ledger.py' -Pattern 'xfail|skip'`
   - 結果：僅命中 `skipped`／`skipped_reserved` 等領域識別字與測試名稱，確認兩檔無任何 `xfail` 或 `skip` 標記。

### 2.3 獨立 `python -I` 匯入閉包核對

於工作樹根目錄執行：

`python -I -c "import sys; sys.path.insert(0, 'src'); before = set(sys.modules); import moto_copilot.history; print('init_new:', sorted(m for m in set(sys.modules)-before if m.startswith('moto_copilot'))); import moto_copilot.history.reading, moto_copilot.history.ledger; print('all_ours:', sorted(m for m in sys.modules if m.startswith('moto_copilot'))); print('forbidden:', [m for m in sys.modules if m.split('.')[0] in ('logging','http','urllib','socket','ssl','requests','httpx','anthropic','openai','streamlit')])"`

- 結果：
  - `init_new`: `['moto_copilot', 'moto_copilot.history']`（`__init__.py` 不匯入任何子模組，符合 DD-ING-1）。
  - `all_ours`: `['moto_copilot', 'moto_copilot.history', 'moto_copilot.history.ledger', 'moto_copilot.history.reading', 'moto_copilot.ingest', 'moto_copilot.ingest.gpx', 'moto_copilot.ingest.segments']`（僅 `history` 與 `ingest` 及其子模組，未載入 `planner`、`app`、`kb`、`pace`、`validator`、`routing`、`routes`、`sources` 或 `ingest.__main__`）。
  - `forbidden`: `['urllib', 'urllib.parse']`（純字串解析模組，由 `ingest/gpx.py` 匯入 `pathlib` 間接帶入；無 `urllib.request`、`http`、`socket`、`ssl`、`logging` 或任何 LLM／HTTP／Streamlit 套件）。

### 2.4 獨立突變測試（於 agy scratch 目錄複本執行）

將 `src/`、`pyproject.toml`、`tests/conftest.py`、`tests/fixtures/contract_v02/mock_dataset.json`、`tests/history_synthetic.py`、`tests/test_history_reading.py`、`tests/test_history_ledger.py` 複製至 agy scratch 目錄，先驗證未突變基線通過（`rc=0`，`153 passed in 1.84s`），再逐一套用 10 項針對性突變並執行目標測試：

| # | 突變內容（目標檔） | 結果 | 輸出摘要 |
| --- | --- | --- | --- |
| M1 | 改為依輸入順序處理批次（`ledger.py` L299） | **KILLED** (`rc=1`) | `3 failed, 150 passed` |
| M2 | 改為依 `content_sha256` 由大到小處理、接受最大雜湊（`ledger.py` L299） | **KILLED** (`rc=1`) | `5 failed, 148 passed` |
| M3 | 不可讀取判定移到 `reserved`／`content` 之前（`ledger.py` L303–308） | **KILLED** (`rc=1`) | `5 failed, 148 passed` |
| M4 | 保留雜湊改為大小寫敏感比對（`ledger.py` L290） | **KILLED** (`rc=1`) | `1 failed, 152 passed` |
| M5 | 被接受的檔改為依輸入順序編號（`ledger.py` L325） | **KILLED** (`rc=1`) | `2 failed, 151 passed` |
| M6 | 略過保留項目比對、使 `holdout` 雜湊檔成為 `pace`（`ledger.py` L290–291） | **KILLED** (`rc=1`) | `6 failed, 147 passed` |
| M7 | 於 `reading.py` 加入 `import logging` 與 `logging.getLogger(__name__)` | **KILLED** (`rc=1`) | `4 failed, 149 passed` |
| M8 | 於 `StoreFormatError` 訊息加入檔名 `synthetic-leak.gpx`（`ledger.py` L78） | **KILLED** (`rc=1`) | `1 failed, 152 passed` |
| M9 | 編號起點改為只看 `pace` 項目（`ledger.py` L320） | **KILLED** (`rc=1`) | `9 failed, 144 passed` |
| M10 | 拿掉 `track_sha256` 去重複比對（`ledger.py` L309） | **KILLED** (`rc=1`) | `7 failed, 146 passed` |

10 項突變全部被殺死（`ALL_KILLED=True`）。

### 2.5 Git 狀態與凍結目錄檢查

於 sandbox 內執行 `git status --short; git rev-parse HEAD; git log --oneline bfed5e1..6beefdb; git diff --stat bfed5e1..6beefdb` 時，回傳 `fatal: not a git repository: D:/nchu/2026/AIoT/git_repository/moto-touring-copilot/.git/worktrees/ag79r1`（exit 1），係因專用 worktree 的 `.git` 指向 sandbox 外之主 repo 路徑，且依硬性禁令不得存取 worktree 以外路徑。因此 `git diff`（確認 `ingest/`、`pace/`、`contracts/`、`experiments/`、FM-6、兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py` 於 `bfed5e1..6beefdb` 未變更）與私有資料閘門 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 均記為 **NOT VERIFIED**（待派工者核對，見第 6 節）。

## 3. §6.1 AC 與 CL-ING-1／CL-ING-2／CL-ING-3 逐項核對

| 項目 | 程式碼證據 | 測試證據 | 結論 |
| --- | --- | --- | --- |
| `__init__.py`（DD-ING-1） | `history/__init__.py` L1–15：僅 docstring 與 `__all__ = []` | `test_history_reading.py` L315–321、L377–380 | PASS |
| AC(1) 雙雜湊鍵（DD-ING-2） | `reading.py` L55–65：`content_sha256`、`track_sha256`（`{lat:.6f},{lon:.6f},{timestamp:.3f}\n` UTF-8） | `test_history_reading.py` L45–96 | PASS |
| AC(2) 合格合成 GPX 與公開列 | `reading.py` L138–157：`read_gpx` → `build_rows(..., trip_id="T000", trip_role="pace", route_id=None)` → `to_public`；凍結 `UploadRead` | `test_history_reading.py` L101–120（含 `validate_derived_segments(..., "public") == []`） | PASS |
| AC(3) 四個原因代碼、邊界與無部分結果（DD-ING-3） | `reading.py` L35–39、L96–109、L138–157：`MAX_FILE_BYTES = 50*1024*1024`、`REASONS` 順序、超限不解析、拒絕時 `track_sha256=None`／`points=()`／`rows=()` | `test_history_reading.py` L125–220 | PASS |
| AC(4) `trimmed_track`（DD-ING-10） | `reading.py` L68–77：`clean_points(list(points), params, TripReport())` → `trim_ends` 切片，保留停留點、不抽稀、純函式 | `test_history_reading.py` L225–246 | PASS |
| AC(5) `store.json` 格式與往返位元相同（DD-ING-4） | `ledger.py` L47–68、L101–242：UTF-8、嚴格 JSON、禁止重複鍵、禁止 `NaN`/`Infinity`、封閉鍵集合、`^T[0-9]{3}$`、排序、角色／`origin`／雜湊規則、版本一致、確定性輸出 | `test_history_ledger.py` L49–216（47 項 `BAD_FORMAT` + 9 項 `BAD_BYTES` + 往返核對） | PASS |
| AC(6) 合併、保留略過、編號與 `T999` 上限（DD-ING-5） | `ledger.py` L283–330：`reserved`／`content`／`track` 去重複、null 保留雜湊不比對、起點取全部角色最大號 + 1、既有項目不變、超過 `T999` 整批 `MergeRefused("trip_id_exhausted")`、無接受時回傳原 `state` | `test_history_ledger.py` L259–460 | PASS |
| CL-ING-1（排列不變與最小雜湊規則） | `ledger.py` L299–316：依 `(reads[i].content_sha256, i)` 排序處理、判定寫回 `verdicts[index]`；同批同軌跡不同位元組時最小 `content_sha256` 優先接受、其餘為 `track` | `test_history_ledger.py` L352–377（8 輸入全部 40320 排列含批內軌跡重複與不可讀保留檔）、L389–403（3 變體 6 排列＋2 變體 2 排列核對最小雜湊） | PASS |
| CL-ING-2（判定先後 `reserved`→`content`→不可讀取→`track`→接受） | `ledger.py` L303–316：完全符合規定先後，位元組比對在 `read.reason` 之前 | `test_history_ledger.py` L406–434（三種新增案例皆覆蓋：`holdout`/`excluded` 不可讀→`reserved`、清單 `pace` 不可讀→`content`、同批兩份相同不可讀→原因代碼＋`content`） | PASS |
| CL-ING-3（非 `pace` 雜湊大小寫不分比對與唯一性） | `ledger.py` L129–130（接受 `_HEX64`）、L168（`StoreState` 唯一性以 `.lower()` 檢查）、L290（`plan_merge` `known_content` 以 `.lower()` 建鍵，而 `UploadRead.content_sha256` 經 `_is_sha256` 保證小寫） | `test_history_ledger.py` L67–69、L141、L303–306；另經獨立突變 M4 驗證 | PASS |
| `seed_state`（DD-ING-11 項目核對） | `ledger.py` L333–360：角色對應（`pace`／`holdout`／其餘→`excluded`）、拒絕非 `confirmed` `role_status`、忽略額外鍵（如 `source_file`）、依 `trip_id` 排序並經 `StoreState` 核對雜湊唯一性；不開檔／不雜湊／不 stat | `test_history_ledger.py` L470–513 | PASS |
| AC(7) 匯入閉包與零 I/O／零環境變數 | `reading.py` L25–33、`ledger.py` L40–45；無任何開檔、stat、環境變數、網路或 log 呼叫 | `test_history_reading.py` L298–448（AST、`python -I`、audit hook、`_EnvironWatch`）及本審查 §2.3 | PASS |
| AC(8) 錯誤訊息與 `repr` 無敏感資訊（DD-ING-9） | `reading.py` L114–117、`ledger.py` L71–94、L139–142、L180–184、L277–280：`repr` 僅計數／存在與否，錯誤為固定訊息＋規則或原因代碼，無 chained exception | `test_history_reading.py` L251–270、`test_history_ledger.py` L521–554；另經獨立突變 M8 驗證 | PASS |
| AC(9) 突變測試涵蓋 | — | 涵蓋所有必要突變，並由本審查 §2.4 獨立 10 項突變驗證全部 KILLED | PASS |

## 4. 高風險類別核對（`decision-20261117-high-risk-categories.md` §5）與 C-4／C-5 判定

### 4.1 高風險類別最低核對

- **H-2（私有 GPX 處理）**：`reading.py` 與 `ledger.py` 皆為純記憶體函式，不開檔、不寫檔、不寫 log、不連網、不輸出檔名／路徑／座標／時間／雜湊；`UploadRead.rows` 經 `ingest.to_public` 移除 `start_time` 並通過公開版契約檢查；測試皆使用 `tests/history_synthetic.py` 產生之合成座標（10°N、20°E 附近）與 2030 年時刻。`git ls-files` 閘門因 sandbox 限制記為 NOT VERIFIED（見第 6 節）。
- **H-3（計數與判定誠信、保留行程隔離、用語）**：`MergePlan` 之 `n_added`、`skipped`、`skipped_reserved`、`unreadable` 與 `verdicts` 一致；與 `holdout`／`excluded` 位元組相同之上傳檔（含大寫雜湊與不可讀取檔）一律判為 `reserved`、計入 `skipped_reserved`，絕不成為 `pace`；程式從不開啟、雜湊或 stat 保留／排除行程檔案（雜湊僅由呼叫者傳入）；docstring 與註解無違規用語（已註明 `MAX_FILE_BYTES` 為未以真實檔案驗證之 MVP 設定）。
- **H-4（拒絕而不猜測、fail-closed）**：不可讀取或非 GPX 輸入回傳 `REASONS` 中之固定原因代碼且不帶部分結果（由 `UploadRead.__post_init__` 強制）；`store.json` 任一規則不符拒絕整份；`T999` 用完拒絕整批；`seed_state` 遇非 `confirmed` 或重複雜湊拒絕整份。

### 4.2 Executor C-4 與 C-5 獨立判定

- **C-4（`reading.py` L125–135 `_usable(points)` 將 `nan`/`inf` 座標與無法換算之時間判為 `not_gpx`）**：獨立檢視 `src/moto_copilot/ingest/gpx.py` L28（`float(...)` 接受 `nan`／`inf`）與 `src/moto_copilot/ingest/segments.py` L77（`haversine_m` 遇 `inf` 拋出 `ValueError`）並實測極端時間（`1900`、`0001`、`9999-12-31T23:59:59-01:00`）與 `-inf`／`lat=999`。在不修改凍結 `ingest/` 的前提下，`_usable` 防止非有限座標與溢位時間在 `build_rows` 或 `track_sha256` 造成未捕捉例外或產生無效路段，完全符合 DD-ING-3（「非數值」→ `not_gpx`）與 H-4（拒絕而不猜測）。判定為合理實作細節，**不列為 finding**。
- **C-5（真實資料位元組／軌跡穩定性、50 MB 上限於真實檔之適用性、expat 實體展開防護之跨環境行為）**：屬真實資料驗證範圍，記為 **NOT VERIFIED**（required authority = acceptor，RB-7），不作為 finding 依據。

## 5. Findings

**無（0 blocking findings；0 non-blocking findings）。**

## 6. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次派工（事件 330）與 Executor（事件 326）之正式 binding 證據 | 依 Bindings §3.3 (3) 由派工者於本審查回傳後核對並記入 run record | 派工者（Orchestrator） |
| `git diff bfed5e1..6beefdb`（確認 `ingest/`、`pace/`、`contracts/`、`experiments/`、FM-6、兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py` 未變更，且實作僅涵蓋 §6.1 六檔） | agy sandbox 內執行 `git` 失敗（worktree `.git` 指向 sandbox 外之主 repo 路徑） | 派工者（Orchestrator） |
| 私有資料閘門 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0 | 同上（sandbox 內無法執行 `git`） | 派工者（Orchestrator） |
| 完整 pytest 套件與 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | 依派工工具使用說明，agy sandbox 內不執行完整套件，由派工者於 run record 另行提供 | 派工者（Orchestrator） |
| C-5：真實 GPX 重新匯出時位元組／軌跡穩定性與 50 MB 上限適用性（SPEC-ING §9 已知不涵蓋） | 需要真實私有騎乘資料，受 RB-7 限制 | acceptor |

Verdict: PASS
