# Decision record — SPEC-E2 依 acceptor 對 AQ-E2-1、AQ-E2-2 的回答（CL-E2-15）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261127-e2-aq-answers-qda`（v1） |
| 日期 | 2026-11-27 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；預設 mapping。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 61～63（HEAD `169cf9c`，branch `oc1-run7-e2`） |
| 依據的 acceptor 決定 | `docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的 **D-6**（AQ-E2-1：「(A) 不出真實行程題」）與 **D-7**（AQ-E2-2：「(B) 12/5 先凍結程式」：12/5 只凍結 E2 的程式、提示與設定；題庫與資料快照在相關工作完成後再凍結（約 12/9），正式 E2 壓縮到 12/10–12/12）。D-7 改變 `DESIGN.md` §9.3 的已接受時程，acceptor 的回答即該 contract change 的接受（治理 §5.3）。D-1～D-5、D-8 與 Bindings m9 不在本 record 處理 |
| 所屬 Spec | SPEC-E2 v1（`derivation-spec-e2.md`；本 record 之前的 SHA-256 `d6a4ca3f…3822`）。本 record 是 clarification **CL-E2-15**（治理 §5.3 第 2 類：把已接受的變更落實到 derived contract），追加於第 14 節；另 derive 一張新 Ticket **E2-8** |

## 1. 自行核對的事實

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | SPEC-E2 已預設 v1 沒有真實行程題（DD-E2-3）、`real_trip` 必須是 `null`（EM-4）、抵達時間誤差不適用（AP2-5）；G2-16、W-E2-REAL、G-13 等待 AQ-E2-1 | `derivation-spec-e2.md` 第 4.2、4.4、5.1、5.5、5.6、8.3 節 |
| F-2 | SPEC-E2 的凍結是一次寫出一份 E2 凍結清單（EM-1～EM-9）：程式指紋 EF-6（`src/moto_copilot/` 全部 `.py` 加 `experiments/e2/` 全部 `.py`）、`settings`、分析計畫與題庫、資料一起；`freeze_e2.py`（E2-3，已結案）只有這一種凍結 | SPEC-E2 EM-2、EM-6；`experiments/e2/manifest.py` 第 83～89、282～301 行 |
| F-3 | 「提示與設定」的位置：A1／A2 的提示與 TI 在 `experiments/e2/prompts.py`（E2-6，實作中）；A3 的提示在 `src/moto_copilot/planner/llm/prompts.py`；三組共用的 model、effort、`max_tokens` 在 `planner/llm/budget.py`、`transport.py`；E2 的 `settings` 值在 `experiments/e2/manifest.py` 的 `SETTINGS` | GR-1～GR-3；各檔的常數 |
| F-4 | `experiments/e2/ANALYSIS_PLAN.md`（`E2-AP-v1`，E2-1，已結案）依 SPEC-E2 在 commit `a6af290` 的內容寫成：AQ-E2-1、AQ-E2-2 記為「待 acceptor」，第 7 節轉寫 G2-1～G2-18 的舊狀態，「本計畫不定凍結日期」；沒有 CL-E2-6～CL-E2-14（其中 CL-E2-9 (2)、CL-E2-10 (ii)、CL-E2-11、CL-E2-12、CL-E2-14 影響題庫的條件、敏感度分析與報告）。AP2-10：題庫凍結之前要修改，只能發布新版本並由 DA 以 decision record 寫明理由 | `ANALYSIS_PLAN.md` 第 3～28、249～274 行；SPEC-E2 AP2-10 |
| F-5 | `DESIGN.md` §9.3 的 12/5 列另有「功能凍結」與「12/5 之後不加功能」；A3 是完整的 MVP，它依賴的 W-VAL-R3、W-CON-WX、G-SRC（與 A2 的 T7、AQ-E2-3 的知識庫）都是產品程式，目前沒有 derive 或沒有完成 | `DESIGN.md` §9.3；SPEC-E2 第 4.1、4.4 節 |
| F-6 | `DESIGN.md` §6.3：Pilot 在 12/4 之前完成，可以據此調整提示、工具與設定，12/5 凍結之後不再調整；P-10：正式 E2 最晚 12/8 開始 | `DESIGN.md` §6.3「時程、Pilot 與預算」 |

## 2. 裁決：CL-E2-15

**(1) D-6：沒有真實行程題（定案）。** DD-E2-3 由「v1 不建立」改為「E2 不出真實行程題」（acceptor 的決定）。G2-16、W-E2-REAL、B-E2-10、AQ-E2-1 **結束**；封存資料中 E2 的部分是「無」，SPEC-E1 的 G-13（IS-6）依 D-6 **結束**，E1 的解封不再等待 E2。EM-4 的 `real_trip = null`、AP2-5 的「不適用」、BK-2 的 `simulated_scenario` 不變，現行程式不需要修改。**AP2-9 增加揭露 RT-D1**：「E2 不含真實行程題（專題負責人 2026-11-27 的決定）；抵達終點時間誤差不適用；E2 沒有使用保留行程。真實行程的時間準確度不在 E2 的結論內。」`DESIGN.md` §6.2、§6.3 中保留行程供 E2 真實行程題的句子，由文件工作同步（TI-E2-DOC）。

**(2) D-7：兩階段的凍結。**

- **第一階段（程式凍結，12/5 或之前）。** 凍結的對象是 E2 的程式、提示與設定（F-3）：`experiments/e2/` 下全部 `.py` 與分析計畫；`src/moto_copilot/planner/llm/prompts.py`；三組共用的設定（`budget.py` 的 `MODEL`、`MAX_TOKENS`，`transport.py` 的 `EFFORT`，`manifest.py` 的 `SETTINGS`）。`src/moto_copilot/` 的其他程式：依 `DESIGN.md` §9.3「12/5 之後不加功能」，**預設同時凍結**（見 (4) 的 AQ-E2-4）。紀錄的方式：**SPEC-E2 的 DA phase acceptance record 記錄第一階段**——受審 subject 的 commit、以 `manifest.code_fingerprint` 計算的 EF-6 全部檔案與雜湊、分析計畫的 `plan_id` 與規則 T 雜湊、`SETTINGS`。所以 SPEC-E2 的 SIA 與 phase acceptance 必須在 12/5 或之前完成；做不到時，Orchestrator 向 acceptor 回報時程，不由 Agents 調整。第一階段不寫出 E2 凍結清單，也不需要題庫或資料（`freeze_e2.py` 不變）。
- **兩階段之間。** 提示與設定的檔案（上段列出者）**不得改變**（規則 T 雜湊相同）。EF-6 的其他檔案只能作錯誤的修正，每一項由 DA 以 decision record 寫明檔案、理由與對 E2 的影響；不得加功能。Pilot：第一階段之前完成的 Pilot 可以調整提示與設定；第一階段之後的 Pilot 只作 smoke test 與成本估算（驗收標準 6），不得據以調整（F-6）。
- **第二階段（題庫與資料的凍結，約 12/9）。** 照 EM-1～EM-9 以 `freeze_e2.py` 寫出 `purpose = formal` 的 E2 凍結清單（W-E2-FREEZE），格式與腳本不變。W-E2-FREEZE 另加一步：以 `manifest.code_fingerprint` 比較清單的 `code.files` 與第一階段的紀錄，每一個差異都必須對應到上段的錯誤修正 decision record，提示與設定的檔案必須相同；不符時不 commit，route 至 DA。這一步由執行者以既有的公開函式完成並記在 worklog，**不需要修改 E2-3**。若之後要自動化，屬新的 work item（TI-E2-2STAGE），不重開 E2-3。
- **正式 E2**：依 D-7 在 12/10–12/12 執行（取代 P-10 的「最晚 12/8 開始」；題數不足仍依 P-10 明示未達）。

**(3) 第 4.4 節的凍結條件，依兩階段改讀：**

| # | 改讀 |
| --- | --- |
| G2-2、G2-3 | 屬第一階段。G2-2 的分析計畫改為 `E2-AP-v2`（E2-8）；G2-3 的提示與設定在第一階段凍結 |
| G2-1 | 第一階段的前提：E2-1～E2-8 結案、SPEC-E2 的 SIA closure 與 phase acceptance（含 (2) 的第一階段紀錄），12/5 或之前 |
| G2-4 | 不變（E2-4 已結案） |
| G2-5～G2-14 | 屬第二階段；期限由 12/5 改為第二階段（約 12/9）。它們的授權狀態依 acceptor 2026-11-27 的 D-1～D-5 已改變；各 work item 的子額度、明確路徑與網路請求由之後的 derivation 寫定，本條不重寫 |
| G2-11 | Pilot：依 (2) 的兩階段之間規則 |
| G2-15 | 分成 **G2-15a**（第一階段的紀錄：SPEC-E2 phase acceptance record，12/5 或之前）與 **G2-15b**（E2 凍結清單與它的 commit，第二階段；含 (2) 的比較步驟） |
| G2-16 | **結束**（D-6） |
| G2-17 | 不變：AQ-E2-3 仍待 acceptor |

**(4) 新的 acceptor 事項 AQ-E2-4（fail closed 的預設已寫在 (2)）。** D-7 的「題庫與資料快照在相關工作完成後再凍結」沒有說明「相關工作」是否包含 12/5 之後的**產品程式**工作——W-VAL-R3、W-CON-WX、G-SRC 的工具、A2 的 T7（與 AQ-E2-3 的知識庫）。A3 在沒有規則 3 與天氣工具時不能執行（RN-6）。這些工作若在 12/5 之後才完成，就同時與 `DESIGN.md` §9.3「12/5 之後不加功能」和第一階段的程式凍結衝突；這是已接受的時程語義，本 DA 無法確立它在 D-7 的範圍內，所以 fail closed：預設不允許，產品程式在第一階段一併凍結。原文：

> D-7 的「相關工作」是否包含 12/5 之後完成的產品程式（W-VAL-R3、W-CON-WX、G-SRC 的工具、A2 的天氣工具，以及可能的知識庫）？(A) 包含：第一階段只凍結 `experiments/e2/`、提示與設定，這些產品程式在第二階段之前完成並以第二階段的指紋為準（等於放寬「12/5 之後不加功能」到這些項目）；(B) 不包含：它們必須在 12/5 之前完成，否則 A3 不能執行、E2 無法以 A3 正式執行。不回覆時依 (B)。

**(5) 新 Ticket E2-8：分析計畫 `E2-AP-v2`。** 依 F-4 與 AP2-10，`E2-AP-v1` 的狀態與凍結條件已不正確，也缺少影響分析與報告的 CL-E2-6～CL-E2-15；第一階段必須凍結正確的計畫。

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `experiments/e2/ANALYSIS_PLAN_v2.md`：`E2-AP-v1` 的全部內容依 SPEC-E2 在建立 Issue 時的 commit 重新轉寫，加上 CL-E2-6～CL-E2-15 中影響題庫條件、分析與報告的部分，以及 D-6、D-7。檔首恰一個 `plan_id: E2-AP-v2`、寫定日期、「正式執行開始之後不改」、依據的 Spec 與本 record |
| AC | (1) E2-1 的 AC(1)～(6) 對 v2 成立（含 CL-E2-2～CL-E2-5 的既有轉寫）。(2) 另含：CL-E2-9 (2) 的暮光終缺漏限制；CL-E2-10 (ii) 敏感度分析的未納入列；CL-E2-11 的 `no_answer` 與 `model_refusal` 的欄位；CL-E2-12 的 Pilot 的 3 題與「PILOT — not an E2 result」；CL-E2-14 的凍結時 OR-6 計數；CL-E2-15 的 RT-D1、兩階段的凍結與 (3) 的凍結條件。(3) AQ-E2-1、AQ-E2-2 寫為已決定（D-6、D-7）；AQ-E2-3、AQ-E2-4 寫為待 acceptor；Q-E2-NC 寫為已裁決（CL-E2-2）。(4) `experiments/e2/ANALYSIS_PLAN.md` 的位元組不變。(5) 不含 `trip_id`、座標、私有檔名或路徑。(6) worklog 附對照表：計畫的每一段 ↔ SPEC-E2 的 ID |
| 排除 | 計畫內容的新增或修改（只轉寫；發現矛盾時 route 至 DA）；修改 `DESIGN.md` 或其他檔案 |
| 依賴 | 無（只新增一個檔，可以與 E2-5、E2-6 並行） |
| AB | AB-11 的部分 |
| 高風險類別 | **H-3**（E2 的分析計畫，判定 3.3 第 2、4 項） |
| FM-6 | 不觸及 |

Issue 內文依 SPEC-E2 §6.0（§6.0 全文＋本節的表＋引用行），由 Orchestrator 建立，同 E2-1～E2-7。第二階段的 E2 凍結清單的 `analysis_plans.e2` 指向 `E2-AP-v2`。

**(6) 對進行中 Ticket 的 AC。**
- **E2-5（實作中）AC(9) 增加**：Markdown 結果表與 JSON 的說明欄位含 RT-D1。其他 AC 不變。
- **E2-6（實作中）**：不變。它的提示與設定在第一階段凍結（G2-3），之後不得修改。
- **E2-7**：不變（`real_trip` 必須是 `null` 已由 E2-3 的格式保證；第二階段的比較步驟屬 W-E2-FREEZE）。
- E2-1～E2-4（已結案）：不重開。E2-1 的 `E2-AP-v1` 由 E2-8 的 v2 取代為凍結時的計畫，檔案保留。

## 3. 是否改變 accepted 語義；boundary；acceptor；escalation

- **是否改變 accepted 語義：** D-7 改變了 `DESIGN.md` §9.3 的凍結定義與 P-10 的日期，那是 acceptor 已接受的 contract change；本 record 只把它落實到 SPEC-E2（治理 §5.3）。D-6 縮小的是題型，由 acceptor 決定。本 record 自己沒有改變任何 accepted 語義；與 §9.3「12/5 之後不加功能」可能衝突之處沒有裁決，交 acceptor（AQ-E2-4）。
- **Boundary：在 OC-1 boundary 內**；無法確立的部分已 fail closed（AQ-E2-4 的預設 (B)）。
- **Acceptor：** 新增 **AQ-E2-4**。`DESIGN.md` 的文字同步（§6.2、§6.3、§9.3）屬之後的文件工作（TI-E2-DOC）。
- **Escalation：沒有。** E-DA/D1 不成立：(1)、(2)、(3)、(5) 由 D-6、D-7 與既有的 EF-6、AP2-10 裁決；(4) 是接受的缺口，依治理 §2.5 route 至 acceptor。
- **新的 tracked 或 work items：** E2-8（新 Ticket）；AQ-E2-4（acceptor）；TI-E2-2STAGE（第二階段比較步驟的自動化，可選，owner DA，沒有指示就不做）；SPEC-E2 phase acceptance 的第一階段紀錄義務（DA，12/5 或之前）。結束：G2-16、W-E2-REAL、B-E2-10、AQ-E2-1、AQ-E2-2、G-13。

## 4. 執行紀錄

讀過：`decision-20261127-acceptor-authorizations.md` 全文；`derivation-spec-e2.md` 第 4.4、5、8.3、10 節與第 14 節；`experiments/e2/ANALYSIS_PLAN.md` 的檔首與第 7 節；`experiments/e2/manifest.py` 的 `SETTINGS` 與 `code_fingerprint`；`planner/llm/budget.py`、`transport.py` 的常數；`DESIGN.md` §6.3、§9.3。執行：`git log`、`git status --short`、`git ls-files experiments/e2`、`sha256sum`。沒有執行任何程式或測試。

沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`，沒有讀 `.env`；沒有網路、API、LLM 或 GitHub 呼叫；沒有修改程式、測試、run record；`derivation-spec-e2.md` 只在第 14 節的檔尾追加。只以明確路徑 stage 本 record 與 `derivation-spec-e2.md`，本機 commit，不 push。

Decision: CL-E2-15 — D-6：E2 不出真實行程題，G2-16、W-E2-REAL、G-13 結束，AP2-9 加 RT-D1；D-7：兩階段凍結——第一階段（12/5 或之前）以 SPEC-E2 的 phase acceptance 記錄 E2 的程式、提示與設定的指紋，之間只允許有 decision record 的錯誤修正，第二階段（約 12/9）以不變的 `freeze_e2.py` 寫出清單並比較指紋；正式 E2 在 12/10–12/12；新 Ticket E2-8（`E2-AP-v2`）；E2-5 AC(9) 加 RT-D1；新 acceptor 事項 AQ-E2-4（產品程式在 12/5 之後的工作，預設不允許）；沒有 escalation。
