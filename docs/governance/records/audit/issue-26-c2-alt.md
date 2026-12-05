# Issue #26 — cycle 2 / Alternate Independent Review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`；acceptor 接受 `873e37a`；AB-3、AB-10、AB-13 的部分）→ SPEC-RTE v1（`docs/governance/records/decisions/derivation-spec-rte.md` §4.1 DD-RTE-3、§4.7 RS-1～RS-8、§6.0、§6.3 RTE-3、§13 CL-RTE-1／CL-RTE-2／CL-RTE-3）＋`decision-20261119-issue26-qda.md`（CL-RTE-1、R-26-1～R-26-3）＋`decision-20261119-issue26-qda-escalated.md`（CL-RTE-2、R-26-4～R-26-7）＋`decision-20261119-issue26-qda3.md`（CL-RTE-3、R-26-8～R-26-10）＋FA ruling `ruling-20261119-issue26-c1.md`（cycle 2 的授權、§3.3、§3.5）→ GitHub Issue #26（派工附的原文檔 SHA-256 `93a515281a02399108bd99efda04d21830138ba00ba018d6fbd184a65d7dd1fc`，本人重算相符） |
| Subject | BASE `817f155c0e0fa7ae29eef492c82709ac6d1b8011`；HEAD `e6e0de2c7bd18f55f402169c6e7b9c7ff994614e`（專用 worktree `C:/Users/yotsu/AppData/Local/Temp/cx26c2r2`，detached HEAD，本人以 `git rev-parse HEAD` 核對）。實作 commits `516a0f4`、`e772d3f`、`9edea76`、`dba8937`；`coverage.py` 在 HEAD 的 blob 與 `dba8937` 相同（LF SHA-256 `e417147a3c1b059386e6e9a99adcddf6c6b9ad23ba318dcafdb196d684a33a77`）。主 checkout HEAD `ab4b314` 相對 `e6e0de2` 只有 `audit/issue-26-c2-r2.md` 與 run record 兩個 record 檔的變更（`git diff --stat e6e0de2 HEAD`） |
| Audit kind | **Alternate Independent Review，cycle 2**（治理 §4.4 的 exactly one Alternate Review）；Ticket audit，**不是 Spec Integration Audit**，不是 R3，不是 Final Adjudication |
| Role | `alternate_reviewer`（definition `.claude/agents/gov-alternate-reviewer.md`；Bindings m3 O-5） |
| 高風險類別 | H-2、H-3（`decision-20261117-high-risk-categories.md` §5） |
| 受審的前序紀錄 | cycle 2 R1 `audit/issue-26-c2-r1.md`（git blob SHA-256 `4e3368a4…9574`，`Verdict: BLOCKING`）；cycle 2 R2 `audit/issue-26-c2-r2.md`（SHA-256 `a978c8db87be7730d2ed313115b48d06da9a8a9ccced3098afdefdcf7da8ae3d`，worktree 與主 checkout 兩份本人重算相同，`Verdict: BLOCKING`）；cycle 1 的 R1、R2、Alternate records；worklog `worklog/issue-26.md` §11、§12 |
| 日期 | 2026-11-20 |
| 結論 | R1-26-01：§2.1（外層 exception chain）**已解決**；§2.2 的原反例（依 `AttributeError` 型別吞掉 getter 失敗）**已解決**；R2 指出的剩餘行為（getter 拋例外而事後結構上沒有該屬性時得到 `invalid_point`）**事實成立，但分類有誤**：已接受契約為這條路徑規定的後置條件全部成立，沒有值或 chain 離開模組，本人把它改判為 **Low／non-blocking**。它所依賴的較嚴讀法（「讀取失敗必須回報為該讀取階段的 reason」以及「沒有這個屬性」的定義）是契約沒有寫的語義，**required authority = Design Authority**（routing signal，Q-DA-26-4）。CL-RTE-2、CL-RTE-3 已滿足。沒有未解的 blocking |

## 1. Assurance

| (a) Context independence：四項 properties | 滿足方式與證據界限 |
| --- | --- |
| Independent context | 以 `gov-alternate-reviewer` 派工的 fresh context，沒有繼承 Executor、Primary Reviewer（Codex）、cycle 1 Alternate、Design Authority、Final Adjudicator 或 Orchestrator 的對話。派工內容給了路徑、SHA 與 R2 結論的指名；R1、R2、DA records、FA ruling、worklog 都由本人自行從磁碟讀取，其中的結論一律當作待驗證主張，並以本人自己的重現核對（第 5 節） |
| Verifiable binding | 有效 mapping 是 Fable 5.2（`claude-fable-5-2`）／`high`（Bindings 第 3.1 節，O-5；E-AR 不採用）。全程 binding 由派工者依 Bindings 第 3.6 節核對 subagent transcript，記在 run record `run/run-20261118-oc1-run3.md` 第 6 節的**本次 Alternate dispatch 事件**。本人寫 record 時該檔第 6 節最後一個事件是 90（cycle 2 R2），尚無本次事件，所以本 record 不自述 binding 已通過（NV-1）。執行環境自述 model 為 `claude-fable-5-2`，只是自我觀測 |
| Autonomous access | 在受審 worktree 自行讀取原始碼、測試、git 歷史；自行執行完整 pytest、R2 反例的重現與本人另外的變體、chain 與 CL-RTE-3 的探測、AST 比對、獨立參考實作的差分。沒有派任何 subagent，沒有請其他角色代查 |
| Self-written record | 本檔由本人以 Write 工具建立，是本次唯一寫入的檔案（主 checkout）。沒有修改、stage 或 commit 任何檔案；worktree 的 `git status --short` 在檢查前後都只有 `?? docs/governance/records/audit/issue-26-c2-r2.md` |

