# Derivation record — W-LIVE-3：AB-9 的真實執行重跑（合成示範情境的知識庫引用）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-w-live-3`（v1，2026-12-05） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（run record 事件 443；HEAD `e65ed98`，branch `oc1-run7-e2`，未 push） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；本項分配到 **AB-9 的實際執行證據**（OC-1 §3.2），附帶承接 R-J2 的另一種讀法下 AB-1 的 ⑥（`decision-20261205-oc1-judgement.md` §1.2 R-J2） |
| 授權 | **D-63**（acceptor 親自回答 Q-J1）：(a) 最多 3 個合成示範情境、(b) 最多 1 次 Streamlit 規劃；不修改程式；支出只用 W-LIVE-2 子額度的剩餘 US$0.555834（計入方法同 `derivation-w-live-2.md` §8）；產品依 D-43 讀金鑰；產品再次讀取 `data/private/profile/`，路徑與處理同 D-57。D-62（C-J1 成立；agy 1.5.24 qualified） |
| 程式基線 | B3 ＝ `9fefbb7`；派工者證據：`git diff --quiet 9fefbb7 HEAD -- src app tests experiments` exit 0（HEAD `e65ed98`）；完整 pytest 在 `23dbe24` `17377 passed`；私有檔計數 0 |
| Lane | **Lightweight**，一個 work item；Phase A'（不連網、不花錢）與 Phase B'（同一天 G：氣象署請求與付費的規劃）；結束後必須 independent audit（Claude Reviewer path） |
| **結論** | W-LIVE-3 不修改任何追蹤中的程式、測試或文件，只在 repo 外沿用 W-LIVE-2 的工作區 `../live2-data/`（新檔名、不覆寫），在程式等於 B3 的 HEAD 上以真實 API 執行 DA 撰寫的三個合成情境 (a) 與一次 Streamlit 規劃 (b)。**W-LIVE-2 的 `citations` 為空的原因（repo 所見，DA 推論）**：四次規劃的推薦候選都是規則 1～3 PASS、規則 4 UNKNOWN（`R4_NO_SOURCE`），檢索只取到解釋「已通過的規則」的三個條目（`KB-CWA-POP`、`KB-CWA-ALTITUDE`、`KB-CWA-SUNTIME`），而說明真正要解釋的規則 4 在 KB-v1 中沒有任何條目；Planner 的文字沒有使用摘要，依 DD-KB-7「沒有使用就不放」得到空清單——不是程式錯誤。**情境設計**：讓推薦候選的 UNKNOWN 規則正好是 KB-v1 有條目的規則——規劃日期 G+9（超出預報的涵蓋期間 → 規則 3 `R3_OUT_OF_COVERAGE`）與 G+2（暮光終表只有 G+1 → 規則 1 `R1_DUSK_UNAVAILABLE`），這些是產品既有的 fail-closed 路徑，畫面本來就會說明；不保證會有引用，`citations` 為空時照實記錄，不是 BLOCKED。氣象署請求沿用 D-55／D-59 的形式，以 **Q-LIVE3-1** 提出，標有建議選項、**D-19 適用**（主 session 採用並記為 D-64 之後才派 Phase B'）。支出：C_a ＝ US$0.555834；C_b ＝ US$0.555834 − (a) 的計入值，(b) 以 C_b 全額計入，低於 US$0.30 時不執行 (b)。排程：G 不晚於 12/7 為目標、12/11 為最後一天；之後 TI-J-DOC（文件 Ticket）與 AB-9、AB-12 再判定；全部沒有引用時 TI-J-RB（(R-b)／(R-c)，本 record 不裁決）。在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation |

## 1. 依據

- **OC-1**：AB-9（「至少一個合成的 Demo 情境中，Planner 使用知識庫的檢索結果，產生附來源的說明」；證據「可追溯到被檢索的知識庫條目與它的出處，以及 Planner 輸出中引用該出處的位置」）；§3.2（AB-9 須有實際執行的證據；授權未到位才是 BLOCKED；mock／self-test 不是 PASS）；§9.1 C-1（scripted model 的結果不算實際執行）。
- **判定與授權**：`decision-20261205-oc1-judgement.md` §1.2 R-J2、R-J4、§3（AB-9 列）、§4.2、§6、§7；`decision-20261127-acceptor-authorizations.md` D-1、D-2、D-19（§9 第 1～3 項）、D-24、D-38、D-39、D-43、D-45、D-53、D-54、D-55、D-56、D-57、D-59、D-60、D-61、D-62、D-63。
- **前例契約**：`derivation-w-live-2.md`（全文；§3、§4、§6～§11 是本 record 的範本）；`decision-20261205-live2-phaseb-resume.md`（F' 的同一天形式、新檔名不覆寫、中斷規則）；`decision-20261205-r1-disposition.md` §2.2～§2.5（凍結檔、支出累計 US$5.224340）。
- **知識庫**：`decision-20261204-spec-kb-phase-acceptance.md` §6.1（`citations` 為空的執行不是 AB-9 的證據）；`decision-20261204-spec-conf-phase-acceptance.md` §6.1（Snapshot Mode 開關的全文，第 9.3 節第 5 步照錄其要求）。
- **事實**：worklog `docs/governance/records/worklog/20261204-live2.md` §6～§8、§10、§13、§14.5、§15；audit `audit/20261205-live2-c1-r1.md`（§3.2、§3.3、§4 F-1～F-4）、`-c1-r2.md`（CLOSURE）；run record 事件 399、424～442。
- **程式**（只讀）：`src/moto_copilot/kb/store.py`（`search`：tags 與 road_names 的完全比對、score 高者先、同分依檔案順序、最多 3 筆）；`kb/content/kb-v1.json`（10 個條目；全部的 `road_names` 都是空的）；`planner/kb_query.py`（DD-KB-5 的檢索詞）；`planner/run.py` 第 75～85、600～630 行（只有 `stop == "found"` 才檢索與呼叫 EXPLAIN；`infeasible` 沒有說明）；`planner/assemble.py` 第 676～753 行（`citations` 只隨 `attached` 的 Planner 文字出現；rule 5 拒絕時 `rejected`、沒有引用）；`planner/llm/explain_kb.py`（DD-KB-7 的規則，第 38～44 行）；`planner/llm/prompts.py`（EXPLAIN 的輸入 `unknown_rules` 與規則）；`planner/llm/budget.py`（最壞情況的估計：輸出 4,096 tokens、US$10／百萬，輸入以位元組計）；`validator/rules.py`（規則 1 的順序）、`validator/status.py`（UNKNOWN → CONDITIONAL；FAIL → INFEASIBLE；只推薦 FEASIBLE／CONDITIONAL）；`plan/tables.py`（TB-2 原因代碼）；`sources/dusk.py`（`dusk_for`：表中沒有該日期 → `NO_SOURCE`）；`sources/forecast.py` 與 `planner/rule3_provider.py`（涵蓋期間之外 → `OUT_OF_COVERAGE`）；`product/route_tools.py`（暮光終、預報都由檔案讀取）；`app/mtc_app/texts.py` 第 449～451 行（TX-CONF-HORIZON：超出預報涵蓋時段的路段是 UNKNOWN）；`planner/form.py`、`app/mtc_app/form.py`（沒有規劃日期的上限）；`validator/rule5.py`（中文數字只有接六種單位時才不可追溯）；`tests/test_cwa_probe.py`（只用暫存目錄，不列舉實際的 `results/`）。

## 2. Lane determination

**Lightweight。** 依 Bindings 第 4 節：W-LIVE-3 執行已審查、已結案的程式並記錄；契約由本 record 寫定，一個 Executor 依序完成；不建立其他工作將依賴的新設計基線；不修改任何追蹤中的程式、測試或文件（只新增 worklog 與一份氣象署結構摘要）；沒有需要 Orchestrator 管理的多個 execution units。它是 W-LIVE-2 同一目的的重做（`decision-20261205-oc1-judgement.md` §4.2），W-LIVE-2 與更早的 W-PLN-LIVE-RUN、W-E2-RUN 都是 Lightweight。

- **兩個階段、同一份 worklog**：Phase A'（不連網、不花錢：沿用工作區的雜湊核對、TI-CONF-E2KEY 重跑、就緒、輔助程式的準備與零支出 dry run）與 Phase B'（同一天 G）。Phase A' 結束時回報，Orchestrator 依第 13.2 節核對後才派 Phase B'；兩者可以在同一天。
- **Executor**：`gov-executor`（fresh context）。W-LIVE-2 的 Executor context 已結束，不續接。
- **audit 不在花錢之前**：支出的上限由已審查的產品程式（`SpendAuthorization`／`SpendLedger`）執行；本項的 repo 外輔助程式不控制支出。上限值由 Orchestrator 在 (a)、(b) 之前各核對一次（第 13.2 節；W-LIVE-2 audit F-2 的教訓）。

## 3. Boundary determination

1. **在 OC-1 boundary 內。** W-LIVE-3 只為 AB-9 取得 OC-1 §3.2 要求的實際執行證據；不新增 Must、不恢復 Scope Reduction、不新增功能。D-63 明定「不修改程式」。
2. **不在範圍內**（任一項需要時停止並 route，不在本項內做）：
   - 修改 `src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit/`、`kb/` 的內容檔或任何提示（`prompts.py`、`explain_kb.py`）；
   - 修改任何文件（`DESIGN.md`、`README.md`、`docs/ui/`、`docs/spec/`）——W-LIVE-3 的結果寫進文件屬之後的 SPEC-DOC Ticket（**TI-J-DOC**，第 14.1 節）；
   - E1 Lite、E2 或任何實驗；`experiments/` 下的腳本一律不執行，**唯一例外是 `experiments/cwa_probe/probe.py`，以 D-55／D-59 的形式送氣象署請求**（它不讀私有資料；是本項取得預報與暮光終的唯一已審查工具；不執行它就沒有可規劃的預報與暮光終表）。本 DA 把派工內容中的「no `experiments/` run」讀作這個意思，並在回報中寫明；
   - 新的路線請求（Valhalla、Nominatim）：只用 Snapshot Mode 與 W-E2-ROUTE 的既有快照（TI-CONF-LIVE-RUN 維持 NOT RUN）；
   - 讀取 `data/private/profile/` 以外的任何私有路徑、保留行程；按「更新 Profile」或上傳檔案。
