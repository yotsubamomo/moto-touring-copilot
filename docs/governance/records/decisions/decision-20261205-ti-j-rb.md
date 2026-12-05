# Decision record — TI-J-RB：W-LIVE-3 仍沒有引用之後，AB-9 的決定點（(R-b)／(R-c)）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261205-ti-j-rb`（v1） |
| 日期 | 2026-12-05 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（run record 事件 445；branch `oc1-run7-e2`，HEAD `79c27e7`，未 push） |
| Work item | TI-J-RB（`derivation-w-live-3.md` §14.3、§17；`decision-20261205-oc1-judgement.md` §4.2、§6）。不是實作，不是 release authorization |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）AB-9、§3.2、§4.2、§9.1 C-1 |
| **結論（條件式）** | **AB-9 維持未完成（FAIL）。** 本 DA 裁決 TI-J-RB 的設計部分：若走 (R-b)，形式是 **(R-b1)「只改 DD-KB-7 的 EXPLAIN 規則文字、附 B3 回復保護」**——只改 `planner/llm/explain_kb.py` 的 `_KB_RULES`（加一條「說明 `unknown_rules` 中的規則時，與該規則相關的摘要要使用並引用」的規則，保留「沒有使用就不放」與 DD-KB-6 (4) 的 fail closed），不改 KB-v1、不改 D-39 的凍結檔；以 SPEC-KB v1.1 的單一 Ticket（Formal，單 Ticket fast path，R1 兼作 SIA）實作，之後以新的 W-LIVE-4 在新的程式基線 B4 上同時重新取得 AB-9、AB-1、AB-5 的實際執行證據；**12/12 的關卡 G-RB** 未達成時，以新的 revert commit 把程式回復到等於 B3，改走 (R-c)。KB 內容的變更（(R-b2)）、不改程式的再一次重跑（(R-e)）、由主程式確定性地附上出處（(R-d)，屬 contract change）與延後 Final Handover（(R-f)）都考慮過、不建議。**(R-b1) 與 (R-c) 之間的選擇需要 acceptor 親自回答 Q-RB-1**（(R-b1) 需要用盡的子額度以外的新支出（RB-4）與 `data/private/profile/` 的再次讀取（RB-7）；(R-c) 是以未完成的 Must 交付（RB-2、OC-1 §3.2）；D-19 不適用）。本 DA 建議 **(A)＝(R-b1)**。**條件**：本 record 依據的事實（第 1 節 P-1～P-3）是 Executor 與 Orchestrator 的主張，W-LIVE-3 的 independent audit（Claude path，`audit/20261205-live3-c1-r1.md`）尚未 closure；closure 與 P-1～P-3 矛盾時，本 record 受影響的部分不生效、送回 DA；(A) 之下 W-LIVE-4 的付費步驟在 closure 之前不得開始。不是 E-DA/D1、也不是 D2；在 OC-1 boundary 內；不改變 accepted 語義 |

## 1. 事實（待 W-LIVE-3 audit closure 確認的主張）

| # | 主張 | 出處 |
| --- | --- | --- |
| P-1 | W-LIVE-3 在程式等於 B3（`9fefbb7`）的 HEAD 上依 `derivation-w-live-3.md` 執行：Phase A' 與 Phase B'（G＝2026-12-05）完成，第 11 節的停止條件都不成立；(a) S-C1～S-C3 以真實 API 執行、(b) 一次 Streamlit 規劃（S-D＝S-C1，依 §9.4 第 2 項），Snapshot Mode 開關在按「規劃」前開啟 | worklog `20261205-live3.md` §15.1、§15.5～§15.7、§15.10；run record 事件 445 |
| P-2 | (a) 三個 PlanResult 的 `explanation.planner_text_status` 都是 `attached`、`citations` 都是 `[]`；(b) 的畫面沒有「出處」區塊（(b) 的 PlanResult 與 `planner_text_status` NOT VERIFIED，NV-L11） | worklog §15.5、§15.7、§15.8 |
| P-3 | 以 `query_terms`＋`search(kb, terms, limit=3)` 重算的被檢索條目：S-C1、S-C3 為 `KB-CWA-TOWN`、`KB-CWA-DUSK`、`KB-CWA-TERRAIN`；S-C2 為 `KB-CWA-POP`、`KB-CWA-ALTITUDE`、`KB-CWA-DUSK`；與 derivation §5.4 的推算相同。推薦候選的原因代碼：規則 1 `R1_DUSK_UNAVAILABLE`、規則 3 `R3_OUT_OF_COVERAGE`（S-C2 為 PASS `R3_NO_ALERT_IN_RANGE`）、規則 4 `R4_NO_SOURCE` | worklog §15.5、§15.8 |
| P-4 | W-LIVE-2 的四次（S-A1～S-A3、S-B1）也沒有引用；合計八次以真實 API 的規劃（其中 W-LIVE-2、W-LIVE-3 的 (a) 共六次有 PlanResult 為證，兩次 (b) 以畫面為證）都沒有附出處的說明 | `decision-20261205-oc1-judgement.md` §3 AB-9 列；`audit/20261205-live2-c1-r1.md` §3.3 |
| P-5 | 支出：W-LIVE-2／W-LIVE-3 子額度 US$3.00 已計入 US$3.000000（剩 0）；整體已計入 US$5.780174（D-1 的 US$30 之內；估計與上界，不是帳單） | worklog §15.9；run record 事件 445 |

