# Decision record — SPEC-KB v1 的 Design Authority phase acceptance

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261204-spec-kb-phase-acceptance`（v1） |
| 日期 | 2026-12-04 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 397；HEAD `3606892`，branch `oc1-run7-e2`） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；SPEC-KB 分配到的部分：AB-9、AB-2、AB-10、AB-13（`derivation-spec-kb.md` §8） |
| Spec | **SPEC-KB v1**＝`derivation-spec-kb.md` §1～§14（`db9c793`）＋ §15～§18 的 CL-KB-1～CL-KB-9（只附加；`1eeb07d`、`be24137`、`af14556`、`acc1513`） |
| Tickets 與 Lightweight 項目 | Formal：#77（KB-1）、#78（KB-2）、#90（KB-3），三張都依 run record §8.1 結案。Lightweight：W-KB-CONTENT（L1，`b359f8f`＋`20b2002`）、W-KB-VOCAB（L2，`5919ff0`），事件 388 結案 |
| 受審 subject | SIA 的整合 subject `8d7a150`；BASE `db9c793`（SPEC-KB v1 的 derivation commit） |
| **結論** | **接受（ACCEPT）SPEC-KB v1 的 phase acceptance，沒有附加條件**，範圍見第 2 節。第 6 節的兩項核對由 Orchestrator 記錄；任一項不符時本 record 不生效。§9 的已知不涵蓋項目照舊記為 NOT COVERED（第 3 節）。**AB-9 不因本 Spec 或本 record 記為 PASS**；AB-9 的實際執行屬 W-LIVE-2，AB 的判定屬 W-OC1-JUDGE（第 5 節）。不改變 accepted 語義；沒有 escalation；不是 release authorization |

## 1. 裁決的依據

### 1.1 SIA 已 closure（治理 §4.7）

`docs/governance/records/audit/spec-SPEC-KB-c1-r1.md` 是 SPEC-KB v1 的 Spec Integration Audit：

- 於 `3606892` commit。派工內容沒有提供這份 record 的 SHA-256，本 DA 也沒有重算（本 session 的 Bash 無法執行，見第 7 節）；由 Orchestrator 依第 6 節指示 1 重算並記錄。
- agy `primary_reviewer`，fresh context，cycle 1 的 R1，**`Verdict: PASS`**，0 blocking、0 non-blocking、0 routing signal。
- 它是獨立的 audit instance，不是 #77、#78、#90 任何一張的 R1。
- Binding：派工者在事件 397 核對 agy 的 session 紀錄：init 1、result SUCCESS、model 只有 `gemini-4-neon-medium`（flash-lite 內部步驟 13，屬 Bindings 第 3.3 節的已知例外）、prompt 長度 12272 等於 pack 的位元組、web 工具 0、路徑旗標 0。這補上了 SIA 的 NV-3。

這份 record 涵蓋了 §4.7 的五個範圍：範圍 1 跨 Ticket 的 invariants（KB-1 → KB-2 → KB-3 的接縫、內容檔與程式的接縫、H-2／H-3／H-4）；範圍 2 SKB-AC1～AC5、AB 部分與已知不涵蓋清單；範圍 3 整合行為（360 個 SPEC-KB 測試通過，獨立突變 SIA-M1～M6 全部被殺）；範圍 4 最終 subject 的 verification 與 audit coverage；範圍 5 traceability 與 boundary。它也確認 SPEC-KB 不是 OC-1 最後一份未結的 Spec，所以「全部 Specs 合起來涵蓋整個 boundary」的核對這次不觸發。本 DA 同意：SPEC-CONF、SPEC-DOC v3 與 W-LIVE-2 仍未結。

### 1.2 SIA 的 NOT VERIFIED 項目都已處理

| 項目 | 處理 | 依據 |
| --- | --- | --- |
| NV-1 git 的核對（SKB-AC3、SKB-AC5 的 git 部分） | 派工者補驗：`db9c793..8d7a150` 中 `experiments/`（含 `experiments/e2/prompts.py` 與 `experiments/e1_lite/`）、`contracts/`、`ingest/`、`pace/`、`planner/llm/prompts.py`、`budget.py`、`transport.py`、`privacy.py`、`validator/`、`plan/` 的差異都是空的；`kb/` 與 `planner/` 的變更只有 KB-1、KB-2 的檔與兩個內容檔；私有檔的計數（`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'`）是 0 | 事件 397 |
| NV-2 完整套件與 AppTest | 派工者在全新 worktree、Python 3.11.2 全新 venv 執行：`b26a53d` → `17235 passed`（事件 393）；`1bef8fe` → `17235 passed`（797 秒，事件 396）。SIA 在 subject `8d7a150` 上自己跑了四個 SPEC-KB 測試檔（360 passed；另外 3 個 `test_lf_line_endings` 失敗是沙箱沒有 git，同一批檔在派工者的完整套件中通過，C5 也確認這些檔沒有 CR）與凍結位元組測試（1 passed）。`1bef8fe` 到 `8d7a150` 之間 SPEC-KB 的檔沒有變更，由第 6 節指示 2 記錄 | 事件 393、396；SIA C2～C5 |
| NV-3 binding | 見 1.1 | 事件 397 |
| NV-4 §9 的已知不涵蓋 | 照舊記為 NOT COVERED，見第 3 節 | — |