3. **AB-9「合成的 Demo 情境」與情境設計的讀法（治理 §3.6-A，在 accepted 語義之內；acceptor 可以推翻）。** 沿用 `derivation-w-live-2.md` §3 第 3 項：情境（行程描述、日期與表單值）由 DA 為示範而撰寫；配速（`user-01`）、當天取得的預報與暮光終、路線快照、知識庫與 Planner 都是真實的資料與程式，Planner 以真實 API 執行。**本 record 另外的讀法 R-L3-1**：DA 可以選擇使產品走到某些既有路徑的情境（第 5 節：預報未涵蓋的日期、暮光終表未涵蓋的日期），只要 (i) 不修改程式、提示或資料檔，(ii) 那些路徑是產品已接受的行為並在畫面上照實說明，(iii) 情境的目的在紀錄與之後的文件中照實寫出。理由：AB-9 的條件是「至少一個合成的示範情境」，沒有限定情境的類型；選擇情境不會改變 Planner 是否真的使用了檢索結果——那仍由真實模型決定，結果照實記錄。
4. **憑證（H-1，RB-3）。** Anthropic 金鑰只由產品的 `load_api_key`（D-43）在行程中讀取；氣象署授權碼只由 `probe.py` 的 `load_key`（D-3、D-14）讀取。Executor 與 Orchestrator 不讀、不印、不設定任何金鑰；`.env` 只由這兩個程式各讀自己的一行（D-56 是「兩行都在」的事實；有效性由 Phase B' 的實際結果判定）。
5. **付費（RB-4）。** D-63 授權的是子額度的剩餘 US$0.555834 與次數；本 record 只分配到 (a)、(b) 兩個程式行程並沿用 `derivation-w-live-2.md` §8 的計入方法（第 10 節），不超出 D-63。
6. **私有資料（H-2，RB-7）。** 唯一讀取的私有路徑是 `data/private/profile/`，只由產品程式讀取，與 D-57 相同（D-63 已以本 work item 確認）。evidence 的位置沿用 D-57 確認的 `../live2-data/evidence/`（本項使用新的子資料夾，第 8.2 節）。不需要新的 RB-7 答案。
7. **氣象署請求（網路範圍）。** D-55、D-59 只涵蓋 W-LIVE-2 的兩次執行；W-LIVE-3 的請求以 Q-LIVE3-1 提出（第 16 節），形式相同、標有建議選項，D-19 適用；採用並記錄之前不派 Phase B'。
8. **能確立 boundary。** 沒有需要 acceptor 親自回答的問題；Q-LIVE3-1 由主 session 依 D-19 採用。

## 4. W-LIVE-2 的 `citations` 為什麼是空的（repo 所見）

以下第 1～4 項是程式與紀錄的事實；第 5 項是本 DA 的推論，模型實際的理由 NOT VERIFIED。

1. **檢索詞只由規則結果組成**（`planner/kb_query.py`，DD-KB-5）：推薦候選的規則 1～4 各兩個詞（`rule_<n>_<結果>` 與原因代碼）、`status_<計畫狀態>`、`trip_round`／`trip_one_way`、模板的道路名稱。行程描述、時間、距離都不參與。`kb.store.search` 只比對條目的 `tags` 與 `road_names`（完全相等），score 高者先，同分依檔案順序，最多 3 筆。
2. **KB-v1 的條目只以規則代碼標記**：10 個條目的 `road_names` 全部是空清單，沒有任何條目標 `status_*` 或 `trip_*`；**`R2_FUEL_OK`／`rule_2_PASS` 與規則 4 的任何代碼（`R4_NO_SOURCE`、`rule_4_UNKNOWN` 等）都沒有條目**。
3. **W-LIVE-2 的四次規劃**（worklog §15.3；audit R1 §3.3）：推薦候選都是 CONDITIONAL，規則 1 `R1_WITHIN_LIMIT`、規則 2 `R2_FUEL_OK`、規則 3 `R3_NO_ALERT_IN_RANGE` 都是 PASS，規則 4 UNKNOWN `R4_NO_SOURCE`。依第 1、2 項，score 是 `KB-CWA-POP` 2、`KB-CWA-ALTITUDE` 2、`KB-CWA-SUNTIME` 2、`KB-CWA-UPDATE` 1，取前三：POP、ALTITUDE、SUNTIME——與 Executor 的離線重算相同。三筆摘要談的是降雨機率的意義、山區高度與日出日沒資料的性質，都是**已通過的規則**的背景。
4. **EXPLAIN 的規則**：說明只講輸入的 `plan_status`（`prompts.py` EXPLAIN 第一條）；輸入的 `unknown_rules` 只有規則 4；KB 規則是「說明中使用某筆摘要的內容時，把它的 doc_id 放進 cited_doc_ids；沒有使用就不放」（`explain_kb.py` 第 40 行）。四次的 `planner_text_status` 都是 `attached`（不是 rule 5 拒絕，也不是 DD-KB-6 (4) 的不合格引用）。audit R1 §3.3 讀了 S-A1 的 Planner 文字：只改寫計畫狀態、時間、里程、道路與規則 4，沒有使用任何摘要，所以空的 `cited_doc_ids` 與規則一致，不是被丟棄的引用；不是 SPEC-KB 的 defect。
5. **推論**：說明要解釋的是「為什麼是 CONDITIONAL」，也就是規則 4 沒有路況來源；送去的三筆摘要都在解釋已通過的規則，與說明的主題無關，Planner 依規則不引用。換言之，W-LIVE-2 的情境（一般的隔天行程、資料齊全）使檢索結果與說明的主題錯開。

## 5. 情境設計（DA 撰寫；公開路線；Executor 不得改寫或新增）

### 5.1 原則

- **讓推薦候選的 UNKNOWN 規則正好是 KB-v1 有條目的規則。** 推薦候選只會是 FEASIBLE 或 CONDITIONAL（`validator/status.py`）；有 FAIL 的候選不會被推薦，全部候選都 FAIL 時結果是 `infeasible`，不檢索、不呼叫 EXPLAIN（`run.py` 第 606～629 行）。所以可利用的只有 UNKNOWN。UNKNOWN 規則以 `unknown_rules`（規則與原因代碼）進入 EXPLAIN 的輸入，說明預期會談到它們；若同時送去的摘要正是解釋這些原因的條目，Planner 使用摘要的機會較大。這只是提高機會，不是保證。
- **不改程式、提示、知識庫或詞彙表**；不改氣象署請求的形式（D-55／D-59）；路線、行程描述與時間窗沿用 W-LIVE-2 已成功解析與規劃的 R1／R2（`derivation-w-live-2.md` §7.4 S-A1、S-A2 的原文），以減少 UNDERSTAND 的不確定性（NV-6 在 W-LIVE-2 四次都成立）。
- 行程描述不寫任何日期或星期（避免與表單衝突而觸發追問）。

### 5.2 機制（都是產品既有的 fail-closed 路徑）

| 目標的原因代碼 | 如何發生（不改程式） | 依據 | KB-v1 中對應的條目 |
| --- | --- | --- | --- |
| 規則 3 `R3_OUT_OF_COVERAGE`（UNKNOWN） | 規劃日期 **G+9**：南投縣的鄉鎮預報涵蓋約一週（W-LIVE-2 的 F' 取得：3 小時資料到 F'+4 00:00、12 小時資料到 F'+7 06:00），G+9 的整個時間窗都在涵蓋期間之外 | `sources/forecast.py`（未涵蓋的時段是 `OUT_OF_COVERAGE`，不補值）；`rule3_provider.py`；畫面的 TX-CONF-HORIZON | `KB-CWA-TOWN`（`R3_OUT_OF_COVERAGE`、`rule_3_UNKNOWN`）；`KB-CWA-TERRAIN`（`rule_3_UNKNOWN`） |
| 規則 1 `R1_DUSK_UNAVAILABLE`（UNKNOWN，`NO_SOURCE`） | 規劃日期不是 G+1：D-55／D-59 形式的日出日沒請求只取 G+1 一天，暮光終表沒有其他日期；保守抵達不晚於最晚抵達時，規則 1 是 UNKNOWN（晚於最晚抵達則該候選 FAIL，不被推薦） | `sources/dusk.py` `dusk_for`；`validator/rules.py` 規則 1 的順序 | `KB-CWA-DUSK`（`R1_DUSK_UNAVAILABLE`、`rule_1_UNKNOWN`）；`KB-CWA-SUNTIME`（`R1_DUSK_UNAVAILABLE`） |

這兩種情形都是使用者實際會遇到的：提早幾天或一週前規劃。產品不補值、不寫成通過，畫面照實顯示 UNKNOWN 與原因（DESIGN.md §4.2；NFR4）。

### 5.3 情境表

共通：資料模式 Snapshot Mode；沒有目標路線 GPX；出發油量 100；Rider Profile 沿用 `../live2-data/rider-profile.json`（D-24／D-54 的一般值，「一般的重型機車，不是騎士的車」）。G 是 Phase B' 的執行日（+08:00），規劃日期由 Executor 以 G 計算並記錄（`YYYY-MM-DD`）。

| 代號 | 用途 | 行程型態 | 行程描述（逐字） | 規劃日期 | 最早出發 | 最晚抵達 | 設計目的 | 條件 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S-C1 | (a) | 來回 | 「從埔里酒廠出發，騎到武嶺，再原路回到埔里酒廠。」 | **G+9** | 08:00 | 17:00 | 規則 1、3 都是 KB-v1 有條目的 UNKNOWN | 一定執行（第一個） |
| S-C2 | (a) | 來回 | 同 S-C1 | **G+2** | 08:00 | 17:00 | 規則 1 是 KB-v1 有條目的 UNKNOWN；規則 3 以當天取得的預報判定 | S-C1 之後照常執行 |
| S-C3 | (a) | 單向 | 「從埔里酒廠騎到武嶺，單程。」 | **G+9** | 09:00 | 15:00 | 同 S-C1，換一條快照（R2）與行程型態，作為最可能的設計的第二次機會 | S-C2 之後照常執行 |
| S-D | (b) | 依第 9.4 節的選擇規則，等於 S-C1、S-C2 或 S-C3 之一的表單 | | | | | 在畫面上出現「出處」（AB-9 的畫面證據；R-J2 的另一種讀法） | 一定執行一次（第 9.4 節） |

