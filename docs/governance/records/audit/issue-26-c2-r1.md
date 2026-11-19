# Issue #26 — cycle 2 / R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，accepted `873e37ae98d701c076b1bc533c7993ca62c2dd6c`；AB-3、AB-10、AB-13 的部分）→ SPEC-RTE v1（`docs/governance/records/decisions/derivation-spec-rte.md` §3、§4.1 DD-RTE-1／DD-RTE-3、§4.7 RS-1～RS-8／TI-E1-RTE-1、§4.10、§6.0 E-1～E-7、§6.3、§13 CL-RTE-1／CL-RTE-2）＋ `decision-20261119-issue26-qda.md` R-26-1～R-26-3 ＋ `decision-20261119-issue26-qda-escalated.md` R-26-4～R-26-7 ＋ `ruling-20261119-issue26-c1.md` cycle 2 要求 → Issue #26 |
| Subject | 本 dedicated worktree 的 detached HEAD **`9ee65fda2a72a77eef7345aedbd87834900cd543`**；Ticket BASE **`817f155c0e0fa7ae29eef492c82709ac6d1b8011`** |
| 比較基準 | cycle 1 final `476e6b0ec0f68a152c834d21b30f08bea7e1a75a`；cycle 2 rework BASE `acf6475`；implementation commits `516a0f4`、`e772d3f`、`9edea76249fc5e74bcbbfa38bf1ee8fe06ec6105` |
| Audit kind | **Ticket R1，cycle 2（full audit）**，由 Final Adjudication ruling 授權；**不是 Spec Integration Audit** |
| Role | **`primary_reviewer`，Codex**，Bindings m3 O-6 |
| 高風險類別 | **H-2、H-3**；適用 `decision-20261117-high-risk-categories.md` §5 最低核對範圍 |
| 日期 | 2026-11-19（Asia/Taipei） |
| 結論 | **R1-26-01 未完整解決，High／blocking**。原本的型別放行與未保護 counts 機制已移除，但仍有外層 exception context 帶值，以及 C-26-8 的 reason 依例外型別改變。另將 C-26-9 的協定語義交 DA，不以 ambiguity 建立 implementation finding |

## 1. Assurance

| (a) Context independence：四項 properties | 滿足方式及證據界限 |
| --- | --- |
| Independent context | Fresh Codex thread；只收到本次 bounded pack、repo instructions 與工作目錄，沒有繼承 Executor、cycle 1 Reviewer、Alternate 或 DA 的對話。正式 records 的結論均作為待驗證主張，自行形成判斷 |
| Verifiable binding | 依 Bindings §3.3 專用 worktree 機制。`run/run-20261118-oc1-run3.md` §6 **事件 85** 記 FA binding 與 cycle 2 授權，**事件 86**（`:183`）記 rework 後分支 **(a)「派 cycle 2 R1」**。本 subject 的事件止於 86，尚無本次 R1 的 session／rollout／全程 binding 核對列；dispatcher 須於本次 **#26 cycle 2 R1 dispatch 事件**補記並核對，見 NV-1。不把 86 的 Executor 核對或 79／83 的 cycle 1 核對冒充本次 binding |
| Autonomous access | 自行讀取本 worktree 的契約、原始碼、測試、歷史與兩組完整 diff；自行執行指定兩次完整 pytest、11 種記憶體突變、caller matrix 與獨立幾何參考比較。沒有派 subagent，沒有請 Executor 代查 |
| Self-written record | 本檔由本 Codex Reviewer 親自寫入，是唯一新增的非 ignored 檔案。沒有修改 implementation、tests、contract、gates 或其他 records，沒有 stage／commit。dispatcher 依 O-6 核對 rollout、status 與回收前後 SHA-256，原樣保留本 record |

| (b) 實際 models 與 diversity | 證據 |
| --- | --- |
| Executor | run record §6 **事件 86**：同一 `gov-executor`，agentId `a7e73a6bdba7423be`；dispatcher 核對全部 222 則 assistant 訊息，集合 {(`claude-opus-5-5`, `high`)}，符合；事件 78／82 是先前階段。不讀取其 worktree 外 transcript |
| Primary | 本次執行者是 **Codex**。Bindings 的 qualified mapping 是 `gpt-6.1-sol`／`high`／`workspace-write`；本 subject 尚無本次全程 runtime 觀測，不把指定 mapping 寫成已觀測結果，須由 dispatcher 在本次 R1 事件記錄實際值（NV-1） |
| Diversity | **no model diversity claim**。Bindings §5 未宣告 diversity 關係；不能以不同產品名稱代替實際 assignment 證據 |

