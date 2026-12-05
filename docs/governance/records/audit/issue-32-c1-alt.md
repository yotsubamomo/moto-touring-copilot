# Issue #32（SPEC-VAL VAL-3，規則 5）cycle 1 Alternate Independent Review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 針對 `873e37a` 接受）→ SPEC-VAL v1（`derivation-spec-val.md` R5-1～R5-6、§4.10 引用、§6.0、§6.3、§13 CL-VAL-1～CL-VAL-15）→ Issue #32；Design Authority 的裁決 `decision-20261121-issue32-qda.md` 第 1～10 節全文（R-32-1～R-32-27、表 A～E、INV-V／R／D／J／T、L1～L7）；`derivation-spec-con.md` 的 TX-EXPL、TX-CPLABEL、DF；`derivation-spec-pln.md` 的 AS-3、AS-4、CL-PLN-3、CL-PLN-4 |
| Issue evidence | 派工 pack 的 Issue 內文檔，自行計算 SHA-256 `e89d8c96fe0e904f580085d164135ee57e607d09bcd9bdfd930e6f0022fb1efe`，與 run record 第 4 節 VAL-3 列相同；沒有呼叫 GitHub |
| Subject | branch `oc1-run4-pln`，commit `998bf9a`。R1 之後的程式變更在 `c7a79ac`、`a5c89c2`、`aa42756`（`git log --oneline cacc759..998bf9a -- src tests` 只有這三個）。審查時的 HEAD 是 `979c7ae`：`git diff 998bf9a..HEAD --stat` 只有 `docs/governance/records/run/run-20261120-oc1-run4.md`（record-only），`git diff --quiet 998bf9a HEAD -- src tests` 成立，所以在 HEAD 的工作目錄上執行的結果就是 subject 的結果 |
| Audit kind | **Alternate Independent Review，cycle 1，本 cycle 唯一的一次**（治理 §4.4）；不是 R1，不是 Spec Integration Audit，不是 Final Adjudication |
| Role | `alternate_reviewer`（`gov-alternate-reviewer`） |
| Assurance | Formal；H-4（規則 5 與說明的顯示關卡） |
| 日期 | 2026-11-21 |

**結論。** R2 留下的 blocking finding R2-32-01 **已解決**。R2 之後依 escalated DA 裁決所作的修改（R-32-14～R-32-27）與契約**逐項相符**：表 A 的全部案例、R2 第 7、8 節的全部反例都得到 DA 表中的結果；依 CL-PLN-4 以真實 `plan` 程式組成的固定模板在本 reviewer 自行產生的 18,000 組名稱（含與時間、分鐘、公里相同的數字名稱）下全部 PASS。沒有找到修改直接造成或暴露的 blocking defect。範圍只有授權的三個檔。C-15～C-20 都不阻擋。另記一項給 Design Authority 的 routing signal（QDA-ALT-32-01，non-blocking）與一項 Low 的紀錄不符（N-ALT-32-01）。**沒有未解的 blocking finding。**

INV-T 的全稱敘述仍是 DA 的論證加上列舉與產生的測試；本檔的執行結果同樣只是有限集合上的證據，不得記為窮舉。

## 1. Assurance

### (a) Context independence（治理 §2.3 四項 properties）

| Property | 滿足方式與證據界線 |
| --- | --- |
| Independent context | Fresh 派工的 subagent context，沒有繼承 Executor、Primary Reviewer 或 Design Authority 的對話。讀了他們的正式紀錄（R1、R2、worklog 第 13～15 節、decision record、run record 事件 28～40），其結論一律當成待驗證主張：先依契約原文自行寫出規則 5 步驟 1～7 的獨立參考實作與表 A、表 D 的自行轉錄，再與受審程式比對，而不是以 Executor 的測試結果為依據 |
| Verifiable binding | 以 `gov-alternate-reviewer` 派工（Bindings m3 O-5：`claude-fable-5-2`／`high`；本專案不採用 E-AR）。本檔不自述 binding 已核對：全程 transcript 的 (model, effort) 由派工者依 Bindings 第 3.6 節核對並記入 run record（NV-ALT-32-01）。派工事件是 run record 事件 40 |
| Autonomous access | 自行讀取 repo 的原始檔與 git 物件，自行執行完整 pytest、指定的兩個測試檔、AST 檢查、隔離匯入與記憶體內的探測（第 3 節）。入口只有派工 pack 的路徑與識別。沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程；沒有執行 `experiments/` 的腳本；沒有網路或 API 請求 |
| Self-written record | 本檔由本 reviewer 以自己的 Write 工具寫入 Bindings 第 7 節的 audit 路徑；沒有派工 subagent，沒有由 Executor 或派工者代寫 |

