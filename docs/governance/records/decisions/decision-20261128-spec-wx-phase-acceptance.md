# Decision record — SPEC-WX v1 的 Design Authority phase acceptance

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-spec-wx-phase-acceptance`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md`（事件 249 之後；第 8.1 節；orch-default v2.2 §6、§7 P10） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，blob SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| Spec | **SPEC-WX v1**：`derivation-spec-wx.md`（第 1～14 節；第 15 節 CL-WX-1～CL-WX-16；第 16 節 SWX-AC7～AC14、第 9 節的兩處讀法、已知不涵蓋與 SIA 的 D1～D9）。SPEC-E2 v2＝SPEC-E2 v1＋第 6.5 節 WX-5（第 4 節第 5 項） |
| Tickets | #64（WX-1）、#65（WX-2）、#66（WX-3）、#67（WX-4，含 CL-WX-14 的範圍擴大）、#68（WX-5）。Issue 內文的建立雜湊在 run record 第 4 節；本 DA 沒有呼叫 GitHub |
| Lightweight 的 work items | W-RTE-TOWN-FETCH（事件 171）、W-RTE-TOWN-CONVERT（audit PASS，事件 218） |
| 受審狀態 | SIA 的 subject `157e4346dfe685a863c657d24ae12af795587268`；本 record 寫作時 HEAD `62e96e2`。`git diff --name-only 157e434 HEAD -- src experiments tests app` 是空的（subject 之後沒有程式或測試的變更） |
| **結論** | **接受（ACCEPT）SPEC-WX v1 的 phase acceptance**，限第 4 節的分配範圍與第 5～7 節的限制；**沒有附加條件**。引用的 SIA closure 是 `audit/spec-SPEC-WX-c1-r1.md`（agy，cycle 1 R1，`Verdict: PASS`；blocking 0、non-blocking 1 已處理）。SWX-AC1～AC14 Covered（合成資料與已追蹤紀錄的範圍）。AB-5、AB-7、AB-10、AB-11、AB-13 **不記為 PASS**。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不是 release authorization |

## 1. 問題

SPEC-WX 的五張 Ticket 與兩個 Lightweight 項目都已結案、Spec Integration Audit 判 `Verdict: PASS` 之後，SPEC-WX 能否作 phase acceptance；接受的範圍與限制；哪些項目仍是 NOT VERIFIED；對 E2 第二階段（E2D-2、W-E2-DATA-RUN、W-E2-BANK、W-E2-FREEZE）的影響。

## 2. 裁決

**接受，沒有附加條件。** 理由：

1. **SIA 已 closure。** `audit/spec-SPEC-WX-c1-r1.md` 以 SWX-AC1～AC14 為範圍（第 16 節的指示），治理 §4.7 的五個範圍與 D1～D9 逐項 PASS，第 16.3 節的項目沒有記為涵蓋；最後一行 `Verdict: PASS`。唯一的 finding SIA-WX-01（Low，run record 第 5 節第 22 列）已由 Orchestrator 在事件 249 修正（`62e96e2`）。R1 PASS 即 Reviewer closure。
2. **五張 Ticket 都依 orch-default §7 P1～P8 結案**（run record §8.1），含 #67 的 correction（CL-WX-14）；每個 routing signal 都有 CL（CL-WX-1～CL-WX-16）。兩個 Lightweight 項目都已完成，W-RTE-TOWN-CONVERT 經 audit PASS。
3. **跨 Ticket 的不變條件成立**（第 3.3 節本 DA 的核對）：FM-6 與 E1 的凍結不變；R-S1 的五個檔自 `7519dff` 起不變；`7519dff..157e434` 中 `sources/` 以外的 EF-6 差異都對應到 WX-1～WX-5（第 3.3 節的清單）；R-S9 的比較由 SIA 在 `7519dff` 與 subject 之間執行（SWX-AC13）；私有資料的追蹤數 0。
4. **未決的 design ambiguity：沒有。** SIA 沒有提出 routing signal。
5. **未結的 tracked items 都有 owner**（第 6 節），沒有一項是 SWX-AC 的未完成部分。
6. **Reviewer path。** Ticket 的 R1 與 Lightweight 的 audit 由 agy；SIA 由 agy。Executor 都是 `claude-opus-5-5`／`high`。本 record 不主張 model diversity。
7. **不需要 escalation**；phase acceptance 不需要 acceptor。

