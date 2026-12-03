# Audit Record — Issue #80（ING-2）：保存區、Profile 更新與由行程對照表建立（`history/store.py`、`history/__main__.py`）— Cycle 1 R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-ING v1（`docs/governance/records/decisions/derivation-spec-ing.md` §5 DD-ING-1、DD-ING-5～11、DD-ING-14；§6.0 共通規則；§6.2 ING-2；§9；§12；§16 CL-ING-1～3（`cdc79ba`，`decision-20261203-issue79-qda.md`）；§17 CL-ING-4～6（`916f795`，`decision-20261203-issue80-qda.md`））→ GitHub Issue #80（body UTF-8 SHA-256：`e7612606f96cfeb91e6fe40a0946a6e2e4c923945dcc95b95e9ab743d42a762c`，與 run record §4 一致）；高風險類別依 `decision-20261117-high-risk-categories.md` §3–§5 |
| Subject | Worktree detached HEAD `916f795`；BASE `18fd8fe`；受審實作 commit `84044d1`（新增 `src/moto_copilot/history/store.py`、`src/moto_copilot/history/__main__.py`、`tests/test_history_store.py`、`tests/test_history_seed.py`，並僅以追加方式擴充 `tests/history_synthetic.py`）與 worklog commit `fbd780a`（`docs/governance/records/worklog/issue-80.md`）；`18fd8fe..916f795` 內其他 commits（KB-2 紀錄、run record、DA 裁決 `916f795`）非受審實作對象 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（agy，Minimal Operational Governance v2.2；Bindings m8／m9 O-7） |
| Run record | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 338 為本次派工；事件 334 為 ING-2 派工；事件 337 為 Executor 回報與 DA 交辦；事件 30 為 Bindings m8 生效） |
| 日期 | 2026-12-03 |

## 1. Assurance（Bindings 第 3.3、3.7、5 節）

### (a) Context independence 四項 properties

1. **Independent context**：本審查於全新 agy conversation 以 `--new-project` 啟動，未繼承 Executor 或派工者對話；僅以 bounded pack 作為入口，自行讀取契約、原始碼、重用模組與測試，獨立形成判斷。
2. **Verifiable binding**：agy 自 Bindings m8（run record 事件 30）起為 preferred `primary_reviewer`（O-7）。本次派工（run record 事件 338）與 Executor（事件 334）之正式 binding 證據由派工者於 `docs/governance/records/run/run-20261127-oc1-run7.md` 核對並記錄（Bindings §3.3 (3)）；本審查者記為 **NOT VERIFIED**（待派工者核對）。
3. **Autonomous access**：本審查者於專用 git worktree 內自行讀取契約、`history/`、`ingest/__main__.py`、`pace/table.py` 與測試，於前景執行目標 pytest、獨立 `python -I` 匯入閉包核對，並於 agy scratch 目錄複本執行 10 項獨立突變測試與邊界情境驗證；未讀取 worktree 以外之 repo 路徑，未接觸 `data/`、`.env`、任何憑證或網路服務，未執行 `experiments/` 下任何腳本，且 `seed` 僅對 scratch 內合成資料夾執行。
4. **Self-written record**：本檔 `docs/governance/records/audit/issue-80-c1-r1.md` 由本審查者自行寫入，為本 worktree 內唯一新增之檔案，未修改、未 stage 亦未 commit 任何既有檔案。

### (b) Model diversity

- **Executor**：依 run record 事件 334、337 與 worklog §2 宣告為 `gov-executor`（`claude-opus-5-5`／`high`；正式 binding 核對由派工者於 run record 記錄）。
- **Primary Reviewer**：agy，Gemini 4 Neon (Medium)（session 層級 binding 證據由派工者於 run record 事件 338 記錄）。
- **結論**：雙方宣告分屬不同模型家族，惟正式 binding 核對尚未由本審查者驗證（屬派工者職責），依規則記為 **no model diversity claim**。

## 2. 審查範圍與執行之核對

### 2.1 工作樹檔案與 SHA-256 核對

