# Issue #26 — cycle 1 / Alternate Independent Review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`；acceptor 接受 `873e37a`；AB-3、AB-10、AB-13 的部分）→ SPEC-RTE v1（`docs/governance/records/decisions/derivation-spec-rte.md` §4.1 DD-RTE-3、§4.7 RS-1～RS-8、§6.0 E-1～E-7、§6.3 RTE-3、§13 CL-RTE-1／CL-RTE-2）＋`decision-20261119-issue26-qda.md`（CL-RTE-1、R-26-1～R-26-3；SHA-256 `6e58e681…7af0`）＋`decision-20261119-issue26-qda-escalated.md`（CL-RTE-2、R-26-4～R-26-7；SHA-256 `061357a6…6f4c`）→ GitHub Issue #26（派工附的原文檔 SHA-256 `93a51528…d1fc`，本人重算相符，並與 run record 內記載的同一 hash 相符） |
| Subject | BASE `817f155c0e0fa7ae29eef492c82709ac6d1b8011`；HEAD `476e6b0ec0f68a152c834d21b30f08bea7e1a75a`（專用 worktree `C:/Users/yotsu/AppData/Local/Temp/cx26r2`，detached HEAD，本人以 `git rev-parse HEAD` 核對）。實作 commits `516a0f4`、`e772d3f`；R1 subject `c841021`。主 checkout HEAD `99c8781` 相對 `476e6b0` 只有 `audit/issue-26-c1-r2.md` 與 run record 兩個 record 檔的變更（`git diff --stat 476e6b0 99c8781`） |
| Audit kind | **Alternate Independent Review，cycle 1**（治理 §4.4 的 exactly one Alternate Review）；Ticket audit，**不是 Spec Integration Audit**，不是 R3，也不是 Final Adjudication |
| Role | `alternate_reviewer`（definition `.claude/agents/gov-alternate-reviewer.md`；Bindings m3 O-5） |
| 高風險類別 | H-2、H-3（`decision-20261117-high-risk-categories.md` §5） |
| 受審的前序紀錄 | R1 `audit/issue-26-c1-r1.md`（SHA-256 `fe2e6f48…7292`，`Verdict: BLOCKING`）；R2 `audit/issue-26-c1-r2.md`（SHA-256 `9d2d7d32…7c6a`，worktree 與主 checkout 兩份本人重算相同，`Verdict: BLOCKING`）；worklog `worklog/issue-26.md` §10 |
| 日期 | 2026-11-19 |
| 結論 | **R1-26-01 仍未解決**：殘餘 (A) 成立、屬 implementation defect、blocking（H-2）；殘餘 (B) 事實成立，但單獨不構成 blocking（分類更正為 Low／non-blocking）。CL-RTE-2／R-26-4～R-26-7 已滿足。不需要 Design Authority 才能修正 (A) |

## 1. Assurance

| (a) Context independence：四項 properties | 滿足方式與證據界限 |
| --- | --- |
| Independent context | 本次是以 `gov-alternate-reviewer` 派工的 fresh context，沒有繼承 Executor、Primary Reviewer 或 Orchestrator 的對話。派工內容只給了路徑、SHA 與 audit 歷史的識別；R1、R2、兩份 DA record、worklog §10 都由本人自行從磁碟讀取，其中的結論一律當作待驗證主張，並以本人自己的重現核對（第 4 節） |
| Verifiable binding | 有效 mapping 是 Fable 5.2（`claude-fable-5-2`）／`high`（Bindings 第 3.1 節，O-5；E-AR 不採用）。全程 binding 由派工者依 Bindings 第 3.6 節核對 subagent transcript，並記在 run record `run/run-20261118-oc1-run3.md` 第 6 節的**本次 Alternate dispatch 事件**。本人寫 record 時該檔第 6 節的最後一個事件是 83（R2），尚無本次事件，因此本 record 不自述 binding 已通過（NV-1）。本 session 的執行環境自述 model 為 `claude-fable-5-2`，這只是自我觀測，不是 binding 證據 |
| Autonomous access | 在受審 worktree 自行讀取原始碼、測試、`git diff` 與 `git show`；自行執行完整 pytest、合成反例、AST 比對、獨立參考實作的差分與五種記憶體內突變。沒有派任何 subagent，沒有請其他角色代查 |
| Self-written record | 本檔由本人以 Write 工具建立，是本次唯一寫入的檔案。沒有修改、stage 或 commit 任何檔案；worktree 的 `git status --short` 在檢查前後都只有 `?? docs/governance/records/audit/issue-26-c1-r2.md` |

