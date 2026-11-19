# Issue #26 — cycle 1 / R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`；acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-RTE v1（`decisions/derivation-spec-rte.md` §4.7 RS-1～RS-8、DD-RTE-3、§6.0、§6.3、§13 CL-RTE-1／CL-RTE-2）＋`decision-20261119-issue26-qda.md` R-26-1～R-26-3＋`decision-20261119-issue26-qda-escalated.md` R-26-4～R-26-7 → Issue #26 |
| Subject | 本 dedicated worktree，detached HEAD `476e6b0ec0f68a152c834d21b30f08bea7e1a75a`；BASE `817f155c0e0fa7ae29eef492c82709ac6d1b8011` |
| Correction | R1 subject `c84102156de7c412b6d2159b449478ac8e8042ed`；implementation `516a0f4`；correction `e772d3fb955f5e2948b641f592e6d62c2c560bfe`；worklog §10 `14c3998` |
| Audit kind | Ticket independent audit，**R2 closure review，cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`，Codex；Bindings m3 O-6 |
| High risk | H-2、H-3（`decision-20261117-high-risk-categories.md` §5） |
| 日期 | 2026-11-19 |
| 結論 | **R1-26-01 NOT RESOLVED，High／blocking**。CL-RTE-2 的修正符合要求；兩次完整 pytest 通過，仍不足以消除例外保護的殘餘缺口 |

## 1. Assurance

| (a) Context independence：四項 properties | 滿足方式與證據界限 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，只收到 bounded pack 與 repo instructions，未繼承 Executor 或 R1 對話。自行從磁碟重讀 R1 record、兩份 DA record、修正後原始碼、測試與 worklog §10；所有既有結論均視為待驗證主張 |
| Verifiable binding | 依 O-6 以 dedicated worktree 派工。**本 subject 的 run record §6 最後事件是 82（targeted correction），尚無本次「#26 R2 dispatch」事件或其 binding 欄位**。78 是初次 Executor、79 是 R1、80／81 是 DA、82 是 correction，均不能冒作本次 R2 binding。dispatcher 須在本次 #26 R2 dispatch 事件補記並核對完整 rollout 的 model／effort／sandbox、fresh thread、存取紀錄與 record hash。此項最終驗證為 NOT VERIFIED（NV-1），不虛構事件編號或觀測結果 |
| Autonomous access | 在本 worktree 自主讀原始材料、git 歷史與差異，親自執行兩次全套測試、八種必要突變、合成反例及回歸核對；沒有依靠 Executor 代查，沒有派 subagent |
| Self-written record | 本檔由本 Codex Reviewer 親自建立，是唯一新增檔案；實作、測試、契約與其他 records 均未修改、stage 或 commit。dispatcher 依 O-6 核對 status，原樣回收並比對 SHA-256，不得改寫本紀錄 |

| (b) 實際 model 與 diversity | 證據 |
| --- | --- |
| Executor | `run/run-20261118-oc1-run3.md` §6 事件 **78、82**（`:175`、`:179`）：同一 `gov-executor`，agentId `a7e73a6bdba7423be`；dispatcher 分別觀測 83、177 則 assistant 訊息，集合皆為 {(`claude-opus-5-5`, `high`)}，符合 mapping。未存取所引用的 worktree 外 transcript |
| Primary | 本次執行者是 **Codex**。O-6 的指定 mapping 是 `gpt-6.1-sol`／`high`，但本 subject 沒有本次 R2 的完整 runtime model／effort／sandbox 觀測，不能把指定值當實際值；待 dispatcher 依 NV-1 記錄 |
| Diversity | **no model diversity claim**。Bindings §5 未宣告 diversity 關係；本次 Primary 的全程 binding 也尚待 dispatcher 核對 |

本次內容判斷與 dispatcher 的 binding 驗證分開。NV-1 完成前，不宣稱 formal audit binding 已核對通過。

## 2. Finding：R1-26-01 — NOT RESOLVED

**Severity：High；blocking；H-2。Owner：Issue #26 Executor。** 沿用 R1 finding ID，因為仍是 caller-object 讀取時的例外沒有完整轉成安全輸出；不是重新開一個無限全面 audit。

**契約依據。** R1 record §2 required fix；SPEC-RTE DD-RTE-3／RS-1、CL-RTE-1；`decision-20261119-issue26-qda.md:61`、`:70`～`:71`（任何 caller `Exception`，固定原因、無值、`__cause__` 與 `__context__` 都為 `None`）；OC-1 AB-10。沒有把 caller 拋出的 `CoverageError` 排除在外。模組 `coverage.py:47`～`:56` 仍宣告失敗與訊息保護。

### A. Guard 以錯誤型別作為可信來源，原樣放行 caller 的 CoverageError

`src/moto_copilot/routes/coverage.py:124`～`:143` 新增的 `_guarded` 對 `CoverageError` 走獨立分支，`:134`～`:135` 直接回傳原例外，`:143` 再拋出。同一個 `try` 內也執行 caller property、container 與 mapping 協定，因此該型別不能證明錯誤是本模組產生。

本人以 stdin 執行下列合成反例（`@' ... '@ | python -`；未新增測試檔）。路線由本 worktree 的合成 helper 經 `get_route` 取得，長 1250.5 m，不涉及短於上游最低長度的路線：

```python
import sys, traceback
sys.path[:0] = ["src", "tests"]
import test_routes_coverage as t
from moto_copilot.routes import CoverageError, compute_ridden_share

