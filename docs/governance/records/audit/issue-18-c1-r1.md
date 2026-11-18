# Issue #18 — cycle 1 / R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1 → SPEC-E1 v1（`derivation-spec-e1.md` §4、§5、§6.0、§6.2、§13）＋ CL-E1-1（`decision-20261118-issue17-c171.md` §2.2、§2.3 R-18-1～R-18-4）→ Issue #18（本次派工附錄原文；run record §4 的 body SHA-256 為 `b018ec524785a498640c7933b7dd91f260fa2505e20c43c83e8c4d985d52ae5a`） |
| Subject | dedicated worktree `C:/Users/yotsu/AppData/Local/Temp/cx18r1`，detached HEAD `02436439536e9ec322ff4b32232f17b59427eedc`；BASE `292150c5e03d5b5cd1511e2324ee26884c37d39e`；implementation commit `ef73b0e4c0bef98bec5c4cd4ab24cfd4c85e7a15` |
| Audit kind | **Ticket independent audit, R1, cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 日期 | 2026-11-18～2026-11-19（Asia/Taipei） |
| 高風險類別 | H-2、H-3，依 `decision-20261117-high-risk-categories.md` §5 核對 |

## Assurance

| Context independence（治理 §2.3） | Model evidence / diversity |
| --- | --- |
| **Independent context**：本次為 fresh Codex thread；沒有 Executor 的對話或推理歷史。派工提供的 worklog、run record 與 concerns 均當成待驗證主張；以下結論來自自行讀取契約、完整新增原始碼與測試、git 歷史及自行執行的檢查。 | Executor：run record `run-20261118-oc1-run3.md` §6 **事件 9**，agent `a79072292b8a2a1ee`，派工者記錄實際觀測 `claude-opus-5-5` / `high`，74 則。Primary：**Codex**；精確 runtime model / effort 由派工者依 O-6 核對，不能把預期 mapping `gpt-6.1-sol` / `high` 當成本 thread 的實測值。**no model diversity claim**；Bindings §5 沒有宣告 diversity 關係。 |
| **Verifiable binding**：依 Bindings §3.3 的 qualified Codex worktree 機制。qualification 已通過的持久依據在 Bindings §8.2 #7。當次 session id、rollout、全部 turn 的 model / effort / sandbox 及 record hash 必須由 dispatcher 在 run record 的 **#18 R1 派工／回收事件**記錄。**本 subject 的 §6 只到事件 9（Executor），尚無本次 R1 事件，不能以事件 6（#17 R1）或事件 9 代替；見 NV-2。** 本紀錄不自行宣告已完成該 runtime 核對。 | 當次 binding 證據的權責與引用位置：`run-20261118-oc1-run3.md` §6，依 Bindings §3.3(3) 由 dispatcher 回收後補登本次 #18 R1 事件。不得為了取得 rollout 而讀取 worktree 外路徑。 |
| **Autonomous access**：在此 worktree 自主取得契約、diff、原始檔與 git 歷史，並執行兩次完整 pytest、AST 掃描及記憶體內反例。pack 沒有限制原始證據範圍。沒有存取 worktree 外的檔案、私有資料或憑證。 | 沒有派 subagent、沒有使用外部服務或發出網路請求。 |
| **Self-written record**：本檔由本 Reviewer 自行建立；沒有修改 implementation、tests、contract、gate 或其他 record，沒有 stage / commit。dispatcher 應依 O-6 原樣回收並核對 hash，不代寫或篩選。 | 正式採用本次 audit 仍須 dispatcher 完成當次 binding 與唯一新增檔案的核對；不是要求新增 audit round。 |

## Findings

### R1-18-01 — FM-4 的禁止內容可以通過結構檢查與序列化