| (b) 實際 model 與 diversity | 證據 |
| --- | --- |
| Executor | `claude-opus-5-5`／`high`：run record 第 6 節事件 78（83 則）與 82（177 則），agentId `a7e73a6bdba7423be`，派工者記載集合只有一個元素。本人沒有讀取 transcript 本身 |
| Primary | Codex `gpt-6.1-sol`／`high`／`workspace-write`：run record 事件 79（R1，thread `01a1f402-…`）與 83（R2，thread `01a1f43e-…`），派工者記載 `turn_context` 集合只有一個元素。本人依禁令沒有讀取 `~/.codex/` 的 rollout |
| Alternate（本 review） | 有效 mapping `claude-fable-5-2`／`high`；實際 model 與 effort 待派工者在本次事件核對（NV-1） |
| Diversity | Bindings 第 5 節沒有宣告任何 diversity 關係，本 record **不主張 model diversity**。依 run record，Executor（`claude-opus-5-5`）與 Primary（`gpt-6.1-sol`）是不同的 model；本 review 的實際 model 在 NV-1 完成前不寫成已觀測 |

## 2. 範圍與做法

依治理 §4.4 與角色定義，本次只判斷 R2 之後仍存在的 blocking 爭議，並依派工內容核對 CL-RTE-2／R-26-4～R-26-7 是否確實滿足。沒有重跑完整 R1，沒有開新的 round。

讀過：Bindings m3 全文；治理 §2.3、§2.4、§2.5、§4.3～§4.6；`derivation-spec-rte.md` §4.1（DD-RTE-1～3）、§4.7、§6.0、§6.3、§13；兩份 DA decision record（CL-RTE-1 全文；escalated record 的第 3、4 節）；高風險 decision 第 5 節；R1、R2 record 全文；worklog §10.1～§10.7、§10.9、§10.10；run record 第 6 節事件 73～83；受審 `src/moto_copilot/routes/coverage.py` 全文、`routes/__init__.py`、`tests/test_routes_coverage.py` 第 1～272 行與第 750～1100 行；`git diff c841021..476e6b0 -- src/moto_copilot/routes/coverage.py` 全文。

## 3. 剩餘 finding 的獨立判斷

### 3.1 R1-26-01 殘餘 (A)：`_guarded` 原樣放行呼叫者拋出的 `CoverageError` —— **成立，未解決，blocking**

| 項目 | 判斷 |
| --- | --- |
| 是否成立 | **成立。** 本人重現（第 4.2 節） |
| 是否已解決 | **否。** |
| Severity／blocking | **High／blocking 維持**（H-2）。理由見下 |
| 分類 | **Implementation defect**，不是 design／requirement 問題 |
| Owner | Issue #26 Executor |
| Required authority | 修正本身不需要 Design Authority，也不需要 acceptor。依治理 §4.4、§4.5，Alternate 之後仍未解的問題由 **Final Adjudicator** 決定後續（見第 8 節） |

**程式事實。** `coverage.py:124`～`:137` 的 `_guarded` 在同一個 `try` 內執行 `read(*args)`；`:134`～`:135` 對 `CoverageError` 另開分支，把捕捉到的物件原樣回傳，`:142`～`:143` 的 `_read` 再把它拋出。函式自己的說明（`:125`）寫明「A CoverageError it raises is passed on as it is」，所以這是刻意的設計：它以例外的**型別**判斷錯誤是不是本模組產生的。但同一個 `try` 裡跑的是呼叫者物件的協定（`getattr(point, "lat")`、`list(points)`、`trip_id in tracks`、`tracks[trip_id]`、`isinstance(...)`），型別不能證明來源。

**契約。** 判斷只依已接受的文字，不是偏好：

- CL-RTE-1 第 2 項（`derivation-spec-rte.md` §13；`decision-20261119-issue26-qda.md` §2.2 第 2 點）：讀取或檢查呼叫者提供的物件時，由該物件的協定拋出的**任何** `Exception`，**一律**轉為該模組的專用錯誤（固定原因，不含值），向外的錯誤 `__cause__` 與 `__context__` 都是 `None`；decision record 另寫「原例外的訊息、型別名稱以外的內容與 traceback 鏈都不帶出」。唯一的例外是不屬於 `Exception` 的 `BaseException`。
- R-26-1（同 record §2.3）：「呼叫者物件拋出的 `Exception` 都轉為 `CoverageError`（固定原因，不含值），向外的錯誤 `__cause__ is None` 而且 `__context__ is None`」。
- DD-RTE-3：例外訊息不含任何座標值、軌跡點或檔案路徑。
- R1-26-01 的 required fix：「向外呈現的 exception / chaining 不得帶出原始值或路徑」。

`CoverageError` 是 `ValueError` 的子類別，屬於 `Exception`；上述條文沒有為「呼叫者拋出的、型別恰為本模組例外」的情形留任何排除。條文對**向外的錯誤**規定了三個後置條件（固定原因、不含值、兩個 chain 欄位為 `None`），這三個條件與原例外的型別無關。放行分支使這三個條件都可以不成立。

**重現（本人執行，合成資料；第 4.2 節的原始輸出）。** 對照組：`lat` property 拋出 `ValueError(合成字串)` 時，得到 `CoverageError`、reason `invalid_track`、`str`／`repr`／traceback 都不含合成字串、兩個 chain 欄位為 `None`——一般例外的轉換是正確的。以下各例則不成立：

