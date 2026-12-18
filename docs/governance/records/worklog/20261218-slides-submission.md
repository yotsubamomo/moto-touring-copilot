# Worklog：W-SLIDES-SUBMIT（2026-12-18）

| 欄位 | 內容 |
| --- | --- |
| Lane | Lightweight，一個 execution unit |
| 角色 | Executor（`gov-executor`，由主 session 派工） |
| Branch／起點 | `final-submission-20261218`，`837bbd8` |
| 狀態 | 完成且依 policy 未要求 independent audit |

## 1. Contract reference

D-116（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`）。acceptor 2026-12-18 原文：「簡報我們有20  27 2版，那個好？」「老師對於我們的SDD開發方式有興趣 ，我覺的可能要花2~3頁說明？」，派工者建議後回覆「照這樣做」。來源簡報的依據是 D-114。

範圍：新檔 `docs/final/final-slides-submission.pptx`（封面＋20 頁內容，共 21 頁）、其 builder 與講稿、本 worklog。既有的 `final-slides-20.pptx`、`final-slides.pptx`、`build_final_slides.py` 不改。

## 2. 做法

- `docs/final/build_submission_slides.py` 讀 `final-slides-20.pptx`（19 頁），拿掉第 18 頁「開發流程：AI 協作與治理」，在同一位置放 3 頁 SDD，頁碼改成與頁次相同。
- `build_final_slides.py` 在 import 時就會建立並存檔，所以沒有 import，也沒有執行它；新 builder 只讀入並執行它第一張投影片之前的部分（色彩常數與繪圖函式），並先確認那一段沒有 `.save(` 與 `write_text(`。
- 來源經 PowerPoint 存檔後，notes master 沒有 placeholder，python-pptx 無法自動建立備忘稿欄位；新頁的備忘稿欄位複製自被拿掉的那一頁，文字換成新的。
- 被拿掉那一頁的重點去向：兩種 lane、AI 協作、實驗前凍結、NOT RUN 在第 18 頁；「決定、執行、審查都有紀錄」在第 19、20 頁；API 支出估計在第 20 頁。「結果逐字取自凍結程式的輸出」這一句沒有放進新頁。

## 3. 頁碼對照

第 1–17 頁＝來源第 1–17 頁；第 18 頁「SDD：先寫 Spec，程式與測試都要對回它」、第 19 頁「實例：一條油量規則，從設計追到驗收」、第 20 頁「成果與代價：查得到依據，但流程成本高」是新增；第 21 頁＝來源第 19 頁（結語）。完整的表在 `docs/final/final-slides-submission-script.md` 第 1 節。

## 4. 數字、編號與檔名的出處

下文的 `R/` 指 `docs/governance/records/`。

### 第 18 頁

| 內容 | 出處 |
| --- | --- |
| 流程（Spec → Tickets → Executor → 獨立審查 → 驗收）、兩種 lane | Bindings 第 4、5 節；治理本文 §3.3–§3.5、§4.7 |
| Grill | `docs/grill/g1-grill-input.md`；老師的規範 `docs/requirement/requirements_proposal.txt`（Bindings 第 2.2 節） |
| 語義不清就先裁決 | Bindings 第 2.4 節；治理 §3.6-A |
| 範圍、付費、合併由人決定 | Bindings 第 2.1、2.6 節（RB-1、RB-4） |
| 實驗前凍結 | `DESIGN.md` §11（E1 `FM-20261120-01`、E2 `E2FM-20261129-01`）；來源簡報第 18 頁 |

### 第 19 頁（規則 2）

| 步驟 | 出處 |
| --- | --- |
| 設計 | `DESIGN.md` §4.2「規則 2 的油量檢查」第 4 項 |
| Spec | `R/decisions/derivation-spec-val.md` §6.2 VAL-2 的 AC(6)：剩餘 3.96 公升、保留 4.0 公升時是 FAIL（取位後同為 4.0） |
| Ticket | Issue #31「[SPEC-VAL] VAL-2 油量工具與規則 2」，內文含 AC(6)（以 `gh issue view 31` 唯讀核對）；同一 Spec 的 #30、#32 |
| 實作 | `src/moto_copilot/sources/fuel.py`（`compute_fuel_plan`、`below_reserve`）、`src/moto_copilot/validator/rule2.py`（`judge_rule2`），commit `7eaa55c` |
| 測試 | `tests/test_sources_fuel_val2.py` 的 `test_3_96_litres_against_a_4_0_reserve_is_fail_although_both_show_4_0` |
| 審查 R1 | `R/audit/issue-31-c1-r1.md`：R1-31-01（Medium／blocking），六種缺值或畸形的終點油量都得到 `PASS / R2_FUEL_OK`；第 5 節記載當時 full pytest 6411 passed；最後一行 `Verdict: BLOCKING`。「無證據顯示正常 producer 路徑已產生此壞資料」也在該 finding 的分類理由 |
| 修正 | commit `2eafb02`（`rule2.py` 與迴歸測試 `test_r1_31_01_*`） |
| 審查 R2 | `R/audit/issue-31-c1-r2.md`：R1-31-01 RESOLVED；最後一行 `Verdict: PASS`（另有 R2-31-01，Low／non-blocking，列為 tracked item，投影片沒有寫） |
| 驗收 | `R/decisions/decision-20261121-spec-val-phase-acceptance.md`，引用整合審查 `R/audit/spec-SPEC-VAL-c1-r1.md`（`Verdict: PASS`）；限於合成資料的範圍 |

### 第 20 頁（在 commit `837bbd8` 清點）

| 數字 | 定義 |
| --- | --- |
| 18 份 Spec 文件 | `R/decisions/` 下檔名為 `derivation-spec-*.md` 的追蹤檔。涵蓋 16 份 Spec（APP、B1、CON、CONF、DOC、E1、E2、ING、KB、PLN、R1、RTE、SRC、UI0、VAL、WX）；`doc-v3` 與 `kb-v1.1` 是改版 |
| 90 張 Ticket | `gh issue list --state all`（2026-12-18，不含 PR）：#7–#97，沒有 #71；64 open、26 closed。90 張都有 worklog（`R/worklog/issue-<n>.md`）與至少一份 audit record。open 不等於未完成：例如 #30–#32 仍是 open，但已在上面的 phase acceptance 記為結案 |
| 202 份審查紀錄檔 | `R/audit/` 的追蹤檔，全部是 `.md`：R1 146、R1b 1、R2 43、Alternate 12。Ticket 138、Spec 24、Lightweight 40。是檔案數，不是審查次數 |
| 48 份 BLOCKING | 上述 202 份中，最後一個非空行的 verdict 是 BLOCKING 者（R1 36、R2 12）。其餘：PASS 137、CLOSURE 12、UNRESOLVED 5 |
| 95 個測試檔 | `tests/` 下檔名為 `test_*.py` 的追蹤檔（`tests/` 全部追蹤檔是 119 個） |
| 約 12.1 萬行 | `R/` 下 549 個 `.md` 的換行數合計 120,515 |
| 約 3.4 萬行 | `src/` 89 個 `.py` 27,474 行＋`app/` 19 個 `.py` 6,206 行＝33,680。比值 120,515 ÷ 33,680＝3.58，寫成約 3.6 倍 |
| US$6.63／US$30 | `DESIGN.md`「API 的支出」列（US$6.629282，估計，不是帳單；D-1、D-2）。只含產品與實驗的 API |
| 審查者也是 AI | Bindings 第 3.1 節角色表 |

派工者的初步清點（18、90、64／26、202、95）與本次相同。

## 5. 驗證

| 檢查 | 結果 |
| --- | --- |
| 頁數 | 21 |
| 18 頁保留頁 | 以腳本比對（scratchpad `verify.py`）：除頁碼外，投影片 XML、備忘稿 XML（C14N）與圖片、圖表、內嵌活頁簿的 SHA-256 都與來源相同 |
| 頁碼 | 第 2–20 頁顯示 2–20；第 1、21 頁是深色頁，來源就沒有頁碼 |
| 套件 | `testzip()` 為 None；沒有重複的項目；由 root relationships 走訪，沒有 orphan part；沒有多餘的 content type override；找不到被拿掉頁的標題 |
| 講稿 | 21 頁與 pptx 的備忘稿逐段相同（空白段落省略，段落內換行寫成 `<br>`） |
| 字級 | 新頁內容最小 12 pt，頁尾 10 pt；來源保留頁最小 10 pt |
| 備忘稿 | 第 18、19、20 頁各 160、176、176 個漢字 |
| PowerPoint 匯出 | COM 唯讀、無視窗，21 頁 1920×1080 PNG。看過第 1、13、14、17、18、19、20、21 頁，沒有溢出或重疊。匯出前沒有 PowerPoint 在執行，也沒有鎖定檔；匯出後沒有留下 process |
| 來源 SHA-256 前後不變 | `final-slides-20.pptx` `7124b511…15201`；`final-slides.pptx` `d553b8a2…12de4c`；`build_final_slides.py` `c8423ca5…5ad26` |
| 產物 SHA-256 | `final-slides-submission.pptx` `37323a58046f9b4ca1721a28887bf768ab6dc6005c38ad6ea87882ec2469d027` |

NOT RUN：實際念讀計時；pytest（沒有改 `src/`、`app/`、`tests/`）。

執行中修正的問題：第一次建置因 notes master 沒有 placeholder 而中止；第二次出現重複的 `slide19.xml`（投影片 part 沒有重新編號），改為明確呼叫 `rename_slide_parts`；版面調整兩次（第 20 頁註腳換行、第 18 頁卡片對齊）。

## 6. 來源備忘稿與投影片的發現（沒有修改，交 acceptor 決定）

1. 第 14 頁備忘稿末尾貼上的表格失去欄位：「H1E1 Lite分類配速表…supported…」「H2E2完整系統…」黏成一串，表頭拆成三行。第 15 頁有同一張表的可讀版本。
2. 第 10 頁備忘稿末尾貼上「這三個都是 E1 Lite 實驗裡的代號」與 C1–C3，與第 14 頁重複，也和該頁前文沒有銜接。
3. 第 14、15 頁備忘稿有「第 838 行」「DESIGN.md 第 963 行」的行號，`DESIGN.md` 修改後會失準（本次沒有核對）。
4. 第 5、15 頁備忘稿有段落內換行（vertical tab），第 15 頁用連續的「-」當分隔。
5. 第 16、17 頁備忘稿以「；」結尾，像是後面少了一句。
6. 第 5 頁備忘稿說第 08 行「列在 Future Work」，但第 17 頁的 Future Work 沒有這一項。
7. 第 1、13、21 頁備忘稿提到現場操作系統，第 21 頁寫「示範完回到這一頁」；繳交版若不現場示範，可以考慮調整。
8. 第 21 頁的 README.md、DESIGN.md 在最後兩行各出現一次。

## 7. Binding 與剩餘工作

- 觀測（Bindings 第 3.6 節的方式，結案前一次）：agentId `af1fb6ba47ead44a1`，`gov-executor`，全部 58 則都是 (`claude-opus-5-5`, `high`)；之後的訊息由派工者在採用前核對。沒有使用 bounded assignment。
- 剩餘：第 6 節由 acceptor 決定；push、PR、繳交屬 RB-1、RB-2。

## 派工者紀錄（主 session）

- Binding：派工者從 transcript 讀出 `gov-executor {('claude-opus-5-5', 'high'): 66}`。
- Executor commit `08b9138`：四個新檔，path-limited；message 無 Claude 標記；未 push。
- 派工者以 Read 看過第 18、19、20 頁 PNG：沒有溢出或重疊。第 19 頁的 R1-31-01（blocking、6411 passed、沒有證據顯示正常流程產生過這種資料）與 `2eafb02` 的修正、R2 RESOLVED，已對照 `audit/issue-31-c1-r1.md`、`-r2.md` 原文。
- 第 20 頁的「64 open、26 closed」是 2026-12-18 的狀態；之後若關閉 issue，要同步修改這一頁。

## D-118 修訂（2026-12-18）

**契約**：D-118。acceptor 原文：「我們已經報告完了 ，只剩繳交而已」。只改 `final-slides-submission.pptx`、`final-slides-submission-script.md`、`build_submission_slides.py` 與本 worklog。第 5 節的產物 SHA-256 與「18 頁保留頁相同」、第 6 節的發現，都是修訂前的狀態。

**做法**：修改寫在 `build_submission_slides.py` 的 `NOTE_EDITS` 與 `edit_slides`。每一項都寫明完整的原文，來源改變時建置會停止。

| 頁 | 位置 | 修改 |
| ---: | --- | --- |
| 1 | 備忘稿 | 刪「報告最後，我會用正式入口實際操作一次系統。」 |
| 5 | 備忘稿 | 段落內換行拆成 9 段；「這邊的 LLM 比較像是 workflow，加上部分 Agent 的自動流程。」改為「系統中 LLM 的用法以 workflow 為主，加上部分 Agent 的自動流程。」；其餘文字不變 |
| 10 | 備忘稿 | 刪末尾的「這三個都是 E1 Lite 實驗裡的代號：」與 C1–C3 四行；說明留在第 14 頁，因為該頁的圖用到 C1、C2＋C3 |
| 13 | 備忘稿 | 刪「報告最後，我會用正式入口實際操作一次。」，前一句句尾「；」改「。」；示範入口、模擬的說明保留 |
| 14 | 備忘稿 | 刪「這三個都是 E1 Lite 實驗裡的代號：」、「（第 838 行）」與黏成一串的表；改為「H1 由 E1 Lite 驗證：分類配速表比單一速度準。結果是 supported（只在 C2＋C3、開發數字）。」，H2 那一列只留在第 15 頁；「但有幾個限定必須一起說」改為「但有幾個限定」 |
| 15 | 備忘稿 | 刪「這些是 E2 實驗裡的代號：」、「（DESIGN.md 第 963 行）」、表頭與 H1 那一列；「-------」改成「：」或句號；段落內換行併成一句接一句；H2 改為「H2 由 E2 驗證：完整系統（A3）比只用工具（A2）更好。結果是不支持（A3 與 A2 相同）。」 |
| 16 | 備忘稿 | 句尾「；」之後補回「手機寬度的 375 px 只做過 smoke test。」（`final-slides.pptx` 第 24 頁原句） |
| 17 | 備忘稿 | 補「另外一項是由 Planner 自行規劃工具呼叫，也就是原本設計的第 08 行，目前沒有實作；」；補回「更長期的是本次列為 Won't 的分位數模型、多 Agent 分工與騎乘中的即時提醒。」（`final-slides.pptx` 第 25 頁原句） |
| 17 | 投影片 | Future Work 加一項「由 Planner 自行規劃工具呼叫（第 08 行，目前沒有實作）」，13 pt，與同一清單相同。依據：D-61，`DESIGN.md` 的 Implementation Mapping |
| 21 | 備忘稿 | 刪「接下來實際操作一次系統；示範完回到這一頁。」「謝謝大家，歡迎提問。」 |
| 21 | 投影片 | 最後一行只留 GitHub 網址，README.md 與 DESIGN.md 留在上一行 |

通讀 21 頁備忘稿後，第 9 項（對話口吻或貼上的殘留）找到的是第 5 頁「這邊的 LLM 比較像是」、第 14 頁「必須一起說」、第 15 頁「這些是 E2 實驗裡的代號」，已如上處理。

**沒有改、供 acceptor 參考**：第 5 頁備忘稿說有八個模組，但只念到第七個（27 頁版有「八，輸出與互動」）；第 16 頁備忘稿寫投影機上的可讀性還沒有確認，2026-12-16 報告之後是否已確認，repo 沒有紀錄；第 1 頁的「大家好，我們是第 12 組。」是開場自我介紹，保留。

**驗證**

| 檢查 | 結果 |
| --- | --- |
| 與上一版（`08b9138`）逐頁比對 | 投影片 XML 只有第 17、21 頁不同；備忘稿只有第 1、5、10、13、14、15、16、17、21 頁不同；圖片與圖表都相同 |
| 套件 | 21 頁；頁碼 2–20 連續；`testzip()` 為 None；沒有 orphan 或重複項目 |
| 講稿 | 與 pptx 的 21 頁備忘稿逐段相同；每頁備忘稿都以句號結尾；沒有段落內換行 |
| PNG | 重新匯出 21 頁，看過第 17、21 頁：沒有溢出或重疊；匯出後沒有留下 PowerPoint process |
| 來源 SHA-256 | `final-slides-20.pptx`、`final-slides.pptx`、`build_final_slides.py` 與第 5 節相同 |
| 產物 SHA-256 | `final-slides-submission.pptx` `eaf5c76e361a3ca877d0c00900f0fcedc1c6cf39c77d9809758e9ae276f846ab` |

Binding（commit 前一次）：agentId `af1fb6ba47ead44a1`，76 則都是 (`claude-opus-5-5`, `high`)。完成且依 policy 未要求 independent audit。

## 派工者紀錄：D-118 修訂（主 session）

- Binding（同一 instance 續派，累計）：`gov-executor {('claude-opus-5-5', 'high'): 79}`。
- Executor commit `bb7e108`：四個檔，path-limited；message 無 Claude 標記；未 push；19 頁版、27 頁版與 `build_final_slides.py` 與 `origin/main` 相同。
- 派工者以 Read 看過第 17、21 頁 PNG，並讀出第 14、15、21 頁備忘稿：沒有現場操作的句子，代號表已改成可讀的句子。