### 1.3 SKB-AC1～AC5 在 subject 上成立

| 編號 | 判定 | 依據 |
| --- | --- | --- |
| SKB-AC1（依 CL-KB-6：KB-1～KB-3 依 orch-default §7 結案；L1、L2 有 worklog，L2 有 acceptor 審核的紀錄） | 成立 | run record §8.1 的三個結案區塊（#77：最終 subject `ade7051`，R1 PASS；#78：`e78db6b`，R1 PASS；#90：`b26a53d`，R1 PASS，R1-90-01 在 P8 `1bef8fe` 更正），P1～P8 都成立，P9 由本 SIA 承擔。L1 worklog `worklog/20261204-kb-content.md`（Status DONE，C-1 已修正）；L2 worklog `worklog/20261204-kb-vocab.md`（續接後完成）；L2 的 acceptor 審核紀錄是 D-50（V-1～V-5 全部接受，沒有修改），出處的取得依 D-52。L1、L2 依 `decision-20261204-kb-vocab-draft.md` §9 與 Bindings 第 5 節的 Lightweight 預設，不要求 independent audit，內容由本 SIA 依 SKB-AC2、SKB-AC5 核對 |
| SKB-AC2（依 CL-KB-6 (a)～(d)） | 成立 | 證據是 KB-3 結案 subject `b26a53d` 的 `tests/test_kb_integration.py`。SIA 逐行對照 (a)～(d)：committed 的兩個內容檔以 `read_bytes()` 交給 `load_kb`、`load_vocabulary`，分別成為 `PlanContext.knowledge` 與 `.vocabulary`；resolver 核對代號 LM-03、LM-04、LM-02，路線是合成的快照；`start_plan` 直接得到 `result_kind` 為 `plan`；`validate_plan_response` 沒有問題、`planner_text_status` 為 `attached`、`citations` 是 `KB-CWA-POP`、`KB-CWA-SUNTIME`，每一筆等於 kb-v1 同代號條目的 `{doc_id, title, locator}`、是送出的 `kb_excerpts` 之一、出處網址以 `https://` 開頭。檢索的實際結果等於 DA 推導的字面清單（事件 392）。KB-3 的 M1～M3 與 SIA 的 SIA-M2～M4 都被殺。實際執行由派工者的完整套件證明 |
| SKB-AC3 凍結 | 成立 | 兩個 `prompts.py` 的凍結位元組測試 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 由 SIA C4 執行並通過（位置依 CL-KB-9）；`budget.py`、`transport.py`、`experiments/e2/`、FM-6 的部分見 NV-1（事件 397）；沒有知識庫時位元相同（KB-2 AC(1)）的四個測試在 SIA C2／C3 通過，`PlanContext.knowledge` 的預設是 `None`。EF-6 指紋在 HEAD 上不同是 §4 第 3 項預期的結果（TI-KB-E2-VERIFY），不是本項的未完成部分 |
| SKB-AC4 關鍵字檢索的範圍 | 成立 | SIA 逐行核對 `kb/store.py`：只匯入標準函式庫；`search` 只以 `tag in terms`、`name in terms` 計數完全相同的字串，沒有斷詞、正規化、模糊比對、向量、嵌入或外部服務。SIA-M1（改為子字串比對）被殺。本 DA 另讀了 `planner/run.py` 第 613～620 行：只在 `ctx.knowledge is not None` 時呼叫 `search(ctx.knowledge, query_terms(...))` |
| SKB-AC5 隱私與用語 | 成立 | SIA C5：兩個內容檔 0 個座標鍵、0 個數值型別的值、0 個 `Cc` 控制字元；kb-v1 的摘要 0 個 `Nd` 數字；詞彙表的前 9 項與 `E2-VOCAB-v1.json` 相同，出處主機只有 `zh.wikipedia.org`；私有檔的計數是 0（NV-1，事件 397）。本 DA 自己讀了 `kb-v1.json` 的 10 筆條目：都是中央氣象署與政府資料開放平臺的公開說明；`KB-CWA-WARN` 的標題是否定句（「高降雨機率提醒不是氣象署的特報」），摘要只敘述氣象署的雨量分級與即時訊息；沒有把降雨機率的提醒寫成官方警特報，沒有 `ETA_safe` 或百分位數的說法，沒有和 Google Maps 比較。符合 DD-KB-9 |