| (b) 實際 model 與 diversity | 證據 |
| --- | --- |
| Executor | `claude-opus-5-5`／`high`：run record 第 6 節事件 86（222 則）、89（263 則），agentId `a7e73a6bdba7423be`，派工者記載集合只有一個元素。本人沒有讀取 transcript |
| Primary | Codex `gpt-6.1-sol`／`high`／`workspace-write`：run record 事件 87（cycle 2 R1）、90（cycle 2 R2），派工者記載 `turn_context` 集合只有一個元素。本人依禁令沒有讀取 `~/.codex/` |
| Alternate（本 review） | 有效 mapping `claude-fable-5-2`／`high`；實際 model 與 effort 待派工者在本次事件核對（NV-1） |
| Diversity | Bindings 第 5 節沒有宣告任何 diversity 關係，本 record **不主張 model diversity**。依 run record，Executor 與 Primary 是不同的 model；本 review 的實際 model 在 NV-1 完成前不寫成已觀測 |

## 2. 範圍與做法

依治理 §4.4 與角色定義，本次只判斷 cycle 2 R2 之後仍存在的 blocking 爭議（R1-26-01 的剩餘部分：是否成立、是否 blocking、severity、owner、是否實質為契約問題），並依派工內容核對 §2.1、CL-RTE-2、CL-RTE-3 是否確實滿足、R2 的重現是否正確。沒有重跑完整 R1，沒有開新的 round。

讀過：Bindings m3 全文；治理 §2.3、§2.4、§2.5、§4.1～§4.6；orch-default v2.2 §7；`derivation-spec-rte.md` §1～§5、§6.0、§6.1、§13（§6.3 依 Issue #26 原文）；Issue #26 原文；三份 DA decision record（qda 全文、qda3 全文、escalated record 經 CL-RTE-2 引用的部分）；FA ruling 全文；高風險 decision §3.2、§3.3、§5；cycle 2 R1、R2 record 全文；cycle 1 Alternate record 全文、cycle 1 R1 第 2、3 節、cycle 1 R2 第 2～7 節；worklog §12.1～§12.6、§12.8～§12.10；run record 事件 85～90；受審 `src/moto_copilot/routes/coverage.py` 全文；`tests/test_routes_coverage.py` 第 956～1620 行。

## 3. 剩餘 finding 的獨立判斷：R1-26-01

### 3.1 cycle 2 R1 §2.1（呼叫端正在處理例外時的外層 `__context__`）——**已解決**

`coverage.py:120`～`:131` 的 `_detached` 把 `__cause__`、`__context__` 設為 `None`、`__suppress_context__` 設為 `False`；`share_pct`（`:141`～`:144`）與 `compute_ridden_share`（`:438`～`:441`）在處理同一個 `CoverageError` 的 `except` 區塊內重新拋出同一個物件。本人在外層 `except ValueError`（帶第二個合成值）中重現：6 個入口 × 6 種例外＝36 例、`share_pct` 4 例、本模組自己的錯誤 1 例，全部是型別恰為 `CoverageError`、該階段的 reason、`__cause__ is None`、`__context__ is None`、`__suppress_context__ is False`，完整 `traceback.format_exception` 不含內外層的合成值，也沒有「During handling」。完整 suite 中 216＋48 例的參數化測試通過（第 5 節）。這不是只隱藏 traceback 的顯示：欄位本身是 `None`。本人同意 R2：**RESOLVED**。

### 3.2 cycle 2 R1 §2.2 的原反例（`getattr` 預設值依 `AttributeError` 型別吞掉 getter 失敗）——**已解決**

`getattr(..., _MISSING)` 的三引數形式已移除（`coverage.py:219`～`:231`）。本人以 {track, route} × {lat, lon} × {`ValueError`, `AttributeError`, `AttrCov(CoverageError, AttributeError)`} × {一般, 外層 `except`} 共 24 例重現：track 全部是 `invalid_track: a listed track could not be read`、route 全部是 `invalid_route: the route could not be read`，值與 chain 乾淨。同一個讀取階段的 reason **不再隨例外的型別、reason 或屬性改變**——這正是 FA ruling §3.3 結果 1 明文禁止、cycle 2 R1 §2.2 重現的機制。本人同意 R2：原反例已解。