本 DA 沒有讀 repo 外的 evidence；P-1～P-5 沒有獨立核對。

## 2. 為什麼「檢索已對上」仍沒有引用（repo 所見；DA 推論，模型實際的理由 NOT VERIFIED）

1. **W-LIVE-2 的錯開已被 W-LIVE-3 排除。** `derivation-w-live-3.md` §4 推論 W-LIVE-2 沒有引用，是因為被檢索的摘要只解釋已通過的規則。W-LIVE-3 的 S-C1、S-C3 讓推薦候選的 UNKNOWN 規則正好有條目：`KB-CWA-TOWN`（鄉鎮預報的時段，對應 `R3_OUT_OF_COVERAGE`）與 `KB-CWA-DUSK`（民用暮光終的定義，對應 `R1_DUSK_UNAVAILABLE`）都在送出的三筆之中（P-3），Planner 的文字也談到這些規則無法判定（worklog §15.7 的描述），仍然沒有使用摘要。所以剩下的原因不在檢索，而在 EXPLAIN 的指示。
2. **DD-KB-7 的規則只有「用了才放」，沒有「要用」。** `explain_kb.py` 第 38～44 行的五條規則中，與使用有關的只有「說明中使用某筆摘要的內容時，把它的 doc_id 放進 cited_doc_ids；沒有使用就不放」——它規定的是引用的忠實性，沒有要求說明使用摘要。同一份提示的其他規則都在限縮內容：「只說明輸入的 plan_status，不寫狀態以外的結論」（`prompts.py` 第 258 行）、「不寫輸入沒有的數字」（第 264 行）、「不猜測輸入沒有寫的資訊」（第 205 行）、「只能使用與 plan_status 和規則結果一致的摘要」（`explain_kb.py` 第 41 行），而且說明限 600 字元。在這樣的提示下，不使用摘要是完全合規、也最省事的回答；八次都如此，與這個讀法一致。
3. **不是 defect。** 空的 `cited_doc_ids` 與 DD-KB-7 一致（W-LIVE-2 audit R1 §3.3 的判斷，W-LIVE-3 的 `attached` 也一樣）；不是 DD-KB-6 (4) 的 fail closed（那會使說明不附加，`steps.py` 第 342～356 行），也不是 rule 5 拒絕。所以 (R-b) 是**設計的修改**（SPEC-KB 的 DA 文字，治理 §5.3 第 2 類），不是修錯。
4. **不確定性。** 本節是由提示與程式推得的讀法；真實模型在新的規則下是否會引用，只有以真實 API 執行才能知道（第 4 節的 G-RB 就是為此設的）。

## 3. 選項與後果

