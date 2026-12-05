# Decision record — ING-2（#80）的 DA concern C-1～C-5

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-issue80-qda`（2026-12-03） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的派工者：ING-2 Executor 回報 DONE_WITH_CONCERNS，C-1～C-5 在 R1 之前交 DA |
| Work item | ING-2（Issue #80），SPEC-ING v1（`derivation-spec-ing.md`，`b0e064c`；第 16 節 `cdc79ba`） |
| 受審的實作 | `84044d1`（只新增 `src/moto_copilot/history/store.py`、`history/__main__.py`、`tests/test_history_store.py`、`tests/test_history_seed.py`，並只在 `tests/history_synthetic.py` 追加）；worklog `docs/governance/records/worklog/issue-80.md`（`fbd780a`）第 6、7、9、10 節 |
| **結論** | 五項都在 OC-1 boundary 內，都不改變 accepted 語義，**都不需要 R1 之前的程式修正**。C-1：DD-ING-7「下一次成功的更新會恢復一致」的句子寫得過寬，由 CL-ING-4 更正；實作的 fail closed 是正確的行為，中途失敗後的情形列為已知限制，以 CL-ING-5 規定的手動處理步驟由 TI-ING-DOC 寫入文件。C-2、C-3：在契約內，已知限制，同樣由 TI-ING-DOC 揭露。C-4：Spec 的筆誤，CL-ING-6 更正，不修改程式或測試。C-5：維持 NOT VERIFIED（RB-7），不是 R1 finding 的依據。沒有 escalation |

## 1. 讀過的證據

`derivation-spec-ing.md` 第 5 節 DD-ING-4、DD-ING-6、DD-ING-7、DD-ING-9、DD-ING-12、DD-ING-13，第 6.0 節、第 6.2 節（AC(5)(6)(7)(11)），第 12 節 TI-ING-DOC，第 16 節；`decision-20261203-issue79-qda.md`；`src/moto_copilot/history/store.py`（全文，`84044d1` 之後未變更的工作樹）；`src/moto_copilot/pace/table.py` 的 `latest_user_pace_table`（依 `built_at` 選最新，相同時取較大號；任何一個 `user-` 檔讀不出就 `ValueError`）；`tests/test_history_store.py` 第 325～389 行（AC(5) 的兩個測試）；以 Grep 確認 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 只在 `tests/test_e2_runner.py`；worklog `issue-80.md` 第 6～10 節。沒有執行測試；Executor 回報的 `16454 passed` 與 24 個突變是待驗證的主張，由 R1 核對。

## 2. C-1：中途失敗之後不一定能由下一次更新恢復

**事實（以程式閱讀核對）。**

- 寫入順序是 `gpx/` → `rows/<N>.json` → `pace/<N>.json`（`pace.create_pace_table`，以 `pace/` 中 `user-` 的最大號加 1 編號）→ `store.json`（暫存檔加 `os.replace`）。`store.json` 只在最後一步改變。
- (a) 失敗在配速表那一步：`rows/user-N.json` 已寫、`pace/user-N.json` 沒寫。`current()` 仍回傳先前的表（`test_ac5_after_a_failed_pace_table_step_another_batch_fails_closed` 第 386 行），**規劃不受影響**。
  - 以同一組檔重試：列的位元組相同而沿用，更新成功（`test_ac5_a_failure_at_any_step…[pace_table]`）。
  - 不同的一批：版本仍是 `user-N`，列的位元組不同，`StoreInconsistent("rows")`，什麼都不寫，直到騎士處理那個孤立檔。
- (b) 寫到一半的檔（例如磁碟已滿）：
  - 不完整的 `gpx/<雜湊>.gpx`：之後再上傳同一個檔時 fail closed。
  - 不完整的 `rows/` 檔：之後下一批的版本與它相同時 fail closed。
  - 不完整的 `pace/user-N.json`：`latest_user_pace_table` 讀不出，`current()` 一直是 `StoreInconsistent("pace_table")`。
- 程式不刪除、不覆寫（DD-ING-7、AC(11)），所以這些情形都要手動處理。

**裁決：實作在契約內；DD-ING-7 的恢復句寫得過寬，以 CL-ING-4 更正；列為已知限制，不修改程式。**

1. **行為是對的。** 每一種情形都 fail closed：不回傳混合的狀態，也不回傳錯的表（H-4，DD-ING-7 的讀取規則）。不刪除、不覆寫是 DD-ING-7 與 AC(11) 的明文要求，優先於「自動恢復」的敘述。
2. **錯的是 Spec 的敘述。** 「下一次成功的更新會建立更大的版本而恢復一致」只在失敗發生於 `os.replace` 那一步，或者沒有留下與下一版同名的檔時成立。AC(5) 的「之後的一次更新成功並恢復一致」解讀為**以同一組檔重試**。Executor 照這個解讀測試；這也是使用者在畫面上的自然做法。
3. **為什麼不另定設計。** 考慮過兩種做法：
   - 依 `rows/` 與 `pace/` 兩者的最大號決定版本：`create_pace_table` 屬 FM-6，不接受指定的 `user-` 號碼，不可行。
   - 把順序改為 pace table 先於 `rows/`：可以消除 (a)，但消除不了 (b)。(b) 中寫到一半的 `pace/` 檔來自 FM-6 的 `create_pace_table`，不能改。
   
   觸發這些情形要在更新途中發生作業系統錯誤或程序被強制結束；後者本來就會留下 `store.lock`（C-2），一樣要手動處理。換順序要開一個 correction cycle，又要重做 M18 之類的測試與突變。D-38、D-39 的時程下，它的效益小於成本。所以對三種情形都採同一套手動處理（CL-ING-5），由 TI-ING-DOC 寫入 README 與 `DESIGN.md`。
4. **程式說明文字。** `store.py` 模組說明的第 27～28 行重複了同一句過寬的恢復敘述。它不影響行為，**R1 之前不要求修改**；記為 TI-ING-STORE-DOCSTRING：ING-2 若因其他原因進入 correction cycle，在同一 cycle 依 CL-ING-4 改寫該句，否則由 SPEC-DOC v3 一併處理。

## 3. C-2：程序被強制結束時留下 `store.lock`

**裁決：在契約內，已知限制，由 TI-ING-DOC 揭露。** DD-ING-7 明定以排他建立的鎖檔取得獨占，結束時刪除；它沒有、也不應該判斷鎖是否過期。依時間或程序代號判斷過期，可能在另一個更新仍在執行時誤刪鎖，違反 H-4。鎖留下時，每一個讀取與更新都是 `StoreBusy`，畫面顯示 TX-ING-BUSY。這是 fail closed，沒有回傳錯的表。手動處理見 CL-ING-5 第 1 步：只在確定沒有任何 app 或 `seed` 正在執行時才移除 `store.lock`。worklog D-11（`status()`、`tracks()` 也看鎖）比 DD-ING-7 嚴格，沒有反效果，在契約內。

## 4. C-3：系統時鐘倒退

**事實。** `latest_user_pace_table` 依 `built_at` 選擇。某次更新的 `now` 早於既有某個 `user-` 表的 `built_at` 時：

- 更新本身成功，`store.json` 指向新的版本；
- `current()` 選到的卻是另一個檔，於是回報 `StoreInconsistent("version")`；`tracks()` 同樣如此。
- 之後在正確的時鐘下，只要有一次加入新檔的更新，就會恢復一致：它的版本較大，`built_at` 也最晚。

**裁決：在契約內，已知限制，由 TI-ING-DOC 揭露，不修改程式。** 這種情形下讀取 fail closed，不會回傳錯的表，符合 H-4。另外拒絕「早於既有 `built_at` 的 `now`」需要新增 `UpdateRefused` 的原因代碼，以及 ING-3 對應的固定文字（DD-ING-9、DD-ING-13 的封閉集合）。這個情形在單機使用中罕見，不值得在 D-39 之前擴大這兩個封閉集合。手動處理見 CL-ING-5 第 3 步：先校正時鐘；除 `store.json` 的版本外，其他 `user-` 檔都可以移出 `pace/`。

## 5. C-4：§6.0 的測試檔位置

**裁決：Spec 的筆誤，CL-ING-6 更正；不修改程式或測試。** `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在 `tests/test_e2_runner.py`（以 Grep 在 `tests/` 確認只有這一檔）。§6.0 寫成 `tests/test_e2_groups.py`。Executor 在完整 pytest 中執行了它，並以 `git diff --stat` 確認 E2 凍結檔沒有變更，已滿足該項的目的。依 §6.0 複製到 Issue 內文的地方（ING-3 及之後的 Issue），由 Orchestrator 改用正確的路徑。

