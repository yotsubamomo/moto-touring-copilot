# Final Adjudication ruling — Issue #26（SPEC-RTE RTE-3 `src/moto_copilot/routes/coverage.py`）cycle 1

| 欄位 | 內容 |
| --- | --- |
| Ruling ID | `ruling-20261119-issue26-c1` |
| 日期 | 2026-11-19（Asia/Taipei） |
| 角色 | `final_adjudicator`（`gov-final-adjudicator`），治理 §4.5 |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`（run record §6 事件 78～84；事件 84：Alternate `VERDICT: UNRESOLVED (R1-26-01)`）。Branch `oc1-run3-e1-rte`，主 checkout HEAD `db952f21fa982e3877a8d182e88f4fea5f1fdc6f` |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`；AB-3、AB-10、AB-13 的部分）→ SPEC-RTE v1（`derivation-spec-rte.md` §4.1 DD-RTE-1／DD-RTE-3、§4.7 RS-1～RS-8、§6.0、§6.3、§13 CL-RTE-1／CL-RTE-2）＋ `decision-20261119-issue26-qda.md`（CL-RTE-1、R-26-1～R-26-3）＋ `decision-20261119-issue26-qda-escalated.md`（CL-RTE-2、R-26-4～R-26-7）→ GitHub Issue #26 |
| 高風險類別 | RTE-3 標示 **H-2、H-3**（`derivation-spec-rte.md` §6.3；`decision-20261117-high-risk-categories.md` §3.2、§3.3、§5）。R1-26-01 屬 H-2 |
| 受審 subject（cycle 1） | `476e6b0ec0f68a152c834d21b30f08bea7e1a75a`（BASE `817f155c0e0fa7ae29eef492c82709ac6d1b8011`）。實作 `516a0f4`、correction `e772d3fb955f5e2948b641f592e6d62c2c560bfe`；R1 subject `c84102156de7c412b6d2159b449478ac8e8042ed`。`git diff --stat 476e6b0 db952f2` 只有 R2 record、Alternate record、run record（record-only，Bindings §7）；`git diff --name-only e772d3f db952f2 -- src tests experiments` 無輸出；`coverage.py` 的 SHA-256 `7e19f5aa7e0cc2545437b2d5be362fee76b0f1588cd36486869de80dfd058d37` 與 `git show e772d3f:src/moto_copilot/routes/coverage.py` 相同 |
| 讀過的 records | R1 `audit/issue-26-c1-r1.md`（SHA-256 `fe2e6f48…7292`）、R2 `audit/issue-26-c1-r2.md`（`9d2d7d32…7c6a`）、Alternate `audit/issue-26-c1-alt.md`（`6474971a…a238`）、`decision-20261119-issue26-qda.md`（`6e58e681…7af0`）、`decision-20261119-issue26-qda-escalated.md`（`061357a6…6f4c`）：本 FA 重算，與 run record 事件 79～84 所記相同。另讀 worklog `worklog/issue-26.md` 第 10 節；run record §6 事件 72～84；前例 `ruling-20261119-issue22-c1.md`、`ruling-20261119-issue18-c1.md`。三份 audit record 與 worklog 的結論都當成待驗證主張；本 ruling 採用的事實都另行重讀原始檔或重現 |
| 依據的條文 | 治理 §1.2（boundary 段與 tracked items 段）、§1.4、§1.5、§2.4、§2.5、§4.2、§4.3、§4.4、§4.5、§4.6；orch-default v2.2 §5、§6（新 cycle）、§7（P3～P8）；Bindings m3 §2.5 SA-1、§2.6 RB-1／RB-7、§3.1、§3.2（E-FA、E-DA、E-EX）、§3.3、§3.6、§3.7、§5、§6（並行度 1）、§7；高風險 decision §3.2、§3.3、§5 |

## Assurance

### (a) Context independence（治理 §2.3）

| Property | 滿足方式 |
| --- | --- |
| Independent context | Fresh 的 `gov-final-adjudicator` subagent，沒有繼承 Executor、Primary Reviewer（Codex）、Alternate Reviewer、Design Authority 或 Orchestrator 的對話。派工內容只有路徑、識別與爭議的指名；其中對各 record 的摘述都由本 FA 回到原始 record、原始碼與 git 歷史核對 |
| Verifiable binding | 有效 mapping 為 Opus 5.5／`xhigh`（F-FA；Bindings §3.1）。本 FA 無法自證全部 assistant 訊息的實際 (model, effort)；依 Bindings §3.6 由派工者在採用本 ruling 前核對 transcript，記入 run record §6 本次 FA 派工事件 |
| Autonomous access | 自行讀取契約、原始碼與測試（主 checkout，程式與 `e772d3f` 相同）、git 歷史；以主 checkout 的 `.venv` 執行完整 pytest 與一個只用 `src/` 的記憶體內探測（第 2.3 節）。沒有讀取、列出或搜尋 `data/`，沒有執行或匯入 `experiments/` 下的任何模組，沒有讀 `.env`，沒有使用 `git status --ignored`，沒有網路請求，沒有從 repo root 搜尋 |
| Self-written record | 本 ruling 由本 FA 以 Write 工具寫入，是本 FA 唯一新建的檔案；沒有修改實作、測試、契約、gates 或其他紀錄。依派工指示，寫成後只 stage 本檔並在 topic branch 作本機 commit（Bindings §2.5 SA-1）；沒有 push |

### (b) 實際 model

| 角色 | Model（證據） |
| --- | --- |
| Executor | `claude-opus-5-5`／`high`（run record 事件 78、82，agentId `a7e73a6bdba7423be`；派工者核對 83 則、177 則，集合各只有一個元素） |
| Primary Reviewer（R1、R2） | Codex `gpt-6.1-sol`／`high`／`workspace-write`（事件 79、83 的 rollout `turn_context` 核對） |
| Alternate Reviewer | `claude-fable-5-2`／`high`（事件 84，agentId `a6c43c096d2a144ae`） |
| Final Adjudicator | 有效 mapping `claude-opus-5-5`／`xhigh`；實際觀測由派工者記入 run record |

Bindings §5 沒有宣告 diversity 關係；本 ruling 不主張 model diversity。FA 與 Executor 的有效 mapping 是同一個 model。

### Capability escalation

E-FA：Bindings §3.2 採用 (M2)、(D1)。**(M2) 不成立**：本次是 #26 的 cycle 1；`docs/governance/records/decisions/` 沒有 #26 的先前 FA record。**(D1)**：本 FA 沒有需要升級的具體爭議面向——殘餘 (A) 的事實、機制、severity、blocking、分類與 owner，R2 與 Alternate 沒有分歧，兩者以不同的入口獨立重現，本 FA 也以合成值重現（第 2.3 節）；所依據的條文寫明「任何 `Exception`」「一律」（第 2.1 節）。兩位 Reviewer 唯一的分歧是殘餘 (B) 的分類，它取決於 CL-RTE-1 是否及於 `share_pct` 的計數引數——那是契約語義，屬 Design Authority，不是 FA 能以較高能力裁決的事（治理 §2.5「能力不代替 routing」）；而且本 ruling 的處置不需要先回答它（第 3.2 節）。不提出 trigger，作出 ruling。

