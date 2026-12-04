# Decision record — R-1（W-PLN-ACQ／SPEC-ACQ）的處置

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261205-r1-disposition`（v1，2026-12-05） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（branch `oc1-run7-e2`，HEAD `502a49c`，2026-12-05 00:3x +08:00） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；§2.1 第 1 項（Must 模組）、§3.2、§4.2 |
| 依據 | `derivation-oc1-remaining.md` §2.1 F5、§3.1 第 6 項、§3.2、§4 R-1、R-5；`decision-20261127-acceptor-authorizations.md` D-1、D-19（§9 第 2、3 項）、D-37、D-38、D-39、D-43、D-44、D-45、D-55、D-59；`derivation-spec-pln.md` §3.2 第 1 點、AR-1、UN-7、A-6；`decision-20261121-issue34-r1-qda.md` C-4（TI-PLN-BR5-1）；`decision-20261128-doc-lic2-qda.md` 第 3、4 項（TI-CWA-LIMIT）；`derivation-spec-conf.md` §2、§4 第 2、5、9 項、DD-CONF-4、DD-CONF-10、DD-CONF-11；`decision-20261204-spec-conf-phase-acceptance.md` 第 3、4、6 節；`derivation-w-live-2.md` TI-LIVE2-SUPERSEDED；`derivation-spec-doc-v3.md` DD-DOC3-1、DD-DOC3-3、HR-12、RS-DOC3-3、第 12 節；run record 事件 305、307、430；`DESIGN.md` §2.4、§8（Algorithm 1 與對照表）、§9.1、§9.3、§9.7；`src/moto_copilot/planner/llm/transport.py`（LM-1）、`planner/llm/prompts.py`（UNDERSTAND 的輸出）、`planner/llm/explain_kb.py`、`product/components.py` |
| 程式基線 | HEAD `502a49c`；SPEC-CONF 範圍內的程式等於 `38dcd82`（run record 事件 429、430）。W-LIVE-2 Phase B 已在 2026-12-05 執行（`cb5bda7`），independent audit 進行中（本 record 沒有讀該 audit record） |
| **結論** | **現在不 derive SPEC-ACQ**（規劃上的決定：`derivation-oc1-remaining.md` §3.1 第 6 項的「空檔」條件不成立，理由見第 2 節）。**本 record 本身不放掉 R-1**：R-1 維持「未實作」，依 D-44 在 2026-12-11 結束時（2026-12-12 00:00 +08:00）若仍未完成即可放掉並揭露，這一步不需要新的 acceptor 答案。**現在就放掉**（使 B3 的 (d) 提前成立）是放掉 Must 的一部分、早於 D-44 的條件，須 acceptor 的新答案：**Q-R1-1，建議 (A) 現在放掉並揭露；D-19 不適用**。揭露文字與位置在第 5 節，交 DOC-12、DOC-13。不新增 Must、不恢復 Scope Reduction；本 record 不改變 accepted 語義。沒有 escalation |

## 1. 問題

`derivation-oc1-remaining.md` §3.1 第 6 項：F5（W-PLN-ACQ）「只在 F1～F3 都已結案而 12/11 之前還有空檔時才 derive」。F1 SPEC-KB、F2 SPEC-ING、F3 SPEC-CONF 都已 phase-accept（SPEC-CONF：事件 425）。D-44：「若 12/11 結束時還沒做完，R-1……可以依序放掉並揭露……在期限內仍照原計畫做」。派工要求裁決：現在是否 derive SPEC-ACQ；若不 derive，放掉是否現在就可以、揭露交到哪裡。

R-1 的三個部分：(a) Algorithm 1 第 08 行 PLANNER_ACQUIRE（LLM 規劃工具呼叫）；(b) 產品中預報與暮光終的即時取得（先取得 TI-CWA-LIMIT）；(c) 第一次規劃的加油（TI-PLN-BR5-1）。

## 2. 判斷

### 2.1 R-1 在契約上的位置

1. 沒有任何 AB 以 R-1 為完成條件（`derivation-oc1-remaining.md` §4 R-1；AB-1 列出的是資料步驟，不要求由 LLM 選擇工具）。它是 `DESIGN.md` §9.1「Planner（LLM 與工具呼叫迴圈）」這一 Must 模組的一部分，永久不做是放掉 Must 的一部分（OC-1 §4.2）。acceptor 已在 D-44 給出放掉的條件（12/11 結束時未完成）。
2. 原計畫對 F5 的安排本來就是條件式的：「只在……還有空檔時才 derive」，§3.2 的規模合計寫「F5 另 2～3 張，預期不做」。acceptor 接受 D-44 時，「原計畫」就是這個條件式的安排。所以「照原計畫做」等於「由 DA 判斷空檔是否存在，存在才 derive」，不是「無條件 derive」。
3. 原計畫的時程把 W-LIVE-2 排在 12/12、所有功能之後（§3.2），F5 若做，也在 W-LIVE-2 之前完成。實際的順序已經改變：W-LIVE-2 Phase B 已在 12/5 對 `38dcd82` 範圍的程式執行完畢。因此現在做 F5，除了 F5 本身，還要加上 W-LIVE-2 的重跑（第 2.3 節）。「空檔」必須同時容納這兩件事，才符合原計畫的前提。

### 2.2 凍結檔與各部分的可行性（D-39）

| 部分 | 不修改凍結檔時是否可行 | 依據 |
| --- | --- | --- |
| (a) 第 08 行 | **原生的工具呼叫不可行**：`planner/llm/transport.py`（凍結）的 LM-1 固定只送 `model`、`max_tokens`、`system`、單一則 user 訊息與 `output_config`，「no `tools`, no `tool_choice`」，回傳只有最後的文字。**文字協定的版本可行**：新增一個提示模組（前例：KB-2 的 `planner/llm/explain_kb.py`，不修改 `prompts.py`）、在 `steps.py` 新增一個 LLM 步驟，讓 Planner 以 JSON 輸出「要呼叫哪些工具、哪些參數」，由主程式核對後執行（Algorithm 1 第 08 行的註解是「LLM plans the tool calls; results are batched and cached」，不要求 API 層的原生工具呼叫）。但這需要修改 `planner/types.py`、`run.py`（DD-CONF-10 的綁定點）與 `product/`，而且有一個尚未裁決的設計問題：規則 1～4 每一條都需要它的工具，Planner 漏選工具時只會使規則成為 UNKNOWN；若主程式一律補齊，Planner 的選擇就沒有作用，只是形式。兩種設計的後果不同，本 record 不 derive，所以不裁決它（第 7 節） | `transport.py` 第 34～38、137～145 行；`explain_kb.py` 第 1～7 行 |
| (b) 即時取得 | **不在目前的授權內**。D-43 寫定「氣象署授權碼產品不讀」，產品在規劃時呼叫氣象署需要改變這個 RB-3 的答案（憑證，D-19 不適用）；TI-CWA-LIMIT（每個授權碼的請求上限）的文件沒有取得，`decision-20261128-doc-lic2-qda.md` 第 3 項要求 W-PLN-ACQ 的 derivation 先取得並記錄它，這需要新的網路請求授權；產品對 `opendata.cwa.gov.tw` 的請求本身也需要網路範圍的授權（D-3、D-55、D-59 只涵蓋各自的 work item）。另外，已知預報請求的 `locationName` 沒有作用、回應涵蓋全部縣市（D-18 的告知），每次規劃都取得會是大量資料 | D-43；D-55；D-59；`decision-20261128-doc-lic2-qda.md` 第 3、4 項 |
| (c) 第一次規劃的加油 | **作為 Planner 的策略不可行**：UNDERSTAND 的輸出（`prompts.py`，凍結）只有 `refuel_requests`（騎士指定加油的原文，UN-7 fail closed），沒有「加油策略」的欄位；要由 LLM 決定第一次規劃的加油，就要改凍結的輸出格式或再加一個 LLM 步驟。以確定性的程式排入、卻標成 `origin = planner`，會把主程式的決定寫成 Planner 的決定，不採用。TI-PLN-BR5-1 要擴充 BreakArrangement 的 `origin` 列舉，會改 `plan/schema.py`（SPEC-CON），E2 的重現另需核對 | `prompts.py` 第 165、229 行；`derivation-spec-pln.md` AR-1、UN-7、A-6；`decision-20261121-issue34-r1-qda.md` C-4 |

結論：三個部分中，(b) 需要 acceptor 的新授權（憑證、網路），(c) 在 D-39 之下做不到原設計的語義；只有 (a) 的文字協定版本在目前的授權內可行。

### 2.3 對 W-LIVE-2 證據的影響

1. (a) 的文字協定版本會修改 `src/moto_copilot/planner`、`product`。`derivation-spec-doc-v3.md` HR-12 把「已在 W-LIVE-2 實際執行」的條件寫成 `git diff --quiet C..B3 -- app/ src/moto_copilot/product src/moto_copilot/planner …` 成立（TI-LIVE2-SUPERSEDED）。修改之後這個條件不成立：README 與 `DESIGN.md` §10 不能把正式入口的啟動列為已實際執行，AB-1、AB-5、AB-9 的實際執行證據也不是在交付的程式上取得。要恢復，就要重跑 W-LIVE-2。
2. 重跑需要：新的一天 F'' 的氣象署請求（D-59 只涵蓋 F'＝2026-12-05，新的請求要再以 D-19 的形式處理）；支出（W-LIVE-2 子額度 US$3.00 已計入 US$2.444166，剩 US$0.555834；(b) 依 §8 以上限全額計入，重跑的 (b) 上限是 min(US$2.40, 剩餘) ＝ US$0.555834，用完子額度；第 08 行的新步驟使每次規劃多出 LLM 呼叫；超出時要新的子額度，RB-4，D-19 不適用）；重跑的 independent audit（H-1～H-3）。這些都要在 12/12 功能截止之前完成。
3. Phase B 的 Executor 回報四次規劃的 `explanation.citations` 都是空的（事件 430 的 concern），由進行中的 audit 與 W-OC1-JUDGE 判斷。若需要修正，那是 AB-9 的條件（`derivation-oc1-remaining.md` R-5：AB 的直接條件不放掉），優先於沒有 AB 的 R-1。本 record 不預判 audit 的結果，只指出剩下的時間與子額度要先保留給這類可能的修正。

### 2.4 時程

- 只做 (a) 的 SPEC-ACQ（預估 2 張 Ticket＋SIA＋phase acceptance）在日曆上排得進 12/5～12/9（SPEC-KB 由 derive 到 phase acceptance 用了約兩天）。但加上 W-LIVE-2 的重跑與 audit（第 2.3 節）、DOC-11（12/6～12/11）與 W-LIVE-2 audit 可能帶出的修正，並行度 2 之下全部排在 12/12 之前很緊，而且任何 correction cycle 都會直接推遲 B3。
- 原計畫 12/13～12/16 沒有緩衝（`derivation-oc1-remaining.md` §3.2 的 12/16 列；`derivation-spec-doc-v3.md` 第 12 節）。D-38：12/16 是硬期限。

### 2.5 支出（RB-4）

- 整體累計（估計與以上限計入的值，不是帳單）：W-PLN-LIVE-1 US$0.205356、E2 Pilot US$0.46264、正式 E2 US$2.112178（run record 事件 305、307 與 CP-13：累計 US$2.780174），加上 W-LIVE-2 計入 US$2.444166（事件 430）＝ **US$5.224340**。D-1 的 US$24 提醒與 US$30 停止都沒有到達。本 record 以 Grep 在 run record 中只找到這些支出列；實際帳單 NOT VERIFIED（只有 acceptor 能在 Console 確認）。
- 不 derive 時沒有新的支出。若 acceptor 選 Q-R1-1 (C)，重跑 W-LIVE-2 與第 08 行的新呼叫的子額度要另外向 acceptor 提出（RB-4，D-19 不適用）。

## 3. 裁決

1. **現在不 derive SPEC-ACQ。** 依第 2.1 節第 2、3 項，原計畫的「空檔」指的是不被 AB 的工作佔用、也不使 AB 的證據失效的時間。現在做 F5 會使已取得的 AB-1、AB-5、AB-9 實際執行證據不在交付的程式上（第 2.3 節），三個部分中只有 (a) 在目前的授權與 D-39 之內可行（第 2.2 節），剩下的時間要優先保留給 AB 的條件（第 2.3 節第 3 項、R-5）。這是 DA 在已接受的契約內的規劃決定（治理 §2.1），不改變 D-44。
2. **R-1 的狀態**：未實作。本 record 不放掉它。
3. **放掉的時點**：
   - 沒有新的 acceptor 答案時：依 D-44，2026-12-11 結束時 R-1 仍未完成，即可放掉並揭露；由 Orchestrator 在 2026-12-12 00:00（+08:00）之後於 run record 記錄「R-1 依 D-44 放掉」，這一筆就是 DD-DOC3-1 (d) 的「放掉並揭露」的紀錄。這一步不需要新的 authority，因為條件已由 D-44 寫定。
   - 現在就放掉：早於 D-44 的條件，是放掉 Must 的一部分（OC-1 §4.2），**required authority = acceptor**（Q-R1-1）。
4. **不採用的做法**：以確定性的程式代替第 08 行或第一次規劃的加油並稱為 Planner 的工具呼叫；把 E2 的 A2（以 E2 的工具 transport 呼叫工具，`experiments/e2/`）當作產品第 08 行已實作的證據。

## 4. 給 acceptor 的問題

**Q-R1-1（R-1 是否現在就放掉；D-19 不適用：放掉 Must 的一部分，OC-1 §4.2，`decision-20261127-acceptor-authorizations.md` §9 第 2 項與 D-44 的前例）**

> 規劃工具呼叫（Algorithm 1 第 08 行）、產品中預報與暮光終的即時取得、第一次規劃的加油（R-1）沒有任何驗收項目以它為條件。D-44 允許 12/11 結束時還沒做完就放掉並揭露。DA 判斷現在不值得做：它會使 12/5 W-LIVE-2 取得的 AB-1、AB-5、AB-9 實際執行證據不在交付的程式上，要重跑 W-LIVE-2（新的氣象署請求與支出）；即時取得還需要讓產品讀氣象署授權碼（改變 D-43）；第一次規劃的加油在不改 E2 凍結提示的前提下做不到原設計。要怎麼處理？
> - (A) 現在就放掉 R-1 並揭露（揭露的內容與 D-44 相同，`DESIGN.md` §9.7、§12 與 README 寫明「沒有實作、依決定放掉」，不寫成完成）；文件的基線 B3 可以在其他三個條件成立時就確定，不必等到 12/12 (Recommended)
> - (B) 不提前放掉：DA 不 derive；若 12/11 結束時仍未完成，依 D-44 放掉並揭露；B3 最早 12/12
> - (C) 要做：DA 只就第 08 行 derive SPEC-ACQ（即時取得與第一次規劃的加油仍依 D-44 在 12/11 結束時放掉），並接受 W-LIVE-2 必須重跑；重跑的支出與氣象署請求之後另外詢問

**D-19 不適用**，主 session 必須向 acceptor 提問，不得代答。沒有答案時，(B) 的效果由 D-44 本身產生，不需要任何新的 authority；Orchestrator 不得把「沒有回答」當作 (A)。

## 5. 揭露的文字與位置（交 DOC-12、DOC-13）

本節是 DA 的固定文字（治理 §5.3 第 2 類），DOC-12、DOC-13 依 B3 的紀錄使用。`{依據}` 依實際發生的情形二擇一：

- Q-R1-1 選 (A)：「依專題負責人 {日期} 的決定（{D 編號}）提前放掉」
- D-44 在 12/11 結束時適用：「依專題負責人的決定 D-44，於 2026-12-11 結束時未完成而放掉」

B3 時 R-1 若既沒有 (A) 的答案、也還沒到 12/11 結束（DD-DOC3-1 的「最遲 12/13 開始」不會遇到這種情形，只在 B3 提前時可能），DOC-12、DOC-13 寫「沒有實作（W-PLN-ACQ）」，不寫「放掉」，並停止該項、route 至 DA。

### 5.1 固定文字

| ID | 文字 |
| --- | --- |
| TX-R1-1（狀態） | 「Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，{依據}；這不是完成。」 |
| TX-R1-2（實際的做法） | 「第 08 行需要的暮光終、加油站、路況與規則 3 的輸入，由主程式在路線解析之後以固定的順序建立（`planner/run.py` 的 `route_tools`；正式入口是 `product/route_tools.py` 的 `ProductRouteTools`），語言模型不選擇也不呼叫工具。正式入口的預報與暮光終讀取設定檔指定的快照檔；預報快照要在規劃之前另外取得，取得時間見來源證據的 EV-FORECAST；產品本身不呼叫氣象署。第一次規劃不安排加油：油量不足時規則 2 判定 FAIL，重新規劃（第 18 行）可以在有資料的加油站檢查點加入加油停留；行程描述中指定加油時不產生計畫（UN-7）。」 |
| TX-R1-3（限制） | 「Planner 不規劃工具呼叫：Algorithm 1 第 08 行的設計（語言模型規劃工具呼叫，結果批次取得並快取）沒有實作，資料由主程式依固定順序取得。正式入口使用規劃之前取得的預報快照，不是規劃時的即時資料；快照取得之後發布的預報不會反映在計畫中。氣象署每個授權碼的請求上限 NOT VERIFIED（TI-CWA-LIMIT）；產品不呼叫氣象署。」 |
| TX-R1-4（範圍的狀態） | 「（現況：第 08 行由 Planner 規劃的工具呼叫沒有實作，{依據}；見 §9.7）」 |
| TX-R1-5（README） | 「Planner（語言模型）負責理解行程描述與追問、重新規劃，以及附出處的說明；預報、暮光終、加油站與路況由主程式取得。設計中由 Planner 規劃工具呼叫的部分（Algorithm 1 第 08 行）沒有實作（{依據}）。正式入口使用事先取得的預報快照，不在規劃時即時取得。」 |

用語：不寫成已驗證；不把 Snapshot Mode 或預報快照的結果寫成即時或真實的執行；≥70% 的規則不稱為官方警特報；E2 的 A2 不作為產品第 08 行的證據。

### 5.2 位置

| Ticket | 位置（依 `derivation-spec-doc-v3.md` 第 5、6 節的區段分配） | 使用的文字 |
| --- | --- | --- |
| DOC-13 | §2.4 L2 列的括號狀態（「單一 Planner 的多步工具呼叫」） | TX-R1-4 |
| DOC-13 | §3 Flowchart 說明中 L08 的現況句（Mermaid 區塊不改） | TX-R1-1 的要點＋指向 §9.7 |
| DOC-13 | §3／§4 元件表 Planner 列中「工具呼叫」的狀態陳述（設計句保留） | 指向 §9.7 的一句 |
| DOC-13 | §8：Algorithm 1 區塊與其後的設計說明（「LLM 出現在第 01、08、18、23 行」「規劃並執行多步的工具呼叫」）**不改**，在其後加一句現況，指向對照表；對照表第 08 列（狀態與說明欄改為 TX-R1-1、TX-R1-2，函式依 B3 核對）；第 01 列「加油策略」的說明（第一次規劃的加油依 TX-R1-1） | TX-R1-1、TX-R1-2 |
| DOC-13 | §9.1 Planner 列與 `sources` 列的狀態句（「範圍」欄不改） | TX-R1-1 |
| DOC-13 | §9.7 第一張表「`planner`：Algorithm 1 第 08 行的工具呼叫迴圈」與 `sources` 的預報、暮光終列；第二張表 W-PLN-ACQ 列（改為「放掉」，「由誰解決」寫 —）與 TI-CWA-LIMIT 列（維持 NOT VERIFIED，「由誰解決」改為「R-1 放掉後沒有使用者；產品不呼叫氣象署」） | TX-R1-1、TX-R1-3 |
| DOC-13 | §12 新增一列 | TX-R1-3 |
| DOC-13 | §13 Change Log 的列中提到 R-1 的處置與依據 | {依據} |
| DOC-12 | README 的現況與功能說明各一處；How to Run 中預報快照要事先取得的說明（HR-12 的範圍內） | TX-R1-5 |
| DOC-11 | Conclusion 的 Future Work 可以列「由 Planner 規劃工具呼叫、產品中的即時取得」為之後可以做（CC-DOC3-2 已允許）；不寫狀態（DD-DOC3-3） | — |

### 5.3 承接的 tracked items

| ID | 處置 |
| --- | --- |
| TI-CWA-LIMIT | 維持 NOT VERIFIED 並揭露（TX-R1-3）；R-1 放掉後沒有需要它的 work item，不再取得 |
| TI-PLN-BR5-1 | 不擴充 BreakArrangement 的 `origin` 列舉；第一次規劃的加油沒有實作（TX-R1-2）。關閉條件：R-1 放掉的紀錄 |
| TI-57-3 | 產品作為呼叫者讀取情境檔的位元組再交給 `parse_scenario`（`product/components.py` 第 297 行，DD-CONF-4）；DOC-13 依 B3 核對後照實寫，不在本 record 判定 TI-PLN-TL3-1 |
| Q-PLN-FUEL-1／UN-7 | 維持現狀與揭露（`derivation-oc1-remaining.md` §2.3） |

## 6. 對 W-LIVE-2、B3 與 SPEC-DOC v3 的影響

- **W-LIVE-2**：不 derive 時沒有影響；`38dcd82` 範圍的程式維持不變，HR-12 的條件可以成立（仍要 Orchestrator 在 B3 時以 HR-12 的 `git diff` 核對）。Q-R1-1 (C) 會觸發 TI-LIVE2-SUPERSEDED 與重跑。
- **B3（DD-DOC3-1）**：(d) 在 R-1 的放掉紀錄 commit 時成立——(A) 的答案記錄之後，或 2026-12-12 00:00 之後依 D-44 的紀錄。(A) 可以讓 B3 在 (a)～(c) 成立時就確定，使 DOC-12、DOC-13 可以早於 12/13 開始；前提是 B3 之後不再有程式修改（例如 W-LIVE-2 audit 帶出的修正必須在 B3 之前完成，否則 B3 要重新確定）。
- **SPEC-DOC v3**：揭露依第 5 節；RS-DOC3-3 的「R-1 若放掉」改為依本 record 與當時的紀錄寫。DOC-10、DOC-11 不受影響。

## 7. 是否改變 accepted 語義；boundary；escalation

- **不改變 accepted 語義。** 不 derive 是 DA 在 `derivation-oc1-remaining.md` 條件式計畫內的規劃決定；R-1 的放掉仍依 D-44 的條件，或依 acceptor 對 Q-R1-1 的新答案（那一個答案才是放掉 Must 一部分的 contract change，治理 §5.3，由 acceptor 承載）。第 5 節的文字只描述實際狀態。
- **Boundary**：在 OC-1 boundary 內。不新增 Must，不恢復 Scope Reduction。現在放掉的 boundary 無法由 DA 確立（早於 D-44 的條件）：fail closed，required authority = acceptor（Q-R1-1）。
- **Escalation：沒有。** E-DA/D1 不成立：「現在是否 derive」的各選擇的後果可以由紀錄（HR-12、D-43、D-39 的凍結檔、LM-1）裁決。第 2.2 節 (a) 中「Planner 漏選工具時要不要由主程式補齊」是兩個合理設計後果不同的問題，但本 record 不 derive，所以沒有對它作裁決；若 acceptor 選 (C)，derive 時先判斷它是否構成 E-DA/D1。E-DA/D2 不成立：本 DA 先前對 R-1 的決定（`derivation-oc1-remaining.md` §3.1 第 6 項、§4 R-1）沒有被 FA ruling 或 Reviewer finding 推翻或爭議。

## 8. 受影響的 work items 與 Orchestrator 的下一步

- **受影響**：W-PLN-ACQ／SPEC-ACQ（不 derive）；DOC-12、DOC-13（第 5 節）；B3（第 6 節）；W-OC1-JUDGE（R-1 不是任何 AB 的條件；判定時引用本 record 與放掉的紀錄）；TI-CWA-LIMIT、TI-PLN-BR5-1、TI-57-3（第 5.3 節）。
- **Orchestrator 的下一步**：
  1. 計算本 record 的 SHA-256，commit，並在 run record 記一個事件。
  2. 向 acceptor 提出 Q-R1-1（D-19 不適用，不得代答），答案轉錄到 `decision-20261127-acceptor-authorizations.md`（acceptor 親自回答的列）。
  3. (A)：記錄放掉，B3 的 (d) 成立。(B) 或沒有回答：2026-12-12 00:00（+08:00）之後在 run record 記錄「R-1 依 D-44 放掉」。(C)：派 DA derive 只含第 08 行的 SPEC-ACQ，同時派 DA 處理 W-LIVE-2 重跑的範圍與支出問題。
  4. DOC-12、DOC-13 的 Issue 內容加入本 record 的第 5 節（或引用本 record 與它的 commit）。

## 9. 執行紀錄

- Bash 無法執行（每次都回報 shell 的設定超過 Windows 的長度限制）。本 DA 只用 Read、Grep、Glob、Write；沒有執行 git、雜湊或任何程式。
- 讀過：Bindings m9（全文）；`derivation-oc1-remaining.md` 全文；`decision-20261127-acceptor-authorizations.md` 全文；`derivation-spec-conf.md` 第 1～6.3 節；`decision-20261204-spec-conf-phase-acceptance.md` 中與 R-1、TI-CWA-LIMIT、W-LIVE-2 相關的段落；`derivation-spec-doc-v3.md` 的 DD-DOC3-1～4、HR-12、RS-DOC3-3、第 6 節的範圍列、第 11～13 節；`derivation-w-live-2.md` 中與 R-1、TI-LIVE2-SUPERSEDED、acceptor 決定相關的列；`derivation-spec-pln.md` 與 `decision-20261121-spec-pln-phase-acceptance.md` 中 W-PLN-ACQ、TI-PLN-BR5-1 的列；`decision-20261121-issue34-r1-qda.md` C-4；`decision-20261128-doc-lic2-qda.md`；`decision-20261128-spec-src-phase-acceptance.md` 與 `worklog/issue-57.md` 中 TI-57-3 的列；run record 事件 426～430 與 CP-13、支出列；OC-1 §2.1、§3.2、§4.2；`DESIGN.md` §2.4、§8（Algorithm 1 與對照表第 01～18 列）、§9.1、§9.3 的保護規則、§9.7；`docs/requirement/requirements_proposal.txt` 第 108～151 行；`src/moto_copilot/planner/llm/transport.py` 全文、`explain_kb.py` 第 1～60 行、`prompts.py` 與 `steps.py`（Grep）、`product/components.py`（Grep）。搜尋都指定了 `docs/`、`DESIGN.md`、`src/` 之下的明確路徑。
- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`、`stat`；沒有讀 repo 外的路徑、GPX、保留行程或憑證；沒有讀 `audit/20261205-live2-c1-r1.md` 與 `worklog/20261204-live2.md`；沒有網路、API 或 LLM 請求，沒有支出；沒有執行 `experiments/` 下的腳本；只寫本 record，沒有修改其他檔，沒有 stage 或 commit，沒有派工 subagent，沒有建立 Issue。

Decision: 現在不 derive SPEC-ACQ（原計畫的「空檔」條件不成立：做 F5 會使 W-LIVE-2 已取得的 AB-1、AB-5、AB-9 證據不在交付的程式上，即時取得需要改變 D-43，第一次規劃的加油在 D-39 之下做不到原設計）；本 record 不放掉 R-1，沒有新答案時依 D-44 在 2026-12-11 結束後放掉並揭露；現在就放掉須 acceptor 回答 Q-R1-1（建議 (A)，D-19 不適用）；揭露文字 TX-R1-1～5 與位置交 DOC-12、DOC-13；整體支出累計 US$5.224340（估計與以上限計入，帳單 NOT VERIFIED）；不改變 accepted 語義；沒有 escalation。