| 案例 | 向外的錯誤 | 違反的後置條件 |
| --- | --- | --- |
| A1：`lat` property 拋出 `CoverageError("caller_reason", <合成字串>)` | 同一個物件；reason `caller_reason`；`str`、`repr`、traceback 都含合成字串 | 固定原因、不含值 |
| A2：呼叫者把自己的解析錯誤包成 `raise CoverageError(INVALID_POINT, "<固定文字>") from exc`（`exc` 的訊息含合成字串） | `str`、`repr` 乾淨，但 `__cause__`、`__context__` 都不是 `None`，`traceback.format_exception` 全文含合成字串 | chain 為 `None`、traceback 鏈不帶出 |
| A2b：同上但沒有 `from`（只有隱含的 `__context__`） | `__cause__` 為 `None`、`__context__` 不是 `None`，traceback 含合成字串 | `__context__` 為 `None` |
| A3：呼叫者拋出 `CoverageError` 的子類別，物件上另帶一個存放合成字串的屬性 | 型別是該子類別，不是 `CoverageError`；屬性原樣帶出 | 「轉為該模組的專用錯誤」、不含值 |
| A4：以本模組已定義的 reason `invalid_track` 拋出、detail 含合成字串，11 個入口：`lat`、`lon`、軌跡迭代、軌跡 `__len__`、`trip_ids` 迭代、`trip_ids` 的 `__len__`、`tracks` 的 `in`、`tracks` 的 `[]`、mapping 鍵的 `__eq__`、路線點、「另一趟列出的行程缺漏＋壞點」 | 11 例全部：`str`、`repr`、traceback 都含合成字串；reason 一律是呼叫者給的 `invalid_track`（連 `trip_ids`、`tracks`、路線的階段也是） | 不含值；原因不是該階段的固定原因 |

R2 第 2 節 A 的兩例與十個入口，本人都得到相同的結果；A2b、A3、`trip_ids` 的 `__len__` 是本人另外加的對照。`tests/test_routes_coverage.py` 沒有任何一例讓呼叫者拋出 `CoverageError`（`grep "CoverageError("` 該檔零命中），`CALLER_FAILURES`（`:1028`～`:1041`）的十例只用 `ValueError`、`RuntimeError`、`KeyError`、`LookupError`、`OverflowError`、`TypeError`，所以全套 4053 passed 與本缺口並存。本人以記憶體內突變確認「把轉換整個拿掉」「改成 `raise … from exc`」都被這十例抓到（各 10 failed），但這兩種突變不觸及放行分支。

**Severity 與 blocking 的理由（治理 §4.3）。**

1. 它主張的是已接受契約條款的違反（CL-RTE-1 第 2 項、R-26-1、DD-RTE-3），而且是 R1-26-01 的 required fix 要建立的同一項保證；不是新的需求。類別 H-2。
2. 觸發條件不只有刻意構造的輸入。A2 是一般的 Python 寫法：一個提供軌跡的 adapter 想「用被呼叫模組的錯誤型別回報」，把自己的解析錯誤包成 `CoverageError(...) from exc`；它自己的 detail 是固定文字，值只經由 chain 帶出。這正是 CL-RTE-1 明文要求切斷的 chain。
3. 模組說明 `coverage.py:46`～`:55` 寫「An exception raised by an object the caller supplied … is replaced by a `CoverageError` with a fixed reason … the original exception is not chained」「error messages carry only a fixed reason」，在上述情形不成立；R-26-1 要求這項保證「維持並成立」。worklog §10.2、§10.7、§10.9 把 R1-26-01、C-26-4 寫成已修正，超出證據。
4. 反面的考量，本人已納入：觸發條件比 R1 的原始重現窄（需要型別恰為 `CoverageError` 或其子類別）；所有證據都是合成的，**沒有證據主張真實私有資料已外洩**，高風險 decision 第 5 節「已實際外洩」的處理不適用；G-ING 的呼叫端尚未實作，本人沒有核對將來的呼叫者是否會這樣寫。若只看發生機率，這項可以落在 Medium；但依契約影響（H-2、條文沒有例外、修正的目的就是這項保證）本人明確分類為 **blocking**，High 或 Medium 的標示不改變這個判定。R2 的 High 沒有分類錯誤。

**為什麼不是 design 問題。** 派工內容問到：CL-RTE-1 對「呼叫者自建的本模組例外型別」是否需要 Design Authority 明定。本人的判斷是**不需要**：

- 條文的適用對象以「由呼叫者物件的協定拋出」界定，不以型別界定；「任何 `Exception`」「一律」沒有留下需要補充的語義。把 `CoverageError` 排除在外才需要新的條文，而那會降低 DD-RTE-3 的保證——DA 在同一份 record §2.2 第 1 點已寫明「DD-RTE-3 的保證不降低」。
- 在既有介面內可以完整修正，不必改契約、介面或算法：放行分支存在的原因，是模組自己的輸入驗證（`_position`、`_points`、`_trip_ids`、`_route_legs` 中的 `raise CoverageError`）與呼叫者的協定被包在同一個 `try`。把兩者分開（例如保護範圍只包住呼叫者協定的各個操作、驗證在取得內建型別的副本之後進行），就不需要以型別放行。這屬於契約內的 HOW（治理 §2.4：Executor）；具體做法由 Executor 決定，本 record 不指定。
- Executor 沒有把「`CoverageError` 只會來自本模組」這個假設 route 給 DA；它是實作的假設，不是契約的一部分。