本 record 的內容判斷與 dispatcher 的 binding 核對分開；NV-1 完成前不得宣稱正式 audit binding 已驗證。

## 2. Finding：R1-26-01 — NOT RESOLVED

**Severity：High；blocking；H-2。Owner：Issue #26 Executor。** 本次保留既有 finding ID，不把同一例外隔離問題重命名為新 cycle 起點。依據是 DD-RTE-3、CL-RTE-1 第 2、3 項、R-26-1，以及 FA §3.3 結果 1、3 的固定 reason、無值、`__cause__ is None`／`__context__ is None` 後置條件。

### 2.1 呼叫端正在處理例外時，新的 CoverageError 仍連上帶值的外層 context

**程式證據：** `src/moto_copilot/routes/coverage.py:139`～`:154` 的 `_call` 在本地 `except` 結束後，於 **`:153`** 執行 `raise CoverageError(reason, detail)`。這只消除了該處捕捉的內層 exception context；若呼叫端本來就在 `except` 裡，Python 會將新例外的 `__context__` 設為仍在處理中的外層例外。`share_pct` 的 **`:120`**、軌跡點的 **`:249`**、其餘 caller readers 都共用此路徑。模組說明 **`:46`～`:54`** 及 worklog **§11.2（`:485` 起）**「所以兩個欄位都是 None」的敘述在此不成立。

本人在 stdin 以合成位置建立 AdoptedRoute，getter 拋固定文字的 caller CoverageError，外層 ValueError 帶合成字串；counts 則以 `__class__` 會拋固定文字 ValueError 的物件測試。實際輸出：

```text
track exact True reason invalid_track cause_none True context_none False context_is_ambient True formatted_has_marker True
counts exact True reason invalid_counts cause_none True context_none False context_is_ambient True formatted_has_marker True
```

完整 `traceback.format_exception` 先顯示：

```text
ValueError: AUDIT_SYNTHETIC_0.0123456

During handling of the above exception, another exception occurred:
...
moto_copilot.routes.coverage.CoverageError: invalid_track: a listed track could not be read
```

可重現的最小結構（`t` 是本 worktree 的 `tests/test_routes_coverage.py`；僅使用它的合成 route）：

```python
class Point:
    lon = 0.0
    @property
    def lat(self):
        raise CoverageError("caller_reason", "inner fixed")

try:
    raise ValueError("AUDIT_SYNTHETIC_0.0123456")
except ValueError as ambient:
    try:
        compute_ridden_share(t.GOOD_ROUTE, [t.PACE], {t.PACE: [Point()]})
    except CoverageError as error:
        assert error.__context__ is ambient
        assert "AUDIT_SYNTHETIC_0.0123456" in "".join(traceback.format_exception(error))
```

另親自重跑 tests 的 **18 個入口 × 6 種 exception＝108 例**：正常呼叫全部滿足既有 `assert_clean_coverage_error`；同一批呼叫移入外層 `except ValueError` 後，**108／108** 的新錯誤 context 都是外層例外，完整 traceback 都含合成值。`share_pct` 的兩種 count 物件 × 兩個位置 × 六種例外，**24／24** 同樣帶出外層 context。它不依賴 caller 使用特殊 CoverageError 子類別；普通錯誤處理／fallback 就能觸發。getter 內拋出的原始例外本身也處在這條外層 chain 中。

`str`／`repr`、reason 與型別可以乾淨，仍不足以滿足完整 traceback 與 chain 的明文保證。這是仍可帶值離開模組的具體路徑，**High／blocking**，不是對 logging 或尚未實作呼叫端新增要求。

### 2.2 C-26-8：getattr 的 default 依 AttributeError 型別吞掉 caller 失敗，reason 不再是讀取階段的 reason

**證據：** `coverage.py:179` 的兩個 `getattr(point, ..., _MISSING)` 會把屬性 getter 拋出的 `AttributeError` 視為缺少欄位；`_call` 不會看到該例外，`_points` 的 **`:250`～`:251`** 改拋模組自己的 `invalid_point`。本人以普通 AttributeError，及下列 caller 能建立的雙重子類別，對 lat／lon、track／route 共 **8 例**重現：

