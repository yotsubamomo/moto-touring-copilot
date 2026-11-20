# Issue #28 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-CON v1（`derivation-spec-con.md` §3、§4、§6.0、§6.1、§7、§8；含其引用的 SPEC-VAL §4.3）及 SPEC-PLN 的共用 Run 4 boundary（§3、§4.10、§5、§9.2、§12）→ Issue #28（CON-1） |
| Subject BASE | `5edf511be9a299fa665b78e2ac33db3da393e7ae` |
| Subject HEAD | detached HEAD `052ebbc361266e489ed4e310ad3b29dc1ef072df`；implementation `9061fc09e51198625a5cdc7289df63fb5f4be085`；HEAD 只新增 worklog |
| Audit kind | **Ticket independent audit，R1，cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex；Bindings m3 O-6） |
| 日期與工作位置 | 2026-11-20；本次專用 worktree `C:/Users/yotsu/AppData/Local/Temp/cx28r1` |
| Run records | `docs/governance/records/run/run-20261120-oc1-run4.md` 是本票的 run；派工亦指定閱讀的 `run-20261118-oc1-run3.md` 是前置 run，不能代替本票的 dispatch evidence |

## 1. Assurance：independence 與 model diversity 分開記載

### (a) 四項 independence properties

| Property | 本次的滿足方式與證據界線 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，未繼承 Executor 對話；派工指定契約、subject 與入口，沒有預設結論。自行讀原始文件、全部新增程式與測試、git 歷史及 diff；worklog 的結論僅作待核對主張。 |
| Verifiable binding | 採 Bindings §3.3 O-6 的機制，由 **dispatcher** 核對本次全部 rollout 的 model／effort／sandbox、存取紀錄、session、turn 數與本 record SHA-256，記在 **Run 4 §6 本次「#28 cycle 1 R1 dispatch／return」事件**，採用時引用該事件。**此 HEAD 的 run record 尚未包含這個事件，不能提供不存在的編號或宣稱已核對。** 快照的最後事件是 §6 **事件 3**（`run-20261120-oc1-run4.md:88`，建立 Issues 與 #28 READY），它不是 Executor 或 R1 dispatch。見 NV-28-BIND。 |
| Autonomous access | 自主在本 worktree 讀取契約、實作、測試與 git；以 PATH 上的 `python` 執行兩個指定全套測試及獨立記憶體 probe。沒有受限於 Executor 的檔案摘要；未讀、列出或搜尋 `data/`、憑證或其他 checkout，未呼叫任何網路／API，未另外啟動 `experiments/` 腳本。 |
| Self-written record | 本 record 由本次 Codex 自己新增；沒有委派、沒有修改實作／測試／其他紀錄、沒有 stage／commit。Dispatcher 只能依 O-6 原樣回收、比對 SHA-256 與核對唯一新增檔案。 |

四項 properties 的執行方式如上；**binding 的可觀察核對尚須 dispatcher 回收後完成，不能以本段自述取代**。本 record 不宣告 Ticket closure、Spec acceptance 或 release gate 成立。

### (b) 實際模型與可觀察證據

- **Executor**：worklog §2（`issue-28.md:21`、`:23`）自述 `gov-executor`、agentId `a5055afc15f0c91a7`、`claude-opus-5-5`／`high`，82 則僅為實作 commit 前的自我觀測，並明說不是 dispatcher 核對。本 HEAD 的 Run 4 **尚無 #28 Executor 全程 binding 核對事件**，所以其實際模型的 dispatcher evidence 為 NOT VERIFIED；不把 mapping 設定或自述冒充實際核對。
- **Primary**：本次為 Codex。Bindings 的 qualification／固定 mapping 是 `gpt-6.1-sol`／`high`／`workspace-write`；**這是應符合的 mapping，不是本 reviewer 自行證實的 runtime 組合**。實際組合由上述本次 Run 4 dispatch／return 事件承載，見 NV-28-BIND。
- **no model diversity claim**。Bindings §5 未宣告 diversity 關係；在缺少本次 dispatcher runtime 證據時也不推論模型差異。

## 2. Finding

### R1-28-01 — 公開固定表的缺鍵例外回顯輸入值