## 3. P10 的核對

### 3.1 所引用的 Spec Integration Audit closure record

| 項目 | 內容 |
| --- | --- |
| Closure record | `docs/governance/records/audit/spec-SPEC-WX-c1-r1.md`（commit `c0347d6`）；156 行；最後一行 `Verdict: PASS` |
| SHA-256 | `0edc443acaa88e567c9a7e1275fc7d1b3df86f02119dfc6d0155e2354724cd6c`（本 DA 以 `git show HEAD:<path> \| sha256sum` 重算，等於派工所記） |
| Subject | `157e434`，BASE `7519dff` |
| SIA 的 NOT VERIFIED | (1) D6 的 repo 外原始檔的雜湊——本 DA 補足（第 3.3 節）；(2) D8 的完整套件——派工者的 `ptwx`（`157e434`，`15785 passed`）；(3) 第 16.3 節的項目——照原樣保留（第 5 節） |

### 3.2 Ticket 與 Lightweight 項目的 closure

| 項目 | 結果 |
| --- | --- |
| #64 WX-1、#65 WX-2、#66 WX-3、#67 WX-4、#68 WX-5 | run record §8.1 的 P1～P8 都成立（#67 含 correction cycle） |
| W-RTE-TOWN-FETCH | 完成（事件 171；Lightweight，依契約不需要 audit） |
| W-RTE-TOWN-CONVERT | audit PASS（事件 218）；CL-WX-1 (4) 被忽略那一組的頂點對應失敗 0（所以 TI-WX-LAYER 不需要） |

### 3.3 本 DA 在 HEAD `62e96e2` 親自執行的檢查

| 檢查 | 結果 |
| --- | --- |
| `git diff --name-only 157e434 HEAD -- src experiments tests app` | 空的 |
| `git diff --quiet 7519dff HEAD -- experiments/e2/prompts.py src/moto_copilot/planner/llm/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py experiments/e2/manifest.py` | exit 0（R-S1） |
| `git diff --quiet 774dfcc HEAD -- experiments/freeze experiments/e1_lite/ANALYSIS_PLAN.md` | exit 0 |
| `git diff --name-only 7519dff 157e434 -- src/moto_copilot experiments/e2`（`sources/` 以外；`sources/` 屬 SPEC-SRC，已在它的 phase acceptance 核對） | `experiments/e2/bank.py`、`run_e2.py`、`runner.py`、`tools.py`（WX-5）；`plan/schema.py`、`tables.py`、`texts.py`、`validate.py`、`planner/run.py`、`validator/results.py`（WX-3）；`planner/types.py`、`planner/evaluate.py`（WX-3 與 #67 的 CL-WX-14）；`planner/weather.py`、`planner/rule3_provider.py`（WX-4）；`routes/towns.py`（WX-1）；`routes/boundary_import.py`（WX-2）；另有 `experiments/e2/bank/E2-VOCAB-v1.json`（W-E2-VOCAB，`.json`，不在 EF-6）。全部對應到已結案的 Ticket（R-S2） |
| **D6 的補足**：repo 外公開檔的 SHA-256（只算雜湊，沒有讀出內容） | `../src-boundary-raw/town-boundary-7441.zip` `c5dc6c0f9a8cc1aad6758a0a6fb81b203718b37f42c5aa8e684262ca24a7d9dd`、`../src-boundary-raw/town-areas-20261128.json` `4cb2270d36d7f09243e1bbd7f26d8a442a1b15248b903f71fea8bb06b05ffb77`——都等於 W-RTE-TOWN-FETCH、W-RTE-TOWN-CONVERT 的 worklog 所記的值 |
| `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` | 0 |

pytest：本 DA 沒有另外執行；依派工者的 `ptwx`（HEAD `157e434`，`15785 passed`）與 subject 之後沒有程式或測試的變更（上表第一列）。

## 4. 分配到的 AB 部分與狀態

