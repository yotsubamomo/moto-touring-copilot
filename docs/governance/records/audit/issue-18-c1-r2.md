# Issue #18 — cycle 1 / R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`outcome-contract.md`，AB-11、AB-13、§4.2）→ SPEC-E1 v1（`decisions/derivation-spec-e1.md` §4 FM-1～FM-8、DD-E1-1，§5、§6.0 E-1～E-7、§6.2、§13）＋ CL-E1-1（`decision-20261118-issue17-c171.md` §2.2 T／B、§2.3 R-18-1～R-18-4）＋ CL-E1-4／5（`decision-20261118-issue18-c181.md`）→ Issue #18。Issue 原文採派工附錄，與 run record §4 的 body SHA-256 `b018ec524785a498640c7933b7dd91f260fa2505e20c43c83e8c4d985d52ae5a` 對應；未連線取回 Issue。 |
| Subject | 本 dedicated worktree `C:/Users/yotsu/AppData/Local/Temp/cx18r2`；detached HEAD **`e1208772ff58c48d8337cc5a698d4030cd371729`**；BASE **`292150c5e03d5b5cd1511e2324ee26884c37d39e`**。R1 subject `02436439536e9ec322ff4b32232f17b59427eedc`；implementation commits `ef73b0e4c0bef98bec5c4cd4ab24cfd4c85e7a15`、`626e0c0b195ed4f1c528fa909fe2d7ca0ae010e4`。 |
| Audit kind | **Ticket R2 closure review，cycle 1；不是 Spec Integration Audit**。 |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6）。 |
| 日期／高風險 | 2026-11-19（Asia/Taipei）；H-2、H-3。 |

## Assurance

| Context independence 四項 properties | Model evidence／diversity |
| --- | --- |
| **Independent context**：fresh Codex thread，沒有繼承 Executor 或先前 Reviewer 的對話／推理。自行從磁碟重讀 R1 record、修正後的模組／測試、diff、契約及 worklog；Executor 的 DONE、突變結果與 concerns 都是待核對主張。 | Executor 初次實作：`run/run-20261118-oc1-run3.md` §6 **事件 9**，agent `a79072292b8a2a1ee`，dispatcher 觀測 `claude-opus-5-5`／`high`，74 則。修正：同檔 **事件 12**（第 94 行），同一 agent，全部 assistant 訊息觀測 `claude-opus-5-5`／`high`，137 則。 |
| **Verifiable binding**：採 Bindings §3.3 的 qualified Codex worktree 機制，qualification 的持久依據為 Bindings §8.2 #7。當次 rollout、全部 turn 的 model／effort／sandbox、存取紀錄與本 record hash 由 dispatcher 核對，不由 Reviewer 讀取 worktree 外的 rollout。**本 HEAD 的 run record §6 最後只有事件 12；尚無本次 #18 R2 派工／回收事件。當次 binding 證據須引用 dispatcher 隨後補登、接續事件 12 的「#18 R2」事件，不能以 R1 的事件 11 或修正的事件 12 代替。見 NV-2。** | Primary：**Codex**。run record 的預期 mapping 是 `gpt-6.1-sol`／`high`，但尚無本次 R2 的 dispatcher runtime 核對，不能把它寫成本 thread 已觀測的精確 model。**no model diversity claim**。 |
| **Autonomous access**：自主讀取本 worktree 內所需原始材料、git 歷史並執行完整測試及記憶體探測；pack 沒有限制為 Executor 挑選的摘要。沒有讀取、列出或搜尋私有資料／憑證，沒有 worktree 外存取、網路或 subagent。 | 不以未取得的外部 transcript 補作 evidence。 |
| **Self-written record**：本檔由本 Reviewer 自行建立；implementation、tests、contracts、gates 與其他 records 均未修改，沒有 stage／commit。dispatcher 須原樣回收並核對 hash 及唯一新增檔案。 | 正式採用本 audit 前仍須完成當次 binding 核對；這是採用條件，不是新增 audit round。 |

## R1 findings 的 closure 判定

