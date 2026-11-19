# Issue #26 — cycle 2 / R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，AB-3、AB-10、AB-13 的部分）→ SPEC-RTE v1（`docs/governance/records/decisions/derivation-spec-rte.md` §4.7 RS-1～RS-8、DD-RTE-3、§6.0 E-1～E-7、§6.3、§13 CL-RTE-1／2／3）＋ `decision-20261119-issue26-qda.md` R-26-1～R-26-3 ＋ `decision-20261119-issue26-qda-escalated.md` R-26-4～R-26-7 ＋ `decision-20261119-issue26-qda3.md` R-26-8～R-26-10 ＋ `ruling-20261119-issue26-c1.md` cycle 2 要求 → Issue #26 |
| Subject | 本 dedicated worktree 的 detached HEAD **`e6e0de2c7bd18f55f402169c6e7b9c7ff994614e`**；Ticket BASE **`817f155c0e0fa7ae29eef492c82709ac6d1b8011`** |
| Correction boundary | cycle 2 R1 subject `9ee65fda2a72a77eef7345aedbd87834900cd543` → 本次 HEAD；implementation correction `dba8937fe4667010f34244df8e643fca85182a7c`；worklog `994ff19`；DA `6e2ad83` |
| Audit kind | **Ticket R2 closure review，cycle 2；不是 Spec Integration Audit** |
| Role | **`primary_reviewer`，Codex**；Bindings m3 O-6 |
| 高風險類別／日期 | **H-2、H-3**；2026-11-20（Asia/Taipei） |
| 結果 | R1 §2.1 的外層 exception chain 已解；§2.2 的既有 getter 反例已解，但 correction 新增的事後結構判斷仍能把實際 getter 失敗變成 `invalid_point`。**R1-26-01 尚未完整解決，剩餘 Medium／blocking**。CL-RTE-3 符合 |

## 1. Assurance 與審查範圍

| Context independence：四項 properties | 滿足方式與證據界限 |
| --- | --- |
| Independent context | Fresh Codex thread，未繼承 Executor、R1、Alternate 或 DA 的對話；由磁碟重讀 cycle 2 R1 record 與 correction，自行形成判斷。正式 records 及 worklog 的結論均是待驗證主張 |
| Verifiable binding | 依 Bindings §3.3 的 dedicated-worktree 機制。run record `docs/governance/records/run/run-20261118-oc1-run3.md` §6 **事件 89（`:186`）**記 correction return 並將 C-26-10／11 交本次 cycle 2 R2；事件 85、87、88 分別記 FA 授權、R1 binding 與 CL-RTE-3。**本 subject 止於事件 89，尚沒有本次 R2 dispatch／回收的 binding 事件**；dispatcher 須在本次「#26 cycle 2 R2」事件補記 session、全部 turn_context、存取核對及原樣回收 hash（NV-1）。不把事件 87 的 R1 binding 當成這次 R2 的 binding |
| Autonomous access | 自行閱讀契約、原始碼、測試、git 歷史與 correction diff；自行執行兩次完整 pytest、例外矩陣、baseline 比對、記憶體突變及新反例。沒有委派 subagent，沒有請 Executor 代查 |
| Self-written record | 本 record 由本 Codex Reviewer 自行寫入，是唯一新增的非 ignored 檔案；沒有修改、stage 或 commit implementation、tests、契約或其他 records。dispatcher 依 O-6 核對 rollout、status 及原樣回收前後 SHA-256，不改寫本 record |

| 實際 models／diversity | 證據 |
| --- | --- |
| Executor | run record §6 **事件 89**：`gov-executor`，agentId `a7e73a6bdba7423be`，dispatcher 核對全部 263 則 assistant 訊息，集合只有 (`claude-opus-5-5`, `high`)，符合。引用該正式紀錄，不讀取 worktree 外 transcript |
| Primary | 本次執行者是 **Codex**。Bindings qualified mapping 為 `gpt-6.1-sol`／`high`／`workspace-write`；本 subject 尚未記錄本次全程 runtime 實際觀測，須由 dispatcher 依 O-6 核對（NV-1），不將 mapping 寫成已觀測的實際 model |
| Diversity | **no model diversity claim**。不以產品名稱或不同角色代替 actual assignment 證據 |

