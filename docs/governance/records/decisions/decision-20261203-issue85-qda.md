# Decision record — CONF-4（#85）的 DA concern：高降雨機率提醒的否定句與三個既有的用語掃描測試

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-issue85-qda` |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator：CONF-4（Issue #85）的 C-1 |
| 契約 | OC-1 → SPEC-CONF v1（`derivation-spec-conf.md` DD-CONF-12 (3)、DD-CONF-19、§6.0、§6.4、§16～§18）→ Issue #85（CONF-4）；相關的上游：SPEC-APP v1 的 E-7（`derivation-spec-app.md` 第 266、316 行）、`docs/ui/UI_CR01_DELTA.md` §10 |
| 讀過的證據 | `tests/test_app_page.py` 第 1302～1311 行（`FORBIDDEN_WORDING`、`test_e7_no_forbidden_wording_in_the_page_texts`）與第 1499～1505 行（`test_r40_2_no_forbidden_wording`）；`tests/test_app_results.py` 第 1316～1327 行（`test_e7_no_forbidden_wording_in_results_or_texts`、`test_e7_the_screens_have_no_forbidden_wording`）；`tests/test_app_e2e.py` 第 17 行、第 430～439 行（`WARNING_NEGATION`、`check_wording`）與第 706～707 行（它的自我檢查）；`derivation-spec-app.md` 第 266 行（E-7 的用語規則）、第 316 行；DELTA §10 第 297 行。worklog `docs/governance/records/worklog/issue-85.md`（`54d904e`）的 concern 依派工的摘要，沒有逐行閱讀；實作沒有逐行閱讀 |
| **結論** | **C-1：SPEC-CONF 的契約衝突（本 DA 的 derivation 遺漏），以 CL-CONF-8 補正；需要 CONF-4 的 targeted correction**：三個既有的掃描測試函式改為 E-7 本來的規則（「警特報」只能出現在「不是…警特報」的否定句中），再加入第二句。不改變 accepted 語義；SPEC-APP 的 phase acceptance 不受影響、不重開；沒有 escalation |

## 1. 問題

DD-CONF-12 (3) 與 §6.4 AC(3) 要求高降雨機率提醒的 caption 含 UI-0 的第二句「它是本專題自訂的分類，不是氣象署的警特報，也不表示降雨強度。」（DELTA §10：「不受影響的部分：……『不是警特報，也不表示降雨強度』的註記」）。E-9 使 `app/mtc_app/` 不能匯入 `ui0_texts`，`moto_copilot.plan` 也沒有這一句，所以它必須是 `app/mtc_app/texts.py` 的字串。三個既有測試把「警特報」列在 `FORBIDDEN_WORDING` 中，對 `app/mtc_app/` 模組中的**每一個字串**做子字串掃描，否定句也不允許：

- `tests/test_app_page.py::test_e7_no_forbidden_wording_in_the_page_texts`
- `tests/test_app_page.py::test_r40_2_no_forbidden_wording`
- `tests/test_app_results.py::test_e7_no_forbidden_wording_in_results_or_texts`

§6.4 的檔表只允許修改 `tests/test_app_results.py` 的 RS-14 斷言與第 552 行；Executor 暫時加入這一句時三個測試失敗，它還原了位元組、沒有以拆開字串規避掃描，並回報。做法正確。

## 2. 裁決

**這是 SPEC-CONF 的契約衝突：本 DA 寫 DD-CONF-12 (3) 與 §6.4 時，沒有把這三個比 E-7 更嚴格的掃描列入可以修改的範圍。**

1. **E-7 本身允許否定句。** E-7 的規則是「不把降雨機率的提醒稱為官方警特報」（`derivation-spec-app.md` 第 266 行）；root `CLAUDE.md` 的規則是「降雨機率 ≥70% 的規則不稱為官方警特報」。「它……不是氣象署的警特報」正是這條規則要求的說法，不是違反。
2. **SPEC-APP 自己的其他測試已經用否定句的規則。** `tests/test_app_e2e.py` 的 `check_wording`（SPEC-APP APP-4 的 AC(4)，第 17 行「the negation of 「警特報」 only」）以 `不是[^。]*警特報` 允許否定句；`test_r40_2_no_forbidden_wording` 本身第 1504～1505 行也寫了「有『警特報』時必須含『不是氣象署的警特報』」，只是因為同一個函式先以 `FORBIDDEN_WORDING` 整體禁止，這兩行從來不會執行。三個掃描函式比 E-7 嚴格，是因為 v1 的 `app/mtc_app/` 還沒有任何天氣文字，而不是 E-7 要求如此。
3. **第二句是 DELTA §10 與 DD-CONF-12 (3) 的要求**，不能省略或改寫成不含「警特報」的句子（UI-0 的文字已經 acceptor 的 UI Delta Review）。
4. 拆開字串或以執行時組合規避掃描是不允許的（會使掃描失去意義）。

## 3. CONF-4 的 targeted correction（R1 之前）

- **可以修改的測試函式（只限這三個的函式本體）**：
  1. `tests/test_app_page.py::test_e7_no_forbidden_wording_in_the_page_texts`
  2. `tests/test_app_page.py::test_r40_2_no_forbidden_wording`
  3. `tests/test_app_results.py::test_e7_no_forbidden_wording_in_results_or_texts`
- **改成的規則**（三個函式相同；與 `tests/test_app_e2e.py` 的 `check_wording` 同一規則）：
  - `FORBIDDEN_WORDING` 中「警特報」以外的每一個詞照舊以子字串禁止；
  - 對每一個字串，先移除所有符合 `不是[^。]*警特報` 的片段，剩下的部分不得含「警特報」（也就是**每一次**出現都必須在同一句、前面有「不是」的否定句中；一個字串同時有否定句與肯定句時仍然失敗）；
  - `test_r40_2_no_forbidden_wording` 的 `UI0_WORDING` 掃描照舊；它原有的第 1504～1505 行（「有『警特報』時必須含『不是氣象署的警特報』」）保留，現在會實際執行。
- **不得修改**：`tests/test_app_page.py` 的共用常數 `FORBIDDEN_WORDING` 本身（其他掃描，例如 `test_app_results.py::test_e7_the_screens_have_no_forbidden_wording`，照舊使用它；若畫面的掃描因為新的 caption 而失敗，停止並回報，不得自行放寬）；這三個函式以外的任何既有測試。
- **新增的自我檢查**（放在 CONF-4 自己的新檔 `tests/test_app_weather.py`）：以這三個函式使用的同一個判定，證明「這是官方的警特報」「高降雨機率提醒是警特報。」「它不是預報。它是警特報。」被拒絕，「它是本專題自訂的分類，不是氣象署的警特報，也不表示降雨強度。」被接受。
- **加入第二句**：`app/mtc_app/texts.py` 中一個完整的字串常數，內容逐字等於 UI-0 的 `HIGH_RAIN_CLASSIFICATION_NOTE`（測試可以匯入 `ui0_texts` 作比對；`app/mtc_app/` 不匯入它，E-9 不變）；caption 依 DD-CONF-12 (3)：「『高降雨機率提醒』是降雨機率 70% 以上的路段。」接著這一句。
- **適用的 AC 文字**：§6.4 AC(3) 不變（caption 含否定句）；§6.4 AC(7) 的「『警特報』只在否定句」依 CL-CONF-8 同樣適用於這三個掃描；§6.4 的檔表依 CL-CONF-8 增列這三個函式。
- **驗證**：完整 pytest 重跑（位元等於 HEAD 的 checkout，PA-APP-C1）；突變：在 `texts.py` 加一個不含「不是」的「警特報」字串，三個函式都必須失敗。worklog 以追加的方式列出三個函式修改前後的判定、突變結果與實際的 pytest 輸出，AC(3) 依實際結果更新（重跑之前不得寫成 PASS）。

## 4. SPEC-APP 的 phase acceptance

**不受影響，不重開。** SAPP-AC7 以 E-7 判定；E-7 的文字不變。這三個函式被放寬到 E-7 本來的規則，而這個規則已經由 SPEC-APP 自己的 `check_wording`（APP-4 AC(4)）使用；v1 的 `app/` 中沒有任何「警特報」字串，所以 SPEC-APP 已判定的 evidence 在新規則下同樣成立。這與 SPEC-APP 的 CL-APP-6（APP-2 修改既有測試的一行）屬同一類：後續 work item 經 DA 的 derivation 修改既有測試的範圍，不改變被測的契約。

## 5. 是否改變 accepted 語義；escalation

**不改變。** 用語規則（E-7、DD-CONF-19、root `CLAUDE.md`）不變：降雨機率的提醒仍不得被稱為官方警特報；只有說明它「不是」警特報的否定句可以出現，而 DELTA §10 本來就要求這一句。**Escalation：沒有。** E-DA/D1 不成立：DELTA §10 要求這一句、E-7 允許否定句，只有修改掃描一種做法；E-DA/D2 不成立：本 DA 的先前決定沒有被 FA ruling 或 Reviewer finding 推翻，這是本 DA 自己的遺漏。

## 6. 給 Orchestrator 與 CONF-4 Executor 的指示

- **Orchestrator**：commit 本 record 與 `derivation-spec-conf.md` §19；以第 3 節派 CONF-4 的 targeted correction（檔：上列三個函式、`app/mtc_app/texts.py`、`app/mtc_app/results.py`（只限 caption）、`tests/test_app_weather.py`、`docs/governance/records/worklog/issue-85.md` 的追加）；correction 結束、完整 pytest 通過之後派 R1，R1 核對三個函式的新判定與第 3 節相同、共用常數沒有改、沒有以拆開字串規避；在 run record 記錄 CL-CONF-8。之後的 CONF Ticket（CONF-5 的 AC(11) 全頁掃描）使用同一規則。
- **CONF-4 Executor**：只改第 3 節列出的三個函式本體與允許的檔；`FORBIDDEN_WORDING` 不改；第二句是一個完整、逐字的字串常數；重跑完整 pytest 並如實記錄。

## 7. 執行紀錄

只用 Read、Grep（都指定明確的路徑：`tests/test_app_page.py`、`tests/test_app_results.py`、`tests/test_app_e2e.py`、`docs/governance/records/decisions/derivation-spec-app.md`）讀取上列證據；沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；沒有執行測試或任何指令；沒有網路或 API 請求；沒有修改實作、測試、worklog 或其他人的檔（`tests/test_planner_kb.py` 中 CONF-3 未 commit 的修改沒有讀取或觸碰）；沒有派工 subagent。本 record 與 `derivation-spec-conf.md` §19 由 Orchestrator 核對後 commit。

Decision: #85 C-1 是 SPEC-CONF 的契約衝突（DD-CONF-12 (3)／§6.4 AC(3) 要求 DELTA §10 的否定句，§6.4 沒有把三個比 E-7 更嚴格的掃描列入可修改的範圍）——以 CL-CONF-8 補正：CONF-4 在 R1 之前只修改 `tests/test_app_page.py::test_e7_no_forbidden_wording_in_the_page_texts`、`tests/test_app_page.py::test_r40_2_no_forbidden_wording`、`tests/test_app_results.py::test_e7_no_forbidden_wording_in_results_or_texts` 的本體，改為「警特報」的每一次出現都必須在 `不是[^。]*警特報` 的否定句中（與 `check_wording` 相同），共用的 `FORBIDDEN_WORDING` 不改，再以一個逐字的字串常數加入第二句並重跑完整 pytest；不改變 accepted 語義；SPEC-APP 的 phase acceptance 不受影響；沒有 escalation。
