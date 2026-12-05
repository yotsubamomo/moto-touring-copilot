# Issue #33 — PLN-1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，接受版本 `873e37a`）→ SPEC-PLN v1（`derivation-spec-pln.md` §3、§4、§6.0、§6.1、§7、§8，連同 §5、§9.2、§12 的 Run 4 boundary）→ Issue #33；另含 `decision-20261120-issue29-qda.md:80` 的 R-29-PLN1-1（`9370ce0`）與 CL-PLN-1 |
| Subject | 本專用 worktree 的 detached HEAD `d388df345364f49524ba938fe199eee7c9129066` |
| BASE | `82a0aee07a5610111b5f142b869e4439138f6aaf` |
| Implementation | `d4c0526fe923ac133bf69abbfbff0bfa6f01eb2b`；`d388df3` 只新增 worklog |
| Audit kind | **Ticket independent audit, R1, cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 日期 | 2026-11-21 |
| 高風險類別 | H-2、H-3、H-4；依 `decision-20261117-high-risk-categories.md` §5 |
| 寫入範圍 | 只新增本 audit record；沒有修改、stage 或 commit 其他檔案 |

## 1. Assurance 與證據邊界

| Assurance | 本次實際情況 |
| --- | --- |
| Independent context | 本次為 fresh Codex thread；沒有 Executor 的對話或推理歷史。先自行讀契約、原始碼、git 歷史與測試；worklog 的結論一律作為待驗證主張。沒有派任何 subagent。 |
| Verifiable binding | 機制依 Bindings §3.3：dispatcher 核對全部 rollout `turn_context` 的 model、effort、sandbox，並記錄存取核對與 record hash。**本 subject 中尚無本次 R1 的派工／binding 核對事件**：`run-20261120-oc1-run4.md:138–139` 的事件 48、49 是後續要求的傳遞與 Executor 派工，事件表止於 49。本次 R1 的事件及完整 binding 證據應由 dispatcher 在採用本 record 前追加；不能引用其他票的 Codex 事件冒充本次。見 NV-33-BIND。 |
| Autonomous access | 在此 worktree 自主讀取 tracked 原始材料、`git log`、diff，使用 PATH 上的 `python` 執行兩次全套測試及自行設計的探測。沒有存取主 checkout、其他 worktree、私有資料或憑證。 |
| Self-written record | 本檔由本 Reviewer 自行以 `apply_patch` 新增。dispatcher 應依 Bindings §3.3 核對工作目錄與 SHA-256，原樣承接，不改寫結論。 |
| Model diversity | Executor：事件 49 宣告 `gov-executor`、Opus 5.5／`high`；worklog §2 自我觀測為 `claude-opus-5-5`／`high`、109 則，且明寫不是 dispatcher 核對。Primary：本次為 Codex；精確 model／effort 仍須 dispatcher 依 rollout 證實。**no model diversity claim**。沒有把 intended mapping、自我觀測或舊 audit 的 binding 當成本次實際 model 的全程證據。 |

本次產物審查的 verdict 不代替 binding qualification。四項 independence 的機制與本次實際行為如上；其中 dispatcher 的核對仍是 NOT VERIFIED，不能據本檔自行宣告正式 audit gate 已滿足。

## 2. Findings

**沒有 implementation blocking finding，也沒有新列的 implementation non-blocking finding。** 契約尚不能唯一判定的語義列為 §7 的 DA routing signals；沒有自行擴張 GD 的攔截範圍或新增 FM-2 代碼。

## 3. 範圍、契約與 git 核對

已閱讀 `CLAUDE.md`、Bindings m3（含 O-6、qualification、assurance、release gates）、`.claude/agents/gov-primary-reviewer.md`，以及生效 package 的治理 §2.3、§3.8、§4.1–§4.7、impl-default v2 §6／§7、orch-default v2.2 的 audit dispatch／completion 規則。依本次明確輸出要求使用末行 `Verdict: PASS` 格式。

契約閱讀包括 OC-1、SPEC-PLN 的上述段落與 §13 CL-PLN-1，SPEC-CON 的 DD-CON-1／2、V-9、CL-CON-2，SPEC-VAL 的隔離及相關邊界；另核對高風險 decision §5、freeze preparation §1.2、PD-5、Issue #29 的 GD-5／共用判斷式裁決與 QDA-29-03 第 4 點、Issue #30 後續要求、Issue #32 對 PLN 的後續要求，以及 CON／VAL phase acceptance 的承接與變更限制。#30／#32 的排序、EXPLAIN／模板要求分配給 PLN-3～6，沒有新增本票 AC。