### 3.3 R2 §2.2 的剩餘行為：事後結構判斷把實際的 getter 失敗歸為 `invalid_point`

| 項目 | 判斷 |
| --- | --- |
| 事實 | **成立。** R2 的重現正確（第 5.2 節） |
| 是否違反已接受契約的條款 | **沒有可指認的條文被違反**（見下表）。R2 引用的 CL-RTE-1 第 2、3 項與 R-26-1 所規定的後置條件，在這條路徑上全部成立 |
| Severity／blocking | **Low／non-blocking**（本人的獨立分類；R2 的 Medium／blocking 分類有誤） |
| 分類 | 不是違反契約的 implementation defect。是 Executor 自訂的診斷分類（「沒有這個屬性」對「讀取失敗」）在邊界上的不精確，加上一個契約沒有寫定的語義問題 |
| Owner | 實作與說明文字的精確度：Issue #26 Executor（non-blocking，第 7 節）。語義：Design Authority |
| Required authority | **Design Authority**（Q-DA-26-4，第 3.3.4 節）。它是治理 §4.2 的 routing signal，不是對 implementation 的 blocking finding |

#### 3.3.1 事實（本人重現）

`_attribute`（`coverage.py:219`～`:231`）先 `getattr(obj, name)`；拋出任何 `Exception` 之後才以 `_absent`（`:207`～`:216`）看物件的結構，結構上找不到該屬性時回傳 `_MISSING`，之後 `_points`（`:309`～`:310`）拋出本模組的 `invalid_point: every … point needs lat and lon`。

- R2 的案例：property getter 先 `del type(self).lat` 再拋例外。本人以 {track, route} × {lat, lon} × 三種例外 × {一般, 外層 `except`} 共 24 例重現，全部是 `invalid_point`（對照的 24 例是 `invalid_track`／`invalid_route`）。與 R2 的輸出一致。
- 本人另外找到的同類變體（**不需要物件改變自己的結構**）：`weakref.proxy(point)`，其中 `point.lat` 的 getter 拋出 `ValueError`——`getattr(proxy, "lat")` 把 getter 的例外交給 `coverage`，`inspect.getattr_static(proxy, "lat")` 找不到屬性、代理型別的 `__getattribute__` 是 C 實作的 slot wrapper，`_absent` 為 True，結果是 `invalid_point`；失效的 `weakref.proxy`（讀取時 `ReferenceError`）同樣是 `invalid_point`。getter 把 `self.__class__` 換成沒有 `lat` 的類別再拋例外，也一樣。指向正常點的 `weakref.proxy` 照常計算（100，11／11）。
- **以上每一例（本人共 29 例：24 例移除 descriptor、2 例 `weakref.proxy` 加失敗的 getter、1 例失效的 proxy、1 例換類別、1 例在外層 `except` 中另跑的移除 descriptor；另有 24 例對照）向外的錯誤都是**：型別恰為 `CoverageError`；reason 與訊息是本模組的固定常數與固定文字；`str`／`repr`／完整 `traceback.format_exception`／`vars`／`args` 不含合成值；`__cause__ is None`、`__context__ is None`、`__suppress_context__ is False`；是錯誤，不是 `null`，也沒有略過該點。getter 拋出不屬於 `Exception` 的 `BaseException` 時照常傳出。本人沒有找到這條路徑使任何值、chain 或非錯誤的結果離開模組的情形。R2 也明寫沒有值外洩的主張。

#### 3.3.2 逐條對照契約

| 條款 | 規定的內容 | 這條路徑的實際結果 |
| --- | --- | --- |
| DD-RTE-3 | 例外訊息不含座標值、軌跡點或檔案路徑；可以含固定的原因 | 成立 |
| CL-RTE-1 第 2 項（`derivation-spec-rte.md` §13；`decision-20261119-issue26-qda.md` §2.2 第 2 點） | 呼叫者物件的協定拋出的任何 `Exception`「一律轉為該模組的專用錯誤（固定原因，不含值），向外的錯誤 `__cause__` 與 `__context__` 都是 `None`」；「原例外的訊息、型別名稱以外的內容與 traceback 鏈都不帶出」 | 成立：向外的是 `CoverageError`，原因是模組的固定常數，沒有值，兩個欄位為 `None` |
| CL-RTE-1 第 3 項 | 列出的行程的軌跡或點讀取失敗「是錯誤，不是 `null`，也不略過」 | 成立 |
| R-26-1 | 同上；不限制點型別；模組說明中「所有失敗都是 `CoverageError`、訊息只有固定原因」的保證維持並成立 | 成立 |
| CL-RTE-3 | `routes` 只對呼叫者協定向它呈現的結果與例外負責 | 不作為豁免的依據：這裡的例外確實已呈現給 `coverage`（R2 這一點正確）。本人的判斷不依賴 CL-RTE-3 |
| FA ruling §3.3 結果 1 | 型別恰為 `CoverageError`；reason 是「本模組為該階段決定的固定原因（與一般例外在同一階段轉換時相同，不取自呼叫者的例外）」；不含值；兩個 chain 欄位為 `None`；不得以例外的型別、reason 與屬性判斷來源 | 型別、值、chain：成立。reason 不取自呼叫者的例外，也不隨例外的型別、reason、屬性改變（同一個物件上三種例外得到相同的 reason）：成立。但它與「同一個 getter 不改變結構時」的 reason 不同——**R2 的讀法下不成立，另一種讀法下成立** |
| FA ruling §3.3 結果 2 | `ERROR_CASES` 的 reason 與訊息不變 | 成立（真正沒有 `lat`／`lon` 的點仍是原訊息；完整 suite 通過） |