## 6. C-5：真實資料的驗證

**裁決：維持 NOT VERIFIED。** 真實檔案的大小、重新匯出的穩定性，以及 `seed` 在真實行程對照表上的行為，屬 W-ING-SEED。它需要 acceptor 對 Q-ING-1、Q-ING-2 的回答（RB-7，D-19 不適用）。SPEC-ING §9 已把它列為已知不涵蓋的範圍；它不是 ING-2 的完成條件，也不是 R1 finding 的依據。

## 7. 對 ING-2 R1 與後續工作的指示

1. **ING-2 不需要 R1 之前的修正。** R1 的 subject 是 `84044d1`（加上 worklog `fbd780a`）。
2. **R1 的判準**另外包含以下各項：
   - CL-ING-4：AC(5) 的「之後的一次更新」指以同一組檔重試；不同的一批在配速表那一步失敗之後 fail closed，這是被接受的行為。
   - C-2、C-3 判為在契約內的已知限制。
   - CL-ING-6：E2 測試的位置。
   - C-5 是 NOT VERIFIED。
   
   R1 仍須獨立核對：每一種失敗都 fail closed、不刪除也不覆寫，並且 `current()` 絕不回傳混合的狀態。
3. **Worklog**：Executor 或結案者在 `issue-80.md` 註明 C-1～C-5 依本 record 處理。
4. **TI-ING-DOC（SPEC-DOC v3）**：依 CL-ING-5 寫入手動處理步驟與已知限制。TX-ING-INCONSISTENT 已寫「請依 README 的說明處理」，所以 README 必須有這一節。
5. **ING-3**：不受影響；介面、例外與固定文字都不變。