### (b) 各 assignment 的實際 model

| Assignment | 實際 model／effort | 證據（派工者的核對紀錄） |
| --- | --- | --- |
| Executor `a7d080129d8e6cd46` | `claude-opus-5-5`／`high` | run record 事件 39：全程 335 則，集合只有一個元素（派工內容所述相同） |
| Primary Reviewer R1 | Codex `gpt-6.1-sol`／`high` | run record 事件 30，thread `01a1fa33-5ea7-7b03-acba-b4af9fe6a4fd` |
| Primary Reviewer R2 | Codex `gpt-6.1-sol`／`high` | run record 事件 35，thread `01a1fa67-dd07-71e2-bcd3-6b183332c4b8` |
| Escalated Design Authority `a7333c1b9d7416242`（契約第 10 節的作者，不是 review 角色） | `claude-fable-5-2`／`xhigh` | run record 事件 38，117 則 |
| 本 Alternate Review | `claude-fable-5-2`／`high`（definition 的 mapping；實際值待派工者核對） | NV-ALT-32-01 |

Executor（`claude-opus-5-5`）、Primary（`gpt-6.1-sol`）與本 review（`claude-fable-5-2`）三者的 model 不同，所以不記「無 model diversity」。Bindings 第 5 節沒有宣告任何 diversity 關係，本檔只記載實際 model，不主張 diversity。另記一項事實：本 review 與寫定 CL-VAL-10～15 的 escalated DA 是同一個 model（`claude-fable-5-2`），這兩者之間無 model diversity；本 review 對該裁決的核對因此以可重現的執行結果為主（第 3 節），不以對論證的同意為依據。上表各列的 binding 都引用派工者的紀錄，本 reviewer 沒有存取 transcript 或 rollout。

## 2. Grounding 與範圍

讀過：root `CLAUDE.md`；Bindings m3 全文；治理本文 §2.3、§2.5、§4.2～§4.6；Issue #32 內文；`derivation-spec-val.md` 全文；`decision-20261121-issue32-qda.md` 全文；`derivation-spec-pln.md` 的 AS-3、AS-4、CL-PLN-3、CL-PLN-4；`audit/issue-32-c1-r2.md` 全文；`worklog/issue-32.md` 第 13.1、14.6、15 節；run record 事件 28～40；`src/moto_copilot/validator/rule5.py` 全文、`validator/__init__.py` 的差異、`plan/texts.py` 全文、`contracts/schemas.py` 的三個 ID 樣式；`tests/test_validator_rule5_val3.py` 的替身函式與 `a5c89c2..998bf9a` 的完整差異；`tests/test_plan_con2.py` 的合成物件。

本 review 只判斷 R2 之後剩餘的事項與修正直接造成或暴露的問題，沒有重跑完整的 R1，也沒有重開 #28～#31。

## 3. 實際執行的指令與結果

全部在 repo 根目錄執行。Python 一律加 `PYTHONDONTWRITEBYTECODE=1`，pytest 加 `-p no:cacheprovider`。探測腳本放在本 session 的 scratchpad（repo 之外）的 `alt32/` 下，以 `PYTHONPATH=src .venv/Scripts/python.exe <腳本>` 執行；repo 內沒有建立或修改任何檔案，結束時 `git status --short` 仍只有原本就未追蹤的 `docs/review/ui-delta-review-20261120.zip`。舊版模組以 `git show a5c89c2:…` 讀入記憶體，沒有 checkout。沒有任何 git 寫入操作。