class Point:
    lon = 0.0
    @property
    def lat(self):
        raise CoverageError("caller_reason", "SYNTHETIC_0.0123456")

route = t.adopted_one_way(t.xs(0, 1250.5, step=10))
compute_ridden_share(route, [t.PACE], {t.PACE: [Point()]})
```

實際捕捉後的檢查輸出（只印判斷，不印任何真實位置）：

```text
caller_CoverageError type=CoverageError reason=caller_reason str_leak=True repr_leak=True traceback_leak=True cause_none=True context_none=True
caller_chained_CoverageError type=CoverageError reason=caller_reason str_leak=False repr_leak=False traceback_leak=True cause_none=False context_none=False
```

第二例的 getter 先拋含合成字串的 `ValueError`，再於 `except` 中 `raise CoverageError("caller_reason", "caller detail") from error`；結果原 chain 仍在。第一例則證明，**即使兩個 chain 欄位皆為 None，仍不代表值已移除**。

另以 caller 拋出 **本模組已定義的 `INVALID_TRACK` reason** 重跑十種入口：`lat`、`lon`、track iteration、track length、trip_ids iteration、trip_ids length、tracks `in`、tracks `[]`、route point、另一趟列出行程缺漏加上壞點。每一例皆得到：

```text
same_caller_exception=True str_leak=True repr_leak=True traceback_leak=True
```

所以只檢查 reason 是否在常數清單內也不足以修正；列出行程失敗仍是 error 而非 null，但 error 本身不安全。`tests/test_routes_coverage.py:1028`～`:1053` 的十例只讓 caller 拋其他 exception types，沒有覆蓋 caller 自建的 `CoverageError` 或其 chain，故全套通過仍漏掉本例。

### B. 本次數值複製修正前仍有未保護的公開讀取

修正也更動並測試公開匯出的 `share_pct` 數值子類別路徑（`coverage.py:114`、`tests/test_routes_coverage.py:1084`～`:1092`）。但 `coverage.py:112` 的 `isinstance(value, bool)` 在複製前可讀取 caller 的 `__class__`，該步沒有 guard。本人另外執行：

```python
class Count(int):
    @property
    def __class__(self):
        raise ValueError("SYNTHETIC_0.0123456")