| Finding／原 severity | R2 判定 | 自行核對的 closure／殘餘證據 |
| --- | --- | --- |
| **R1-18-01 — High，blocking，H-2** | **NOT RESOLVED** | 原四個反例與 Windows 大小寫、結尾點／空白的案例已拒絕；自由欄位掃描有補齊，90 個交叉拒寫案例通過。然而座標判定仍僅為「小數或度數符號」，明示的整數座標可通過格式、序列化及寫入前檢查。完整證據與 required fix 見下節。 |
| **R1-18-02 — High，blocking，H-2** | **RESOLVED** | `freeze_manifest.py:694` 的 code mismatch 訊息改成固定規則與計數，不拼接新增／消失／改變路徑。`tests/test_freeze_manifest.py:1089`、`:1097`、`:1114` 與修正後的 `:669` 案例全數通過。自行以實際 11 檔 scope 的新增／消失／首檔改變探測，公開例外皆不含路徑，`details=[]`。原 R1 的 `T101.py` 反例也已被測試覆蓋。此結論針對公開例外訊息；既有 contract validator 的 `details` 仍依模組說明不得印到公開輸出。 |
| **R1-18-03 — Medium，blocking，H-3** | **RESOLVED** | `freeze_manifest.py:700`～`:716` 先取得路徑集合，比對後才依序雜湊；集合不同立即拋錯，首個 hash 不同立即停止。自行用實際 FM-6 11 檔集合及 hash-read counter：多檔 **0** 次、少檔 **0** 次、首檔改變 **1** 次。`verify_freeze` 的表頭比對已前移（`:729`～`:738`）；自行表頭不符探測只讀配速表，不讀衍生表。`test_r1_18_03_*` 的 code、table、plan 停止計數測試亦全部通過。生成指紋的函式及 rule T 未變。 |
| **R1-18-04 — Medium，blocking，H-3** | **RESOLVED** | `freeze_manifest.py:215` 對超大整數回傳 finite-number violation；`:618`、`:631` 在呼叫既有 validator 前檢查外形，`:650` 將可預期的輸入驗證例外轉成專用例外並 suppress 原始訊息。原 `trip_id=["T101"]`、`margin_coeff=10**400`、深層 JSON、其他 malformed pace／derived 案例全部通過。另自行將每個公開 derived 欄位各改成 `[]`、`{}`、`["T101"]`、`10**400`（13×4＝52），公開 `verify_freeze` 全部以專用例外拒絕，訊息無 T101，且只讀兩張表、不讀後續 plan／code。既有 contracts 與 CONTRACT_VERSION 未修改。 |

## 尚未解決的 blocking finding

### R1-18-01（R2 殘餘）— 沒有小數點／度數符號的明示座標仍可寫進 manifest

- **Severity：High；blocking；H-2。** Owner＝Issue #18 Executor。這是原 finding 的 required fix 尚未完整成立，沒有另立重複 finding，也沒有擴成第二次 full audit。
- **契約依據**：FM-4 明定凍結清單不含座標；CL-E1-5 §3 D-18-4 將該規則適用於自由字串的值。R1 required fix 明定「在全部可自由填寫的欄位排除……禁止內容」，且「不得把 FM-4 改成只禁止特定 regex 的較弱規則」。座標沒有必須帶小數或度數符號的條件。
- **原碼證據**：`src/moto_copilot/contracts/freeze_manifest.py:95` 的 `_COORDINATE_TOKENS` 只有 `[0-9]+\.[0-9]+` 與 degree sign；`:456`～`:457` 只以這兩項辨認座標。`manifest_text`（`:777`）與 `write_manifest_once`（`:784`）沿用這份檢查。新增的拒絕案例 `tests/test_freeze_manifest.py:980`～`:1000` 包含小數或度數符號，未涵蓋下列形狀。
- **自行執行的直接反例**：從合格的合成 manifest 改 `research_pace.ingest_version` 與 `derived_segments.ingest_version` 為下列捏造字串（沒有讀取任何位置資料）：

```text
integer_coordinate_probe: 'lat=24,lon=121', violations=[], serialized=True
integer_coordinate_probe: '24,121', violations=[], serialized=True
integer_coordinate_probe: '24N 121E', violations=[], serialized=True
```

其中 `lat=24,lon=121` 明示緯經度，並非把 `curv-tercile-120-450` 這類凍結設定誤認成座標。再逐欄測試：`research_pace.category_scheme`、兩個 `ingest_version`、三個 `file`、`analysis_plans.e1.path` 與 `code.files` 的鍵共 **8** 處，均可容納同一字串而得到 `violations=[]`。對檔名加 `.json`，對 path／code key 加合法相對目錄及副檔名。以 mock 截住實際寫入，八次 `write_manifest_once` 均走到 `write_text_once`，收到的 JSON 都保留該字串：

```text
integer_coordinate_acceptance: 8 fields violations=[]; write_text_once_reached=8; no_actual_file_written
```