以 `Get-FileHash -Algorithm SHA256` 核對 ING-2 五個檔案與 ING-1 三個原始碼檔案：

- `src/moto_copilot/history/store.py`：`7FCD81D6285132329F622279FBAC785A3F23542BC10633089BF0D65C6857391D`
- `src/moto_copilot/history/__main__.py`：`914BE72C285A0E9626CA0D4FC3ED844F2775CECBF5C1E376C306A8EA5CF0386B`
- `tests/history_synthetic.py`：`D2ABA7900B71C7B350FB157E0C256DAB4582846D50F0CA81A1950E8F169C63D9`
- `tests/test_history_store.py`：`CB243B816711953BA1415EDB1042A38BAA770FDEDE2ECF931F92F0A8BE088CFC`
- `tests/test_history_seed.py`：`E0435CB6466B84B3A0F20A642745389F3D106BD8A01F8526E5EC1AF9C5FE1D82`
- ING-1 原始碼檔案與 `issue-79-c1-r1.md` §2.1 雜湊逐位元一致（確認未遭修改）：
  - `src/moto_copilot/history/__init__.py`：`A00E9DCF8EA73C71E4D4BB56725987DF6684F231DD45E243F4B49F1B99AB62E2`
  - `src/moto_copilot/history/reading.py`：`D6E456AB6E1A1A15BFEDF71601FAFAA57ECD6C0D8D5798E9640222EB364365DF`
  - `src/moto_copilot/history/ledger.py`：`FD8448CCCA79C82447DD2F6CD26907105682BAACA341B54B5540C7636F2BF456`

另以 `Select-String` 掃描五個 ING-2 檔案，確認無任何 `data/`、`.env` 或本機使用者絕對路徑字樣。

### 2.2 目標測試執行（前景、使用 agy scratch `--basetemp`）

依派工之工具使用說明（agy sandbox 內完整套件曾停住且 `.venv/tmp` 可能觸發 `PermissionError`），未執行完整 pytest 套件（完整套件結果由派工者於 run record 另行提供）；僅於前景執行目標測試，全程帶入 `-p no:cacheprovider --basetemp=<scratch>`：

1. `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pytest_r1_a tests/test_history_store.py tests/test_history_seed.py tests/test_history_reading.py tests/test_history_ledger.py`
   - 結果：**`256 passed in 10.18s`**，exit 0。
2. `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pytest_r1_b tests/test_history_store.py tests/test_history_seed.py tests/test_history_reading.py tests/test_history_ledger.py`
   - 結果：**`256 passed in 10.95s`**，exit 0（無 xfail、無 xpass、無 skip）。
3. `Select-String -Path tests/test_history_store.py,tests/test_history_seed.py,tests/test_history_reading.py,tests/test_history_ledger.py -Pattern "xfail|skip|skipif"`
   - 結果：僅命中 `skipped`、`skipped_reserved`、`skip` 區域變數與測試名稱，確認四檔無任何 `xfail`、`skip` 或 `skipif` 標記。

### 2.3 獨立 `python -I` 匯入閉包核對

於工作樹根目錄執行：

`python -I -c "import sys; sys.path.insert(0, 'src'); import moto_copilot.contracts, moto_copilot.pace, moto_copilot.ingest; before = set(sys.modules); import moto_copilot.history.store, moto_copilot.history.__main__; new = sorted(set(sys.modules) - before); print('ours:', sorted(m for m in sys.modules if m.startswith('moto_copilot'))); print('has_ingest_main:', 'moto_copilot.ingest.__main__' in sys.modules); print('non_stdlib_new:', [m for m in new if m.split('.')[0] not in sys.stdlib_module_names and not m.startswith('moto_copilot.history')]); print('forbidden:', [m for m in sys.modules if m.split('.')[0] in ('logging','http','socket','ssl','requests','httpx','anthropic','openai','streamlit')])"`

