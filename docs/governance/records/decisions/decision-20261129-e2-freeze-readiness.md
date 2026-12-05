# Decision record — Oracle 的確認案例（C-17）與 W-E2-FREEZE 的條件

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261129-e2-freeze-readiness`（v1） |
| 日期 | 2026-11-29 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 294，HEAD `1baf615`）；W-E2-BANK 完成（`0e6b12a`；worklog 第 16 節 `a0bf44b`） |
| 依據 | SPEC-E2 OR-8、EM-1、EM-9、EM-10、§8.3 的 W-E2-FREEZE 列（「以真實輸入執行 `freeze_e2.py` 並 commit；acceptor；commit 依 SA-1」）、G2-15；第一階段紀錄 R-S1～R-S9；`derivation-e2-stage2-data.md` CL-S2-8 (4)；D-19、D-25 |
| **結論** | C-17 在契約內；W-E2-FREEZE 由 Executor 依 Q-FRZ-1 的授權執行（D-19 適用，建議 (A)）；commit 之前必須成立的核對如第 2 節；使用新的凍結清單 ID。沒有 escalation |

## 1. C-17：重用已審查的 53 個確認案例

**在契約內。** OR-8 的確認案例是**合成的**，用來確認 Oracle 的程式（規則 3 的方案 A／B 各有 PASS、FAIL、UNKNOWN；OF-1～OF-7 各有違反與不違反；OR-5 的每一種預期狀態），預期值由人工驗算、在執行 Oracle 之前寫定；它們不依賴題庫的內容。E2-4 已寫定並經 audit 的 `oracle-confirmation-v1.json`（`3c09d963…`）正是這一組，凍結腳本執行它們、任何一例不符就停止。正式的標準答案引用同一組即可，不需要另一組。W-E2-BANK 的 audit 核對引用的檔與雜湊相同。

## 2. W-E2-FREEZE 的條件

**前提**：兩個 audit（W-E2-WX＋W-E2-TOWN-RUN＋W-E2-DATA-RUN 的合併 audit、W-E2-BANK 的 audit）都結案為 PASS（或它們的 finding 都已處理）。

**誰執行**：SPEC-E2 §8.3 的 required authority 是 acceptor（授權）；執行與本機 commit 由 Executor 依 SA-1 進行，push 屬 RB-1。授權以 Q-FRZ-1 取得。

**commit 之前必須全部成立**（任何一項不成立就不 commit，route 至 DA）：

1. **CL-S2-8 (4)**：以 E2D-2 的核對對全部的題目執行 `runner.check_weather`（正式 15 題與 Pilot 3 題各自的凍結資料檔與路線目錄）。
2. **R-S7**：以 `manifest.code_fingerprint` 的 `code.files` 與第一階段紀錄（`decision-20261128-spec-e2-phase-acceptance.md` 第 4.5 節）逐檔比較；每一個差異（修改、新增）都對應到已結案的 Ticket（SPEC-SRC：SRC-4～SRC-9；SPEC-WX：WX-1～WX-5），worklog 逐檔列出對應的 Ticket 與 audit record；兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py`、`experiments/e2/manifest.py` 位元相同（R-S1）；FM-6 的 16 個檔不變。
3. **R-S9**：以第一階段的 commit（`7519dff`）與凍結的候選 commit 各自的 `git archive` 匯出，比較產品的三個 system prompt 與三個 `*_OUTPUT_SCHEMA`、A1／A2 的 system 文字與任務說明、T1～T6 的工具定義；只允許 T7 的新增。
4. `freeze_e2.py` 自己的全部檢查（BK-3、OR-4、OR-5、OR-7 的紀錄、OR-8 的確認案例、BK-6 的重建、EM-3 的 E1 核對、EM-6 的指紋），以不變的 `freeze_e2.py` 執行。
5. 私有檔只讀 D-25 的兩個路徑（先核對雜湊）；凍結資料與路線快照照規則 B 只記雜湊，不進 git；不送出網路請求；不呼叫 API。

**凍結清單 ID**：正式的清單用新的 `E2FM-<YYYYMMDD>-<NN>`（EM-1：日期是 `created_at` 在 `+08:00` 的日期，`NN` 從 01 起），寫到 `experiments/e2/freeze/`，只寫一次；dry run 的輸出都在 `experiments/e2/freeze/` 之外，不佔用這個 ID。Pilot 的清單（`purpose = pilot`）若需要，另用自己的 ID，屬 W-E2-PILOT（RB-4 的支出，另外處理）。

## 3. 給 acceptor 的問題

**問題 Q-FRZ-1（D-19 適用）：E2 第二階段的凍結**

> E2 的題庫、標準答案與凍結資料都已完成，兩個 audit 結案之後就可以凍結。要怎麼做？
> - (A) 授權 Agent 以真實的輸入執行凍結腳本，在第 2 節的核對全部通過之後寫出 E2 凍結清單並在本機 commit（push 仍由你決定）(Recommended)
> - (B) 你自己執行凍結腳本與 commit

不涉及支出（不呼叫 API）、憑證或 Bindings 的修改。

## 4. 是否改變 accepted 語義；escalation

不改變。**Escalation：沒有。**

Decision: C-17 重用 E2-4 已審查的合成確認案例在 OR-8 之內；W-E2-FREEZE 在兩個 audit 結案之後，由 Executor 依 Q-FRZ-1（D-19，建議 (A)）執行並本機 commit，commit 前 CL-S2-8 (4)、R-S7、R-S9 與 `freeze_e2.py` 的全部檢查都必須成立；使用新的 `E2FM-` ID；沒有 escalation。