- **Severity：Medium；blocking。**
- **契約依據**：SPEC-CON §4.2 **DD-CON-2**（`derivation-spec-con.md:91`）要求錯誤訊息只寫欄位路徑與規則名稱，不回顯值；CON-1 範圍明列 DD-CON-1～3（同檔 `:222`）。這項限制沒有排除公開固定表的查表錯誤。
- **程式證據**：`tables.py:38`、`:80` 直接公開 `MappingProxyType(dict)`；`plan/__init__.py:29`、`:34` 匯入且 `:54`、`:59` 明列公開名稱 `GUIDANCE`、`REASON_CODES`。缺鍵時原生 `KeyError` 保留整個鍵值。新增測試自己也直接查表（`tests/test_plan_con1.py:213`），只檢查例外種類，沒有檢查其訊息；`:685` 的不回顯測試只覆蓋 helper 等函式。
- **Reviewer 實際重現**：在本 worktree 以 `python -`，先將 `Path.cwd() / 'src'` 加入 `sys.path`，匯入 `from moto_copilot import plan`，分別呼叫：

  ```python
  plan.reason_code_entry("SYNTHETIC_SENTINEL_7731")
  plan.REASON_CODES["SYNTHETIC_SENTINEL_7731"]
  plan.guidance(9, "SYNTHETIC_SENTINEL_7731")
  plan.GUIDANCE[9, "SYNTHETIC_SENTINEL_7731"]
  ```

  捕捉例外後印出種類、`str(e)` 及是否含 sentinel，輸出：

  ```text
  reason_code_entry ValueError reason_code is not in TB-2 echo= False
  REASON_CODES direct index KeyError 'SYNTHETIC_SENTINEL_7731' echo= True
  guidance ValueError (rule_id, reason_class) is not in TB-3 echo= False
  GUIDANCE direct index KeyError (9, 'SYNTHETIC_SENTINEL_7731') echo= True
  ```

- **影響與分類理由**：helper 的清理不能涵蓋已公開、且已有直接索引測試的表。這是 DD-CON-2 的具體違反，故為 blocking；沒有默默將未知輸入判成 PASS，也沒有主張真實私有資料已外洩。全部重現值均為合成 sentinel。
- **Required fix／owner**：由 **#28 Executor** 在已授權的 CON-1 模組與新測試內修正公開查表的缺鍵錯誤，使訊息不含輸入鍵；保留固定列內容、唯讀性及表外輸入明確錯誤的行為。檢查同一種公開 mapping 的其他查表路徑，補直接索引的 sentinel 不回顯回歸案例，並重跑適用測試。Reviewer 不指定額外產品行為或要求修改 FM-6／既有檔案。

**Non-blocking findings：無。** Concerns 的處置列在第 6 節；NOT VERIFIED 項目列在第 7 節，兩者不冒充已確認的 implementation defect。

## 3. 範圍、契約鏈與版本檢查

已閱讀 root `CLAUDE.md`、Bindings m3（含 O-6 qualification、§3.6／§3.7、§5）、`.claude/agents/gov-primary-reviewer.md`、生效治理本文 §2.2／§2.3／§2.4、§3.8、§4.1～§4.7、impl-default v2 §6／§7、orch-default v2.2 §6／§7；並閱讀 OC-1、SPEC-CON 全部適用段落、SPEC-PLN 共用 boundary、SPEC-VAL §4.3、兩份 run records 的相關事件與狀態、高風險 §5、E1 freeze preparation §1.2、PD-5 model decision、DESIGN 的 NFR／規則／ETA 限制、SPEC-001 §2、§5、§6 與相關欄位／S 編號、SPEC-RESOLUTION 的相關限制、U-5、既有 contracts 常數及 package 匯入來源。

