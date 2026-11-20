# Issue #33 — PLN-1 R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，接受版本 `873e37a`）→ SPEC-PLN v1（`derivation-spec-pln.md` §3、§4、§6.0、§6.1、§7、§8、§13 CL-PLN-1／5～8，連同 §4.10、§5、§9.2、§12 的 Run 4 boundary）→ Issue #33；R-29-PLN1-1 與 `decision-20261121-issue33-qda.md` **全部 §1～§7、R-33-1～8** |
| Subject | 本專用 worktree，detached HEAD **`059185f55f4a15980d73b5316c7e9cabd990e921`** |
| BASE／R1 subject | **`d388df345364f49524ba938fe199eee7c9129066`** |
| Implementation deltas | `11713de`（R-33-1～6）、`1cdaddb`（R-33-7／8）；worklog：`ab32fb4`、`059185f` |
| Audit kind | **Ticket independent audit，R2 closure review，cycle 1；不是 Spec Integration Audit**。前序 R1 是 `audit/issue-33-c1-r1.md`（PASS，沒有 implementation finding）；本次依派工審查 R1 後 DA 要求的修改及回歸，不重開全面 R1 |
| Role | `primary_reviewer`（Codex；Bindings m3 O-6） |
| 日期／風險 | 2026-11-21；H-2、H-3、H-4 |
| 寫入 | 只新增本檔；未修改、stage 或 commit 其他檔案 |

## 1. Independence、binding 與 model evidence

| Property | 本次實際滿足方式與證據邊界 |
| --- | --- |
| Independent context | fresh Codex thread，沒有 Executor 或 R1 Reviewer 的對話／推理歷史。先完整讀取磁碟上的 R1 record 與整份 DA record，再自行核對契約、diff、原始碼與測試。pack、worklog 的結論皆作待驗證主張。沒有派 subagent |
| Verifiable binding | 機制依 Bindings §3.3：dispatcher 核對全部 rollout 的 model／effort／sandbox、存取紀錄與 record hash，記入本 run 的**本次 R2 派工事件**。但受審 HEAD 的 `run/run-20261120-oc1-run4.md:148` 事件表止於 **54（Executor 修改，進行中）**，**尚無本次 R2 事件**。事件 50（`:140`）只證明前序 R1，不能拿來證明本次 R2。dispatcher 須在採用前補記本次事件與核對，見 NV-R2-33-BIND；本 Reviewer 未越出 worktree 取得 rollout |
| Autonomous access | 自行在本 worktree 讀 tracked 原始材料、git 歷史及 diff；使用 PATH 的 `python` 跑兩次全套測試與自己的探測。沒有讀其他 checkout、私有資料或憑證；沒有網路、API 或 experiments 腳本執行 |
| Self-written record | 本檔由本 Reviewer 自行以 `apply_patch` 新增。dispatcher 須核對 worktree 只有本檔新增，原樣承接並核對 SHA-256；不能由 Executor 改寫本結論 |

**實際 models：** run 事件 49／50 記 Executor `a5f5305d4d969c0c7` 為 `claude-opus-5-5`／`high`（118 則）；事件 52（`:146`）記第一次修改後全程 178 則，符合。事件 54 尚未記第二次修改的全程核對；worklog §12.9 的 205 則是自我觀測，不冒充 dispatcher evidence。Primary 是本次 **Codex**；本次精確 model／effort 的全程 binding 尚待 dispatcher 記錄，不能沿用 qualification 或 R1 的 `gpt-6.1-sol` 當作本次觀測。**no model diversity claim**。

本次產物 verdict 不取代 binding qualification。上述 dispatcher 證據未補齊前，不能單憑本檔宣告正式 audit gate 已滿足。

## 2. Findings

**沒有 implementation blocking finding。** R1 沒有待修 implementation finding；本次 R-33-1～8 的實作與明列驗收案例符合裁決。新列一項紀錄準確性的 non-blocking finding；另有 §7 的 DA routing signal，兩者不混為 implementation defect。

### N-R2-33-01 — C-9 的一個示例與實際結果不符