---

## 1. 爭議

Alternate Review 之後仍未解的是 **R1-26-01**（Alternate record 最後一行：`VERDICT: UNRESOLVED (R1-26-01)`）。各 record 的立場：

| 項目 | R1 | R2 | Alternate |
| --- | --- | --- | --- |
| R1-26-01（原始：軌跡點 `lat` property 拋出的含座標例外原樣傳出 API，違反 DD-RTE-3） | High／blocking，H-2；owner #26 Executor；required fix：讀取／檢查輸入時的失敗轉為固定、安全的錯誤，「向外呈現的 exception／chaining 不得帶出原始值或路徑」 | 一般例外的轉換已正確；**NOT RESOLVED**，High／blocking，沿用同一 finding ID | **未解決**（原因是殘餘 (A)） |
| 殘餘 (A)：`_guarded`（`coverage.py:124`～`:143`）以例外的**型別**判斷來源，原樣放行呼叫者自己拋出的 `CoverageError`（含 chain、子類別、本模組已定義的 reason） | — | 成立；十個入口可重現；required fix：caller 協定處的所有 `Exception` 都安全轉換，「不能只憑 exception type 或合法 reason 就原樣放行」 | **成立、High、blocking、implementation defect**；owner Executor；CL-RTE-1 第 2 項「任何 `Exception`」已涵蓋，不需要 DA、不需要 acceptor；11 個入口重現；「依契約影響明確分類為 blocking，High 或 Medium 的標示不改變這個判定」 |
| 殘餘 (B)：公開 helper `share_pct` 在複製成內建整數之前的 `isinstance(value, bool)` 會讀取呼叫者物件的 `__class__`，其例外原樣傳出 | — | 併入 R1-26-01 的 High／blocking；required fix「涵蓋公開數值 helper 在轉換前的型別檢查」 | 事實成立；**改判 Low／non-blocking**（CL-RTE-1 第 4 項與 R-26-1 列舉的對象不含計數引數；產品流程唯一的呼叫處傳入內建整數）；owner Executor；**建議與 (A) 同一次修正**；若有角色主張 CL-RTE-1 要求保護計數引數，required authority = DA |
| CL-RTE-2／R-26-4～R-26-7（Q-DA-26-1 的處置） | Q-DA-26-1 交 DA | **符合** | **已滿足**（參考實作 360 次比較 0 不符） |
| C-26-6、C-26-7（Executor 的新 concerns） | — | C-26-6 在修正範圍內，不新增 finding；C-26-7 不得用來豁免讀取階段 | 未另作判斷 |

要裁決的是：R1-26-01 殘餘的合法 disposition（dismiss、defer、rework／新 cycle、交 DA）；若授權新 cycle，其起點、允許修改的封閉檔案清單、前置條件、Orchestrator 可機械套用的分支與 progress limit；以及殘餘 (B) 的處置。

## 2. 依據的證據（本 FA 自行取得）

### 2.1 契約條款

- **DD-RTE-3**（`derivation-spec-rte.md` §4.1）：`routes` 的新程式「例外訊息不含任何座標值、軌跡點或檔案路徑；可以含 `route_id`……與固定的原因」。
- **CL-RTE-1**（`derivation-spec-rte.md` §13；`decision-20261119-issue26-qda.md` §2.2）：(1) 維持 RS-1 的泛用點介面，不限制型別，「DD-RTE-3 的保證不降低」。(2) DD-RTE-3 涵蓋「讀取或檢查呼叫者提供的物件時，由該物件的協定拋出的**任何** `Exception`（屬性讀取、`Mapping` 的查鍵與 `in`、序列的迭代與長度、數值的轉換與比較、鍵的雜湊與相等）：**一律**轉為該模組的專用錯誤（固定原因，不含值），向外的錯誤 `__cause__` 與 `__context__` 都是 `None`」；decision record 另寫「原例外的訊息、型別名稱以外的內容與 traceback 鏈都不帶出」。不攔截不屬於 `Exception` 的 `BaseException`。(3) 列出的行程的讀取失敗是錯誤，不是 `null`。(4) 適用「SPEC-RTE 全部新程式中由呼叫者直接提供、而不是由 `get_route` 產生的物件：RTE-3 的 `trip_ids`、`tracks` 與軌跡點；……」。
- **R-26-1**（同 record §2.3）：「`trip_ids`、`tracks`、列出行程的軌跡序列與軌跡點的每一個讀取與檢查路徑，呼叫者物件拋出的 `Exception` 都轉為 `CoverageError`（固定原因，不含值），向外的錯誤 `__cause__ is None` 而且 `__context__ is None`」；「模組說明中『所有失敗都是 `CoverageError`、訊息只有固定原因』的保證維持並成立（不刪除這一句）」。
- **R-26-2**：每一例斷言 `CoverageError`、`str`／`repr`／`traceback.format_exception` 全文不含合成座標字串、兩個 chain 欄位為 `None`；突變表至少含「把轉換拿掉」「改成 `raise … from exc`」。
- **R-26-4**（`decision-20261119-issue26-qda-escalated.md` §4）：取樣、接近、片段、合計與取整都不修改；「本 record 允許對 `coverage.py` 作的修改只有 R-26-6 的模組說明；程式行為的修改只有 R-26-1（CL-RTE-1）」。
- **可修改的檔案**（兩份 DA record 相同）：`src/moto_copilot/routes/coverage.py`、`tests/test_routes_coverage.py`、`docs/governance/records/worklog/issue-26.md`；其他檔案依 SPEC-RTE §6.0 不得修改（§6.0：「必須修改其他檔案時，停止並 route 至 Design Authority」）。

### 2.2 程式與紀錄（subject `476e6b0`；程式與 `e772d3f` 相同）