上位來源實際核對：`DESIGN.md:225` 出發油量、`:968` 外送限制；SPEC-001 §2、§4.1、§5.5、§7.12（`:851–874`）與 S26；`ui0_decision_table.md:27–29` U-1～U-3。SPEC-RESOLUTION 是引用背景；休息安排不在本票範圍。依 accepted derivation 審查，沒有重開 Proposal Scope Reduction 或加入課程未提出的要求。

Issue 內文使用本次 pack 提供的原文，其宣告 SHA-256 為 `be995f12efea8fa615b3fd6f880f563acb5e97192d7ec90c3dde113f8c955b74`。事件 48／49 確認 R-29-PLN1-1 已由 pack 帶入；沒有呼叫 GitHub。遠端原文位元組與現況未獨立驗證，見 NV-33-ISSUE。

實際執行：

```text
git status --short                         → 開始時空
git rev-parse HEAD                         → d388df345364f49524ba938fe199eee7c9129066
git log --oneline -8
git log --format=fuller -3
git diff --stat 82a0aee..d388df3
git diff --name-status 82a0aee..d388df3
git diff 82a0aee..d388df3 -- src/moto_copilot/planner
```

diff 的全部五個檔案都是新增：

```text
docs/governance/records/worklog/issue-33.md   358 lines
src/moto_copilot/planner/__init__.py          54 lines
src/moto_copilot/planner/form.py             248 lines
src/moto_copilot/planner/guard.py            133 lines
tests/test_planner_pln1.py                 1006 lines
5 files changed, 1799 insertions(+)
```

另執行下列 path-limited diff，輸出為空：

```text
git diff --name-only 82a0aee..d388df3 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/plan src/moto_copilot/validator src/moto_copilot/sources src/moto_copilot/routes src/moto_copilot/routing experiments/e1_lite
```

全 diff 清單也排除了其他禁改路徑及其他 records。以 `git ls-tree -r --name-only 82a0aee -- tests` 的既有檔集合，與 `git diff --name-only 82a0aee..d388df3 -- tests` 相交，結果為空：**沒有修改任何既有測試或 conftest**。`82a0aee` 是 Orchestrator 的 record-only commit；worklog 使用較早 BASE `1dc2c91` 的差異有明確交代，沒有把該 run-record delta 當成 Executor 的實作。

FM-6 另作位元組驗證：以 `python -` 解析 freeze preparation §1.2 的 16 個路徑及參考值，對每個路徑執行 `git show 82a0aee:<path>`、`git show HEAD:<path>`，CRLF→LF 後 SHA-256；另核對 `experiments/e1_lite/ANALYSIS_PLAN.md`。**BASE 與 HEAD 的全部 17 個 hash 均等於參考值**。只讀 Git blob，沒有執行 experiments 腳本。E1 freeze 沒有受本票改變。

## 4. 自行執行的檢查與結果

所有命令在此 worktree 執行。使用 PATH 上的 `python`，沒有以 `.venv` 路徑啟動，也沒有覆寫 `PYTEST_DEBUG_TEMPROOT`。以 `sys.executable` 的路徑關係斷言確認 interpreter 位於本 worktree；沒有讀取該目錄的憑證或其他 checkout。