coverage.share_pct(Count(3), 1000)
```

實際輸出：`share_pct_int_subclass_probe ValueError CoverageError=False synthetic_leak=True`。非 int 的同類物件也會傳出原 `ValueError`。這是此次明確檢查的 caller 數值讀取面向；不是取整公式的錯誤。`compute_ridden_share` 在呼叫 `share_pct` 時已使用 plain ints，因此本例不否定其正常計數結果，但公開 helper 的 caller 例外保護仍不完整。

**Required fix。** 對 caller 協定執行處的所有 `Exception` 安全轉換，包含 caller 自己建立的 `CoverageError` 與其 subclass／chain；不能只憑 exception type 或合法 reason 就原樣放行。區分本模組自行產生的驗證錯誤與 caller 錯誤，維持既有有效 reason／行為，並涵蓋公開數值 helper 在轉換前的型別檢查。新增合成 regression：正常及已帶 cause／context 的 caller `CoverageError`、合法 reason 但含值的 detail、上述計數讀取；逐例核對固定原因、`str`／`repr`／完整 formatted traceback 無合成值、兩個 chain 欄位均為 None。維持 BaseException 不攔截、泛用點、time 不讀、unlisted trips 不碰、既有 RS 算法與錯誤／null 分界；worklog 對 R1-26-01、C-26-4 的已解決主張須反映驗證結果。

這些都是合成反例；**沒有證據主張真實私有資料已實際外洩**。沒有新增 non-blocking finding，故沒有新增非阻擋後續工作。

## 3. R-26-1～R-26-7、Q-DA-26-1 與 concerns 的 closure

| 項目 | 本次獨立判斷 |
| --- | --- |
| R-26-1／CL-RTE-1 | **未完整滿足**，見 R1-26-01。普通 ValueError 等失敗已正確轉換；共用 guard 的 CoverageError 例外分支仍漏值及 chain |
| R-26-2 | 必要的原始 getter、mapping、序列、trip_ids regression 與對照皆存在並通過；兩種必要突變亦被抓到。但未涵蓋本 finding 的 exception 型別／數值入口，不能推論「任何 Exception」皆安全 |
| R-26-3 | worklog §10 有引用、對照、完整 pytest 輸出與 H-2 self-verification；§10.2／§10.7 把 R1-26-01、C-26-4 寫為已修正的主張未被完整證明 |
| Q-DA-26-1 | **已由有效 DA routing 處置**：run 事件80記 E-DA/D2，81記 escalated DA（`claude-fable-5-2`／`xhigh`）；兩份 decision 與 SPEC-RTE §13 在 subject 內。依 CL-RTE-2 審查，不再把條件外的 23／0 或稀疏 0 當實作錯誤。未提出新的 boundary 爭議 |
| R-26-4 | **符合**。`_cumulative`、`_sample_leg`、`_NearIndex`、`_counted` 的 AST 與 R1 完全相同；RS-6 算式不變，只在輸入驗證後增加 plain int 複製。常數100／50／3不變；沒有把 D／L／P 加進產品流程，也沒有新 null／error 條件 |
| R-26-5 (a)、(b) | **符合**。tests `:127`～`:170` 的 P 以 haversine full scan 計算接近狀態，核對正反樣本數及鏡像；D 每不超過10m取位置（含兩端）核對 ≤45m；L 使用 ≥205m。`:233` 的全部7案例先斷言 P，再比較整個 RouteCoverage 與來回2倍計數；`:254` 另外核對去回幾何不同的來回路線及其反向 |
| R-26-5 (c)、(d) | **符合**。`:876` 的4組 U-1 包含部分接近、R1合法路線正反各一次、來回＋兩趟；反轉、種子1／7／2026 shuffle、trip_ids／mapping換序皆比較整個結果。指定相同／平行及兩個 get_route 案例先核對 D／L；`:892` 測3000.5／3037／3099m三個餘數，`:902` 測約74.1m點距。Snapshot fixture 改為合成稠密軌跡，符合 DA 授權且有原稀疏點不滿足 D 的反證 |
| R-26-5 (e) | **符合**。`:916`～`:952` 固定 P 不成立時正向(23,3,13)／反向(0,0,13)、D 不成立的相同三點(0,0,13)、150.5m leg (0,0,2)／200.5m (100,3,3)、10度斜交 n≥3 與垂直0；前兩例經 get_route，名稱／docstring 明示條件之外與已知限制 |
| R-26-5 (f)、(g) | **符合**。本人三種幾何突變均被抓到。既有 test function AST 只有 worklog §10.5 所列6個變更，沒有刪除 test function，新增12個 test functions（參數化後共增加26例）；其他既有斷言不變，無 skip／xfail |
| R-26-6 | **符合**。`coverage.py:32`～`:45` 明寫 U-1 的方向／順序／時間意義與四個限制；`:756` 的 docstring 測試擴充並保留原斷言。檢閱新增說明、test註解與worklog §10，沒有把 route reversal equality 或「同路就是100」寫成一般保證。數值保證的例外處理另見 finding，不能以用語測試通過代替 |
| R-26-7 | **符合其 CL-RTE-2 部分**。worklog §10.2／§10.6 明寫 Q-DA 已依 CL-RTE-2 處置、三列條件式 PASS、U-1／條件外案例對照、突變與最終說明文字；先前段落保留並明示以§10更正為準 |
| C-26-6 | **在此次修正範圍內**。AdoptedRoute 保護是同一輸入驗證的 fail closed 擴及，沒有改上游介面／檔案或拒絕正常 get_route 值；本人160組差分與合法合成路線測試支持。它同樣受本 finding 的 guard 缺口影響。處置：不新增 finding；Reviewer 已完成此項核對 |
| C-26-7 | 讀取後的幾何運算處理 plain float／int、內建容器與模組字串，沒有再讀原 caller 物件；不要求把任意程式錯誤全包成輸入錯誤。**不能用這一點豁免讀取階段的 CoverageError，或公開 share_pct 尚未複製前的 caller 讀取**。處置：依本 finding 修正；owner Executor |

CL-RTE-2 的 A-5 是供 acceptor 知悉，非等待批准的 gate（DA record §9）；選項S／I沒有被本 correction採用。轉達責任仍屬 Orchestrator。TI-RTE-ING-2／TI-RTE-DOC-2不擴成本票實作範圍，E1 AP-8與FM-6保持不變。

## 4. 回歸與全部 AC 核對

下表測試皆在 `tests/test_routes_coverage.py`，本人兩次完整 suite 都執行並通過；AC 的數值案例通過與 DD-RTE-3 的阻擋問題分開判斷。

| AC | 結果與主要證據 |
| --- | --- |
| (1) S42 | 相同／平行在 D、L 內100，反向在 P 內整個結果相同（上節）。96%長度案例97／101→96；分離≥200m→0；單一垂直相交→0；只有unlisted trip接近→0；多趟union與順序無關。`:200`～`:271`、`:330`；原R1通過項無回歸，Z／X依合成幾何與DA讀法成立 |
| (2) RS-6 | `test_ac2_rs6_rounding`六個指定例子與其他邊界；幾何3／301→1、95／101→94；N≤400所有n的0／100與整數門檻一致性保留；三種必要突變均被抓到。plain計數結果符合RS-6，caller型別例外見finding |
| (3) 片段 | `test_ac3_*`：2不計、3計、多片段、去程尾2＋回程首2不合併（0／42）、3＋3計6，保留R1結果 |
| (4) 取樣 | `test_ac4_*`與`test_rs3_on_an_exact_multiple_of_100_m_the_end_is_a_sample`：250m取0／100／200、N為leg合計、端點與插值／重點規則，保留R1結果 |
| (5) 接近 | `test_ac5_*`與`test_rs4_exactly_50_m_is_near`：49.9／50.1m、50m包含、軌跡不插值、網格與full scan一致，保留R1結果 |
| (6) null／error | `test_ac6_*`三種null、duplicate／非有限／範圍錯誤、混合缺漏與損壞全部通過；caller讀取失敗未變成null，惟部分錯誤輸出仍違反隱私契約 |
| (7) 幾何、I/O與輸出 | `test_ac7_*`及CL-RTE-1對照：Bare／GeoPoint／TrackPoint同值、time getter不讀；unlisted Untouchable不碰；AST與獨立import測試無pace／experiments／HTTP／file／logging；RouteCoverage只有三個計數欄位。普通訊息測試通過，不能涵蓋本次反例 |
| (8) RS-8 | `test_ac8_the_module_docstring_states_the_rs8_limits`保留既有斷言並核對新增五項說明；100m／50m／3點仍為未以真實資料核對的MVP設定 |

## 5. 本人執行的命令、檢查與結果

所有 cwd 都是本 worktree；以 PATH 上的 `python` 執行，沒有指定另一個 interpreter、修改 PYTEST_DEBUG_TEMPROOT，或存取主 checkout。`python -c` 印出的 interpreter 與既有 temporary root 均位於本 worktree。

| 命令／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse 817f155`；`git log --oneline 817f155..476e6b0` | 與檔首SHA相符；11筆commit，程式實作為516a0f4及e772d3f，其餘在records內 |
| `git diff --stat 817f155..476e6b0`、`git diff --name-only 817f155..476e6b0` | 9檔，2555 insertions／1 deletion；程式只有coverage、exports與本票新測試，另6個record檔 |
| `git diff c841021..476e6b0 -- src tests experiments`（原始碼差異與測試分段檢閱）、`git diff --numstat c841021..476e6b0 -- src tests experiments` | 僅coverage +96／-25、test +395／-13；沒有experiments變更 |
| `git diff 817f155..476e6b0 -- src/moto_copilot/routes/__init__.py` | 只新增import與四個exports，保留既有名稱；correction未改此檔 |
| `git diff --name-only e772d3f..476e6b0 -- src tests experiments` | 空，final subject程式與correction一致 |
| `git diff --name-only 817f155..476e6b0 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py src/moto_copilot/routes/segmenting.py experiments DESIGN.md README.md docs/spec docs/ui prototype` | 空；禁止修改範圍、FM-6及AP-8未變 |
| `git diff --name-status --diff-filter=MD 817f155..476e6b0 -- tests` | 空；BASE既有測試未修改。本票測試相對R1的6個函式修改另以AST核對，符合§10.5 |
| `git diff --check 817f155..476e6b0` | exit 0、無輸出 |
| **`python -m pytest -q`** | **exit 0；4053 passed in 224.72s (0:03:44)** |
| **`python -m pytest -q -rxX`** | **exit 0；4053 passed in 214.91s (0:03:34)**；沒有xfail／xpass／skipped摘要 |
| `rg -n 'xfail\|skipif\|pytest\.skip\|mark\.skip\|unittest\.skip\|@skip' tests/`的等效alternation regex；另以Python AST遍歷tests的attribute與from-import | regex無命中（exit 1）；AST skip／skipif／xfail／skipIf／skipUnless markers共0 |
| Python stdin：比較R1／HEAD四個geometry definitions的AST；從`git show c841021:src/moto_copilot/routes/coverage.py`於記憶體載入R1版本，random seed2602做差分 | 四個AST皆相等；160組合成單向／來回、部分接近、49.9／50.1／200m偏移、空ids／缺少列出軌跡的正常輸入，回傳dataclass各欄全部相等 |
| Python stdin：caller failure／chain／count probes | §2列實際輸出；同一guard的十條入口洩漏；chained CoverageError保留兩個chain欄位；公開share_pct型別讀取可傳出ValueError |
| Python stdin：coverage AST imports與dataclass欄位；tests AST差異 | 只有標準函式庫、ingest與routing imports；結果只有ridden_share_pct／n_counted／n_samples；既有test函式修改6個、刪除0個、新增12個 |
| Python stdin：`git ls-files -z`結果只在記憶體比對、不印禁止候選路徑 | `.env`、*.gpx／*.fit／*.key與data下tracked path數量0；不讀任何該類檔案 |
| Python SHA-256（LF正規化） | coverage：`7e19f5aa7e0cc2545437b2d5be362fee76b0f1588cd36486869de80dfd058d37`，與worklog相符；test：`c0b367fd2c6c9944b96ec0005da16b9253f507083fdf19935d609408328b64d8` |
| 寫record後的`git rev-parse HEAD`、`git status --short`、`git diff --exit-code`、`git diff --cached --exit-code`；Python檢查record末行 | HEAD不變；status僅`?? docs/governance/records/audit/issue-26-c1-r2.md`；兩個diff皆exit 0；末行為`Verdict: BLOCKING` |

