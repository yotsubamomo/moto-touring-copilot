# Decision record — CONF-4（#85）的 DA concern C-2：CL-CONF-8 的兩個函式與 `tests/test_app_page.py` 的 APP-2 位元固定

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-issue85-qda-2` |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator：CONF-4（Issue #85）的 C-2，接續 `decision-20261203-issue85-qda.md`（CL-CONF-8） |
| 契約 | OC-1 → SPEC-CONF v1（`derivation-spec-conf.md` §6.4、§19 CL-CONF-8）→ Issue #85；相關的上游：SPEC-APP 的 R-41-1（CL-APP-14 (i)、CL-APP-22）、SPEC-ING 的 CL-ING-7 (3)（`derivation-spec-ing.md` §18，前例） |
| 讀過的證據 | `tests/test_app_results.py` 第 1095～1139 行（`APP2_PAGE_TEST_SHA256`、`AUTHORIZED_LINES`、`test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`、`test_r41_1_the_page_test_still_passes_in_full`）；`derivation-spec-ing.md` 第 224 行（CL-ING-7）；以 Grep 在 `tests/` 中搜尋其他對測試檔內容的雜湊或位元固定（`sha256`、`SHA256`、`hexdigest`、`"tests" / "test_`）。worklog `docs/governance/records/worklog/issue-85.md` §11（`7571f72`）依派工的摘要，沒有逐行閱讀；工作樹外的 patch 沒有讀取 |
| **結論** | **C-2：CL-CONF-8 的遺漏（本 DA 沒有注意到 R-41-1 的位元固定），以 CL-CONF-9 補正；CONF-4 的 correction 範圍增列 `tests/test_app_results.py` 的兩個常數**，做法與 CL-ING-7 (3) 相同；`APP2_PAGE_TEST_SHA256` **不變**。CL-CONF-8 的其他內容不變。本 DA 在 `tests/` 中**沒有找到**其他會固定 `tests/test_app_results.py` 或 `tests/test_app_page.py` 內容的雜湊（只有 LF 的檢查）。不改變 accepted 語義；SPEC-APP 的 phase acceptance 不重開；沒有 escalation |

## 1. 問題

SPEC-APP 的 R-41-1 守衛 `test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` 以 `AUTHORIZED_LINES` 中的 (原文, 新文) 對把 `tests/test_app_page.py` 還原成 APP-2 的版本，要求還原後的 SHA-256 等於 `APP2_PAGE_TEST_SHA256`（`7ffad655…5ba98`），並要求 difflib 得到的變更起始行恰好是 `[321, 511, 1045, 1160, 1448]`。CL-CONF-8 授權修改的兩個 `tests/test_app_page.py` 函式本體不在 `AUTHORIZED_LINES` 中，所以這個守衛必然失敗；CL-CONF-8／第一份 record 第 3 節又寫「這三個函式以外的任何既有測試」不得修改。Executor 沒有修改或繞過守衛，把工作樹還原、回報，做法正確。

## 2. 裁決

**這是 CL-CONF-8 的遺漏。** 本 DA 授權修改 `tests/test_app_page.py` 的兩個函式時，沒有列出固定該檔內容的 R-41-1 守衛。CL-ING-7 (3) 已經以同樣的方式處理 ING-3 的兩行：把新的 (原文, 新文) 加入 `AUTHORIZED_LINES`、不重算 APP-2 的雜湊、更新期望的起始行。守衛的目的（`tests/test_app_page.py` 相對於 APP-2 的每一處差異都是經授權的、可以列舉的）因此照舊成立。

## 3. CL-CONF-9：CONF-4 可以修改的內容與 R1 的核對方式

- **增列的檔與位置**：`tests/test_app_results.py` 中**只限**兩個模組常數：
  1. `AUTHORIZED_LINES`：在既有的 5 對之後**追加** 2 對，依序是 `test_e7_no_forbidden_wording_in_the_page_texts` 與 `test_r40_2_no_forbidden_wording` 的變更：每一對的「原文」是該函式本體在 APP-2 版本（`635b077`）中被取代的連續文字，「新文」是 CL-CONF-8 修改後的對應文字；兩者都必須在各自的檔中恰好出現一次（守衛已經這樣檢查），而且只涵蓋該函式本體之內的行（不含 `def` 行、不跨到其他函式或模組層級的程式）。既有的 5 對一字不改。
  2. 第 1132 行期望的起始行清單：由修改後的檔以守衛同樣的 difflib 算出，預期是原本的 `[321, 511, 1045, 1160, 1448]` **加上**新的起始行（每個函式至少一個；一個函式本體中有不連續的修改時可以多於一個），依行號排序，而且每一個新的起始行都落在上述兩個函式在 APP-2 版本中的本體行範圍之內；若算出的清單不是「原 5 個不變，再加上只落在那兩個函式本體內的行」，停止並回報，不得調整守衛的其他部分。
- **不變**：`APP2_PAGE_TEST_SHA256` 不重算、不修改；守衛函式 `test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` 與 `test_r41_1_the_page_test_still_passes_in_full` 的函式本體與名稱不改（名稱中的「two」是 SPEC-APP 時的歷史名稱，不因此改名）；模組上方第 1096～1099 行的註解可以追加一句引用 CL-CONF-9，不改既有文字。
- **CL-CONF-8 的其他內容不變**：三個函式的新規則、`FORBIDDEN_WORDING` 不改、不得以拆開字串規避、第二句是逐字的字串常數、新增的自我檢查放在 `tests/test_app_weather.py`、完整 pytest 重跑與突變、AC(3) 在重跑之前不寫成 PASS。
- **R1 的核對**：(1) `AUTHORIZED_LINES` 的前 5 對與 `APP2_PAGE_TEST_SHA256` 和 HEAD `7571f72` 的位元相同；(2) 新的 2 對還原之後，`tests/test_app_page.py` 等於 APP-2 版本（守衛通過即證明）；(3) 新的 2 對各自只落在 CL-CONF-8 授權的函式本體之內；(4) 期望的起始行清單是原 5 個，加上只落在那兩個函式本體內的新起始行；(5) `tests/test_app_results.py` 中這兩個常數、CL-CONF-8 授權的函式、§6.4 原本允許的 RS-14 斷言與第 552 行之外沒有其他變更（以 `git diff` 核對）。

