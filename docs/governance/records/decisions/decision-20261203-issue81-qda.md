# Decision record — ING-3（#81）的 DA concern C-1～C-6

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-issue81-qda`（2026-12-03） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的派工者（事件 344）：ING-3 Executor 回報 CONCERNS，C-1～C-6 在 R1 之前交 DA |
| Work item | ING-3（Issue #81），SPEC-ING v1（`derivation-spec-ing.md`；§16 CL-ING-1～3，§17 CL-ING-4～6） |
| 受審的實作 | `340ea0e`（`app/mtc_app/backend.py`、`page.py`、`session.py`、`texts.py`、`app/mtc_demo/backend.py`、`tests/app_support.py`（檔尾新增）、`tests/test_app_page.py`（2 行）、`tests/test_app_profile_upload.py`（新））；worklog `docs/governance/records/worklog/issue-81.md`（`10c5657`）的狀態列、第 3、5、6、8、9 節。完整 pytest `3 failed, 16671 passed` 是 Executor 的主張，由 R1 核對 |
| **結論** | 六項都在 OC-1 boundary 內，都不改變 accepted 語義，**ING-3 需要 R1 之前的 targeted correction**（cycle 1 內完成）。C-1～C-3：三個既有測試為了 SPEC-ING 已要求的變更而失敗。這是 §6.3「檔」欄位的缺口，以 CL-ING-7 補上，並依第 2～4 節的規則修改測試。C-4～C-6：DD-ING-13 沒有為這三種情形定義文字，這是 derivation gap。CL-ING-8～CL-ING-10 定義文字與行為，程式依此修改。C-6 的 fail-closed 行為維持不變。沒有 escalation |

## 1. 讀過的證據

- `derivation-spec-ing.md`：§5 DD-ING-1、DD-ING-9、DD-ING-12、DD-ING-13；§6.0；§6.3 ING-3 的表；§14（SPEC-APP 測試由 ING-3 修改，phase acceptance 不重開）；§16、§17。
- worklog `issue-81.md`：第 1～9 節。
- `tests/test_app_backend.py`：第 905～960 行（`_module_strings`、`test_ac7_dm1_*`），第 1017～1095 行（`BASE_ALLOWED`、`_allowed`、`test_e8_*`）。
- `tests/test_app_results.py`：第 1087～1131 行（`APP2_PAGE_TEST_SHA256`、`AUTHORIZED_LINES`、`test_r41_1_*`）。
- `app/mtc_app/session.py`：第 160～264 行（`render_clarification`、`cancel_if_changed`、`cancel_if_profile_changed`、`stale_reason`）。
- `app/mtc_app/texts.py`、`page.py`：以 Grep 找出 `TX_APP_INTERNAL`、`TX_APP_CLARIFY_CANCELLED`、`TX_APP_STALE`、`TX_ING_STALE_PROFILE`、`PACE_UNKNOWN` 所在的行。

沒有執行測試。Issue #81 的內文沒有讀；worklog 第 1 節記錄的 body 雜湊由派工者依 run record 核對。

## 2. C-1：`test_e8_dd_app3_the_imports_are_the_allowed_ones` 不允許 `moto_copilot.history`

**事實。** 這個測試以 AST 核對 `app/mtc_app/`、`app/mtc_demo/` 每個檔的匯入；它的允許規則（`_allowed`）沒有 `moto_copilot.history`。DD-ING-1 明定 `app/mtc_app/backend.py` 可以匯入 `moto_copilot.history`，這是 CL-APP-1 的例外再加一項；§6.3 範圍 (1) 與 AC(10) 也要求這個匯入。測試沒有跟著更新，因為 §6.3 的「檔」沒有列出 `tests/test_app_backend.py`。

**裁決：(b) 加 (c)。** 測試的規則是 SPEC-APP 的 DD-APP-3 寫成的，DD-ING-1 已經擴大它，所以不是語義問題，而是 ING-3 的檔案清單沒有列出這個測試。CL-ING-7 把它加入清單，只允許以下修改：

1. 在 `_allowed` 中加一條規則：`package == "mtc_app"`、`path.name == "backend.py"`，而且 `module == "moto_copilot.history"` 或以 `"moto_copilot.history."` 開頭，但**不是** `moto_copilot.history.__main__` → 允許。名稱不限，因為 DD-ING-1 沒有限定名稱。排除 `__main__` 的依據是 DD-ING-11 與 ING-2 worklog D-7：`seed` 的命令列不屬於 app。
2. 在 `test_e8_the_import_check_catches_what_it_must` 加入三項 `assert not _allowed(...)`：
   - `page.py` 匯入 `moto_copilot.history.store`；
   - `app/mtc_demo/backend.py` 匯入 `moto_copilot.history`；
   - `backend.py` 匯入 `moto_copilot.history.__main__`。
3. `FORBIDDEN_MODULES` 等其他內容不變，也不改測試名稱。

## 3. C-2：`test_ac7_dm1_no_string_has_a_gpx_path_or_a_drive_letter` 與 TX-ING-NONE-SELECTED

**事實。** 這個檢查禁止 app 模組中任何字串含 `.gpx`，目的是不讓 GPX 的檔案路徑出現在程式中（`SECRET` 是 `C:\rider\ride.gpx` 這類路徑）。DD-ING-13 規定 TX-ING-NONE-SELECTED 是「還沒有選取任何 .gpx 檔。」。這是 UI-0 的原文，`.gpx` 在這裡指檔案類型，不是路徑。

**裁決：(b) 加 (c)。保留 DD-ING-13 的原文，收窄檢查。** 理由：

- 改文字會偏離 UI-0 的 Frozen Baseline 原文。
- 拆開字串是繞過，不採用。
- 檢查真正要擋的，是路徑。

CL-ING-7 允許只做以下修改：

1. `.gpx` 那一項斷言只豁免**與 `還沒有選取任何 .gpx 檔。` 完全相等**的字串。測試中把這個字串寫成常數，並另外斷言它等於 `mtc_app.texts.TX_ING_NONE_SELECTED`。
2. 磁碟代號（`_DRIVE`）與 `plan.starts_like_path` 兩項斷言仍適用於**每一個**字串，包括這個被豁免的字串。
3. 另外斷言豁免至多套用到一個不同的字串值。這樣，日後新加入的其他含 `.gpx` 的字串仍然會失敗。
4. `test_ac7_dm1_the_checks_catch_what_they_must` 不改。

## 4. C-3：`test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` 的釘選

**事實。** 這個測試做兩件事：

- 把 `tests/test_app_page.py` 中 `AUTHORIZED_LINES` 的新行還原成舊行之後，要求 SHA-256 等於 APP-2 版本（`7ffad655…ba98`）；
- 要求 `difflib` 的變更起始行是 `[1045, 1160, 1448]`。

§6.3 授權 ING-3 修改 `test_app_page.py` 的 PF-3、PF-4 斷言。worklog 第 6 節列出的兩行（APP-2 文字的第 321、511 行，都是一行換一行）使還原後的雜湊不再相符。

**裁決：(b) 加 (c)。以允許差異的規則處理，APP-2 的雜湊不重算。** 釘選的意義是「與 APP-2 版本相比只有授權過的差異」。重算一個新雜湊會失去 APP-2 這個基準，所以不採用。CL-ING-7 允許只做以下修改：

1. 在 `AUTHORIZED_LINES` 加入兩組 `(old, new)`。`old` 是 APP-2 版本第 321、511 行的**完整原文**，含行首空白與結尾的 `\n`；取自 `git show 635b077:tests/test_app_page.py`，不得手打。`new` 是 `340ea0e` 中對應的完整行。
2. `APP2_PAGE_TEST_SHA256` 不變；`current.count(new) == 1 and old not in current` 的核對照舊適用。
3. 期望的起始行改為 APP-2 文字中五處變更的起始行。依上述事實，應是 `[321, 511, 1045, 1160, 1448]`。這個值必須由修改後的測試**實際算出並通過**。若 `difflib` 得到其他值，或還原後的雜湊不等於 APP-2，就停止並回報，不得調整到通過為止。
4. 第 1092～1094 行的註解加上「以及 ING-3 的兩行（`decision-20261203-issue81-qda`、CL-ING-7）」。測試名稱不改。
5. `test_r41_1_the_page_test_still_passes_in_full` 不改。

§14 已寫明 SPEC-APP 的 phase acceptance 不因 ING-3 修改 SPEC-APP 的測試而重開。這兩個測試（C-1、C-3）屬同一情形，所以 C-2 也比照。

## 5. C-4：`invalid_rows` 沒有文字

**事實。** DD-ING-9 的 `UpdateRefused` 有三個原因，DD-ING-13 只為 `no_timed_segment`、`trip_id_exhausted` 定義了文字。實作對 `invalid_rows` 顯示 `st.error(TX_APP_INTERNAL)`，保存區不變，不清除結果。TX_APP_INTERNAL 的原文是「系統發生內部錯誤，這次沒有產生計畫。請再按一次「規劃」…」，這是規劃流程的文字。用在 Profile 更新上，「沒有產生計畫」「再按一次規劃」都不正確。

**裁決：(c) 加 (b)。** `invalid_rows` 和其他兩個原因一樣，是 `UpdateRefused`，意思是寫入之前就取消、保存區不變（DD-ING-6）。所以比照 TX-ING-NO-TIMED 處理：

- 定義 TX-ING-INVALID-ROWS（CL-ING-8），以 `st.warning` 顯示；
- `st.status` 的標題是 TX-ING-STATUS-UNCHANGED；
- 不清除結果，因為保存區確定沒有變更，TI-APP-ERR-2 的清除條件不成立。

修改 `texts.py`、`page.py`（或 `backend.py` 中原因代碼到文字的對應）與 `tests/test_app_profile_upload.py`。`test_ac5_invalid_rows_shows_the_internal_error_and_the_store_is_unchanged` 改為核對新文字，可以改名。

## 6. C-5：Profile 更新取消追問時沿用「表單已修改…」

**事實。** DD-ING-12 (4) 只寫「比照 SS-7 取消追問」，沒有定義文字。實作沿用 TX-APP-CLARIFY-CANCELLED「表單已修改，先前的追問已取消；請再按一次「規劃」。」。在這個情形下，表單並沒有修改。

**裁決：(c) 加 (b)。** 介面文字不得陳述不成立的事。CL-ING-9 定義 TX-ING-CLARIFY-CANCELLED，涵蓋 Profile 已更新與 Profile 無法讀取（C-6）兩種情形，在追問因 `pace_version` 不同而取消、表單也沒有修改時顯示。若同一次執行中 SS-7 也成立（表單已修改），則只顯示 TX-APP-CLARIFY-CANCELLED。取消的行為本身（`clear_result()`，`continue_plan` 不呼叫）不變。修改 `texts.py`、`session.py`（`RunNotes` 需記錄取消的原因）、`page.py`（如需要），以及 `tests/test_app_profile_upload.py`。

## 7. C-6：摘要讀取不到時，結果標為過期，理由是「Profile 已更新。」

**事實。** 摘要讀取不到時（`StoreBusy`、`StoreInconsistent` 或內部錯誤），頁面以 `S.PACE_UNKNOWN` 作為版本。結果是：

- 已有的結果標為過期，理由是 TX-ING-STALE-PROFILE；
- 待回覆的追問被取消；
- 保存區恢復可讀而且版本與結果相同時，過期提示消失。

**裁決：行為在契約內，維持不變；文字以 (c) 加 (b) 處理。**

- **行為。** DD-ING-12 (4) 的條件是「摘要的 `pace_version` 不同」。讀取不到時無法確認版本相同，視為不同是 fail closed 的解讀，與 DD-ING-12 (5)「無法確定配速表是否已變更時，不留下沒有過期提示的舊結果」同一方向，所以維持。
- **文字。** 「Profile 已更新。」在讀取不到時並不成立。CL-ING-10 定義 TX-ING-STALE-UNREADABLE：目前的版本是 `S.PACE_UNKNOWN` 時，以它作為過期理由；其他版本不同的情形仍用 TX-ING-STALE-PROFILE。位置規則不變：Profile 的理由在欄位變更的理由之前。追問的取消用 CL-ING-9 的文字。
- **修改的檔。** `texts.py`、`session.py`（`stale_reason`）與 `tests/test_app_profile_upload.py`。`test_ac6_a_store_that_cannot_be_read_counts_as_changed` 改為核對新的理由文字。

## 8. 給 ING-3 Executor 的 targeted correction（R1 之前，cycle 1 內）

1. **可以修改的檔**：
   - §6.3 已列的檔：`app/mtc_app/backend.py`、`page.py`、`session.py`、`texts.py`、`app/mtc_demo/backend.py`、`tests/test_app_profile_upload.py`；
   - CL-ING-7 新增的兩個檔，**只限第 2～4 節所列的修改**：`tests/test_app_backend.py`、`tests/test_app_results.py`；
   - worklog `issue-81.md`。
   
   `tests/test_app_page.py`、`tests/app_support.py` 不再修改。
2. **新文字逐字取自 §18**：CL-ING-8～10 中以 code span 寫出的文字。`test_dd_ing_13_the_texts_are_word_for_word_the_record` 擴充為：這三個常數必須以 code span 出現在 `derivation-spec-ing.md` §18 對應的 CL 列。AC(9) 的隱私宣稱檢查也涵蓋這三個常數。
3. **突變**：
   - 至少加入兩個突變：(i) 讀取不到時的過期理由改回 TX-ING-STALE-PROFILE；(ii) Profile 取消追問時顯示 TX-APP-CLARIFY-CANCELLED。兩者都必須被殺死。
   - C-1、C-2 的檢查各加一個控制突變：在 `page.py` 加入 `moto_copilot.history` 的匯入；在 `texts.py` 加入另一個含 `.gpx` 的字串。兩者都必須使對應的測試失敗。
4. **完整 pytest 必須通過**（AC(11)）。§6.0 的檢查照舊；E1、E2 的凍結檔與 `tests/test_e2_runner.py` 不變（D-39）。把修改的既有斷言逐一列入 worklog 第 6 節，C-1～C-6 標為依本 record 處理。
5. **R1 的 subject 是修正後的 commit。** R1 另外核對：
   - 三個既有測試的修改只限第 2～4 節的規則；
   - APP-2 的雜湊沒有重算；
   - 五個起始行由測試算出；
   - 新文字與 §18 逐字相同；
   - C-6 的 fail-closed 行為。

## 9. 是否改變 accepted 語義；boundary；escalation

- **不改變 accepted 語義。**
  - CL-ING-7 是 §6.3 檔案清單的補充。它跟隨 DD-ING-1 與 §6.3 已作的決定，也與 §14 已陳述的 SPEC-APP 測試處理方式一致。
  - CL-ING-8～10 是 DD-ING-13 遺漏的固定文字，屬 DA 文字（治理 §5.3 第 2 類）。它們把 DD-ING-9、DD-ING-12 (4) 已定的行為說清楚，不新增行為。
  - 沒有新增 Must，也不碰 UI-0 原文：TX-ING-NONE-SELECTED 不變，TX-ING-STALE-PROFILE 不變。
- **Boundary**：在 OC-1 boundary 內；不碰 FM-6、E1 與 E2 的凍結檔或私有資料。
- **Escalation：沒有。**
  - E-DA/D1 不成立：C-1～C-3 都只有一種與契約一致的處理。C-4～C-6 的文字是 DA 自己的權責，兩種做法的後果沒有實質差異。
  - E-DA/D2 不成立：本 DA 先前的決定沒有被 FA ruling 或 Reviewer finding 推翻；這些都是 Executor 提出的 concern。

沒有讀取、列出或搜尋 `data/` 或 `.env`；所有搜尋都指定 `docs/`、`app/`、`tests/` 下的路徑；沒有執行任何測試或 `experiments/` 下的腳本；沒有網路請求；沒有修改程式、測試、`DESIGN.md`、`README.md` 或 Issues；沒有派工任何 subagent。本 DA 沒有可用的命令工具，所以沒有 stage 或 commit；由派工者核對後提交。

Decision: ING-3 的 C-1～C-6 都在 OC-1 boundary 內，R1 之前需要 targeted correction。C-1～C-3：依 CL-ING-7 修改 `tests/test_app_backend.py`、`tests/test_app_results.py`：匯入規則允許 `backend.py` 匯入 `moto_copilot.history`（`__main__` 除外）；`.gpx` 的檢查只豁免 DD-ING-13 的 TX-ING-NONE-SELECTED 原文；APP-2 的雜湊不重算，改為加入兩組授權行，起始行由測試算出。C-4～C-6：依 CL-ING-8～10 新增 TX-ING-INVALID-ROWS（`invalid_rows` 比照其他拒絕）、TX-ING-CLARIFY-CANCELLED（Profile 變更或無法讀取而取消追問）、TX-ING-STALE-UNREADABLE（讀取不到時的過期理由）；C-6 的 fail-closed 行為維持。R1 的 subject 是修正後的 commit。不改變 accepted 語義；沒有 escalation。

## 10. 追加（2026-12-03，事件 347）：correction 之後的 C-7

本節只新增，不修改上面的文字。

**受審的 correction。** 程式 commit `434ac3c`（parent `6188544`）；worklog `issue-81.md` 第 11 節（`6c46131`）。Executor 回報完整 pytest `16676 passed`、0 failed，C-3 的起始行由測試算出為 `[321, 511, 1045, 1160, 1448]`，APP-2 的雜湊沒有重算；這些都是待 R1 核對的主張。本節讀過 worklog 第 11 節的實作決定與 C-7（第 207、264 行），以及 `app/mtc_app/session.py` 的 `cancel_if_profile_changed`、`stale_reason`（修正後的工作樹）。

**C-7 的事實。** `cancel_if_profile_changed` 的條件是 `pace_version == PACE_UNKNOWN or stored(RESULT_PACE) != pace_version`。所以在保存區讀取不到的期間：

- 任何待回覆的追問都會在下一次執行時取消，包括在讀取不到時規劃而得到的追問（它存下的版本本身也是 `PACE_UNKNOWN`）；
- `stale_reason` 也把每一個結果標為過期，理由是 TX-ING-STALE-UNREADABLE。

保存區恢復可讀之後，這兩項都回到依版本比較的規則。

**裁決：(a) 在契約內，不修改，也不改 derivation。**

1. **符合 CL-ING-10 的字面。** CL-ING-10 寫「目前的版本視為未知、與存下的版本不同」，沒有以存下的值為條件。存下的值也是未知時，同樣不同。CL-ING-9 的文字「Profile 已更新或目前無法讀取」正好涵蓋這個情形。這裡沒有缺口。
2. **這是對的 fail-closed 選擇。** 兩次都讀取不到，不表示兩次是同一個配速表。`StoreBusy` 表示另一個更新正在執行，這段期間版本可能已經改變；`StoreInconsistent` 的保存區在騎士手動處理（CL-ING-5）之後，版本也可能不同。若把「未知等於未知」視為相同，就可能讓追問在不同的配速表下繼續，違反 DD-ING-12 (4) 與 (5) 的方向（無法確定時，不留下沒有提示的舊狀態）。
3. **影響有限，而且畫面會說明。** 讀取不到是異常狀態：Profile 區會顯示 TX-ING-BUSY 或 TX-ING-INCONSISTENT，後者指向 README 的處理步驟（CL-ING-5）。這段期間追問無法回覆，但畫面以 CL-ING-9 的文字說明原因。規劃本身不被阻擋，結果照常顯示，只是標為過期（CL-ING-10）。
4. **文件。** SPEC-DOC v3 在 TI-ING-DOC 既有的 §12 已知限制中，可以一併寫明「Profile 讀取不到的期間，結果標為過期，追問無法回覆」。這是 TI-ING-DOC 已涵蓋的揭露範圍（CL-ING-5），不另加 CL。

**對 R1 的指示。** R1 的 subject 是 `434ac3c`（加上 worklog `6c46131`）。C-7 依本節判為在契約內。R1 仍須獨立核對：

- 版本可讀取而且相同時，追問不會被取消，結果也不會標為過期；
- 讀取不到時，一律取消或標為過期；
- 表單也修改時，只顯示 SS-7 的文字。

**是否改變 accepted 語義；escalation。** 不改變：本節只確認 CL-ING-9、CL-ING-10 已寫的語義。沒有 escalation：E-DA/D1 不成立，因為證據（CL-ING-10 的字面與 H-4 的方向）足以裁決。E-DA/D2 不成立，因為這是 Executor 提出的 concern，不是 FA ruling 或 Reviewer finding。

沒有讀取、列出或搜尋 `data/` 或 `.env`；搜尋都指定 `docs/`、`app/` 下的路徑；沒有執行測試；沒有修改程式、測試或 `derivation-spec-ing.md`；沒有 stage 或 commit。

Decision: ING-3 的 C-7 在契約內（a），不修改 — 保存區讀取不到的期間，任何待回覆的追問（包括在讀取不到時得到的）都取消，結果都標為過期，這符合 CL-ING-9、CL-ING-10 的字面與 fail-closed 的方向；derivation 不變；R1 的 subject 是 `434ac3c`；不改變 accepted 語義；沒有 escalation。