完整測試包含既有 `test_integration_b1.py`、`test_integration_r1.py`、`test_e1_run.py`、`test_routes_pace_eta.py`。第一次stdin反例未加入src至sys.path，得到ModuleNotFoundError；補上本worktree的src後重跑取得§2證據，該harness失敗不冒充產品結果。最初PowerShell預設解碼讀出亂碼的指示檔已以UTF-8重讀。

### 八種必要突變的獨立重跑

以stdin Python parent呼叫獨立 `sys.executable -c` 子行程；從受審source擷取單一function AST，在記憶體改寫，必要時同步package exports；不修改任何檔案。子行程執行 `pytest.main(['-q','-p','no:cacheprovider','tests/test_routes_coverage.py','-k', selection])`，收集實際assertion結果。不是只替換字串或推測測試會失敗。

| 突變 | selection／結果（每項exit 1） |
| --- | --- |
| 拿掉例外轉換，原例外傳出 | `cl_rte_1_a_caller_object`：10 failed，155 deselected |
| 改成raise CoverageError from原例外 | 同上：10 failed，155 deselected |
| RS-6改round | `ac2_rs6_rounding or ac2_rs6_a_geometric`：6 failed，17 passed，142 deselected |
| RS-6改ceil | 同上：9 failed，14 passed，142 deselected |
| RS-6拿掉至少1 | 同上：6 failed，17 passed，142 deselected |
| 取樣從leg終點起算 | `ac4 or outside_cl_rte_2`：4 failed，4 passed，157 deselected |
| 取樣置中（相位移餘數的一半） | 同上：4 failed，4 passed，157 deselected |
| 對軌跡連線插值，每段20等分 | `not_interpolated or outside_cl_rte_2_condition_d`：2 failed，163 deselected |