#### 3.3.3 為什麼不是 blocking（治理 §4.2、§4.3）

1. **Design Authority 寫定的契約沒有 reason 的分類表。** CL-RTE-1 自述是「DD-RTE-3 的讀法」「不是新的 requirement」（`decision-20261119-issue26-qda.md` §2.2 第 4、5 點）：它保護的是值不離開模組、失敗是錯誤而不是 `null`。「固定原因」在條文中與「不含任何值的說明」並列，規定的是內容，不是哪一個代碼。本人在三份 DA record 與 `derivation-spec-rte.md` 中搜尋：`invalid_point`、`invalid_track` 這兩個名稱沒有出現；「同一階段的固定原因」只出現在 `decision-20261119-issue26-qda3.md` §3 第 2 項與 R-26-8 (c)，對象是 `tracks` 的查鍵（該階段沒有另一個相鄰的驗證 reason）。§6.3 AC(6) 也沒有「點沒有 `lat`／`lon`」這一項。「缺欄位是 `invalid_point`、getter 失敗是 `invalid_track`」的分界是 Executor 的實作分類，由 cycle 2 R1 §2.3 的 required fix 要求保留與區分；它的邊界（什麼叫「根本沒有這個屬性」）沒有任何契約文字。
2. **FA ruling 不是 requirement 的來源。** FA 明寫「沒有新增 requirement、AC 或 invariant；cycle 2 的 Reviewer 依契約（不是依本 ruling）判定 subject」（§3.2 末段、§6），而且治理 §4.5 不允許以裁決隱性修改 requirement。§3.3 列舉的 closure 證據（入口 × 例外種類的 regression、突變、對照）在 subject 中都存在並通過。結果 1 括號內的一句有兩種讀法；較嚴的讀法（任何 getter 例外都必須回報為讀取階段的 reason，即使物件在結構上已經沒有或從來沒有靜態可見的屬性）超出 CL-RTE-1 的文字。把它當作 blocking 的依據，等於由 Reviewer 補寫 requirement（治理 §4.2）。
3. **FA §3.5 界定的 root cause 在這條路徑上不存在。** 該節的定義是呼叫者例外的「內容（訊息、型別、屬性、chain、traceback）或呼叫者決定的 reason 離開模組，沒有依 CL-RTE-1 第 2 項轉為固定原因、不含值、兩個 chain 欄位為 `None` 的 `CoverageError`」。這裡向外的正是固定原因、不含值、兩個欄位為 `None` 的 `CoverageError`；reason 是模組自己的常數，不取自呼叫者的例外物件。cycle 1 的 A4 是呼叫者把 reason 字串與含值的 detail 放在自己的例外裡帶出來，機制不同。
4. **沒有 operating scope 內的實質風險。** 沒有值外洩；結果是 fail-closed 的錯誤。`src/` 中沒有任何程式依 `CoverageError.reason` 分支（本人 `grep`：`routes/__init__.py` 只匯出型別；`rebuild.py` 尚未存在）。觸發條件是會改變自身類別結構的 getter，或以 C 層轉送屬性讀取的代理物件再加上失敗的 getter；產品流程的軌跡點預期是 G-ING 的 `TrackPoint`（TI-RTE-ING-1），本票的三種點型別對照都正常。受影響的只有錯誤訊息的診斷標籤：「every track point needs lat and lon」對一個 getter 剛失敗的點不夠精確。
5. **與 cycle 2 R1 §2.2 的區別。** R1 的案例是一般的 Python 物件就會遇到的（property 內部碰到缺少的屬性而拋出 `AttributeError`），而且結果隨例外的**型別**改變——FA 結果 1 明文列出的禁止事項。那個機制已移除（第 3.2 節）。剩下的行為不隨例外的任何性質改變。
6. **治理的適用。** §4.3：blocking 必須依 accepted contract 或宣告 operating scope 內的具體實質風險，不得以偏好創造需求；Medium 依風險與契約影響分類。§4.2：契約語義不足是 routing signal，不是對 implementation 的 blocking finding。本人依這兩條把這一項改判為 Low／non-blocking，並把語義問題交給 Design Authority。

R2 的事實、重現與「CL-RTE-3 沒有豁免這條路徑」的說法都正確；本人不同意的只有契約依據與由此而來的分類。