- **Severity：High；blocking。** 類別 H-2；依據 SPEC-E1 FM-4、§6.2 範圍 (a)、Issue 的 H-2 說明與本次派工的隱私核對要求。
- **證據**：`src/moto_copilot/contracts/freeze_manifest.py:87`、`:90`、`:417`、`:438`。trip token 只擋特定邊界，coordinate 只擋小數後至少四位，私有目錄只在兩種 path 欄位以大小寫敏感的第一層 `data` 比較；其他自由字串沒有排除路徑。
- 自行以合格的合成 manifest 分別改一欄，`manifest_violations()` 均回傳 `[]`，`manifest_text()` 均成功：`research_pace.ingest_version = r"C:\synthetic-private\ride.json"`、`research_pace.category_scheme = "24.1,121.1"`、`research_pace.file = "rideT101.json"`、`analysis_plans.e1.path = "Data/private/plan.md"`。前者以 `json.loads(manifest_text(...))` 確認原值完整保留；其餘三者在序列化文字中直接出現。所有字串、代號與座標都是本次捏造，沒有讀取相應路徑；`Data` 在本專案 Windows 環境與 `data` 指向相同目錄名稱。
- **影響**：寫入函式先呼叫的就是這個檢查（`:685`、`:694`），因此可以寫出帶私人路徑或行程代號／座標的「合格」公開 manifest。現有 `test_h2_*` 僅覆蓋分隔的 T101、四位以上小數及小寫 `data/`，不足以證明 FM-4。
- **Required fix**：在全部可自由填寫的欄位排除明示的私有路徑及禁止內容，涵蓋上述直接反例與 Windows 路徑語義；加入結構檢查與拒寫的 regression evidence。若需要收緊版本字串等欄位的合法 grammar，route DA 固定語義，不由 Reviewer 制定新 grammar。不得把 FM-4 改成只禁止特定 regex 的較弱規則。

### R1-18-02 — code mismatch 例外會回顯未驗證的路徑與 trip token

- **Severity：High；blocking。** 類別 H-2；依據 FM-4、高風險 record §5、派工要求「error messages do not echo offending values」。
- **證據**：`freeze_manifest.py:621`～`:627` 將新增、消失、改變的路徑直接拼入 `FreezeVerificationError`。`tests/test_freeze_manifest.py:674` 甚至要求新增路徑出現在例外文字中，與隱私保證相反。
- 自行替換 `code_fingerprint` 的回傳值為合成的 `{"src/moto_copilot/pace/T101.py": "e" * 64}`，期望集合為 `{"src/moto_copilot/pace/table.py": "d" * 64}`，得到：

```text
freeze verification failed (code_mismatch): the code fingerprint differs; not in the manifest: src/moto_copilot/pace/T101.py; missing: src/moto_copilot/pace/table.py
```

- **影響**：即使 manifest 事前合格，額外出現的檔名也沒有經過 manifest 隱私檢查；錯誤訊息可帶出 trip_id、騎乘日期或其他私人檔名。worklog §4 D-18-9、§6 E-6 對「例外訊息不含路徑／不重複值」的宣稱不成立。本 finding 不主張有真實資料已外洩。
- **Required fix**：公開可見的例外只提供固定欄位／規則／計數，不回顯實際路徑或值；修正現有相反的測試期待，補上含合成禁止 token 的新增／消失／改變路徑測試，更新 worklog 的證據。

### R1-18-03 — 指紋核對先讀完全部檔案，才判斷集合與內容不符