- **Severity：Low；non-blocking。**
- **Evidence：** `worklog/issue-33.md:684`（§11.9 C-9）把「合成路兩號出口」「合成路十字口三號」都寫成會擋下。本次獨立 `python -` 呼叫 `check_free_text` 得到前者 `('free_text_blocked',)`、後者 **`()`**。`guard.py:93` 的 filler 不含「字」「口」，故第二例不符合 GD-1；這是正確的契約行為。§12.8 承接 C-9 時沒有釐清此例。
- **依據／影響：** E-7、H-3 的陳述準確性。這是 concern 中的示例誤述，沒有用它建立 AC PASS 或改變 guard，也不影響 P1～P6、DA 的正式案例與本次 tests，故不構成 blocking。
- **Required fix／disposition：** 由 **Executor** 在同一 worklog 追加更正，保留歷史：第二例實際通過，不能當作已重現的誤擋；由 **Orchestrator** 把更正一併傳給 G-APP／G-DOC，避免 R-33-DOC-1 承接錯誤示例。本次不修改 worklog；此 non-blocking 不延長 cycle。

## 3. 審查依據與範圍

讀取 `CLAUDE.md`、Bindings m3（O-6、qualification、assurance、record-only 規則）、`.claude/agents/gov-primary-reviewer.md`；生效 package 的治理 §2.3、§3.8、§4.1～4.7、impl-default v2 §6／7、orch-default v2.2 §6／7。末行依本次派工要求採 `Verdict: PASS` 格式。

契約核對涵蓋 OC-1；SPEC-PLN 本票與共享 boundary／分工及 CL-PLN-5～8；R1 與 DA record 全文；SPEC-CON DD-CON-2／CL-CON-2 與 Issue #29 共用判斷式裁決；SPEC-VAL R5-4 的 P1～P6；高風險 decision §5、freeze preparation §1.2、PD-5 的 mock-only 支出限制、CON／VAL phase acceptance 的依賴與未結範圍。上位來源核對 SPEC-001 §2、§5.5、§7.12，U-1～U-3，DESIGN §9.2 的第三方外送限制；SPEC-RESOLUTION §2.6 的休息分工不在本次修改範圍。沒有擴張 Must 或把本票當作整個 SPEC-PLN／OC-1 的驗收。

Issue 使用 pack 的原文及其宣告 hash `be995f12efea8fa615b3fd6f880f563acb5e97192d7ec90c3dde113f8c955b74`，沒有呼叫 GitHub。遠端現況不在本次證據內。

實際 git 檢查：

```text
git status --short                         開始時空
git rev-parse HEAD                         059185f55f4a15980d73b5316c7e9cabd990e921
git rev-parse d388df3                      d388df345364f49524ba938fe199eee7c9129066
git log --oneline -14
git log --format='%h %s' d388df3..HEAD
git diff --stat d388df3..059185f
git diff --name-status d388df3..HEAD
git diff d388df3..HEAD -- src tests
git diff d388df3..059185f -- docs/governance/records/run/run-20261120-oc1-run4.md docs/governance/records/decisions/derivation-spec-pln.md
git diff --check d388df3..HEAD -- src tests  exit 0，無輸出
```

整體 delta 為 **7 files changed, 1433 insertions(+), 46 deletions(-)**：guard、該票測試、worklog，加上 R1 audit、DA decision、derivation 追加、run record。逐 commit 的 `git diff-tree --no-commit-id --name-only -r <SHA>` 確認兩個實作 commits 都只改 guard／該票測試；兩個 worklog commits 都只改 worklog。其餘是 dispatcher／DA 的 records，沒有誤列為 Executor 越界修改。

`git diff --name-only d388df3..HEAD -- src tests` **恰為**：

```text
src/moto_copilot/planner/guard.py
tests/test_planner_pln1.py
```

因此沒有 FM-6、`plan/`、`validator/`、`sources/`、`routes/`、`routing/` 或其他既有測試變更。另以 `git show BASE:<path>`／`git show HEAD:<path>` 位元組相等確認 `planner/form.py`、`planner/__init__.py` 完全不變。依 freeze preparation §1.2 解析 16 個 FM-6 路徑及分析計畫，以 Git blobs 作 CRLF→LF 後 SHA-256：**BASE 與 HEAD 共 34／34 均等於參考值**。沒有執行任何 experiments 檔。