**Closure 需要的證據（沿用 R2 的 required fix，本人認為足夠且沒有超出 finding）。** 呼叫者拋出的 `CoverageError`（一般的、帶 `__cause__` 的、只帶 `__context__` 的、子類別帶屬性的、使用本模組 reason 而 detail 含值的）在每一個讀取入口都被換成型別恰為 `CoverageError`、原因固定、`str`／`repr`／完整 traceback 與物件屬性不含合成值、兩個 chain 欄位為 `None` 的錯誤；模組自己的驗證錯誤（`ERROR_CASES` 的 reason 與訊息）不變；`BaseException` 不攔截、泛用點、不讀時間、未列出的行程不碰觸、RS-1～RS-8 的算法與 `null`／error 分界不變；突變「恢復型別放行」被測試抓到；worklog 的對應陳述更正。

### 3.2 R1-26-01 殘餘 (B)：`share_pct` 在複製前的 `isinstance` —— **事實成立；單獨不構成 blocking（分類更正）**

| 項目 | 判斷 |
| --- | --- |
| 事實 | **成立。** `coverage.py:112` 的 `isinstance(value, bool)` 在 `:114` 的 `int.__int__` 複製之前執行；對 `int` 的子類別，`isinstance(value, int)` 由實際型別通過，`isinstance(value, bool)` 則會讀取物件的 `__class__`。本人重現：`__class__` property 拋出 `ValueError(合成字串)` 的 `int` 子類別與非 `int` 物件，`share_pct` 都原樣拋出該 `ValueError`（不是 `CoverageError`，`str`／`repr`／traceback 含合成字串） |
| Severity／blocking | **Low／non-blocking**（本人的獨立分類；R2 把它併在 High／blocking 的同一項 finding 內，這一部分分類有誤） |
| Owner／disposition | Owner：Issue #26 Executor。Disposition：不延長本 cycle、不單獨阻擋 closure；若 (A) 經裁決需要修正，建議在同一次修正內一併處理（同一種保護、範圍是 `share_pct` 的型別檢查一處，Executor 在 `e772d3f` 已為同一目的改過這個函式）。不處理時須在 worklog 留下理由 |
| Required authority | Closure 不需要。若有角色主張 CL-RTE-1 **要求** `share_pct` 的計數引數也受保護，那是契約語義的問題，required authority = **Design Authority** |

理由：

1. **契約依據不足以支持 blocking。** CL-RTE-1 第 4 項列出的 RTE-3 對象是「`trip_ids`、`tracks` 與軌跡點」；R-26-1 列的是「`trip_ids`、`tracks`、列出行程的軌跡序列與軌跡點的每一個讀取與檢查路徑」；R1 的 required fix 要核對的是「其他 caller-supplied container / point 存取路徑」。`share_pct(n, total)` 的兩個計數不在其中。§6.3 的範圍把 RTE-3 的輸入定為 `AdoptedRoute`、`trip_ids` 與軌跡對應；`share_pct` 是 AC(2)「可以直接測試取整的函式」之下由 Executor 匯出的 helper，契約沒有為它規定泛用物件介面（RS-1 的「任何有 `lat`、`lon` 的點」沒有對應到計數）。第 2 項的概括文字（「讀取或檢查呼叫者提供的物件時」）是否及於這兩個引數，條文沒有寫定；本人不以自己的讀法創造 blocking 需求（治理 §4.3）。
2. **沒有 operating scope 內的實質風險路徑。** `share_pct` 不處理座標、軌跡點或路徑。產品流程中唯一的呼叫處是 `compute_ridden_share` 的最後一行（`:341`），傳入的 `counted`、`total` 是模組自己以 `sum` 與 `len` 算出的內建整數；本人核對原始碼只有這一處呼叫。
3. **CL-RTE-1 第 4 項所列的對象不受同一手法影響。** 本人以同樣的 `__class__` property 分別套在座標值（`float` 子類別）、`tracks`、`trip_ids`、軌跡序列上：四例都在 `_guarded` 內被轉成固定原因的 `CoverageError`，`str`／`repr`／traceback 不含合成字串、兩個 chain 欄位為 `None`；套在 `trip_id`（`str` 子類別）上時 `__class__` 不會被讀取，照常回傳結果。所以 (B) 只存在於 `share_pct` 被直接呼叫的情形。

R2 第 3 節 C-26-7 一列說「不能用這一點豁免…公開 `share_pct` 尚未複製前的 caller 讀取」。本人的結論不是豁免：它是值得一併修掉的 hardening，但它本身沒有可指認的契約條款，也沒有座標可帶出。

### 3.3 小結

R1-26-01 未解決，原因是 (A)。(B) 不改變這個結論，也不是它成立的必要條件。

## 4. 本人執行的檢查與結果