| # | 檢查 | 結果 |
| --- | --- | --- |
| 1 | `.venv/Scripts/python.exe -m pytest -q` | exit 0，**8403 passed in 138.88s** |
| 2 | `.venv/Scripts/python.exe -m pytest -q -rxX tests/test_validator_rule5_val3.py tests/test_rule3.py` | exit 0，**2030 passed in 10.70s**（1,937＋93）；沒有 xfail／xpass 的列 |
| 3 | AST 掃描 `tests/` 全部 `.py` 的 `skip`、`skipif`、`xfail`、`importorskip`、`SkipTest` | 0 個 |
| 4 | `git diff --name-only cacc759..998bf9a`；`-- src tests`；`git diff --check` | 程式與測試只有 `src/moto_copilot/validator/rule5.py`、`src/moto_copilot/validator/__init__.py`、`tests/test_validator_rule5_val3.py`；其餘 7 個都在 `docs/governance/records/`；`--check` exit 0 |
| 5 | `validator/__init__.py`（`cacc759` 對 `998bf9a`，AST） | `_LAZY` 只增加 `is_mask_eligible`、`is_road_name_usable` 兩個鍵，沒有移除或改值，原有鍵的順序不變；去掉模組說明與 `_LAZY` 的字面值之後兩版 AST 完全相同 |
| 6 | `rule5.py` 的 14 個既有函式（`_value_sets`、`_checked`、`rule5_result`、`_checked_at`、`rule5_attempt`、`_sc1`、`_written`、`_field`、`_mapping`、`_sequence`、`_strings`、`_time`、`_number`、`_integer`）對 `cacc759` 的 AST | 全部相同（R5-1 的值集合、輸入核對與兩個輸出函式沒有改變） |
| 7 | `rule5.py` 的匯入、呼叫與 `raise`（AST） | 匯入只有標準函式庫、`..plan` 與 `.results`；沒有 `open`、`print`、`eval`、`exec`；26 個 `raise` 都是固定文字加欄位名稱，沒有回顯值 |
| 8 | 隔離匯入：`python -I -c`（只插入 `src`） | 只匯入 `moto_copilot.validator` 時 `rule5` 沒有載入；取用全部公開名稱後載入；`anthropic`、`moto_copilot.planner`、HTTP 相關模組的命中都是空清單；`isolated = 1` |
| 9 | 測試函式保留（AST，`cacc759`／`a5c89c2`／`998bf9a`） | 55／75／90 個，沒有任何一個消失。`a5c89c2` 的測試函式中 AST 有改變的恰好 8 個，加上模組層級的 `R1_PROBES` 清單，就是表 E 的九組。`a5c89c2` 有而 `998bf9a` 沒有的字串常數只有 6 個：替身函式說明的一行、`٩٣`、`٩٩٩`、`९९९`、`๑`、`￼ 分鐘`，各自對應 E4、E6、E9 的期待值改動 |
| 10 | **表 A（自行由 decision record 10.5 轉錄，使用自建的合成候選與路線摘要）** | 47 列、63 個案例，`untraceable` 與表中**完全相同**，0 個不符 |
| 11 | **R2 第 7 節 QDA-R2-32-01 的反例**：`tests/test_plan_con2.py` 的 `plan_result()` 只換 `route.road_names`，`plan.validate_plan_response` 回傳空清單，模板由本 reviewer 依 CL-PLN-4 以真實的 TX-EXPL、DF、`checkpoint_label` 組成 | `["330"]`、`["1"]`、`["00"]`、`["84.0"]`（另加 `["加油"]`、`["台9線"]`）全部 PASS；`["330"]` 的模板文字與 DA 寫的逐字相同；加上沒有名稱的站（S4）與 S5 之後同樣 PASS |
| 12 | **R2 第 7 節 QDA-R2-32-02 與第 8 節 C-16 的探測** | `["61"]`：「台61線」「國道61號」「縣道 61」「61 分鐘」「61 minutes」「61 meters」「61 h」都 FAIL，片段是整個道路寫法或「數字＋單位」；`…-CP020`、`-CP021`、`-CP09`、`-CP020.20`、`-CP02 分鐘／km／meters／h` 都 FAIL（`020`、`021`、`09`、`020.20`、`02 分鐘` 等）；`["999 公里"]` 的「999 公里」FAIL；`ab1`／`b12` 對 `ab12` 兩種順序都是 `("12",)`，`61x`／`x12` 對 `61x12` 兩種順序都是 `("61", "12")` |
| 13 | **R2-32-01／CL-VAL-14** | `٩` → `("U+0669",)`；`९` → `("U+096F",)`；`٩٩٩ 公里` → `("U+0669 U+0669 U+0669", "￼ 公里")`；`٩٣ 與 ๑` → `("U+0669 U+0663", "U+0E51")`；`٩`＋U+200B＋`٩` → 三個片段；BMP 之外的 Adlam 數字 → `("U+1E950",)`；`rule5_attempt(1, "planner", …)["untraceable_values"] == ["U+0669"]`；`rule5_result` 通過 `plan.validate_rule_result` |
| 14 | **表 D（自行轉錄）與兩個判斷式** | `is_road_name_usable` 成立 11、不成立 13，`is_mask_eligible` 成立 6、不成立 14，全部與表相同。7 種非字串 × 2 個判斷式：都是 `TypeError("name must be a str")`，`args` 只有這一個字串，`__cause__`、`__context__` 都是 `None`。兩者在 `_LAZY`、`__all__`、`dir()` 中，與 `rule5` 模組的物件相同 |
| 15 | **差異比對：受審的 `check_traceability` 對本 reviewer 的獨立參考實作**（依 R5-1～R5-6、CL-VAL-2～15 的原文自行寫出步驟 1～7 與 CL-VAL-11、CL-VAL-12；值集合取自第 6 列確認未改的 `_value_sets`）。隨機文字與 0～4 個道路名稱、0～4 個 `mask_names`，片段集合含單位、標點、括號、引號、識別碼、全形字、格式字元、其他文字系統的數字與數字 7 | 種子 3207：20,000 組；種子 911：40,000 組。`untraceable` **0 組不同**（其中 PASS 的文字 3,226＋6,361 組）；兩個判斷式 0 次不同 |
| 16 | **INV-T、INV-J、INV-V、INV-R**：模板由本 reviewer 依 CL-PLN-4 第 1～3 點以真實 `plan` 程式組成；名稱三成五取自模板本身的子字串；7 組時間與餘裕（含 S2b、餘裕 0 與 59 秒）、12 種里程、6 種路線識別碼（含 `R01` 這種形式）、0～3 座站、S5 的規則 1～4、0～6 個另外的 `mask_names` | 種子 77：6,000 組；種子 20261121：12,000 組。模板 FAIL **0 組**（S3r 8,222 組、S3 9,778 組；以名稱指名的站 6,901 座、以代號標籤指名的 20,098 座）；`check(T + P)` 與分開檢查不同 0 組；R5-3 的比對結果被遮到 0 次；道路寫法被切開 0 次；`_masked` 對參考實作 0 次不同（每組比對 2 份文字） |
| 17 | 名稱清單的順序與重複（C-16） | 4,000 組文字各 3 種打亂並加入重複名稱的變體，共 12,000 次，結果不同 0 次 |
| 18 | **手寫的對抗性文字 58 列**（數字名稱接單位、換行與全形空白、括號、正負號、小數與千分位、日期、時間、識別碼的前後綴與大小寫、把道路寫法或數值拆成數個名稱） | 56 列 FAIL。2 列 PASS，逐一核對後都是契約的正確結果：`：61%。` 的 61 在合成候選的百分比集合中（是探測的預期寫錯，不是 defect）；`：5`＋換行＋`。公升` 是只有數字的道路名稱寫在「：」與「。」之間（L1） |
| 19 | 錯誤路徑 15 項（`mask_names` 是字串、集合、`None`、含非字串；`road_names` 是字串、含 `None`；四個識別碼位置的畸形值、結尾換行、非字串、缺鍵；`text` 不是字串） | 全部是固定訊息的 `TypeError`／`ValueError`，沒有回顯 sentinel，`__cause__`、`__context__` 都是 `None`。輸入物件沒有被修改 |
| 20 | 回歸：`a5c89c2` 的模組（由 git 讀入記憶體）對 subject，在沒有任何名稱的文字上（只比較步驟 1、2、4～7） | 30,000＋40,000 組，PASS／FAIL **0 組不同**；片段內容不同的 1,572＋2,031 組都來自 CL-VAL-14 的碼位格式與 CL-VAL-2 新認得的單位。步驟 6 的 14 個樣式在 30,000 個字串上的比對範圍 0 個不同。CL-VAL-2 的樣式只在 `個小時`、`h`、`meter(s)`、`metre(s)` 上不同，與 decision record 10.3「行為差異只有」一句相符 |
| 21 | 記憶體內的 mutation 抽查 5 項（只改已載入的模組物件，不寫檔） | 全部被測試抓到：(b1) 整個拿掉 → `test_cl_val_7_…[CP05]`；受保護片段拿掉 → 表 A 的 A21；U4 拿掉 → `test_ac4_digits_inside_a_masked_road_name_are_not_values`；碼位改回原字元 → `test_the_text_may_hold_u_fffc`；`mask_names` 的數字端點條件拿掉 → 表 B `[stations5-roads00]`。第一個失敗的測試與 worklog 15.5 的 P15、P14、P03、P04 相同（U4 那一項因 shell 編碼使「。」的字面值失效，實際上同時拿掉了 U3，只作為 U4 的佐證） |
| 22 | A4 的前提：對全部碼位（surrogate 除外），固定字元「：」「、」「在」「（」「。」之後接該字元、該字元之後接「、」「。」「加」「）」，NFKC 是否等於各自 NFKC 的相接 | 0 個例外（只檢查單一碼位的相鄰，不是任意字串） |
| 23 | 表 C 的另一種讀法（片段清單去掉 `17`，以測試檔自己的產生函式重新產生 2,000 組） | C1、C2、C3 不成立的 0 組 |
| 24 | 11,400 個字元的文字（不是契約項目） | 0.39 秒 |