- **Severity：Medium；blocking。** 類別 H-3；依據 FM-6 的完整集合比對、FM-8「任何一項不符就停止」及本次派工明定「every mismatch fails closed before reading further files」。
- **證據**：`freeze_manifest.py:197`～`:200` 先產生全部 hash；`:618` 呼叫此 eager 計算，`:621` 才比較集合、`:623` 才比較每個 hash。
- 自行以替身回報兩個路徑 `[contracts/__init__.py, pace/T101.py]`（完整前綴皆 `src/moto_copilot/`），manifest 只有第一個路徑：集合已不相同，但記錄的 hash-read 順序包含兩個檔案，連未登錄的 T101.py 也被讀取。另一探測中，集合相同但第一個檔案 hash 已不符，第二個檔案仍被讀取後才拋出 `code_mismatch`。兩個探測皆只替換讀取函式並記錄呼叫，不建立或讀取這些反例檔案。
- 再以**本 worktree 真正的完整 FM-6 範圍**確認，不依賴兩檔的簡化替身：11 個檔案的 expected fingerprint 先由原始碼計算；只替換 hash-read，讓排序第一檔的 hash 不符，結果 `scope_count=11 hash_read_count=11 reason=code_mismatch`。另一案在真實列舉集合加上合成 T101.py、expected 保持不變，結果 `hash_read_count=12 unlisted_read=True reason=code_mismatch`；新增檔案沒有實際建立，hash-read 只記呼叫。
- **界限**：最後確實拋出例外，沒有回傳部分 `VerifiedFreeze`；問題是停止時點，不是宣稱目前會回傳成功。現有測試只確認最終有例外，未驗證後續讀取次數。
- **Required fix**：先列舉並比較路徑集合，集合不符時不要讀取內容；集合合格後逐檔核對，第一個不符就停止。補讀取計數器測試，證明集合不符及首檔 hash 不符時沒有後續內容讀取；保留生成指紋函式原有用途與 LF/CRLF 規則。

### R1-18-04 — 不合格 JSON 值可越過專用例外／違反清單 API

- **Severity：Medium；blocking。** 類別 H-3；依據 §6.2 範圍 (a) 回傳違反清單、範圍 (d) 專用例外與 FM-8 (3) 契約驗證不符即明確拒絕。
- **證據**：`freeze_manifest.py:578` 直接呼叫既有 `validate_derived_segments`；`:580` 只處理正常回傳的 violations。該 validator 在 `src/moto_copilot/contracts/validate.py:124`、`:129` 對 `trip_id` 做 hash key／分組，schema 已發現型別錯誤也仍繼續。
- 自行以記憶體中的兩份 JSON bytes 提供 pace 與 derived，並在 manifest 記錄這兩份 bytes 的正確 rule-B hash；derived row 的 `trip_id` 為合成的 `["T101"]`。透過公開 `verify_freeze()` 得到 **`TypeError: unhashable type: 'list'`**，不是 `FreezeVerificationError`；讀取紀錄只有兩張凍結表。也直接驗證：`research_pace.margin_coeff = 10**400` 時，`manifest_violations()` 在 `:209` 的 `math.isfinite()` 拋出 **OverflowError**，沒有回傳違反清單。兩者都是 JSON 可表示的輸入。
- **影響**：資料不合格時無法穩定使用本模組宣告的拒絕介面；既有「專用例外涵蓋每一種不符」的證據不足。這些反例並未得到成功或部分結果，但一般 runtime exception 不能取代契約指定的介面。
- **Required fix**：在新模組的邊界先檢查會進入既有 validator 的欄位型別，或將可預期的輸入驗證失敗安全轉成專用例外；結構檢查要能對不支援的數值回傳 violation。新增公開入口的 malformed JSON regression tests，保持訊息不帶 offending values、失敗後不讀後續檔案，且不藉此修改既有 contracts 行為或版本。

以上 4 項 blocking findings 的修正 owner 均為 **Executor（Issue #18）**，由 Orchestrator 依原 cycle 派 targeted correction，再作 R2。沒有 non-blocking implementation finding；以下 DA routing 與 NOT VERIFIED 不冒充已修正或 finding deferral。因主張 accepted contract 違反，不以一般 follow-up 取代修正。

## Scope、指令與實際結果