所有指令的 cwd 都是受審 worktree，interpreter 是 worktree 內的 `.venv/Scripts/python.exe`（Python 3.11.2）。合成反例、AST 比對、差分與突變都以 stdin（`python - <<'EOF'`）或 `python -c` 子行程在記憶體內執行，設 `PYTHONDONTWRITEBYTECODE=1`，沒有在 worktree 新增任何檔案；pytest 加 `-p no:cacheprovider`，暫存目錄在 git-ignored 的 `.venv/tmp`。

### 4.1 Subject 與完整測試

| 指令／檢查 | 結果 |
| --- | --- |
| `git rev-parse HEAD`；`git status --short`（檢查前、後各一次）；`git diff --exit-code`、`git diff --cached --exit-code` | `476e6b0ec0f68a152c834d21b30f08bea7e1a75a`；兩次都只有 `?? docs/governance/records/audit/issue-26-c1-r2.md`；沒有 tracked 變更 |
| `git diff --stat 817f155..476e6b0` | 9 檔，2555 insertions／1 deletion：`coverage.py`、`routes/__init__.py`、`tests/test_routes_coverage.py` 與 6 個 record 檔 |
| `git diff --stat c841021..476e6b0 -- src tests experiments` | 只有 `coverage.py`（121 行變動）與 `tests/test_routes_coverage.py`（408 行變動） |
| `git diff --name-only 817f155..476e6b0 -- <contracts、ingest、pace、routing、routes/catalog.py、routes/segmenting.py、experiments、DESIGN.md、README.md、docs/spec、docs/ui、prototype>`；`git diff --name-status --diff-filter=MD 817f155..476e6b0 -- tests` | 兩者都沒有輸出 |
| **`PYTEST_DEBUG_TEMPROOT=.venv/tmp .venv/Scripts/python.exe -m pytest -q -p no:cacheprovider -rxXs`** | **exit 0；`4053 passed in 210.58s (0:03:30)`**；沒有 xfail／xpass／skip 的摘要列 |
| `grep -c "xfail\|skipif\|pytest.skip\|mark.skip\|unittest.skip" tests/test_routes_coverage.py` | 0 |
| `git ls-files -z` 在記憶體內比對（只印數量） | 追蹤中的檔案 295 個；`.env`、`*.gpx`、`*.fit`、`*.key`、`data/` 下的路徑：0 |
| `coverage.py` 的 SHA-256（LF）；工作目錄內容與 `git show 476e6b0:` 比較 | `7e19f5aa7e0cc2545437b2d5be362fee76b0f1588cd36486869de80dfd058d37`（等於 worklog §10.3 與 R2 所記）；內容相同 |

### 4.2 殘餘 (A)、(B) 的合成反例

路線以測試檔的合成 helper 經 `get_route` 取得（1250.5 m 單向，點距 10 m）；合成字串為 `SYNTHETIC_0.0123456`。每例印出：型別、是否恰為 `CoverageError`、reason、`str`／`repr`／`traceback.format_exception` 全文／物件屬性是否含合成字串、`__cause__`／`__context__` 是否為 `None`。原始輸出（節錄欄位名稱不變）：

```text
control_ValueError: type=CoverageError is_exact_CoverageError=True reason='invalid_track' str_leak=False repr_leak=False tb_leak=False attrs_leak=False cause_none=True context_none=True
A1_caller_CoverageError: type=CoverageError is_exact_CoverageError=True reason='caller_reason' str_leak=True repr_leak=True tb_leak=True attrs_leak=False cause_none=True context_none=True
A2_chained_fixed_detail: type=CoverageError is_exact_CoverageError=True reason='invalid_point' str_leak=False repr_leak=False tb_leak=True attrs_leak=False cause_none=False context_none=False
A2b_implicit_context: type=CoverageError is_exact_CoverageError=True reason='invalid_point' str_leak=False repr_leak=False tb_leak=True attrs_leak=False cause_none=True context_none=False
A3_subclass_with_attr: type=MyErr is_exact_CoverageError=False reason='invalid_point' str_leak=False repr_leak=False tb_leak=False attrs_leak=True cause_none=True context_none=True
A4_lat / A4_lon / A4_track_iter / A4_track_len / A4_trip_ids_iter / A4_trip_ids_len / A4_tracks_contains / A4_tracks_getitem / A4_tracks_key_eq / A4_route_point / A4_missing_listed_plus_bad_point（11 例，輸出相同）:
  type=CoverageError is_exact_CoverageError=True reason='invalid_track' str_leak=True repr_leak=True tb_leak=True attrs_leak=False cause_none=True context_none=True
B1_share_pct_int_subclass___class__: type=ValueError is_exact_CoverageError=False reason=None str_leak=True repr_leak=True tb_leak=True attrs_leak=False cause_none=True context_none=True
B2_share_pct_non_int___class__: type=ValueError is_exact_CoverageError=False reason=None str_leak=True repr_leak=True tb_leak=True attrs_leak=False cause_none=True context_none=True
B_control_share_pct_plain: RETURNED 1
B3_point_coord___class__: type=CoverageError is_exact_CoverageError=True reason='invalid_track' str_leak=False repr_leak=False tb_leak=False attrs_leak=False cause_none=True context_none=True
B3_tracks___class__: type=CoverageError is_exact_CoverageError=True reason='invalid_tracks' str_leak=False repr_leak=False tb_leak=False attrs_leak=False cause_none=True context_none=True
B3_trip_ids___class__: type=CoverageError is_exact_CoverageError=True reason='invalid_trip_ids' str_leak=False repr_leak=False tb_leak=False attrs_leak=False cause_none=True context_none=True
B3_track___class__: type=CoverageError is_exact_CoverageError=True reason='invalid_track' str_leak=False repr_leak=False tb_leak=False attrs_leak=False cause_none=True context_none=True
B3_trip_id___class__: RETURNED RouteCoverage(ridden_share_pct=100, n_counted=13, n_samples=13)
share_pct call sites in compute_ridden_share: ['return RouteCoverage(ridden_share_pct=share_pct(counted, total), n_counted=counted, n_samples=total)']
```