| AB | 本 Spec 的部分 | 狀態 |
| --- | --- | --- |
| AB-5 | 依抵達時段查鄉鎮預報的產品判定與逐段天氣（WX-3、WX-4）；暮光終的縣市（CL-WX-5） | 本 Spec 的部分完成（合成資料）；**AB-5 不記為 PASS**（真實預報的端到端使用屬 W-E2-WX 與介面） |
| AB-7 | 規則 3 的產品判定與原因代碼（WX-3、WX-4）；`validator` 不匯入 `planner` | 本 Spec 的部分完成；**AB-7 不記為 PASS**（其他規則與整體屬其他 Spec） |
| AB-10 | NFR2（座標不進輸出與模型）、NFR4（UNKNOWN 不補值）、NFR5（模擬預報的標示） | 合成資料的範圍內成立；**不記為 PASS** |
| AB-11 | A3 的規則 3 提供者與 A2 的 T7（WX-5，SPEC-E2 v2） | 程式完成；**AB-11 不記為 PASS**（題庫與凍結屬第二階段） |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance | 本 Spec 的部分完成；**AB-13 不記為 PASS** |

## 5. NOT VERIFIED、BLOCKED（照原樣帶到之後）

- **第 16.3 節的全部項目**：E2 的真實資料結果（W-E2-WX、W-E2-DATA-RUN、W-E2-TOWN-RUN、W-E2-BANK、W-E2-FREEZE）與 CL-S2-8、CL-S2-9 的第二階段核對；產品的真實端到端判定、Live Mode、介面的天氣顯示與接線（TI-WX-APP、W-APP-WX）；AB-1、AB-5 的 PASS；補點 100 m、最近鄉鎮 200 m、邊界 1 m 沒有驗證；鄉鎮代號與 `Geocode` 的對應只在南投縣核對（臺中市、嘉義縣、嘉義市在 W-E2-WX）；TI-WX-GIT；真實檔上的耗時（TI-WX-PERF、TI-64-1）只有紀錄；可判定規則 3 的預報期間（TI-SRC-HORIZON）；降雨機率的準確度與規則 3 的門檻是否合適。
- 任何以合成資料得到的結果都只證明程式的行為，不是 E2 或產品的結果。

## 6. 交接的 tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| TI-68-2（CL-S2-8） | `check_weather` 在 E2D-2（AC(6)）、W-E2-DATA-RUN、W-E2-BANK (6)、W-E2-FREEZE 執行；任何一題不通過不 commit | E2D-2、W-E2-DATA-RUN、W-E2-BANK 的 Executor；W-E2-FREEZE | 第二階段 |
| TI-68-3（CL-S2-9） | `rule3_table.forecast` 與凍結的 `weather.snapshot` 同源、逐筆相同；鄉鎮依 CL-S2-1 | W-E2-BANK | 第二階段 |
| TI-66-3、TI-67-3（R-S9） | 第二階段比對送給模型的全部內容（產品的 system prompt 與輸出 schema、A1／A2 的文字、T1～T6；只允許 T7、T8 的新增） | W-E2-FREEZE | 第二階段 |
| TI-68-1（R1-68-01）、TI-67-1（R1-67-01） | Low 的 accept-as-is 項目（後者：`SegmentWeather` 沒有重複核對 `arrival_typ` ≤ `arrival_safe`） | Orchestrator（之後的維護；EF-6 的檔在第二階段之前只允許 R-S2 (a) 的修正） | 第二階段之後 |
| TI-WX-APP | 介面的天氣顯示與 `app` 的提供者接線；鄉鎮快照的路徑設定 | DA（derive W-APP-WX） | 第二階段之後 |
| TI-WX-GIT | 鄉鎮快照是否進 git | DA；acceptor（若涉及公開內容） | 之後 |
| TI-WX-PERF、TI-64-1 | 真實界線檔上的對應耗時 | DA | 若產品介面需要 |
| TI-SRC-HORIZON | 規則 3 可判定期間的說明 | DA → W-DOC-FINAL | 文件定稿時 |
| TI-S2-ROUTE-WORDING | 路線長度與圖資日期的說法 | DA → W-DOC-FINAL、E2 的報告 | 文件定稿時 |
| SIA-WX-01 | run record 第 5 節第 22 列 | Orchestrator | 已在事件 249 處理 |

## 7. 對 E2 第二階段的影響