四項 properties 中 binding 的最終外部核對仍待 dispatcher；完成且相符之前，不宣稱正式 audit binding 已驗證。

本次範圍限於 R1-26-01 的兩項 residual、R1 §2.3 required fix、FA cycle 2 結果與 closure 證據、CL-RTE-3，以及 correction 直接造成或暴露的 blocking defect／回歸。不重新進行第二次無限制 full audit。R1 的其餘 PASS 以未變 source、測試保留、AST 比對與完整 suite 驗證其延續，不將本 record 擴為 SIA、phase acceptance 或整體 OC-1 acceptance。

## 2. Finding：R1-26-01 — 部分解決，仍 blocking

### 2.1 外層 exception chain：RESOLVED

`coverage.py:120` 的 `_detached` 實際清除 `__cause__`／`__context__` 並將 `__suppress_context__` 設為 False；公開 `share_pct`（`:134`～`:144`）與 `compute_ridden_share`（`:429`～`:441`）在同一個 CoverageError 的 handler 內重新拋出它。它不是只隱藏 formatted traceback。

本人以獨立 assertions 核對 tests 提供的 **18 個入口 × 6 種 caller exception × 一般／外層 except＝216 例**，以及 **2 種 count 物件 × 2 個引數位置 × 6 種 exception × 一般／外層 except＝48 例**，合計 **264 例全通過**。每例檢查 exact CoverageError、stage reason、`str`／`repr`／完整 `traceback.format_exception`／`vars`／`args` 無內外層合成值、兩個 chain 欄位實際為 None、`__suppress_context__ is False`。獨立 Mapping 及 getter 矩陣同樣滿足 chain 後置條件。ERROR_CASES 的外層 except regressions 也在兩次 suite 通過。

因此原 R1 §2.1 的 High／H-2 帶值 chain 路徑已解決；不延續其已被反證的事實主張。這不消除下節不同機制的 stage-reason residual。

### 2.2 固定 getter 的原反例已解，但事後結構檢查會吞掉實際 getter 失敗

**Severity：Medium；blocking。Owner：Issue #26 Executor（技術修正責任）；本 cycle 後續 routing 由 Orchestrator 負責。** 保留 **R1-26-01** 的 identity，不另命名為新 work item 或重設 cycle。

**契約依據：** CL-RTE-1 第 2、3 項與 R-26-1；FA §3.3「要達成的結果」第 1、2 項；cycle 2 R1 §2.2、§2.3：getter 實際拋出的 Exception 要轉為該讀取階段 reason，不能改當本模組自己的缺欄位驗證；真正缺少欄位的既有 reason／訊息則保留。沒有 point 必須維持 class 結構不變的輸入限制。

**原反例的進展。** 本人自行建立 {lat, lon} × {track, route} × {AttributeError, AttributeError/CoverageError 雙重子類別} × {一般, 外層 except} **16 例**，全部得到正確 `invalid_track`／`invalid_route`，值與 chain 乾淨。泛用 `__getattr__` 點、初始化的 slots 點與一般點結果相同；真正缺 lat／lon 的 object／tuple／dict／單欄位物件仍得到原 `invalid_point` 訊息。原先的 `getattr` default 機制確實已移除。

**剩餘缺陷的程式證據。** 新增的 `coverage.py:219`～`:231`：

```python
try:
    return getattr(obj, name)
except Exception:
    if _absent(obj, name):
        return _MISSING
    raise
```

`_absent`（`:207`～`:216`）在 getter 已執行且已失敗之後才觀察結構。getter 可以移除自己的 descriptor 再拋出例外，此時靜態查找找不到屬性，類別又沒有 dynamic hook，便回傳 True。實際已發生的 caller failure 被消化成 `_MISSING`，`_plain_point`（`:238`～`:242`）回傳 None，最後 `_points`（`:308`～`:310`）拋出模組自己的 `invalid_point`。**即使原 getter 拋普通 ValueError，也會被吞掉**。