本 DA 讀 `kb-v1.json` 時另有一項觀察，不影響任何 SKB-AC：`KB-CWA-UPDATE`（「每天更新四次」）與 `KB-CWA-DUSK`（「六度」）的摘要有中文數詞。DD-KB-2 只禁止 Unicode `Nd` 數字，所以這兩筆合格；依 CL-KB-4，`kb_excerpts` 是 EXPLAIN 的輸入，說明引用其中的內容時，會隨附加的說明附上該條目的 Citation。規則 5 對中文數詞的處理不在本 Spec 的範圍內，本 DA 沒有核對，不另立 tracked item。

### 1.4 Ticket 的結案與 findings

| Ticket | 最終 audit subject | R1 | 處置 |
| --- | --- | --- | --- |
| #77 KB-1 | `ade7051` | PASS（`e74030c`） | C-1、C-2 依 `decision-20261203-issue77-qda.md`（CL-KB-1、CL-KB-2）；C-3 轉為 TI-77-1，已在 KB-2 處理（`issue-78.md` D-8，突變 M16 被殺），已關閉 |
| #78 KB-2 | `e78db6b` | PASS（`a416df3`） | C-1、C-2 依 `decision-20261203-issue78-qda.md`（CL-KB-3、CL-KB-4）；C-3、C-4 由 R1 判為在契約內 |
| #90 KB-3 | `b26a53d` | PASS（`029bc4b`；R1-90-01 Low：worklog 的行數錯誤，P8 `1bef8fe` 已更正） | C-1 → CL-KB-8；C-4 → CL-KB-9 |

SIA 沒有 finding。沒有待處置的 non-blocking finding。

### 1.5 未決的 design ambiguity

**沒有。** CL-KB-1～CL-KB-9 已處理 KB-1～KB-3 的全部 concerns。尚未關閉的 tracked items 都有 owner（第 4 節），沒有一項是 SKB-AC 的未完成部分。

## 2. 接受的範圍

範圍是 subject `8d7a150` 中 SPEC-KB 的程式、內容與測試：