#### 3.3.4 Q-DA-26-4（required authority = Design Authority）

編號接續 Q-DA-26-2（FA 保留給計數引數）與 Q-DA-26-3（CL-RTE-3）。這是 routing signal，**不是 implementation blocking finding**。

需要 DA 寫定的具體界線：

1. CL-RTE-1 第 2 項的「固定原因」，是否要求呼叫者點物件在讀取 `lat`／`lon` 時拋出的 `Exception` 一律回報為**該讀取階段的 reason**（目前的 `invalid_track`／`invalid_route`），而不得落入本模組的缺欄位驗證（`invalid_point`）；還是任何型別恰為 `CoverageError`、原因固定、不含值、沒有 chain 的錯誤都已滿足。
2. 若要求前者：「點根本沒有 `lat`／`lon`」（R1 §2.3 要求保留的 `ERROR_CASES` 訊息）如何定義——依讀取之前的結構、讀取之後的結構，或依協定（`getattr` 的 `AttributeError`）。本人的觀測供 DA 參考：依協定判斷就是 cycle 2 R1 §2.2 已判為不可的型別判斷；依結構判斷對以 C 層轉送屬性讀取的型別（`weakref.proxy` 等）無法由靜態查找分辨「沒有」與「getter 失敗」。CL-RTE-3 的 record 對 mapping 的同類問題寫過「依賴實作細節而不是協定……不是可驗證的保證」。
3. 模組說明 `coverage.py:53`～`:55` 的一句（「an exception raised while reading an attribute the point does define is a read failure of the track」）是否需要改寫，以及寫成什麼（第 7 節 N-1）。

本人對第 1 點的讀法是後者（第 3.3.3 節），但契約語義的定論屬 Design Authority（治理 §2.4），本 record 不代為寫定。DA 若以 clarification 寫定前者，R2 的 required fix 才成為契約要求；之後的路徑由 DA 的 record 與 Orchestrator 依治理 §4.5、orch-default 決定，本 record 不預判，也不授權任何 correction 或 cycle。

### 3.4 小結

R1-26-01 中主張契約違反的兩個機制（帶值的 chain、依例外型別決定 reason）都已解決。R2 的剩餘項目事實成立，但沒有契約條款或實質風險支持 blocking；改判 Low／non-blocking，語義問題交 DA。**沒有未解的 blocking finding。**

## 4. CL-RTE-2、CL-RTE-3 是否滿足

| 項目 | 判斷與證據 |
| --- | --- |
| CL-RTE-2／R-26-4（算法不改） | **滿足。** `_cumulative`、`_sample_leg`、`_NearIndex`、`_counted`、`SAMPLE_STEP_M`、`NEAR_M`、`MIN_RUN`、`LEG_DIRECTIONS`、`CoverageError`、`RouteCoverage` 的 AST 與 `e772d3f` 完全相同；RS-6 的算式只是移到 `_share_pct`（`:157`～`:159`）。本人另寫的參考實作（RS-3 逐段線性掃描、RS-4 逐軌跡點 `haversine_m` 全掃描、RS-5、RS-6）對 60 組合成幾何 × 單向／反向／來回＝180 次比較，0 不符（20 個不同的值）；同時把列出的軌跡反轉、`trip_ids` 換序（U-1）再比較 180 次，0 不符 |
| CL-RTE-2／R-26-5～R-26-7（條件測試、已知限制、用語） | **滿足（延續）。** cycle 2 R1 已逐條核對；`e772d3f` 之後測試檔只有新增，本人確認 `git diff --diff-filter=MD 817f155..HEAD -- tests` 沒有輸出；模組說明 `:32`～`:44` 的 U-1 與四項已知限制仍在；完整 suite 通過。本人沒有逐條重審 R-26-5 (a)～(g)（NV-4） |
| CL-RTE-3 第 2 項／R-26-8 (a)(b) | **滿足。** 繼承 `Mapping`、沒有覆寫 `__contains__`，`__getitem__` 拋出含合成值的 `KeyError`／`KeyCov(CoverageError, KeyError)`：一般與外層 `except` 共 4 例都回傳 `RouteCoverage(None, None, 11)`，與空 mapping 的結果相同，沒有例外 |
| R-26-8 (c) | **滿足。** `__contains__` 拋出 `ValueError`：2 例都是乾淨的 `invalid_tracks`，沒有 chain |
| R-26-8 (d) | **滿足。** `__contains__` 回傳 True、`__getitem__` 拋出 `KeyError`／`KeyCov`：4 例都是乾淨的 `invalid_tracks`，不是 `null` |
| CL-RTE-3 第 4 項／R-26-9 | **滿足。** 模組說明 `:58`～`:59` 只寫以 `trip_id in tracks` 為準、呼叫者 mapping 內部處理掉的例外不可觀察；沒有宣稱能偵測。`_lookup`（`:280`～`:284`）只用 `in` 與 `[]` |
| R-26-10 | worklog §12.4、§12.6、§12.9 有 CL-RTE-3 的引用、C-26-9「已裁決」與測試對照；§12.7 的 pytest 輸出與本人重跑的數字相同（4411 passed） |