- 追問：(a) 不回答（記錄題目的種類，該情境結束）。(b) 也不回答——回答之後的繼續會是第二次「規劃」，超出 D-63 的一次（`derivation-w-live-2.md` §7.4 的計數規則）；出現追問時該次規劃結束並照實記錄。
- 次數：(a) 恰好上表三個情境、各一次；(b) 一次。之外的任何真實呼叫都不在授權內。

### 5.4 預期的規則結果與檢索（DA 由程式推算；NOT VERIFIED，第 9.3 節第 6 步以實際的 PlanResult 重算）

| 情境 | 預期的推薦候選 | 預期的檢索詞（與 KB-v1 有交集的部分） | 預期的 3 筆（依 `search` 的排序） |
| --- | --- | --- | --- |
| S-C1、S-C3 | CONDITIONAL：規則 1 `R1_DUSK_UNAVAILABLE`、規則 2 `R2_FUEL_OK`、規則 3 `R3_OUT_OF_COVERAGE`、規則 4 `R4_NO_SOURCE` | `rule_1_UNKNOWN`、`R1_DUSK_UNAVAILABLE`、`rule_3_UNKNOWN`、`R3_OUT_OF_COVERAGE` | `KB-CWA-TOWN`（2）、`KB-CWA-DUSK`（2）、`KB-CWA-TERRAIN`（1）；`KB-CWA-SUNTIME`（1）因檔案順序在後被截掉 |
| S-C2（規則 3 PASS 時） | CONDITIONAL：規則 1 `R1_DUSK_UNAVAILABLE`、規則 2 PASS、規則 3 `R3_NO_ALERT_IN_RANGE`、規則 4 `R4_NO_SOURCE` | `rule_1_UNKNOWN`、`R1_DUSK_UNAVAILABLE`、`rule_3_PASS`、`R3_NO_ALERT_IN_RANGE` | `KB-CWA-POP`（2）、`KB-CWA-ALTITUDE`（2）、`KB-CWA-DUSK`（2） |

- S-C2 的規則 3 取決於 G+2 的實際預報；部分候選有 ≥70% 的路段時那些候選 FAIL、不被推薦；全部候選都 FAIL 時結果是 `infeasible`（沒有說明，照實記錄，不另補情境）。
- KB-v1 的摘要沒有阿拉伯數字（DD-KB-2）；其中的中文數字（例如「三天」「六度」）不接 rule 5 的六種單位，Planner 照用時不會因此被 rule 5 拒絕（`validator/rule5.py` 第 79、199 行）。EXPLAIN 的「不寫輸入沒有的數字」可能使模型避開這些字，這是不確定性之一。

### 5.5 考慮過、不採用的設計

| 設計 | 不採用的理由 |
| --- | --- |
| 下午出發、使回程晚於民用暮光終（`R1_OVER_CIVIL_DUSK`，`KB-CWA-DUSK`／`KB-CWA-LIGHT`） | FAIL 的候選不被推薦；全部 FAIL 時是 `infeasible`，不呼叫 EXPLAIN（第 5.1 節） |
| 低油量使規則 2 成為 `R2_STATION_HOURS_UNKNOWN`（`KB-CPC-STATION`） | 需要加油停留，可能觸發 REPLAN 的額外呼叫；沿線加油站的營業時間資料本 DA 無法在不讀快照座標的情況下預判 |
| 依降雨機率使規則 3 FAIL | 由天氣決定，無法設計；FAIL 也不被推薦 |
| R3（臺中市）或 R4（嘉義縣）的路線，使預報缺少該縣市 | 原因代碼（`R3_AREA_UNMAPPED` 或其他）本 DA 無法確定；UNDERSTAND 對這兩條的解析沒有真實執行的紀錄；R1／R2 已在 W-LIVE-2 成立 |
| 增加 KB 條目、改提示或改檢索詞 | 程式或內容檔的變更，D-63 不允許（TI-J-RB 的 (R-b) 才會討論） |
| 重跑 W-LIVE-2 的同一組情境 | 四次都沒有引用，且檢索結果不變（第 4 節），新的資訊最少 |

### 5.6 如實記錄的規則（不承諾引用）

- 真實模型是否引用無法預先保證。`citations` 為空的執行**不是 AB-9 的證據**（SPEC-KB phase acceptance §6.1），照實記為「已執行、沒有產生附來源的說明」；**不是 BLOCKED**（授權都已到位）。
- 不以 scripted model、mock、AppTest 或 dry run 的結果代替（OC-1 §9.1 C-1）。
- 不因第一次沒有引用而改寫、增加或重跑情境；不選擇性地只記錄有引用的情境。
- 有引用時，worklog 寫明情境的設計目的（第 5.2 節），之後的文件也照寫；不寫成「一般行程都會附出處」。

## 6. 分配到的 Outcome Contract acceptance boundary 部分與證據

| AB | W-LIVE-3 提供的證據 | 不由 W-LIVE-3 提供 |
| --- | --- | --- |
| AB-9 | (a)：S-C1～S-C3 的 PlanResult（repo 外 JSON，雜湊進 git）。至少一個情境的 `explanation.planner_text_status` 是 `attached` 且 `citations` 非空時，worklog 記錄：每個被引用條目的 `doc_id`、KB-v1 的 `title`、`source.url`、`locator`；該情境以 `planner.kb_query.query_terms` 與 `kb.store.search(kb, terms, limit=3)` 重算的被檢索條目（被引用的必須是其中之一）；引用在 `explanation.planner_text` 中的位置（第 12.1 節的寫法）。(b)：畫面上的「出處」區塊（標題與位置，TI-CONF-CITE-DISPLAY；R-J4）的擷取與雜湊 | 知識庫深度（TI-KB-DEPTH，D-53）；AB-9 的判定（DA 的再判定，第 14.2 節） |
| AB-1 | 只在 R-J2 的另一種讀法下才需要：(b) 若畫面出現出處，就是同一次 Streamlit 執行中可見的 ⑥。依目前的讀法（R-J2），AB-1 的證據仍是 W-LIVE-2 S-B1，W-LIVE-3 不改變它 | AB-1 的其他部分 |
| AB-5 | 不需要（W-LIVE-2 已有）。本項的氣象署取得是另一筆真實回應紀錄，可以被引用，但不是 AB-5 的條件 | — |
| AB-12 | 不提供；W-LIVE-3 之後的文件同步由 TI-J-DOC 承擔，AB-12 再判定（第 14 節） | — |

**判斷 AB-9 成立的最低條件**（給之後的再判定，不是本 record 的判定）：至少一個 (a) 情境或 (b) 的實際執行中，Planner 的文字附加且 `citations` 非空，被引用的 `doc_id` 是該次送出的檢索結果之一，可追溯到 KB-v1 的條目與公開出處；以真實 API 執行、程式等於 B3。

## 7. 依賴與排程（D-38：2026-12-16 為硬期限；D-39：功能截止 12/12；今天 2026-12-05）

| 時點 | 項目 | Owner |
| --- | --- | --- |
| 12/5 | 本 record；Orchestrator 核對（使用者路徑 0、結尾 `Decision:`）並 commit；主 session 依 D-19 採 Q-LIVE3-1 (A) → D-64，記入 run record | DA；Orchestrator；主 session |
| 12/5 起，條件成立就做 | **Phase A'**（第 9.2 節）；Orchestrator 依第 13.2 節核對 | `gov-executor`；Orchestrator |
| **G：目標不晚於 12/7；最後一天 12/11** | **Phase B'**（第 9.3 節），第 1 步到 (b) 結束都在 G 當天（+08:00）。G 可以是 12/5（與 W-LIVE-2 的 F' 同一天也可以，檔名都含 `live3`，不會衝突）。開始第 1 步之前，Orchestrator 確認當天剩餘時間與機器可用時段足以完成到第 5 步（acceptor 告知可用時段是排程，不是授權） | `gov-executor`；Orchestrator |
| G 當天 | Executor 回報後：Orchestrator 記錄支出；**若 (a)、(b) 的 `citations` 全部為空，當天就把 TI-J-RB 送 DA**（不等 audit；(R-b) 若被選，要在 12/12 之前改完程式） | Orchestrator；DA |
| G～G+1 | Independent audit（Claude path，第 13.1 節）；有 finding 時依 R2 處理 | Orchestrator；`gov-primary-reviewer` |
| audit closure 後～12/13 | **TI-J-DOC**：DA derive 單一 Ticket（SPEC-DOC，單 Ticket fast path）→ Executor → audit | DA；Orchestrator |
| 12/14 前 | AB-9、AB-12 的再判定（`decision-20261205-oc1-judgement.md` 的補充） | DA |
| 12/15～12/16 | release gate（合併時的 commit 上 pytest 與私有檔計數）；push、PR #71、Issues 的關閉與 Final Handover 屬 acceptor（RB-1、RB-2） | Orchestrator（紀錄）；acceptor |

- G 晚於 12/11 時不執行，依 `derivation-oc1-remaining.md` §4 R-4、R-5 的原則，AB-9 由 DA 如實再判定（未完成），交 acceptor（`decision-20261205-oc1-judgement.md` §5）。
- 不等任何其他工作：程式等於 B3，沒有已派工、未結案而會修改 `src/`、`app/` 的工作（第 9.1 節核對）。

## 8. 檔案與明確路徑

`../` 是 repo 的上一層。沿用 W-LIVE-2 建立的 repo 外工作區 `../live2-data/`：**既有的檔一律不覆寫、不修改、不刪除、不移動、不改名**；W-LIVE-3 的新檔名一律含 `live3`。

### 8.1 讀取