## 4. 自行執行的 checks 與結果

全部命令均在此 worktree；只用 PATH 的 `python`，沒有以環境目錄路徑啟動，沒有覆寫 `PYTEST_DEBUG_TEMPROOT`。`Path(sys.executable).is_relative_to(Path.cwd())` 為 True。

| ID | 實際命令／方法 | 結果 |
| --- | --- | --- |
| T-R2-33-01 | `python -m pytest -q` | exit 0；**9006 passed in 142.95s (0:02:22)** |
| T-R2-33-02 | `python -m pytest -q -rxX` | exit 0；**9006 passed in 131.89s (0:02:11)**；沒有 skip／xfail／xpass 摘要 |
| T-R2-33-03 | `rg -n 'xfail\|skip\|skipif\|importorskip' tests/`，並以 `python -` 對 `tests/**/*.py` 作 AST Name／Attribute 掃描 | rg 只命中 5 處名稱／說明（skipped 等字）；AST markers／calls **`[]`**，沒有 xfail／skip markers |
| T-R2-33-04 | `python -I -c "import sys; from pathlib import Path; sys.path.insert(0, str(Path.cwd() / 'src')); import moto_copilot.planner; ..."` | exit 0；`isolated= 1 forbidden_loaded= []`，檢查 `anthropic`、`moto_copilot.planner.llm` 及其子模組；全套另通過 E-9 AST 與子行程測試。明確定位本 worktree 的 src，不宣稱字面無 src 的安裝測試已執行 |
| T-R2-33-05 | `python -` 解析測試 BASE／HEAD AST 及參數資料；以 `git show d388df3:tests/test_planner_pln1.py` 在記憶體載入 BASE cases | baseline functions 無刪除；只改 §6 所列七個既有 function；六組 baseline 資料陣列完全相等；原有 **54 個 passing texts 全保留**，目前為 116 |
| T-R2-33-06 | `python -` 執行 §3 的 hash 檢查與 `git ls-files -- <pattern>` metadata 計數 | FM-6／分析計畫 34／34 相符；`.env`、`*.key`、`*.gpx`、`*.fit`、`data/raw/*`、`data/private/*`、`data/bmw/*` 的 Git index 計數各 0。只查 index 計數，不走訪這些實體路徑、不讀內容 |
| P-R2-33-01 | UTF-8 PowerShell here-string `@'…'@ \| python -`；自行建立 DA 案例及道路組合，不讀取測試內的預期值 | **136 例 PASS**；包括下節全部 DA 案例、修正後 row 7、P1～P6 單獨／街名前綴／全形、C-8／9／11 代表例。每例亦經 `check_form`；合格例原樣放進合成 PlanResult，`validate_plan_response == []` |
| P-R2-33-02 | 同一記憶體 probe，各剝除類別、每一插入位置、全形及混合類別，詳下 | **1722 例 PASS**；GD-1／2／3／5 各路徑與公開 predicates；另 **45 例**一般騎士描述、emoji／symbol 文字通過且原文不變 |
| P-R2-33-03 | 遍歷 `range(sys.maxunicode+1)` 的所有原始 `Nd` 字元，依 NFKC 後類別獨立計算 GD-6 預期；測單字元及描述中間兩種位置 | Unicode database **14.0.0**：660 個原始 Nd，580 個正確擋下，80 個 NFKC 後為 ASCII、沒有僅因 GD-6 被擋；**1320 次比較通過** |
| P-R2-33-04 | 對 **1,114,112 個 code points** 的字串，以獨立的十類 membership filter 比較 `_without_hidden` | 完全相等；所有 P*、字母、數字、空白及 Cs 均保留。這是 strip-set 的窮舉，**不是所有字串保護效果的窮舉** |
| P-R2-33-05 | `unittest.mock.patch.object` 記錄三個 plan predicates 的兩份輸入；另以 `5＋各類字元＋24.1234,120.5678` 驗第一份看法仍有效 | 三函式 identity 均為 plan 原函式；三者各自確實收到 normalized 與 stripped view；10 個僅第一份成立的座標案例均擋下 |
| P-R2-33-06 | sentinel `AUD_R2_33_SENTINEL_91f`；7 個新命中路徑、五個公開 guard 函式各四種錯型別、壞 tzinfo | **28 組 PASS**；結果／errors／例外 str、repr、args 無 sentinel，例外 cause／context 皆 None；另驗油量 None／0、多錯誤順序、GD-6＋GD-7 不重複 code |
| P-R2-33-07 | 在記憶體載入 BASE guard（正確設定 package）；`random.Random(3302)` 合成 10000 字串，逐例比較 BASE codes 是否為 HEAD codes 子集 | BASE 擋下的 **3255 例無一放行**，原 codes 無一遺失；另 18 個 R1 表格代表例結果不變 |
| P-R2-33-08 | 精確重現 C-9 的兩例、C-11 的三例、私有 helper 直接匯入、NFKC composition cases | 見 finding、§7；C-11 三例擋下；C-12 可在 package 內直接匯入同一 helper |