- `src/moto_copilot/kb/`（`__init__.py`、`store.py`、`vocabulary.py`）；
- `src/moto_copilot/kb/content/kb-v1.json`（KB-v1，10 筆；SIA C5：6,606 bytes，SHA-256 `02fff4a8654d26d5ff60f1c9705187a92adcc5fdce359f565e2e7a5d57575a1c`）與 `vocabulary-v1.json`（VOCAB-v1，8 筆 sources、19 個 options；5,216 bytes，SHA-256 `206d559ac84fc81474a96ae523d1485d1bbec3328e8c1be4659147da6ac9ad66`）；
- `src/moto_copilot/planner/kb_query.py`、`planner/llm/explain_kb.py`，以及 KB-2 在 `planner/types.py`、`planner/llm/steps.py`、`planner/assemble.py`、`planner/run.py` 中的變更；
- `tests/test_kb_store.py`、`tests/test_kb_vocabulary.py`、`tests/test_planner_kb.py`、`tests/test_kb_integration.py`；CL-KB-3 允許的四處既有測試修改（`tests/test_planner_pln5.py`、`tests/test_planner_pln2.py`、`tests/test_integration_pln.py`）。

**不包括**：

- SPEC-CONF 在上列檔中的修改，例如 CONF-3（#84）在 `planner/run.py` 加入 `PlanContext.route_tools`、在 `tests/test_planner_kb.py` 更新欄位順序的斷言。SIA 範圍 4 確認它們不影響 `knowledge` 的預設與 SPEC-KB 的行為；這些修改由 SPEC-CONF 的 Ticket audit 與 SIA 承擔；
- 正式入口與示範入口接上 `PlanContext.knowledge`、介面的出處顯示（TI-KB-CONF）；詞彙表錨點的座標（TI-KB-ANCHOR）；
- 文件的同步（SPEC-DOC v3）；
- `8d7a150` 之後其他 Spec 對上列檔的修改。這些修改由修改它的 Spec 的 audit 承擔，不在本次接受的範圍內，也不因此重開本判定（見第 6 節指示 2）。

## 3. NOT COVERED（照原樣帶到之後，不得記為已涵蓋）

照 §9 的已知不涵蓋清單與 SIA 範圍 2 (C)：

1. AB-9 的實際執行：真實的語言模型使用檢索結果、產生附出處的說明（W-LIVE-2）。KB-2、KB-3 的回覆都是腳本化的，只顯示程式怎麼處理這些回覆，不是語言模型的行為，也不是 E2 的結果。
2. 條目內容的正確性超出「出處頁面中有依據」的部分。知識庫條目是公開出處的摘要，不是本專題驗證過的事實（DD-KB-9）。
3. 出處頁面在取得日期（2026-12-04）之後的變化（NOT VERIFIED）。
4. UNDERSTAND、REPLAN 使用知識庫（DD-KB-8，分階段實作的範圍選擇）。
5. 介面的出處顯示調整與正式入口的接線（SPEC-CONF，TI-KB-CONF）。
6. 知識庫深度是否符合老師的期待（OC-1 §5，TI-KB-DEPTH）。

另外，KB-3 的路線是合成的，幾何不是所寫地點之間的實際道路。