```python
class AttrCoverage(CoverageError, AttributeError):
    pass
# lat 或 lon 的 property：
raise AttrCoverage("caller_reason", "AUDIT_SYNTHETIC_0.0123456")
```

八例的向外型別恰為 CoverageError、值與 chain 乾淨，但 reason 全為 **`invalid_point`**；同一讀取階段改拋 ValueError 時，track 是 **`invalid_track`**、route 是 **`invalid_route`**。真正沒有 lat／lon 的普通物件對照則仍是模組自己的 `invalid_point: every track point needs lat and lon`。

因此這不是只改錯誤的 detail：caller 可以藉例外型別決定走「模組自己的缺欄位驗證」或「caller 讀取失敗」分支。FA §3.3 結果 1 明確要求每個 caller Exception（含 CoverageError 子類別）都使用與一般例外相同的階段 reason，且不能憑 caller 能製造的性質決定來源；R-26-1 也沒有 AttributeError 的排除。**此殘餘本身為 Medium／blocking**：沒有值外洩的主張，但明確違反本次要建立的 stage conversion，不能因先前版本也如此便視為符合。併入本 finding，不另增需求。

### 2.3 Required fix 與 closure evidence

- 使所有 caller 讀取失敗在**已有外層 exception 正被處理**的情況下，向外也只有恰為 CoverageError、固定階段 reason、無值，且兩個 chain 欄位都為 None；完整 formatted traceback 不含內／外層合成值。不能只隱藏 traceback 顯示而保留非 None 的 context。
- 不再把 caller getter 實際拋出的 AttributeError／CoverageError 雙重子類別當成本模組產生的缺欄位驗證；同時保留真正缺少欄位的既有 ERROR_CASES reason／訊息。不限制泛用點介面。
- regression 至少涵蓋上述 108＋24 的正常／外層 except 對照、lat／lon、route／track 的 AttributeError 與雙重子類別；持續核對 exact type、reason、str／repr／完整 traceback／vars／args 無值及兩個 chain 欄位為 None。保留 BaseException passes through、時間不讀、未列出行程不碰觸、內建值對照與 RS 算法。
- worklog 新增更正與實際 evidence；不把 §11.2／§11.8 的整體保護主張繼續記為已證明。E-5 補錄 Ticket BASE 到修正後最終 subject 的合併 stat，與個別 correction delta 分開。

修正的具體 HOW 屬 Executor，仍限 FA 封閉檔案清單；若必須變更契約、介面或模組自己的驗證語義，依 FA 分支 (b)／治理 §2.4 route DA。本 record 不替 Executor 選設計。

兩個殘餘都屬 R1-26-01「caller 讀取例外沒有滿足安全轉換」問題；其中 §2.1 更直接符合 FA §3.5 的帶值 chain root cause。**若 cycle 2 R2 後這個 root cause 的 blocking 仍未解，不得以 rework 授權 cycle 3**，依該 ruling 及治理 §4.5 轉入其指定路徑。本次仍是 cycle 2 R1，沒有提前宣告 R2 結果。

以上只有合成證據，**不主張真實私有資料已實際外洩**，不觸發高風險 §5「已實際外洩」的 acceptor 處理。沒有其他 non-blocking finding；因此沒有另需 disposition 的 non-blocking finding。

## 3. Q-DA-26-3 — C-26-9 的 Mapping 協定邊界

**Required authority／owner：Design Authority。** 此編號避開 FA 已保留給 counts 語義的 Q-DA-26-2；它是新提出的 routing signal，**不是 implementation blocking finding**。

`coverage.py:223` 用 `trip_id in tracks`；繼承 Mapping 而未覆寫 `__contains__` 的物件，其預設 contains 會呼叫 `__getitem__`，將 KeyError 解釋為 False。本人以普通 KeyError、以及 `class KeyCoverage(CoverageError, KeyError)` 實測，`__getitem__` 對列出的鍵拋出含合成值例外，但 `in` 正常回傳 False；compute 回傳 `(None, None, 11)`。值沒有外洩。空 dict 的真正缺鍵對照同樣合法回傳 null。

需要 DA 寫定的具體界線：CL-RTE-1 的「查鍵與 in 的任何 Exception／讀取失敗不是 null」是否要求觀察**預設 Mapping.__contains__ 內已消化的 __getitem__ 例外**，包含兼具 CoverageError 的 KeyError 子類別；還是以公開 mapping 協定的正常 False 為 RS-2 的「沒有提供軌跡」。前者將本例視為失敗，後者則視為標準缺鍵訊號。普通缺鍵本身就是以 KeyError 表達，無法僅從這段受審程式的正常 False 推知它代表缺鍵還是 adapter 失敗。