## 5. 本人執行的檢查與結果

所有指令的 cwd 都是受審 worktree，interpreter 是 worktree 內的 `.venv/Scripts/python.exe`（Python 3.11.2）。探測都以 stdin（`python -B -X utf8 - <<'EOF'`）在記憶體內執行，設 `PYTHONDONTWRITEBYTECODE=1`、`PYTHONPATH=src`，只匯入 `src/moto_copilot` 與 `tests/test_routes_coverage.py` 的合成 helper；沒有在 worktree 新增任何檔案。合成字串為 `ALT_SYNTH_0.0456789`、`ALT_AMBIENT_0.0567891`；路線與軌跡沿用測試檔的 `GOOD_ROUTE`、`GOOD_TRACK`、`at`、`xs`（赤道附近由公式產生的位置）。

### 5.1 Subject 與完整測試

| 指令／檢查 | 結果 |
| --- | --- |
| `git rev-parse HEAD`；`git status --short`（檢查前、後）；`git diff --exit-code`；`git diff --cached --exit-code` | `e6e0de2c7bd18f55f402169c6e7b9c7ff994614e`；前後都只有 `?? docs/governance/records/audit/issue-26-c2-r2.md`；沒有 tracked 或 staged 的變更 |
| `sha256sum` R2 record（worktree 與主 checkout）、Issue 原文檔 | `a978c8db…ae3d`（兩份相同）；`93a51528…d1fc` |
| `git show HEAD:<path> \| sha256sum`：cycle 2 R1 record、`decision-20261119-issue26-qda3.md`、FA ruling | `4e3368a4…9574`、`6511d59f…4d73`、`1a28c1d7…dbd9`，與 run record 事件 85、87、88 所記相同（worktree 的工作檔因 checkout 的換行轉換而 hash 不同，內容相同） |
| `git diff --stat 9ee65fd..HEAD -- src tests experiments`；`git diff --name-only dba8937..HEAD` | `coverage.py` +73／−5、`tests/test_routes_coverage.py` +268／−0；`dba8937` 之後只有 run record 與 worklog |
| `git diff --name-only 817f155..HEAD -- <contracts、ingest、pace、routing、routes/catalog.py、routes/segmenting.py、experiments、DESIGN.md、README.md、docs/spec、docs/ui、prototype>`；`git diff --name-only --diff-filter=MD 817f155..HEAD -- tests`；`git diff --name-only 817f155..HEAD -- src tests experiments` | 前兩者沒有輸出；第三者只有 `routes/__init__.py`、`routes/coverage.py`、`tests/test_routes_coverage.py` |
| **`PYTHONDONTWRITEBYTECODE=1 PYTEST_DEBUG_TEMPROOT=.venv/tmp .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -rxXs`** | **exit 0；`4411 passed in 212.18s (0:03:32)`**；輸出結尾沒有 xfail／xpass／skip 的摘要列 |
| `grep -c "xfail\|skipif\|pytest.skip\|mark.skip\|unittest.skip" tests/test_routes_coverage.py` | 0 |
| `git ls-files` 在管線內比對（只印數量） | 追蹤中的檔案 300 個；`.env`、`*.gpx`、`*.fit`、`*.key`、`data/` 下的路徑：0 |
| `coverage.py`：HEAD blob 的 SHA-256（LF）；工作檔正規化換行後與 blob 比較；與 `dba8937` 的 blob 比較 | `e417147a3c1b059386e6e9a99adcddf6c6b9ad23ba318dcafdb196d684a33a77`（等於 worklog §12.5 與 R2 所記）；相同；相同 |
| `grep -rn "CoverageError\|invalid_point\|invalid_track\|INVALID_POINT\|INVALID_TRACK\b" src/ --include=*.py`（排除 `coverage.py`） | 只有 `routes/__init__.py` 的匯出與 `segmenting.py` 自己的 `SegmentingError`；沒有程式依 `CoverageError.reason` 分支 |

### 5.2 R2 反例的重現與變體

原始輸出（節錄）：

```text
remove_descriptor= False cases= 24 surface_violations= 0
    ('route', 'invalid_route', 'invalid_route: the route could not be read') 12
    ('track', 'invalid_track', 'invalid_track: a listed track could not be read') 12
remove_descriptor= True cases= 24 surface_violations= 0
    ('route', 'invalid_point', 'invalid_point: every route point needs lat and lon') 12
    ('track', 'invalid_point', 'invalid_point: every track point needs lat and lon') 12
```

24＝{track, route} × {lat, lon} × {`ValueError`, `AttributeError`, `AttrCov`} × {一般, 外層 `except`}；每例建立新的類別。`surface_violations` 計算的是：型別不恰為 `CoverageError`、`str`／`repr`／完整 traceback／`vars`／`args` 含任一合成值或 `caller_reason`、`__cause__` 或 `__context__` 不是 `None`、`__suppress_context__` 不是 `False`、實例屬性不只有 `reason`。