| ID | 命令／檢查 | 實際結果 |
| --- | --- | --- |
| T-33-1 | `python -m pytest -q` | exit 0；**8816 passed in 142.15s (0:02:22)** |
| T-33-2 | `python -m pytest -q -rxX` | exit 0；**8816 passed in 132.67s (0:02:12)**；沒有 skip／xfail／xpass 摘要 |
| T-33-3 | `rg -n 'xfail\|skip\|skipif\|importorskip' tests/`；另以 `python -` 對 tests 下所有 `.py` 作 AST 掃描 `skip`／`skipif`／`xfail`／`importorskip` Attribute | 文字搜尋只命中測試名稱／說明中的 skipped 等詞；AST markers `[]`，沒有實際 marker 或 skip call |
| T-33-4 | `git ls-files -- <pattern>`，patterns：`*.gpx`、`*.fit`、`.env`、`*.key`、`data/raw/*`、`data/private/*`、`data/bmw/*` | 各項 count 0。只查 Git index metadata，沒有列出或走訪對應的實體私有路徑 |
| T-33-5 | `python -I -c "import moto_copilot.planner"` | exit 1，`ModuleNotFoundError: No module named 'moto_copilot'`；本環境未安裝 package，不能把字面命令寫成成功 |
| T-33-6 | `python -I -c "import sys; sys.path.insert(0, r'C:\Users\yotsu\AppData\Local\Temp\cx33r1\src'); import moto_copilot.planner; ..."`，列出並 assert 禁用的 sys.modules prefix | exit 0；`isolated= 1 forbidden_loaded= []`；檢查 anthropic、planner.llm、http、httpx、requests、urllib.request、urllib3、aiohttp、socket、ssl |
| T-33-7 | `python -` AST 列出三個新模組的全部 Import／ImportFrom；並閱讀全部新程式與測試 | 只匯入標準函式庫、form／guard、plan 的判斷式與 texts；沒有 LLM、HTTP、動態匯入、檔案／log／環境操作。全套測試亦通過 AST checker 的負向敏感度檢查與 isolated check_form 行為測試 |
| P-33-1 | UTF-8 PowerShell here-string `@'…'@ \| python -`，自行設計的 41 個 Planner-input-like 描述；逐例執行 check_form、guard、整份 PlanResult validation | 結果見 §6；通過 GD 的每個描述均沒有 V-9 違反 |
| P-33-2 | 同一記憶體 probe，以 13 組自行建立的表單變體收集 FM-2 codes | 收集集合等於 `FORM_ERROR_CODES` 的全部 13 個值；出發油量 0 的有效表單 ok |
| P-33-3 | 同一 probe，以 `AUD33_SENTINEL_6e41` 檢查九個欄位各三種輸入，加五個 guard 的錯型別輸入及拋 sentinel 的 tzinfo | **33 組通過**；回傳結果、錯誤 str／repr／args 沒有 sentinel，例外 cause／context 均為 None；不合格表單沒有得到 ok |
| P-33-4 | 同一 probe，`random.Random(3301)` 生成 2000 個字串；通過 GD 時原樣寫入合成 PlanResult 的 adopted_conditions.free_text，呼叫 validate_plan_response | **1197 個通過 GD；1197 份完整 PlanResult 均回傳 `[]`**；有限 evidence，未宣稱窮舉 |
| P-33-5 | 同一 probe，七個自行挑選的高精度數值邊界 | `180.00000`、`-179.99999`、`.00001`、`２５．３４５６７` 為 True；`180.00001`、`1000.12345`、`25.3456` 為 False |

P-33-4 alphabet 為 `['合成','路','號','段','一','1','２','١','25.345','121.678',',','、','/','\\',' ','\u200b','\u3000','.gpx','G','P','X',':','C','休息']`；每例 `''.join(rng.choices(alphabet, k=rng.randrange(1,18)))`。合成 PlanResult 使用現有 `tests/test_plan_con2.py` 的 `plan_result()`，未改該檔。probe 在呼叫測試 helper 前把 `socket.socket.connect`／`socket.create_connection` 設為拋固定錯誤的函式；沒有真的 LLM client。

探測工具的失敗亦保留：第一次 P-33 here-string 受 PowerShell 預設 pipe encoding 影響，中文變為 `?`，在 FM-2 coverage assertion 失敗（exit 1）。該輪不能作中文字元行為的 evidence。隨後僅在該命令行程設定 `$OutputEncoding = [System.Text.UTF8Encoding]::new()`，重跑完整 probe，exit 0，得到上述結果。沒有為修正 probe 而修改 repository。

## 5. Acceptance criteria 逐項判定