- **影響**：模組仍可把帶明示位置內容的清單視為合格並交給公開 manifest 寫入流程。這是格式／拒寫保證的缺口；沒有主張真實私有資料已外洩。
- **Required fix**：完成原 R1-18-01 的禁止內容排除，包含沒有小數或度數符號的明示座標，在可自由填寫的欄位證明結構拒絕、序列化拒絕與寫入前停止。保留原四個反例、Windows 路徑、無值回顯及 CL-E1-5 合法值形狀的 regression evidence。不得以重新定義「座標僅限小數／度數符號」消除此 finding；若需要改定合法 grammar，route Design Authority，不由 Executor 或 Reviewer 自行變更契約。

最小重現方式（在本 worktree 以 `@' ... '@ | python -` 執行；mock 不建立目標檔）：

```python
import sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path.cwd() / "src"))
from moto_copilot.contracts import freeze_manifest as fm
h = "a" * 64
m = {
    "format": fm.FORMAT, "manifest_id": "FM-20261118-01",
    "created_at": "2026-11-18T09:30:00+08:00", "data_origin": "synthetic",
    "research_pace": dict(pace_version="research-01", file="research-01.json", sha256=h,
        category_scheme="curv-tercile-120-450", margin_coeff=0.2, margin_basis="default",
        min_segments=30, method="median_unweighted", ingest_version="lat=24,lon=121", n_trips=3),
    "derived_segments": dict(file="derived_public.json", sha256=h, version="public",
        n_rows=270, ingest_version="lat=24,lon=121"),
    "holdout": dict(count=2, list_sha256=h, rule=fm.HOLDOUT_RULE),
    "analysis_plans": {"e1": dict(plan_id="E1-AP-v1",
        path="experiments/e1_lite/ANALYSIS_PLAN.md", sha256=h)},
    "code": dict(normalization=fm.NORMALIZATION, files=fm.code_fingerprint(Path.cwd())),
    "landmarks": None, "route_snapshots": []}
assert fm.manifest_violations(m) == []
assert "lat=24,lon=121" in fm.manifest_text(m)
with patch.object(fm, "write_text_once", return_value=h) as writer:
    fm.write_manifest_once(Path.cwd() / "unused-audit-target.json", m)
    assert writer.call_count == 1
    assert "lat=24,lon=121" in writer.call_args.args[1]
```

沒有新增 non-blocking finding，故無 non-blocking disposition／owner 待配置。未將原 finding defer；依治理 §4.4，R2 仍 blocking 的下一步是由 Orchestrator 派 **exactly one Alternate Independent Review**，不是 R3 或自行開新 cycle。

## Scope、執行指令與結果