探測全在記憶體執行，沒有新增腳本。P-R2-33-01～06 在載入合成 PlanResult helper 前把兩個 socket connect 入口換成固定拒絕函式。未建立真實 client。全套測試的 autouse no-network／fake Anthropic 計數及其敏感度測試也通過。

工具修正紀錄：最初 PowerShell 文字讀取因預設編碼顯示亂碼，已以 UTF-8 重讀 R1／DA；一次輔助文件摘錄遇 stdout cp950 編碼錯誤，改 `sys.stdout.reconfigure(encoding='utf8')` 後重讀。第一次記憶體 BASE guard 載入缺 package，發生 relative-import error，設 `__package__='moto_copilot.planner'` 後完整重跑成功。一個 JS 包裝因字串中的反引號解析失敗，未執行 shell，改正後 hash probe 成功。這些是審查工具失敗，沒有修改 repository 或把失敗輪當作 evidence。

## 5. R-33-1～8 與 DA 案例逐項核對

| 要求 | 獨立核對與 evidence | 結果 |
| --- | --- | --- |
| R-33-1 | `guard.py:87` 數字恰為 ASCII `[0-9]`＋`〇零一二兩三四五六七八九十百千`，可混用；`:93` filler 追加 〇零兩千，其餘不擴張；`:94`／`:99` 用在 GD-1／2。16 只限制 filler，末段數字與號前空白不限長；任何街道用語均可開始 | 符合 CL-PLN-5／7／8 |
| R-33-2 | `guard.py:103,185` NFKC 後找非 ASCII Nd；`:191` 加原 `free_text_blocked`，沿用 U-2，未新增 code／文字。660 Nd 探測與指定 4 例通過 | 符合 |
| R-33-3 | `guard.py:121,127,133,137,141,145,151,157,180`：check 與三個公開 predicates 均用兩份看法；`:190` 仍呼叫 `has_coordinate_pair`，`:142` 仍呼叫 `has_gpx_name`／`starts_like_path`，路徑仍以 Unicode whitespace 切詞。沒有本地座標／路徑重寫 | 符合 R-29-PLN1-1 |
| R-33-4 | `guard.py:1` 起的說明包含數字集合、GD-6／7、第三方 API、樣式限制及不可保證私人位置；列出黏連／括號路徑、不寫號的門牌、地名／店名／敘述；沒有本機保留的錯誤宣稱 | 符合本票 H-3；真正 G-APP／G-DOC 文案留後續 |
| R-33-5 | `tests/test_planner_pln1.py:682` 起全部指定案例、中文數字、GD-6、五個 R1 零寬繞過、emoji 反例、道路／全形、V-9 consistency；自行 P-01 重現；原有 cases 未刪，見 §6 | 符合 |
| R-33-6 | `worklog/issue-33.md` §11 引用 DA record 與 C-1～3 處置；row 7 的未決狀態在 §12 以 DA §7.1 追加更正，不竄改歷史 | 符合；另有獨立 Low 紀錄 finding |
| R-33-7 | 測試 `CL_PLN_5_CORRECTED` 三例、worklog §12.1：row 7 與單獨段＋15 空白擋下；段後17空白不擋；沒有為 DA 舊筆誤改 GD-1 | 符合 |
| R-33-8 | `guard.py:107,121` 精確去 Cf／Co／Cn／Mn／Mc／Me／Sm／Sc／Sk／So；保留 P*；模組說明更新組合記號、符號、括號／標點門牌限制。指定測試已改寫並保留原例；合格資料與 V-9 一致性通過 | 符合 CL-PLN-8 |