- 結果：
  - `ours`：`['moto_copilot', 'moto_copilot.contracts', 'moto_copilot.contracts.schemas', 'moto_copilot.contracts.validate', 'moto_copilot.history', 'moto_copilot.history.__main__', 'moto_copilot.history.ledger', 'moto_copilot.history.reading', 'moto_copilot.history.store', 'moto_copilot.ingest', 'moto_copilot.ingest.gpx', 'moto_copilot.ingest.segments', 'moto_copilot.pace', 'moto_copilot.pace.table']`
  - `has_ingest_main`：`False`（`ingest.__main__` 僅於呼叫 `seed_store` 時延遲匯入，一般 `ProfileStore` 路徑不載入）
  - `non_stdlib_new`：`[]`
  - `forbidden`：`[]`（無 `logging`、`http`、`socket`、`ssl`、LLM 或 Streamlit 套件）

### 2.4 獨立突變測試（於 agy scratch 目錄複本執行）

將 `src/`、`pyproject.toml`、`tests/conftest.py`、`tests/fixtures/`、`tests/history_synthetic.py`、`tests/test_history_store.py`、`tests/test_history_seed.py` 複製至 agy scratch 目錄，先確認未突變基線通過（`rc=0`，`103 passed in 6.86s`），再逐一套用 10 項針對性突變並執行 ING-2 測試：

| # | 突變內容（目標檔） | 結果 | 輸出摘要 |
| --- | --- | --- | --- |
| R1-M1 | 拿掉 `current()` 的最新版本一致性核對（`store.py` L347–351） | **KILLED** (`rc=1`) | `4 failed, 99 passed` |
| R1-M2 | `store.json` 改為直接寫入而不經暫存檔與 `os.replace`（`store.py` L511–516） | **KILLED** (`rc=1`) | `6 failed, 97 passed` |
| R1-M3 | 拿掉 `_Lock` 的排他建立與移除（`store.py` L530–545） | **KILLED** (`rc=1`) | `5 failed, 98 passed` |
| R1-M4 | `seed_store` 在無 `reserved_hashes` 時開啟並雜湊非 `pace` 項目（`store.py` L661） | **KILLED** (`rc=1`) | `2 failed, 101 passed` |
| R1-M5 | 重新計算列時漏掉既有 `pace` 行程（`store.py` L482–483） | **KILLED** (`rc=1`) | `17 failed, 86 passed` |
| R1-M6 | 目標 `rows/` 檔已存在且位元組不同時覆寫而不拒絕（`store.py` L498–499） | **KILLED** (`rc=1`) | `2 failed, 101 passed` |
| R1-M7 | 於 `FileNotFoundError` 錯誤訊息中加入資料夾路徑（`store.py` L257） | **KILLED** (`rc=1`) | `2 failed, 101 passed` |
| R1-M8 | 於 `store.py` 加入 `import logging` | **KILLED** (`rc=1`) | `3 failed, 100 passed` |
| R1-M9 | `create_pace_table` 改用 `kind="research"`（`store.py` L465） | **KILLED** (`rc=1`) | `51 failed, 52 passed` |
| R1-M10 | `--reserved-hashes` 保留大寫雜湊不轉小寫（`store.py` L600，CL-ING-3） | **KILLED** (`rc=1`) | `2 failed, 101 passed` |

10 項獨立突變全部被殺死（10/10 KILLED）。

### 2.5 獨立邊界情境驗證（於 agy scratch 執行）

於 agy scratch 目錄撰寫並執行獨立腳本 `verify_edge_cases.py`（全合成資料），驗證以下情境全部通過（`ALL EDGE CHECKS PASSED`，exit 0）：

1. **空保存區（`pace_version: null`）各步驟注入 `OSError`**（`gpx`、`rows`、`pace_table`、`replace`）：每一步 `store.json` 位元組不變、`store.lock` 已移除、錯誤無 chained exception 且不含路徑、`current()` 依 DD-ING-7 回傳 `None`（絕不回傳混合狀態）；以同一組檔重試成功（`replace` 步驟失敗後重試建立 `user-02`，其餘建立 `user-01`）並恢復一致。
2. **`user-` 與 `research-` 分離**：於 `pace/` 預先放入 `research-05.json`，`update()` 仍編號為 `user-01` 且 `current()` 正確讀取 `user-01`。
3. **寫到一半的 `pace/` 檔**：放入截斷的 `pace/user-02.json`，`current()` fail closed 回報 `StoreInconsistent("pace_table")`。
4. **`seed` CLI 獨立試跑**：於 scratch 建立合成對照表與含大寫雜湊之保留雜湊檔，執行 `moto_copilot.history.__main__.main(["seed", ...])` 回傳 exit 0，輸出僅含計數 `seeded | pace: 1 | holdout: 1 | excluded: 0 | unknown hash: 0 | pace_version: user-01`，且後續上傳保留檔被判為 `reserved`。