- `coverage.py:124`～`:137` `_guarded`：同一個 `try` 內執行 `read(*args)`；`:134`～`:135` `except CoverageError as error: return None, error` 把捕捉到的物件原樣交回；`:142`～`:143` `_read` 再 `raise error`。函式說明 `:125` 明寫「A CoverageError it raises is passed on as it is」。同一個 `try` 內既執行呼叫者物件的協定（`getattr(point, "lat")`、`list(points)`、`trip_id in tracks`、`tracks[trip_id]`、`isinstance(...)`），也執行本模組自己的驗證（`_coordinate`、`_position`、`_points`、`_trip_ids`、`_route_legs` 中的 `raise CoverageError`）。
- `coverage.py:111`～`:114` `share_pct`：`isinstance(value, int)`／`isinstance(value, bool)` 在 `:114` 的 `int.__int__` 複製之前執行，不在任何保護之內。模組內唯一的呼叫處是 `:341`（傳入 `sum`、`len` 算出的內建整數；本 FA 以 AST 核對）。`share_pct` 由 `routes/__init__.py` 公開匯出（`tests/test_routes_coverage.py:29` 匯入）。
- 模組說明 `:46`～`:55`：「Every failure raises `CoverageError` before anything is returned」；呼叫者物件的例外「is replaced by a `CoverageError` with a fixed reason (CL-RTE-1); the original exception is not chained」；「error messages carry only a fixed reason」。
- `tests/test_routes_coverage.py`：`grep "CoverageError("` 零命中——沒有任何測試讓呼叫者拋出 `CoverageError`。`CALLER_FAILURES`（`:1028`～`:1041`）的十例只用其他例外型別。`test_cl_rte_1_number_and_id_subclasses_are_read_by_value_without_running_their_methods`（`:1084`～`:1092`）含 `share_pct(StrangeInt(3), StrangeInt(1000)) == 1`。
- Worklog §10.2：R1-26-01 列寫「函式內拋出的 `CoverageError` 原樣傳出；其他任何 `Exception` 改為 `CoverageError(固定原因, 固定說明)`」（放行分支是公開寫明的實作假設，不是隱藏）；同列與 R-26-1 列把 R1-26-01 記為「已修正」，並寫「`share_pct` 的計數同樣以 `int.__int__` 取得內建整數」；§10.7 把 C-26-4 記為「已依 CL-RTE-1 處置」。

### 2.3 本 FA 的獨立重現（合成值，記憶體內）

主 checkout（HEAD `db952f2`），`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/Scripts/python.exe -B -X utf8 -`（stdin）；`socket.socket`／`socket.create_connection` 換成拒絕函式；只匯入 `src/moto_copilot` 的 `ingest.geometry`、`routing`、`routes`（輸出確認模組路徑在本 repo 的 `src/`）；沒有匯入測試檔或 `experiments/` 的任何模組；沒有寫出任何檔案。路線是直接建立的單向 `AdoptedRoute`，點是 0°N 0°E 起向東每 10 m 一點、共 1250 m 的合成位置；合成字串為 `SYNTHETIC_0.0123456`。每例檢查：型別、是否恰為 `CoverageError`、`reason`、`str`＋`repr`＋`traceback.format_exception` 全文與 `vars(exc)` 是否含合成字串、`__cause__`／`__context__` 是否為 `None`。

| 列 | 探測 | 結果 |
| --- | --- | --- |
| 對照 | `lat` property 拋出 `ValueError(合成字串)` | `CoverageError`，reason `invalid_track`，不含合成字串，兩個 chain 欄位為 `None`——一般例外的轉換正確 |
| A1 | `lat` property 拋出 `CoverageError("caller_reason", 合成字串)` | 同一物件傳出；reason `caller_reason`；**全文含合成字串** |
| A2 | `lat` property 以 `raise CoverageError(INVALID_POINT, "fixed") from exc`（`exc` 的訊息含合成字串） | reason `invalid_point`；`__cause__`、`__context__` **都不是 `None`**；traceback 全文**含合成字串** |
| A2b | 同上但沒有 `from`（只有隱含的 `__context__`） | `__context__` **不是 `None`**；traceback **含合成字串** |
| A3 | `lat` property 拋出 `CoverageError` 的子類別，實例屬性存放合成字串 | 型別是該子類別（**不是恰為 `CoverageError`**）；**屬性含合成字串** |
| A4 | 以本模組的 reason `invalid_track`、detail 含合成字串，分別從 `lat`、`trip_ids` 的迭代、`tracks` 的 `in` 拋出 | 三例都**含合成字串**；reason 都是呼叫者給的 `invalid_track`（`trip_ids`、`tracks` 的階段也是），不是該階段的固定原因 |
| B1 | `share_pct(Count(3), 1000)`，`Count` 是 `int` 子類別，`__class__` property 拋出 `ValueError(合成字串)` | **`ValueError` 原樣傳出**（不是 `CoverageError`），全文含合成字串 |
| B2 | 同上，但物件不是 `int` 子類別 | 同 B1 |
| 對照 | `share_pct(3, 1000)`；正常的 `compute_ridden_share` | 回傳 `1`；`RouteCoverage(ridden_share_pct=100, n_counted=13, n_samples=13)` |
| — | 以 AST 找 `coverage.py` 內 `share_pct(...)` 的呼叫 | 只有第 341 行 |

結論：R2 與 Alternate 所述的兩個機制都成立。(A) 的觸發不需要罕見的物件：A2 是一般的 Python 寫法（提供軌跡的 adapter 用被呼叫模組的錯誤型別回報自己的解析錯誤），它自己的 detail 是固定文字，值只經由 chain 帶出——正是 CL-RTE-1 第 2 項明文要求切斷的 chain。(B) 只在 `share_pct` 被直接呼叫、而且計數物件執行呼叫者的 `__class__` 時出現；產品流程的呼叫處只傳內建整數。全部觸發都是合成值。

### 2.4 Regression 基準（觀測，不是 gate 判定）

主 checkout（HEAD `db952f2`；程式與受審 subject 相同）：`PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -rxXs` → `4053 passed in 192.95s (0:03:12)`，exit 0，沒有 skipped／xfailed／xpassed 摘要；之後 `git status --short` 為空。與 R2、Alternate 的觀測相同。既有測試全數通過不涵蓋第 2.3 節的路徑。E-1 是否成立由 Reviewer 判定，本 ruling 不作判定。

## 3. 裁決

### 3.1 R1-26-01 殘餘 (A)：不 dismiss、不 defer、不交 DA 作為 design issue；要求 targeted rework，授權新的 bounded cycle（cycle 2，自 R1 起）

**不 dismiss。** Dismiss 需要推翻 finding 主張的證據。事實由 R2、Alternate 以不同入口獨立重現，本 FA 也重現（第 2.3 節 A1～A4）；所依據的條文寫明「任何 `Exception`」「一律」與向外錯誤的三個後置條件（第 2.1 節），條文沒有為「呼叫者拋出、型別恰為本模組例外」的情形留排除。沒有推翻的證據。

**不 defer。** 治理 §4.5 的四個條件須同時成立：

| # | 條件 | 本 finding |
| --- | --- | --- |
| 1 | 不主張違反 accepted contract 條款 | **不成立。** R1-26-01 主張違反 DD-RTE-3、CL-RTE-1 第 2 項與 R-26-1（derived contract 的 invariant 與其對 #26 的要求）。主張契約違反的 finding 只能 dismiss、要求 rework，或作為 contract change 交 DA 與 acceptor |
| 2～4 | 殘餘風險在 operating scope 內；owner 與 tracked item；理由且不標 PASS | 條件 1 已不成立，未評估 |

