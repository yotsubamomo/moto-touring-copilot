# Decision record — #19 的 C-19-6（CL-E1-14：位於其他字中的 `plan_id:` 不是宣告）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue19-c196`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；與 `decision-20261119-issue19-qda.md` 同一 DA 續派；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`（run record 事件 32 的後續）。#19 Executor 在 rework 後提出 C-19-6（worklog `issue-19.md` 第 10 節 D-19-15、10.8 節 C-19-6） |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1。本 record 的裁決是 clarification **CL-E1-14**（治理 §5.3 第 2 類），追加到 `derivation-spec-e1.md` 第 13 節末；既有文字（含 CL-E1-12 與 `decision-20261119-issue19-qda.md`）沒有改動 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `98125f6`；#19 rework 的實作 commit `06ba008`；寫作前 `git status --short` 為空 |

## 1. 問題與事實

CL-E1-12 第 2 項寫：「ASCII 子字串 `plan_id:` 在全文恰好出現一次……（包括 `old_plan_id:` 這類位於其他字中的出現）」，之後接一個空白與 `E1-AP-v<N>`。依字面：
- 計畫同時有正常的宣告與 `old_plan_id: E1-AP-v1` 時，出現兩次，拒絕；
- 計畫全文**只有** `old_plan_id: E1-AP-v1` 時，出現恰好一次，而且後面是合格的值，會被當成宣告接受。

#19 的實作（`freeze.py` 第 71～72、239～252 行）與測試（`tests/test_e1_freeze.py` 第 862 行的 `inside_another_word` 案例，以兩次出現測試）都照字面。這不是 Executor 的錯誤：CL-E1-12 寫明規則不是 Executor 的選擇。

缺口在 CL-E1-12 自己：
- `decision-20261119-issue19-qda.md` R-19-15 (c) 把「`plan_id:` 出現在其他字中（`old_plan_id: E1-AP-v1`）」列為拒絕的情形，沒有附帶「另有正常宣告」的條件；
- E1-1 範圍與 AP-13 所說的宣告，是計畫寫明自己的 `plan_id`，而 `old_plan_id` 字面上是另一個名稱。

字面規則與這兩處的本意不一致。

## 2. E-DA 判定：不成立

- **(D2) 不成立。** CL-E1-12 是本 DA 的先前決定，但它沒有被 FA ruling 或經 route 的 Reviewer finding 推翻或爭議。C-19-6 是 Executor 提出的適用問題，Executor 自己也標為「知悉或確認」，不阻擋。
- **(D1) 不成立。** 兩種讀法只在一種形狀上有差別：計畫唯一的 `plan_id:` 嵌在另一個字中。差別的方向由證據決定（第 1 節：R-19-15 (c) 的本意、E1-1 與 AP-13 對「宣告」的定義），兩種讀法並不是同樣合理。

## 3. 裁決（CL-E1-14）

CL-E1-12 第 2 項補上一個條件。其餘各項與「出現次數」的計法都不變：每一個 `plan_id:` 子字串都計入次數，包括位於其他字中的出現，所以兩次以上照舊拒絕。

1. **前一個字元的條件。** 唯一的 `plan_id:` 只有在下列情形才算宣告：它在文字開頭，或者它前一個字元**不是** ASCII 字母、數字、`_` 或 `-`。否則它不是宣告，該計畫視為沒有宣告，拒絕。這與 CL-E1-12 對 `<N>` 之後字元的條件使用同一個字元集合。
2. **舉例。**

   | 寫法 | 結果 |
   | --- | --- |
   | `` `plan_id: E1-AP-v1` ``（`E1-AP-v1` 的實際寫法，前一個字元是反引號）；`- plan_id: …`；檔案第一個字元起的 `plan_id: …`；換行之後的 `plan_id: …` | 是宣告 |
   | `old_plan_id: E1-AP-v1`；`x-plan_id: …`；`myplan_id: …`；`1plan_id: …` | 不是宣告 |