先讀 root `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3，再讀治理本文 §2.3、§3.8、§4.1～§4.7、Implementation Profile §6～§7、orch-default §6～§7。契約核對包含 OC-1 AB-11／AB-13／§4.2，SPEC-E1 FM-1～FM-8、DD-E1-1、§5、§6.0、§6.2、§13，CL-E1-1 全部 R-18-*，高風險 record §5、TI-C14-5 與 first-run derivation 的 G-E1／G-E2 分工；`DESIGN.md` §5 契約 1～4、§6.2、§9.3 凍結條件。也自行閱讀 `FrozenEntry`、既有 schema／validator 與 `designate_holdout.py` 的原始碼。

所有指令均在本 worktree 執行；文件與程式透過 `Get-Content -Encoding UTF8 -LiteralPath <明確檔案>`（部分讀取用明確位置參數及 `Select-Object`）、編號逐行輸出、`rg -n <pattern> <明確路徑>` 閱讀。首次 PowerShell `Get-Content` 未指定 UTF-8，出現中文顯示錯碼，已以 UTF-8 重讀；沒有修改來源。

| 檢查／指令 | 結果 |
| --- | --- |
| `git rev-parse HEAD`；`git rev-parse 292150c` | 分別等於本檔開頭 HEAD／BASE。 |
| `git status --short`（開始） | 空，乾淨工作目錄。 |
| `git log --oneline 292150c..0243643`；`git log --format=oneline --name-only 292150c..0243643` | 3 個 commits：`ef73b0e` 新增模組與測試；`a3ef940` 新增 worklog；`0243643` 修改 run record。 |
| `git diff 292150c..0243643 -- src/moto_copilot/contracts/freeze_manifest.py tests/test_freeze_manifest.py`；`git diff --stat 292150c..0243643`；`git diff --name-status 292150c..0243643` | 新增模組 694 行、測試 948 行；另外只有 `docs/governance/records/**`，總計 4 檔。完整閱讀兩個新增檔案與 worklog／run record 的相關內容。 |
| `git diff --exit-code 292150c..0243643 -- src/moto_copilot/contracts/__init__.py src/moto_copilot/contracts/schemas.py src/moto_copilot/contracts/validate.py tests/test_contracts.py tests/test_integration_b1.py tests/test_integration_r1.py` | 無 diff；既有 contracts 與既有測試未修改。 |
| `python -c "import sys, os; print(sys.executable); print(os.environ.get('PYTEST_DEBUG_TEMPROOT'))"` | PATH 的 Python 位於本 worktree；既有 `PYTEST_DEBUG_TEMPROOT` 指向 worktree 內的測試暫存目錄。未覆寫此變數，未以環境目錄路徑直接啟動 Python。 |
| **`python -m pytest -q`** | **exit 0；`2648 passed in 65.50s (0:01:05)`**。 |
| **`python -m pytest -q -rxX`** | **exit 0；`2648 passed in 49.00s`**；沒有 xfail、xpass、skip 摘要。 |
| `rg -n 'xfail\|skip' tests/`（實際 regex 為 alternation `xfail\|skip`） | 只找到既有 docstring 的「skipped」及測試名稱中的「skipped」，不是 marker。 |
| `rg -n 'pytest\.(mark\.(xfail\|skip\|skipif)\|xfail\|skip)\|from pytest import.*(skip\|xfail)\|usefixtures.*skip' tests/` | 無命中，rg exit 1。再以 `python -` AST 掃描 `git ls-files -- tests` 列出的全部 `.py` 的 Name／Attribute `skip`、`skipif`、`xfail`：`test_skip_xfail_ast_markers=[]`。 |
| `git ls-files`，在 PowerShell 記憶體中檢查 `(^\|/)\.env($\|\.)\|\.(gpx\|fit)$\|^data/(raw\|private\|bmw)/`，只輸出計數 | `tracked_release_gate_matches=0`。僅檢查 git 路徑 metadata，沒有讀取／列舉私有目錄內容或輸出敏感路徑。 |
| `rg -n -g 'test_*.py' '^def test_.*network\|socket\.socket\|create_connection\|urlopen\|requests\.' tests/`；閱讀新測試的 autouse fixture 與 AST import checks | #18 的 341 個案例在 `socket.socket` guard 下執行；產品新模組無網路 import／呼叫。既有 routing／integration tests 亦有傳輸替身／connection guard。初次使用 `tests/test_*.py` 位置參數在 PowerShell 得到 glob 路徑錯誤（exit 2），已改為左列 `-g` 形式重跑成功。 |
| `Get-Content -Encoding UTF8 experiments/cr01_checks/designate_holdout.py`（只讀原始碼） | 第 41、44 行是 `sorted` 後以逗號相接、UTF-8 SHA-256，與新函式一致；沒有 import 或執行此腳本。 |
| 三次 `@' ... '@ \| python -`（下節的記憶體內探測，含實際完整 scope 的追加確認） | 重現 4 項 findings；exit 0，例外由探測程式捕捉並列型別。未建立額外 probe 檔案、未讀任何合成私有路徑。 |
| `Test-Path -LiteralPath docs/governance/records/audit/issue-18-c1-r1.md`（寫入前） | False；本檔為新 record，不覆寫既有 audit。 |
| `git status --short`；`git diff --exit-code`（寫入後） | status 只有 `?? docs/governance/records/audit/issue-18-c1-r1.md`；tracked diff 空、exit 0。沒有其他產物修改。 |

pytest 的兩次完整輸出皆為進度點至 `[100%]`，沒有失敗、警告或未執行案例；上表保留各自原始總結。既有 B1／R1 integration tests 在兩次全套執行中都通過。沒有執行 `experiments/` 中的腳本、沒有真實 E1 Lite／E2 執行、沒有付費 API、沒有 GitHub 或任何網路操作。

### 反例探測的可重現方式

以 `python -` 執行標準函式庫腳本，先將本 worktree 的 `src` 加入 `sys.path` 並 import `freeze_manifest as fm`；在記憶體組成合格 manifest `m`：FM-2／FM-3 全部固定鍵，research-01、default / 0.2、median_unweighted、ingest-test、min_segments=30、n_trips=1、n_rows=1、合法檔名與 plan path、合法小寫 hex hashes、`landmarks=None`、`route_snapshots=[]`。先 assert `fm.manifest_violations(m)==[]`。以下是前兩次探測的核心操作與觀察；第三次以實際完整 fingerprint 重做 R1-18-03（結果見該 finding）。所有替身作用域均使用 `unittest.mock.patch.object`，離開後恢復：

```python
# R1-18-01：各自在 deepcopy(m) 上改一欄。
cases = [
    ("research_pace", "ingest_version", r"C:\synthetic-private\ride.json"),
    ("research_pace", "category_scheme", "24.1,121.1"),
    ("research_pace", "file", "rideT101.json"),
]
# 各案 manifest_violations == []，manifest_text 成功。
# analysis_plans.e1.path = "Data/private/plan.md" 也同樣通過。
# JSON 會跳脫反斜線，故 private path 用 json.loads 的 roundtrip 核對：True。

# R1-18-02：patch fm.code_fingerprint 的結果，不接觸磁碟。
actual = {"src/moto_copilot/pace/T101.py": "e" * 64}
expected = {"src/moto_copilot/pace/table.py": "d" * 64}
# fm.verify_code_fingerprint(expected, Path.cwd()) 的訊息包含 T101.py（見 finding）。

# R1-18-03：patch 路徑列舉與 hash-read，後者只記呼叫並回傳假 hash。
paths = ["src/moto_copilot/contracts/__init__.py", "src/moto_copilot/pace/T101.py"]
# manifest 只記 paths[0]：hash-read 仍依序呼叫兩個 paths。
# 另一次 paths 為 contracts/__init__.py、contracts/schemas.py，
# expected 皆 "d" * 64、實際皆 "e" * 64：首檔不符仍呼叫第二檔。

# R1-18-04：patch _read_bytes，依 what 回傳記憶體內的 pace/derived JSON bytes。
# pace_header 的八個 FM-3 值與 m 相同，另有 trip_ids=["T101"]、合法 built_at；
# pace_categories=[]；derived 是一個合成 public row，只有 trip_id 改成 ["T101"]。
# m 的兩個 sha256 改成這兩份 bytes 的 fm.rule_b_sha256。
# fm.verify_freeze(m, Path.cwd(), Path.cwd()) -> TypeError，dedicated=False。
# 此探測同時含 category-list 違反，兩種不合格都應受專用例外處理。
# 另案 deepcopy(m)["research_pace"]["margin_coeff"] = 10**400：
# fm.manifest_violations(...) -> OverflowError。
```

實際輸出的關鍵部分：

```text
coordinate_pair violations= [] serialized= True
embedded_trip violations= [] serialized= True
case_variant_private_dir violations= [] serialized= True
private_path_roundtrip= True violations= []
fingerprint_mismatch_read_order= ['src/moto_copilot/contracts/__init__.py', 'src/moto_copilot/contracts/schemas.py'] reason= code_mismatch
set_mismatch_reads= ['src/moto_copilot/contracts/__init__.py', 'src/moto_copilot/pace/T101.py']
public_verify_malformed_row= TypeError dedicated= False reads= ['research pace table', 'derived segment table']
large_integer_exception= OverflowError
```

## 逐條契約核對

「測試通過」表示本 Reviewer 自行重跑的結果，不表示已排除上列反例。

| 要求 | 自行核對的證據與結論 |
| --- | --- |
| Scope (a) format-1 結構／違反清單 | `manifest_violations`、`check_manifest`；封閉鍵集合、型別與一般案例有覆蓋；**FM-4 不成立（R1-18-01），部分 JSON 值不回傳清單（R1-18-04）**。 |
| Scope (b)、FM-5、AC(4) | `holdout_list_sha256` 使用 `sorted`、`,`、UTF-8；`test_ac4_holdout_hash_of_t003_t001_is_sha256_of_t001_comma_t003` 及 source-read test 通過；與 `designate_holdout.py` 一致。沒有枚舉真實 holdout 的代號或嘗試匹配真實 hash。 |
| Scope (c)、FM-6 | 三個遞迴 `.py` 目錄＋四個明列的 contracts 檔案，排序及固定 rule T 正確；多／少／改檔最終均拒絕；**核對停止順序及訊息有 R1-18-02／03**。 |
| Scope (d)、FM-8 | 一次讀取的 bytes 同時用於 hash 與 parse；格式、rule-B 凍結表、表頭八值、契約 1／3、pace-only、單一 ingest_version、trip set、plan rule T、code 均有檢查；最終才回傳 VerifiedFreeze。**R1-18-03／04 使完整停止／專用例外保證不足**。 |
| Scope (e)、FM-1 的 write-once | `open("xb")` 不截斷既有檔案；invalid manifest 先拒絕；`test_ac8_*` 證實既有 bytes 不變、無自動建立目錄；UTF-8／LF 符合 R-18-4。唯格式漏接仍可寫出，見 R1-18-01。 |
| FM-1、FM-2、AC(1) | format、manifest_id、created_at offset、data_origin、11 個頂層鍵及各段封閉鍵集合符合契約；缺每個頂層鍵、未知頂層／段內鍵、錯 format 都有拒絕案例，`test_ac1_*`／`test_fm1_fm2_*` 全部通過。 |
| FM-3、AC(2)（S34、SB2-T10 E1） | 明列各段欄位與固定值，research regex 使用 ASCII fullmatch，拒絕 user-01、一位數與其他錯誤形式；檔案內表頭冒用 user- 也被拒絕；`test_ac2_*` 通過。 |
| FM-4、AC(3) | slash、backslash、`..`、colon、absolute file/path、非 lowercase 64-hex 的既有案例均被拒絕（`test_ac3_*`）；**禁止私有內容的整體要求仍不成立，見 R1-18-01**。 |
| FM-7、AC(5)、TI-C14-5 | 每項恰四鍵；RS-/SN- 的十碼一致；snapshot_id／request_key 唯一。`test_ac5_frozen_entry_from_an_item_without_route_id_has_the_same_values` 實際呼叫 FrozenEntry.from_mapping、is_well_formed 並比較三欄，同名同值；所有 `test_ac5_*` 通過。沒有把 routing 消費端或 strict snapshot bytes 核對算成本 Ticket 的實作。 |
| AC(6)（S45、SB2-T12 E1） | `test_ac6_*` 覆蓋兩表 byte 改變／消失、八個 FM-3 表頭值、契約不符、holdout 列、兩個 ingest_version、trip set 不同、plan 改變／消失、非法 manifest 不讀檔。這些指定案例通過且不回傳部分結果；**全稱的專用例外／停止保證有 R1-18-03／04**。 |
| AC(7) | `test_ac7_*` 證實遞迴範圍、LF/CRLF 同 hash、增加／刪除／改變失敗、lone CR 是變更、範圍外不影響。**沒有證明首次 mismatch 後不繼續讀檔（R1-18-03）**。 |
| AC(8) | 兩種既有目標的 bytes 都不變，無覆寫；`test_ac8_*` 通過。 |
| DD-E1-1、AC(9) | 實際 AST import test 通過；新模組只直接 import stdlib、`.schemas`、`.validate`；沒有 ingest／pace／routing 或動態 import，沒有網路。測試使用產品模組不等於受審模組違反依賴限制。 |
| CL-E1-1、R-18-1 | 公開 T／B bytes 及 file 函式；T 為一次 `.replace(b"\r\n", b"\n")`，保留 BOM、lone CR、final newline；B 為原始 bytes。FM-6 呼叫 T。`test_r18_1_*` 通過。 |
| R-18-2 | plan、自身 manifest hash 固定 T；兩表、landmarks 固定 B；沒有規則選擇參數。`verify_manifest_file_sha256` 先比自身 hash、再解析驗格式；地標 null／實體檔案核對在獨立函式。相關 `test_r18_2_*` 通過。 |
| R-18-3(a)～(d) | `test_r18_3a_*`：plan LF/CRLF 相同且等於 LF SHA，非換行 byte／lone CR 改變拒絕；`3b`：兩表只改換行也拒絕；`3c`：`a\r\r\nb` 僅替換一次；`3d`：manifest LF/CRLF 自身 hash 核對均通過。全部通過。 |
| R-18-4 | `test_r18_4_written_bytes_are_utf8_with_lf_only` 確認 UTF-8 非 ASCII、無 CR、末尾 LF；含 CR 輸入拒寫；roundtrip 通過。 |
| Exclusions／既有行為 | CONTRACT_VERSION 仍為 `0.3`；新測試與兩次完整 regression 通過，既有 contracts 檔案 byte delta 為零；未產生 E1-3 freeze 內容、未實作 E2 段落或 FrozenEntry 消費端。 |
| §5 12/5 Gate／AB-11／AB-13 | 本次只能評估 E1-2 的程式與合成證據。G-1 尚需其他 Tickets、SIA、DA phase acceptance；G-3 也需 E1-3。真實 G-4、G-7～G-11 等仍為 NOT VERIFIED／BLOCKED，沒有因 2648 passed 而宣告凍結或 AB 整體 PASS。 |

## E-1～E-7 與 H-2／H-3 最低核對

| 項目 | 結果與限制 |
| --- | --- |
| E-1 | worklog §6 E-1 有完整 `2648 passed in 56.28s` 輸出；本 Reviewer 的兩次 PATH-python 重跑亦全部通過。沒有新增／現存 skip／xfail markers。 |
| E-2 | worklog §6 E-2 逐 AC 及 R-18-* 列測試名稱與結果，S34／S45／SB2-T10／SB2-T12 的 E1 引用存在。表中 PASS 是那些案例的結果，不能消除本次新增反例。 |
| E-3 | `seg`、`synthetic_rows`、`make_code_tree` 與 Freeze fixture 的值可追溯到測試內建構：T101 等、1000 m、60 s、10／100／300 曲率、虛構 hash；日期與測試座標是合成拒絕案例。diff 沒有真實軌跡／行程對應，沒有公開地標座標需另查來源。本 record 的反例也全為合成。 |
| E-4 | no_network autouse fixture 覆蓋新測試，受審模組無網路路徑；自行探測只用記憶體／stdlib mocking，沒有外部請求。 |
| E-5 | 沒有修改既有測試；既有 B1／R1 integration 與 contracts 測試在兩次全套中保持通過。 |
| E-6 | worklog 有 H-2、H-3 self-verification。獨立核對發現 H-2 格式排除與訊息保證不足（R1-18-01／02），H-3 停止時點與拒絕介面不足（R1-18-03／04）。Executor 的 44 個 mutation 結果另列 NV-3，不當成本次已重現 evidence。 |
| E-7 | 模組／測試首段明示合成數字不是 E1 Lite 結果；沒有把保守估計叫 P90／百分位數／覆蓋率，沒有較 Google Maps 準或啟發式已驗證的宣稱，沒有把 C2／Spike 數字當 E1 Lite 結果。worklog 相關詞是規則說明，不是相反的能力宣稱。 |
| H-2：tracked paths | 上述 git metadata release-gate 檢查 0 命中；diff 的兩個新程式檔與新增紀錄均可追溯到合成來源，沒有真實資料外洩的證據。格式／訊息風險仍 blocking，不把「沒發現真實外洩」當成格式正確。 |
| H-2：第三方、裁切、錨點 | 本變更新模組無第三方傳輸，沒有修改裁切或錨點代換；此兩類機制測試不適用於 #18。沒有以「已驗證真實裁切」代替未做的工作。 |
| H-3：隔離與宣稱 | 新模組不 import／呼叫 GPX reader 或行程對照表，沒有在本次執行任何實驗腳本；程式／worklog 將真實凍結與結果留為 BLOCKED／NOT VERIFIED。關於「全部 mismatch」「無路徑訊息」的過強 self-verification 宣稱須隨修正更新。 |

## DA routing 與 NOT VERIFIED

- **RQ-18-1（owner / required authority = Design Authority）**：沿用 run record 事件 9 的 C-18-1，公開衍生表目前硬性要求 `{"derived_segments": [rows]}`（`freeze_manifest.py:642`），此容器尚未由 SPEC-E1 明定，#19 須一致。這是已 route 的跨 Ticket identity／容器語義，不由本 Reviewer 接受 Executor 假設，不把它另列 implementation blocking finding。依治理 §4.2，DA 的持久 clarification 應供後續派工／completion 使用。
- **RQ-18-2（owner / required authority = Design Authority）**：C-18-2 的額外 contract-1／n_rows 核對可追溯到 public table 與 FM-3／FM-8，沒有看到它們讓本 Ticket 明確要求接受的合成案例被錯拒；自由字串掃描的具體不足已列 R1-18-01。若 DA 決定改變合法 grammar，應以 decision record 固定，不由本次審查新增欄位格式。
- **NV-1 — 真實騎乘／holdout／正式凍結：NOT VERIFIED；required authority = acceptor。** 真實研究配速表、衍生表、holdout count／清單 hash 的事實、真正凍結 manifest 與其 commit，以及 G-4、G-7～G-11 的完成狀態，都需要 RB-7 的明確路徑授權或其他 acceptor 決定。沒有讀取或嘗試取得私有資料。正式 E1 Lite／E2 **NOT RUN**，不在本 Ticket 授權內（OC-1 §4.2）；沒有解除任何 gate。
- **NV-2 — 本次 runtime binding：NOT VERIFIED by Reviewer；required authority = dispatcher（Orchestrator，Bindings §3.3）。** HEAD 的 run record §6 尚無 #18 R1 派工／回收事件。本 Reviewer 未讀 worktree 外 rollout，也不以自稱精確 model 取代證據；派工者須核對並補登本次事件、record hash 與唯一新增檔案，才能作為正式 audit 採用。此項是採用條件，不是 implementation finding，也不增加 review round。
- **NV-3 — Executor 的 44 個 mutation 執行：NOT VERIFIED；owner = Executor。** worklog §6 E-6 有突變表，但 `mutate_fm.py` 與逐項原始輸出不在本 subject 中；本 Reviewer 不讀外部 scratchpad，也不為重現而修改模組。此項是證據限制，並非本 Ticket 額外要求的 gate；一般 AC 與新增反例已自行執行。

本 record 只涵蓋上述 Ticket subject，不代表 SPEC-E1 SIA closure、DA phase acceptance、AB-11／AB-13 整體完成或 release 授權。

Verdict: BLOCKING