| 路徑 | 內容 | 性質 | 誰讀、怎麼讀 | 核對（期望值取自 W-LIVE-2 的紀錄） |
| --- | --- | --- | --- | --- |
| `../live2-data/routes/SN-c91d69bf9d.json`、`SN-73512949c4.json`、`SN-eedbf8303f.json`、`SN-6db51cb5d6.json` | 路線快照的複本（公開，OSM／ODbL；含座標） | repo 外 | 產品（設定檔指向）；Executor 只算雜湊，不開啟內容 | `2a8ef69194804a1b5359ed037e8483fabb803e4bfb14957478a5ff5e9084aa8e`、`dde73572c8fde2ccf971ecebb78f38c4968ab59c98881794378565f1c5ba7f0b`、`2f47c29ec49cf3c3a7574922ea7953ee62e3531450655b03348c1853e9d01aef`、`3cb86255597142e45271e49434cf9498c4edbfe13dea86fc5c66b56591626c50`（`derivation-w-live-2.md` §6.1） |
| `../live2-data/towns/town-areas-20261128.json` | 鄉鎮檔的複本 | repo 外 | 同上 | `4cb2270d36d7f09243e1bbd7f26d8a442a1b15248b903f71fea8bb06b05ffb77` |
| `../live2-data/anchors.json` | 錨點檔（公開地標的座標） | repo 外 | 同上 | `1467a8c2e924f3b9eef56cf4c27848600c620516d48c1db335ab580ced2efd2d` |
| `../live2-data/rider-profile.json` | D-24／D-54 的一般值 | repo 外 | 產品；Executor 可讀 | `61806309ce9ae2dbd8f2875e1343f31360157b44ec45618dcafe797c2fa68b74` |
| `../live2-data/config-a0.json` | 設定檔的基底（`planner` null） | repo 外 | Executor 可讀（只含相對路徑） | `82225bb1f26d82b4c85bc7499496706f3ef3d88e6e7929237a998e072a586878` |
| `../live2-data/scripts/` 的 `check_e2key.py`、`check_ready.py`、`build_b_config.py`、`check_ready_b.py`、`run_probe-20261205.py`、`parse_cwa-20261205.py`、`run_a.py`、`step6-20261205.py` | W-LIVE-2 的輔助程式（不含私有資料） | repo 外 | Executor 可讀全文，作為新版本的來源；照用的程式記錄雜湊不變 | `b5aa46371c19d7f6bce891931c3d007336114d882dc089d1729f829dc0c47800`、`cec7803bba7e358031e26ba9b1fd925da436428fccaaf345b11186c020eff763`、`a028b076e44c9da72114212688a9a298c03549b0daf5932f0a8d0d648a30f09f`、`e2fc8f91c8957d5846860eea407065b36b2a7b474694beeb6d3e8ac92d94f5e6`、`801945667a2918259903a640748cd8756530b84dd9a0683e9103004baa12bf89`、`fceb9e7ce8b1a8fbcb92d9478b9a29977da52f67b595d214c45e27f9eea2a513`、`f61c93e6023b699a5a3916c44b650ba74071314a385db092528d6d04ef3abb7a`、`d342eff2f7be551967aae8ec5147e3b154a53d00b727e2294230421f3e04118e`（worklog §10、§13.4、§14.5、§15.4） |
| `src/moto_copilot/kb/content/vocabulary-v1.json`、`kb-v1.json` | VOCAB-v1、KB-v1 | 追蹤中 | 產品（設定檔指向） | `206d559ac84fc81474a96ae523d1485d1bbec3328e8c1be4659147da6ac9ad66`、`02fff4a8654d26d5ff60f1c9705187a92adcc5fdce359f565e2e7a5d57575a1c` |
| **`data/private/profile/`**（`store.json` 與它列出的檔） | `user-01` 保存區 | **私有（RB-7）** | **只由產品程式**（D-57、D-63）；Executor 不列出、不開啟、不 `ls`／`stat`／`test` | `StoreBusy`／`StoreInconsistent` → 停止 |
| `.env`（repo 根目錄） | `ANTHROPIC_API_KEY`、`CWA_API_KEY` | **憑證（RB-3）** | 只由產品的 `load_api_key`（D-43）與 `probe.py` 的 `load_key`（D-14） | Executor 不讀、不列出、不 `cat`／`test` |

上表的期望值都是完整的 SHA-256，取自 `derivation-w-live-2.md` §6.1 與 worklog §7、§10、§13.4、§14.5、§15.4（本 DA 沒有重算）；Executor 以完整值比對。

**不讀、不開啟**：`../live2-data/evidence/a/`、`evidence/b/`（W-LIVE-2 的 PlanResult 與畫面含由配速導出的值，本項不需要）；`../live2-data/` 中 12-04、12-05 的預報快照與暮光終表（不沿用，第 9.3 節）；`../e2-freeze-data/`、`../e2-run-output/`；`data/` 的其他任何路徑；保留行程。

### 8.2 寫入（全部在 repo 外，除非另外寫明；先確認不存在，以「已存在就拒絕」的方式寫）

| 路徑 | 內容 | 階段 |
| --- | --- | --- |
| `../live2-data/scripts/*live3*.py` | 本項的輔助程式（第 9.2、9.3 節）；每個的 SHA-256 與「由哪個舊程式、改了哪些常數或段落」記入 worklog | A'、B' |
| `../live2-data/logs/live3-*` | 各步驟的標準輸出與錯誤（UTF-8；`python -I` 時加 `-X utf8`，W-LIVE-2 C-8 的教訓）；不含座標、金鑰、由配速導出的值 | A'、B' |
| `../cwa-probe-raw/live3-<G>/` | 氣象署 3 個原始回應（`probe.py` 寫出；執行前建立為空資料夾） | B' |
| `experiments/cwa_probe/results/probe-<G>-live3.json` | **進 git**：`probe.py` 的結構摘要（不含授權碼、不含預報值） | B' |
| `../live2-data/forecast/live3-forecast-<G>-F-D0047-021-023.json` | `moto-forecast-snapshot/1` | B' |
| `../live2-data/dusk/live3-dusk-<G>.json` | `moto-dusk-table/1` | B' |
| `../live2-data/config-live3-ready-<G>.json` | `config-a0.json` 加上 G 的預報與暮光終路徑，`planner` null | B' |
| `../live2-data/config-live3-a-<G>.json`、`config-live3-b-<G>.json` | 同上，`planner` 為 `{"cap_usd": C_a 或 C_b, "reference": "docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md"}`（D-63 所在的紀錄） | B' |
| `../live2-data/evidence/live3-a-<G>/` | (a) 每個情境的 PlanResult JSON、一行摘要（outcome）、`usage()` 的最後輸出 | B' |
| `../live2-data/evidence/live3-b-<G>/` | (b) 的畫面擷取或頁面文字、Streamlit 伺服器的標準輸出與錯誤 | B' |
| `docs/governance/records/worklog/<開始日>-live3.md` | **進 git**：worklog（第 12 節的內容限制） | A'、B' |

`<G>` 寫成 `YYYYMMDD`。**不寫入** `data/` 的任何路徑；不修改任何追蹤中的檔（上表兩個進 git 的新檔除外）。

## 9. 執行契約

### 9.1 Phase 0：Orchestrator 的派工前核對（記入 run record）

- HEAD 的程式等於 B3：`git diff --quiet 9fefbb7 HEAD -- src app tests experiments pyproject.toml .streamlit` exit 0（Phase B' 第 1 步之後 `experiments/cwa_probe/results/` 會多一個檔，之後的核對排除該路徑）。
- `git status --porcelain -- src app .streamlit` 是空的；私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 是 0。
- 沒有已派工、未結案而會修改 `src/`、`app/` 的工作；Phase B' 期間也不派。
- Phase B' 之前：Q-LIVE3-1 的 D-19 採用已記錄（D-64）；Phase A' 已依第 13.2 節核對。

### 9.2 Phase A'（不連網、不花錢；主 checkout）

1. 前置：記錄 HEAD、`src` 與 `app` 的 tree；私有檔計數 0；`git -C ../live2-data rev-parse --show-toplevel` 必須失敗（工作區不在任何 git repository 之內）。**不 `cd` 進任何資料夾**；任何路徑或 `cd` 失敗就停止。
2. 以程式算第 8.1 節列出的每個檔的 SHA-256（不開啟快照、鄉鎮檔與錨點檔的內容，只讀位元組算雜湊），全部等於期望值；任一不符就停止。另記錄 `../live2-data/` 的檔案數（不列出 `evidence/` 的內容）。
3. **TI-CONF-E2KEY 重跑**：主 checkout 以照用的 `check_e2key.py`（socket 封鎖）執行；R1 `RS-c91d69bf9d`、R2 `RS-73512949c4`、R3 `RS-eedbf8303f`、R4 `RS-6db51cb5d6` 必須全部成立；`routes/` 執行前後相同。
4. **就緒**：照用的 `check_ready.py`（socket 封鎖、`load_backend` 不傳 `env_file`、不讀 `.env`）以 `config-a0.json` 執行，`readiness()` 必須**恰好**是 `('planner', 'sources', 'rule3')`；`pace` 版本 `user-01`；知識庫 10 個條目。
5. **準備 Phase B' 的輔助程式**（只寫新檔）：
   - `run_probe-live3.py`、`parse_cwa-live3.py`：由 `run_probe-20261205.py`、`parse_cwa-20261205.py` 只改日期、路徑與檔名（第 8.2 節的新名稱；G 以參數傳入較佳），其餘逐字相同；保留「輸出已存在就停止」。
   - `run_a3.py`：由 `run_a.py` 改成第 5.3 節的 S-C1～S-C3（行程描述、規劃日期 G+9／G+2、時間窗、型態），輸出到 `evidence/live3-a-<G>/`；保留直通的觀察器與「名稱解析只允許 `api.anthropic.com`」的安全網（audit R1 §3.2 (i)、(ii)）；其他規定照 `derivation-w-live-2.md` §7.3 第 4 步。
   - `step6-live3.py`：由 `step6-20261205.py` 改成本項的路徑，並加入第 9.3 節第 6 步的對照。
   - worklog 記錄每個新程式的 SHA-256 與差異的摘要。
6. **零支出 dry run**（建議）：`run_a3.py` 在 socket 全部封鎖、佔位金鑰、`client_factory` 一律丟出例外的包裝下執行一次，確認 S-C1 在 UNDERSTAND 停止、`usage()` 全為 0。**包裝程式存成 `../live2-data/scripts/dryrun-live3.py` 並記錄 SHA-256**（W-LIVE-2 audit F-3 的教訓）；它的輸出只是自我核對，不是 evidence。
7. 寫 worklog（Phase A'），回報。

### 9.3 Phase B'（同一天 G，+08:00；主 checkout）