### 2.6 Git 狀態與凍結目錄檢查

於 sandbox 內執行 `git log --oneline 18fd8fe..916f795`、`git diff --stat 18fd8fe..916f795`、`git diff-tree` 時，回傳 `fatal: not a git repository: .../moto-touring-copilot/.git/worktrees/ag80r1`（exit 1），係因專用 worktree 的 `.git` 指向 sandbox 外之主 repo 路徑，且依硬性禁令不得存取 worktree 以外路徑。因此 `git diff 18fd8fe..916f795`（確認 `ingest/`、`pace/`、`contracts/`、`experiments/`、FM-6、兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py` 未變更，且 `tests/history_synthetic.py` 僅有新增）與私有資料閘門 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 均記為 **NOT VERIFIED**（待派工者核對，見第 6 節）。

## 3. §6.2 AC(1)–(13) 與 CL-ING-3／CL-ING-4 逐項核對

| 項目 | 程式碼證據 | 測試與獨立驗證證據 | 結論 |
| --- | --- | --- | --- |
| AC(1) `create` 與 `open` | `store.py` L249–259（`_require_empty_folder`）、L287–310（`create` 建立 `gpx/`、`rows/`、`pace/`、`store.json`；`open` 核對 `store.json` 存在、子資料夾齊全與 `parse_store`） | `test_history_store.py` L105–169 | PASS |
| AC(2) 第一次更新與 `build_pace_table` 一致 | `store.py` L427–506、L550–577：`gpx/<sha256>.gpx` 排他寫入原始位元組、`rows/user-01.json` 封閉格式與公開列、`pace/user-01.json` 以 `create_pace_table(..., kind="user", min_segments=30, built_at=now)` 建立、`store.json` 同步指向 `user-01` | `test_history_store.py` L173–223（三類別皆有速度且各不相同，至少一停等比例 > 0，與獨立 `build_pace_table` 除版本與 `built_at` 外全等） | PASS |
| AC(3) 第二次更新與純重複不變更 | `store.py` L438–449（`plan_merge` 保留既有 `trip_id`，`not plan.added` 時直接回傳 `pace_version=None` 不寫任何檔） | `test_history_store.py` L227–271（`user-02`、既有檔案位元組快照不變；純重複與不可讀取處理） | PASS |
| AC(4) 保留項目略過與 `tracks` 拒絕 | `store.py` L407–424（`tracks` 僅接受目前表頭 `trip_ids`）、L439（`plan_merge` 略過保留雜湊） | `test_history_store.py` L275–308（`holdout`/`excluded`、大小寫雜湊、無雜湊保留項目）；`test_history_seed.py` L171–178 | PASS |
| AC(5) 交易與注入失敗（依 CL-ING-4 解讀） | `store.py` L454–518（`_prepare` 先於寫入完成所有記憶體核對；寫入順序 `gpx/` → `rows/` → `pace/` → `store.json` 暫存檔 + `os.replace`；`store.json` 僅在最後一步取代；失敗時不刪不覆寫，由 `_Lock.__exit__` 移除鎖） | `test_history_store.py` L312–399（四步驟注入 `OSError`＋同批重試恢復一致＋不同批次於 `pace_table` 失敗後 fail closed `StoreInconsistent("rows")`）；另見本審查 §2.5 空保存區失敗驗證 | PASS |
| AC(6) 鎖機制 | `store.py` L325–327（`_refuse_if_busy`）、L331／339／416（`status`/`current`/`tracks` 皆檢鎖）、L524–545（`_Lock` 以 `O_CREAT \| O_EXCL \| O_WRONLY` 排他建立、結束一律移除） | `test_history_store.py` L403–442；另經獨立突變 R1-M3 驗證 | PASS |
| AC(7) `current()` 一致性與保存 GPX 竄改偵測 | `store.py` L342–405（`latest_user_pace_table` 檔名比對、表頭版本與 `trip_ids`、`rows` 嚴格 JSON 與格式／版本／行程集合／契約 1、`validate_pace_table`；`_stored_read` 核對 SHA-256 與可讀性） | `test_history_store.py` L452–534（孤立較新表、9 種損壞、3 種缺失／毀損、GPX 改動與刪除）；另經獨立突變 R1-M1 與 §2.5 驗證 | PASS |
| AC(8) 無法建立配速表與不足類別 `UNKNOWN` | `store.py` L561–577（無計時路段 → `UpdateRefused("no_timed_segment")`，於 `_prepare` 寫入前拒絕）；單一足夠類別建立表、其餘類別 `speed_kmh=None` | `test_history_store.py` L538–585（含 `pace.compute_eta` 回傳 `status="unknown"` 與全 null 時間） | PASS |
| AC(9) `tracks` 行為 | `store.py` L407–424（先經 `_current_of` 一致性核對、只接受表頭 `trip_ids`、回傳 `trimmed_track`） | `test_history_store.py` L589–614（驗證兩端裁切、停留點保留、順序去重與拒絕非法輸入） | PASS |
| AC(10) + CL-ING-3 `seed_store` 與 `seed` CLI | `store.py` L582–673（先驗資料夾、`load_manifest`、`role_status`、`_load_reserved_hashes` 轉小寫並核對恰涵蓋非 `pace` 各一次與雜湊唯一、`select_pace_trips` + `check_pace_entries` 皆在開檔前完成；僅開 `pace` 檔；`seed_state` + `_check_buildable` 皆在 `create` 前完成）；`__main__.py` L25–50（exit 0／2／1，僅印計數或固定拒絕代碼） | `test_history_seed.py` L145–415（audit hook + `os.stat`/`os.lstat`/`short_name` 監看證明非 `pace` 從未接觸、19 種不良保留雜湊、非 `confirmed`、7 種不良 `pace` 檔、CL-ING-3 大寫轉小寫並比對為 `reserved`、標準輸出掃描與 `python -I` 執行） | PASS |
| AC(11) 不刪除、不覆寫 | `store.py` L204–219（`_write_new` `xb`、`_publish` 已存在則核對位元組否則 `StoreInconsistent`）、L511–516（僅 `os.replace` `store.json`）、L541（僅 `os.remove` `store.lock`） | `test_history_store.py` L618–685、L727–740；`test_history_seed.py` L419–443；另經獨立突變 R1-M2、R1-M6 驗證 | PASS |
| AC(12) 匯入限制、無環境變數／網路／log、錯誤訊息與 `repr` | `store.py` L43–57、L89–186、L620；`__main__.py` L17–22；所有錯誤固定訊息、無 chained exception（`from None`）、`repr` 僅計數 | `test_history_store.py` L689–894；另經本審查 §2.3 與獨立突變 R1-M7、R1-M8 驗證 | PASS |
| AC(13) 突變覆蓋 | — | 涵蓋所有必要突變，並經本審查 §2.4 獨立 10 項突變全部 KILLED | PASS |

## 4. 高風險類別核對（`decision-20261117-high-risk-categories.md` §5）與 DA 裁決確認

### 4.1 高風險類別最低核對

- **H-2（私有騎乘資料與位置）**：
  - 衍生輸出與上傳 GPX 僅寫入呼叫者傳入之 `directory`，程式無預設路徑亦無 `data/` 字樣；`gpx/` 檔案以 `content_sha256` 命名，不保存原始檔名；`rows/` 僅寫入 `to_public` 公開列（不含 `start_time`）。
  - 無 `logging`、無網路、無環境變數讀取；所有錯誤訊息、`repr` 與 CLI 標準輸出不含檔名、路徑、座標、時間、雜湊或行程代號，且無 chained exception。
  - 測試皆使用 `tests/history_synthetic.py` 產生之合成座標（10°N、20°E 附近）、2030 年時刻與 `synthetic-` 檔名，且所有測試保存區皆在 `tmp_path` 下。`git ls-files` 閘門因 sandbox 限制記為 NOT VERIFIED（見第 6 節）。
- **H-3（保留行程隔離與 `user-`／`research-` 分離）**：
  - `seed_store` 在開啟任何 GPX 前完成 `role_status`、保留雜湊與 `check_pace_entries` 核對，僅開啟 `pace` 項目；非 `pace` 項目從未被開啟、stat 或雜湊（由 audit hook 與 monkeypatch 監看驗證，並經獨立突變 R1-M4 驗證）。
  - 保留／排除行程絕不進入 `gpx/`、`rows/`、配速表表頭或 `tracks()`；大寫保留雜湊依 CL-ING-3 轉小寫保存並正確攔截後續上傳（R1-M10）。
  - `create_pace_table` 僅以 `kind="user"` 呼叫，`_next_user_number` 僅計算 `user-` 編號，與 `research-` 完全分離（R1-M9 與 §2.5）。
- **H-4（fail-closed 語義）**：
  - 無法建立配速表（無計時路段或不合格列）於寫入前拒絕（`UpdateRefused`），保存區完全不變；路段不足之類別無速度，`compute_eta` 回傳 `unknown`。
  - `store.lock` 存在時所有讀取與更新皆回報 `StoreBusy` 且不寫入任何資料。
  - 任一檔案缺失、毀損、版本／表頭／`rows` 不符或保存 GPX 位元組遭改動時，`current()`、`tracks()` 與後續 `update()` 皆 fail closed（`StoreInconsistent`），絕不回傳混合狀態或錯誤配速表。

### 4.2 DA 裁決確認（`decision-20261203-issue80-qda.md`）

依 DA 裁決，Executor 回報之 C-1～C-5 均在契約內，不列為 R1 finding：
- C-1（中途失敗後恢復限於同批重試，其餘與寫到一半的檔皆 fail closed 並手動處理）：由 CL-ING-4、CL-ING-5 定案；`store.py` L27–28 模組說明過寬句已記為 `TI-ING-STORE-DOCSTRING`，不列為 finding。
- C-2（強制結束殘留 `store.lock`）與 C-3（系統時鐘倒退）：已知限制，fail closed，由 `TI-ING-DOC` 揭露。
- C-4（`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 位置筆誤）：由 CL-ING-6 更正為 `tests/test_e2_runner.py`。
- C-5（真實 GPX 行為）：維持 NOT VERIFIED（RB-7），見第 6 節。