```text
weakref.proxy to a point whose lat getter raises ValueError, outer= False -> type=CoverageError exact=True msg='invalid_point: every track point needs lat and lon' leak=False cause_none=True ctx_none=True suppress=False
weakref.proxy to a point whose lat getter raises ValueError, outer= True  -> （同上）
control: same point without proxy -> type=CoverageError exact=True msg='invalid_track: a listed track could not be read' leak=False cause_none=True ctx_none=True suppress=False
control: live proxies to good points -> RETURNED RouteCoverage(ridden_share_pct=100, n_counted=11, n_samples=11)
dead weakref.proxy (ReferenceError on read) -> type=CoverageError exact=True msg='invalid_point: every track point needs lat and lon' leak=False cause_none=True ctx_none=True suppress=False
class-swap variant (getter reassigns __class__ then raises) -> type=CoverageError exact=True msg='invalid_point: every track point needs lat and lon' leak=False cause_none=True ctx_none=True suppress=False
self-removing, outer except -> （同上，invalid_point，乾淨）
self-removing BaseException passes through: KeyboardInterrupt
```

### 5.3 §2.1、CL-RTE-3 的探測

- 外層 `except` 中：入口 `lat`、`tracks_getitem`、`trip_ids_iteration`、`route_point`、`coordinate_class`、`tracks_key_equality` × 測試檔的 6 種 `RAISE_KINDS`＝36 例，0 例不符；`share_pct` 的 `ClassRaises`／`NotAnIntClassRaises` × 兩個位置＝4 例，都是乾淨的 `invalid_counts`；本模組自己的 `invalid_point`（tuple 點）在外層 `except` 中沒有 chain。
- CL-RTE-3：第 4 節表中的 10 例（(a)(b) 4 例與空 mapping 相同；(c) 2 例；(d) 4 例）。

### 5.4 CL-RTE-2 的差分

第 4 節第一列：種子 261120，leg 長 150.5～3099 m，路線點距 10／37／50 m，軌跡偏移 0～200 m、點距 10～120 m、部分案例另加一條垂直橫越的第二趟列出行程；180＋180 次比較，0 不符。AST 比較以 `git show e772d3f:` 與 `git show HEAD:` 的 `ast.dump` 進行。

## 6. H-2、H-3 的最低核對（高風險 decision 第 5 節）

- **H-2。** 追蹤中的禁止路徑 0 個。本人讀過的測試資料與本 record 的資料都由公式或捏造的字串產生（`at`／`xs`、`fake-*` 行程代號、`0.0123456`、`0.0234567`、`ALT_SYNTH_*`、`ALT_AMBIENT_*`），沒有真實軌跡或位置。`coverage.py` 沒有檔案、網路或 log 的路徑；成功與 `null` 的回傳只有三個計數欄位。例外路徑：cycle 1、cycle 2 R1 指出的帶值路徑（型別放行、未保護的計數、外層 context）都已移除，本人沒有找到值或 chain 離開模組的路徑（含第 3.3.1 節的 29 例與 24 例對照）。隱私裁切與錨點代換不在本票範圍，本票沒有改動。**沒有 finding 主張私有資料已實際外洩。**
- **H-3。** 本 record 的每一項結果都對應到第 5 節本人實際執行的指令；沒有執行的項目列在第 8 節。沒有執行 `experiments/` 下任何腳本，沒有把任何結果稱為 E1 Lite 或 E2 的結果；合成資料上的數字不代表真實路線上的表現。模組說明沒有把反向相同或「同一條路就是 100」寫成一般性質，沒有宣稱能偵測呼叫者 mapping 內部吞掉的失敗；100 m、50 m、3 點仍寫為沒有以真實資料核對的 MVP 設定。worklog §12.8、§12.10 沒有宣告 R1-26-01 已解決。模組說明與 worklog 對「屬性讀取失敗的分類」的描述在第 3.3.1 節的情形不精確（N-1）；它不是實驗結果、gate 狀態或高風險 decision §3.3 第 4 項所列主題的宣稱。

## 7. Non-blocking 項目與 disposition

| ID | 內容 | Severity | Owner／disposition |
| --- | --- | --- | --- |
| N-1 | 第 3.3 節：`_attribute` 在 getter 拋例外**之後**才看結構；getter 改變了自身類別的結構，或點是以 C 層轉送屬性讀取的代理物件（`weakref.proxy`）時，getter 的失敗被歸為 `invalid_point`。模組說明 `coverage.py:53`～`:55` 的一句，以及 worklog §12.3（「否則原例外繼續傳給 `_call`」所隱含的完整性）、§12.8 E-6 H-2（「呼叫者的物件拋出的任何 `Exception` 都在 `_call` 中被取代」）在這些情形不精確：例外是在 `_attribute` 內被捨棄，之後由本模組的驗證報錯。向外的錯誤仍然乾淨 | Low／non-blocking | Owner：Issue #26 Executor。不延長本 cycle、不阻擋 audit closure。worklog 結案更新時記載這項限制（record-only）；是否修改程式或模組說明、寫成什麼，隨 Q-DA-26-4 的 DA record 決定，在那之前不是新工作（治理 §1.2） |
| C-26-10、C-26-11 | R2 已處置（接受／維持），不是剩餘的 blocking；本人沒有不同的證據，不另作判斷 | — | 依 R2 record 第 3 節 |