## 4. 帶到之後的 tracked items

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-KB-DEPTH | 知識庫深度。L1 的缺口：**G-1** 公路局的山區道路與管制資訊（`www.thb.gov.tw` 對程式只回傳防護頁，沒有繞過），所以規則 4 沒有任何條目；**G-2** 騎乘安全，其中休息沒有任何條目；**G-3** 油量與續航的一般知識（D-41 的替代內容；D-40 的 15 個 GET 用完），規則 2 只有營業時間；**G-4** 特定車款規格依 D-41 不放。也就是說，KB-v1 只部分涵蓋 `DESIGN.md` §7 最小集合中的「公路局行車資訊」與「騎乘安全資料」，「BMW 車系規格」依 D-41 不放。本 record 不把這些主題記為已涵蓋 | 文件揭露：DA（SPEC-DOC v3）。深度是否足夠：acceptor（OC-1 §5，向老師確認）。要補齊 G-1～G-3 需要 D-40 以外的新網路授權，只有 acceptor 能給，見第 6 節指示 4 |
| TI-KB-E2-VERIFY | KB-2 修改了 `planner/types.py`、`llm/steps.py`、`assemble.py`、`run.py`，所以在 HEAD 上執行 E2 的凍結核對會回報 EF-6 指紋不同；E2 的重現以凍結的 commit（第二階段 `73a6bfc`）為準 | DA（SPEC-DOC v3 寫明） |
| TI-KB-CONF | 正式入口與示範入口接上 `PlanContext.knowledge`；介面的出處顯示是否加上發布者或網址（`decision-20261203-issue77-qda.md` 第 52 行：由 SPEC-CONF 的 DA 決定） | DA（SPEC-CONF） |
| TI-KB-ANCHOR | 詞彙表 landmark 的座標與存放位置（詞彙表檔不含座標，DD-KB-4） | DA（SPEC-CONF 的 CONF-2／CONF-7）；實際使用屬 W-LIVE-2 |
| 維基百科出處的揭露（D-52；L2 C-4） | 詞彙表 8 筆 `sources` 都是 `zh.wikipedia.org` 的條目，是社群編輯的第三方資料，不是公路主管機關的資料。文件提到詞彙表的出處時如實寫「維基百科條目，2026-12-04 取得」，不得寫成官方資料 | DA（SPEC-DOC v3） |
| 台21 別名（L2 C-5） | 「台21」作為「新中橫公路」（RD-05）的別名：頁面支持水里—玉山段屬台21線，但台21線還有其他路段，所以這個別名的範圍比 RD-05 大。依 D-50 照寫。行程描述寫「台21」時可能對應到 RD-05 以外的路段 | 揭露：DA（SPEC-DOC v3）。修改別名是詞彙表內容的變更，依 D-5 需要 acceptor 逐項審核 |
| L1 C-4：`.txt` 出處網址 | 氣象署常見問答條目的 `source.url` 是答案文字所在的 `.txt` 檔，不是使用者看到的列表頁；介面若顯示出處網址，開啟後只有純文字 | DA（SPEC-CONF，TI-KB-CONF 一併處理） |
| DD-KB-8 的揭露 | UNDERSTAND、REPLAN 不使用知識庫；Algorithm 1 第 01 行的 KB 輸入由詞彙表承擔 | DA（SPEC-DOC v3） |
| R1-90-01 | Low，已在 P8 更正 | — |

## 5. 與 OC-1 的關係

- **AB-9**：本 record 確認 SPEC-KB 分配到的部分（KB-1 的格式、讀取、關鍵字檢索與出處；KB-2 的程式與 KB-3 的合成整合證據；L1 的內容）有 evidence 並已接受。**AB-9 不因此記為 PASS**：OC-1 第 3.2 節規定 AB-9 另須實際執行的證據（「該 Demo 情境的執行紀錄：可追溯到被檢索的知識庫條目與它的出處，以及 Planner 輸出中引用該出處的位置」），屬 W-LIVE-2；AB-9 的判定屬 W-OC1-JUDGE。知識庫的主題缺口（TI-KB-DEPTH）是否影響 AB-9，也由 W-OC1-JUDGE 判定，不由本 record 判定。
- **AB-2**：產品詞彙表檔的格式與讀取（KB-1）與內容（L2，D-50 審核、D-52 出處）有 evidence。FR1 的「先 5–8 條」：D-23 的 3 條加 V-1～V-5，合計 8 條公路。AB-2 的其他部分（行程描述、追問、來回與單向、期限）不屬本 Spec。
- **AB-10**：說明中的出處可追溯到條目與 `https://` 出處網址，不合格的出處 fail closed、不輸出（SIA 範圍 1 的 H-4、SIA-M5、SIA-M6）；送給語言模型的知識庫內容只有 `doc_id` 與 `excerpt`，經 LM-6 檢查；私有檔的計數是 0。
- **AB-13**：SPEC-KB 的部分（派工者的完整 pytest、私有資料檢查、SIA closure、本 phase acceptance）已完成。OC-1 的 AB-13 仍要等其他 Spec。