另外，R1-26-01 屬 H-2；依治理 §4.5 與高風險 decision §5，deferral 須另有 Design Authority 確認，FA 不得單獨 defer。

**高風險 decision §5「已實際外洩」的處理不適用。** 三份 record 都明寫只有合成證據、不主張真實私有資料已外洩；R1-26-01 的主張是「可以帶出」的錯誤處理路徑，不是「已進入 git 歷史、已寫入已提交的紀錄、或已送往第三方」。本 FA 沒有發現這種跡象：全部觸發是捏造的合成字串；`coverage.py` 沒有檔案、網路或 log 的路徑；受審程式沒有以真實資料執行（NV-RTE-2）。各 record 中出現的 `0.0123456`／`SYNTHETIC_0.0123456` 是捏造的合成值，不是私有資料或由它導出的位置。所以受影響路徑不因該規則停止，也不 route 至 acceptor。

**不交 DA 作為 design／requirement issue。** 治理 §4.5 要求真正的 design issue 交 DA。這裡的契約已寫定：
- CL-RTE-1 第 2 項以「由呼叫者物件的協定拋出」界定適用對象，不以型別界定；要把 `CoverageError` 排除在外才需要新的條文，而那會降低 DD-RTE-3 的保證——DA 在同一份 record §2.2 第 1 點已寫明「DD-RTE-3 的保證不降低」。
- 修正可以在既有介面、算法與三個可修改的檔案內完成：放行分支存在的原因是本模組自己的驗證與呼叫者的協定被包在同一個 `try` 裡；兩者分開後就不需要以型別放行。做法屬契約內 HOW（治理 §2.4：Executor），本 ruling 不指定。
- Alternate 明確判定不需要 DA、不需要 acceptor；R2 的 required fix 沒有 DA 分支。本 ruling 與兩者對分類與 owner 的結論一致，不覆寫任何一方。

**要求 targeted rework，並授權 cycle 2。** 理由：
1. Finding 成立、主張契約違反、修正在契約內，closure 條件可以由既有條文定義（第 3.3 節）——這正是 rework 可解的 implementation defect。
2. Cycle 1 已用完 R1、R2 與唯一一次 Alternate Review（治理 §4.4），不得增加 R3；修正後的 subject 只能在新的 bounded cycle 中取得 closure（治理 §4.5、orch-default §6「新 cycle」）。
3. 這個 root cause（呼叫者程式的例外未經 CL-RTE-1 的轉換而離開模組）尚未經過任何新 cycle，治理 §4.5 的進展限制還沒有觸及（第 3.5 節）。

**Severity。** R2 評 High／blocking，Alternate 維持 High／blocking。本 ruling 不裁決、不覆寫 severity 或 blocking。

**本 ruling 的效果。** R1-26-01 的合法 disposition 是「cycle 2 的 targeted rework」（第 3.3 節）；它在 cycle 2 的 Reviewer closure（或 cycle 2 的 FA 處置）之前仍是未關閉的 blocking finding。orch-default §7 P3 的失敗或未驗證的 gate 不因本 ruling 而視為滿足；#26 在 cycle 2 closure 之前不得結案；依賴 RTE-3 的 RTE-4（#27）維持等待。

### 3.2 殘餘 (B)：納入 cycle 2 的 rework；本 FA 不就 (B) 單獨是否 blocking 作裁決

**事實。** 成立（R2；Alternate 第 3.2 節；本 FA 第 2.3 節 B1、B2）。

**分類的爭議。** R2 把 (B) 併入 R1-26-01 的 High／blocking；Alternate 依治理 §4.4（「分類有誤」）獨立改判 Low／non-blocking。本 FA 不覆寫任何一方，也不就 (B) 單獨是否 blocking 作裁決，理由：
1. **不影響 cycle 1 的結果。** 兩位 Reviewer 都認定 R1-26-01 因 (A) 而未解；(B) 不是這個結論的必要條件（Alternate 第 3.3 節）。R1-26-01 的 disposition（第 3.1 節）不論 (B) 如何分類都相同。
2. **它的實質是契約語義。** (B) 是否 blocking，取決於 CL-RTE-1 第 2 項的概括文字（「讀取或檢查呼叫者提供的物件時」「數值的轉換與比較」）與第 4 項的列舉、以及 R-26-1「所有失敗都是 `CoverageError`」這一句的保證，是否及於公開 helper `share_pct` 的兩個計數引數。這是 DA 的權限（治理 §2.4；§4.3 末段：爭議實質涉及設計語義時先交 DA）。本 FA 不替 CL-RTE-1 選讀法。
3. **處置使它不必先回答。** 依下文，cycle 2 的 rework 消除 (B) 的機制；只有在無法如此消除時才需要 DA（分支 (b)）。

**處置：(B) 在 cycle 2 的 rework 中處理，歸在 R1-26-01 的 finding ID 下。** 依據：
1. **兩位 Reviewer 對 remedy 一致。** R2 的 required fix 明列「涵蓋公開數值 helper 在轉換前的型別檢查」；Alternate 對 (B) 的 disposition 是 owner Executor、「建議在同一次修正內一併處理」。沒有任何 record 主張不應修正。
2. **同一類機制、同一個模組與函式。** (B) 與 (A) 都是呼叫者程式的例外未經轉換而離開 `coverage.py`；`share_pct` 是 `e772d3f` 為同一目的已經修改過的函式（加入 `int.__int__` 的複製）。不是治理 §4.4 所禁止的「無關 scope expansion」。
3. **陳述必須與行為相符。** Executor 自己在 worklog §10.2 與測試 `test_cl_rte_1_number_and_id_subclasses_are_read_by_value_without_running_their_methods` 把 `share_pct` 的計數表述為「以值讀取、不執行呼叫者的方法」。依高風險 decision §5 的 H-3 最低核對（每項陳述對應實際 evidence）與 R-26-7、E-7，修正後的 subject 必須讓這個表述成立，或更正它；本 ruling 選擇前者作為 rework 的內容，因為它對任何讀法都允許（下一點）。
4. **在任何讀法下都允許，不是新的要求。** 把 `share_pct` 型別檢查中由呼叫者程式拋出的 `Exception` 轉成固定原因的 `CoverageError`，是 CL-RTE-1 那一類的轉換（R-26-4 只允許這一類的程式行為修改）；它不改 RS-6 的算式、AC(2) 的取整結果、計數不合格時的 `invalid_counts` 條件、內建整數與 `int` 子類別的接受、函式的簽名或公開匯出。因此它是契約內的 rework，不是治理 §1.2 所說「在 acceptor 接受前只是 tracked item」的新工作；不需要 acceptor。