0. 前置：記錄 HEAD；第 9.1 節的條件；`src`、`app` tree 與 Phase A' 相同（不同時先重跑第 9.2 節第 3、4 步）。環境中是否已有 `ANTHROPIC_API_KEY` 只看「是否存在」，不讀值（D-43 的規則；存在時記錄「產品使用環境中的值」）。
1. **氣象署（Q-LIVE3-1／D-64）**：記錄 T0（整秒，+08:00）；建立空的 `../cwa-probe-raw/live3-<G>/`；在 repo 根目錄、前景執行一次（或以 `run_probe-live3.py` 用參數清單呼叫，避免中文經 shell 轉碼）：

   ```bash
   PYTHONPATH=src .venv/Scripts/python.exe experiments/cwa_probe/probe.py --key-env-name CWA_API_KEY \
     --request 'F-D0047-021;ElementName=3小時降雨機率' \
     --request 'F-D0047-023;ElementName=12小時降雨機率' \
     --request 'A-B0062-001;Date=<G+1>' \
     --raw-dir "../cwa-probe-raw/live3-<G>" \
     --summary-out experiments/cwa_probe/results/probe-<G>-live3.json
   ```

   合計 3 個請求、各一次、不重試；只連 `opendata.cwa.gov.tw`；exit code 不是 0 就停止。
2. **離線解析**（`parse_cwa-live3.py`，socket 封鎖）：寫出第 8.2 節的預報快照與暮光終表（`fetched_at` ＝ T0）。核對並記錄：`level` 是 `township`；3 小時資料涵蓋 **G+2 的 06:00～21:00**（S-C2 需要；不成立就停止）；預報**不涵蓋** G+9 的 06:00～21:00（預期；若涵蓋，不停止，照實記錄，S-C1、S-C3 照常執行，之後的判讀以實際的原因代碼為準）；暮光終表的日期只有 G+1（預期；若含 G+2 或 G+9，不停止，照實記錄）。授權碼掃描（`probe.load_key`，只輸出命中次數）涵蓋摘要、快照、暮光終表與 `logs/live3-*`。
3. **就緒（不花錢）**：寫 `config-live3-ready-<G>.json`（照用 `build_b_config.py` 或只改常數的新版本）；`check_ready_b.py`（socket 封鎖、不傳 `env_file`）的 `readiness()` 必須恰好是 `('planner',)`。
4. **(a) 程式行程 1（付費）**：寫 `config-live3-a-<G>.json`（`cap_usd` ＝ C_a，第 10 節）。**寫完後停止並回報該檔的 SHA-256 與 `planner` 的兩個值，等 Orchestrator 核對確認後才執行**（第 13.2 節）。之後在 repo 根目錄：

   ```bash
   PYTHONPATH=src .venv/Scripts/python.exe ../live2-data/scripts/run_a3.py --config ../live2-data/config-live3-a-<G>.json --out ../live2-data/evidence/live3-a-<G>
   ```

   `run_a3.py` 的內容限於 `derivation-w-live-2.md` §7.3 第 4 步的規定：`load_backend(config, env_file=ENTRY_ENV_FILE)`；`readiness()` 不是空的就結束；依序 S-C1、S-C2、S-C3，每個以 `product/__main__.py` `_run` 的同一方式組成 `PlanForm`（`target_gpx_ref`、`target_gpx_turnaround_km` 都是 None，`data_mode` `snapshot`）、`backend.new_context(request_id=<uuid4>, now=backend.now())`、`planner.run.start_plan(form, ctx)`；PlanResult 先以 `plan.validate_plan_response` 核對再寫出；每個情境之後輸出一行：情境代號、規劃日期、結果類別、推薦候選的計畫狀態與規則 1～4 的原因代碼（或路線錯誤代碼）、`planner_text_status`、`citations` 的 `doc_id` 清單、`backend.usage()` 的計數與估計金額。`PlannerUnavailable`、`PreparationFailed`、例外，或 `api_error`、`privacy_block`、`model_mismatch`、`budget` → 不執行其餘情境，也不執行 (b)。不印行程描述以外的輸入、座標、金鑰或由配速導出的值；不使用 `logging`。
5. **(b) 程式行程 2（付費）**：依第 9.4 節選出 S-D 的表單。寫 `config-live3-b-<G>.json`（`cap_usd` ＝ C_b）；**寫完後停止並回報，等 Orchestrator 核對 C_b 後才啟動**。啟動：

   ```bash
   STREAMLIT_BROWSER_GATHER_USAGE_STATS=false PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py \
     --server.headless true --server.address localhost --server.port <未使用的連接埠> --browser.gatherUsageStats false \
     -- --config ../live2-data/config-live3-b-<G>.json
   ```

   伺服器的標準輸出與錯誤導到 `evidence/live3-b-<G>/`。**瀏覽器由 Executor 操作**：與 W-LIVE-2 Phase B (b) 相同，以 desktop app 的內建瀏覽器工具（worklog §15.2 第 5 步：`mcp__Claude_Browser__*`）只開啟 `http://localhost:<port>`。核對頁面沒有 TX-APP-NOT-READY；FI-6（目標路線 GPX 路徑）保持空白；**不按「更新 Profile」、不上傳任何檔**。

   **Snapshot Mode 的開關**（SPEC-CONF phase acceptance §6.1 全文的要求）：CONF-7 結案之後正式入口的 Snapshot Mode 開關可以切換，而且**預設是關閉的**；**在按「規劃」之前把開關開啟，確認它是開啟的，並在擷取中記錄**。開關關閉時按「規劃」，產品會以 `live` 向 FOSSGIS e.V. 的公開 Valhalla 服務送出真實的路線請求，帶出被引用地標與出發錨點的座標；目前沒有任何 work item 被授權這樣做（TI-CONF-LIVE-RUN、CL-CONF-18）。若發現已在開關關閉時按了「規劃」，停止，不重試，如實記錄並回報 DA。

   依 S-D 填表（日期、最早出發、最晚抵達、油量 100、行程型態、行程描述逐字）並按「規劃」**一次**；出現追問就結束（第 5.3 節）。結果出來後擷取（或以唯讀的 JavaScript 取得頁面文字）：按「規劃」前的表單與開關、路線確認區塊（「資料快照」、OSM 出處）、天氣表與 TX-CONF-HORIZON、規則 1～5 與計畫狀態、**Planner 的說明與「出處」區塊**、來源證據表。結束後停止伺服器並確認行程已終止，關閉分頁。瀏覽器工具不可用時見第 11 節第 9 項。
6. **離線整理**（`step6-live3.py`，socket 封鎖）：
   - 從磁碟重讀每個 PlanResult，再以 `validate_plan_response` 核對；
   - 以推薦候選與 `route` 重算 `query_terms` 與 `search(kb, terms, limit=3)`，記錄被檢索的 `doc_id`（取不到所需欄位時寫 NOT VERIFIED，不推測）；
   - `citations` 的每個 `doc_id` 必須在重算的檢索結果之中，對照 KB-v1 的 `title`、`locator`、`source.url`；
   - 對每個被引用的條目，在 `explanation.planner_text` 中找出使用該摘要內容的句子：記錄句子的序號與字元位置（Unicode code point 的起訖），以及「對應的是摘要的哪一部分」的描述（第 12.1 節）；判斷由 Executor 照實寫出，作為待驗證的主張，交 audit；
   - (b)：每個畫面檔或頁面文字檔的 SHA-256；畫面上「出處」區塊的條目標題與位置（公開的 KB-v1 內容）；
   - 金鑰掃描（Anthropic 金鑰只由產品的 `load_api_key(ENTRY_ENV_FILE)` 取得、氣象署授權碼只由 `probe.load_key` 取得，只輸出命中次數）涵蓋 W-LIVE-3 的全部新檔與 worklog。
7. 寫 worklog（Phase B'），**worklog 定稿後再以 `step6-live3.py --scan-only <worklog>` 掃描一次，命中數寫入 worklog 或回報**（W-LIVE-2 audit F-4 的教訓）；在本機 commit worklog 與 `probe-<G>-live3.json`（SA-1；只含這兩個路徑；不 push），回報。

### 9.4 (b) 的情境選擇規則（事先寫定，Executor 不得另選）

1. (a) 中有 `citations` 非空的情境時：**S-C2 有引用就用 S-C2**（規則 3 以真實預報判定，畫面同時有逐段降雨機率，對 R-J2 的另一種讀法較完整）；否則用 S-C1、S-C3 中第一個有引用的。
2. (a) 全部沒有引用時：用 **S-C1**（第 5.4 節推算中與說明主題最一致的設計）。
3. (a) 因第 9.3 節第 4 步的停止條件中斷時：不執行 (b)。

### 9.5 中斷的規則