## 4. 是否還有其他會擋住 CONF-4 的位元固定

本 DA 以 Grep 在 `tests/` 中搜尋 `sha256`、`SHA256`、`hexdigest` 與以路徑讀取測試檔（`"tests" / "test_`）的程式：

- 在 `tests/test_app_*.py` 中，**只有** `tests/test_app_results.py` 含雜湊，而它固定的是 `tests/test_app_page.py`（R-41-1）；**沒有**任何測試固定 `tests/test_app_results.py` 本身的內容。CONF-4 在 `54d904e` 對 `tests/test_app_results.py` 的修改（第 552 行與 RS-14 的兩處）已經通過，與這個結果一致。
- 其他以路徑讀取測試檔的地方是：`tests/test_app_page.py` 讀 `tests/test_ui0_skeleton.py` 的 `APP_SOURCES` 行（CL-APP-6，與 CONF-4 無關）、`tests/test_integration_pln.py` 讀它自己、`tests/test_product_components.py` 的 LF 檢查。
- **仍然適用的位元條件**：LF 的檢查（`assert_committed_lf`）涵蓋 `tests/test_app_page.py`、`tests/test_app_results.py`（第 1423 行）、`tests/app_support.py` 與 `app/mtc_app/` 的檔；修改後的位元必須是 LF。`test_r41_1_the_page_test_still_passes_in_full` 以子行程執行整個 `tests/test_app_page.py`，必須通過。
- 搜尋只涵蓋上述樣式；以其他方式固定內容的測試若在完整 pytest 中失敗，CONF-4 照舊停止並回報，不自行修改。

## 5. 是否改變 accepted 語義；SPEC-APP；escalation

**不改變。** CL-CONF-9 只把 CL-CONF-8 已授權的變更登錄到既有守衛的允許清單，守衛的語義（每一處相對 APP-2 的差異都經授權）與 APP-2 的雜湊不變；用語規則（E-7、DD-CONF-19）不變。**SPEC-APP 的 phase acceptance 不受影響、不重開**：R-41-1 的 evidence（APP-2 版本的雜湊）不變，CL-ING-7 已有同類的追加。**Escalation：沒有。** E-DA/D1 不成立：只有依 CL-ING-7 的前例追加允許清單一種與守衛目的相容的做法；E-DA/D2 不成立：這是本 DA 自己在 CL-CONF-8 的遺漏，沒有被 FA ruling 或 Reviewer finding 推翻的先前決定。

## 6. 給 Orchestrator 與 CONF-4 Executor 的指示

- **Orchestrator**：commit 本 record 與 `derivation-spec-conf.md` §20；以 CL-CONF-8 加 CL-CONF-9 派 CONF-4 的 targeted correction（檔：CL-CONF-8 的三個函式、`tests/test_app_results.py` 的 `AUTHORIZED_LINES` 與期望的起始行、`app/mtc_app/texts.py`、`app/mtc_app/results.py` 的 caption、`tests/test_app_weather.py`、worklog 的追加）；完整 pytest 通過之後派 R1，R1 依第 3 節的五項核對；在 run record 記錄 CL-CONF-9。
- **CONF-4 Executor**：套用工作樹外保存的 CL-CONF-8 patch；只在 `AUTHORIZED_LINES` 追加 2 對、更新期望的起始行；`APP2_PAGE_TEST_SHA256` 與守衛函式不改；起始行不是「原 5 個加上只落在那兩個函式本體內的行」時停止並回報；重跑完整 pytest（位元等於 HEAD 的 checkout），worklog 追加新的 2 對（原文與新文的行範圍）、算出的起始行、突變結果與實際的 pytest 輸出。

## 7. 執行紀錄

只用 Read、Grep（都指定明確的路徑：`tests/test_app_results.py`、`tests/`、`docs/governance/records/decisions/derivation-spec-ing.md`）讀取上列證據；沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；沒有執行測試或任何指令；沒有網路或 API 請求；沒有修改實作、測試、worklog 或其他人的檔（`tests/test_planner_kb.py` 中 CONF-3 未 commit 的修改沒有讀取或觸碰）；沒有派工 subagent。本 record 與 `derivation-spec-conf.md` §20 由 Orchestrator 核對後 commit。

Decision: #85 C-2 是 CL-CONF-8 的遺漏（R-41-1 以 `AUTHORIZED_LINES` 與 APP-2 的雜湊固定 `tests/test_app_page.py`）——以 CL-CONF-9 補正：CONF-4 只在 `tests/test_app_results.py` 的 `AUTHORIZED_LINES` 追加 CL-CONF-8 兩個函式本體的 2 對、把期望的起始行改為原 5 個加上只落在那兩個函式本體內的新起始行（不符時停止並回報），`APP2_PAGE_TEST_SHA256` 與守衛函式不改，依 CL-ING-7 (3) 的前例；CL-CONF-8 的其他內容不變；`tests/` 中沒有其他固定 `tests/test_app_results.py` 或 `tests/test_app_page.py` 內容的雜湊，只有 LF 的檢查仍適用；不改變 accepted 語義；SPEC-APP 的 phase acceptance 不重開；沒有 escalation。