| 選項 | 內容 | 修改 | 證據需要重來 | 支出／授權 | 12/12、12/16 之前 | AB-9 的可能結果 |
| --- | --- | --- | --- | --- | --- | --- |
| **(R-b1)**（建議的形式） | 只改 DD-KB-7 的規則文字（`explain_kb.py` 的 `_KB_RULES`），附 B3 回復保護與 G-RB 關卡（第 4 節） | 一個未凍結的程式檔＋釘住提示文字的測試（`tests/test_planner_kb.py` 等 5 個檔共 25 處提到 `EXPLAIN_KB_SYSTEM`／`_KB_RULES`，需要的更新由 Ticket 決定） | 採用 B4 時：AB-1、AB-5、AB-9 的實際執行（由 W-LIVE-4 重新取得）；HR-12（`git diff --quiet C..B3 -- app/ src/moto_copilot/product src/moto_copilot/planner …` 對 B4 不成立，由 W-LIVE-4 (b) 在 B4 上承載）；AB-12 的 11 個指令在 B4 的全新 checkout 重跑；AB-13 的 pytest 與 SPEC-KB v1.1 的 SIA、PA。回復時：都不需要 | 新的子額度（Q-RB-1 (A)：US$2.00）＋RB-7；氣象署請求由 W-LIVE-4 的 derivation 提出（D-19 適用） | 程式修改預計 12/8 前完成；W-LIVE-4 12/8～12/10；G-RB ≤ 12/12（第 4.3 節）。緊，但有約 4 天的程式緩衝 | 提高「使用並引用」的機會；不保證 |
| (R-b2) | 改 KB 內容（例如為規則 4 加條目、改寫摘要使其直接解釋 UNKNOWN 的原因） | `kb-v1.json`（新版本 KB-v2） | 同 (R-b1) | 同上，另需新的網路取得公開出處（D-53 未授權；新網路範圍）與逐筆的出處紀錄 | 較 (R-b1) 長 | 不處理第 2 節第 2 項觀察到的原因（W-LIVE-3 的摘要已對上，仍沒有被使用） |
| (R-b1＋b2) | 兩者都改 | 兩者 | 同上 | 同上 | 很可能來不及 | — |
| **(R-c)** | 以 AB-9 未完成（FAIL）交付並揭露 | 無 | 無 | 無新支出 | 可以（TI-J-DOC 在 W-LIVE-3 audit closure 後即可開始） | 確定未完成；OC-1 未完成 |
| (R-e) | 不改程式，再以真實 API 重跑（新情境或同情境） | 無 | 無 | 新支出＋RB-7 | 可以 | 八次都沒有引用，其中四次摘要已對上；提示不變時新的資訊最少 |
| (R-d) | 由主程式確定性地把被檢索條目的出處附在說明旁（不經語言模型） | 程式 | 同 (R-b1) | 視執行方式 | 可能 | **不是本 DA 能放行的選項**：OC-1 §9.1 C-1 把 AB-9 讀為需要 Planner 實際呼叫語言模型、「Planner 使用知識庫的檢索結果」；以程式附加取代，是改變 AB-9 的 accepted 語義（治理 §5.3 contract change，acceptor），且會使「Planner 使用了該摘要」的陳述不成立（H-3）。不建議 |
| (R-f) | 延後 Final Handover 到 12/16 之後 | — | — | — | 與 D-38（acceptor 自己定的硬期限）衝突 | 只有 acceptor 能改 D-38；不建議 |

**本 DA 對設計部分的裁決**（治理 §3.6-A；SPEC-KB 是 DA derive 的 Spec）：