| AC／要求 | 原始碼與測試證據 | 判定 |
| --- | --- | --- |
| AC(1)：S26、GD-1～3 表格、全形版本 | `guard.py:69–78,121–133`；測試 `test_ac1_blocked_addresses_and_coordinates`、`test_ac1_full_width_versions_are_blocked_too`、public_road_descriptions 的正反例及 GD-1／2 邊界測試（`test_planner_pln1.py:138–258`）。指定三種門牌、成對小數被擋；國道 3 號、台 9 線與從中正路上國道 3 號通過；GD 表中巷弄、段、123-1 等案例亦相符 | 明列案例符合；文字範圍的疑義另 route QDA-33-01～03 |
| AC(2)：check_form 不需要 Planner；U-2；沒有回顯 | `form.py:231–248` 只收 PlanForm；`FormCheck` 只含 errors，`FormError` 只有 code／固定 message；`free_text` 設 repr=False。`test_ac2_the_message_is_u2_word_for_word` 直接讀 U-2 與 SPEC-001 原文逐字核對；test_ac2_check_form_needs_no_planner、sentinel／malformed／timezone 測試及 P-33-3 通過 | 符合本票分工；計數假 PlannerSteps 的完整入口驗證留 PLN-6 |
| AC(3)：FM-2 每個代碼、一次回傳全部、油量 0／None | `form.py:54–70,180–248`；`test_ac3_each_code`、passing_forms、every_code_has_a_case、all_errors_are_returned_together、h4_start_fuel_is_required_and_never_defaulted。12 個原始 FM-2 code＋GD-5 code 全覆蓋；多錯誤依序一起回傳且不重複；None 保持 None 並回 start_fuel_missing；省略必填值 TypeError；0／100 合法；NaN、±inf、超大整數 fail closed | 符合 |
| FM-1 型別／時間 | `form.py:99–177,213–228`；aware datetime 換成 +08:00，naive 保留以回報 naive_datetime；24h 整與超過 1μs、跨日、同時／倒序、GPX ref 精確格式與 turnaround 有正反例 | 符合；封閉列舉 ValueError 見 C-6 |
| AC(4)：高精度小數 | `guard.py:78,105–118`；test_ac4_high_precision_decimals、not_high_precision_decimals、huge_digit_strings_do_not_raise，及 P-33-5。以字串避免巨大 int 轉換與浮點邊界誤判；單一高精度小數不屬表單 guard，而供 LM-6 | 符合已明列語義與測試範圍；其他數字系統見 QDA-33-03 |
| AC(5)：7.12 item 5 限制、H-3 | `guard.py:1–34` 明寫 pattern matching、只擋常見寫法、地名／店名／住家敘述可漏過、不保證沒有私人地址，並揭露 API 為第三方；form／package docstring 同步。test_ac5_* 通過。沒有檔案只留本機的宣稱 | 符合 |
| AC(6)：E-4 | `test_planner_pln1.py:64–102` autouse fixture 同時封鎖兩個 socket 入口並有敏感度測試；fake anthropic module 的計數以測試收尾斷言為零。計數器敏感度測試只建立假的物件後清空；沒有建立真 client。PLN-1 沒有 client_factory；以 fake Anthropic 建立計數達到本票無 client 的驗證目的 | 符合 |
| AC(6)：E-9、DD-PLN-2～4 | `test_planner_pln1.py:811–966` 的 AST 禁止 LLM／HTTP 與 I/O，有 checker 的負例；子行程 -I 明確加入本 worktree src，再 import 及實際 check_form，sys.modules 沒有禁用模組。T-33-5／6 自行重證 | 隔離主張成立。加入唯一明確 src 是 source checkout 的定位，不會取消 -I；證明此 subject 的匯入與檢查，不證明安裝完成或所有未來執行路徑 |
| R-29-PLN1-1／CL-PLN-1 | `guard.py:40,98–103,127–131` 直接用 plan 三個判斷式。test_gd3_uses_the_same_function_as_v9 驗函式 identity；test_gd3_gd5_the_guard_calls_the_plan_predicates 替換 callable 後結果跟隨，確實呼叫，未另寫座標判斷。ride.gpx、RIDE.GPX、/home/x、去程 /tmp/a 休息、C:\Users\x 與全形版擋下；台 9 線、國道 3 號、11/28 出發、去/回通過；message 逐字等於 TX_GUARD_FILE | 符合 |
| R-29 的 V-9 consistency／E-8 | `test_planner_pln1.py:682–752` 收集 FM-2／GD 的合格描述 54 例，全數原樣嵌入合成 PlanResult 並通過整份 validate_plan_response；有 V-9 會失敗的敏感度測試及 5000 個 seeded 字串。P-33-1／4 另外獨立確認。PLN-1 本身沒有產生 PlanResult／ClarificationRequest 的 API | 符合；不把有限測試稱為所有 Unicode 的窮舉 |