### 4.3 CL-RTE-2／R-26-4 的獨立核對

| 檢查 | 結果 |
| --- | --- |
| `git show c841021:` 與 `git show 476e6b0:` 的 `coverage.py`，逐一比較頂層定義的 `ast.dump` | `_cumulative`、`_sample_leg`、`_NearIndex`、`_counted` 與常數 `SAMPLE_STEP_M`、`NEAR_M`、`MIN_RUN` 的 AST 完全相同。有變動的定義：`_coordinate`、`_guarded`、`_is_mapping`、`_is_number`（刪除）、`_lookup`、`_points`、`_position`、`_read`、`_route_legs`、`_trip_ids`、`compute_ridden_share`、`share_pct`——都是讀取輸入的部分；`share_pct` 的差異只有 `:114` 一行，`compute_ridden_share` 的差異只有改為經 `_read` 讀取輸入的幾行（路線、`trip_ids`、`tracks` 的型別、查鍵、軌跡） |
| 本人另寫的參考實作（RS-3 逐段線性掃描取樣、RS-4 對全部列出軌跡點以 `haversine_m` 全掃描、RS-5 連續片段、RS-6；與 `coverage.py` 只共用 `haversine_m`），亂數種子 260119，120 組合成幾何 × 單向／反向／來回＝360 次比較（leg 長 150.5～3139 m、路線點距 10／37／50 m、軌跡偏移 0～200 m、軌跡點距 10～120 m、部分案例另加一條垂直橫越的軌跡） | 360 次 `RouteCoverage` 全部相同，0 不符；涵蓋 34 個不同的 `ridden_share_pct`（0～100） |
| 以同一參考實作重算 R-26-5 (e1)、(e2) | 正向 `(23, 3, 13)`、反向 `(0, 0, 13)`、相同的稀疏三點 `(0, 0, 13)`，參考實作與 `compute_ridden_share` 一致 |
| 測試函式的 AST 比較（`c841021` 對 `476e6b0`） | 44 → 56 個 `test_` 函式；刪除 0、新增 12、修改 6（`test_a_synthetic_route_snapshot_through_snapshot_mode`、`test_a_synthetic_target_gpx_round_trip_through_get_route`、`test_ac1_s42_a_reversed_route_gives_the_same_value`、`test_ac1_s42_a_route_equal_to_a_listed_track_is_100`、`test_ac1_s42_a_track_parallel_30_m_away_is_100`、`test_ac8_the_module_docstring_states_the_rs8_limits`），與 worklog §10.5 所列相同 |

### 4.4 記憶體內突變（五種；不修改任何檔案）

每種突變在獨立的 `python -c` 子行程內替換模組屬性（`coverage._sample_leg`、`coverage._points` 或 `coverage._read`），再執行 `pytest.main(["-q", "-p", "no:cacheprovider", "tests/test_routes_coverage.py", "-k", <selection>, "--tb=no"])`。

| 突變 | selection | 結果 |
| --- | --- | --- |
| 無（基準） | `cl_rte_1 or ac4 or ac5 or outside_cl_rte_2 or d_and_l or ac1_s42 or u1` | 57 passed，108 deselected；exit 0 |
| 取樣改從 leg 的終點起算 | `ac4 or ac5 or outside_cl_rte_2 or d_and_l or ac1_s42 or u1` | 4 failed，40 passed；exit 1 |
| 取樣置中（起點平移長度餘數的一半） | 同上 | 4 failed，40 passed；exit 1 |
| 對軌跡連線插值（每段 20 等分） | 同上 | 2 failed，42 passed；exit 1 |
| 拿掉例外轉換（原例外傳出） | `cl_rte_1` | 10 failed，3 passed；exit 1 |
| 轉換改成 `raise CoverageError(...) from exc` | `cl_rte_1` | 10 failed，3 passed；exit 1 |

第一次執行時子行程多帶了一個 `-q`，pytest 沒有印出通過與失敗的數字，只取得 exit code；改成單一 `-q` 後重跑得到上表。這是 harness 的輸出設定，不是產品結果。