**本人執行的最小重現**（`t` 是本 worktree 的 `tests/test_routes_coverage.py`，GOOD_ROUTE 為既有合成路線）：

```python
import sys
sys.path[:0] = ["src", "tests"]
import test_routes_coverage as t

class Point:
    lon = 0.0

    @property
    def lat(self):
        del type(self).lat
        raise ValueError("AUDIT_SELF_REMOVING_0.0345678")

try:
    t.compute_ridden_share(t.GOOD_ROUTE, [t.PACE], {t.PACE: [Point()]})
except t.CoverageError as error:
    assert error.reason == "invalid_point"  # 實際結果；契約要求此階段為 invalid_track
    assert str(error) == "invalid_point: every track point needs lat and lon"
```

不移除 `lat` 的同一 getter 則得到 `invalid_track: a listed track could not be read`。這不是請模組觀察 caller 內部已處理的例外：`getattr(obj, name)` 已將原始 ValueError 拋到 coverage 的 `except Exception`，是 coverage 在後續判斷中吞掉它。**CL-RTE-3 沒有豁免這條路徑。**

本人另跑完整對照，原始輸出：

```text
unchanged getter controls: 24 correct stage reasons
self-removing getter: 24 incorrect invalid_point; expected track=invalid_track / route=invalid_route
both modes: lat+lon, track+route, ValueError+AttributeError+AttrCoverage, normal+outer except
all outward errors exact CoverageError, all six presentation surfaces clean, actual chains None; no value-leak claim
```

24＝lat／lon × track／route × 3 種例外 × 一般／外層 except。每例建立新的 class，不借其他案例的 mutation。所有值是合成 placeholder；沒有原始值或 chain 外洩的主張。

**Blocking 理由。** 此反例較窄，沒有值外洩，故剩餘 severity 為 Medium。它仍直接違反本 cycle 必須建立的固定 stage reason，且是新 `_attribute`／`_absent` correction 直接暴露的實作缺陷；R1 §2.2 已將同一「getter 失敗改判缺欄位」契約違反列為 blocking。generic point 的明文介面沒有 immutable-descriptor 前提，不能用新增隱含限制排除反例。一般 suite 及固定 getter 矩陣通過不證明完整 requirement 成立。

**Required fix／closure evidence。** 讓實際由 caller getter 拋到模組的 Exception 保持該讀取階段的固定轉換，不因該次讀取已改變物件／類別結構而誤認為從未存在的欄位；維持真正缺欄位的既有 ERROR_CASES reason／訊息、generic point、BaseException、無值與實際 chain=None 保證。以本節 24 例與 24 個不移除 descriptor 的對照、既有 missing-field controls 及 R1 §2.3 矩陣提供 regression evidence，worklog 更正 §12.3／§12.8 的完整保護主張。具體 HOW 不由 Reviewer 指定，且本 record **不授權再派同 cycle correction 或 cycle 3**；後續先依第 7 節進 exactly one Alternate Review。

**Root cause 與進展限制。** 這是 R1-26-01 同一 residual：caller 的讀取例外未依 CL-RTE-1 成為該階段 reason，而被錯誤分流到模組自己的驗證。屬 FA §3.5 定義的 caller 決定 reason／未滿足轉換的 root cause；並非新算法、Mapping 協定歧義或讀取完成後的內部程式錯誤。本次 R2 後仍未解，適用不得以 rework 授權 cycle 3 的限制。

## 3. CL-RTE-3、concerns 與回歸核對