E-1／2 的 worklog 有完整 pytest 輸出與逐 AC 的測試名稱；數量 8403＋413＝8816 與本次執行一致。E-3 的新 fixture 為規格要求的示意門牌、合成地名／數字／hash，沒有軌跡；來源標示與內容相符。E-5 範圍有上述獨立 diff 與 hash 證據。E-6 self-verification 表涵蓋 H-2／3／4。E-7 沒有把 mock、技術檢查或突變結果當成 E1／E2 或 LLM 實際表現；62 項 mutation 只作 Executor 主張，沒有由本 Reviewer 重做。

DD-CON-2 的回傳／例外不回顯已以自己的 sentinel 探測，包含 GPX ref、列舉值與 tzinfo 原例外，不只 free_text。另特別驗到 **原始輸入 PlanForm 的 repr 仍會顯示 target_gpx_ref 等其他欄位**（`form.py:155–173`）；回傳 FormCheck／FormError、例外 str／repr／args 沒有這些值。GD-4 與 AC(2) 的結果物件保護成立；DD-CON-2 寫的是錯誤／違反訊息，不是對所有原始輸入容器 repr 的全面遮蔽規則。沒有據此擅增 blocking requirement。G-APP 若要記錄整個表單，須先由 DA 處理其隱私設計；本票沒有任何 log 或外送該 repr 的路徑。

## 6. H-2／H-3／H-4 的獨立風險核對

H-2：T-33-4 的 index 檢查全空；diff、fixture 與本記錄的地名、座標、時間均為契約示例或本次合成值，未讀私人位置。三個模組只作記憶體檢查、不外送、不寫 log。以下為 P-33-1 的代表性結果；其餘混合輸入也已實跑。`B`＝free_text_blocked，`F`＝free_text_has_file_name，`()`＝GD 允許。

| 自行設計的輸入 | 結果 | 契約分類 |
| --- | --- | --- |
| 合成路12巷8弄7號集合；合成街\n12\t號集合；合成大道１２３－４號；123\n號\t5 樓 | B | GD-1／2 應擋，符合 |
| 合成路＋16 空白＋7號；合成路＋17 空白＋7號 | B；() | 實測填充字元的 16／17 邊界；語義見 QDA-33-01 |
| 合成路7＋40 空白＋號；合成路＋40 個 1＋號 | B；B | 末段數字與其後空白不限長；QDA-33-01 |
| 合成路 3 號線；快速道路 1 號 | B；B | 符合 GD-1 樣式，與公路寫法限制的銜接交 QDA-33-02 |
| 國道 3 號；從合成路上國道 3 號；台 9 線 | () | 指定公路反例符合 |
| 合成路一二三號；合成路 ١٢٣ 號；١٢٣ 號 ٥ 樓；合成路 १२३ 號 | () | 終端「數字」的字元集交 QDA-33-03，不宣稱能擋所有門牌 |
| 合成路 𝟙𝟚𝟛 號；１２３ 號 ５ 樓 | B | NFKC 可轉成 ASCII 的 digits 確實擋下 |
| 合成路\u200b123號；合成路12\u200b3號 | () | U+200B 不是契約 filler；現行樣式範圍的已知缺口，DA 可決定是否另修契約／補限制說明，不能由 Reviewer 自行刪除格式字元 |
| 合成點 25.3456、121.6789 集合；−90.000 +180.000；２５．３４５６，１２１．６７８９ | B | 共用 GD-3，符合 |
| 合成點 121.6789 / 25.3456 | B＋F | 座標對命中，獨立的 `/` token 亦命中 GD-5，兩個錯誤一起回傳，符合 |
| 90.001,180.000；25.34,121.67 | () | 超出座標配對範圍／小數位不足，符合 |
| ٢٥.٣٤٥٦,١٢١.٦٧٨٩；25.3456\u200b,121.6789 | () | 前者共用 plan 的 accepted ASCII 語義；後者 separator 多 U+200B 不符 GD-3。現行契約的已知缺口，非另寫 regex 的缺陷 |
| 合成.RiDe.GPX；ＦＩＬＥ．ＧＰＸ；去程\u3000/tmp/synthetic 休息；C:\Synthetic\ride；\\synthetic\ride | F | GD-5 應擋，符合 |
| \u200b/home/synthetic；去程/tmp/synthetic；（/home/synthetic）；ride.g\u200bpx | () | NFKC 不移除 U+200B；以 Unicode whitespace 切詞後沒有 token 以路徑開頭；最後一例也沒有連續 .gpx。R-29／CL-CON-2 已固定此語義，屬契約留下的缺口；UN-2a 仍由 PLN-2 驗證引文本身，LM-6 留 PLN-5 |
| 11/28 出發；去/回 | () | R-29 指定反例符合 |
| 合成路 7 號 /tmp/synthetic ride.gpx 25.3456,121.6789 | B＋F | mixed text 同時命中，回傳不帶原文 |

