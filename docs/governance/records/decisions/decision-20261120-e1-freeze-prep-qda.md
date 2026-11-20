# Decision record — W-PREP audit 的 routing signals Q-DA-PREP-01、Q-DA-PREP-02（與 C-2、C-3）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261120-e1-freeze-prep-qda`（v1） |
| 日期 | 2026-11-20 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | 主 session（coordinator）依 W-PREP 的 R1 audit route 至 DA |
| Work Contract | acceptor 2026-11-20 的指示 → `decision-20261120-e1-freeze-preparation.md`（commit `5138f5b`，blob SHA-256 `86a1fc02e1c054a1aecd4b7cbfe1a90f94d7a33a14a6ed07b49d1bdc53791cd4`）第 5、6、9 節 |
| 輸入 | Audit `docs/governance/records/audit/20261120-e1-freeze-prep-c1-r1.md`（commit `54a379f`，`primary_reviewer` Codex，`Verdict: PASS`，§6 全文）；worklog `docs/governance/records/worklog/20261120-e1-freeze-prep.md` 的 D-1、D-2、D-5、C-1～C-3；實作 commit `e13513f` 的 `experiments/e1_prep/prefreeze_checks.py`（`_roles_codes`、`align_roles`、`ALIGN_REQUIRED`）與 `tests/test_e1_prefreeze_checks.py`（AC(1)、AC(8)、AC(10) 的測試） |
| **結論** | **Q-DA-PREP-01**：AC(1) 的「只有該代碼 FAIL」讀作「FAIL 集合恰為 §5.1 定義對該變體必然產生的集合」；M4 依設計是冗餘檢查，不可能單獨 FAIL。Executor 的實作與 exact-set 測試符合。**Q-DA-PREP-02**：(a′) 的前提更正為「D1、D2、D3、M1、M3 都 OK，而 FAIL 集合是 {M2} 或 {M2, M4}」；工具的拒絕集合（D1～D3、M1）足以保證安全，M3 由呼叫者的前提與重跑 R0 處理。**C-2** 文字同步；**C-3** 不加標籤。**不需要任何程式或測試變更。** W-PREP 在 dispatcher 記錄 N-PREP-01 的 binding 證據後可以結案。不改變 accepted 語義；不擴大 RB-7；沒有 escalation |

## 1. Q-DA-PREP-01：AC(1) 的單碼 FAIL 與耦合的定義

**問題。** `decision-20261120-e1-freeze-preparation.md` §5.6 AC(1) 要求每個代碼的各變體「各至少一例 FAIL，且只有該代碼 FAIL」。依 §5.1，D3、M2、M4 彼此耦合：M4 以對照表中 `holdout` 的項目重算雜湊，與 D3 比對同一個預期值。所以把一趟 `pace` 標為 `holdout`，必然同時使 M2 與 M4 FAIL；預期值不符時，D3 與 M4 同時 FAIL。

**裁決（CL-PREP-1）。**
1. AC(1) 的「只有該代碼 FAIL」讀作：**每個變體的測試斷言的 FAIL 集合，恰好等於 §5.1 的定義對該輸入必然產生的集合，而且包含該變體所屬的代碼**。測試不得多出定義沒有導出的代碼，也不得少列被導出的代碼。
2. 代碼若有可能單獨 FAIL，AC(1) 另要求至少一例只有它 FAIL。依 worklog D-1，D1、D2、D3、M1、M2、M3 都有這樣的例子。
3. **M4 依設計是冗餘的檢查**，原 record §5.1 已寫明「冗餘但直接對應凍結清單的值」。它不可能單獨 FAIL：M2 OK 時，對照表的 `holdout` 集合等於指定檔的 `holdout`；D3 OK 時，該集合的雜湊等於預期值，所以 M4 也 OK。M4 這一項的 AC(1) 由它出現在 {M2, M4}、{D3, M4} 等耦合集合中的測試滿足。
4. 依據：§5.1 只有一種合理讀法。把演算法改成「只回報一個代碼」會隱藏真實的 FAIL，違反「全部檢查都執行並各自回報代碼」；改 M4 的定義則會失去它與凍結清單 FM-5 值的直接對應。這是 AC 文字的 clarification（治理 §5.3 第 2 類），不改變 §5.1 的任何檢查。
5. 對實作的判定：`_roles_codes` 逐碼計算，`test_ac1_every_code_has_a_case_where_only_it_fails` 與 exact-set 測試符合本列。不需要修改。

## 2. Q-DA-PREP-02：(a′)／`align-roles` 的前提

**問題。** 原 record §5.5、§6 (a′)、§9 第 2 步都寫「只有 M2 FAIL」。但行程對照表沒有依 CR-01 §13 更新時，最可能的狀態是 M2 與 M4 同時 FAIL：舊的保留行程、新的保留行程或被排除那一趟的角色錯誤，都會改變對照表的 `holdout` 集合。audit 與 AC(8) 的 `_stale_entries` 都觀察到 {M2, M4}。所以原文的前提幾乎不會成立，(a′) 不能處理 B-4 最可能的情形。原文把 M4 漏掉了，是本 DA 的錯誤。