與 C-26-8 不同，這裡是 caller 的 Mapping 協定呼叫正常回傳 False，並非 coverage 直接以 getattr default 攔掉 getter 例外。Reviewer 不自行擴張到 caller 協定內部的所有已處理例外，也不自行添加 KeyError exclusion。FA 沒有就這個協定邊界作裁決，worklog §11.9 只是 concern。依治理 §4.2／§2.4 交 DA；**不能把 C-26-9 或 CL-RTE-1 的這部分標為 PASS**。這個 ambiguity 的處置與 §2 的既有明文缺陷分開；不需等 DA 才能進行不依賴它的修正。

## 4. 全範圍 AC、invariants 與裁決核對

下列測試均在 `tests/test_routes_coverage.py`，在本次兩次完整 suite 通過；數值案例通過不消除 §2 的反例。

| AC／條款 | 獨立核對及判斷 |
| --- | --- |
| AC(1) 相同／平行 30 m，S42／SB8-T21 | `test_ac1_s42_a_route_equal_to_a_listed_track_is_100`、`test_ac1_s42_a_track_parallel_30_m_away_is_100`、兩個 get_route tests，均先核對 D、L；三個餘數 3000.5／3037／3099 m 與約 74.1 m 軌跡點距的 tests 保留。D 用 ≤10 m 間隔（含端點）及逐點 haversine ≤45 m，L 用 ≥205 m；100 的證據限於條件內 |
| AC(1) 96%／分離／交叉／未列出行程 | 97／101→96 且 ≥95；±200、250、500、5000 m 分離→0；四個垂直交叉位置→0，幾何符合 Z／X；只有 unlisted track 接近→0。`test_rs1_several_listed_trips_are_used_together` 證明 union 與順序一致 |
| AC(1) 反向，SB8-T24 | 原七個 cases 全保留，先核對 P，再比較完整 RouteCoverage 及來回 n、N 加倍；另有去回幾何不同的來回路線比較其反向。P 用 full-scan haversine 判斷鏡像，未借用 NearIndex／counted 的決策 |
| AC(2)，RS-6／TI-E1-RTE-1 | `test_ac2_rs6_rounding` 含六個指定點；幾何 3／301→1、95／101→94；N≤400 的所有 n 及整數門檻對照。n=0→0，否則 max(1,100*n//N) 未變；三種必查 rounding 突變均實際被抓到 |
| AC(3)，RS-5 | `test_ac3_*`：連續 2 不計、3 計、多片段；去程末 2＋回程首 2 為 0／42，不跨 leg；3＋3 計 6 |
| AC(4)，RS-3／RS-7 | `test_ac4_*`：250 m 取 0／100／200、N 是各 leg 合計；線段插值、重複點、南北及斜線、端點規則；exact-multiple control 使用精確平面距離隔離浮點誤差。只讀 E1 geometry source，比較取樣定義，未執行實驗 |
| AC(5)，RS-4 | 49.9／50.1 m 的正負偏移、50 m 包含；軌跡不插值；三維格子與 haversine full scan 比較，涵蓋高緯／經度邊界。接近判斷最後仍用 haversine ≤50 |
| AC(6)，RS-2 | 空 ids、缺軌跡、空軌跡三類 null；duplicate、非有限／超範圍、混合損壞／缺漏及 ERROR_CASES 43 例全部通過；自己的固定理由／代表性訊息保留。caller 讀取失敗轉換尚不完整（§2），C-26-9 的邊界待 DA（§3） |
| AC(7)，DD-RTE-1／DD-RTE-3 | Bare／GeoPoint／TrackPoint 一致、time bomb 不被讀；Watched／Untouchable 證明只查列出鍵。AST 與隔離 import test 通過：無 pace／experiments／HTTP 依賴、open／write／logging。RouteCoverage 僅三個計數欄位、frozen，成功／null 輸出無座標；完整 exception 保證 **FAIL：R1-26-01** |
| AC(8)，RS-8 | docstring 及 `test_ac8_the_module_docstring_states_the_rs8_limits` 保留：只表示幾何接近、不保證同路、不代表全部道路；100 m／50 m／3 點為未以真實資料核對的 MVP 設定，只告知、不分級、不改規則 |
| R-26-1～R-26-3／FA 舊殘餘 A、B | `_call` 本身不再依 exception 型別放行；18×6 正常 matrix 與 counts 24 例支持原先 A、B 的具體機制已移除。沒有新增 exception class。BaseException、數值／id 子類別、module-own reasons／訊息的對照保留。**完整要求仍未成立**，不得將 matrix 通過推廣為所有 invocation context 都安全 |
| R-26-4 | 與 `e772d3f` 比較 `_cumulative`、`_sample_leg`、`_NearIndex`、`_counted`、三個常數、LEG_DIRECTIONS、CoverageError、RouteCoverage 的 AST 全部相同。RS-6 算式不變；沒有在產品流程加入 D／L／P 門檻或改幾何算法 |
| R-26-5(a)～(e)／CL-RTE-2 | P／D／L helpers 符合要求；U-1 四組幾何包含部分接近、1250.5 m 正反、來回＋兩趟，種子 1／7／2026 shuffle、反轉及 ids／mapping 換序均比完整結果。條件外 tests 固定 (23,3,13) vs (0,0,13)、相同稀疏三點 (0,0,13)、150.5 m (0,0,2)、200.5 m (100,3,3)、10°斜交 n≥3 與垂直 0；前兩組經 get_route；明示已知限制，沒有一般反向／同路 100 保證 |
| R-26-5(f)、(g) | 三種幾何突變實際被抓到；cycle 2 test 檔是 cycle 1 檔案的完整未改 prefix，只追加 252 行。cycle 1 六處修改均對應 worklog §10.5 的授權條件核對／加嚴；未刪既有測試，無 skip／xfail |
| R-26-6／R-26-7 | RS-8、U-1 及四個已知限制段落維持，沒有一般性反向相等／同路保證。worklog §10.6、§11.6 更正舊主張，§11 追加所要求的 evidence、測試與引用。Q-DA-26-1 由 CL-RTE-2 處置；不重開 RS-6、S42 或 E1 AP-8。例外保護新主張仍需依 §2 更正 |

RS-6 與 SPEC-001 §5.5／U-15 的一致性：`pct==0 ⇔ n==0`、`pct==100 ⇔ n==N`；對整數 T≥2，`pct≥T ⇔ 100n≥TN`，包括 95。小於 1% 而 n>0 顯示約 1，不使用沒有計入片段的 0 句子。輸出序列化及固定告知句選用留在 G-CON／G-PLN／G-APP，不在本票新增工作。

## 5. 命令、版本、測試與額外驗證

所有 cwd 均為本 worktree；使用 PATH 上的 **python 3.11.2**，已以 `sys.executable` 的 resolved path 核對位於 worktree。既有 `PYTEST_DEBUG_TEMPROOT` 位於本 worktree 的 ignored temporary directory，未覆寫，也未指定另一個 interpreter。

| 本人執行的命令／檢查 | 結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse 817f155`、`git status --short` | 與檔首完整 SHA 相同；審查前及寫 record 前 clean |
| `git log --oneline 817f155..HEAD`、`git show --format=fuller --stat 9edea76`、`git show --format=oneline --stat aa3f43c` | 只有三個 implementation commits 觸及 coverage／新測試／首次 exports，其餘皆 records。9edea76 只改兩個程式檔，message 引 R1-26-01／FA；aa3f43c 只改 worklog，符合分開提交要求 |
| `git diff 817f155..9ee65fda2a72a77eef7345aedbd87834900cd543`、`git diff 476e6b0..9ee65fda2a72a77eef7345aedbd87834900cd543` | stdin Python subprocess 取得完整 diff 並分 section 核對；分別 3853／1482 行、12／7 個 sections。實作與測試全文另從磁碟閱讀；record changes 與各角色歷史對照 |
| `git diff --stat 817f155..9ee65fd`、`git diff --numstat 476e6b0..9ee65fd` | 全體 12 檔、3747 insertions／1 deletion；cycle 2 coverage +142／-76、tests +252／-0，其餘為 records |
| `git diff --stat 817f155..9ee65fd -- src tests` | 只有 exports +5、coverage +407、新測試 +1352，合計 1764 insertions |
| `git diff 817f155..9ee65fd -- src/moto_copilot/routes/__init__.py` | 只加一個 import 與四個 exports；cycle 2 對該檔 `git diff --name-only` 無輸出 |
| 對 contracts／ingest／pace／routing／routes/catalog.py／segmenting.py／experiments／DESIGN.md／README.md／docs/spec／docs/ui／prototype 執行 BASE..HEAD `git diff --name-only` | 全部無輸出，FM-6 範圍未改；既有測試 `--diff-filter=MD ... -- tests` 亦空 |
| `git diff --check 817f155..9ee65fd` | exit 0、無輸出 |
| `git ls-files -z` 的記憶體 filter（只印數量，不輸出候選路徑或開檔） | release gate 禁止追蹤路徑：0（data、環境檔、GPX／FIT／key） |
| `python -m pytest -q` | **exit 0；4189 passed in 212.42s (0:03:32)** |
| `python -m pytest -q -rxX` | **exit 0；4189 passed in 217.07s (0:03:37)**；無 skip／xfail／xpass 摘要 |
| `rg -n 'skip\|xfail\|xpass' tests/` 與 tests 全部 Python AST marker 檢查 | 文字僅兩處「skipped」的一般說明／名稱；skip、skipif、xfail、skipIf、skipUnless attribute／from-import markers **0**，無停用測試 |
| `@' … '@ \| python -B -X utf8 -`：AST／hash／caller 反例／matrix | §2、§3 實際輸出；108 正常 clean、108 外層 context 反例、24 counts 外層 context 反例、8 個 C-26-8 反例；C-26-9 的兩種缺鍵型例外與空 dict 對照 |
| 同形式 stdin：獨立 RS-3～RS-6 參考實作 | 種子 260202，90 組合成長度／點距／偏移 × 單向／反向／來回，**270 次比較、0 不符**。取樣以逐段線性掃描，不使用 coverage 的 bisect／sample／NearIndex／counted；接近用逐軌跡點 haversine 全掃描 |
| SHA-256（LF／git blob） | coverage **`3c0fbd7cbc505ebb97bcf3277d5ec45a98ec2c3a7e77dc1e41106bb5c2d3eac8`**；test **`485ab85d279b04e4cb1f00af5aad67dac6153718a7325d00121b78ba7f7b508b`**。coverage 與 worklog 相同；兩檔正規化為 LF 後均與 HEAD blob 完全相同 |
| 最終原始 bytes／status 核對 | 本 Windows worktree 兩檔分別有 407／1352 個 CRLF；raw SHA-256 分別為 `998edf97cd19f02232e0d6340810c4bd1b34fd2c289820dcbc79dc153ca9ef20`／`0cfc927d5d9802cd65b73f61d8c5ff9558e688baabeddfcfe9bd9173b671d2f9`。首次 raw bytes 對 LF blob 的 assertion 因換行不同失敗，改核對正規化內容後完全一致；不是 source mutation。HEAD 未變、tracked／staged diff 均空，status 只有本 audit record |

完整 suite 包含既有 B1、R1、E1、`tests/test_routes_pace_eta.py`。依使用者指定執行這些合成測試；沒有另外啟動 experiments 腳本、實驗 run 或真實 GPX 流程，不把 suite 中既有 E1 合成測試稱為 E1 Lite 執行結果。

執行紀錄的界限：最初另啟動過一次 `python -m pytest -q`，未保留工具的 session identity，未採用其不完整輸出作 gate；上表為重新執行並取得完整結尾與 exit 0 的兩次結果。最初讀檔的 PowerShell 預設解碼不正確，已用 UTF-8 重讀。首次 matrix harness 在 ssl 尚未載入前替換 socket 類別，導致 import TypeError；先載入 ssl 後重跑取得上表結果，沒有將 harness 失敗算成產品失敗。未發生網路請求。

### 11 種必要突變的獨立重跑

以 stdin parent 啟動獨立 `sys.executable -B -X utf8 -c` 子行程；讀受審 source，僅在記憶體建立替代 module，同步 package exports，呼叫 `pytest.main(['-q','-p','no:cacheprovider','tests/test_routes_coverage.py','-k',selection,'--tb=no'])`。沒有改寫檔案。下表的 exit 是 pytest 結果，parent／child harness 本身正常結束。

| 突變 | selection／結果（pytest exit 1） |
| --- | --- |
| 恢復依型別原樣放行 CoverageError | `cycle2_any_exception`：90 failed、18 passed、193 deselected |
| 保留 caller 的 reason | 同上：82 failed、26 passed、193 deselected |
| counts 型別檢查移出 guard | `cycle2_share_pct_turns`：24 failed、277 deselected |
| 拿掉轉換 | `cl_rte_1_a_caller_object or cycle2_any_exception`：118 failed、183 deselected |
| `raise CoverageError ... from caught` | `cl_rte_1_a_caller_object`：10 failed、291 deselected |
| 對軌跡插值，每步 20 等分 | `the_track_points_are_not_interpolated`：1 failed、300 deselected |
| 從 leg 終點取樣 | `ac4_a_250_m or outside_cl_rte_2_condition_p`：2 failed、299 deselected |
| 取樣置中，移動半個餘數 | 同上：2 failed、299 deselected |
| RS-6 改 round | `ac2_rs6_rounding or ac2_rs6_a_geometric`：6 failed、17 passed、278 deselected |
| RS-6 改 ceil | 同上：9 failed、14 passed、278 deselected |
| RS-6 拿掉至少 1 | 同上：6 failed、17 passed、278 deselected |

所有 source 始終未變；parent 最後比對 source 相同。這些突變證明既有測試能抓到列舉退化，**沒有證明它們涵蓋 §2 的所有例外情境**；未宣稱逐一重跑 Executor 歷史全部 86 種突變。

閱讀材料：CLAUDE.md、Bindings m3、`.claude/agents/gov-primary-reviewer.md`；治理 §2.3／§2.4／§3.8／§4.1～§4.7、impl-default §6／§7、orch-default §5～§7；OC-1 AB-3／10／13、SPEC-RTE 上列範圍、兩份 issue26 DA decisions、FA ruling、cycle 1 R1／R2／Alternate records、run 事件 78～86、worklog 原始 evidence 與 §10／§11；SPEC-001 §5.5／S42、DESIGN 的 coverage 文字、U-15；coverage／exports／新測試全文、routing/source.py 的共用資料介面、既有合成 routing helpers、experiments/e1_lite/geometry.py 的取樣／接近 source（僅閱讀）。搜尋均限明確路徑。

## 6. E-1～E-7 與 H-2／H-3

| 要求 | 判斷 |
| --- | --- |
| E-1 | worklog §11.7 保留完整 4189 passed 輸出；本人兩次全套亦全通過，無 skip／xfail。**測試 gate 通過，不等於契約整體通過** |
| E-2 | §6、§10.2／10.6、§11.4／11.8 有各 AC、clarifications、FA 與新 regression 的對照；本 record §4 另逐條重核。新的 §2 反例使安全轉換的完整符合性不能沿用 PASS |
| E-3 | at／xs／ys、網格及錯誤 placeholder、fake ids、合成時間、FakeEngine／GPX bytes 均能由測試 source 追溯。本 record 只使用公式與 `AUDIT_SYNTHETIC_*` 字串，沒有真實軌跡、住家位置、真實行程對照或加油站資料 |
| E-4 | coverage 無網路／檔案依賴；新測試 autouse 拒絕 socket／create_connection／getaddrinfo，get_route 只用合成 bytes／Snapshot Mode／拒絕 transport；本次 probes 同樣封鎖網路 |
| E-5 | 禁止路徑及既有測試未變、回歸通過；首次 exports 只增加，cycle 2 exports 未改。worklog 保存初始 BASE stat 與各 correction delta，最新 §11.8 是 correction stat，尚未附合併的 Ticket BASE..最終 subject stat；本次已自行取得該 evidence（§5），要求隨修正補入 worklog，不另建立 blocking finding |
| E-6 | H-2／H-3 self-verification 存在；必要 11 種突變本人重跑皆被抓到，幾何／常數 AST 未改。H-2 exception 隔離仍不滿足（R1-26-01） |
| E-7 | 門檻未說成已驗證；沒有一般反向相等／同路 100、P90／百分位數、比導航準、官方國道驗證等宣稱；數字只作合成 evidence。例外保護的全稱保證與行為不符，隨 R1-26-01 更正 |

**H-2 最低核對：** index 禁止路徑 0；diff、fixtures、records 中本票的位置／時間來源可追溯為合成；新模組沒有向第三方、檔案或 log 輸出的路徑，成功結果只有三個計數。例外 chain 可帶值，因此該部分 **FAIL**。隱私裁切與錨點代換屬 G-ING，未改相關程式；既有合成測試回歸通過，不據此宣稱真實裁切品質已驗證。沒有實際外洩 finding。

**H-3 最低核對：** 本 record 的數字都有實際命令結果；未做者列 NV。只查 trip_ids 列出鍵，沒有新增開啟 holdout 檔案的路徑；未列出軌跡的 Untouchable 對照通過。沒有把技術檢查／合成測試寫成正式 E1 Lite／E2，沒有把條件式案例擴為一般幾何保證；真實點距、50 m／100 m／3 點的效果與效能未驗證。§11 對例外保護的全稱主張超過已取得 evidence，見 finding。

## 7. Concerns、NOT VERIFIED 與後續 authority

| 項目 | 本次處置／owner |
| --- | --- |
| C-26-1～C-26-3 | 完整 audit 未發現需變更原處置的證據：損壞先於 null、有效 route layout／container 檢查、null 的 n=None／N 保留，均與介面及 RS 相容。序列化留給 DA／G-CON 的既有 TI-RTE-CON-1 |
| C-26-4、C-26-6 | 原 caller 隱私問題尚未完整解決；route 保護在 FA 已授權範圍內。owner Executor，依 R1-26-01 修正 |
| C-26-5 | 真實規模效能未驗證，沒有契約效能門檻，不另創 finding；NV-2，authority acceptor |
| C-26-7 | 讀取完成後處理內建 float／int 的演算法錯誤不擴為本次輸入轉換要求；不能豁免尚在讀取階段的 chain／reason 後置條件 |
| C-26-8 | 不接受作為既有契約的默示 exclusion；納入 R1-26-01 §2.2，owner Executor |
| C-26-9 | Q-DA-26-3，required authority DA；在裁決前不標符合，也不把 ambiguity 當 implementation blocking finding |

| NV | 項目／原因 | Required authority／處置 |
| --- | --- | --- |
| NV-1 | 本次 fresh dispatch、完整 runtime model／effort／sandbox／turn 集合、存取 rollout、record 原樣回收 hash 尚未由 dispatcher 補記。本 subject 只到事件 86，不讀 worktree 外資料自證 | **dispatcher／Orchestrator**：依 O-6 在本次 #26 cycle 2 R1 dispatch 事件補齊、核對；不符時不能採作有效 formal audit |
| NV-2 | 真實路線／裁切軌跡的 coverage、點距及紀錄缺口、50 m／100 m／3 點品質、真實規模效能與真實裁切品質（NV-RTE-2）；無私人資料路徑授權，沒有嘗試取得 | **acceptor**（RB-7；任何真實網路操作另需其指示）；不擋本票的合成驗收範圍 |
| NV-3 | Executor 歷史全部 86 種突變的原始 transcript／scratchpad 不在 worktree；本次只對 11 種必要突變取得自己的證據 | **dispatcher** 如需核對歷史證據；不要求 Reviewer 存取外部路徑 |
| NV-4 | GitHub 即時 body／metadata 與原始 body bytes；依禁令未連網。採用 pack 原文；run §4（`:70`）所記 hash 與 pack 的 `93a515281a02399108bd99efda04d21830138ba00ba018d6fbd184a65d7dd1fc` 一致，不宣稱重新核對 GitHub bytes | **dispatcher**（保存的原始 Issue evidence）；本次不需網路查詢 |
| NV-5 | 其他 Python 版本、尚未實作的 G-ING／RTE-4 呼叫端及 Spec-level 整合；只在本 worktree Python 3.11.2 驗證本票 | 各下游 owner／之後的 SPEC-RTE SIA；不把本 record 當 SIA 或整個 OC-1 acceptance |

**後續：** Orchestrator 將 Q-DA-26-3 直接 route DA；R1-26-01 交 Executor 在原封閉清單內 targeted correction，之後依治理 §4.4 派 cycle 2 R2。涉及契約變更時依 DA／FA 的既定分支，不由 Reviewer 放寬。若同 root cause 在該 R2 後仍未解，遵守 FA §3.5 的 progress limit；不增 R3／R4，不授權 cycle 3。#26 尚未 closure；本 record 不代表 phase acceptance、整體 AB PASS、發布或公開操作授權。

沒有讀取、列出或搜尋私人資料、憑證或 worktree 外路徑；沒有網路／GitHub 呼叫；沒有另行執行 experiments 腳本或真實實驗。沒有修改、stage 或 commit 任何受審檔案／其他 records；只有本 audit record 與使用者允許的 ignored pytest caches。

Verdict: BLOCKING