3. **對 `E1-AP-v1` 與之後的版本。**
   - `E1-AP-v1` 符合（前一個字元是反引號），不改版，CL-E1-1 記錄的雜湊不變。
   - AP-13 的新版本依 CL-E1-12 第 5 項加上本條件。

## 4. 對 #19 的要求

**#19 需要修改。** 可以修改的檔案與 `decision-20261119-issue19-qda.md` 第 3 節相同：`experiments/e1_lite/freeze.py`、`tests/test_e1_freeze.py`、`docs/governance/records/worklog/issue-19.md`。

- **R-19-17（行為）。** 宣告的判定依 CL-E1-14：
  - 出現次數照舊恰好一次；
  - 唯一的出現在文字開頭，或前一個字元不是 ASCII 字母、數字、`_`、`-`；
  - 不成立時，在寫出任何檔案之前拒絕，訊息不含 `plan_id` 的值或計畫檔名。
- **R-19-18（測試）。** 只用合成資料。
  - **拒絕的情形。** 下列計畫的全文都只有這一次出現，而且後面是合格的值，都在寫出任何檔案之前拒絕：
    - `old_plan_id: E1-AP-v1`；
    - `x-plan_id: E1-AP-v1`；
    - `1plan_id: E1-AP-v1`。
  - **接受的情形。**
    - `plan_id: E1-AP-v1` 位於文字開頭；
    - 前一個字元是換行、空白或反引號；
    - 本 repo 的 `E1-AP-v1` 照舊被接受。
  - **既有案例。** 既有的 `inside_another_word`（兩次出現）保留。
  - **突變。** 拿掉前一個字元的條件時，至少一個測試失敗。
- **R-19-19（紀錄）。** 在 worklog 追加一節，既有文字保留：
  - D-19-15 由 CL-E1-14 取代，C-19-6 標為「已裁決（CL-E1-14）」；
  - E-2 加入 R-19-17、R-19-18 的測試與結果；
  - E-1 以修改後的 subject 重跑全套 pytest；
  - `freeze.py` 的模組說明與 docstring 寫明前一個字元的條件。

R1 依 CL-E1-12 與 CL-E1-14 判定。#19 的其他要求與證據不受影響。

## 5. 對其他工作的影響；accepted 語義；boundary

- **其他 Tickets。** #17、#18、#20～#23 沒有影響（只有 E1-3 判定宣告）。
- **SIA。** Pack 加入本 record。
- **是否改變 accepted 語義：否。** CL-E1-14 只使 CL-E1-12（DA 的 derived 設計）與它自己的 R-19-15 (c)、E1-1、AP-13 一致；沒有改變 OC-1 的 intent、scope、constraints 或 acceptance semantics。屬治理 §5.3 第 2 類。
- **Boundary：** 在 OC-1 boundary 內（OC-1 §2.1 第 5 項；只影響 E1-3）。
- **需要 acceptor：** 否。
- **Escalation：** 沒有（第 2 節）。

## 6. 檔案與執行紀錄

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261119-issue19-c196.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 第 13 節末追加 CL-E1-14 一段；既有文字沒有改動 |

讀過：
- worklog `issue-19.md` 中 D-19-15 與 C-19-6；
- `freeze.py` 中含 `plan_id:` 的行；
- `tests/test_e1_freeze.py` 中含 `old_plan_id` 的行。

執行：`git log --oneline -4`、`git status --short`（空）。

沒有讀取、列出或搜尋 `data/`；沒有執行 `experiments/` 下任何腳本；沒有讀 `.env`；沒有網路請求，沒有碰 GitHub。沒有修改實作、測試或 worklog，沒有派工任何 subagent。本機 commit 只含上表兩個檔案（SA-1）。

Decision: C-19-6——E-DA 不成立；CL-E1-14：唯一的 `plan_id:` 只有在文字開頭、或前一個字元不是 ASCII 字母、數字、`_`、`-` 時才算宣告，出現次數的計法不變；**#19 需要修改**（R-19-17～R-19-19，檔案範圍同 R-19-12～R-19-16）；`E1-AP-v1` 不改版；在 OC-1 boundary 內，不改變 accepted 語義，不需要 acceptor，沒有 escalation。