## 6. 給 Orchestrator 的指示

1. 以 `git show 3606892:docs/governance/records/audit/spec-SPEC-KB-c1-r1.md | sha256sum` 重算 SIA record 的雜湊，並在 run record 中記錄它，以及它和 agy worktree 中原檔的雜湊相同（Bindings 第 3.3 節 (1) 第 4 項 (b)）。若不相同，本 record 不生效，回報 DA。
2. 在 run record 中記錄 `git diff --stat 1bef8fe HEAD -- src/moto_copilot/kb src/moto_copilot/planner tests/test_kb_store.py tests/test_kb_vocabulary.py tests/test_kb_integration.py tests/test_planner_kb.py tests/test_planner_pln5.py tests/test_planner_pln2.py tests/test_integration_pln.py` 的結果。
   - `1bef8fe..8d7a150` 這一段必須是空的（完整套件的證據在 `1bef8fe`，SIA 的 subject 是 `8d7a150`）；若不是空的，本 record 不生效，回報 DA。
   - `8d7a150..HEAD` 這一段若有變更，寫明是哪一個 Spec、哪一張 Ticket 修改的，由該 Ticket 的 audit 承擔。若修改了 `src/moto_copilot/kb/`（含兩個內容檔），先送 SPEC-KB 的 DA，因為那不在任何其他 Spec 的範圍內；修改詞彙表內容另須依 D-5 由 acceptor 逐項審核。
3. 把本 record 與 SPEC-KB 的 phase acceptance 記入 run record。把 TI-KB-DEPTH 的揭露部分、TI-KB-E2-VERIFY、維基百科出處的揭露、台21 別名、DD-KB-8 列入 SPEC-DOC v3 的輸入；TI-KB-CONF（含 L1 C-4）與 TI-KB-ANCHOR 列入 SPEC-CONF 的輸入；AB-9 的實際執行交 W-LIVE-2，AB-2、AB-9、AB-10 的判定交 W-OC1-JUDGE。
4. TI-KB-DEPTH 有一項 acceptor 的事項，不阻擋本判定：要不要另外授權網路請求來補 G-1～G-3（例如公路局以外的主機或不同的取得方式），還是維持 KB-v1、由 SPEC-DOC v3 揭露缺口，並由 acceptor 向老師確認深度（OC-1 §5）。本 DA 建議後者（與 D-41 相同的揭露型處理）。補齊需要新的網路授權，只有 acceptor 能決定；揭露型的處理有 D-41、D-36 的前例。是否依 D-19 由主 session 代答，由 Orchestrator 依 D-19 的條件判斷，本 record 不代為決定。
5. Issues #77、#78、#90 的關閉，以及 push、PR，都屬 RB-1，保留給使用者。

### 6.1 SPEC-CONF 與 W-LIVE-2 現在可以依賴的內容