| 指令／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse 5edf511`、`git log --oneline 5edf511..052ebbc`、`git log -2 --format=fuller` | 與檔首 subject 一致；只有 `9061fc0` implementation 與 `052ebbc` record-only 兩個 commits。 |
| `git diff 5edf511..052ebbc`（完整 diff 由本機 subprocess 讀入記憶體，另逐檔閱讀內容） | 1885 行 diff；四個新的 plan 模組、新測試與 worklog；沒有額外產品變更。 |
| `git diff --stat 5edf511..052ebbc`、`--name-status`、`--numstat` | **6 files changed, 1849 insertions(+)**；六個狀態全為 `A`：worklog 290、`__init__.py` 79、`display.py` 108、`tables.py` 158、`texts.py` 320、test 894 行。 |
| `git diff --diff-filter=MDTR --name-status 5edf511..052ebbc` | 空；沒有修改、刪除、型別變更或重新命名既有檔案；既有測試與 conftest 均未改。 |
| `git diff --stat 9061fc0..052ebbc` | 只有本票 worklog，290 行新增。E-5 worklog 引用 implementation subject 的證據因此仍涵蓋同一產品狀態。 |
| `git diff --check 5edf511..052ebbc` | exit 0。 |
| 重建 Issue body：取 SPEC-CON §6.0＋§6.1 原文，附其規定的 Spec 引用（commit `284e33b`），UTF-8 SHA-256，無尾端換行 | **`abe8a999098fa9a5aadc1aa72dfb513a4b8ee5e6e626206e8595c9d9d32189ba`**，與派工提供的逐字 Issue body 及 Run 4 §4 相同。未呼叫 GitHub。 |

### FM-6 與禁改範圍

自己執行以下查詢，輸出全部為空：

```text
git diff --name-only 5edf511..052ebbc -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite
git diff --name-only 5edf511..052ebbc -- src/moto_copilot/routing src/moto_copilot/routes src/moto_copilot/validator experiments app DESIGN.md README.md docs/spec docs/ui prototype pyproject.toml tests/conftest.py
git diff --name-only 5edf511..052ebbc -- experiments/e1_lite/ANALYSIS_PLAN.md experiments/freeze
```

第一條比 FM-6 還嚴格（涵蓋整個 contracts）；確認 freeze preparation §1.2 的 **16 個 FM-6 檔與分析計畫均未變更**，也沒有在 ingest／pace／experiments/e1_lite 新增 Python 檔。所有狀態均為新增，其他 records 也沒有變更。DD-CON-3 的 `CONTRACT_VERSION = "0.3"` 未改，`PLAN_SCHEMA_VERSION = "0.2"` 正確。沒有執行凍結或正式 E1／E2。

## 4. Reviewer 自己執行的測試與檢查

所有指令都在本 worktree 執行，使用 PATH 上的 `python`；沒有直接以虛擬環境 executable 路徑啟動測試，也沒有改寫 `PYTEST_DEBUG_TEMPROOT`。環境 probe 顯示 `sys.executable` 在本 worktree 之內，`PYTEST_DEBUG_TEMPROOT` 也是本 worktree 的測試暫存目錄。

| 指令／檢查 | 結果 |
| --- | --- |
| `python -m pytest -q` | **5039 passed in 229.94s (0:03:49)**；exit 0。 |
| `python -m pytest -q -rxX` | **5039 passed in 222.91s (0:03:42)**；exit 0；無 xfail／xpass／skip 摘要。 |
| `rg -n 'xfail\|skipif\|pytest\\.skip\|pytest\\.mark\\.skip\|importorskip\|unittest\\.skip\|@skip' tests/`（實際使用 regex alternatives） | rg exit 1，零筆；另以 `python -` 對 tests 下 **32 個 Python 檔**逐一 AST 掃描 `xfail/skip/skipif/importorskip`，零筆。 |
| `python -`：獨立 AST／tokenize 掃描四個 `plan/*.py` 的 imports、字串常數、docstrings 與註解 | 實際 imports 僅自身模組、`__future__`、math、re、datetime、decimal、fractions、types、typing；沒有禁止的 project import、網路 client、logging 或 I/O 呼叫。禁用詞七項全部零命中。 |
| `python -`：獨立數值格點與錯誤 probe | **44005** 個數值案例通過：0～100 每 0.01 的 pct／pct1／liters、0～10000 秒 minutes、0～100000 公尺每 25 公尺的 km；依契約 Decimal half-up／floor 比對。另確認 UTC 時間及日期；**46** 個函式拒絕／sentinel 不回顯案例通過。 |
| `python -`：TB-2／TB-3 獨立核對 | 21 個原因代碼、11 組指引；全部 UNKNOWN 列每一允許分類都有指引；無 `R3_AREA_UNMAPPED`。 |
| `python -`：公開 mapping 的直接索引 probe | 找到 **R1-28-01**；兩個 helper 不回顯，兩個公開表的缺鍵 `KeyError` 回顯 sentinel。這是現有測試通過仍未保證的路徑。 |
| `python -`：完整 diff 的合成座標對與常見 API key 樣式掃描，並人工閱讀新增值的來源 | 兩類皆零命中；新測試的時間、數字、檢查點與名稱均為合成。未取得或輸出任何憑證。 |
| `git diff --quiet`、`git diff --cached --quiet`、`git status --short`（寫 record 前） | 兩個 diff exit 0，status 空；未 stage／commit。寫 record 後的最終狀態見第 8 節。 |

上述 `python -` 都是工具呼叫中提供的記憶體程式，沒有建立 probe／測試檔。檢查過程有三種工具層修正：最初一個唯讀摘錄的 shell 引號造成 SyntaxError；最初獨立 scanner 的 stdin 中文編碼造成 regex error，改以 Unicode escapes 後完整重跑通過；Issue hash 的初次 regex 抽到另一句以 Spec 開頭的引文，收窄為「Spec：」後才得到上述相同 hash。這些失敗不記為產品測試失敗或 PASS evidence。

## 5. 逐項 AC 與高風險最低核對

下表的 PASS 僅指該列已核對的 AC；**不覆蓋 R1-28-01 的 DD-CON-2 違反**。

| 項目 | 實作／原文與測試 evidence | 判定 |
| --- | --- | --- |
| AC(1)：TB-1、TB-3、SPEC-001 §5.5 每則文字逐字 | 原文 §5.1（SPEC-001:551）、§5.3（:604）、§5.5（:643）；測試從文件抽取原文，僅將 Markdown placeholder 的反引號移除。已檢視 parser 的切節與逐列比對：5 個分類、11 組指引、14 則說明、7 組 route-error message/actions、休息的 4 模板＋2 選項列全部對應。測試 `test_tb1_reason_classes_equal_spec_5_1_in_order`、`test_tb3_guidance_table_equals_spec_5_3`、`test_manual_check_suffix_equals_spec_5_3`、三個 `test_5_5_*`（test:108、:123、:129、:140、:158、:172）。worklog D-17 寫明讀文件方式。 | PASS |
| AC(2)：TB-2 | `tables.py:38` 的 21 列逐列等於 §5.2 的 22 列扣除草案代碼；規則編號、結果與分類正確。包括 R1 dusk 的兩分類、R4_NO_SOURCE 為 UNKNOWN、規則 5 僅 PASS／FAIL。test:195、:207、:217、:222、:227、:245、:253 檢查表外拒絕、分類覆蓋及唯讀性。直接索引也是錯誤，但訊息另違反 DD-CON-2。 | PASS（錯誤回顯另列 finding） |
| AC(3)：guidance | `tables.py:98` 正確回傳全部 11 組；其他 52 組拒絕，bool／錯型別拒絕，沒有預設指引。test:272、:277、:294。Suffix 原文精確、未混入 guidance。 | PASS |
| AC(4)：TX 與欄位 | SPEC-CON §4.4(b) 每列都有檢查（test:324、:331）；options、Conflict labels、STEP、CHG、CPLABEL、ALT、EXPL（test:337、:352、:360、:372、:390、:396）及全部 SPEC-VAL §4.3 TX-REASON／變體（test:432、:443）均逐字、具名欄位一致。test:484、:498、:523 檢查 format、反引號／空白與公開常數全集；沒有以合成輸入替代原文。 | PASS |
| AC(5)：DF-1～DF-7 | `display.py:45` 起各函式與 DF 定義相符。時間轉 +08:00 並截秒、naive 拒絕、minutes floor、2.5→3／2.45→2／2.45→2.5、12345→12.3／12350→12.4、liters 一位、真實日期 YYYY-MM-DD；NaN／±inf／bool／非數／負分鐘拒絕。test:588、:596、:618、:637、:646、:656、:666、:678；補充格點 probe 通過。 | PASS |
| AC(6)：AST／imports／I/O | 檢視 test:712 起 checker，包括其自測（:762）、四模組掃描（:808、:815）、無額外 subpackage（:819）、fresh-interpreter 禁止模組檢查（:829）。逐讀實際 import 與呼叫，沒有開檔／寫檔／logging／HTTP／LLM，沒有 dynamic-import 繞過。 | PASS |
| AC(7) 與 E-7 | test:877 的 scanner 自測、:887 四檔掃描、:892 確認原文沒有禁詞；獨立 AST＋comments 掃描同樣零命中。人工檢查不限於七詞：ETA 是保守估計，雨量提醒未冒充官方警報，沒有導航比較、折返門檻已驗證或資料只留本機的宣稱；國道文字保留「這不是道路主管機關的驗證」。worklog 以否定句／測試樣本引述禁詞，未將合成結果寫成產品表現。 | PASS |
| TB-4～TB-7、DD-CON-3 與公開匯出 | 五種 source-time 對應、local_config version、7 evidence IDs、標籤、0.2／15／2 均對契約；test:531、:544、:556、:569、:576。原 contracts 不變。 | PASS |

**E-1～E-6 evidence sufficiency**：worklog 有完整全套輸出、逐 AC 對測試映射、合成資料與無網路說明、diff stats 及高風險 self-verification；本次以獨立重跑、原文比對、diff 與程式閱讀重新核對。S4／S5 在本票僅涵蓋其依賴的代碼／分類／指引表；S1～S10、S16 的 Schema／交叉檢查屬 CON-2，不在此宣告已驗收。

**H-3（高風險 decision §5）**：新增程式沒有取得保留行程的路徑，沒有資料／檔案 I/O 或連網；結果及狀態文字是契約固定文字，選用與數值填入排除在本票之外。兩次實跑的測試才列為本次證據；Executor mutation 原始 evidence 未取得，見 NV-28-MUT。沒有將此次合成測試、Spike 或固定模板中「能追溯」的文字，記為 E1／E2 結果或產品正確性。

**H-4（高風險 decision §5）**：缺來源、涵蓋外、服務失敗、上游 UNKNOWN 的分類完整且與表一致；表外代碼／組合及不合格格式都明確錯誤，沒有預設 PASS。固定表不可就地改寫。缺漏／失敗／逾時的實際規則判定、Planner 改寫狀態防護、規則 5 失敗不顯示狀態、路線訊號矛盾拒用的整合行為分屬 CON-2／SPEC-VAL／SPEC-PLN／既有 routing，本票不實作也不冒充驗證；本次全套回歸通過不等於未實作的下游已完成。另有 R1-28-01 的錯誤訊息缺口必須修正。

## 6. Executor concerns C-1～C-5 的獨立處置

| Concern | 判斷、精確問題與 owner |
| --- | --- |
| C-1（worklog:275） | **目前在契約內。** AC(3) 明訂 §5.3 的「每一個」pair，因此保留 (3, NO_SOURCE) 正確；AC(2) 同時要求 TB-2 排除 R3_AREA_UNMAPPED，兩者可並存。不能為了讓表可達而自行新增草案代碼，也不能少收指引。此票不需要 DA 補義；W-CON-WX 後續改版時由 **DA** 決定更新內容。 |
| C-2（:276） | **目前在契約內。** §4.4(a) 的「五則」未精確計數，但 AC(1)「5.5 的每一則文字」有明確原表；四模板與兩選項列都收錄，沒有遺漏或增添來源外文案。無需以字數摘要否定原表，不列 blocking 或待裁決問題。Owner：無本票修正；文字同步可交 **DA／G-DOC**。 |
| C-3（:277） | **目前 date／SC-1 日期輸入是契約內的實作；datetime 支援是有條件的 DA routing signal。** DF-7 只寫日期輸出，未規定從 datetime 取日期；拒絕 datetime 沒有偷選時區，且 plan_date 為 date。若下游需要此輸入，精確問題是：「DF-7 是否應接受 datetime？若接受，使用輸入自身的日曆日，還是轉成 +08:00 後的日期？」Required authority／owner：**DA（SPEC-PLN／SPEC-VAL 整合時）**。目前沒有這項被承諾卻未滿足的需求，不要求本票新增轉換。 |
| C-4（:278） | **目前在 half-up 的契約內；改變負數政策須 route DA。** 只有 DF-2 明文禁止負數；DF-3～6 的 Decimal half-up 產生 -0／-0.0 可重現，不等於默認補零或銀行家捨入。若下游要求限制，精確問題是：「DF-3～6 是否須拒絕負數，或將負零正規化成無符號零？」Owner／required authority：**DA**。未把偏好的正規化新增成此票 AC。 |
| C-5（:279） | **契約內的維護注意事項。** AC(1) 允許讀原文件逐字測試；parser 按標題與 row 定位，不受一般行號漂移影響。若 G-DOC 改的是已接受文案，須先有 **DA** 的 Spec 修訂，再同步常數／測試；不是任意更新測試使它通過。Owner：**Orchestrator（排 G-DOC 時轉交）**。無本票修正。 |

C-1～C-5 沒有提供略過 R1-28-01 的依據。C-3／C-4 的精確問題只在要求新增相應輸入／政策時成為需要裁決的設計工作；本 reviewer 未替 DA 作決定。

## 7. NOT VERIFIED／NOT RUN

| ID | 項目、原因與影響 | Required authority／owner |
| --- | --- | --- |
| NV-28-BIND | 本 HEAD 的 Run 4 §6 只有事件 1～3，沒有 #28 Executor 全程 binding 或本次 R1 dispatch／return event。Executor 自我觀測不能替代 dispatcher；本 reviewer 也不能以自述證明自身實際 model／effort。沒有讀取 worktree 以外的 runtime logs。**本 record 被當成正式 audit evidence 採用前必須補實際核對**，不得以本 record 假裝該 gate 已成立。 | **Dispatcher／Orchestrator**，依 Bindings §3.3、§3.6 寫入本次 Run 4 事件；不要求 reviewer 外出取證或改 run record。 |
| NV-28-MUT | worklog §7 的 28 個 mutation checks 的腳本與原始 logs 不在本 worktree 受審追蹤檔中；未取閱、未重跑，KILLED 數不是本 reviewer 證實的結果。AC evidence 由已讀測試、兩次全套重跑及本次 probe 獨立建立。 | **Executor** 提供可在授權範圍核對的 evidence（僅於需要採信這些額外主張時）；不作當前必要 gate。 |
| NV-28-REAL | 真實騎乘資料、實際路線／營業時間／天氣、個人配速成效、保留行程與凍結檔內容事實均不在本次合成查表票的驗證範圍；無逐路徑授權，不取得私有資料。本次只確認 BASE..HEAD 不動 FM-6／分析計畫，沒有重驗凍結內容。 | **acceptor**（RB-7；正式執行及必要資料授權）。 |
| NR-28-LIVE | 真實 API、開發／Demo LLM 呼叫、正式 E1 Lite／E2、介面／下游整合：**NOT RUN／未涵蓋**。PD-5 選模型不構成支出授權；本票沒有相關執行。W-CON-WX、W-VAL-R3、W-PLN-LIVE 等既有 boundary 維持。 | **acceptor**（RB-3／RB-4／RB-7）及相應 **DA／下游 work item**；不是本票新增 Must。 |

## 8. 最終範圍與後續

兩個指定全套測試皆通過，但未涵蓋公開固定表的缺鍵回顯路徑。**R1-28-01 未解，需 targeted correction，再由 primary_reviewer 作 R2 closure review**；本次不作 Spec Integration Audit，不宣告任何 AB 完整 PASS 或 Ticket closure。

最終工作目錄核對：唯一新增檔為 `docs/governance/records/audit/issue-28-c1-r1.md`；沒有既有檔案、index 或 HEAD 的變更。Record 的原樣回收與 binding 核對由 dispatcher 完成。

Verdict: BLOCKING