另執行一次 `git ls-files` 加樣式比對，只輸出筆數：追蹤中的 `.env`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/` 路徑是 0 筆。這是 Bindings 第 5 節 release gate 所列的檢查，沒有讀取或列出 `data/` 下的任何內容。

## 4. 各項的判斷

### 4.1 R2-32-01（Medium，blocking）——**已解決**

- **契約：** CL-VAL-3、CL-VAL-14（decision record 10.2.3）：CL-VAL-5 (ii) 的每一段連續的其他文字系統數字是一個片段，記為各字元的碼位，以一個 ASCII 空白相接；片段數、順序與 FAIL 的判定不變。
- **程式：** `rule5.py` 的步驟 2 以 `record=lambda m: _code_points(m.group(0))` 呼叫 `_scan`；`_code_points` 是 `" ".join(f"U+{ord(char):04X}" …)`，(i) 也用同一個函式。
- **獨立重現：** 第 3 節第 13 列。R2 指出的單字元 `٩`、`९` 與 `٩٩٩ 公里` 都得到契約的內容，`rule5_attempt` 原樣帶出。
- **測試：** R2 指出的兩處錯誤期待值已依表 E 的 E4、E6 改正；表 A 的 A36 另有三例。把碼位改回原字元的 mutant 被抓到（第 21 列）。
- **判斷：** finding 當時有效，分類（Medium、blocking）正確，現在已解決，沒有殘留。

### 4.2 R-32-14～R-32-27（CL-VAL-10～15 與 CL-PLN-4 的替身）——**與契約相符**

| 要求 | 判斷與證據 |
| --- | --- |
| R-32-14（CL-VAL-10） | `UNIT_TABLE` 是唯一的單位表（九列，寫法與 10.3 的表逐項相同）；R5-3 的單位樣式、`MASK_BEFORE_UNIT`、`UNIT_WORDS_IN_NAME` 都由 `_unit_writing` 產生。模組中另一處單位清單只有 R5-3 (a)「中文數字加單位」自己的六個，契約明文允許。行為差異與 10.3 所述相同（第 20 列） |
| R-32-15（CL-VAL-11、CL-VAL-15） | `_usable`（U1～U4）、`_usable_mask_name`（可用、CL-VAL-6、首尾不是 ASCII 數字）、兩個公開判斷式與固定訊息的 `TypeError`：第 14、15 列 |
| R-32-16（CL-VAL-12、CL-VAL-13） | 受保護的片段（P1～P6、步驟 6 的同一組樣式、`規則\s*[1-5]`、數字串，去掉前後空白）、(b1) 的三種情形、(b2)、重疊出現處與聯集，都在步驟 2 之後的同一份文字上判斷；沒有依序替換。步驟順序是 NFKC → (i)(ii) → 遮蔽 → R5-4 → CL-VAL-2 → R5-3 → (v)。與獨立參考實作在 60,000 組文字與 36,000 份遮蔽結果上沒有任何不同（第 15、16 列） |
| R-32-17（CL-VAL-14） | 4.1 |
| R-32-18 | 第 5 列：只增加一個名稱（連同 R-32-11 的一個，共兩個）；延後載入的行為不變（第 8 列） |
| R-32-19 | 模組說明寫了步驟 3 的可用名稱、可以遮蔽的出現處與聯集、單位表的用途、L1～L5 的內容，保留「This is pattern matching; it does not claim to find every error in an explanation」；沒有寫成數字都已驗證 |
| R-32-20（表 A） | 測試檔 47 列、63 例；本 reviewer 自行轉錄的 63 例結果相同（第 10 列） |
| R-32-21（表 B） | 18 × 8 個參數組合，每個內含 2 × 5 × 3 × 2，共 8,640 組；替身函式以 `validator.is_road_name_usable` 決定 S3／S3r、以 `validator.is_mask_eligible` 決定名稱或代號標籤，並斷言形狀；R2 的原例與反向案例都在。各維度的值與 10.5 的表逐項相同 |
| R-32-22（表 C） | `random.Random(20261121)`，2,000 組；片段清單與 10.5 逐項相同（含 `17`，見 C-18）；C1、C2、C3 都斷言 |
| R-32-23（表 D） | 第 14 列 |
| R-32-24（表 E） | 第 9 列：改動的既有斷言恰好是表 E 的九組，每一項的新期待值與表 E 相同；沒有刪除案例；表 E 之外沒有改動既有斷言 |
| R-32-25 | worklog 15.5 有對照表；本 reviewer 抽查 5 項，結果與其記載相符（第 21 列）。其餘 mutation 的數字是 Executor 的 self-verification，沒有獨立重跑（NV-ALT-32-02） |
| R-32-26 | worklog 第 15 節具備所列各項 |
| R-32-27 | 4.4 |

**R2 的反例是否都得到表 A 的結果：** 是（第 10～12 列）。

**依 CL-PLN-4 組成的固定模板：** 以真實的 `plan.texts`、`fmt_time`／`fmt_minutes`／`fmt_km` 與 `checkpoint_label` 自行組成，不使用測試檔的替身函式；與模板中的時間、分鐘、公里相同的數字名稱（`330`、`1`、`0`、`00`、`84.0`、`08:00`、`11:30`、`17` 等）、模板自己的子字串、識別碼片段、以數字開頭或結尾的站名都在產生範圍內。18,000 組全部 PASS（第 16 列）。這是有限集合上的執行結果，INV-T 的全稱敘述仍依 L7。

### 4.3 修正直接造成或暴露的回歸——**沒有找到 blocking defect**

- **Fail-open。** 每一個被遮蔽的位置都在一個「可用的名稱或結構識別碼」合乎 (b1)、不切開受保護片段的逐字出現處之內（程式的寫法如此，並與參考實作一致）；R5-3 的比對結果被遮到 0 次，道路寫法被切開 0 次。第 18 列的 56 列對抗性文字都 FAIL。相對於 `a5c89c2`，沒有名稱時 PASS／FAIL 完全相同（第 20 列）。仍然 PASS 的情形都在 L1～L3 之內，或是第 5 節的 QDA-ALT-32-01。
- **Fail-closed 與錯誤處理。** 不能檢查的輸入仍是固定訊息的錯誤，不會成為 PASS；新增的程式路徑沒有回顯值、沒有例外鏈（第 7、14、19 列）。純函式、輸入不修改、匯入限制與 E-9 都維持。
- **R1 已接受的行為。** `_value_sets` 等 14 個函式的 AST 不變；既有的 AC(1)～(8) 測試除表 E 外沒有改動並全數通過；`tests/test_rule3.py` 沒有變更，93 個通過。
- **固定模板。** 4.2。

### 4.4 範圍——**確認**

`git diff cacc759..998bf9a -- src tests` 只觸及 `validator/rule5.py`、`validator/__init__.py`（只有兩個延後載入的名稱與模組說明的名稱清單）、`tests/test_validator_rule5_val3.py`。FM-6 的檔案、`plan/`、`sources/`、其他 `validator/` 模組、其他既有測試都不在差異中。

### 4.5 Executor 的 concerns C-15～C-20

| # | 判斷 | 是否阻擋 Ticket completion |
| --- | --- | --- |
| C-15（識別碼不合格一律 `ValueError`，含型別錯誤） | **在契約內。** R-32-8 寫明「不合格是固定訊息的 ValueError」；與 R2 的判讀相同。第 19 列確認非字串、缺鍵、結尾換行都被拒絕且不回顯 | 否 |
| C-16（同長名稱的遮蔽順序） | **已由 DA 裁決並實作**（10.2.2：聯集，順序與長度沒有語義）。A14～A17、A47 的兩種順序與第 17 列的 12,000 次變體都沒有差異。這項 concern 不再成立 | 否 |
| C-17（第 13.4 節 N01 的錯誤證據） | **在契約內。** 更正方式與 R2 的判讀相同；本 review 不採信舊證據，也沒有依賴任何 mutation 的總數（NV-ALT-32-02） | 否 |
| C-18（表 C 寫「沒有數字 7」但列出 `17`） | **契約文字的不一致，屬 Design Authority 的文件問題（required authority = Design Authority，更正或知悉即可）。** Executor 照列出的片段實作並以測試記下這一點，做法在契約內。兩種讀法下 C1～C3 都成立（測試檔的 2,000 組，以及第 23 列去掉 `17` 的 2,000 組），所以這個不一致不影響任何結果 | 否 |
| C-19（「點」維持 `[0-9]+\s*點`；小時沿用 `a5c89c2` 的數字寫法） | **在契約內。** 10.3 寫明相對於 `a5c89c2` 的行為差異「只有」CL-VAL-2 與 CL-VAL-6 新認得的四種寫法，所以步驟 6 的樣式必須與 `a5c89c2` 相同；第 20 列確認 14 個樣式的比對範圍沒有不同。把小時改成 R5-3 (a) 字面寫法的參考實作，在 60,000 組文字上 PASS／FAIL 0 組不同，片段內容不同 158 組；唯一看得到的差別是名稱的可用性（例如 `1,5 小時`：現行寫法可用，字面寫法不可用），已併入 QDA-ALT-32-01 交 DA 知悉 | 否 |
| C-20（INV-T 只在 8,640＋2,000 組上執行） | **在契約內。** L7 與 R-32-SIA-1 明文規定 INV-T 是論證加列舉與產生的測試，不得記為窮舉。本 review 另外的 18,000 組與第 22 列只是增加證據，同樣不是窮舉（NV-ALT-32-04）。Owner：SPEC-VAL 的 SIA（R-32-SIA-1）、G-DOC（R-32-DOC-2） | 否 |

## 5. Routing signal 與 non-blocking 事項

### QDA-ALT-32-01——給 Design Authority 的 routing signal（不是 implementation finding；non-blocking）

受審程式在下列兩點上與契約原文一致（本 reviewer 依契約寫的參考實作得到相同結果），所以不是 defect；它們是 L1 字面涵蓋、但 10.4 沒有舉例的情形，是否要列入 L1～L7 的說明或在之後的 SPEC-VAL 修訂中收緊，屬設計判斷。**Required authority = Design Authority。**

1. **U4 沒有涵蓋「CL-VAL-9 不算數值片段」的寫法。** 名稱 `1,5 公里`、`1.2.3 公里`、`1,5%`、`1,5 小時` 中，R5-3 的樣式沒有比對結果（數值片段不得從「數字＋`.` 或 `,`」之後開始，逗號後也不是三位數），所以它們是可用的名稱。`road_names = ["1,5 公里"]` 時「距離：1,5 公里。」PASS（「約 1,5 公里。」因邊界不合而 FAIL）。這與 U4 要擋下的 A12、A13（`999 公里`）是同一類的觀感，只是數字的寫法不同。前提是工具提供的道路名稱恰好是這種字串；真實路線引擎的名稱仍 NOT VERIFIED（SPEC-R1 NV-1，R-32-RTE-1）。
2. **路線識別碼之後接 `-` 的較長字串。** `RS-0a1b2c3d4e-CP0.20` 與 `RS-0a1b2c3d4e-CP08:00` PASS：`route_id` 的出現處合乎 (b1)（右端是英文字母，鄰字 `-` 可以），剩下的 `0.20` 是 CL-VAL-5 (v) 的例外、`08:00` 在時間集合中。表 A 的 A10 已表明這個前綴會被遮蔽；`…-CP3`、`…-CP02 0.20`、`…-0.20` 都 FAIL。

兩點都不影響固定模板（INV-T），也不是 R2 之後的修改放寬出來的（遮蔽相對於 `a5c89c2` 只減少）。不阻擋 #32；由 Orchestrator 轉交 DA，可併入 R-32-DOC-2、R-32-RTE-1 或 R-32-SIA-1 處理。

### N-ALT-32-01——Low，non-blocking

worklog 15.3 寫表 A「共 64 例」，實際是 63 例（`pytest --collect-only -k test_table_a_r2_probes` 收集到 63 個；47 列齊全）。只是紀錄中的計數，不影響任何判定。Disposition：由 Executor 或 Orchestrator 在下一次更新 worklog 時更正；不延長本 cycle。

### 對 Ticket completion 的說明

本 review 沒有留下阻擋 completion 的事項。Audit closure 不豁免治理 §3.8 與 orch-default §7 的其他完成條件：decision record 10.6 的後續要求（R-32-PLN5-2、R-32-PLN6-4、R-32-PLN6-5、R-32-KB-2、R-32-SRC-2、R-32-RTE-1、R-32-DOC-2、R-32-SIA-1）由 Orchestrator 傳遞到各自的 Ticket；本 review 的 binding 由派工者核對（NV-ALT-32-01）。

## 6. NOT VERIFIED

| ID | 項目與原因 | Owner |
| --- | --- | --- |
| NV-ALT-32-01 | 本 Alternate Review 全程 transcript 的實際 (model, effort)，以及第 1 節 (b) 各列的 binding：本 reviewer 沒有存取 transcript 或 Codex rollout，引用的是 run record 的核對紀錄 | 派工者／Orchestrator（Bindings 第 3.6、3.3 節） |
| NV-ALT-32-02 | Executor 的 mutation 腳本、完整輸出與「113 項中 110 項 KILLED」等總數：在 repo 之外，沒有重跑；只抽查第 3 節第 21 列的 5 項 | Orchestrator（self-verification evidence 的保管） |
| NV-ALT-32-03 | 真實路線引擎的道路名稱、真實加油站名稱、真實 Planner（API）輸出下的表現；PLN-6 實際的模板組裝、`mask_names` 的來源與顯示鏈（尚未實作）。本 review 只用合成資料與自行組成的模板 | acceptor（NV-1 的資料與任何 API 支出的授權）；Design Authority 與 Orchestrator（PLN-5、PLN-6、G-KB、G-SRC 的 Tickets） |
| NV-ALT-32-04 | INV-T、INV-J、INV-V、INV-R 的全稱敘述：只在有限的列舉與隨機集合上執行；A4 只檢查了單一碼位的相鄰 | SPEC-VAL 的 SIA（R-32-SIA-1）；G-DOC（R-32-DOC-2） |
| NV-ALT-32-05 | GitHub 上 Issue #32 的現況：沒有連網，使用派工 pack 的內文檔（SHA-256 與 run record 相同） | Orchestrator |

## 7. 交付界線

沒有修改實作、測試、契約或 gates；沒有 stage、commit 或任何 git 寫入操作；沒有派工 subagent。唯一新增的檔案是本 audit record。本檔不是 Final Adjudication，不作 Ticket completion、phase acceptance 或 release authorization；QDA-ALT-32-01 的設計判斷屬 Design Authority。

VERDICT: CLOSURE