DA 表格／明列案例重現（`B`＝free_text_blocked，`F`＝free_text_has_file_name，`()`＝允許）：

| 來源 | 實測 |
| --- | --- |
| §2.1 rows 1～6 | 依序 **B、()、B、B、B、B**（路＋16／17空白、40位數、數字後40空白、100巷5弄、段後12空白） |
| §7.1 取代 row 7 與補列 | 合成路一段＋15空白＋123 號 **B**；段＋15空白＋123 號 **B**；合成路一段＋17空白＋123 號 **()**。不採用已被明確取代的舊 row 7 |
| §2.2 兩個誤擋 | 合成路 3 號線、快速道路 1 號：**B、B** |
| §2.3.1 中文數字 | 合成路一二三號、合成路三十五號、合成路一段三號、三號五樓、一二三號 五樓：全部 **B**；國道三號、從合成路上國道三號、台三線、縣道一一八、第三號出口：全部 **()** |
| §2.3.2 GD-6 | 合成路 ١٢٣ 號、١٢٣ 號 ٥ 樓、合成路 १२३ 號、單獨٣：全部 **B**、message 逐字 U-2 |
| §2.3.3 R1 五個零寬繞過 | 合成路\u200b123號 **B**；合成路12\u200b3號 **B**；\u200b/home/synthetic **F**；ride.g\u200bpx **F**；25.3456\u200b,121.6789 **B** |
| §7.2 五個擋下 | 合成路\u0301123號、合成路★123號、合成路🏍123號、25.3456★,121.6789：**B**；ride.g★px：**F** |
| §2.3／§7.2 不擋下／限制 | 零寬連接 emoji、台 9 線 🏍 出發、合成路（123號）、合成路,123號、去程/tmp/x、（/home/x）、合成路123、合成山莊休息：均 **()** |

P1～P6 的獨立道路矩陣：`國道 3 號`、`國道三號`、`台 9 線`、`臺7甲線`、`台三線`、`縣道 118`、`縣道一一八`、`市道101甲線`、`鄉道`、`鄉道投 71 線`、`投71乙線`，分別加前綴 `''`／`合成路`／`從合成路接`／`合成段往`，每個再測 ASCII 原形及全形：**88 例均不擋下**。現有測試的道路集合亦全部通過。尚未選定的真實詞彙表不冒充已驗證。

GD-7 的 1722 例生成法：十類代表依序是 Cf U+2060、Co U+E521、Cn U+0378、Mn U+034F、Mc U+0903、Me U+20DD、Sm U+2192、Sc U+20AC、Sk U+02C2、So U+1F3CD；在 `合成路12三號`、`12三號五樓`、`24.1234,120.5678`、`ride.gpx`、`/synthetic/x`、`C:\synthetic\x`、`\synthetic\x` 的 **每一 gap（含兩端）**逐類插入，測原形／全形，另把十個代表一起插入各 gap。所有命中及 public predicates 結果正確；45 個普通描述不因字元本身被擋。此矩陣刻意用不與 ASCII 基字合成的 Mn，另外探測會合成的 Mn，結果見 §7，沒有把前者概括成全部 Mn 都不能繞過。

## 6. 既有 assertion 變更與 R1 回歸