## 5. CL-RTE-2／R-26-4～R-26-7 是否滿足

這幾項不是 R2 之後的剩餘 blocking，R2 判為符合；派工內容要求本人確認。本人的獨立判斷：**都已滿足**。

| 項目 | 判斷與證據 |
| --- | --- |
| R-26-4（算法不改） | **滿足。** 第 4.3 節：四個幾何定義與三個常數的 AST 與 R1 subject 相同；沒有加入長度、點距、相位或方向的檢查（`compute_ridden_share` 的差異只有讀取輸入）；條件 D、L、P 不成立的案例照實回傳數值，不回傳 `None`、不報錯（(e1)～(e4) 的測試與本人的參考實作） |
| R-26-5 (a) | **滿足。** `tests/test_routes_coverage.py:123`～`:170`：`near_full_scan` 以 `haversine_m` 對全部列出的軌跡點逐點計算，不經 `_NearIndex`、`_counted` 或 `compute_ridden_share`；`condition_p` 取樣來自 `coverage._sample_leg`，核對兩個方向點數相同且接近狀態互為鏡像；`condition_d` 每不超過 10 m 一個位置（含兩端）到最近的軌跡點 ≤ 45 m；`condition_l` 以 205 m 為界 |
| R-26-5 (b) | **滿足。** `:232`～`:245` 保留 7 個案例，每例先斷言 P（單向與來回各一次），再比較整個 `RouteCoverage`，來回的 n、N 是單向的兩倍；`:248`～`:262` 是去回幾何不同的來回路線（先斷言兩個 leg 不互為反向、P 成立、N = 31 + 39） |
| R-26-5 (c)（U-1） | **滿足。** `:848`～`:882`：四種幾何（部分接近的單向、R1 的 1250.5 m 路線正向與反向各一次、去回不同的來回加兩趟行程）；變體是反轉、以種子 1／7／2026 打亂、交換 `trip_ids` 與 mapping 的順序，每個變體先核對點的集合相同，再比較整個 `RouteCoverage` |
| R-26-5 (d) | **滿足。** `:175`～`:197`、`:785`～`:812` 在斷言 100 之前 `assert_d_and_l`；快照測試改用稠密的合成軌跡，並斷言原本的點不滿足 D（R-26-5 (d) 允許的修改，worklog §10.5 有理由）；`:891`～`:911` 是三個長度餘數（3000.5、3037、3099 m）正向與反向都是 100，以及點距約 74.1 m 的一例 |
| R-26-5 (e) | **滿足。** `:916`～`:951`：(e1) P 不成立、正向 `(23, 3, 13)`、反向 `(0, 0, 13)`；(e2) L 成立而 D 不成立、`(0, 0, 13)`；(e3) 150.5 m `(0, 0, 2)`、200.5 m `(100, 3, 3)`；(e4) 10° 斜交 `n_counted ≥ 3`、垂直 `(0, 0)`。前兩例經 `get_route`；名稱與 docstring 都寫明在 CL-RTE-2 的適用條件之外、是已知限制不是保證 |
| R-26-5 (f) | **滿足。** 三種突變本人以自己的寫法重跑，都被抓到（第 4.4 節） |
| R-26-5 (g) | **滿足。** 既有測試函式刪除 0、修改 6，與 worklog §10.5 相同；修改都是加上條件核對或加嚴比較；沒有 xfail／skip |
| R-26-6 | **滿足。** `coverage.py:32`～`:44` 有「不分方向」的意思與四項已知限制；`test_ac8_the_module_docstring_states_the_rs8_limits`（`:756`～`:780`）保留原有斷言並加入這些句子與禁用的一般性說法。本人閱讀模組說明，沒有把反向相同或「同一條路就是 100」寫成一般性質的句子。**但** `:46`～`:55` 關於例外的保證在 (A) 的情形不成立，那是 R1-26-01 的一部分，不屬於 R-26-6 |
| R-26-7 | **CL-RTE-2 的部分滿足。** worklog §10.2、§10.6 有 CL-RTE-2 的引用、三列條件式 PASS 的更正、(c)(d)(e) 的測試對照、突變表與模組說明的最後文字。§10.2、§10.7 對 R1-26-01、C-26-4「已修正／已處置」的陳述超出證據，隨 (A) 更正 |
| R-26-1／CL-RTE-1 | **未完整滿足**（第 3.1 節）。一般例外的轉換、泛用點、不讀時間、未列出的行程不碰觸、`BaseException` 不攔截，都成立 |
| R-26-2 | 列舉的 regression 與兩種突變都存在並有效（第 4.4 節）；它們沒有涵蓋 (A) |
| Q-DA-26-1 | 已由 DA 的 CL-RTE-2 處置；本人沒有發現新的 boundary 爭議。條件之外的 23／0 與稀疏 0 依 CL-RTE-2 第 6 項是算法的已知限制，不是實作缺陷 |

## 6. H-2、H-3 的最低核對（高風險 decision 第 5 節）