**裁決（CL-PREP-2）。**

1. **呼叫者的前提**（判斷依據是 S1 `roles` 對每個代碼印出的 `OK`／`FAIL` 行）：D1、D2、D3、M1、M3 都是 `OK`，而且 FAIL 的代碼集合恰為 **{M2}** 或 **{M2, M4}**。
   - 這是角色標錯能產生的全部情形。依第 1 節第 3 項，M2 OK 而 D3 OK 時 M4 一定 OK，所以 {M4} 單獨 FAIL 不會出現。
   - 其他任何組合（含 D1～D3、M1、M3 任一 FAIL，或輸入被拒絕 exit 2）：不執行 `align-roles`，停止並回報 acceptor。
2. **為什麼 M3 必須在前提內。** `align-roles` 只改 `trip_role`，不改 `inventory_status`。M3 FAIL 表示對照表的 `included` 狀態與 CR-01 §13 的套用結果不一致，那是資料範圍的不一致，不是角色標錯，只有 acceptor 能處理（AQ-2 的同類事項）。對齊之後的新檔仍會 M3 FAIL，所以重跑 R0 也不會通過；不先排除它，只會多產生一個用不到的私有檔。
3. **工具的拒絕集合足夠，不需要修改。**
   - `align_roles` 在 D1、D2、D3、M1 任一不 OK 時拒絕，不寫出任何東西。這四項保證指定檔本身可信（規則、16／4／1、`17c33336…`），而且對照表的趟集合與它相同，所以新檔的每一項角色都有唯一的來源。
   - 安全不依賴工具是否檢查 M3：`align-roles` 不開啟 GPX，只建立一個新的私有檔。新檔必須重跑 `roles` 並**全部代碼 OK** 才能進入 S2，M3 FAIL 的情形在那裡一定停下。
   - 把呼叫者的前提再寫進工具是重複的防線。這需要 targeted correction 與另一輪 audit；acceptor 已指示不增加不必要的 review cycle，本 DA 不要求它。
4. **對齊後的規則**（不變，再確認）：新檔建立之後，以新檔重跑 `roles`，必須 `verdict: PASS`（D1～D3、M1～M4 全部 OK）才可進入 S2。之後 S2～S5 與 W-E1-RUN 一律使用新檔，原檔不修改。
5. 本裁決只更正呼叫的條件，**不擴大 RB-7**：(a′) 讀取的檔案、寫出的單一新檔與其位置都與原 record 相同；(a′) 仍要 acceptor 授權才成立。

**給 acceptor 的 (a′) 最終文字**（取代原 record §6 (a′) 的請求內容；請 acceptor 回覆「授權 (a′)」或修改它）：

> **(a′) 條件式：建立對齊的行程對照表。**
> - 條件：S1 `roles` 的輸出中，D1、D2、D3、M1、M3 都是 OK，而且 FAIL 的代碼只有 M2，或只有 M2 與 M4。
> - 動作：以 `PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_prep/prefreeze_checks.py align-roles --trip-manifest data/private/m1b/trip_manifest.json --designation data/private/cr01/holdout_designation.json --out data/private/e1_freeze/trip_manifest_e1.json` 建立新檔。
>   - 只讀 a-1、a-2 兩個檔。
>   - 以「不存在才建立」寫出這一個新檔；只有 `trip_role` 依保留行程指定檔改寫（`pace`／`holdout`／被排除那一趟為 `excluded`），原檔不修改。
>   - 不開啟任何 GPX。
> - 接著以新檔重跑 `roles`，必須 `verdict: PASS` 才可進入 S2。之後 S2～S5 與凍結之後的 W-E1-RUN 都以新檔作為行程對照表。
> - 其他任何 FAIL 組合，或重跑後仍不是 PASS：停止，不讀任何 GPX，回報 acceptor。

## 3. C-2：AC(10) 的箭頭順序（CL-PREP-3）

原 record §5.6 AC(10) 的箭頭清單把 `ingest` 寫在 `roles` 之前。同一句寫「依第 9 節的順序」，而第 4 節 D-2 的更正理由就是 R0 必須在任何 GPX 被開啟之前。所以第 9 節的順序為準，AC(10) 讀作：`roles`（核心函式，合成預期值）→ `ingest` 的 `main`（帶 `--manifest`）→ `greg` → `scope` → `freeze.freeze(...)` → `read_manifest` 與 `verify_freeze`。原箭頭是本 DA 的筆誤。實作與測試（worklog D-2；audit §4 AC(10)）符合，不需要修改。

## 4. C-3：`align-roles` 的標籤（CL-PREP-4）

不加標籤。§5.5 只要求計數與新檔的規則 B SHA-256。`align-roles` 不產生任何檢查結果或實驗數字；它的輸出是寫檔的回報，沒有可能被誤讀為 E1 Lite 結果的內容。AC(6)「含標籤中的『not an E1 Lite result』」只適用於有標籤的 `roles`、`greg`、`scope`。不需要修改。