**本處置沒有做的事。** 沒有判定 CL-RTE-1 要求保護 `share_pct` 的計數引數；沒有新增 requirement、AC 或 invariant；cycle 2 的 Reviewer 依契約（不是依本 ruling）判定 subject。若 Executor 無法在上述限制內處理 (B)，依第 3.4 節分支 (b)，把「CL-RTE-1 是否及於 `share_pct` 的計數引數、需要時如何處理」作為 **Q-DA-26-2** 交 DA，不由 Executor 自行縮減或擴大契約。若 cycle 2 的 subject 仍有 (B) 的機制，而它的 blocking status 再起爭議，依治理 §4.3 先交 DA。

### 3.3 Cycle 2 的授權

**生效條件。** 本授權在第 3.4 節分支 (a) 成立時生效；其他分支依該節處理。

**相對 cycle 1 受審 subject（`476e6b0`；程式與測試 subject `e772d3f`）的實質改變：**
1. `src/moto_copilot/routes/coverage.py`：讀取或檢查呼叫者物件時，呼叫者程式拋出的 `Exception` 不論型別（含 `CoverageError`、其子類別）、reason、屬性或 chain，都依 CL-RTE-1 轉換後才離開模組（殘餘 (A)）；`share_pct` 的型別檢查不再讓呼叫者程式的例外原樣離開（殘餘 (B)，第 3.2 節）。
2. `tests/test_routes_coverage.py`：下文 closure 證據第 1～3 項的合成 regression 測試。
3. 陳述更正：模組說明 `:46`～`:55` 對修正後的程式成立（不刪除 R-26-1 要求保留的句子）；worklog 新增一節記載本次修正並更正 §10.2、§10.7、§10.9 中超出證據的陳述。

只有 record-only 的 delta（`docs/governance/records/**`），或只有第 3 項而沒有第 1、2 項的程式與測試 delta 時，不構成實質改變，**不得**開始 cycle 2。

**要達成的結果（不是做法；做法由 Executor 在契約內決定）：**
1. **`compute_ridden_share` 的每一個讀取與檢查階段**（CL-RTE-1 第 2 項所列的協定；路線依 C-26-6 一併保護）：呼叫者程式拋出的任何 `Exception`，向外的錯誤都是**型別恰為 `CoverageError`**、`reason` 是本模組為該階段決定的固定原因（與一般例外在同一階段轉換時相同，不取自呼叫者的例外）、`str`／`repr`／`traceback.format_exception` 全文與實例屬性都不含呼叫者例外帶來的任何值、`__cause__ is None` 而且 `__context__ is None`。模組**不得以呼叫者程式能夠產生的任何性質**判斷一個例外是不是自己產生的——包括例外的型別（含子類別，以及修正後在本模組中定義或可由匯入取得的任何例外類別）、reason 與屬性。
2. **本模組自己的驗證錯誤**不變：`ERROR_CASES` 的 reason 與訊息、AC(6) 的錯誤與 `null` 的分界（RS-2、CL-RTE-1 第 3 項）、訊息不含座標與 `trip_id`。
3. **`share_pct` 被直接呼叫時**：計數物件在檢查或轉換中執行的呼叫者程式拋出的 `Exception`，向外的錯誤是型別恰為 `CoverageError`、reason `invalid_counts`、不含值、兩個 chain 欄位為 `None`；內建整數與 `int` 子類別（例如既有測試的 `StrangeInt`）的結果不變；`bool` 仍被拒；RS-6 的算式與 AC(2) 的全部測試不變。
4. **不改變其他行為**：不屬於 `Exception` 的 `BaseException` 不攔截；不限制點型別（CL-RTE-1 第 1 項；`GeoPoint`、`TrackPoint` 與只有 `lat`／`lon` 的物件照常使用）；不讀時間；未列出的行程永不查詢、讀取或檢查；RS-1～RS-8、CL-RTE-2 與 R-26-4（`_cumulative`、`_sample_leg`、`_NearIndex`、`_counted` 與三個常數不變）、R-26-5 的條件測試、U-1 與條件外的固定結果保留並通過；公開匯出不變（`routes/__init__.py` 不修改）；RS-8 與 CL-RTE-2 的模組說明文字維持。
5. Executor 在 `coverage.py` 中發現其他使呼叫者程式的例外未經轉換而離開的路徑時，同一條款下的修正屬契約內 HOW，可以在下列封閉清單內一併處理，並在 worklog 逐項列出與測試；它不因此成為新的 finding，是否充分由 cycle 2 的 R1 判定。超出封閉清單或需要補語義時，依第 3.4 節分支 (b) 停止。

**可以修改的檔案（封閉清單）：** `src/moto_copilot/routes/coverage.py`；`tests/test_routes_coverage.py`；`docs/governance/records/worklog/issue-26.md`（與兩份 DA record 相同）。`src/moto_copilot/routes/__init__.py` 不修改。需要改動其他檔案即停止，依 SPEC-RTE §6.0 與治理 §2.4 route 至 DA，不自行擴大。其他角色依其職責寫入自己的 records（audit records、run record、DA records）不是 Executor 的修改。不加入 xfail／skip；測試只用合成資料、不發出網路請求；不讀 `data/`、不執行 `experiments/`、不以真實資料執行（§6.0 禁令、RB-7）。

**Closure 證據（cycle 2 的 Reviewer 據此判定，本 ruling 不預判結果）：**
1. **殘餘 (A) 的 regression。** 在 Alternate 第 3.1 節列出的每一個讀取入口——`lat`、`lon`、軌跡迭代、軌跡 `__len__`、`trip_ids` 迭代、`trip_ids` `__len__`、`tracks` 的 `in`、`tracks` 的 `[]`、mapping 鍵的 `__eq__`、路線點、「另一趟列出的行程缺漏＋壞點」——讓呼叫者拋出：(i) 呼叫者自訂 reason、detail 含合成值的 `CoverageError`；(ii) 本模組已定義的 reason（例如 `invalid_track`）、detail 含合成值的 `CoverageError`；(iii) 固定 detail、以 `raise … from exc` 帶出含合成值的 `__cause__`；(iv) 同上但只有隱含的 `__context__`；(v) `CoverageError` 的子類別，實例屬性存放合成值。修正若引入新的例外類別，另以呼叫者拋出該類別的案例證明同一結果。每一例斷言結果 1（型別恰為 `CoverageError`、該階段的 reason、`str`／`repr`／完整 formatted traceback／`vars(exc)` 不含合成值、兩個 chain 欄位為 `None`）。
2. **殘餘 (B) 的 regression。** `share_pct` 的計數是 `__class__` property 會拋出含合成值例外的 `int` 子類別與非 `int` 物件（兩個引數位置各至少一例）→ 結果 3；內建整數與 `StrangeInt` 的對照。
3. **對照與既有行為。** 既有的 `CALLER_FAILURES` 十例、`ERROR_CASES`、`BaseException` 不攔截、三種點型別相同、時間不讀、未列出的行程不碰觸、AC(1)～AC(8) 與 R-26-5 的全部測試保留並通過；修改既有測試時依 R-26-5 (g)／E-5 逐項列理由，不弱化任何斷言。
4. **突變（E-6 self-verification）。** 至少下列突變各被新測試抓到：保護範圍恢復「依型別原樣放行 `CoverageError`」；向外的錯誤保留呼叫者例外的 reason；`share_pct` 的型別檢查回到不受保護的位置。R-26-2 的兩種與 R-26-5 (f) 的三種突變仍被抓到。原始碼的還原以 SHA-256 核對，方式與 worklog §10.3 相同。
5. **R-26-4。** 幾何定義與常數的 AST 與 `e772d3f` 相同；`share_pct` 的 RS-6 算式不變。
6. **E-1～E-7。** E-1 在 cycle 2 的最終 subject 重跑全套 pytest，完整輸出記在 worklog；E-2 的對照表加入新測試並引用 R1-26-01 與本 ruling；E-3 合成資料的產生方式；E-4 沒有網路請求；E-5 `git diff --stat <Ticket BASE>..<結案 subject>` 證明禁止路徑沒有變更；E-6 依高風險 decision §5 更新 H-2、H-3 的 self-verification；E-7 用語。
7. **陳述與行為相符**（實質改變第 3 項）：worklog 新增一節（既有文字保留），寫明 §10.2 的 R1-26-01 列（「函式內拋出的 `CoverageError` 原樣傳出」與「已修正」）、R-26-1 列對 `share_pct` 的陳述、§10.7 的 C-26-4、§10.9 的 H-2 結論，以新一節為準。
8. **Commit。** 一個與 record commits 分開的 implementation commit，只含 `coverage.py` 與 `tests/test_routes_coverage.py`，message 註明 R1-26-01 與本 ruling；worklog 另以 record-only commit（SA-1）。