- **H-2。** 追蹤中的禁止路徑 0 個。本人讀過的測試資料都由公式產生（`at`／`xs`／`ys`、10° 斜交線、`fake-*` 行程代號、合成字串 `0.0123456`）；本 record 的合成字串是 `SYNTHETIC_0.0123456`。`coverage.py` 沒有檔案、網路或 log 的路徑；成功的回傳只有三個計數欄位。**例外路徑的保護不通過**：第 3.1 節。隱私裁切與錨點代換不在本票範圍，本票沒有改動。沒有 finding 主張私有資料已實際外洩。
- **H-3。** 本 record 的每一項結果都對應到第 4 節本人實際執行的指令；沒有執行的項目列在第 7 節。沒有執行 `experiments/` 下任何腳本，沒有把任何結果稱為 E1 Lite 或 E2 的結果；合成資料上的數字不代表真實路線上的表現。模組說明與測試說明沒有把反向相同或「同一條路就是 100／不低於 95」寫成一般性質；100 m、50 m、3 點仍寫為沒有以真實資料核對的 MVP 設定。模組說明與 worklog 對例外保護的完成陳述超出證據（同 (A)）。

## 7. NOT VERIFIED

| ID | 項目與原因 | Required authority／處置 |
| --- | --- | --- |
| NV-1 | 本次 Alternate dispatch 的全程實際 model、effort 與 `agentType`。run record 第 6 節在本人寫 record 時止於事件 83；本人不讀取自己的 transcript | **派工者（Orchestrator）**：依 Bindings 第 3.6 節核對並記入本次事件。核對完成前，本 record 的 binding 不視為已通過 |
| NV-2 | Executor 與 Primary 的 binding 證據本身（subagent transcript、Codex rollout）。本人只讀了 run record 中派工者的核對紀錄；`~/.codex/` 依禁令不讀 | 派工者已記載；本 record 只引用，不另作保證 |
| NV-3 | 真實裁切軌跡的點距與紀錄缺口、真實路線上的 `ridden_share_pct`、真實規模的效能、真實隱私裁切品質（NV-RTE-2）。沒有 RB-7 授權，本人沒有讀取任何私有資料 | **acceptor**；本票不以此為 gate |
| NV-4 | Executor 的 74 種歷史突變與 R2 的 160 組差分、八種突變的原始執行紀錄。本人只重跑了第 4.4 節的五種突變與第 4.3 節自己的 360 次比較 | 不需要；如要核對原始紀錄，由派工者處理 |
| NV-5 | AC(2)～AC(8) 的逐條重新審查。Alternate Review 不重跑完整 R1；本人只確認完整 suite 通過，以及第 5 節所列項目 | 不需要（R1、R2 的範圍） |
| NV-6 | GitHub 上 Issue #26 的即時內容。依禁令不連網；只核對了派工附的原文檔 hash | 派工者 |
| NV-7 | 將來的呼叫端（G-ING 提供軌跡的程式、RTE-4）是否會以 `CoverageError` 包裝自己的錯誤。尚未實作，無從核對 | 不影響 (A) 的判定（判定依契約條文與可重現的行為） |

## 8. 後續與 required authority

- **R1-26-01（殘餘 A）**：有效、未解決、blocking、implementation defect。依治理 §4.4，Alternate Review 之後仍有未解的 blocking，下一步是 **Final Adjudication**（治理 §4.5），不得派 R3／R4，也不得由本 review 或 Orchestrator 決定處置。提供給 Final Adjudicator 的事實：(1) 本 finding 主張違反已接受的契約條款（CL-RTE-1 第 2 項、R-26-1、DD-RTE-3），依治理 §4.5 disposition 邊界第 1 項不能 defer；(2) 類別 H-2；(3) 修正可以在既有介面與契約內完成，owner 是 Issue #26 Executor；(4) **不需要 Design Authority**——本人沒有發現契約語義的缺口；(5) 不需要 acceptor；沒有實際外洩的主張。
- **殘餘 (B)**：Low／non-blocking；owner Executor；不延長 cycle。是否把 `share_pct` 的計數引數納入 CL-RTE-1 的要求，若需要定論，required authority = Design Authority；closure 不以此為條件。
- **CL-RTE-2／R-26-4～R-26-7**：已滿足，沒有剩餘問題。CL-RTE-2 的 A-5 是供 acceptor 知悉的事項，不是 gate，轉達屬 Orchestrator。
- 本 record 不是 Final Adjudication，不授權新的 cycle，不修改契約，不是 Spec Integration Audit、phase acceptance 或 release authorization。

本次沒有讀取、列出或搜尋 `data/`（含 `data/private/`）、任何私人 GPX 或保留行程；沒有使用 `git status --ignored`；沒有從 repo root 搜尋；沒有讀 `.env`、`~/.codex/` 或任何憑證；沒有執行 `experiments/` 下任何腳本；沒有網路或 GitHub 請求；沒有修改、stage 或 commit 任何檔案。唯一寫入的檔案是本 record。

VERDICT: UNRESOLVED (R1-26-01)