## 8. 是否改變 accepted 語義；boundary；escalation

- **不改變 accepted 語義。** OC-1 AB-3 與 FR2 沒有規定中途失敗後的自動恢復。CL-ING-4 只把 derived Spec 中過寬的敘述改成與 DD-ING-7 的不刪除、不覆寫規則一致的說法。CL-ING-5 是 TI-ING-DOC 內容的細節，CL-ING-6 更正筆誤。三者都是 derived contract 的 clarification（治理 §5.3 第 2 類）。
- **Boundary**：在 OC-1 boundary 內；不碰 FM-6、E1 與 E2 的凍結檔或私有資料；沒有新增 Must。
- **對既有 evidence 的影響**：`84044d1` 的測試與突變不受影響。`test_ac5_after_a_failed_pace_table_step_another_batch_fails_closed` 正是 CL-ING-4 的行為。
- **Escalation：沒有。** E-DA/D1 不成立：C-1 的兩種替代設計中，一種受 FM-6 所限不可行，另一種消除不了 (b)。證據足以裁定採用已知限制加文件。E-DA/D2 不成立：DD-ING-7 的恢復句是本 DA 寫的，這次由本 DA 自己依 Executor 的 concern 更正；它沒有被 FA ruling 或 Reviewer finding 推翻或爭議。

沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有執行任何測試或 `experiments/` 下的腳本；沒有網路請求；沒有修改程式、測試、`DESIGN.md`、`README.md` 或 Issues；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-ing.md` 的追加段落，在 topic branch 作本機 commit，不 push。

Decision: ING-2 的 C-1～C-5 都在契約內，R1 之前不需要程式修正。C-1：中途失敗後的恢復限於以同一組檔重試；不同的一批在配速表那一步失敗之後，以及寫到一半的檔，都 fail closed，要依 CL-ING-5 的步驟手動處理。DD-ING-7 的恢復句由 CL-ING-4 更正，`store.py` 說明文字的同一句記為 TI-ING-STORE-DOCSTRING。C-2（留下的 `store.lock`）與 C-3（時鐘倒退）是已知限制，由 TI-ING-DOC 揭露。C-4 是 §6.0 的筆誤，CL-ING-6 更正為 `tests/test_e2_runner.py`。C-5 維持 NOT VERIFIED（RB-7）。R1 的 subject 是 `84044d1`。不改變 accepted 語義；沒有 escalation。