## 8. NOT VERIFIED

| ID | 項目與原因 | Required authority／處置 |
| --- | --- | --- |
| NV-1 | 本次 Alternate dispatch 的全程實際 model、effort 與 `agentType`。run record 第 6 節在本人寫 record 時止於事件 90；本人不讀取自己的 transcript | **派工者（Orchestrator）**：依 Bindings 第 3.6 節核對並記入本次事件。核對完成前，本 record 的 binding 不視為已通過 |
| NV-2 | Executor 與 Primary 的 binding 證據本身（subagent transcript、Codex rollout）。本人只讀了 run record 中派工者的核對紀錄；`~/.codex/` 依禁令不讀 | 派工者已記載；本 record 只引用 |
| NV-3 | 真實裁切軌跡與真實路線上的 `ridden_share_pct`、真實規模的效能、真實隱私裁切品質（NV-RTE-2）；將來的呼叫端（G-ING 提供軌跡的程式、RTE-4）實際傳入什麼型別的點、是否依 `reason` 分支。沒有 RB-7 授權，本人沒有讀取任何私有資料；呼叫端尚未實作 | **acceptor**（RB-7）；各下游 Ticket 的 owner。本票不以此為 gate |
| NV-4 | AC(1)～AC(8)、R-26-5 (a)～(g)、E-1～E-7 的逐條重新審查。Alternate Review 不重跑完整 R1；本人只確認完整 suite 通過與第 4、5 節所列項目 | 不需要（cycle 2 R1、R2 的範圍） |
| NV-5 | R2 的 264＋16＋10 例矩陣、15 種突變與 Executor 的 99 種突變的原始執行。本人以完整 suite 中對應的參數化測試與第 5 節自己的探測核對，沒有重跑突變 | 不需要；如要核對原始紀錄，由派工者處理 |
| NV-6 | 只在 Python 3.11.2 執行。`inspect.getattr_static`、`weakref.proxy` 的屬性轉送與「在 handler 內重新拋出同一個例外不設定 `__context__`」在其他版本的行為沒有實測 | — |
| NV-7 | GitHub 上 Issue #26 的即時內容。依禁令不連網；只核對了派工附的原文檔 hash | 派工者 |

## 9. 後續與 required authority

- **R1-26-01**：帶值的 chain（cycle 2 R1 §2.1）與依例外型別決定 reason（§2.2）已解決。R2 的剩餘項目改判 Low／non-blocking（N-1）。沒有未解的 blocking，依治理 §4.4 本次 Alternate Review 的結論是 audit closure；不進 Final Adjudication，FA ruling §3.5 的 progress limit 因此沒有被觸發。本 record 不是 Final Adjudication，沒有覆寫或撤銷 R2 的 record；R2 與本人的分類各自保留在自己的 record（治理 §4.6）。
- **Q-DA-26-4**（第 3.3.4 節）：**required authority = Design Authority**。由 Orchestrator 依治理 §2.4 route（DA-first）。依 orch-default §7 P6，已 route 的 design question 須有 decision record；#26 的結案由 Orchestrator 依 §7 的 predicates 判定，audit closure 不豁免治理 §3.8 的其他完成條件。DA 若寫定較嚴的讀法，之後的工作與 cycle 起點依 DA 的 record 與治理 §4.5；本 record 不授權任何 correction 或新的 cycle。
- **N-1**：owner Issue #26 Executor；disposition 見第 7 節。
- **CL-RTE-2、CL-RTE-3、cycle 2 R1 §2.1**：已滿足，沒有剩餘問題。
- 不需要 acceptor：沒有實際外洩的主張，沒有改變 accepted 語義的提議，沒有超出 OC-1 boundary 的事項。RB-7 與 NV-RTE-2 維持原狀。
- 本 record 不是 Spec Integration Audit、phase acceptance 或 release authorization；RTE-4（#27）與 SPEC-RTE 的 SIA 不在本次範圍。

本次沒有讀取、列出或搜尋 `data/`（含 `data/private/`）、任何私人 GPX 或保留行程；沒有使用 `git status --ignored`；沒有從 repo root 搜尋；沒有讀 `.env`、`~/.codex/` 或任何憑證；沒有執行 `experiments/` 下任何腳本；沒有網路或 GitHub 請求；沒有修改、stage 或 commit 任何檔案。唯一寫入的檔案是本 record。

VERDICT: CLOSURE