- **介面**：`kb.store` 的 `load_kb(raw: bytes) -> KnowledgeBase`、`search(kb, terms, *, limit=3)`、`KbExcerpt`（DD-KB-2、DD-KB-3、CL-KB-1）；`kb.vocabulary` 的 `load_vocabulary(raw: bytes) -> LoadedVocabulary`（DD-KB-4）；`kb` 不開檔、不連網、不讀環境變數，由呼叫者讀檔後傳入位元組（DD-KB-1）。
- **Planner**：`PlanContext.knowledge: KnowledgeBase | None = None`（`None` 時一切與 KB-2 之前相同）；有知識庫時 EXPLAIN 使用 `explain_kb` 的提示與 schema；不合格的 `cited_doc_ids` fail closed；出處只隨附加的說明出現（DD-KB-5～DD-KB-7、CL-KB-4）。
- **內容**：KB-v1 與 VOCAB-v1（第 2 節的位元組與 SHA-256）。VOCAB-v1 的前 9 項與 `E2-VOCAB-v1.json` 相同，E2 路線快照的 `request_key` 不因產品詞彙表改變（`decision-20261204-kb-vocab-draft.md` 第 2 節第 4 項）。
- **限制**：依賴方不得修改 `kb/` 或兩個內容檔；需要改的，送 SPEC-KB 的 DA（見指示 2）。W-LIVE-2 的實際執行若得到空的 `citations`（語言模型沒有引用任何摘要，或引用不合格而 fail closed），該次執行不是 AB-9 要求的「產生附來源的說明」的證據；執行紀錄如實記錄，不以腳本化的結果代替。

## 7. 是否改變 accepted 語義；escalation；本 DA 的作業

不改變。本 record 只依已接受的契約（§1～§14、CL-KB-1～9）、acceptor 的決定（D-40、D-41、D-48、D-50、D-51、D-52）與 SIA 的證據作判定。第 6 節指示 4 只是轉達一項 acceptor 的事項，不改變任何契約。**Escalation：沒有**：E-DA/D1、D2 都不成立，證據足以判定，也沒有被 FA ruling 或 Reviewer finding 推翻的先前決定。Phase acceptance 不需要 acceptor。

本 session 的 Bash 無法執行（harness 回報 set-up 錯誤），所以本 DA 沒有執行測試、git 指令或雜湊計算；只用了 Read、Grep、Glob。讀過的檔：Bindings、`derivation-spec-kb.md`、`decision-20261203-spec-ing-phase-acceptance.md`、SIA record、run record（事件 385～397 與 §8.1 的 #77、#78、#90）、`decision-20261127-acceptor-authorizations.md`（D-40、D-41、D-48、D-50～D-52）、`outcome-contract.md`（第 3、5、6 節）、`decision-20261204-kb-vocab-draft.md` 與 `decision-20261204-spec-kb-skb-ac2.md`（以 Grep 讀取相關段落）、`decision-20261203-issue77-qda.md`、`issue78-qda.md`（Decision 列）、worklog `20261204-kb-content.md`、`20261204-kb-vocab.md`、`issue-77.md`、`issue-78.md`（以 Grep 讀取相關段落）、`src/moto_copilot/kb/content/kb-v1.json`、`planner/run.py` 與 `planner/llm/steps.py`（以 Grep 讀取相關行）。沒有讀取、列出或搜尋 `data/` 或 `.env`；每一次搜尋都指定 `docs/` 或 `src/` 下的路徑；沒有修改其他檔；沒有 stage 或 commit。

Decision: SPEC-KB v1 phase acceptance — ACCEPT（沒有附加條件；引用 SIA closure `audit/spec-SPEC-KB-c1-r1.md`，`3606892`，agy，`Verdict: PASS`，0 blocking、0 non-blocking；雜湊交 Orchestrator 重算記錄，`1bef8fe..8d7a150` 的 SPEC-KB 檔差異須為空，任一項不符時本 record 不生效）。#77、#78、#90 都已結案，L1、L2 有 worklog，L2 有 D-50 審核；SKB-AC1～AC5 在 `8d7a150` 上成立；§9 的已知不涵蓋項目照舊記為 NOT COVERED；AB-9 不因本 Spec 記為 PASS，實際執行屬 W-LIVE-2，AB 的判定屬 W-OC1-JUDGE；TI-KB-DEPTH（G-1～G-4）的揭露、TI-KB-E2-VERIFY、維基百科出處、台21 別名、DD-KB-8 交 SPEC-DOC v3，TI-KB-CONF（含 L1 C-4）與 TI-KB-ANCHOR 交 SPEC-CONF，知識庫深度交 acceptor（OC-1 §5）；不改變 accepted 語義；沒有 escalation。