讀取 `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3（尤其 §3.3、§5、§7、qualification）、治理本文 §2.3、§3.8、§4.1～§4.7、Implementation Profile §6～§7、orch-default §6～§7。R2 核對入口為 R1 全文及 correction diff，不重作其他 Tickets 或 SPEC-E1 全面審查。另核對 OC-1、SPEC-E1 的上述適用段落、兩份 CL decisions、高風險 record §5、TI-C14-5、first-run G-E1／G-E2 分工、DESIGN 的契約與凍結相關段落、既有 schemas／validator／pace producer；`designate_holdout.py` 僅讀原碼。

| 指令／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`；`git rev-parse 292150c`；開始時 `git status --short` | HEAD／BASE 如檔首；status 空。 |
| `git log --oneline --name-only 292150c..HEAD`；`git log --format=oneline --name-only 0243643..e120877` | 實作只有 `ef73b0e` 與 `626e0c0`；其餘為 governance records。 |
| `git diff --stat 292150c..e120877`；`git diff --numstat 292150c..e120877 -- src/moto_copilot/contracts/freeze_manifest.py tests/test_freeze_manifest.py` | 共 7 檔；新增模組 787 行、測試 1276 行，另為 `docs/governance/records/**`。已逐段讀模組及修正測試。 |
| `git diff 0243643..e120877 -- src/moto_copilot/contracts/freeze_manifest.py`；同範圍 `-- tests/test_freeze_manifest.py` | 修正限於四項 findings；既有 AC(7) 測試從要求回顯路徑改為禁止回顯，另新增 74 個案例。worklog §10.4 記錄了此改動理由，§10.5 更正舊的過強宣稱。 |
| `git diff --name-status 626e0c0..HEAD` | 只有 run record、worklog；最終 implementation 與 correction commit 相同。 |
| `git diff --exit-code 292150c..e120877 -- src/moto_copilot/contracts/__init__.py src/moto_copilot/contracts/schemas.py src/moto_copilot/contracts/validate.py tests/test_integration_b1.py tests/test_integration_r1.py tests/test_contracts.py` | 無差異、exit 0；`CONTRACT_VERSION` 仍 `0.3`，既有 contracts 及這些測試未改。 |
| `python -c "import sys,os; print(sys.executable); print(os.environ.get('PYTEST_DEBUG_TEMPROOT'))"` | PATH Python 位於本 worktree；既有 pytest temp root 位於 worktree 內。沒有以環境目錄路徑啟動 Python、未覆寫 temp root。 |
| **`python -m pytest -q`** | **exit 0；`2722 passed in 66.00s (0:01:06)`**。 |
| **`python -m pytest -q -rxX`** | **exit 0；`2722 passed in 56.85s`**；沒有 xfail／xpass／skip 摘要。 |
| `rg -n 'xfail\|skip' tests/`（實際 regex 使用 alternation）；再查 `pytest.(mark.(xfail\|skip\|skipif)\|xfail\|skip)` 及 `from pytest import` 形式 | 寬掃描只命中既有「skipped」測試名稱／docstring；marker 掃描無命中，rg exit 1。另以 `git ls-files -- tests` 的每個 `.py` 做 AST Name／Attribute 掃描：`tests_AST_skip_xfail_markers=[]`。 |
| `Get-Content -Encoding utf8 <明確檔案>`／`Select-Object`；`rg -n <pattern> <明確路徑>` | 上述契約、原碼、測試與紀錄的閱讀方式。首次 Get-Content 未指定 encoding 出現顯示錯碼，已以 UTF-8 重讀；沒有修改來源。部分大批輸出被截斷，所需 R1、修正及條款另分段讀取。 |
| `Get-Content -Encoding utf8 experiments/cr01_checks/designate_holdout.py`（只讀） | 原碼第 41、44 行為 sorted ids、逗號連接、UTF-8 SHA-256；FM-5 相同。沒有 import／執行腳本，也沒有枚舉真實 holdout。 |
| stdin `@' ... '@ \| python -`：合成資料＋`unittest.mock.patch` 的獨立探測 | 合法 manifest／完整 verify 通過；90 個自由欄位交叉拒寫、21 個 R1／Windows 案例拒絕；實際 11 檔 scope 的內容讀取次數 0／0／1；52 個 malformed derived 案例專用拒絕；超大 margin 回傳 violation；表頭不符只讀一檔。所有探測使用 socket guard，只有明確的本 worktree 原碼讀取及記憶體資料。 |
| stdin 追加探測：無小數／度數符號的座標 | 三個形狀都通過；明示座標在 8 處通過格式且到達 mocked writer。結果見 R1-18-01 殘餘 finding。沒有寫出 probe 檔、manifest 或 fixture。 |
| stdin 第一次嘗試 | `ModuleNotFoundError: No module named 'moto_copilot'`，exit 1；pytest 的 import path 設定沒有套用到裸 Python。後續在探測內只將本 worktree 的 `src` 加到 `sys.path` 後重跑成功，沒有更改環境／專案檔案。 |
| git metadata release gate：`git ls-files` 結果僅在記憶體比對 `.env`、`.gpx`、`.fit`、`data/raw/`、`data/private/`、`data/bmw/` 樣式 | `tracked_release_gate_matches=0`；只輸出計數，沒有讀取或列舉私有目錄。 |
| `git show HEAD:<兩個實作／測試路徑>`，Python 計算 blob SHA-256 | 模組 `c9039027e7286bbcfe0553d6193bd24393dabd64b8cd500a2a880706f8056e75`；測試 `bcad276f4060b3123c71c62908f2dd2d57b443655a94f928be3369c3beb042c1`；與 worklog §10.6 相同。 |
| `git diff --check`；寫入前 target.exists() | tracked diff check exit 0；audit target 不存在，以新檔建立。 |

兩次完整 pytest 含既有 SPEC-B1／SPEC-R1 integration tests 與新模組全部 415 個案例。全套通過不能排除測試尚未涵蓋的座標反例。

## Regression、共通規則及高風險核對