| worklog 項目 | diff 核對 | 合法依據 |
| --- | --- | --- |
| §11.4 A-1 | 一×17＋3號從 not 改為擋；新增之×17仍不擋的邊界 | CL-PLN-7 讓一成為末段數字，CL-PLN-5 末段不限長 |
| A-2 | 零／兩／〇從拒絕字元案例移到允許字元案例；再加千；原案例仍在 | CL-PLN-7；不是刪除反例隱藏結果 |
| A-3 | 合成路三號從 not 改為擋 | CL-PLN-7 |
| A-4 | passing count 54→104 | R-33-5／CL-PLN-6／7 新合格案例加入 consistency；原54全保留 |
| A-5 | filler literal 追加〇零兩千 | CL-PLN-7 |
| §12.4 B-1 | 原 `test_r33_gd7_removes_only_cf_co_cn` 改名；三個 Mn／So 門牌案例移到 blocked 表；合成山莊＋acute 的 view 從一份改兩份；a＋U+200B＋b 的兩份不變；另驗精確集合與保留類別 | R-33-8 明確指名改寫，CL-PLN-8；三個原例均保留 |
| B-2 | passing count 104→116 | R-33-8／CL-PLN-8：新增17空白合格例、6個符號描述、5個已知限制 |

BASE AST function 對照沒有刪除；改動的七個既有 function 恰為 GD-1 16字元測試、允許字元測試、其他字元測試、數字＋號測試、`_candidate_texts`、passing-set 測試、patterns-set 測試。其餘原有測試保留；BLOCKED_ADDRESS、NOT_BLOCKED、FILE_NAME_BLOCKED、FM2_CASES、FM2_PASSING、OTHER_PASSING_TEXTS 六組資料完全相等。全套由 8816→8966→9006 與 worklog 的 413→563→603 本票測試數相符。

H-2：新增資料均為契約示例／本次合成地名、座標、路徑、時間及代號；無私人軌跡。GD-6、GD-7、U-2、共用判斷式、兩份看法及不回顯均有獨立 evidence。H-3：已核對已知限制與第三方 API 說明；沒有把 mock、probe、89項 Executor mutation claim 寫成 E1／E2 或真實 LLM 結果。H-4：form 不變，全套原 FM-2／錯型別／時間／缺油量案例通過，另以 sentinel 與 None／0、多錯誤重證 fail closed；Planner 狀態與正式入口屬後續票，沒有代作已驗證宣稱。

原文保留：`_views` 只產生判定副本；`check_form` 只回 errors；PlanForm 的 `free_text` 經新路徑檢查後與原字串相同（自行檢查 identity／相等）。本票尚沒有真正的 downstream send，因此只證明這層不改原文，不冒充 PLN-5／6 的送出整合證據。

## 7. Concerns 與新 DA routing signal

| 項目 | 本次獨立處置 | Owner／authority |
| --- | --- | --- |
| C-8 | GD-6 擋下與位置無關的其他文字系統數字，是 DA §2.3.2／§7.3 的明確要求；合成山莊 ๓ 點實測 B。沿用 U-2 符合契約 | G-APP／G-DOC 承接 R-33-DOC-1 |
| C-9 | 中文數字與門牌同形時可誤擋，依 CL-PLN-6、DA §7.3 在契約內；兩號出口實測 B。十字口三號不擋的誤述另列 N-R2-33-01，不要求擴張 filler | Executor 更正紀錄；G-APP／G-DOC 知悉 |
| C-10 | CL-PLN-8 的十類 strip 已實作，DA 明列 Mn／So 案例均擋，這項原 concern 已處理 | 本票無待修 implementation finding |
| C-11 | 合成路~3號、合成路→3號、24.1234 + 120.5678 均 B。~／→／+ 是 Sm，去掉後符合既有樣式，恰為 CL-PLN-8 的直接結果；P* 並未刪掉，也未改 plan 語義。無需把明確 strip-set 再 route 為新 ambiguity | G-APP／G-DOC 依既有 R-33-DOC-1 說明 |
| C-12 | `_without_hidden` 雖不在 `__all__`，仍可在同 package 直接匯入並呼叫；已實跑。DA §7.4 沒要求公開 API／root 匯出，沒有必要為此改 `__init__.py` 或再裁決。PLN-5 須重用同一函式／類別並遵循 NFKC 順序，不能複製清單 | PLN-5 Executor；Orchestrator 傳遞 R-33-PLN5-1；SIA 驗接線 |

### QDA-R2-33-01 — NFKC 合成後，原 M* 已成為字母的殘餘限制