**起點與流程。** Cycle 2 從 **R1** 開始，是完整的 independent audit（治理 §4.4：#26 的 accepted work scope——SPEC-RTE §6.3 的範圍與 AC(1)～(8)、RS-1～RS-8、DD-RTE-1、DD-RTE-3、§6.0 的禁令與 E-1～E-7、CL-RTE-1、CL-RTE-2、R-26-1～R-26-7、H-2 與 H-3 的最低核對範圍——不限於本 ruling 的 finding），之後依 R2、exactly one Alternate、FA 的順序。`primary_reviewer` 依 Bindings O-6／§3.3 的當次可用性解析（Codex 可用時為 Codex，以專用 worktree 派工；否則依 R-PR 的 Claude path 並記錄 substitution），fresh context，不延續 cycle 1 的 thread。R1 的 bounded pack 加入 Issue #26 原文、兩份 DA record、`derivation-spec-rte.md`、本 ruling、cycle 1 的 R1、R2、Alternate records 的路徑與 worklog。Record 路徑依 Bindings §7（`docs/governance/records/audit/issue-26-c2-r1.md` 等）。Cycle 2 的 R1 不兼作 SPEC-RTE 的 Spec Integration Audit（SPEC-RTE 有 RTE-1～RTE-4 四張 Ticket，Bindings §5 的單 Ticket fast path 不適用）。

**前置條件與派工時點（依序）：**
1. 派工者依 Bindings §3.6 核對本 FA 的 binding 並記入 run record §6；在那之前，本 ruling 不作為任何派工的依據。
2. **Rework 之前不需要 Design Authority。** #26 沒有未決的 design question：Q-DA-26-1 已由 CL-RTE-2 處置，R2 與 Alternate 都判定 CL-RTE-2／R-26-4～R-26-7 已滿足；Alternate 對殘餘 (A) 沒有發現契約語義的缺口；殘餘 (B) 依第 3.2 節不需先回答。CL-RTE-2 的 A-5 由 Orchestrator 轉達 acceptor（只供知悉），不是本 rework 的前提。
3. 派 #26 Executor 作本節的 rework（`gov-executor`，同一 worklog identity `docs/governance/records/worklog/issue-26.md`；可以 SendMessage 續派同一 agent，或 fresh 派工）。派工內容引用本 ruling、R2 record 第 2 節、Alternate record 第 3 節與兩份 DA record；rework 的 BASE 是含本 ruling 的 commit。Bindings §3.2 宣告 E-EX 不適用（O-1），mapping 仍是 `claude-opus-5-5`／`high`（提醒，不是本 ruling 的決定）。
4. Executor return 之後，依第 3.4 節的分支機械判定；分支 (a) 成立時派 cycle 2 的 R1。

### 3.4 Executor return 之後的分支（Orchestrator 機械套用）

Orchestrator 依 Executor 的 return、`git diff --name-only <rework BASE>..<return HEAD>` 與 commit 內容，按 **(e)、(b)、(c)、(d)、(a)** 的順序取第一個成立的分支，並在 run record 記錄所用的分支：

| 分支 | 判定依據（可由紀錄機械判定） | 之後的路徑 |
| --- | --- | --- |
| **(e)** | Return 為 `BLOCKED` 或 `NEEDS_CONTEXT`，或 binding 核對不符 | 依 orch-default §5 的表與 Bindings §3.1 的替代規則；治理 §1.5 的 recovery。不派 R1 |
| **(b)** | Return 寫明：達成第 3.3 節的結果需要修改封閉清單以外的檔案、限制點型別、改變公開匯出或函式簽名、修改 RS-1～RS-8（含 RS-6 的算式）、或改變本模組自己的驗證錯誤的 reason 與訊息；或寫明 (B) 無法在第 3.2 節的限制內處理 | **不派 R1**。依 orch-default §5（「修 finding 需改 invariant」）與 SPEC-RTE §6.0 派 Design Authority，pack 引用本 ruling 與 Executor 寫明的問題（(B) 的情形即 Q-DA-26-2）。DA record 存在後：在既有契約內寫定做法或要求 → Executor 依該 record 繼續，仍是**同一個 cycle 2**；DA 以 contract change 使受審 subject 失效（治理 §4.5 第二個起點）→ 與本授權是同一個 cycle 2，Orchestrator 記錄起點時兩者並引；DA 無法確立在 OC-1 boundary 內或判定需要改變 accepted 語義 → 受影響路徑（#26 與依賴它的 #27）fail-closed 至 acceptor，Orchestrator 寫 stop report，其他路徑繼續 |
| **(c)** | Diff 含封閉清單與 `docs/governance/records/**` 以外的路徑，或 `docs/governance/records/**` 中由 Executor 修改的檔案不是 `worklog/issue-26.md` | 不是合格的 cycle 2 subject，**不派 R1**；以封閉清單續派 Executor 移除清單外的變更。Executor 主張那些變更是必要的 → 分支 (b) |
| **(d)** | `coverage.py` 或 `tests/test_routes_coverage.py` 沒有任何變更（只有 worklog 或其他 record） | 不構成實質改變，**不得開始 cycle 2**；續派 Executor 完成第 3.3 節 |
| **(a)** | 其他情形：Return 為 `DONE` 或 `DONE_WITH_CONCERNS`；有只含 `coverage.py` 與 `tests/test_routes_coverage.py` 的 implementation commit，兩個檔都有變更；worklog 以 record-only commit 更新 | **Cycle 2 開始**：派 R1（第 3.3 節「起點與流程」）。Concerns 中寫明 required authority 為 DA 而且影響受審 subject 的，先依 orch-default §5 派 DA；其他 concerns 列入 R1 的 pack，由 Reviewer 處置 |