## 5. Findings

**無（0 blocking findings；0 non-blocking findings）。**

## 6. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次派工（事件 338）與 Executor（事件 334）之正式 binding 證據 | 依 Bindings §3.3 (3) 由派工者於本審查回傳後核對並記入 run record | 派工者（Orchestrator） |
| `git diff 18fd8fe..916f795`（確認 `ingest/`、`pace/`、`contracts/`、`experiments/`、FM-6、兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py` 未變更，且 `tests/history_synthetic.py` 僅有新增；註：ING-1 三個原始碼檔已另以 SHA-256 確認與 ING-1 R1 逐位元一致） | agy sandbox 內執行 `git` 失敗（worktree `.git` 指向 sandbox 外之主 repo 路徑） | 派工者（Orchestrator） |
| 私有資料閘門 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0 | 同上（sandbox 內無法執行 `git`） | 派工者（Orchestrator） |
| 完整 pytest 套件與 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | 依派工工具使用說明，agy sandbox 內不執行完整套件，由派工者於 run record 另行提供 | 派工者（Orchestrator） |
| C-5：真實 GPX 檔案大小、重新匯出穩定性與 `seed` 於真實行程對照表之行為（SPEC-ING §9 已知不涵蓋） | 需要真實私有騎乘資料，受 RB-7 限制 | acceptor |

Verdict: PASS