**Routing signal，required authority = Design Authority；不是 implementation blocking finding，也不是對既有 DA 裁決的推翻。**

獨立實測：

```text
check_free_text('ride.g\u0301px')       → ()
NFKC('ride.g\u0301px')                  → 'ride.\u01f5px'   # ǵ，Ll
check_free_text('C\u0301:\\synthetic\\x') → ()
NFKC('C\u0301:\\synthetic\\x')          → '\u0106:\\synthetic\\x' # Ć，Lu
```

Evidence：`guard.py:118,124,127,185` 的先 NFKC 再 strip 順序；`plan/validate.py:318,323` 的 `.gpx` 與 ASCII drive 判斷。兩例的 acute 原本是 Mn，但 NFKC 把它與基字合成為 Ll／Lu，所以第二份看法也保留該字母；V-9 的共用函式亦不命中。這與 DA §2.3.3、CL-PLN-8 的**操作定義完全一致**，不應由 Reviewer 自行換成先 strip、剝除重音、變更 plan，或主張全部組合記號都能防住。

**具體問題：** DA 是否將這兩類 NFKC composition 寫法明列為 7.12 item 5 的已知限制，由 G-APP／G-DOC 的 R-33-DOC-1 承接，並向 PLN-5 傳遞同一限制；或認為 H-2 的外送前保護須另行 derive 額外看法／防線？請寫定 disposition 與範圍，不能只用「已去掉 M*」代表這些案例已擋下。

**Owner：** Orchestrator 轉交 DA 並追蹤 decision record；之後若有產品變更，由有權角色另派並取得相應驗證。現有契約對本票的順序明確，這個問題不改成本次 blocking defect；audit PASS 亦不代替其 DA disposition 或 Ticket completion 的 P6 核對。

## 8. NOT VERIFIED／NOT RUN

| ID | 項目／理由 | Required authority／owner |
| --- | --- | --- |
| NV-R2-33-BIND | 本次 R2 的精確 model／effort／sandbox、rollout 存取、作者／record hash 以及 Executor 第二次修改全程 binding；受審 run record 尚無本次事件，事件54僅進行中。沒有查 worktree 外 session 檔 | dispatcher／Orchestrator：採用前追加本次 R2 派工／完成事件並核對；不符 mapping 時依 Bindings 修復／替代 |
| NV-R2-33-ISSUE | 遠端 Issue 原文位元組 hash／狀態；只採 pack 原文及 run record，不連網 | Orchestrator 承接既有 evidence |
| NV-R2-33-PRIVATE | 私有 GPX／住家位置、holdout、真實使用分布的保護效果，無逐路徑授權且非本票必要 | **acceptor**（RB-7）；不嘗試取得 |
| NR-R2-33-LIVE | 真實 LLM、HTTP／API、正式 E1 Lite／E2、費用／模型實際表現：**NOT RUN**，本次禁止 | **acceptor**（RB-3／4、正式實驗指示） |
| NV-R2-33-INTEGRATION | PLN-2 引文、PLN-5 LM-6 重用與送出、PLN-6 計數 fake PlannerSteps／正式入口、G-APP／G-DOC 實際文案、尚未選定的詞彙表 | 各後續票 Executor／DA；Orchestrator 帶入要求，SPEC-PLN SIA 核對 |
| NV-R2-33-MUTATION | worklog 的 80／89 項 mutation checks 沒重做；其暫存腳本不在本 worktree 交付。未依賴該主張形成 verdict | Executor／Orchestrator；本次另有獨立 probes |
| NV-R2-33-UNIVERSAL | 全部 Unicode 組合／語意上的私人位置保證未驗證；strip-set／Nd 的有限 domain 窮舉不等於所有字串，NFKC composition 反例已如實列出 | DA（QDA-R2-33-01、限制與後續設計） |

R-33-1～8 在本次 subject 有符合裁決的實作與回歸證據；沒有 blocking finding。Low 紀錄更正、DA signal、dispatcher 證據與後續整合的責任如上。本 record 不代表 phase acceptance、run／OC-1 completion 或 release authorization。

Verdict: PASS