前兩種突變被抓到，只證明測試可以抓到整體拿掉保護或直接加chain；**不能證明依型別放行caller CoverageError的現行例外分支安全**。沒有宣稱本人重跑Executor歷史全部74種突變。

## 6. E-1～E-7 與 H-2／H-3

| 要求 | 判斷 |
| --- | --- |
| E-1 | worklog §10.8保存完整4053 passed輸出（223.76s）；本人兩次全套亦4053 passed，無skip／xfail。Executor使用no:cacheprovider不改測試範圍 |
| E-2 | §10.2／§10.6逐條AC、R-26要求與測試對照存在。CL-RTE-2的條件式讀法已更正；CL-RTE-1／R1-26-01的完成主張仍不成立，見finding |
| E-3 | 新位置由at／xs／ys與10度斜交公式產生，trip ids為fake字串，時間為合成值；GPX為合成bytes、snapshot為FakeEngine。新增diff沒有真實軌跡、住家位置、真實trip對照或加油站資料 |
| E-4 | coverage無網路路徑；測試autouse拒絕socket／create_connection／getaddrinfo，get_route使用合成target bytes或synthetic Snapshot Mode及拒絕transport。本人未呼叫外部服務 |
| E-5 | worklog已有BASE與correction diff stat；本人核對BASE..final HEAD的禁止路徑／既有測試零修改，必要既有測試在全套內通過 |
| E-6 | worklog §10.3／§10.9有H-2／H-3 self-verification；本人重跑必要八種突變與最低核對。H-2例外保護仍失敗，不能以self-verification聲稱滿足 |
| E-7 | RS-8與四項限制明載；沒有P90、比Google Maps準、主管機關驗證、已驗證門檻、把合成數字寫為真實表現等主張。CL-RTE-2一般保證的文字問題已修正；與現實不符的「所有caller Exception都安全」另由本finding指出 |