所有這些漏過的例子都放進合成 PlanResult 檢查：沒有「GD 通過卻觸發 V-9」的反例。這個一致性不等於語意上的私人位置保證。純中文門牌／其他數字系統的終端字元範圍需 QDA-33-03；零寬／黏連／括號路徑等缺口由 DA（G-APP／G-DOC）承接限制說明，是否擴張樣式屬另行設計，不是未經授權的本票修正。

H-3：逐讀模組說明、錯誤文字與 worklog 的狀態陳述，AC(5)、E-7 有直接 evidence；沒有「檔案只在使用者電腦」或無私人地址的保證。沒有開啟保留行程的程式路徑；本次沒有執行 E1、E2、真實 LLM，亦沒有將離線通過寫成那些工作的結果。

H-4：缺油量、非有限油量、超範圍、錯型別、錯日期／時間、無路線輸入、錯 GPX ref、無 GPX 的 turnaround 都有明確錯誤；0 合法且沒有預設滿油。壞 tzinfo 的原例外被固定訊息取代並無 chain。依本票 operating scope，逾時／工具失敗、Planner 改寫狀態、規則 5 顯示鏈、路線採用守門屬 PLN-3～6／既有 validator，不把本票測試標為已驗證那些行為。

## 7. Executor concerns 的獨立處置與 DA routing

| Concern | 本次判斷與 disposition | Owner／所需 authority |
| --- | --- | --- |
| C-1 | **DA routing：QDA-33-01。** 已驗到當前解讀，但 GD-1 的自然語句不能唯一決定 16 字元是否包含末段數字，及數字到「號」之間空白是否計入。不能以「只會多擋」取代語義確認。 | Design Authority；Orchestrator 轉達並承接 decision record |
| C-2 | **DA routing：QDA-33-02。** 實作照 GD-1 擋下兩種例子；SPEC-001 §7.12 item 2 又說公路寫法不得被擋。不能自行認定所有公路例外已由三個指定案例窮盡，也不能自行放寬 regex。 | Design Authority |
| C-3 | 混合處置：**終端 digits 字元集交 QDA-33-03**；零寬前綴／黏連路徑在 R-29 明確的切詞／開頭判斷內，與 V-9 一致；零寬插入字元也不符合 GD 的 accepted 字元樣式，屬已知限制。沒有要求 PLN-1 自行擴張。限制例子交 G-APP／G-DOC；UN-2a／LM-6 依既有分工承接。 | DA（QDA-33-03、限制說明）；PLN-2／5 Executor 依既有契約實作，Orchestrator 傳遞 |
| C-4 | 在契約內：FM-2 沒要求欄位識別子或每個 naive datetime 各一個錯誤。結果可由代碼處理；若 G-APP 需要新欄位，先由其 DA derive。無必要修正。 | G-APP DA（需要時）；本票無待修 finding |
| C-5 | 在本票範圍內：嚴格拒絕子類別是 fail closed 的介面選擇，接受 int 亦符合 Python float 輸入慣例；沒有要求支援 numpy／pandas。未獨立驗證 Streamlit 所有元件的回傳型別，故不沿用其斷言作產品證據。 | G-APP Executor／DA，在組表單時驗證轉型 |
| C-6 | 在契約內：FM-1 是封閉列舉，FM-2 沒有 invalid_trip_type／invalid_data_mode 代碼。固定訊息的 ValueError 明確拒絕、沒有回顯；本次 sentinel 探測亦確認。**不需要新增 DA requirement，也不需為此新增表單代碼**。 | G-APP 依公開型別介面處理；本票無必要修正 |
| C-7 | 在契約內：只匯入既有合成 helper，沒有修改既有測試。依賴 helper 的維護風險可由正常測試捕捉，沒有證據要求另建 framework 或 fixture 模組。無必要修正。 | 將來修改 helper 的 Executor；Orchestrator 傳遞 |