### 3.5 進展限制（治理 §4.5）

本 ruling 為進展限制界定的 root cause 是：「`coverage.py` 的公開函式在讀取或檢查呼叫者提供的物件時，由呼叫者程式拋出的例外，其內容（訊息、型別、屬性、`__cause__`／`__context__` chain、traceback）或呼叫者決定的 reason 離開模組，沒有依 CL-RTE-1 第 2 項轉為固定原因、不含值、兩個 chain 欄位為 `None` 的 `CoverageError`」。Cycle 1 已知的機制：R1 subject 完全沒有轉換；`e772d3f` 的 `_guarded` 依型別原樣放行 `CoverageError`（殘餘 (A)）；`share_pct` 的型別檢查在保護之外（殘餘 (B)；它在 cycle 2 仍存在並被 Reviewer 列為 blocking 時屬此 root cause，其契約範圍若有爭議依第 3.2 節先交 DA）。

- 若這個 root cause 的 blocking finding 在 cycle 2 的 R2 之後仍未解，它不再視為 rework 可解的 implementation defect：之後的 FA 必須把它作為 design／requirement issue 交 DA，或在 disposition 邊界內處置，**不得**再以 rework 授權 cycle 3。因為它主張違反契約條款並屬 H-2，屆時 deferral 的條件 1 同樣不成立。
- 同一 root cause 在新 cycle 再次進入 FA，構成 E-FA (M2)，由派工者機械套用（Bindings §3.2：`gov-final-adjudicator`＋`model: fable`，fresh context）。
- Cycle 2 的 findings 是否屬此 root cause，由 cycle 2 的 Reviewer 判斷。下列不屬此 root cause：CL-RTE-2／Q-DA-26-1（取樣與 S42 的適用條件）；C-26-7（讀取階段之後處理內建型別的程式錯誤）；C-26-1～C-26-3、C-26-5；各 record 的 NOT VERIFIED 項目。

### 3.6 CL-RTE-2／R-26-4～R-26-7

R2 判為符合，Alternate 以獨立參考實作確認已滿足。沒有爭議，本 FA 不作處置，不覆寫。Cycle 2 中，它們的測試與模組說明必須保留並通過（第 3.3 節結果 4），並由 cycle 2 的 R1 在完整 audit 中重新判定。

### 3.7 C-26-6、C-26-7

R2 已處置：C-26-6 在修正範圍內、不新增 finding；C-26-7 不能用來豁免讀取階段（含 `share_pct` 複製前的讀取），依 R1-26-01 修正。Alternate 沒有不同意見。本 FA 不另作處置；兩者的內容已含在第 3.3 節的結果 1、3 中，cycle 2 的 R1 在完整 audit 中重新判定。

## 4. 每條未解 blocking finding 的處置

| Finding | 處置 | Owner | 依據 | 後續 authority |
| --- | --- | --- | --- | --- |
| R1-26-01（殘餘 (A)：`_guarded` 依型別原樣放行呼叫者拋出的 `CoverageError`，含 chain、子類別與本模組的 reason；H-2） | **要求 targeted rework，授權 cycle 2（自 R1 起，第 3.3 節）**；派工不需先經 DA。不 dismiss（無推翻主張的證據）；不 defer（條件 1 不成立；H-2 需 DA 確認；不屬「已實際外洩」）；不交 DA 作為 design issue（契約已寫定，修正是三個檔內的 HOW） | #26 Executor（rework）；Orchestrator（派工、分支判定與 tracking） | 第 2 節證據；第 3.1、3.3～3.5 節 | cycle 2 的 Primary Reviewer（R1 完整 audit）；分支 (b) DA；DA 無法確立 boundary 時 acceptor |
| R1-26-01（殘餘 (B)：`share_pct` 複製前的型別檢查讓呼叫者程式的例外原樣離開） | **在 cycle 2 的 rework 中一併處理**（第 3.2 節），歸在 R1-26-01 下；本 FA 不就 (B) 單獨是否 blocking 作裁決，不覆寫 R2 或 Alternate 的分類 | #26 Executor | 第 2.3 節 B1、B2；第 3.2 節 | cycle 2 的 R1；無法在限制內處理時 DA（Q-DA-26-2，分支 (b)） |

## 5. 需要 acceptor 的事項（fail closed）

- **本 ruling 沒有需要 acceptor 決定的事項。** 新 cycle 的授權與 targeted rework 都在 OC-1 boundary 內（§2.1 第 1 項的 `routes`，合成資料），由 FA 的權限涵蓋；殘餘 (B) 的處理是契約內 rework，不是新工作；本機 commit 由 SA-1 涵蓋。
- **保留給 acceptor、本 ruling 不觸及：** RB-1（push、PR、合併）；RB-7 與 NV-RTE-2（真實裁切軌跡、真實路線上的表現與規模效能，NOT VERIFIED）；CL-RTE-2 的 A-5（只供知悉，由 Orchestrator 轉達，不是 gate）。
- **條件性：** 第 3.4 節分支 (b) 中 DA 無法確立在 OC-1 boundary 內，或判定需要改變 accepted 語義時，受影響路徑 fail-closed 至 acceptor，由 Orchestrator 寫 stop report。之後若有 finding 主張私有資料已進入 git 歷史、已提交的紀錄或已送往第三方，依高風險 decision §5 停止受影響路徑並 route 至 acceptor（目前沒有這樣的主張）。

## 6. 本 ruling 沒有做的事

- 沒有把任何 gate 標為 PASS；沒有判定 E-1～E-7、AC(1)～(8)、RS-1～RS-8、CL-RTE-1／CL-RTE-2 的符合性或 H-2／H-3 的核對結果。第 2.4 節的 pytest 只是重現的基準。
- 沒有修改或隱性放寬任何 requirement、AC、invariant 或 gate：DD-RTE-3、CL-RTE-1、CL-RTE-2、R-26-1～R-26-7 照原文；第 3.3 節的結果與 closure 證據都以既有條款為準；沒有替 CL-RTE-1 選擇讀法，也沒有判定它是否及於 `share_pct` 的計數引數。
- 沒有覆寫任何 Reviewer 的結論：R2 與 Alternate 對殘餘 (A) 的事實、severity、blocking、分類與 owner 照舊；兩者對殘餘 (B) 的分類都保留在各自的 record；CL-RTE-2／R-26-4～R-26-7 的判定不動。
- 沒有裁決 Outcome Contract boundary，沒有取得 Design Authority 或 acceptor 保留的權限。
- 沒有指定修正的做法，也沒有重新設計；沒有修改受審物。