**H-2最低核對。** index禁止路徑數0；diff／fixture／record的測試位置、軌跡與時間可追溯到合成公式；成功回傳不含座標，coverage沒有file／logging／第三方傳送路徑；失敗回傳仍可能帶出caller值與chain，所以H-2訊息保護不通過。隱私裁切、錨點代換屬G-ING及既有測試範圍，本票沒有改動，相關suite通過不等於真實裁切品質驗證。

**H-3最低核對。** 所列測試、差分、突變與反例都是本人實跑；其餘歷史execution evidence與真實資料另列NOT VERIFIED。沒有引入開啟holdout的程式，unlisted trips隔離測試通過；沒有執行experiments，也沒有將本次技術檢查稱為E1 Lite／E2結果。CL-RTE-2的P／D／L、U-1與限制文字有對應證據，數字只指合成案例。

## 7. NOT VERIFIED 與後續 authority

| ID | 項目與原因 | Required authority／處置 |
| --- | --- | --- |
| NV-1 | 本次R2的fresh dispatch／全程實際model、effort、sandbox與access audit／record回收hash。subject的run只到事件82，沒有本次R2事件；禁止讀取worktree外rollout | **dispatcher／Orchestrator**：依O-6在本次#26 R2 dispatch事件補齊全程核對。不能引用79的R1 binding充當R2，也不能由Reviewer猜補實際model |
| NV-2 | NV-RTE-2：真實裁切軌跡點距、紀錄缺口、真實coverage表現與規模效能、真實隱私裁切品質。未獲RB-7授權，沒有讀任何私有資料 | **acceptor**；本票不以真實資料為gate，不自行取得資料 |
| NV-3 | Executor全部74種歷史突變的逐次transcript與外部scratchpad不在worktree；只見worklog主張，本人獨立重跑必要八種 | **dispatcher**，如需核對歷史原始execution evidence；不得把本record寫成74種皆由Reviewer執行 |
| NV-4 | GitHub即時Issue bytes／metadata，依本pack禁止連網，只使用附錄原文與run §4記載的body hash | **dispatcher**保管並核對建立Issue的原始bytes；本次未重新驗證該原始byte hash，未指稱Issue內容變動 |

依治理§4.4，本次仍blocking，下一步由 **Orchestrator派 exactly one Alternate Independent Review（fresh context）**；不得派R3／R4。Alternate獨立判斷上述剩餘finding，仍有未解問題時交Final Adjudication。本record不自行派工、不裁決設計、不授權新cycle，也不把Ticket review當Spec Integration Audit、phase acceptance或release authorization。

本次未讀、列出或搜尋私有資料目錄，未讀.env／憑證，未存取主checkout或worktree外路徑，未發網路／GitHub請求，未執行或載入experiments下任何檔案。唯一新增為本audit record；測試自動產生的ignored caches除外。

Verdict: BLOCKING