具體待裁問題（routing signals，不是 implementation findings，無 blocking severity）：

1. **QDA-33-01（GD-1；C-1）**：請明定 16 字元只計「街道用語到最後一段數字之前」的 filler，還是包含最後一段數字／至「號」前的全部字元？最後數字與「號」之間是否允許不限長度 whitespace？現有 `路＋16 spaces＋7號`、`路＋40 digits＋號`、`路7＋40 spaces＋號` 均擋；DA 應給可判定的正反例，不能由 Reviewer 擅選解讀。
2. **QDA-33-02（公路例外；C-2）**：`合成路 3 號線`、`快速道路 1 號` 符合 GD-1 時，是否視為 §7.12 item 4 容許的誤擋，或 U-1／item 2 的「公路寫法不得被擋」仍要求例外？若需例外，請定義可辨識樣式與驗收案例；若容許誤擋，請確認與上位文字的銜接。
3. **QDA-33-03（數字字元集；C-3）**：NFKC 後，GD-1／GD-2 及 `has_high_precision_decimal` 的「數字」是否限定 ASCII `[0-9]`？中文數字是否只允許在 GD-1 filler，不作最後門牌／樓層數字？若應含 Unicode Nd 或中文終端數字，請寫出有限的操作定義及正反例。GD-3／GD-5 已由 R-29 固定共用 plan 的現有語義，不應由本票另寫判斷式。

以上三項未由本 Reviewer 裁決，也未標為已結案。依治理 §4.2 不把契約不足改列 blocking defect；本票 completion 的 P6 應由 Orchestrator 取得 DA decision record 後核對。PASS 不代表這些 design questions 已獲處置，不自動代表 Ticket／Spec／run completion。

## 8. NOT VERIFIED／NOT RUN

| ID | 項目與理由 | Required authority／owner |
| --- | --- | --- |
| NV-33-BIND | 本次 R1 完整 model／effort／sandbox 與存取 rollout、record hash、Executor 全程 dispatcher binding 核對：subject 尚無本次 R1 事件，事件 49 只有 Executor 派工。沒有為取得證據而存取 worktree 之外的 session 路徑 | dispatcher／Orchestrator，依 Bindings §3.3、§3.6，在採用前記入本 run 的對應事件；若 mapping 不符依治理修復／替代 |
| NV-33-ISSUE | GitHub Issue #33 的遠端現況與原文位元組 hash；只使用 pack 的原文及 run record 引用，未連網重查 | Orchestrator 承接已有 Issue 原文 evidence；本次不需網路 |
| NV-33-REAL | 真實 GPX、保留行程、住家位置或真實使用分布上的保護效果。沒有逐路徑授權，不取得私有資料 | **acceptor**（RB-7）；擴大樣式與限制說明由 DA |
| NR-33-LIVE | 真實 LLM／HTTP／API、正式 E1 Lite／E2、費用與實際模型表現：**NOT RUN**，本票不需要且本次禁止 | **acceptor**（RB-3／RB-4、正式實驗指示） |
| NV-33-INTEGRATION | PLN-2 UN-2a、PLN-5 LM-6、PLN-6 計數假 PlannerSteps 與正式入口、G-APP／G-E2／G-DOC 接線：尚非本票交付；本次只驗表單與 guard、共用 plan 相容性 | 既有分工的 Executor／DA；Orchestrator 派工及 SPEC-PLN SIA |
| NV-33-MUT | Executor 的 62 項 mutation checks 未重做；腳本及完整 evidence 不在此 worktree 的交付中。沒有依該主張建立本次 verdict，也沒有為重做而改任何程式 | Executor／Orchestrator（資訊承接）；本次 evidence 由獨立測試與探測提供 |
| NV-33-ALL | 全部 Unicode／全部輸入的全稱保證：未窮舉；有限案例與規格明列的 7.12 item 5 限制如上 | DA（語義與 assurance）；不宣稱私人位置必定擋下 |

本次審查沒有發現違反明確 AC 的 blocking defect。產物保持唯讀；尚待 DA 與 dispatcher 的事項已分別列出 authority，沒有要求使用者重複授權，也沒有代行 phase acceptance、release 或實驗驗收。

Verdict: PASS