## 7. NOT VERIFIED

| # | 項目 | Required authority |
| --- | --- | --- |
| NV-1 | 真實裁切軌跡、真實路線與真實配速行程上的行為、真實規模的效能（NV-RTE-2）；將來的呼叫端（G-ING 提供軌跡的程式、RTE-4）是否會以 `CoverageError` 包裝自己的錯誤（Alternate NV-7）。本 run 沒有 RB-7 的路徑授權，沒有嘗試取得；本 ruling 不需要 | acceptor（RB-7） |
| NV-2 | 本 FA 全部 assistant 訊息的實際 (model, effort) | 派工者（Bindings §3.6），記入 run record |
| NV-3 | Executor、Codex、Alternate 的 binding 證據（transcript、rollout）。本 FA 沒有獨立讀取，第 (b) 欄引用 run record 的核對紀錄 | — |
| NV-4 | R2 的十個入口與 Alternate 的 11 個入口逐一重跑：本 FA 只重現了第 2.3 節的入口與變體（`lat`、`trip_ids` 迭代、`tracks` 的 `in`），其餘以兩份 record 為依據；兩份 record 以不同做法得到一致的結果，本 FA 的重現與原始碼閱讀與它們一致 | — |
| NV-5 | Executor 的 74 種突變（worklog §10.3）：腳本與輸出在 Executor 的 scratchpad，不在受審 subject 內，本 FA 沒有重跑。本 ruling 不依賴它們 | Executor 的 self-verification 紀錄 |
| NV-6 | 只在 Python 3.11.2 執行；`isinstance` 讀取 `__class__` 的行為在其他版本沒有實測 | — |

本 ruling 不依賴任何私有資料；沒有證據顯示真實資料已被開啟或外洩。

## 8. 下一步

1. **Orchestrator**：核對本 FA 的 binding（Bindings §3.6），記入 run record §6 本次 FA 派工事件。
2. **Orchestrator → #26 Executor**：派第 3.3 節的 rework（同一 worklog identity；派工內容引用本 ruling、R2 record 第 2 節、Alternate record 第 3 節與兩份 DA record）。不需先派 DA。
3. **Orchestrator**：Executor return 之後，依第 3.4 節的表機械選擇分支並記錄：
   - (a) → 派 cycle 2 R1（fresh，完整 audit，pack 依第 3.3 節「起點與流程」）→ 之後依治理 §4.4。
   - (b) → 派 DA（含 (B) 的 Q-DA-26-2），依 DA record 繼續、並引或 fail-closed 至 acceptor。
   - (c)、(d) → 續派 Executor，不派 R1。
   - (e) → orch-default §5／Bindings §3.1／治理 §1.5。
4. #26 結案仍依 orch-default §7：P3（失敗或未驗證的 gate 不因本 ruling 而視為滿足）、P4、P5（R1-26-01 須有 cycle 2 的 closure 或合法處置）、P6、P7（cycle 2 最終 subject 的 coverage）、P8。#27（RTE-4）依賴 RTE-3，維持等待；#25（RTE-2）不受本 ruling 影響。CL-RTE-1 對 #25、#27 的要求（R-25-1、R-27-1）不變；本 ruling 對殘餘 (A) 的事實（依型別放行呼叫者例外不滿足 CL-RTE-1 第 2 項）可由 Orchestrator 列入 #25、#27 與 SPEC-RTE SIA 的 pack 作為參考，不構成那些 Tickets 的新要求。

## 9. 執行紀錄

| 指令／動作 | 結果 |
| --- | --- |
| 主 checkout：`git log --oneline -5`、`git status --short`；`git log --oneline 817f155..HEAD`；`git diff --stat 476e6b0 db952f2`；`git diff --name-only e772d3f db952f2 -- src tests experiments`；`sha256sum` 受審兩檔與 `git show e772d3f:src/moto_copilot/routes/coverage.py` | 如檔首；`476e6b0..db952f2` 只有三個 record 檔；`e772d3f..db952f2` 程式無差異；`coverage.py` SHA-256 相同；status 空 |
| `sha256sum` R1、R2、Alternate records、兩份 DA records | 與 run record 事件 79～84 所記相同 |
| 閱讀 `src/moto_copilot/routes/coverage.py`（全文）；`tests/test_routes_coverage.py` 第 1～104、1015～1100 行與函式清單；`grep` 該檔的 `CoverageError(` | 第 2.2 節；零命中 |
| 主 checkout：`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/Scripts/python.exe -B -X utf8 -`（stdin，網路封鎖，只匯入 `src/moto_copilot`） | 第 2.3 節，exit 0 |
| 主 checkout：`PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -rxXs`；之後 `git status --short` | `4053 passed in 192.95s`；status 空 |
| 閱讀 | 本 definition；Bindings m3（全文）；治理本文 §1.1～§1.5、§2.4、§2.5、§4.1～§4.7；orch-default v2.2 §5～§7；`derivation-spec-rte.md` §4.1、§4.7、§6.0～§6.4、§9～§13；`decision-20261119-issue26-qda.md` 全文；`decision-20261119-issue26-qda-escalated.md` §4～§10；`decision-20261117-high-risk-categories.md` §3.2～§5；OC-1 的 AB-3、AB-10、AB-13；R1、R2、Alternate records 全文；worklog §10.1～§10.7；run record §6 事件 70～84；前例 `ruling-20261119-issue22-c1.md` 全文、`ruling-20261119-issue18-c1.md` §3～§7；`docs/conventions/git-commit-rules.md` |

沒有讀取、列出或搜尋 `data/`；沒有讀 `.env`；沒有執行或匯入 `experiments/` 下的任何模組；沒有使用 `git status --ignored`；沒有網路或 GitHub 請求；沒有修改受審檔案、契約或其他紀錄；沒有派工任何 subagent。

Ruling: R1-26-01 殘餘 (A) — 不 dismiss、不 defer（條件 1 不成立；H-2 需 DA 確認；不屬「已實際外洩」）、不交 DA 作為 design issue；要求 targeted rework，授權 cycle 2（自 R1 起的完整 fresh audit；只改 `coverage.py`、`tests/test_routes_coverage.py`、worklog；實質改變、要達成的結果與 closure 證據見第 3.3 節；分支見第 3.4 節；進展限制見第 3.5 節），派工不需先經 DA。殘餘 (B) — 在同一次 rework 中處理，歸在 R1-26-01 下；本 FA 不就其單獨是否 blocking 作裁決，無法在限制內處理時作為 Q-DA-26-2 交 DA。CL-RTE-2／R-26-4～R-26-7 已滿足，不處置。沒有需要 acceptor 的新事項。