- 第 1 步之後、第 4 步之前中斷：停止；不在之後的日子沿用 G 的快照。Q-LIVE3-1 (A) 允許在之後的一天 G'（不晚於 12/11）**再執行一次**同樣的第 0～7 步（新的 `../cwa-probe-raw/live3-<G'>/`、`probe-<G'>-live3.json` 與 `<G'>` 的新檔名；G 的檔保留為「已執行、未被任何規劃使用、被取代的嘗試」，它的摘要也進 git，不刪除）。再中斷就停止並回報 DA。
- 第 4 步開始之後中斷：不開始新的付費行程；已執行的部分依第 10 節計入；回報 DA。
- 任何重新開始都需要 Orchestrator 先確認當天時段足以完成到第 5 步。

## 10. 支出（D-63；計入方法同 `derivation-w-live-2.md` §8）

| 項目 | 規則與數值 |
| --- | --- |
| 可用額度 | W-LIVE-2 子額度 US$3.00 的剩餘 **US$0.555834**（已計入 US$2.444166，事件 430）；整體已計入 US$5.224340（D-1 的 US$30 之內，剩 US$24.775660） |
| (a) 的上限 | C_a ＝ min(2.40, 3.00 − 2.444166, 30.00 − 5.224340) ＝ **US$0.555834**，寫入 `config-live3-a-<G>.json` |
| (a) 的計入 | a ＝ `run_a3.py` 最後一次輸出的 `usage()` 估計金額（依 token 數與 `budget.py` 的價格表，不是帳單） |
| (b) 的上限 | C_b ＝ min(2.40, 0.555834 − a, 24.775660 − a) ＝ **0.555834 − a**；**C_b < US$0.30 時不執行 (b)**，回報 DA。下限的理由：一次規劃最多 4 次呼叫（UNDERSTAND 1、REPLAN ≤ 2、EXPLAIN 1；RN-3），每次呼叫前以最壞情況（輸出 4,096 tokens ≈ US$0.041 加上輸入）檢查；US$0.30 是保守的下限，不是精確計算 |
| (b) 的計入 | 頁面不顯示 `usage()`，所以 **(b) 一律以 C_b 全額計入**（上界，不是估計值也不是帳單） |
| 預估 | W-LIVE-2 的實測每次規劃約 US$0.015（兩次呼叫），(a) 三個情境預估 US$0.1 以下；但 (b) 以上限計入，所以執行 (b) 時帳面上子額度的計入恰好達到 US$3.00，整體計入 US$5.780174 |
| 停止 | 程式上限由 `SpendLedger` 在每次呼叫前以最壞情況檢查；`budget` 的停止不重試、不繞過。Orchestrator 在 run record 記錄 a、C_b 與累計 |
| 次數 | (a) 3 個情境、(b) 1 次規劃（D-63）；之外的任何真實呼叫都不在授權內；零支出 dry run 不送任何請求，不計次數 |

acceptor 若之後提供 Anthropic 主控台的實際金額，可以記在 run record 作對照，不取代本規則（NV-L7）。

## 11. 停止條件

任何一項成立：停止受影響的步驟，**先回報，不另外做診斷性的讀取或請求**，route 至派工者；需要時 Orchestrator 轉 DA。

1. `cd`、路徑或任何指令失敗；`../live2-data/` 在 git repository 之內；`../cwa-probe-raw/live3-<G>/` 已存在且不是空的；第 8.2 節的任何新檔已存在。
2. 私有檔計數不是 0；任何輸出、檔或 worklog 中出現金鑰（掃描命中）、座標、GPX 檔名、`data/` 之下的檔名、行程代號或由配速導出的值。
3. 第 8.1 節任一 SHA-256 不符。
4. TI-CONF-E2KEY：四條路線任一沒有得到期望的 `route_id`。不修改錨點、不送路線請求；交 DA。
5. 就緒不是期望的值（Phase A' 恰好 `('planner', 'sources', 'rule3')`；Phase B' 第 3 步恰好 `('planner',)`；第 4 步的 `readiness()` 不是空的；(b) 的頁面顯示不就緒）；`StoreBusy`、`StoreInconsistent`。
6. `probe.py` 的 exit code 不是 0；解析失敗；預報不是 `township`；3 小時資料不涵蓋 G+2 的 06:00～21:00。不重新取得；交 DA。
7. 第 9.1 節的條件不成立；主 checkout 的 `src/`、`app/`、`.streamlit/` 有未 commit 的修改；Orchestrator 沒有確認 C_a 或 C_b。
8. 支出或次數達到第 10 節的界限；C_b < US$0.30；`budget` 停止；`api_error`、`privacy_block`、`model_mismatch`、`unexpected_stop`、`PlannerUnavailable`、`PreparationFailed` 或任何例外（記錄類別，不重試）。
9. (b)：Snapshot Mode 開關在按「規劃」之前不是開啟的；需要操作 `localhost` 以外的頁面；**瀏覽器工具對 Executor 不可用**——不以 AppTest 或其他方式代替 (b)，回報後由 Orchestrator 決定（例如由 Orchestrator 以自己的內建瀏覽器操作、Executor 記錄，或 acceptor 親自操作），記入 worklog。
10. 任何需要讀取第 8.1 節以外的私有路徑或 `.env` 的情形。

**不是停止條件**（照實記錄、照常繼續）：`citations` 為空；`planner_text_status` 是 `rejected` 或 `not_generated`；某情境是 `infeasible`；預報意外涵蓋 G+9 或暮光終表意外含其他日期；推薦候選的原因代碼與第 5.4 節的推算不同。

## 12. 紀錄：什麼進 git、什麼不進

### 12.1 進 git（worklog 與 `experiments/cwa_probe/results/probe-<G>-live3.json`）

HEAD 與 `src`、`app` 的 tree；指令（路徑以 repo 相對或 `../` 的形式，不含 OS 使用者名稱）；輔助程式的 SHA-256 與差異摘要；第 8.1 節的雜湊核對結果；四條路線的 `route_id` 與成立／不成立；就緒的代號清單；`pace_version`（`user-01`）；氣象署：資料集代碼、請求數、HTTP 狀態、回應的大小與 SHA-256、預報的 `level`、涵蓋時段的起訖（這是氣象署的公開資料，不是由配速導出）、地點與時段的計數、暮光終表的縣市數與日期；各情境：代號、規劃日期、結果類別、候選的總數、推薦候選的計畫狀態、規則 1～5 的 PASS／FAIL／UNKNOWN 與原因代碼、Evidence 的代號與 `source_type`、`planner_text_status`、`explanation.citations` 的 `doc_id`、KB-v1 的 `title`、`locator` 與出處網址（KB-v1 是公開的出處）、重算的被檢索 `doc_id`；**每個引用在 Planner 文字中的位置**：句子的序號、字元位置的起訖、與「使用了摘要的哪個內容」的文字描述（例如「說明暮光終資料無法取得的那一句，用了民用暮光終的定義」）——描述不得含任何時刻、分鐘、距離或其他數值；token 計數與估計金額；evidence 檔的 SHA-256；①～⑧ 的對照；NOT VERIFIED 與停止的原因；兩種金鑰掃描的命中數。

**Planner 文字原文不進 git**（它可能含由配速導出的時刻與餘裕）。例外：可以引用一段**不含任何數字**的片段（ASCII 與全形數字、中文數字 〇零一二兩三四五六七八九十百千、「點」與「:」都不得出現），最多 40 字，且只能是被引用摘要所對應的那一句的一部分；是否符合由程式核對，核對結果記入 worklog。

### 12.2 不進 git、不進 log 或文件

D-57 原文（acceptor 親自回答；D-63 沿用其路徑與處理）：

> 確認產品程式在 Phase A 的就緒核對與 Phase B 的規劃中讀取 `data/private/profile/`（`store.json` 與它列出的配速表、路段表與 16 趟配速行程的 GPX；Agent 不列出、不開啟、不寫入、不上傳、不按「更新 Profile」；`data/` 的其他路徑一律不讀）；PlanResult、畫面擷取、頁面文字與伺服器輸出都留在 repo 外的 `../live2-data/evidence/`（不進 git），Reviewer 可以唯讀該資料夾；git 只收 worklog（計數、狀態、規則結果、來源類別、出處的 `doc_id` 與公開網址、token 數與估計金額、檔案雜湊）與氣象署的結構摘要

`derivation-w-live-2.md` §10 原文（「不進 git、不進 log 或文件」的清單）：

> - 任何金鑰或它的片段；`.env` 的任何內容。
> - 座標、折線、地標位置（錨點檔、快照、PlanResult 的 waypoints 與路線）；原始的氣象署回應（公開資料，但依 D-18 的前例留在 repo 外）。
> - `data/private/profile/` 的任何內容或由它導出的數值：配速表與類別門檻、行程代號、檔名、雜湊、涵蓋度摘要的數字、**ETA 與各路段的時刻**（由騎士的配速算出）。
> - PlanResult JSON、畫面擷取、頁面文字、Streamlit 的伺服器輸出（留在 `../live2-data/evidence/`；Q-LIVE-1 (B) 時，只有 (b) 的結果畫面擷取可以依 (B) 的範圍進 git）。
> - 送往 Anthropic 的請求與回應的內容；行程描述以外的使用者輸入路徑（FI-6 保持空白，CL-CONF-12）。

（D-57 選的是 (A)，所以 (B) 的例外不適用：**沒有任何畫面擷取進 git**。）

**明確的規則（W-LIVE-2 audit F-1 的原因）：never write pace-derived values (ETA, clock times, margins, pace, coverage numbers, coordinates, trip codes) into git**——不得把由配速導出的任何值寫進 git：典型與保守的抵達時間、最晚可行出發、推薦候選的出發時刻、各路段的時刻、時間餘裕、配速、涵蓋度的數字、座標、行程代號。畫面或 PlanResult 中的這些欄位在 worklog 一律寫「NOT RECORDED（由騎士配速導出，留在 repo 外）」。

### 12.3 用語

`ETA_safe`／保守估計不稱為 P90 或任何百分位數；「高降雨機率提醒」與 ≥70% 的規則不稱為官方警特報；不宣稱個人配速比 Google Maps 準確；折返判斷與其他啟發式規則不描述為已驗證；隱私的說明不宣稱檔案只留在使用者的電腦上（Planner 的輸入會送往 Anthropic，氣象署請求會送往氣象署）；Snapshot Mode 的結果標示「資料快照」，**不寫成 live 或即時的結果**；預報與暮光終寫成「當天取得的快照」；規則 1、3 的 UNKNOWN 寫成「資料未涵蓋該日期／時段」，不寫成「不會下雨」或「天黑前可到」；Rider Profile 寫明「一般的重型機車，不是騎士的車」；W-LIVE-3 不是 E1 Lite 或 E2 的結果；知識庫摘要是公開出處的摘要，不是本專案查證的事實（DD-KB-9）。

## 13. Assurance

### 13.1 高風險類別與 independent audit（Claude path）

`decision-20261117-high-risk-categories.md`：**H-1**（產品讀取金鑰、付費呼叫與上限、`probe.py` 讀授權碼）、**H-2**（產品讀取 `data/private/profile/`；evidence 的去處；送往 Anthropic 與氣象署的內容；worklog 中不得有由配速導出的值）、**H-3**（實際執行的宣稱、`citations` 的如實記錄、情境設計目的的揭露、Snapshot Mode 的標示、NOT RUN／NOT VERIFIED）**涉及**；H-4 不涉及（不修改任何判定的程式）。所以 **Phase B' 結束後必須 independent audit**（Bindings 第 5 節觸發條件），涵蓋 Phase A' 與 Phase B'（含第 9.5 節的任何中斷嘗試）；worklog 不得寫成「依 policy 未要求 audit」。

- **Reviewer**：evidence 與輔助程式在 repo 外；agy 1.5.24 雖已 qualified（`binding-verification.md` 第 24 列；D-62），它的 sandbox 只能讀為該次 audit 建立的 worktree（只含追蹤中的檔），讀不到本項的 evidence。依 `derivation-w-live-2.md` §11.1 的前例與 Bindings 第 3.3 節 (4)，改用 Claude 的 Reviewer path（`gov-primary-reviewer`，fresh context）；原 mapping、替代 mapping 與理由由 Orchestrator 記入 worklog 與 run record。Record：`docs/governance/records/audit/<開始日>-live3-c1-r1.md`（與 worklog 同名）。
- **Reviewer 可以唯讀**：worklog；`probe-<G>-live3.json`；`../live2-data/` 中 W-LIVE-3 的檔（`scripts/*live3*`、`logs/live3-*`、`config-live3-*`、`evidence/live3-*`、`forecast/live3-*`、`dusk/live3-*`），以及第 8.1 節的檔（只算雜湊與讀非地理欄位）；`../cwa-probe-raw/live3-<G>/`（只算雜湊）。**不得**讀 `data/`、`.env`；不得把座標、ETA、時刻、餘裕或涵蓋度的數字寫進 audit record；需要保存區內容才能核對的項目記為 NOT VERIFIED（RB-7）。
- **Audit 至少核對**：第 11 節的停止條件是否被遵守；輔助程式只做第 9.2、9.3 節列出的事（沒有其他網路、沒有讀其他路徑、沒有印出金鑰、座標或由配速導出的值；新程式與舊程式的差異只是第 9.2 節第 5 步所列）；dry run 的包裝程式與雜湊；設定檔的 `cap_usd` 等於第 10 節並在付費前經 Orchestrator 確認；請求數與主機；`check_e2key` 的結果；PlanResult 通過 `validate_plan_response`；**`citations` 的每個 `doc_id` 是否在重算的檢索結果中、是否對應 KB-v1 的條目與出處、Executor 所寫的「引用位置」是否確實是使用該摘要內容的句子**（讀 repo 外的 PlanResult 的非地理欄位）；`citations` 為空時是否照實記錄；情境是否與第 5.3 節逐字相同、是否三個都執行（或依停止條件中斷）、(b) 的情境是否依第 9.4 節選出；Snapshot Mode 開關的擷取；worklog 與 evidence 的掃描（金鑰、座標、由配速導出的值）；用語。

### 13.2 Orchestrator 的核對（不是 audit）

- **Phase A' 之後**：worklog 只有第 12 節允許的內容（使用者路徑 0、座標樣式 0、時刻樣式只出現在氣象署的涵蓋時段與規劃日期）；第 8.1 節雜湊全部相符；四條路線成立；就緒等於期望；`git status` 沒有 `data/` 路徑；私有檔計數 0。
- **Phase B' 之前**：第 9.1 節；D-64 已記錄；當天時段足夠。
- **(a) 之前**：讀 `config-live3-a-<G>.json` 的 `planner`：`cap_usd` ＝ 0.555834、`reference` 是 D-63 所在的紀錄；記錄 SHA-256。
- **(b) 之前**：以 (a) 的計入值 a 算 C_b ＝ 0.555834 − a；核對 `config-live3-b-<G>.json` 的 `cap_usd` 等於它且 ≥ 0.30。
- **Phase B' 之後**：把 a、C_b（或「(b) 未執行」）與累計記入 run record；確認 commit 只含 worklog 與 `probe-<G>-live3.json`（中斷時另含被取代的摘要）、首行 en-dash、沒有 Claude 標記；`experiments/cwa_probe/results/` 只多預期的檔；worklog 的使用者路徑 0、金鑰樣式 0；派 audit。`citations` 全部為空時同時把 TI-J-RB 送 DA（第 14.3 節）。

## 14. 之後的工作

### 14.1 TI-J-DOC（文件同步；SPEC-DOC 的單一 Ticket）

- W-LIVE-3 的 audit closure 之後，DA derive 一張 SPEC-DOC 的 Ticket（Formal，單 Ticket fast path；R1 兼作 SIA），內容至少：`DESIGN.md` §11（Results：只寫 W-LIVE-3 真實執行所得——情境的設計目的、規則 1／3 為 UNKNOWN 的原因、是否有引用、引用的出處、支出的計入方法；Snapshot Mode；不是 E1／E2）、§12（Limitations：更新「W-LIVE-2 的 `citations` 都是空的」一列；有引用時仍寫明 W-LIVE-2 的一般行程情境四次都沒有引用、引用與否取決於模型）；`README.md` 的對應處。有引用時，可以引用第 12.1 節允許的不含數字的片段與出處的標題、網址；不放畫面擷取（D-57）。
- 該 Ticket 的 audit 在 repo 內完成，可以由 agy（1.5.24 qualified）擔任；派工前比對 `agy --version` 與 `binding-verification.md` 最後通過的版本（TI-AGY-VERSION）。
- `probe-<G>-live3.json` 新增在 `experiments/` 之下，依 `decision-20261205-spec-doc-v3-phase-acceptance.md` 的條件 AB-12 要再判定；TI-J-DOC 之後的再判定涵蓋它。

### 14.2 AB-9、AB-12 的再判定

DA 以 W-LIVE-3 的 worklog 與 audit closure、TI-J-DOC 的結案，作 `decision-20261205-oc1-judgement.md` 的補充：AB-9 依第 6 節的最低條件判定；AB-12 以新的文件 subject 判定。R-J2 的另一種讀法若被 acceptor 採用，以 (b) 的畫面出處判斷 AB-1。

### 14.3 TI-J-RB：若 W-LIVE-3 仍沒有任何引用

決定點（**本 record 不裁決**）：(R-b) 修改 DD-KB-7 的 EXPLAIN 規則或知識庫（程式或內容檔的變更：使 B3、HR-12 與 AB-1、AB-5、AB-12 的證據都要重來，需要子額度以外的支出（RB-4），而且必須在 12/12 的功能截止前完成）；或 (R-c) 以 AB-9 未完成交付並揭露（acceptor 的 Final Handover 決定）。Orchestrator 在 Executor 回報的當天把它送 DA；DA 另作 decision record，並判斷是否為 E-DA/D1。(R-c) 與任何新支出需要 acceptor。

## 15. NOT VERIFIED（本 record 寫成時）

| # | 項目 | 何時、如何解決 |
| --- | --- | --- |
| NV-L1 | G 當天取得的預報不涵蓋 G+9 的 06:00～21:00、涵蓋 G+2 的 06:00～21:00（依 W-LIVE-2 的涵蓋期間推算） | 第 9.3 節第 2 步 |
| NV-L2 | 暮光終表只有 G+1（依請求形式推算） | 第 9.3 節第 2 步 |
| NV-L3 | 第 5.4 節預期的推薦候選、原因代碼與被檢索條目（由程式推算，沒有執行） | 第 9.3 節第 6 步的重算 |
| NV-L4 | 真實模型在 EXPLAIN 是否回傳非空且合格的 `cited_doc_ids`（W-LIVE-2 四次都沒有） | Phase B' 的實際結果；不可控 |
| NV-L5 | 真實模型的 UNDERSTAND 仍把行程描述解析為 `LM-01`、`LM-02`（W-LIVE-2 四次成立） | Phase B' |
| NV-L6 | Executor 的 subagent 能使用 desktop app 的內建瀏覽器工具（W-LIVE-2 的 Executor 能） | Phase B' 第 5 步；不能時依第 11 節第 9 項 |
| NV-L7 | 實際的帳單金額（只有估計與上界） | 維持 NOT VERIFIED；acceptor 可另外提供 |
| NV-L8 | G+2 的實際降雨機率是否使 S-C2 的全部候選 FAIL | Phase B' |
| NV-L9 | acceptor 的 `.env` 兩行在 G 當天仍有效（D-56 是存在的事實） | Phase B' 的實際結果；失效時 `probe.py` 或產品停止，依第 11 節 |
| NV-L10 | 氣象署的請求次數限制（TI-CWA-LIMIT）；3 個請求不預期觸及 | 維持 NOT VERIFIED |
| NV-L11 | (b) 的 PlanResult、送出的檢索結果與實際支出（UI 不輸出） | 維持 NOT VERIFIED；畫面上的出處照實記錄 |
| NV-L12 | `build_b_config.py`、`check_ready_b.py` 能以參數接受 W-LIVE-3 的檔名（本 DA 沒有讀 repo 外的程式） | Phase A' 第 5 步；不能時另寫只改常數的新版本 |

## 16. 給 acceptor 的問題（D-19 適用）與親自事項

D-19 的適用依 `decision-20261127-acceptor-authorizations.md` §9 第 1～3 項。

**Q-LIVE3-1（W-LIVE-3 的氣象署請求；網路範圍的問題，形式同 Q-LIVE-3／D-55、Q-LIVE-4／D-59；D-19 適用）**

> W-LIVE-3 的規劃需要當天取得的預報快照與暮光終表（正式入口不即時取得，R-1 已依 D-61 放掉）。要怎麼取得？
> - (A) 在 Phase B' 的當天 G（不晚於 12/11），以已審查的 `probe.py` 執行一次、3 個請求：南投縣鄉鎮預報 3 小時（`F-D0047-021`）與 1 週（`F-D0047-023`）、日出日沒（`A-B0062-001`，日期 G+1，回應可能涵蓋全部縣市）；授權碼只由程式從環境或 `.env` 讀 `CWA_API_KEY`、只放 header；只連 `opendata.cwa.gov.tw`；每個請求一次、不重試；原始回應放 repo 外的新資料夾 `../cwa-probe-raw/live3-<G>/`，只有不含授權碼與預報值的結構摘要 `probe-<G>-live3.json` 進 git。若第 1 步之後、付費規劃開始之前中斷，可以在之後的一天 G'（不晚於 12/11）再執行一次同樣的 3 個請求（`live3-<G'>`），先前的取得保留為未使用、被取代的嘗試，不刪除；合計最多兩次、6 個請求 (Recommended)
> - (B) 同 (A)，但只允許一次；中斷時回到 DA 另行提問
> - (C) 不送請求：沿用 W-LIVE-2 在 2026-12-05 取得的預報與暮光終（不是當天取得；12-06 之後的規劃日期沒有暮光終，S-C2 的規則 3 也不再是「當天取得的快照」）

理由：(A) 的成本是 3 個（最多 6 個）免費的公開資料請求，保留「規劃前當天取得」的證據意義，並預先處理 W-LIVE-2 遇過的中斷，不需要再一輪 DA 與提問；(C) 使證據降級，且日期越晚越不可用。

**D-19 的適用**：本題標有建議選項（§9 第 1 項）；不涉及 push／PR／merge、超出子額度的支出（氣象署開放資料不計費，不屬 RB-4）、Bindings 或治理的修改、憑證的取得或輸入、刪除資料（(A) 明定不刪除）（§9 第 2 項）；建議選項不需要 acceptor 提供內容（§9 第 3 項；G 是排程）。所以由主 session 依 D-19 採 (A)，在 run record 記一個事件，並在 `decision-20261127-acceptor-authorizations.md` 追加一列（標為「D-19 委任」，下一個編號，預期是 **D-64**），**之後**才派 Phase B'。**acceptor 可以推翻**。

**已由既有決定涵蓋、不再提問**：支出與次數（D-63）；金鑰的讀取方式（D-43）；`.env` 兩行存在（D-56；有效性由實際結果判定）；產品讀 `data/private/profile/` 與 evidence 的去處（D-57、D-63）；Rider Profile 的值（D-24／D-54 的一般值，沿用同一個檔是本 DA 的實作決定，不需要 acceptor 提供內容）；知識庫維持 KB-v1（D-53）；路線（D-23 的 R1／R2）。

**排程上的確認（不是 authority）**：acceptor 告知 G 當天機器能從第 1 步一直開到第 5 步結束；Orchestrator 以此決定何時開始。

**沒有需要 acceptor 親自回答的問題。**

## 17. Tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| W-LIVE-3 | 本 record 的執行（Phase A'、Phase B'） | `gov-executor`；Orchestrator（派工與第 13.2 節核對） | 12/5 起；G ≤ 12/11 |
| Q-LIVE3-1 | D-19 採用 (A) → D-64，記入 run record 與 acceptor 決定紀錄；acceptor 可以推翻 | 主 session（D-19）；Orchestrator | Phase B' 之前 |
| TI-L3-CAP | (a)、(b) 付費前的 `cap_usd` 核對（W-LIVE-2 F-2 的教訓） | Orchestrator | 第 9.3 節第 4、5 步之前 |
| TI-L3-AUDIT | Claude path 的 independent audit；替代紀錄 | Orchestrator；`gov-primary-reviewer` | Phase B' 之後 |
| TI-J-DOC | 文件同步（第 14.1 節） | DA（derive）；Orchestrator | audit closure 後～12/13 |
| AB-9／AB-12 再判定 | 第 14.2 節 | DA | 12/14 前 |
| TI-J-RB | 全部沒有引用時的決定點（第 14.3 節） | DA；acceptor（(R-c) 與支出） | Executor 回報當天 |
| TI-L3-SCENARIO-DISCLOSE | 情境的設計目的（第 5.2 節）在 worklog 與之後的文件照實寫出（R-L3-1） | Executor；TI-J-DOC | Phase B'；TI-J-DOC |
| TI-AGY-VERSION | 派 agy 前比對版本（既有規則） | Orchestrator | 之後的 agy 派工 |
| R-J2 | acceptor 若讀 AB-1 須含可見的 ⑥，以 (b) 的畫面判斷 | acceptor（可推翻讀法）；DA | 再判定時 |
| R-L3-1 | 第 3 節第 3 項的情境設計讀法 | acceptor（可推翻） | — |
| Release gate | 合併時的 commit 上 pytest 全數通過與私有檔計數 0（Bindings 第 5 節） | Orchestrator（紀錄）；acceptor（RB-1） | 12/15～12/16 |
| RB-1／RB-2 | push、PR #71、Issues 的關閉、Final Handover | acceptor | — |
| NOT VERIFIED | 第 15 節 | 如表 | 如表 |

## 18. 是否改變 accepted 語義；escalation

**不改變。** W-LIVE-3 只執行已接受的程式，依已接受的 AB-9 取得證據；情境、檔案的組裝、(b) 的選擇規則與支出的計入都是 DA 在 D-63 範圍內的實作決定（治理 §5.3 第 2 類）。第 3 節第 3 項（R-L3-1）是 AB-9「合成的 Demo 情境」的讀法，不放寬也不新增條件；C_b 的下限比 D-63 更保守。新的氣象署請求不在任何既有答案的字面範圍內，所以以 Q-LIVE3-1 依 D-19 取得，不由本 DA 自行放行。

**Escalation：沒有。** E-DA/D1 不成立：情境的選擇、(b) 的選擇規則與支出的分配，後果都可以由 AB-9 的文字、D-63 與程式的介面裁決；第 5.5 節的替代設計都有明確的排除理由。是否在仍無引用時修改程式（TI-J-RB）是後果實質不同的設計問題，本 record 不裁決，到決定點時另作 record 並判斷是否為 D1。E-DA/D2 不成立：本 DA 先前沒有對 W-LIVE-3 作過決定；W-LIVE-2 的安排沒有被 FA ruling 或 Reviewer finding 推翻（audit R1 §3.3 判定 `citations` 為空不是 W-LIVE-2 的 finding）。

## 19. 受影響的 work items 與 evidence

- **W-LIVE-3**：本 record 是它的契約（Lightweight；worklog `docs/governance/records/worklog/<開始日>-live3.md`）。
- **W-LIVE-2**：不修改；它的 evidence（`../live2-data/evidence/a/`、`b/`、12-04 與 12-05 的氣象署檔）保留、不開啟、不覆寫；AB-1、AB-5 的證據不受影響（程式不變）。
- **W-OC1-JUDGE**：AB-9、AB-12 的再判定（第 14.2 節）引用 W-LIVE-3 的 worklog 與 audit。
- **SPEC-DOC**：TI-J-DOC（第 14.1 節）。
- **Run record**：Q-LIVE3-1 的 D-19 採用、Phase A'／B' 的派工、TI-L3-CAP 的核對、支出（a、C_b、累計）、Reviewer 的替代紀錄。
- **既有 evidence**：E2 的凍結資料與結果、W-ING-SEED 的保存區（只被產品讀取）不受影響。

## 20. 執行紀錄

- **Bash 無法執行**（嘗試一次，harness 回報 set-up 超過 Windows 的長度限制）。本 DA 只用 Read、Grep、Glob、Write；沒有執行 git、pytest、雜湊或任何程式。第 8.1 節的雜湊全部取自既有紀錄（`derivation-w-live-2.md` §6.1、worklog §6、§7、§10、§13.4、§14.5、§15.4），沒有重新計算；HEAD、`git diff`、pytest 與私有檔計數是派工者證據。
- **讀過**：`decision-20261205-oc1-judgement.md`（全文）；`derivation-w-live-2.md`（全文）；`decision-20261205-live2-phaseb-resume.md`（全文）；`decision-20261205-r1-disposition.md`（第 27～52 行與節標題）；`decision-20261127-acceptor-authorizations.md`（第 24～31、101～117 行，D-1、D-19、D-38、D-39、D-43、D-45、D-53～D-57、D-59～D-61、D-63 列）；`decision-20261204-spec-kb-phase-acceptance.md`（第 118～132 行）；`decision-20261204-spec-conf-phase-acceptance.md`（第 150～159 行）；`derivation-oc1-remaining.md`（R-4、R-5 等以 Grep）；`outcome-contract.md`（AB-5、AB-9、§3.2、§9.1 以 Grep）；worklog `20261204-live2.md`（第 57～146、160～403 行）；audit `20261205-live2-c1-r1.md`（第 1～100 行與 findings 以 Grep）；Bindings（第 87～99、170～207、285～362 行）；run record 事件 399、422～442（第 427、450～470 行）；第 1 節列出的程式與 KB-v1。`derivation-spec-kb.md`、`decision-20261204-spec-conf-phase-acceptance.md` 的其他部分、`audit/20261205-live2-c1-r2.md` 沒有另外讀全文（判定所需的內容已由 judgement record 與 R1 audit 引用）。每一次搜尋都指定 `docs/`、`src/`、`app/` 或 `tests/` 下的路徑。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有從 repo root 搜尋；沒有讀 repo 外的任何路徑（含 `../live2-data/`、`../cwa-probe-raw/`）；沒有執行 `experiments/` 下的腳本、Streamlit、伺服器、網路、API 或 LLM 請求；沒有支出；沒有修改本檔以外的任何檔；沒有 stage 或 commit；沒有派工任何 subagent。本檔不含由配速導出的數值、座標、行程代號或 OS 使用者路徑。

Decision: W-LIVE-3 derived — Lightweight，一個 work item 兩個階段（Phase A'：沿用 repo 外 `../live2-data/` 的雜湊核對、TI-CONF-E2KEY 重跑、就緒、輔助程式準備與零支出 dry run，不連網不花錢；Phase B'：同一天 G（目標 ≤ 12/7，最後 12/11）以 `probe.py` 送 D-55／D-59 形式的 3 個氣象署請求，(a) repo 外啟動程式在 B3 程式上以真實 API 執行 DA 撰寫的 S-C1（R1 來回、G+9）、S-C2（R1 來回、G+2）、S-C3（R2 單向、G+9），(b) Streamlit 正式入口由 Executor 以內建瀏覽器依事先寫定的規則執行一次）；不改程式、測試或文件，`experiments/` 只執行 `probe.py`；W-LIVE-2 的 `citations` 為空是因為檢索只取到解釋已通過規則的條目、而說明要解釋的規則 4 在 KB-v1 沒有條目（DA 推論，不是程式錯誤），所以情境設計成推薦候選的 UNKNOWN 規則（`R3_OUT_OF_COVERAGE`、`R1_DUSK_UNAVAILABLE`）正好有 KB-v1 條目，不保證引用，`citations` 為空照實記錄、不是 BLOCKED；支出 C_a ＝ US$0.555834、C_b ＝ US$0.555834 − a（全額計入，< US$0.30 不執行 (b)），付費前 Orchestrator 核對；evidence 留在 repo 外，git 只收計數、狀態、`doc_id`、公開網址、引用位置的描述、金額與雜湊，不寫入任何由配速導出的值；結束後必須 independent audit（H-1～H-3，Claude Reviewer path）；之後 TI-J-DOC 與 AB-9、AB-12 再判定，全部沒有引用時 TI-J-RB（本 record 不裁決）；Q-LIVE3-1 D-19 適用、建議 (A)（主 session 記為 D-64，acceptor 可推翻），沒有需要 acceptor 親自回答的問題；在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation。