- **可以使用**：`routes.towns`、`routes.boundary_import`（只在 W-RTE-TOWN-CONVERT 已用過一次）、`planner.weather`（含 `dusk_county_names`、`dusk_for_route`）、`planner.rule3_provider`、WX-3 的 Schema 與評估、WX-5 的 `tools.py` T7、`runner.product_rule3_input`、`runner.check_weather`、`bank.py` 的 `weather` 結構檢查，以及鄉鎮快照 `town-areas-20261128.json`（SHA-256 `4cb2270d…fb77`，repo 外）。它們的版本就是第二階段比較時 R-S7 對應的已結案 Ticket。
- **第二階段之前不得再修改**這些檔，除非依 R-S2 (a) 的錯誤修正（DA 的 decision record＋independent audit）；R1-67-01、R1-68-01 不屬此類，留到第二階段之後。
- **E2D-2**：AC(6) 以 `check_weather` 核對每一個寫出的凍結資料檔（CL-S2-8 (1)）；暮光終以 `dusk_for_route`；`weather` 依 WX-5 的格式；`forecast_evidence` 以 `make_forecast_evidence`、`area_evidence` 依 CL-WX-3（TI-67-2）。
- **W-E2-DATA-RUN**：對真實的檔執行 `check_weather`，逐個 `bundle_id` 記錄（CL-S2-8 (2)）。
- **W-E2-BANK**：凍結前的記憶體核對含 `check_weather`（CL-S2-8 (3)）、CL-S2-9 的 `rule3_table` 同源核對、CL-S2-1 的逐題鄉鎮一致、CL-SRC-30 的 `pop_for` 核對。
- **W-E2-FREEZE**：寫出凍結清單之前，以 E2D-2 的核對對全部題目執行 `check_weather`（CL-S2-8 (4)）；R-S7 的 EF-6 比較（差異對應到本 record 第 3.3 節的 Ticket 與 SPEC-SRC 的 Ticket）；R-S9 的比較；任何一項不成立就不 commit，route 至 DA。

## 8. 是否改變 accepted 語義、boundary、authority、escalation

不改變 accepted 語義；在 OC-1 boundary 內；phase acceptance 屬 DA，本 record 沒有取得或代行任何 acceptor 的授權；**沒有 escalation**（E-DA/D1、D2 都不成立）。

## 9. 狀態（分開陳述）

| 對象 | 狀態 |
| --- | --- |
| SPEC-WX v1（含 SPEC-E2 v2 的 WX-5） | **phase-accepted**（本 record） |
| AB-5、AB-7、AB-10、AB-11、AB-13 | 不記為 PASS（第 4 節） |
| 第 16.3 節的項目 | NOT VERIFIED／BLOCKED（第 5 節） |
| E2 第二階段 | 未進行；本 record 的模組可作為輸入（第 7 節） |
| OC-1 | 未完成 |

## 10. 執行紀錄

本 DA 只讀了已追蹤的檔、git 歷史，並以 `sha256sum` 計算 `../src-boundary-raw/` 中兩個公開檔的雜湊（沒有讀出內容）；沒有讀取、列出或搜尋 `data/`、`.env`，沒有讀 GPX 或保留行程；沒有網路、GitHub、API 或 LLM 呼叫；沒有執行 `experiments/` 下的腳本。本 record 只新增本檔，以 `git commit --only` 提交；沒有修改 run record。

Decision: SPEC-WX v1 phase acceptance — ACCEPT（無附加條件；引用 SIA closure `audit/spec-SPEC-WX-c1-r1.md`，agy，`Verdict: PASS`，SHA-256 `0edc443a…cd6c`）。五張 Ticket 與兩個 Lightweight 項目都已結案；D6 的原始檔雜湊由本 DA 核對相同；第 16.3 節的項目照原樣保留；AB-5、AB-7、AB-10、AB-11、AB-13 不記為 PASS；第二階段：這些模組與鄉鎮快照可以作為輸入，之後只允許 R-S2 (a) 的錯誤修正，CL-S2-8／9 與 R-S9 的核對由 E2D-2、W-E2-DATA-RUN、W-E2-BANK、W-E2-FREEZE 執行；沒有 escalation。