| 要求 | R2 結論 |
| --- | --- |
| R-18-1／CL-E1-1：T、B 及 FM-6 | 公開 rule-T／B 函式未改；T 為單次 CRLF→LF、其他 bytes 不變，FM-6 仍用 T。`test_r18_1_*`、`test_r18_3c_*` 通過。 |
| R-18-2 | plan 與 manifest 自身用 T；兩張凍結表與 landmarks 用 B，規則不是參數；相關 `test_r18_2_*` 通過。 |
| R-18-3(a)～(d) | plan 的 LF／CRLF 同值通過，非換行 byte／lone CR 拒絕；兩表只改換行仍拒絕；`a\r\r\nb` 只替換一次；manifest LF／CRLF 自身 hash 核對皆通過。`test_r18_3a_*`～`test_r18_3d_*` 通過。 |
| R-18-4、AC(8) | UTF-8／LF、拒絕 CR、write-once、既有檔案 bytes 不變的測試通過；函式未因修正放寬。 |
| CL-E1-4、CL-E1-5 | 檔案外形未改；公開 derived 的 contract-1 驗證、contract-3 驗證、n_rows 核對均保留，相關 AC(6) 測試通過。掃描沒有被刪除，但其 FM-4 座標排除仍有上述缺口。 |
| 加嚴掃描是否誤拒本來必須通過的真實值形狀 | 自行在記憶體用 `IngestParams().ingest_version`＝`ingest-b1-1`、既有 `build_pace_table`、3 趟各 90 個合成路段、`min_segments=30` 建表；manifest 帶 `data_origin=real` 只測該 enum（實際輸入全是合成）、`research-01.json`、實際 FM-6 的 11 個程式路徑、既定計畫路徑、`public12+c1` 與合法 snapshot 項目。`manifest_violations=[]` 且完整 `verify_freeze` 成功，回傳 270 個合成列。沒有發現這些既有合法形狀被誤拒。worklog C-18-4 的未來 `ingest-0.3` 仍依 CL-E1-5 改名或 route DA；本 R2 沒有自行放寬。 |
| AC(1)～(9)、既有契約 | 全部既有指定案例及 import AST 測試通過；FM-7／FrozenEntry 同名同值的 test 通過；新增模組只直接 import stdlib／contracts。沒有修改契約版本、實作 E2 消費端或產生正式 freeze。整體 FM-4 不能因此標 PASS。 |
| E-1／E-2／E-5 | worklog §6、§10 列 AC／R-18-*／finding 與測試對照及完整 pytest 輸出；本 Reviewer 另重跑兩次完整 gate。僅一個既有測試的三個參數化期待被合理更正；B1／R1 未回歸。 |
| E-3／E-4、H-2 | 原、新 fixture 及本 record 反例均可追溯為程式內捏造的代號、座標、數字、日期與路徑；沒有真實軌跡／住家位置、真實行程對應或真實騎乘時間。新測試 autouse `no_network`、模組無傳輸路徑，本次無外部請求。沒有修改裁切／錨點代換，該機制不屬此 correction。release metadata gate 0 命中；格式風險仍 blocking。 |
| E-6／E-7、H-3 | worklog 更正 R1 的不成立宣稱並記錄修正；本次自行重現停止時點與專用例外，不以突變摘要代替。沒有新增 GPX reader／保留行程入口；沒有執行 experiments 腳本。合成數字未寫成 E1 Lite／E2 結果，未新增百分位數、較導航準或啟發式已驗證的宣稱。 |

## NOT VERIFIED 與 authority

- **NV-1 — 真實騎乘資料、holdout 清單事實、正式凍結：NOT VERIFIED；required authority＝acceptor。** RB-7／OC-1 §4.2 未授權本 Reviewer 取得私有資料。真實研究表／衍生表、真實 holdout hash／count、G-4、G-7～G-11 及真正 freeze commit 未核對；正式 E1 Lite／E2 **NOT RUN**。合成驗證不代表 12/5 Gate、AB-11／AB-13 整體完成。
- **NV-2 — 本次 R2 runtime binding：NOT VERIFIED by Reviewer；required authority＝dispatcher（Orchestrator）。** 本 HEAD 尚無 #18 R2 派工／回收事件；請依 Bindings §3.3 在 run record §6 補登本次事件（接續事件 12），核對 session／rollout、全部 turn 的實際 model／effort／sandbox、存取紀錄、唯一新增檔案與 record hash。Reviewer 沒有讀取 worktree 外路徑，沒有代寫 dispatcher 的紀錄。R1 事件 11 的 binding 已存在，但不能代替 R2。
- **NV-3 — Executor 的 44／23 個 mutation runs 與以舊模組重跑得 51 failures：NOT VERIFIED；evidence owner＝Executor。** 執行腳本與原始輸出不在此受審 subject，依禁令不讀外部 scratchpad，也不修改模組重現突變。這些是附加 self-verification，不是本 Ticket 額外的 gate；不影響本次已自行執行的測試與反例結論。

C-18-1／2 已由事件 10 的 CL-E1-4／5 固定語義；C-18-3 維持 acceptor 範圍。本文不作設計決定、不宣告 Spec Integration Audit／phase acceptance，不新增 approval stage。最後檔案核對以 `git status --short`、`git diff --exit-code` 確認僅本 audit record 為新增檔，tracked artifacts 沒有變更。

Verdict: BLOCKING