## 5. 是否需要程式變更；W-PREP 的結案

- **程式與測試：不需要任何變更**，也不需要 targeted correction。第 1～4 節都是契約文字的 clarification，實作已符合。
- **原 record 的同步**：在 `decision-20261120-e1-freeze-preparation.md` 檔尾追加「Clarifications（2026-11-20）」一節（CL-PREP-1～CL-PREP-4，只追加，沒有刪改既有文字），與原文衝突處以該節為準。§5.5、§6 (a′)、§9 第 2 步的註解中「只有 M2 FAIL」都依 CL-PREP-2 讀。追加之後原 record 的 blob SHA-256 不再是 `86a1fc02…`；W-PREP audit 所審的契約身分仍是 `5138f5b` 的版本，追加的部分不改變受審的 AC 或實作要求，不構成重審的理由。
- **W-PREP 的結案**：可以結案，條件如下。
  1. dispatcher 依 audit 的 N-PREP-01，把本次 `primary_reviewer` 派工的 binding 證據寫入 W-PREP worklog 並建立引用：有效 mapping、fresh dispatch、rollout 的存取限制、audit record 原樣複製後的 SHA-256。
  2. worklog 引用本 record 作為 Q-DA-PREP-01、Q-DA-PREP-02、C-1～C-3 的處置。

  R1 `Verdict: PASS`，沒有 blocking finding；兩個 routing signal 由本 record 關閉，不需要 R2 或另一輪 audit。N-PREP-01 若發現 mapping 不符，依 Bindings 第 3.1、3.3 節的替代規則處理，本裁決不替它作判定。
- 結案不代表任何真實執行：R0、G-REG、AQ-1、凍結仍是 NOT RUN，需要授權 (a)、(a′)、(b)、(c)、(d) 與 Q-1。

## 6. 是否改變 accepted 語義、boundary、escalation

- **是否改變 accepted 語義：否。** 只澄清 AC(1)、AC(10)、AC(6) 的讀法，並更正 (a′) 的前提。§5.1 的檢查、工具的行為與 RB-7 的範圍都沒有改變（治理 §5.3 第 2 類）。(a′) 本身仍待 acceptor 授權；本 record 沒有代行。
- **Boundary：在 OC-1 boundary 內**，同原 record 第 10 節。
- **Escalation：沒有。** E-DA/D1 不成立：每一題都只有一種合理讀法，可由既有定義裁決。E-DA/D2 不成立：Q-DA-PREP-02 指出的是本 DA 原文的遺漏（漏掉了定義必然帶出的 M4），原決定沒有被 FA ruling 推翻，也沒有 Reviewer finding 在實質上爭議它的設計；reviewer 只要求釐清，本 DA 據定義更正。

## 7. 受影響的 work items 與 evidence

- **W-PREP**：第 5 節；不需要修改程式。
- **W-FREEZE**：第 9 節第 2 步依 CL-PREP-2 的條件判斷是否使用 (a′)。
- **授權清單**：(a′) 改用第 2 節的最終文字；(a)、(b)、(c)、(d) 與 Q-1 不變。
- **原 record**：追加 CL-PREP-1～CL-PREP-4。

## 8. 執行紀錄

讀過：audit record 檔首、§4、§5、§6 全文、§7；worklog D-1、D-2、D-5、C-1～C-3 與結尾的 owner 列；`prefreeze_checks.py` 的 `CODES`、`ALIGN_REQUIRED`、`_roles_codes`、`check_roles`、`roles_lines`、`align_roles`；`tests/test_e1_prefreeze_checks.py` 中 `_stale_entries` 與 AC(8) 的測試開頭；原 record 第 5、6、9 節。執行：`git log`、`git status --short`、`wc`、`grep`、`sed`（只在 `docs/governance/records/`、`experiments/e1_prep/`、`tests/`）。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env` 或 GPX，沒有執行 `experiments/` 的任何腳本，沒有網路請求；沒有修改程式、測試或其他 record（原 record 只在檔尾追加 Clarifications）；沒有派工任何 subagent。本 DA 在 topic branch 作本機 commit（SA-1），只 stage 本檔與原 record；沒有 push。

Decision: Q-DA-PREP-01 — AC(1) 的 FAIL 集合恰為 §5.1 定義必然產生的集合；M4 是冗餘檢查，不可能單獨 FAIL；實作符合。Q-DA-PREP-02 — (a′) 的前提為 D1、D2、D3、M1、M3 都 OK 且 FAIL 集合為 {M2} 或 {M2, M4}；工具的拒絕集合足夠，M3 由前提與重跑 R0 處理；(a′) 的最終文字在第 2 節，仍待 acceptor 授權。C-2 依第 9 節同步；C-3 不加標籤。不需要程式變更；W-PREP 在 N-PREP-01 的 binding 證據記錄後可以結案。不改變 accepted 語義；沒有 escalation。