| 項目 | 本人核對與判斷 |
| --- | --- |
| R-26-8 (a)、(b) | 獨立建立繼承 Mapping、未覆寫 contains 的物件；getitem 拋 KeyError／KeyCoverage。一般與外層 except 均不向外拋錯，完整結果等於空 mapping 的 `RouteCoverage(None, None, 11)` |
| R-26-8 (c) | contains 拋 ValueError，一般／外層 except 均為 exact CoverageError、`invalid_tracks`、值乾淨、兩個 chain=None |
| R-26-8 (d) | contains=True 後 getitem 拋 KeyError／KeyCoverage，一般／外層 except 均是同階段乾淨 `invalid_tracks`，不回退 null。四分支連同 d 的兩種變體共 10 例全通過 |
| R-26-9 | 模組說明 `coverage.py:58`～`:59` 只表示以 membership 為準，caller mapping 內已處理的例外不可觀察；沒有偵測其內部失敗的宣稱。既有讀取行為 `_lookup` 未改 |
| R-26-10 | worklog §12.4／§12.6／§12.8／§12.9 引 DA record、標 C-26-9「已裁決（CL-RTE-3）」並加入測試對照；§12.7 有完整 4411 passed 輸出。dba8937 到本 HEAD 的程式／測試無變更；本次兩次 pytest 在本 HEAD 重跑 |
| C-26-10 | 未賦值但已宣告於 slots 的 lat 是存在的 descriptor，實際讀取失敗；track→invalid_track、route→invalid_route。本人各在一般／外層 except 重現，值與 chain 乾淨；初始化 slots 的對照可正常計算。符合 R1 區分「真正不存在」與 getter 失敗的要求。**接受此處置，無新 finding**；owner Executor，不需另開工作 |
| C-26-11／C-26-7 | 在記憶體將 `_NearIndex` 換成拋固定 RuntimeError 的內部實作，確可重現外層 ValueError context。該替換只用於觀察內部程式錯誤，沒有證明實際產品存在這條故障。此時 caller 資料已複製成內建值，非 caller 讀取 Exception；R1 §7 與 FA §3.5 已排除此類內部程式錯誤，不擴為新的 catch-all 要求。**維持原 disposition，無新 finding**；owner Executor，將來若有具體產品 defect 依當時契約處理 |
| ERROR_CASES | 在記憶體載入 R1 subject 的 coverage，將 43 例逐一與本 HEAD 比較，**reason、完整訊息、args 全部相同**。另 7 組 share_pct 不合格計數的 reason／訊息相同；本模組自己的錯誤沒有回歸 |
| R1 其餘 PASS／FA 結果 4 | R1 subject 的 1352 行測試是本 HEAD 測試的完整未改 prefix；只追加 268 行。BaseException、三種點、時間不讀、unlisted 不碰觸、AC(1)～(8)、CL-RTE-2 條件與已知限制 tests 在兩次完整 suite 全通過，無刪除或弱化 |
| R-26-4／CL-RTE-2 算法 | `_cumulative`、`_sample_leg`、`_NearIndex`、`_counted`、CoverageError、RouteCoverage 的 AST 與 e772d3f 相同；常數及 LEG_DIRECTIONS 未改。RS-6 仍為 n=0→0，否則 max(1,100*n//N)，只移至 `_share_pct`。沒有加入 D／L／P 的產品門檻、沒有軌跡插值或取樣相位變更 |
| 範圍／匯出 | correction 的 src／tests／experiments diff 只含 coverage 與本票測試。routes/__init__.py 從 R1 subject 到 HEAD 無變更；Ticket BASE 到 HEAD 僅首次新增 import 與四個 exports。所有禁止修改路徑與其他既有測試無變更 |

C-26-8 仍依第 2 節判為未完整解決；C-26-9 依 CL-RTE-3 關閉。沒有新增 non-blocking finding，故沒有待延長 cycle 的 non-blocking follow-up。

## 4. 實際命令、版本與 evidence

全部命令 cwd 都是本 worktree。使用 PATH 上的 **python 3.11.2**；以 resolved path 斷言 interpreter 與現有 PYTEST_DEBUG_TEMPROOT 均位於本 worktree，沒有改變該環境變數，沒有另選 interpreter。stdin probes 只匯入本 worktree 的 src／tests，沒有直接執行 experiments 腳本或作網路呼叫。

| 命令／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse 817f155`、`git status --short` | SHA 如檔首；審查前及寫 record 前 status 空 |
| `git log --oneline 817f155..HEAD`、`git show --format=fuller --stat dba8937` | implementation commits 為 516a0f4、e772d3f、9edea76、dba8937；其餘只涉及 records。dba8937 只改兩個程式／測試檔，引用 R1-26-01 與 CL-RTE-3，與 worklog commit 分離 |
| `git diff 9ee65fd..HEAD -- src tests experiments` | coverage +73/-5、tests +268/-0；新增 wrapper、detachment、事後屬性結構檢查及 regression tests。沒有其他 src／tests／experiments 變更 |
| `git diff 817f155..HEAD`、`git diff 9ee65fd..HEAD` | 以 subprocess 在記憶體取得完整 diff，分別 4708 行／14 個 file sections、963 行／7 個 sections；以歷史、各角色 records 與產品檔案核對範圍。沒有以整體 diff 擴為第二次 full audit |
| `git diff --stat 817f155..HEAD`、`git diff --stat 817f155..HEAD -- src tests experiments` | 完整合併 stat 見下；產品範圍 3 檔、2100 insertions；與 worklog §12.8 的產品合併 stat 一致 |
| `git diff --name-only 817f155..HEAD -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py src/moto_copilot/routes/segmenting.py experiments DESIGN.md README.md docs/spec docs/ui prototype` | 無輸出 |
| `git diff --name-only --diff-filter=MD 817f155..HEAD -- tests`；`git diff --name-only 9ee65fd..HEAD -- src/moto_copilot/routes/__init__.py` | 均無輸出 |
| **`python -m pytest -q`** | **exit 0；4411 passed in 225.93s (0:03:45)** |
| **`python -m pytest -q -rxX`** | **exit 0；4411 passed in 208.29s (0:03:28)**；沒有 skipped、xfailed 或 xpassed 摘要 |
| `rg -n -i 'xfail\|skipif\|pytest\.skip\|mark\.skip\|unittest\.skip' tests`（實際 regex 使用 alternation） | 0 命中。另 `rg -n 'skip\|xfail' tests` 僅兩個普通名稱／說明字串，無 skip／xfail marker |
| PowerShell here-string `@'…'@ \| python -`：獨立 caller／counts／getter／Mapping／missing／slots／dynamic／C-26-11 probes | 264＋16＋10 矩陣及 controls 通過；C-26-10 接受，C-26-11 的人工注入情形重現。獨立 assertions 含 exact type、stage reason、六種呈現面及實際 chain |
| 同上：self-removing getter 對照 probe | 24 個保留 descriptor 的 controls 正確；24 個移除 descriptor 再拋錯的 cases 均錯判 invalid_point（第 2.2 節）；exit 0 表示反例 assertions 成立，**不是產品 PASS** |
| 同上：AST／baseline／prefix／git-metadata 檢查 | 43 組 ERROR_CASES、7 組 count errors 相同；幾何等 AST、既有測試 prefix、禁止路徑皆符合。`git ls-files -z` 僅在記憶體比對禁止樣式並輸出數量，data／GPX／FIT／key／.env 禁止項 **0**，沒有列出或開啟這些路徑 |
| 同上：15 種記憶體突變 | 全部 DETECTED：放行 caller CoverageError、沿用 caller reason、counts 型別檢查移出保護、移除轉換、explicit cause、implicit context、只隱藏 context、不清 context、getattr default、round、ceil、移除至少 1、取樣相位平移、軌跡插值、短 leg 改 null。突變只編譯到獨立 module，不覆寫任何檔案；不是 Executor 的 99 種突變全數重跑 |
| `git diff --check 817f155..HEAD -- src tests experiments`；`git diff --exit-code`；`git diff --cached --exit-code` | exit 0；無 whitespace error、tracked 或 staged 修改 |

測試工具的準備錯誤如實列明：最初 stdin import 少 src、再少 tests 搜尋路徑，各出現 ModuleNotFoundError；補路徑後 probe 少匯入 Mapping，補上後全矩陣成功。第一次突變 harness 的 caller error 來自原 module，未觸發 mutant 同名 exception 分支；改由 mutant 自己建立 exception 後正確偵測。第一次 round 突變改到 docstring，改成精確替換 `return` 算式後正確偵測。byte-for-byte 工作檔與 git blob 比較第一次失敗是 checkout CRLF；正規化換行後相同。上述失敗都是 audit harness 準備問題，沒有改產品或測試，也沒有將失敗執行記成成功。

完整 Ticket BASE→本次 HEAD stat（git 預設欄寬所產生的省略路徑原樣記錄）：

```text
 docs/governance/records/audit/issue-26-c1-alt.md   |  218 +++
 docs/governance/records/audit/issue-26-c1-r1.md    |  222 +++
 docs/governance/records/audit/issue-26-c1-r2.md    |  202 +++
 docs/governance/records/audit/issue-26-c2-r1.md    |  229 +++
 .../decision-20261119-issue26-qda-escalated.md     |  307 ++++
 .../decisions/decision-20261119-issue26-qda.md     |   97 ++
 .../decisions/decision-20261119-issue26-qda3.md    |   79 +
 .../decisions/derivation-spec-rte.md               |   17 +
 .../decisions/ruling-20261119-issue26-c1.md        |  271 ++++
 .../records/run/run-20261118-oc1-run3.md           |   14 +-
 docs/governance/records/worklog/issue-26.md        |  835 ++++++++++
 src/moto_copilot/routes/__init__.py                |    5 +
 src/moto_copilot/routes/coverage.py                |  475 ++++++
 tests/test_routes_coverage.py                      | 1620 ++++++++++++++++++++
 14 files changed, 4590 insertions(+), 1 deletion(-)
```

Working tree 的 coverage／test 分別為 475／1620 個 CRLF；換成 LF 後與 HEAD blob 完全相同，無 semantic delta。coverage LF SHA-256 **`e417147a3c1b059386e6e9a99adcddf6c6b9ad23ba318dcafdb196d684a33a77`**，與 worklog 一致；test LF SHA-256 **`2abdae9a3f120d69cfd68ac921c3b46190bfee7b9e50f6ad214b4bb79eb2cc2d`**。沒有改換行。

## 5. E-1～E-7 與 H-2／H-3 最低核對

| 要求 | 本次結論 |
| --- | --- |
| E-1 | worklog §12.7 完整輸出 4411 passed 可對應最終產品內容；本人於本 HEAD 兩次全套通過。無 skip／xfail。**測試 gate 通過不等於整體契約符合** |
| E-2 | §12.4 對應 R1 §2.1／2.2、R-26-8／9；§12.8 引前面各 AC 表與 FA。既有 AC／CL-RTE-2 證據保留；新的第 2.2 節反例使完整固定 stage reason 仍不能標 PASS |
| E-3 | 新測試只有合成 marker、fake ids，at／xs 公式沿用赤道海面附近的虛構 geometry；本次 probes 同樣只用合成 placeholder。無真實軌跡、住家位置、真實行程對照或真實加油站 |
| E-4 | coverage 無 HTTP／IO／log 呼叫。測試 no_network fixture 封鎖 socket、create_connection、getaddrinfo；既有 get_route 僅合成 bytes／Snapshot Mode。新增 correction tests 不經 route engine；本次 probes 無網路操作 |
| E-5 | worklog §12.8 已補產品範圍的 BASE→dba8937 合併 stat，另列禁止路徑的空 diff；dba8937→本 HEAD 僅 records。本人補列本 HEAD 的完整 stat 並獨立確認禁止路徑／既有測試無變更；完整 suite 包含 B1、R1、E1 與 routes_pace_eta 回歸，全通過 |
| E-6 | worklog §12.5／12.8 有 H-2／H-3 self-verification、99 種突變的主張；本人另以 15 種記憶體突變與新反例驗證。大部分 correction evidence 有效，但完整 getter stage conversion **FAIL：R1-26-01**；不得以突變數量替代反例判斷 |
| E-7 | RS-8、CL-RTE-2 條件與四項限制說明保留；沒有把合成幾何數字稱為真實表現、設定稱為已驗證、保守估計稱為百分位數，沒有比導航準或官方道路驗證的宣稱。worklog 先前錯誤主張已在 §12.6 更正；§12.3／12.8 的完整保護主張仍須依第 2.2 節收斂 |

**H-2：** index 禁止項 0；correction diff、tests、worklog 與 audit evidence 的座標來源可追溯為合成。成功／null 輸出只有三個計數，無座標；新程式無寫檔、log、第三方傳送路徑。原帶值 chain defect 已解；剩餘 finding 是 stage-reason 違約，沒有證據主張真實資料已實際外洩。隱私裁切與錨點代換屬未變 G-ING，既有合成測試仍通過；真實裁切品質不因而標 PASS。

**H-3：** 本 record 的執行結果有命令輸出；未做項目列 NV。未新增開啟 holdout 的路徑；只讀 trip_ids 列出的 mapping 鍵之保護保留。沒有把技術檢查／單元測試當成 E1 Lite／E2 真實實驗，也沒有把反向相同／同路 100 當全域保證。反例顯示固定 reason 的全稱宣告尚超過 evidence，已明列 blocking，沒有將整體保護標為已證明。

## 6. NOT VERIFIED

| ID | 項目與原因 | Required authority／owner |
| --- | --- | --- |
| NV-1 | 本次 R2 全部 turn_context 的 actual model／effort／sandbox、fresh dispatch、存取 rollout 與原樣回收 hash，尚不在本 HEAD 的 run record；依禁令不讀 worktree 外 session 檔自證 | **dispatcher／Orchestrator**，依 O-6 在本次 R2 dispatch 事件核對並記錄；不符者不可採為有效 formal audit |
| NV-2 | NV-RTE-2：真實路線／裁切軌跡 coverage、真實點距與缺口、50 m／100 m／3 點的品質、真實規模效能及真實裁切品質；無私人資料明確路徑授權，沒有嘗試取得 | **acceptor（RB-7）**；不擋本票合成驗收範圍 |
| NV-3 | Executor 99 種突變的外部 scratchpad／逐筆 transcript 不在 worktree，未讀取；本次獨立跑 15 種，不宣稱重現全部 99 種 | **dispatcher** 如需核對歷史證據；本 audit 不要求外部存取 |
| NV-4 | GitHub 即時 Issue bytes／metadata 未查詢；依 pack 原文及 run record §4 所記 body hash，不宣稱重新核對遠端 bytes | **dispatcher** 保存的 Issue evidence；本次禁止網路，不需要遠端查詢 |
| NV-5 | 其他 Python 版本、尚未實作的下游 caller、RTE-4 與 Spec-level 整合未在本次驗證 | 各下游 owner／之後的 **SPEC-RTE SIA reviewer**；本次不是 SIA |

## 7. 後續 authority 與流程

**R1-26-01 尚未 closure。** Orchestrator 依治理 §4.4 派 **exactly one Alternate Independent Review，fresh context**，pack 包含本 record 第 2.2 節的可重現反例、原 cycle 2 R1、FA ruling 與 CL-RTE-3。不新增 R3／R4，不以本 record 授權另一輪 correction。

Alternate 後仍未解才進 Final Adjudication；依 FA §3.5／治理 §4.5，同一 root cause 已在 cycle 2 R2 後未解，之後 FA **不得以 rework 授權 cycle 3，須 route 至 Design Authority**。本 finding 主張 accepted contract 違反，不能逕以 deferral 當成符合。Reviewer 不自行變更 generic point 契約或設計新 exclusion。當前沒有「真實資料已實際外洩」的 finding，不據此啟動 acceptor 外洩處理。

只新增本 audit record；沒有修改、stage 或 commit 其他檔案。未讀取、列出或搜尋私人資料、憑證或 worktree 外路徑；沒有網路／GitHub 呼叫、另行執行 experiments 腳本、真實實驗或 private ride 執行。

Verdict: BLOCKING