1. 若走 (R-b)，形式是 **(R-b1)**，不是 (R-b2) 或兩者。理由：(i) W-LIVE-3 已使檢索結果對上說明要解釋的規則（第 2 節第 1 項），尚未解決的是 EXPLAIN 的指示，(R-b2) 不處理它；(ii) (R-b2) 需要新的網路授權與逐筆查證，時程不容許；(iii) (R-b1) 只動一個不在 D-39 凍結清單中的檔（凍結的是兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py`、`experiments/e2/`），沒有知識庫時 EXPLAIN 送出的內容與先前逐位元相同（DD-KB-6 (3)，`explain_kb.py` 模組說明），E2 的重現與不使用知識庫的路徑不受影響；(iv) 忠實性不放寬：「沒有使用就不放」與 DD-KB-6 (4) 都保留。
2. (R-e) 不列為建議：不改變第 2 節第 2 項的原因，預期的新資訊最少。
3. (R-d) 與 (R-f) 不由本 DA 提出為選項（理由見上表）；acceptor 若要考慮，(R-d) 是 contract change，(R-f) 是 D-38 的變更，都要 acceptor 另行決定，本 DA 再評估後果。
4. 在 (R-b1) 與 (R-c) 之間，本 DA **建議 (R-b1)**，理由見第 6 節 Q-RB-1；選擇屬 acceptor（第 5 節）。

## 4. (R-b1) 的設計（Q-RB-1 選 (A) 時才執行）

### 4.1 DD-KB-7 v1.1 的方向（最終文字由 SPEC-KB v1.1 的 derivation 寫定）

- **保留** DD-KB-7 v1 的五條規則（含「沒有使用就不放」「只能使用與 plan_status 和規則結果一致的摘要」「不得寫出 kb_excerpts 以外的知識或出處」「text 中不寫 doc_id」）、`EXPLAIN_SYSTEM` 每一條規則的逐字包含、CL-KB-4、輸入與輸出的 schema、DD-KB-6 (4) 的 fail closed。
- **新增一條規則**，意思是：說明 `unknown_rules` 中的某條規則時，若某筆摘要說明的是該規則的資料或原因，要以一句話使用該摘要的內容（可以改寫，但不加入摘要以外的內容），並把它的 `doc_id` 放進 `cited_doc_ids`；沒有相關的摘要時不必使用。
- 不改 `prompts.py`、不改 KB-v1、不改 `kb_query.py` 的檢索詞、不改 `search`。
- 已知的相容性（DA 由程式推得，Ticket 的 self-verification 與 audit 核對）：KB-v1 摘要中的中文數字（例如「三天」「六度」「四次」）不接 rule 5 的六種單位（`validator/rule5.py` 第 199 行：分鐘、公里、公升、小時、點、%），照用時不會因此被 rule 5 拒絕；`unknown_rules` 是 EXPLAIN 唯一的規則輸入（`prompts.py` 第 127～140 行），所以新規則只談 UNKNOWN。

### 4.2 Work items 與 lane

| 項目 | 內容 | Lane／owner | Audit |
| --- | --- | --- | --- |
| SPEC-KB v1.1 derivation | DD-KB-7 v1.1、單一 Ticket（TI-RB-KB7）、AC（新規則逐字出現在 `EXPLAIN_KB_SYSTEM`；沒有知識庫時的 EXPLAIN 位元組不變；凍結檔不變；全套 pytest 通過）、H-3／H-4 的標示 | DA | — |
| TI-RB-KB7 | 修改 `explain_kb.py` 的 `_KB_RULES` 與受影響的測試；不碰其他檔 | Formal，單 Ticket fast path；`gov-executor` | R1 兼作 SIA；agy（派工前 TI-AGY-VERSION）。SIA 不得豁免 |
| SPEC-KB v1.1 phase acceptance | 引用已 closure 的 SIA；B4＝該 Ticket 結案的 commit | DA | — |
| W-LIVE-4 | 比照 W-LIVE-3（Lightweight，兩個階段），在 B4 上：(a) 最多 3 個 DA 撰寫的合成情境；(b) 最多 2 次 Streamlit 規劃。**必須同時重新取得**：AB-9（`derivation-w-live-3.md` §6 的最低條件）、AB-1（Streamlit 正式入口、Snapshot Mode 開啟、端到端）、AB-5（當天取得的預報快照、至少一次規劃日期在預報涵蓋期間內，使規則 3 依抵達時段以預報判定）。氣象署請求以 D-55／D-59 的形式另提（D-19 適用） | DA derive；`gov-executor`；Orchestrator | Claude path 的 independent audit（H-1～H-3；evidence 在 repo 外） |
| AB-12 的 B4 重跑 | 在 B4 的全新 checkout 與全新 `.venv` 執行文件列為已驗證的 11 個指令（`issue-93.md`、`issue-94.md` 的作法）；第 12 個由 W-LIVE-4 (b) 承載 | 併入 TI-J-DOC 或由 DA 另指定 | 依該 work item |

**開始的條件**：SPEC-KB v1.1 的 derivation 與 TI-RB-KB7 在 Q-RB-1 選 (A) 之後即可開始（不花錢、可回復，不必等 W-LIVE-3 audit）；**W-LIVE-4 的付費步驟要等 W-LIVE-3 audit closure 確認 P-1～P-3**，以及 SPEC-KB v1.1 phase acceptance 之後。

### 4.3 關卡 G-RB 與回復保護

- **時點**：不晚於 2026-12-12（D-39 的功能截止）結束前，由 DA 以一份短的 decision record 判定，Orchestrator 執行。
- **採用 B4 的條件（全部成立）**：(1) SPEC-KB v1.1 的 SIA closure 與 phase acceptance 已完成；(2) W-LIVE-4 在 B4 上至少一次規劃滿足 `derivation-w-live-3.md` §6 的最低條件（Executor 的紀錄；audit 可以在 G-RB 之後 closure）；(3) W-LIVE-4 已在 B4 上取得 AB-1 與 AB-5 的實際執行紀錄；(4) B4 上全套 pytest 通過、私有檔計數 0。
- **任一不成立**：以新的 `git revert` commit（不改寫歷史，SA-1；不是 RB-6）回復 TI-RB-KB7 的修改，使 `git diff --quiet 9fefbb7 HEAD -- src app tests pyproject.toml .streamlit` 再度成立（`experiments/cwa_probe/results/` 的新摘要除外）；B3 上既有的 AB-1、AB-5、AB-12 證據照舊有效；AB-9 依 (R-c) 處理。
- **G-RB 之後**：W-LIVE-4 的 audit 若推翻第 (2) 或 (3) 項，回復同樣以 revert commit 進行（D-39 的 12/13～12/15 允許修錯；回復到已審查的基線不是新功能），並修正已寫入的文件；AB-9 依 (R-c) 再判定。這是 (R-b1) 的殘餘風險，Q-RB-1 (A) 的文字已寫明。

### 4.4 時程（今天 2026-12-05；D-38 硬期限 12/16）

| 時點 | 項目 |
| --- | --- |
| 12/5～12/6 | acceptor 回答 Q-RB-1；DA 的 SPEC-KB v1.1 derivation |
| 12/6～12/8 | TI-RB-KB7 的實作、agy R1（兼 SIA）、需要時 R2；DA phase acceptance → B4 |
| 12/8～12/10 | W-LIVE-4 的 derivation（氣象署請求 D-19）、Phase A'／B'（W-LIVE-3 audit closure 之後）；audit；AB-12 的 B4 重跑可並行 |
| ≤ 12/12 | G-RB：採用 B4 或回復 B3 |
| 12/13～12/15 | TI-J-DOC、AB-9／AB-12 的再判定、release gate |
| 12/16 | Final Handover（acceptor，RB-1、RB-2） |

## 5. Boundary determination

1. **(R-b1) 在 OC-1 boundary 內。** 它修改的是 DA 文字的提示（DD-KB-7，治理 §5.3 第 2 類），目的就是 AB-9 已接受的「Planner 使用知識庫的檢索結果，產生附來源的說明」；不新增 Must、不恢復 Scope Reduction、不改凍結檔。實作的授權由 OC-1 §4.1 涵蓋（Ticket、Executor、audit、本機 commit），D-63 的「不修改程式」只約束 W-LIVE-3。**但**：(R-b1) 只有在 W-LIVE-4 以真實 API 執行時才有意義，而 W-LIVE-4 需要用盡的子額度以外的支出（RB-4；D-19 §9 第 2 項）與 `data/private/profile/` 的明確路徑授權（RB-7；D-57、D-63 都只涵蓋各自的 work item）。所以 (R-b1) 整體的啟動需要 acceptor，本 DA 不自行放行；在 Q-RB-1 回答之前不 derive SPEC-KB v1.1、不修改程式。
2. **(R-c) 是 acceptor 的決定。** 以 AB-9 未完成交付，是以未完成的 Must 作 Final Handover（OC-1 §3.2 末項、§4.2；RB-2；`derivation-oc1-remaining.md` §4 R-5：不放掉、不揭露成完成，是否交付或延後屬 acceptor）。DA 只如實判定 AB-9。
3. **(R-d) 與 (R-f)** 不在 DA 的 authority 內（contract change、D-38 的變更）。
4. **能確立的範圍**：設計部分（第 3 節的裁決、第 4 節的形式）在 boundary 內，由本 DA 裁決；需要 acceptor 的部分以 Q-RB-1 fail closed 標出。

## 6. 給 acceptor 的問題

D-19 的適用依 `decision-20261127-acceptor-authorizations.md` §9 第 1～3 項。

**Q-RB-1（AB-9 的處理；D-19 不適用：(A) 是用盡的子額度以外的新支出（§9 第 2 項「超出各子額度的支出」）與 RB-7 的明確路徑；(B)、(C) 中的 (B) 是以未完成的 Must 作 Final Handover（RB-2、OC-1 §3.2）。依 Bindings 第 2.6 節與 §9 第 2 項，須 acceptor 親自回答）**

> W-LIVE-3 的三個合成情境與一次 Streamlit 規劃都以真實 API 執行，檢索結果正是要說明的規則的條目，但 Planner 仍沒有引用任何摘要；加上 W-LIVE-2，八次都沒有附出處的說明，AB-9 仍未完成。本 DA 判斷原因在 EXPLAIN 的提示只規定「用了才引用」、沒有要求使用相關的摘要。要怎麼處理？
> - (A) **修改提示並重跑，附回復保護**：DA derive SPEC-KB v1.1，只在 `planner/llm/explain_kb.py` 加一條「說明 UNKNOWN 規則時，與該規則相關的摘要要使用並引用」的規則（保留「沒有使用就不放」與不合格引用的 fail closed；不改知識庫、不改 E2 的凍結檔），單一 Ticket、agy audit（兼 SIA）、phase acceptance；之後授權 **W-LIVE-4**：在新的程式上以真實 API 執行 (a) 最多 3 個合成情境、(b) 最多 2 次 Streamlit 規劃，同時重新取得 AB-9、AB-1、AB-5 的實際執行證據；**新的子額度 US$2.00**（在 D-1 的 US$30 之內，整體計入最多 US$7.780174；程式上限依 D-2 為子額度的 80%，計入方法同 `derivation-w-live-2.md` §8）；產品依 D-43 讀金鑰；產品再次讀取 `data/private/profile/`，路徑與處理同 D-57（Agent 不列出、不開啟；PlanResult、畫面與輸出留在 repo 外；git 只收計數、狀態、出處的 `doc_id` 與公開網址、金額與雜湊；不寫入由配速導出的值）；氣象署請求由 W-LIVE-4 的 derivation 提出（D-19 適用）。**12/12 結束前**若沒有附出處的說明，或 AB-1、AB-5 的重新取得、pytest 或 audit 任一未成立，以新的 revert commit 把程式回復到目前的基線，並以 (B) 的方式交付（本選項同時授權這個條件式的 (B)）；G-RB 之後的 audit 若推翻結果，同樣回復 (Recommended)
> - (B) **現在就以 AB-9 未完成交付並揭露**：不改程式、不再花錢；W-LIVE-3 audit closure 之後 TI-J-DOC 把八次都沒有引用、情境的設計目的與 AB-9 未完成寫進 `DESIGN.md` §11、§12 與 README；OC-1 以未完成交付
> - (C) 不改程式，再以真實 API 重跑一次（新的子額度與 RB-7 同 (A) 的範圍，金額由 DA 另提）

**理由**：AB-9 是 Must，也是老師要求的 ⑥ Domain Knowledge Integration 與「提出可追溯的建議」的直接證據。W-LIVE-3 已把檢索的問題排除，剩下的原因指向一段由本專案自己寫的提示，修改只涉及一個未凍結的檔；支出很小（W-LIVE-3 的 (a) 三次合計估計 US$0.045592，(b) 以上限計入）；時程在 12/12 之前有約 4 天的程式緩衝；最重要的是**回復保護使最壞情況等於 (B)**：沒有引用或任何重新取得失敗時，程式回到 B3，B3 上既有的 AB-1、AB-5、AB-12 證據不受影響。成本是 12/13 之前多一張 Ticket、一次 SIA、一次 W-LIVE 與一次 audit 的工作量，以及 G-RB 之後 audit 推翻時要回復並修文件的殘餘風險。(C) 不改變原因，新的資訊最少。(B) 最省工作，但確定以未完成的 Must 交付。

**D-19 的適用**：不適用（如題首所述）。主 session 不得代答；acceptor 回答之前，本 DA 不 derive SPEC-KB v1.1，也不修改任何程式。

**本 record 沒有可依 D-19 代答的問題。** 之後才提出（不是現在）：W-LIVE-4 的氣象署請求（D-55／D-59 的形式，D-19 適用），由 W-LIVE-4 的 derivation 提出。

## 7. 對 AB-9、TI-J-DOC 與 Final Handover 的影響

| 對象 | 現在 | Q-RB-1 (A) | Q-RB-1 (B) |
| --- | --- | --- | --- |
| **AB-9** | **未完成（FAIL）**；不是 BLOCKED（授權都已到位）；W-LIVE-3 的結果待 audit closure 確認 | W-LIVE-4 在 B4 上滿足最低條件、audit closure、G-RB 採用 B4 時，由 DA 在再判定（`derivation-w-live-3.md` §14.2）判為 PASS；否則回復 B3、記為未完成 | 再判定時記為未完成（FAIL），如實揭露；不寫成完成 |
| **AB-1、AB-5** | 以 W-LIVE-2 在 B3 上的證據為準（C-J1 已由 D-62 成立） | 採用 B4 時改以 W-LIVE-4 在 B4 上的證據為準（HR-12 改由 W-LIVE-4 承載）；回復時不變 | 不變 |
| **AB-12** | 以 `4cacc83` 的文件與 B3 上的 11 個指令為準；W-LIVE-3 之後須再判定 | 採用 B4 時 11 個指令在 B4 重跑；文件以 TI-J-DOC 為準 | TI-J-DOC 之後再判定 |
| **AB-13** | 依既有判定 | 另加 SPEC-KB v1.1 的 SIA closure 與 PA；合併時的 commit 上 pytest 與私有檔計數 | 不變 |
| **TI-J-DOC** | 等 W-LIVE-3 audit closure（`derivation-w-live-3.md` §14.1） | **延到 G-RB 之後 derive（不晚於 12/13）**，一張 Ticket 涵蓋 W-LIVE-3、DD-KB-7 v1.1（採用時）與 W-LIVE-4 的結果，或回復時的 (B) 揭露；回復時是否提到 W-LIVE-4 的嘗試由該 derivation 決定（Results 只寫真實執行所得，且不得把非交付程式的結果寫成交付程式的結果） | W-LIVE-3 audit closure 之後即 derive：`DESIGN.md` §11（W-LIVE-3 的真實執行、情境的設計目的、沒有引用、支出的計入方法、資料快照）、§12（AB-9 未完成與八次都沒有引用的揭露）、README |
| **Final Handover** | OC-1 未完成；push、PR #71、Issues 的關閉與繳交屬 acceptor（RB-1、RB-2） | G-RB 採用且其他 AB 都 PASS 時 OC-1 可能完成；回復時同 (B) | 以 AB-9 未完成交付（acceptor 的決定）；D-38 的 12/16 不變 |

## 8. 與 W-LIVE-3 audit 的關係（條件）

- 本 record 的事實前提 P-1～P-3 在 `audit/20261205-live3-c1-r1.md`（及需要時的 R2）closure 時確認。
- closure 與 P-1～P-3 一致（含有 finding 但不涉及「沒有引用」「檢索結果」「程式等於 B3」）：本 record 照舊有效。
- closure 與它們矛盾（例如發現實際有合格的引用、程式不等於 B3、執行不符合契約而使結果不能採用）：本 record 第 2～7 節中受影響的部分不生效，Orchestrator 送回 DA；若發現合格的引用，TI-J-RB 不再需要。
- (A) 之下，SPEC-KB v1.1 的 derivation 與 TI-RB-KB7 可以在 closure 之前進行（不花錢、可回復）；**W-LIVE-4 的付費步驟、AB-9 的再判定都在 closure 之後**。(B) 之下，AB-9 的再判定與 TI-J-DOC 都在 closure 之後。

## 9. 是否改變 accepted 語義；escalation

- **不改變 accepted 語義。** 第 3 節的裁決與第 4 節的設計都在 AB-9 的文字之內；(R-b1) 修改的是 DA 文字的 DD-KB-7（SPEC-KB 的新版本），不改 OC-1。(R-d) 會改變 accepted 語義，所以不由本 DA 提出。(R-c) 不改變語義，只是以未完成的 Must 交付，屬 acceptor。
- **E-DA/D1：不成立。** D1 的條件是「兩個以上合理設計的後果實質不同，且以現有證據無法裁決」。本 record 中屬於設計的問題——(R-b) 應取哪一種形式、(R-e) 與 (R-d) 是否列為建議——都能由 W-LIVE-3 的紀錄（檢索已對上、仍未使用）、程式（`explain_kb.py`、`prompts.py`、D-39 的凍結清單、DD-KB-6 (3)／(4)）與 OC-1 的文字裁決（第 3 節）。剩下的兩件事都不是能力能解決的：(i) (R-b1) 與 (R-c) 之間的選擇是 authority 的問題（RB-4、RB-7、RB-2、Must），依治理 §2.5 照常 route 至 acceptor；(ii) 新規則是否使真實模型引用，是只能以付費的真實執行回答的經驗問題，換成更高的推理能力也不能從現有證據得出，所以以 G-RB 與回復保護處理，而不是以 escalation 處理。
- **E-DA/D2：不成立。** 本 DA 先前對 TI-J-RB 沒有作過決定（`derivation-w-live-3.md` §14.3、`decision-20261205-oc1-judgement.md` §4.2 都明寫不裁決）。`derivation-w-live-3.md` §4 對 W-LIVE-2 原因的推論被 W-LIVE-3 的結果部分地削弱（第 2 節第 1 項），但那是新的執行證據，不是 FA ruling 或經 route 的 Reviewer finding。W-LIVE-3 的 audit 若之後以 finding 爭議本 record 的前提，屆時重新判斷 D2。

## 10. 受影響的 work items 與 evidence

- **TI-J-RB**：本 record；Q-RB-1 回答後結束（(A) 轉為下列新的 work items，(B) 轉為 TI-J-DOC 的揭露）。
- **W-LIVE-3**：不修改；其 audit closure 是本 record 的條件（第 8 節）。evidence 照舊留在 repo 外。
- **SPEC-KB**：(A) 時新增 v1.1 的 derivation、TI-RB-KB7、SIA、phase acceptance；v1 的 phase acceptance（`decision-20261204-spec-kb-phase-acceptance.md`）不撤銷，B3 上仍有效。
- **W-LIVE-4**：(A) 時新增（DA derive，比照 W-LIVE-3）。
- **TI-J-DOC**：時點與內容依第 7 節。
- **W-OC1-JUDGE**：AB-9、AB-12（以及 (A) 採用 B4 時 AB-1、AB-5、AB-13）的再判定。
- **HR-12、TI-LIVE2-SUPERSEDED**：(A) 採用 B4 時觸發，由 W-LIVE-4 承接；回復時不觸發。
- **Run record**：本 record 的派工與結果；Q-RB-1 的回答（acceptor 親自）；(A) 時的子額度與累計、G-RB 的結果、需要時的 revert commit。
- **acceptor 決定紀錄**：Q-RB-1 的回答由主 session 依 acceptor 的原文轉錄為下一個編號（預期 D-65），標為 acceptor 親自回答。

## 11. Tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| Q-RB-1 | 第 6 節；acceptor 親自回答（D-19 不適用） | acceptor；主 session 轉錄 | 越早越好；(A) 的時程以 12/6 回答為前提 |
| TI-L3-AUDIT | W-LIVE-3 audit closure（本 record 的條件） | Orchestrator；`gov-primary-reviewer` | 進行中 |
| SPEC-KB v1.1／TI-RB-KB7 | 第 4.1、4.2 節（Q-RB-1 (A) 時） | DA；`gov-executor`；agy | 12/6～12/8 |
| W-LIVE-4 | 第 4.2 節（Q-RB-1 (A) 時；付費步驟在 W-LIVE-3 closure 與 SPEC-KB v1.1 PA 之後） | DA；`gov-executor`；Orchestrator；Claude path audit | 12/8～12/10 |
| G-RB | 第 4.3 節：採用 B4 或以 revert commit 回復 B3 | DA（判定）；Orchestrator（執行） | ≤ 12/12 |
| TI-J-DOC | 第 7 節 | DA；Orchestrator | (A)：G-RB 後 ≤ 12/13；(B)：W-LIVE-3 closure 後 |
| AB-9／AB-12 再判定 | `derivation-w-live-3.md` §14.2 | DA | 12/14 前 |
| TI-AGY-VERSION | TI-RB-KB7 派 agy 前比對版本 | Orchestrator | 派工前 |
| Release gate；RB-1／RB-2 | 合併時的 commit 上 pytest 與私有檔計數；push、PR #71、Issues、Final Handover | Orchestrator（紀錄）；acceptor | 12/15～12/16 |

## 12. 執行紀錄

- **Bash 無法執行**（嘗試一次，harness 回報 set-up 超過 Windows 的長度限制）。本 DA 只用 Read、Grep、Glob、Write；沒有執行 git、pytest、雜湊或任何程式。HEAD、`git diff`、pytest、私有檔計數、支出與 W-LIVE-3 的結果都是派工者或 Executor 的主張，沒有獨立重算。
- **讀過**：Bindings（第 1～3.6 節）；`derivation-w-live-3.md` 全文；`decision-20261205-oc1-judgement.md` 全文；`decision-20261127-acceptor-authorizations.md`（第 24 行、第 9～10 節開頭、D-1、D-2、D-19、D-38、D-39、D-45、D-53、D-61～D-64）；worklog `20261205-live3.md` 全文；run record 事件 443～445；`outcome-contract.md`（AB-9、§3.2、§4.2、§5）；`decision-20261204-spec-kb-phase-acceptance.md`（第 100～137 行）；`derivation-spec-kb.md`（DD-KB-5、DD-KB-7、CL-KB-4、W-KB-CONTENT 等，以 Grep）；`derivation-oc1-remaining.md`（R-4、R-5，以 Grep）；`decision-20261205-r1-disposition.md`（HR-12，以 Grep）；`DESIGN.md`（§9.3 相關，以 Grep）；`src/moto_copilot/planner/llm/explain_kb.py` 全文；`planner/llm/prompts.py`（第 125～144、195～274 行）；`planner/llm/steps.py`（第 336～365 行；`cited_doc_ids` 以 Grep）；`kb/content/kb-v1.json` 全文；`validator/rule5.py`（單位，以 Grep）；`tests/`（`EXPLAIN_KB_SYSTEM`、`_KB_RULES` 的出現次數，以 Grep）；`docs/governance/records/audit/` 的檔名（W-LIVE-3 的 audit record 尚不存在）。每一次搜尋都指定 `DESIGN.md`、`docs/`、`src/` 或 `tests/` 下的路徑。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有從 repo root 搜尋；沒有讀 repo 外的任何路徑（含 `../live2-data/`）；沒有執行 `experiments/` 下的腳本、Streamlit、網路、API 或 LLM 請求；沒有支出；沒有修改本檔以外的任何檔；沒有 stage 或 commit；沒有派工任何 subagent。本檔不含由配速導出的數值、時刻、座標、行程代號或 OS 使用者路徑。

Decision: TI-J-RB — AB-9 維持未完成（FAIL，不是 BLOCKED）；DA 裁決若走 (R-b) 其形式為 (R-b1)：只改 `explain_kb.py` 的 DD-KB-7 規則（新增「說明 UNKNOWN 規則時使用並引用相關摘要」，保留「沒有使用就不放」與 fail closed，不改 KB-v1 與 D-39 凍結檔），經 SPEC-KB v1.1 單一 Ticket（agy R1 兼 SIA）與 PA 後以 W-LIVE-4 在 B4 上重新取得 AB-9、AB-1、AB-5 的實際執行證據，12/12 的 G-RB 未達成即以 revert commit 回復 B3 改走 (R-c)；(R-b2)、(R-e) 不建議，(R-d)（contract change）與 (R-f)（D-38）不由 DA 提出；(R-b1) 與 (R-c) 的選擇交 acceptor 親自回答 Q-RB-1（建議 (A)＝(R-b1)，新子額度 US$2.00＋RB-7，D-19 不適用）；條件：事實前提待 W-LIVE-3 audit closure 確認，(A) 的付費步驟在 closure 之後；不是 E-DA/D1 或 D2；在 OC-1 boundary 內；不改變 accepted 語義。
