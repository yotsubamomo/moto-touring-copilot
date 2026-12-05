# Worklog — Issue #74（DOC-7）：`DESIGN.md` Architecture、Flowchart、Pseudocode 與實作的對照

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-7（GitHub Issue #74），SPEC-DOC v2 第一部分（W-DOC-FINAL）的 Ticket（`derivation-spec-doc.md` §15.3），cycle 1 |
| Lane | Formal（`derivation-spec-doc.md` §15.1；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 261 是本次派工。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**（SPEC-DOC §15.3 的標示）。第 0 節逐項記錄 H-1～H-4。FM-6 不觸及 |
| 狀態 | cycle 1：`DESIGN.md` 的修改 commit `1531dab` 完成；**DONE**（第 9 節沒有交 DA 的事項） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `2141ab4`（`2141ab495970d12a1a451d0debe603474679664c`）；`git status --short` 只有不屬本 run 的 `docs/review/ui-delta-review-20261120.zip`（不 stage）。工作期間其他 session 在同一 checkout 加了 commit（至 `dbf7e2c`，都不碰 `DESIGN.md`，第 10 節），`DESIGN.md` 的 commit 的 parent 是 `dbf7e2c` |
| 受審 subject | `DESIGN.md` 的修改 commit **`1531dab`**（第 10 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 0. 高風險類別的逐項判定（`decision-20261117-high-risk-categories.md` 第 3、4 節）

開始時依派工與 SPEC-DOC §15.3 判定，結案前以最終 diff（第 10 節）重新判定，結果相同。

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 只修改 `DESIGN.md` 的文字：沒有讀取環境變數、`.env` 或憑證的程式（判定 3.1 第 1～3 項），沒有付費呼叫點（第 4 項），沒有把憑證化執行的輸出寫入文件（第 7 項）。新增的文字提到 `SpendAuthorization`、`CwaClient`、「真實授權碼」只寫名稱與用途，不含任何值（「不涉及」一欄）。本 work item 沒有任何 API 或 LLM 呼叫，沒有讀 `.env` |
| H-2 私有騎乘資料與位置 | **不涉及** | 沒有開啟 GPX、FIT 或 `data/` 的程式（判定 3.2 第 1 項），沒有修改送往第三方的內容（第 3 項）；新增的文字沒有座標、軌跡、逐點時間、行程時間、行程代號或路線幾何（第 4 項；第 8.4 節的掃描）。提到的真實資料執行（E1 Lite、氣象署的探測、加油站、鄉鎮界線、E2 的路線請求）只寫 work item 名稱與既有紀錄的路徑，不引用任何由私有資料導出的值 |
| H-3 實驗與宣稱的誠信 | **涉及** | 判定 3.3 第 3 項（寫入或改變「已實作」「NOT RUN」「BLOCKED」等狀態陳述：§3、§4.3、§8 的對照）與第 4 項（`ETA_safe` 與百分位數、規則 3 的降雨機率提醒、模擬與真實資料的標示在對照中出現）。self-verification 依第 5 節的 H-3 清單（第 8.3 節） |
| H-4 決策關卡的 fail-closed 語義 | **不涉及** | 沒有修改任何程式（判定 3.4 第 1～5 項都是程式的變更）。對照中描述規則 3 的 fail closed（產品沒有預設的 `Rule3Input`）與逐段天氣的交叉核對，都逐字依程式與紀錄，不改變其語義 |

## 1. Contract reference

契約鏈：OC-1 → SPEC-DOC v2 → Issue #74。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show 2141ab4:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-DOC v2，`docs/governance/records/decisions/derivation-spec-doc.md`（v1 §5.3 DD-DOC-4、§6.0；§14 CL-DOC-1～7；§15.1、§15.2、§15.3 的 DOC-7 表、§15.4、§15.7；最後的變更 `c91eb00`） | `7338a7bac64ac43d1d2e1ec6de06d17876fa2f721583157cf6623918e8ed2c66` |
| 現況的依據（§15.1） | Run 7 record §8.1；`decision-20261128-spec-wx-phase-acceptance.md`；`decision-20261128-spec-src-phase-acceptance.md`；`decision-20261128-spec-e2-phase-acceptance.md`；`derivation-spec-pln.md` §3.2、§5（W-PLN-ACQ）；各 Lightweight worklog 與 audit（第 6 節逐列引用） | WX `a6a1a0f741af2d759bf82612b226ad8f6e56d6a34476f2b46e5832bedd3c30f3`；SRC `34ba578dcdcfafde252405e3b326e18e58e54aa620779b87914baec7f584ea15`；E2 `b6e34d3d5c0fe844bf683869f65c74c44afc43ef100af1ea6c326398c76698e0`；PLN `9b9af082ad7a0be619b0b8b8b86a1b954c047cc0ad2daa95e656f5f34322c5ac` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3、4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| 修改前的 `DESIGN.md` | `2141ab4` 的 blob；工作目錄的檔與它位元相同（`sha256sum DESIGN.md`） | `97e06851082039df924d1a8e4bad92150a838746a7b3eb2ed6b42f729b0514b4` |
| Ticket | GitHub Issue #74：§6.0＋§15.2＋DOC-7 表＋引用行 | Body UTF-8 SHA-256 `3bb429fec393d1bb56fb15c4104cbe608a2ef938d1fad33f36b6ffc0bdc8b528`（派工所記）。**本 Executor 沒有讀取 Issue**（派工的指示），以 derivation 的原文工作 |

適用於 DOC-7 的契約內容：
- **區段**（§15.3）：`DESIGN.md` §3 的 Mermaid 區塊以外的文字、§4.3、§8 的 Algorithm 1 程式碼區塊以外（逐行對照表與說明）、§13 Change Log 表尾一列；加上本 worklog。DOC-5（§11、§12，`63335d5`）與 DOC-6（檔首、狀態句、§9.x、§10、`README.md`，`a5a138d`）的文字不改。
- **範圍**（§15.3）：依派工時的 HEAD 更新 Algorithm 1 逐行對照表的「實作」「狀態」欄；§3 的文字說明新模組在架構中的位置；§4.3 對應課程框架的狀態。兩個保留區塊位元相同，與實作不一致的地方寫在說明中（「圖中的 X 目前由 Y 實作」）。
- **AC**（§15.3）：(1) 逐行對照表的每一列都有依據；(2) 兩個保留區塊位元相同；(3) §15.2 的用語成立；(4) `git diff` 只含分配到的區段。
- **共通規則**：§15.2（保留文字、用語、隱私、不新增圖片與 tooling、`git diff --name-only` 只含分配到的檔）；§6.0（禁令、E-1～E-8；v2 §15.2 末項把完整 pytest 改為不需要）；DD-DOC-4（§5.3）；ST-1～ST-8（§5.2）；AF-1、AF-2（§5.7）。

**派工的追加限制**：只改上列區段與本 worklog；每次寫入前以當時的 HEAD 檔重讀；Mermaid 與 Algorithm 1 區塊位元相同；狀態與 DOC-6 的 §9.7 一致（規則 3 只接到 E2 的程式、`app/` 不匯入 `rule3_provider`、介面不顯示逐段的降雨機率）；不讀 `data/`、`.env`；不在 repo root 執行 `ls`；搜尋一律指定路徑；沒有網路、API、LLM 或 GitHub 寫入；不執行 `experiments/` 下讀私有資料或需要金鑰的腳本；`DESIGN.md` 與 worklog 分兩個 commit（`git commit --only`，`-m` 在 `--` 之前）；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a0df9800f4b66c231`（`agent-a0df9800f4b66c231.meta.json` 在 session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2` 的 `subagents/` 中）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 148 則}，只有一個元素，等於 Bindings 第 3.1 節 `executor` 的 mapping（O-1）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改**（`DESIGN.md`，都在 DOC-7 的區段；逐處見第 5 節）：
- §3：「路線解析與 Profile 管理」的現況句；①～⑧ 與架構圖元件對照表的前言與 `PL`、`VA`、④、`T0`、`T1`、`T2`、`T3`、`T4`、⑥、⑦、⑧ 列；新增「新模組在架構中的位置」一段（五項）；§3.1 圖下的狀態句。
- §4.3：課程 Workflow 的現況清單。
- §8：Algorithm 1 對照表的前言；Input／Output、第 01、03、08、09～15、18、23、26 行；測試規格前的狀態句。
- §13：Change Log 表尾一列。

**沒有修改**：§3 的兩個 Mermaid 區塊（架構圖、§3.1 Flowchart）；§3 的 ①–⑧ 設計表、①～⑩ 對照表、設計原則；`②`、`③`、`PM` 列與 Algorithm 1 對照表的第 02、04～07、16、17、19～22、24、25 行（對照 HEAD 的程式後仍正確，第 6 節）；§4.3 的 Workflow 設計表與六大能力一段；§8 的 Algorithm 1 程式碼區塊、其後的說明條列、16 項測試規格本身與「與 Proposal 的差異」兩段；§1、§2、§4.1、§4.2、§5～§7、§9、§10（DOC-6）；§11、§12（DOC-5）；§13 的既有列與 §13.1～§13.5；`README.md`；程式、測試、`experiments/`、FM-6；`docs/spec/` 與其他文件；run record、Issue。沒有新增圖片、腳本或 tooling（第 8 節的核對腳本在 scratchpad，不在 repo 內）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 全文；Implementation Profile §3～§5、§9；治理本文 §3.5、§3.7、§3.8；`derivation-spec-doc.md` 全文（v1 §1～§13、§14、§15）；`decision-20261117-high-risk-categories.md` 第 3～5 節；SPEC-WX、SPEC-SRC、SPEC-E2 phase acceptance 的結論、第 4～9（或 6～11）節；Run 7 record §8.1 的 WX、SRC 各列；`derivation-spec-pln.md` 中 W-PLN-ACQ 的各列與 §3.2 第 1 點；`derivation-spec-wx.md` 中 W-VAL-R3、W-CON-WX 的名稱對照與 §6.4；worklog `issue-64.md`（格式）與 `issue-44.md`（DOC-2 的對照、16 項測試規格的測試）；`DESIGN.md` 的 §3、§4、§8、§9.1、§9.2、§9.7、§10 開頭與 §13 表。
2. 以 `git diff --stat 9cc4773..2141ab4 -- src app` 與逐檔的 diff 找出 DOC-2 之後的程式變更（19 個檔；`planner/evaluate.py`、`run.py`、`types.py` 的 WX-3 變更，新模組），並以 `git diff --stat b4ed9c6..2141ab4 -- src app experiments tests pyproject.toml`（空的）確認程式與 DOC-6 的基線相同。
3. 逐列讀 HEAD 的原始碼（唯讀）取得每一列的 `檔案:行`（第 6 節），並核對呼叫關係：誰呼叫 `build_rule3_input`、`dusk_for`、`station_inputs`、`events_for`、`segment_weather`（`git grep -- src app experiments`）；`app/` 沒有匯入 `rule3_provider`、`sources` 或 `planner.weather`；`validator/` 沒有匯入 `planner` 或 `sources`；`planner/llm` 沒有匯入 `rule3_provider`。
4. 在 scratchpad 寫區塊核對腳本，修改前以 `2141ab4` 的 blob 對工作目錄執行一次（只有 Change Log 的列數差 0，其他都相同），作為基準。
5. 逐處修改 `DESIGN.md`（第 5 節），每次寫入前以當時的檔（等於 HEAD）為準。
6. Self-verification（第 8 節）：保留區塊與區段的雜湊、diff 的 hunk 位置、表格欄數、用語與私有資料的掃描、讀取兩份文件的測試、16 項測試規格的測試、契約 CLI。
7. 本機 commit：`DESIGN.md` 的修改 `1531dab`，之後本 worklog 的 record-only commit。

## 5. 變更表（DD-DOC-3、E-3）

行號是修改後的 `DESIGN.md`（括號內是 `2141ab4` 的行）。「依據」的程式位置見第 6 節，紀錄路徑相對於 repo 根目錄。

| # | 位置 | 舊內容（摘要） | 新內容 | 依據 |
| --- | --- | --- | --- | --- |
| 1 | §3 第 167 行（167） | 「現況（2026-11-26，程式基線 `9cc4773`）」；路線工具已實作、真實路線請求 NOT RUN | 日期與基線改為 2026-11-28、`2141ab4`（程式與 `b4ed9c6` 相同）；加一句：E2 第二階段的資料準備以同一個 `get_route` 對公開地標送出真實請求（W-E2-ROUTE），不是產品的執行。其餘不變 | 第 4 節第 2 項；`docs/governance/records/worklog/20261128-e2-route.md`（第 12 節：18 個請求；`audit/20261128-e2-route-c1-r1.md` PASS）；`DESIGN.md` §9.1 的 `routing` 列（DOC-6） |
| 2 | §3 第 184 行（184） | 表的前言：基線 `9cc4773`、依據在 `issue-44.md` | 基線 `2141ab4`；「圖沒有修改」「圖與實作不一致的地方寫在說明欄」；路徑含 `experiments/`；依據改為本 worklog（保留 `issue-44.md` 為 2026-11-26 的版本） | §15.3 的範圍；AF-1 |
| 3 | §3 第 191 行 `PL`（191） | 真實呼叫 BLOCKED（W-PLN-LIVE：沒有支出授權） | 真實 API 只執行過一次技術檢查 W-PLN-LIVE-1（17 個合成案例，不是 E2 的結果，也不是產品的驗證）；產品中的真實呼叫 NOT RUN（正式入口不能規劃）；「圖中以工具呼叫取得的數字，目前由呼叫者以 `sources`、`planner.weather`、`planner.rule3_provider` 建立後注入；這樣建立的只有 E2 的程式」；W-PLN-LIVE-1 的 `SpendAuthorization` 由 `experiments/pln_live/live_check.py` 建立 | 第 6.1 節 `PL` 列；`docs/governance/records/worklog/20261128-pln-live-run.md`（第 50、70 行：17 of 17）、`audit/20261128-pln-live-run-c1-r1.md` PASS；§9.7 的 `planner`：LLM 三步驟列與「產品中的真實路線請求與真實 LLM 呼叫 NOT RUN」列（DOC-6）；`decision-20261127-acceptor-authorizations.md` D-1、D-2、D-12 |
| 4 | §3 第 192 行 `VA`（192） | 規則 3 的產品判定 BLOCKED（W-VAL-R3） | 實作欄加 `planner/rule3_provider.py`（`build_rule3_input`，呼叫 `judge_rule3`、`make_rule_result`）與 `_checked_weather`；狀態：規則 3 的產品判定已實作（以合成資料測試，SPEC-WX 的 WX-4），只接到 E2 的程式（`product_rule3_input`），兩個入口沒有接上，真實預報的產品端到端判定 NOT RUN；說明：「圖中 `VA` 的規則 3 目前由 `validator/` 以外的 `planner/rule3_provider.py` 組成」；示範入口注入合成的規則 3 結果 | 第 6.1 節 `VA` 列；SPEC-WX phase acceptance 結論、第 4、5 節（AB-7 不記為 PASS；產品的真實端到端判定 NOT VERIFIED）；`derivation-spec-wx.md` 第 63 行（W-VAL-R3＝WX-4 的 `rule3_provider.py`＋WX-5 的 A3 提供者）；§9.7「規則 3 的產品判定與逐段天氣」列（DOC-6） |
| 5 | §3 第 193 行 ④（193） | 預報與日出日沒、加油站、路況情境檔的取得尚未實作（G-SRC） | 實作欄加 `sources` 的 `cwa`、`forecast`、`dusk`、`stations`（含站點快照）、`road_events` 與 `routes/boundary_import.py`、`routes/towns.py`；狀態：這些檔的讀取與轉換已實作（以合成資料測試；SPEC-SRC、SPEC-WX）；產品中預報與暮光終的即時取得尚未實作（W-PLN-ACQ）；說明：以真實資料執行過的都是技術檢查或實驗（列出 work item 名稱），路況事件只有情境檔 | 第 6.1 節 ④ 列；SPEC-SRC phase acceptance 結論、第 4、5 節（Live Mode 的即時取得 W-PLN-ACQ）；`derivation-spec-src.md` 第 481 行；§9.7 的 `sources` 各列、E1 Lite 列、`routes`：路段對應鄉鎮列（DOC-6） |
| 6 | §3 第 195 行 `T0`（195） | — | 說明加一句：E2 第二階段的資料準備以 `get_route` 對公開地標送出真實請求（W-E2-ROUTE），不是產品的執行 | 同 #1 |
| 7 | §3 第 196 行 `T1`（196） | 「ETA 在真實行程上的誤差評估（E1 Lite）NOT RUN」 | 「已在 2026-11-28 依凍結清單 `FM-20261120-01` 正式執行一次（W-E1-RUN），結果與它的範圍見 §11；這是實驗，不是產品的執行」。不寫任何數字 | `docs/governance/records/worklog/20261128-e1-run.md`；`audit/20261128-e1-run-c1-r1.md` PASS；§9.7 的 E1 Lite 列、檔首（DOC-6）；§11（DOC-5） |
| 8 | §3 第 197 行 `T2`（197） | 程式基線沒有取得預報與暮光終的程式；取得尚未實作（G-SRC）；規則 3 BLOCKED | 實作欄：`cwa`、`forecast`、`dusk`、`routes/towns.py`、`routes/boundary_import.py`、`planner/weather.py`、`planner/rule3_provider.py` 的函式；狀態：資料工具、路段對應鄉鎮、逐段天氣與規則 3 的產品判定已實作（以合成資料測試；SPEC-SRC、SPEC-WX），即時取得尚未實作（W-PLN-ACQ），介面的天氣顯示尚未實作（W-APP-WX）；說明：「圖中的『天氣與日照』目前由上列函式實作，但由呼叫者事先建立後注入」，建立的只有 E2 的程式；`CwaClient` 只在結構探測中以真實授權碼使用；W-E2-WX NOT RUN；介面 v1 不顯示逐段的降雨機率 | 第 6.1 節 `T2` 列；SPEC-SRC、SPEC-WX phase acceptance；`docs/governance/records/worklog/20261128-src-probe.md`、`20261128-src-probe-2.md`（audit PASS）；§9.7 的 E2 真實預報列（W-E2-WX NOT RUN）、介面的天氣顯示列（W-APP-WX 尚未實作）（DOC-6） |
| 9 | §3 第 198 行 `T3`（198） | 加油站資料與營業時間的取得尚未實作（G-SRC） | 實作欄加 `sources/stations.py` 與站點快照；狀態：油量計算、加油站快照與投影已實作（以合成資料測試；SPEC-VAL、SPEC-SRC、SPEC-RTE），正式入口接上快照尚未實作（W-APP-CONF）；說明：中油資料集（更新日期 2024-05-24，可能過時，台塑不在其中）；示範入口注入合成的加油站；由快照建立輸入的只有 E2 的資料工具 | 第 6.1 節 `T3` 列；`docs/governance/records/worklog/20261128-src-stations-convert.md` 第 18、177 行（更新日期 2024-05-24、可能過時；audit PASS）；`derivation-spec-src.md` 第 17 行（台塑不涵蓋）；§9.7 的加油站快照列（「正式入口還沒有接上」）與「正式入口的設定」列（W-APP-CONF：把固定值換成提供者）（DOC-6） |
| 10 | §3 第 199 行 `T4`（199） | 程式基線沒有取得路況事件的程式；取得尚未實作（G-SRC） | 實作欄：`sources/road_events.py`（`parse_scenario`、`events_for`、`no_source`）；狀態：情境檔的讀取已實作（以合成資料測試；SPEC-SRC），真實的路況事件來源不在 MVP 內（§4.2）；說明：「圖中的『路況事件：情境檔，標示來源』目前由 `road_events.py` 實作」，建立輸入的只有 E2 的資料工具 | 第 6.1 節 `T4` 列；SPEC-SRC phase acceptance 第 4 節（AB-6：路況事件的模擬情境 SRC-3）；`DESIGN.md` §4.2（「MVP 沒有即時路況來源」）；§9.7 的路況事件情境檔列（DOC-6） |
| 11 | §3 第 201 行 ⑥（201） | 尚未實作；BLOCKED（W-PLN-KB、G-KB：詞彙表的內容由專題負責人決定） | 實作欄加 E2 只用的詞彙檔 `experiments/e2/bank/E2-VOCAB-v1.json`（不是產品的詞彙表）；狀態：尚未實作（G-KB、W-PLN-KB：Spec 沒有 derive）；說明加 D-5（Agents 草擬、專題負責人審核）與 D-23 | `decision-20261127-acceptor-authorizations.md` D-5、D-23；§7 與 §9.7 的 `kb` 列（DOC-6，已不寫 BLOCKED） |
| 12 | §3 第 202 行 ⑦（202） | `plan/`（結果的 Schema、…） | 加「含 SPEC-WX 的 WX-3 加入的逐段天氣 `weather`」；狀態不變 | 第 6.1 節 ⑦ 列；Run 7 record §8.1 #66（WX-3）；§9.7 的 `plan` 列（DOC-6） |
| 13 | §3 第 203 行 ⑧（203） | — | 說明加：介面 v1 不顯示逐段的降雨機率（`render_weather`；W-APP-WX 尚未實作） | 第 6.1 節 ⑧ 列（`app/mtc_app/results.py:420-424`） |
| 14 | §3 第 205～211 行（新增） | — | 「新模組在架構中的位置（2026-11-28）」：`sources` 的五個模組 → `T2`、`T3`、`T4` 與 ④；`routes.towns`、`routes.boundary_import` → `T2` 的鄉鎮對應與 ④；`planner.weather`、`planner.rule3_provider` → `T2` 與 `VA`，確定性、不屬 `PL`；`experiments/e2/` → 不是架構圖的元件，A3 以 `start_plan` 執行 ③～⑦、A1／A2 是只用語言模型的對照組，已實作（以合成資料測試），第一階段已凍結，Pilot 與正式 E2 NOT RUN，沒有結果；`experiments/e2_data/` → E2 資料的組裝與鄉鎮的獨立腳本，不在產品流程中，已實作（以合成資料測試，audit PASS），還沒有對真實的檔執行 | 第 6.3 節；SPEC-E2 phase acceptance 結論、第 7、11 節；Run 7 record §8.1 #68（WX-5：A3 的規則 3 提供者）；`docs/governance/records/worklog/20261128-e2d1-town-oracle.md`、`20261128-e2d2-build-data.md`（`audit/20261128-e2d1-town-oracle-c1-r1.md` PASS、`audit/20261128-e2d2-build-data-c2-r2.md` PASS）；§9.7 的 E2 各列（DOC-6） |
| 15 | §3.1 第 241 行（233） | 基線 `9cc4773`；第 08 行尚未實作；LLM 步驟的真實呼叫 BLOCKED | 「這張圖是設計，沒有修改」；基線 `2141ab4`；「圖中的 L08 目前由呼叫者事先注入的工具輸出代替，工具本身已實作（以合成資料測試），PLANNER_ACQUIRE 尚未實作」；L01、L18、L23：W-PLN-LIVE-1 的技術檢查、產品中的真實呼叫 NOT RUN。其餘不變 | 同 #3、#8、第 6.2 節第 08 行 |
| 16 | §4.3 第 369 行（361） | 現況的前言（2026-11-26，`9cc4773`） | 2026-11-28、`2141ab4`（程式與 `b4ed9c6` 相同）；加「①～⑧ 各元件見 §3 的對照表」 | §15.3 |
| 17 | §4.3 第 371～376 行（363～368） | 六步的現況：Understand 的真實呼叫 BLOCKED；Acquire 的預報等尚未實作（G-SRC）；Analyze 的規則 3 BLOCKED | 每一步加上對應的 ①～⑧ 編號；Understand：W-PLN-LIVE-1、產品中 NOT RUN；Acquire：資料工具已實作（以合成資料測試；SPEC-SRC、SPEC-WX），即時取得尚未實作（W-PLN-ACQ），輸入由呼叫者注入，只有 E2 的程式這樣建立，真實資料只在技術檢查與 E2 的資料準備中取得過；Analyze：規則 3 的產品判定與逐段天氣已實作（以合成資料測試），只接到 E2，真實預報的產品端到端判定 NOT RUN，E1 Lite 已正式執行一次（§11）；Generate：出處依賴知識庫，知識庫尚未實作，出處一律空清單；Interact：介面 v1 不顯示逐段的降雨機率 | 同 #3、#4、#5、#7、#8、#11、#13；第 6.2 節第 23 行（`citations` 空清單） |
| 18 | §8 第 992 行（984） | 對照表的前言：基線 `9cc4773`；依據 `issue-44.md`；「E2 的 A1、A2 組尚未實作」 | 基線 `2141ab4`；「程式碼區塊與實作不一致的地方寫在『分階段實作與說明』欄」；路徑含 `experiments/`；依據改為本 worklog；「E2 的 A1、A2 組已實作（以合成資料測試；`groups.py` 的 `run_a1`、`run_a2`，SPEC-E2）；A3 以本表的主程式執行（`runner.py` 呼叫 `start_plan`）；Pilot 與正式執行 NOT RUN，E2 沒有任何結果」 | 第 6.2、6.3 節；SPEC-E2 phase acceptance 結論、第 7、11 節 |
| 19 | §8 第 996 行 Input、Output（988） | — | 說明加：E2 的 A3 以凍結的 Rider Profile 與只供 E2 的詞彙檔建立這些輸入 | 第 6.2 節 Input 列（`experiments/e2/runner.py:14-17、43-45`） |
| 20 | §8 第 997 行 01（989） | 產品中的真實呼叫 BLOCKED（W-PLN-LIVE） | W-PLN-LIVE-1 的一次技術檢查；產品中的真實呼叫 NOT RUN（正式入口不能規劃） | 同 #3 |
| 21 | §8 第 999 行 03（991） | — | 說明加：E2 的 A3 的解析函式只給該題凍結的路線快照 | 第 6.2 節第 03 行（`experiments/e2/runner.py:45-47`） |
| 22 | §8 第 1004 行 08（996） | 實作：沒有實作；狀態：尚未實作（W-PLN-ACQ，未 ready，部分 BLOCKED）；說明：取得尚未實作（G-SRC），預報另需授權碼 | 實作：Planner 的工具呼叫沒有實作；注入的工具輸出可以由 `dusk_for`／`dusk_for_route`、`station_inputs`、`events_for`／`no_source`、`build_rule3_input` 建立；狀態：PLANNER_ACQUIRE 尚未實作（W-PLN-ACQ），工具已實作（以合成資料測試；SPEC-SRC、SPEC-WX），即時取得尚未實作；說明：分階段實作（不變），「第 08 行由 LLM 規劃的工具呼叫，目前由呼叫者在規劃之前以左欄的函式建立輸入代替」，只有 E2 的程式（A3 由凍結的資料檔讀入、規則 3 以 `build_rule3_input` 建立；資料檔由 `build_data.py` 產生），示範入口注入合成值，正式入口沒有提供 | 第 6.2 節第 08 行；`derivation-spec-pln.md` 第 61 行（§3.2 第 1 點：分階段實作，不改變 Algorithm 1 的語義）、第 227 行（W-PLN-ACQ 依賴 G-SRC 的工具介面、授權碼、支出）；SPEC-SRC phase acceptance 第 5 節（Live Mode 的即時取得 W-PLN-ACQ 仍是 NOT VERIFIED／BLOCKED 的項目）；§9.7 的 W-PLN-ACQ 兩列（「尚未實作」，DOC-6） |
| 23 | §8 第 1005 行 09–15（997） | 規則 3 注入的 `Rule3Input`；規則 3 的產品判定 BLOCKED | 實作欄加產品的提供者 `build_rule3_input` 與 `_rule3`、`_checked_weather`；狀態：規則 3 的產品判定已實作（以合成資料測試，SPEC-WX），只接到 E2 的程式，真實預報的產品端到端判定 NOT RUN；說明加：逐段天氣與規則 3 的結果或 ETA 不一致時，該候選拋出例外，這一輪是評估失敗（第 16 行；WX-3） | 第 6.2 節第 09～15 行（`planner/evaluate.py:630-676、728、744`；模組說明第 41～50 行） |
| 24 | §8 第 1008 行 18（1000） | 真實呼叫 BLOCKED | 同 #20 | 同 #3 |
| 25 | §8 第 1013 行 23（1005） | 真實呼叫 BLOCKED | 同 #20；出處尚未實作（W-PLN-KB）不變 | 同 #3 |
| 26 | §8 第 1016 行 26（1008） | — | 說明加：介面 v1 不顯示結果中的逐段天氣（`render_weather`；W-APP-WX 尚未實作） | 同 #13 |
| 27 | §8 第 1018 行（1010） | 現況（2026-11-26，`9cc4773`）：16 項都有對應的測試；名稱在 `issue-44.md` | 2026-11-28、`2141ab4`；加「在 `2141ab4` 上重新核對與執行的紀錄在 `issue-74.md`」；其餘不變 | 第 8.6 節（35 個測試函式都存在並通過） |
| 28 | §13 第 1670 行（新增） | — | DOC-7 的 Change Log 一列，只寫 DOC-7 的變更 | DD-DOC-1；§15.3 末段 |

## 6. 依據：每一列的程式位置（AC(1)）

路徑相對於 `src/moto_copilot/`（`app/`、`experiments/` 開頭的除外），行號是 `2141ab4` 的檔。`src/`、`app/`、`experiments/` 自 `b4ed9c6` 起沒有變更（第 4 節第 2 項），所以這些位置也是 DOC-6 的 §9.7 所依據的程式。

### 6.1 §3 的 ①～⑧ 與架構圖元件對照表

| 列 | 依據（`檔案:行`） |
| --- | --- |
| ①（`U`） | 不是程式元件（不變） |
| ②（`Q`）（不變） | `app/mtc_app/form.py:205`（`compose`）；`planner/form.py:156`（`PlanForm`）、`:231`（`check_form`）；`planner/guard.py:180`（`check_free_text`）。`app/` 自 `9cc4773` 起沒有修改（`git diff --stat 9cc4773..2141ab4 -- app` 是空的） |
| ③（`P`）（不變） | `planner/run.py:580`（`start_plan`）、`:608`（`continue_plan`） |
| `PL` | `planner/types.py:631`（`PlannerSteps`）；`planner/llm/steps.py:355`（`LlmPlanner`）、`:372`、`:378`、`:384`（三個步驟）；`planner/llm/transport.py`（`AnthropicTransport`）、`planner/llm/budget.py:4`（`SpendAuthorization`）。注入：`planner/run.py:333`（`PlanContext`）、`:363-370`（`ctx.road_events`、`check_tool_evidence` 的四個注入值）、`:536-538`（`plan_rounds` 收到 `rule3`、`dusk`、`stations`、`road_events`）。`SpendAuthorization` 的建立：`git grep -n "SpendAuthorization(" -- src app experiments` 只有 `experiments/pln_live/live_check.py:480`（與 `budget.py` 的說明）；`app/` 沒有。示範的腳本：`app/mtc_demo/scripted.py`（不變） |
| `VA` | `validator/rules.py:88`（`judge_rule1`）、`:153`（`judge_rule4`）；`validator/rule2.py:249`；`validator/rule3.py:54`（`judge_rule3`）；`validator/rule5.py:633`；`validator/status.py:72`、`:133`、`:146`；`validator/results.py:66`（`make_rule_result`）；`planner/evaluate.py:755`（`evaluate_round`）、`:630`（`_rule3`）、`:650-676`（`_checked_weather`）；`planner/assemble.py:674`（`rule5_gate`）。`planner/rule3_provider.py:237`（`build_rule3_input`）、`:180-232`（`_Provider`：`:201` 呼叫 `judge_rule3`、`:214` `evaluate`、`:226` `make_rule_result`、`:228` `weather`）、模組說明 `:1-21`（確定性的步驟）、`:52-61`（不匯入 LLM 或 HTTP client）。只接到 E2：`experiments/e2/runner.py:139`（匯入）、`:795-806`（`product_rule3_input` 呼叫 `build_rule3_input`）；`git grep -E "rule3_provider\|moto_copilot\.sources\|planner\.weather" -- app` 沒有命中。示範入口：`app/mtc_demo/fixtures.py:231-238`（`demo_rule3`）、`app/mtc_demo/backend.py:123`。`validator/` 不匯入 `planner`、`sources`：`grep -E '^(from\|import) .*(planner\|sources)' src/moto_copilot/validator/*.py` 0 筆；`validator/__init__.py:21` |
| ④（`D`） | 既有：`ingest/gpx.py:13`、`routing/store.py:154`、`routes/checkpoints.py:524`、`pace/table.py:194`、`planner/profile.py:189`。新增：`sources/cwa.py:301`（`CwaClient`）；`sources/forecast.py:472`（`parse_forecast`）、`:731`（`read_snapshot`）；`sources/dusk.py:261`（`parse_dusk_table`）、`:444`（`read_table`）；`sources/stations.py:323`（`convert_cpc`）、`:429`（`load_snapshot`）；`sources/snapshots/stations-cpc-20261128.json`（`git ls-files`）；`sources/road_events.py:175`（`parse_scenario`）；`routes/boundary_import.py:528`（`convert_boundaries`）；`routes/towns.py:356`（`load_town_areas`）。真實資料的執行：§9.7 的各列與其 worklog（`20261128-src-probe.md`、`20261128-src-probe-2.md`、`20261128-src-stations.md`、`20261128-src-stations-convert.md`、`20261128-rte-town-fetch.md`、`20261128-rte-town-convert.md`、`20261128-e1-run.md`） |
| ⑤（`T`）（不變） | 同 `PL` 列的注入位置 |
| `T0` | `routing/source.py:127`（`get_route`）；`planner/run.py:430-434`（`_resolve` 呼叫 `ctx.resolve_route`）；`app/mtc_demo/fixtures.py:435`（`DemoResolver`）。W-E2-ROUTE：`docs/governance/records/worklog/20261128-e2-route.md` 第 237 行（合計 18 個請求，主機只有路線服務） |
| `T1` | `pace/table.py:194`、`:351`；`planner/evaluate.py:435`（`guarded_eta`）；`routes/rebuild.py:240`。E1 Lite：`docs/governance/records/worklog/20261128-e1-run.md`、`audit/20261128-e1-run-c1-r1.md`（`Verdict: PASS`） |
| `T2` | `sources/cwa.py:301`；`sources/forecast.py:472`、`:512`（`merge`）、`:589`（`pop_for`）；`sources/dusk.py:261`、`:320`（`dusk_for`）；`routes/towns.py:511`（`map_segments`）；`routes/boundary_import.py:528`；`planner/weather.py:226`（`segment_weather`）、`:269`（`dusk_county_names`）、`:290`（`dusk_for_route`）；`planner/rule3_provider.py:237`；`planner/types.py:716`（`DuskInput`）、`:871-890`（`Rule3Input`，`weather`、`area_evidence`）。呼叫者：`experiments/e2/runner.py:795-806`；`experiments/e2/tools.py:520`（`segment_weather`，A2 的 T7）；`experiments/e2_data/build_data.py:127-139`（匯入）、`:463`（`dusk_for_route`）。`CwaClient` 的真實使用：`experiments/cwa_probe/probe.py:656`；W-SRC-PROBE、W-SRC-PROBE-2 的 audit `Verdict: PASS`。介面：`app/mtc_app/results.py:420-424`（`render_weather`：`candidate["weather"]` 非空就 `ValueError`，只顯示 `TX_APP_WEATHER_NONE`） |
| `T3` | `sources/fuel.py:412`；`sources/stations.py:323`、`:429`、`:489`（`station_inputs`）；`routes/checkpoints.py:524`；`planner/types.py:767`（`StationInputs`）。示範入口：`app/mtc_demo/fixtures.py:177`、`app/mtc_demo/backend.py:121`。E2：`experiments/e2_data/build_data.py:464` |
| `T4` | `sources/road_events.py:175`、`:240`（`no_source`）、`:253`（`events_for`）；`planner/types.py:795`（`RoadEventsInput`）；`validator/rules.py:153`。E2：`experiments/e2_data/build_data.py:409` |
| `PM`（不變） | `ingest/__main__.py`；`pace/table.py:194`；`routes/rebuild.py`；`app/mtc_app/backend.py:186`（`profile_summary_from`）。`ingest/`、`app/` 自 `9cc4773` 起沒有修改 |
| ⑥（`K`） | `git ls-files src/moto_copilot/kb` 0 筆；`experiments/e2/bank/E2-VOCAB-v1.json`（`git ls-files`）；`planner/assemble.py:707`（`"citations": []`） |
| ⑦（`R`） | `planner/assemble.py:522`、`:714`、`:761`；`plan/schema.py:271`（`"weather": _list(WEATHER_SEGMENT)`，WX-3）；`plan/validate.py:871`；`validator/status.py:146` |
| ⑧（`OUT`） | `app/mtc_app/page.py:195`、`:165`；`app/mtc_app/results.py:612`、`:420-424`；`app/mtc_app/session.py:146`；`planner/assemble.py:737`（`route_error`） |

### 6.2 §8 的 Algorithm 1 對照表

| 行 | 依據（`檔案:行`） |
| --- | --- |
| Input、Output | `planner/form.py:156`；`planner/profile.py:241`、`:189`；`planner/types.py:690`（`PaceInputs`）；`plan/schema.py`（`result_kind`）；`planner/run.py:333`（`PlanContext`）。E2 的 A3：`experiments/e2/runner.py:14-17`（凍結的 Profile 與詞彙檔）、`:43-45` |
| 01 | `planner/run.py:580-593`（`start_plan`：`:585` `check_form`、`:589` `_ask_understand`、`:593` `PlannerUnavailable`）、`:391-395`；`planner/llm/steps.py:372`；`planner/understand.py:366`。W-PLN-LIVE-1：同 6.1 `PL` 列 |
| 02（不變） | `planner/understand.py:366`、`:491`（`apply_answers`）；`planner/run.py:256`（`Clarification`）、`:608`；`app/mtc_app/session.py:146`；`planner/form.py:231`；`planner/types.py:982`（`BreakBlocked`） |
| 03 | `planner/run.py:430-434`；`routing/source.py:127`。E2 的 A3：`experiments/e2/runner.py:45-47`（只給該題凍結的路線） |
| 04（不變） | `planner/run.py:454`、`:475`；`planner/assemble.py:737`；`planner/run.py:479-480`（`prepare_route`、`PreparationFailed`）、`:513`（`map_rider_breaks`）、`:528`（`arrange_round0`）；`planner/breaks.py:123`、`:287` |
| 05（不變） | `planner/evaluate.py:373`（`candidate_departures`） |
| 06、07（不變） | `planner/replan.py:434`（`plan_rounds`） |
| 08 | Planner 的工具呼叫：`git grep -n "PLANNER_ACQUIRE\|tool_use\|tools=" -- src/moto_copilot/planner` 沒有實作工具呼叫迴圈；`derivation-spec-pln.md` 第 184 行（LM-1：不送 `tools`，工具呼叫屬 W-PLN-ACQ）。注入：`planner/run.py:536-538`。可建立注入值的函式：`sources/dusk.py:320`、`planner/weather.py:290`、`sources/stations.py:489`、`sources/road_events.py:240`、`:253`、`planner/rule3_provider.py:237`、`sources/forecast.py:731`。E2：`experiments/e2/runner.py:43-58`（A3 的 `PlanContext`：`dusk`、`stations`、`road_events` 來自資料檔的 `tools.tl_inputs`，`rule3` 來自 `product_rule3_input`）、`experiments/e2/tools.py:227`（`tl_inputs`）、`:262`（`weather_inputs`）、`experiments/e2_data/build_data.py:409`、`:463-464`。示範入口：`app/mtc_demo/backend.py:121-123` |
| 09–15 | `planner/evaluate.py:755`、`:804`（逐一 `_candidate`）、`:691-744`（`_candidate`：`:728` 取得 `rule3, weather`，`:744` `"weather": weather`）、`:630-647`（`_rule3`）、`:650-676`（`_checked_weather`：`:658`、`:666`、`:675` 的 `ValueError`）、模組說明第 41～54 行（不一致時是 EV-8 的評估失敗）；`pace/table.py:351`；`routes/rebuild.py:240`；`sources/fuel.py:412`；`validator/rules.py:88`、`:153`；`validator/rule2.py:249`；`validator/status.py:72`、`:146`；`planner/replan.py:361`（`ReplanResult`）。規則 3 只接到 E2：同 6.1 `VA` 列 |
| 16（不變） | `planner/evaluate.py:804`（例外即停止）、`planner/replan.py:475-477`（`stop = None`）、`planner/run.py:500`、`:548`（`evaluation_failed`） |
| 17（不變） | `planner/replan.py:478`（`recommend` 有結果是 `found`）、`:481-482`（`max_replans`）；`plan/tables.py:228`（`MAX_REPLANS = 2`） |
| 18 | `planner/replan.py:230`（`replan(request)`）、`:490`；`planner/llm/steps.py:378` |
| 19、20（不變） | `planner/replan.py:250`（`_proposal`）、`:288`（`_apply`）、`:499-500`（RP-5） |
| 21（不變） | `planner/run.py:563`；`planner/assemble.py:714`；`validator/status.py:170`、`:192` |
| 22（不變） | `planner/assemble.py:522` |
| 23 | `planner/assemble.py:661`（`_ask_explain`）、`:674`、`:707`（`citations` 空清單）；`planner/llm/steps.py:384` |
| 24、25（不變） | `planner/assemble.py:674`；`validator/rule5.py:633`；`planner/run.py:558` |
| 26 | `planner/run.py:205`（`PlanOutcome`）、`:573`（`validate_plan_response`）；`plan/validate.py:871`；`app/mtc_app/results.py:612`、`:420-424` |

### 6.3 新增的「新模組在架構中的位置」與 §4.3 的陳述

| 陳述 | 依據 |
| --- | --- |
| `sources` 的五個模組、`routes.towns`、`routes.boundary_import` 的位置 | 6.1 節 ④、`T2`～`T4` 列；`DESIGN.md` §4.2「預報的時段與鄉鎮」 |
| `planner.weather`、`planner.rule3_provider` 是確定性的程式，不含 LLM；`planner.llm` 不匯入 `rule3_provider` | `planner/rule3_provider.py:52-61`；`planner/weather.py:68-69`（只匯入 `sources.dusk`、`sources.forecast` 等）；`git grep -c rule3_provider -- src/moto_copilot/planner/llm` 0 筆 |
| `experiments/e2/`：A3 以 `start_plan` 執行、A1／A2 是只用語言模型的對照組、Oracle 與報告在產品之外；已實作（以合成資料測試），第一階段已凍結；Pilot 與正式 E2 NOT RUN、沒有結果 | `experiments/e2/runner.py:43-58`、`:855`；`experiments/e2/groups.py:243`、`:274`；SPEC-E2 phase acceptance 結論、第 7、11 節；Run 7 record §8.1 #68（WX-5 接上 A3 的規則 3 提供者，SPEC-E2 v2） |
| `experiments/e2_data/`：`build_data.py` 以資料工具產生 E2 的輸入；`town_oracle.py` 不匯入 `sources`、`routes`；已實作（以合成資料測試，Lightweight，audit PASS）；還沒有對真實的檔執行 | `experiments/e2_data/build_data.py:127-139`；`experiments/e2_data/town_oracle.py:69-78`（只匯入標準函式庫與 `contracts.freeze_manifest`）；`audit/20261128-e2d1-town-oracle-c1-r1.md`（PASS）、`audit/20261128-e2d2-build-data-c2-r2.md`（PASS；c1 的 R1 是 BLOCKING）；§9.7 的「E2 的資料工具」列與 W-E2-DATA-RUN、W-E2-TOWN-RUN 列（NOT RUN） |
| §4.3 Acquire：真實資料只在技術檢查與 E2 的資料準備中取得過 | §9.7 的 `sources`、`routing`、E2 的詞彙檔與路線、氣象署的結構探測各列 |
| §4.3 Generate：出處依賴知識庫、空清單 | `planner/assemble.py:707`；6.1 節 ⑥ 列 |

### 6.4 AF-2：語義差異的核對

對照時沒有發現沒有紀錄定為分階段實作的語義差異：
- 第 08 行（Planner 規劃工具呼叫）→ 由呼叫者注入：`derivation-spec-pln.md` §3.2 第 1 點定為分階段實作；SPEC-SRC 新增的是工具本身，即時取得仍屬 W-PLN-ACQ（SPEC-SRC phase acceptance 第 5 節）。
- 規則 3 由 `validator/` 以外的 `planner/rule3_provider.py` 組成：`validator/` 仍以 `judge_rule3` 判定範圍與結果，提供者把它包成注入的 `Rule3Input`，這是 SPEC-PLN TL-4 與 SPEC-WX WX-4 的介面（`derivation-spec-wx.md` §6.4），屬模組的位置，不改變「Validator 是確定性程式、Planner 不能改寫它的結果」的語義（設計原則 2；`rule3_provider` 不含 LLM，`planner.llm` 不匯入它）。
- 逐段天氣不一致時的評估失敗（WX-3）：是第 16 行既有的「評估失敗」的一種，不是新的分支。

所以不需要 route 至 Design Authority。

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-74-1 | **基線的寫法**：派工指定以 `2141ab4` 對照；DOC-6 的 §9.7 寫 `b4ed9c6`。兩者的 `src/`、`app/`、`experiments/`、`tests/`、`pyproject.toml` 相同（第 4 節第 2 項），所以各處寫「程式基線 `2141ab4`；…與 §9.7 的基線 `b4ed9c6` 相同」，使讀者知道兩者是同一份程式 | 派工；§15.1（程式基線＝派工時的 HEAD）；與 DOC-6 一致 |
| D-74-2 | **W-PLN-LIVE 的狀態**：由 BLOCKED 改為「以真實 API 執行過一次技術檢查（W-PLN-LIVE-1）；產品中的真實呼叫 NOT RUN」。原本的理由（沒有支出授權）已由 D-1、D-2、D-12 解除；剩下的是正式入口不能規劃（§9.7 的「產品中的真實路線請求與真實 LLM 呼叫 NOT RUN」列） | ST-4、ST-5；§9.7（DOC-6） |
| D-74-3 | **知識庫不再寫 BLOCKED**：原本的「詞彙表的內容由專題負責人決定」已由 D-5 定出做法；現況是 Spec 沒有 derive，屬 ST-3「尚未實作」。與 §7、§9.7 一致 | D-5；§9.7 的 `kb` 列 |
| D-74-4 | **W-PLN-ACQ 寫「尚未實作」，不寫「未 ready，部分 BLOCKED」**：`derivation-spec-pln.md` 第 227 行的依賴（G-SRC 的工具介面、授權碼、支出）都已有進展（SPEC-SRC phase-accepted、D-3、D-14、D-1），而 W-PLN-ACQ 本身沒有 derive；§9.7 寫「尚未實作」。不另外判定它是否 ready（那是 DA 的 derivation） | ST-3；§9.7 |
| D-74-5 | **「只接到 E2 的程式」的範圍**：以 `git grep` 找出每個新函式的呼叫者（第 4 節第 3 項）：`build_rule3_input` 只在 `experiments/e2/runner.py`；`dusk_for_route`、`station_inputs`、`events_for` 只在 `experiments/e2_data/build_data.py`；`segment_weather` 另在 `experiments/e2/tools.py`（A2 的 T7）。`CwaClient` 只在 `experiments/cwa_probe/probe.py`（技術檢查，不建立注入輸入），所以寫成「以它們建立注入輸入的只有 E2 的程式」，`CwaClient` 另寫 | 第 6.1 節 `T2` 列 |
| D-74-6 | **路況事件**：真實來源寫「不在 MVP 內（§4.2）」，不寫「尚未實作」：§4.2 寫「MVP 沒有即時路況來源」是刻意的設計結果 | `DESIGN.md` §4.2 |
| D-74-7 | **不修改的列**：②、③、`PM` 與 Algorithm 1 第 02、04～07、16、17、19～22、24、25 行，依 HEAD 的程式重新核對後仍正確（第 6 節標「不變」的列），所以不改，以免無謂的 diff | §15.3「依派工時的 HEAD 更新」 |
| D-74-8 | **六大能力的現況不新增**：§4.3 末段的六大能力只有設計的差異，`DESIGN.md` 與追蹤中的紀錄都沒有寫明 KNOW 的定義（原始對應在 Proposal §4.4.2，不在本次讀取的範圍）；為避免推測，只在 Workflow 的現況中標出 ①～⑧，六大能力一段不改 | DD-DOC-2「無法判定時不猜測」 |
| D-74-9 | **E2 的敘述**：只寫程式的位置、「已實作（以合成資料測試）」「第一階段已凍結」「Pilot 與正式 E2 NOT RUN」「沒有任何結果」，不寫任何 E2 的數字或預期 | §15.1「不在本節」；§15.2 用語 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 保留區塊與區段（AC(2)、AC(4)、DD-DOC-4）

方法：scratchpad 的 `doc7_regions.py`（不在 repo 內）把 `DESIGN.md` 依標題與 fenced block 切成區塊，對 `git show 2141ab4:DESIGN.md` 與修改後的檔逐區塊計算 SHA-256（位元組，LF），並核對 Change Log 表的既有列逐列相同、只在表尾多一列。修改前先以 HEAD 對工作目錄執行一次作為基準（全部 SAME，Change Log 新增 0 列）。修改後的輸出（雜湊取前 16 位）：

```text
SAME  head..§3 heading: base L1-126 0f34cafb78a1a83b  new L1-126 0f34cafb78a1a83b
SAME  §3 mermaid architecture: base L130-160 56181664a14a8e4a  new L130-160 56181664a14a8e4a
SAME  §3.1 mermaid flowchart: base L235-268 2b65a551ba1d5c87  new L243-276 2b65a551ba1d5c87
SAME  §4 heading..§4.3 heading: base L270-350 7311bf2e59a8301c  new L278-358 7311bf2e59a8301c
SAME  §5..§8 heading: base L372-933 7cedecfc3012d65e  new L380-941 7cedecfc3012d65e
SAME  §8 Algorithm 1 block: base L935-968 698acddebff6343c  new L943-976 698acddebff6343c
SAME  §8 design bullets after the block: base L969-983 ed3dd751ca397152  new L977-991 ed3dd751ca397152
SAME  §9..§13 heading: base L1033-1614 ede244b2f97c1378  new L1041-1622 ede244b2f97c1378
SAME  §13.1..end: base L1663-2010 e8d2e24c0099436e  new L1672-2019 e8d2e24c0099436e
Change Log: base rows 46, new rows 47, existing rows unchanged: True, added: 1
RESULT: PROTECTED REGIONS UNCHANGED
```

- 兩個 Mermaid 區塊（含 ```` ```mermaid ```` 與結尾的 ```` ``` ````）與 Algorithm 1 區塊（第 01～26 行與 Input／Output）位元相同。
- §1、§2、§4.1、§4.2（DD-DOC-4 的需求與規則定義）、§5～§7、§9、§10（DOC-6）、§11、§12（DOC-5）、§13.1～§13.5 位元相同；檔首（DOC-6 的現況區塊）位元相同；Change Log 既有的 46 列（含 DOC-5、DOC-6 的列）不變。
- `git diff -U0 -- DESIGN.md` 的 hunk 位置：`-167 +167`、`-184 +184`、`-191,3 +191,3`、`-195,5 +195,5`、`-201,3 +201,11`、`-233 +241`（§3、§3.1）；`-361 +369`、`-363,6 +371,6`（§4.3）；`-984 +992`、`-988,2 +996,2`、`-991 +999`、`-996,2 +1004,2`、`-1000 +1008`、`-1005 +1013`、`-1008 +1016`、`-1010 +1018`（§8 的表與說明）；`-1661,0 +1670`（Change Log 表尾）。每一個 hunk 都在 DOC-7 的區段內。
- 表格欄數：§3 對照表第 186～203 行每列 5 個 `|`（4 欄），§8 對照表第 994～1016 行每列 6 個（5 欄），Change Log 每列 3 個（2 欄）。

### 8.2 `git diff` 的範圍（§15.2 末項、AC(4)）

見第 10 節：`DESIGN.md` 的 commit 只含 `DESIGN.md`；worklog 的 commit 只含本檔。

### 8.3 H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）與用語（AC(3)）

| 規則（§15.2、root `CLAUDE.md`） | 核對 | 結果 |
| --- | --- | --- |
| `ETA_safe` 不稱為 P90 或任何百分位數 | 新增的 40 行中 `P90`、`P50` 0 次；「百分位數」1 次是 `T1` 列既有的否定句「不是百分位數」。DOC-7 的區段全文中 `P50／P90` 只出現在 §8「與 Proposal 的差異」一段（「P50／P90 改為典型與保守估計」，歷史，未修改） | 成立 |
| 不宣稱個人配速比 Google Maps 或一般導航準 | `Google` 在新增行 0 次、DOC-7 區段 0 次；「準確」0 次 | 成立 |
| 降雨機率 ≥70% 的規則不稱為官方警特報 | 「警特報」「官方」在新增行與 DOC-7 區段都是 0 次；新增的文字只寫「降雨機率分類」「逐段的降雨機率」 | 成立 |
| 啟發式規則不描述為已驗證 | 「已驗證」0 次；「驗證過」1 次是設計原則 6 的「驗證過的快照」（未修改）；「驗證」在新增行 3 次：兩次「不是產品的驗證」（否定）、一次 ⑦ 列既有的「標為沒有驗證」。沒有寫折返判斷或任何門檻 | 成立 |
| 隱私說明不宣稱檔案只留在使用者的電腦上 | 「只留在」「不離開本機」「只在記憶體」「不寫入磁碟」0 次；新增的文字沒有隱私說明，只有「轉換後的檔在 repo 之外」（鄉鎮界線檔的位置，§9.7 的原句） | 成立 |
| 技術檢查不寫成 E1 Lite／E2 的結果 | W-PLN-LIVE-1、W-SRC-PROBE、W-SRC-PROBE-2 都寫「技術檢查」，前者另寫「不是 E2 的結果，也不是產品的驗證」；E2 的資料準備寫「不是產品的執行」 | 成立 |
| 沒有 E2 的結果 | 「E2 沒有任何結果」兩處；沒有任何 E2 的數字 | 成立 |
| 現況與計畫分開 | 每一處現況都寫日期與基線；未來的工作只寫 work item 名稱與「尚未實作」「NOT RUN」，不寫預定日期 | 成立 |
| `PASS` 只用於檢查或 audit | 新增行 2 次：「不預設為 PASS」（否定）、「audit PASS」（Lightweight 項目的 audit verdict，與 §9.7 相同的寫法）。沒有任何 AB、OC-1、C3 整體、E1 Lite、E2 或產品的 PASS | 成立 |
| 「完成」「已驗證」不描述產品或實驗 | 「完成」0 次 | 成立 |
| ST-\* | 「已實作」一律帶「（以合成資料測試…）」；示範入口一律是「示範（模擬）」或「注入合成值」；NOT RUN 用於真實呼叫、真實預報的端到端判定、Pilot、正式 E2；沒有新的 BLOCKED（三處 BLOCKED 改為 ST-3／ST-5，D-74-2～4） | 成立 |
| 凍結前沒有開啟保留行程的程式路徑 | 沒有修改程式 | 不適用 |

掃描方法：`git diff -U0 -- DESIGN.md` 的新增行（40 行）與 DOC-7 區段全文（Mermaid 節點以外），以 `grep -c`／`grep -o` 計數 `P90`、`P50`、`百分位`、`分位數`、`警特報`、`Google`、`已驗證`、`驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`PASS`、`完成`、`官方`、`準確`、`保證`，每一筆命中如上表分類；沒有未分類的命中。

### 8.4 私有資料與憑證（E-6）

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l`：**0**。
- 新增的 40 行：座標樣式（兩個帶四位以上小數的數字並列）0、`C:/Users` 0、`data/private` 0、`sk-ant-` 0、行程代號樣式 0、`.gpx` 0。新增的日期只有文件的日期（2026-11-26、2026-11-28）與加油站資料集的更新日期 2024-05-24，沒有騎乘日期。

### 8.5 讀取兩份文件的測試（派工；E-1 的替代，§15.2 末項）

`git grep -l -e "DESIGN.md" -e "README.md" tests` 列出 13 個檔：`tests/test_app_page.py`、`test_contracts.py`、`test_e1_analysis_plan.py`、`test_e1_freeze.py`、`test_e2_analysis_plan.py`、`test_e2_analysis_plan_v2.py`、`test_e2_analysis_plan_v3.py`、`test_e2_groups.py`、`test_e2_runner.py`、`test_pace_table.py`、`test_pln_live.py`、`test_sources_road_events.py`、`test_streamlit_theme.py`。讀 `DESIGN.md` 內容的是 `test_e2_analysis_plan_v2.py`、`_v3.py`（`_at_commit`：讀固定 commit 的版本）與 `test_e2_groups.py`（`git show 222666a:DESIGN.md`）；其他是說明文字、`docs/ui/UI_DESIGN.md` 或合成的 `README.md`。

```text
.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider <上列 13 個檔>
2123 passed in 398.35s (0:06:38)   exit=0
```

### 8.6 §8 的 16 項測試規格（變更 #27）

`issue-44.md` 第 6.4 節列出的 35 個測試函式，在 `2141ab4` 的 `tests/` 中逐一以 `grep "def <name>("` 確認都存在（0 個缺少），並以 node id 執行：

```text
.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider <35 個 node id>
215 passed in 38.23s   exit=0
```

### 8.7 契約 CLI

```text
$ PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json
data contracts v0.3: tests\fixtures\contract_v02\mock_dataset.json
  derived_segments: OK
  route_catalog: OK
  pace_table: OK
  eta_output: OK
exit=0
```

### 8.8 沒有做的事

- 完整 pytest：沒有執行（§15.2 末項：只改文件，不需要）。
- Mermaid 在 GitHub 上的實際顯示：沒有檢查（兩個區塊位元不變；NOT VERIFIED 照舊）。
- 沒有網路、API、LLM 或 GitHub 的呼叫；沒有讀 Issue #74；沒有執行 `experiments/` 下任何腳本；沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`；沒有在 repo root 執行 `ls`；搜尋都指定 `DESIGN.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/` 等路徑。

## 9. Concerns 與 remaining work

| # | 內容 | 處置 |
| --- | --- | --- |
| C-1 | `issue-44.md` 第 6.2 節的 `檔案:行` 是 `9cc4773` 的行號；本 worklog 第 6 節是 `2141ab4` 的行號。`DESIGN.md` 的兩張表都改指本 worklog，`issue-44.md` 標為 2026-11-26 的版本 | 資訊 |
| C-2 | §4.3 末段的六大能力只有設計的差異，沒有現況（D-74-8）。若 audit 認為 §15.3「§4.3 對應課程框架的狀態」也包含六大能力，需要 Proposal §4.4.2 的對應才能寫，不猜測 | 資訊（不交 DA；Reviewer 可以提出） |
| C-3 | 第 08 行的 W-PLN-ACQ 是否已 ready 不在本 Ticket（D-74-4）；DOC-8 或之後的 derivation 若改變它的狀態，§3、§4.3、§8 要再同步 | DOC-8（§15.4 的 §9.7 最後同步）；DA |

Remaining work：independent audit（Orchestrator 依 Bindings 第 3.7 節派工）；DOC-8 在第二階段與正式 E2 之後的再同步（§15.4）。

## 10. Artifacts 與 commits

| Commit | 內容 | `git diff --name-only` |
| --- | --- | --- |
| `1531dab`（`1531dabf82090b9f40a203907e060b27bb102aad`；parent `dbf7e2c`） | `DESIGN.md` 的 DOC-7 修改 | `git diff --name-only dbf7e2c 1531dab`：`DESIGN.md` |
| （本 worklog 的 commit） | 本 worklog | `docs/governance/records/worklog/issue-74.md` |

- 修改後的 `DESIGN.md`：SHA-256 `18799ce9f79e6ecc29f25989c6b4bc4a1bb72505f4232daa040a35c730c06834`（`git show 1531dab:DESIGN.md | sha256sum`）；`git diff --stat 2141ab4 1531dab -- DESIGN.md`：`1 file changed, 40 insertions(+), 31 deletions(-)`。第 8.1 節的區塊核對也以 `git show 1531dab:DESIGN.md` 對 `git show 2141ab4:DESIGN.md` 重跑一次，結果 `PROTECTED REGIONS UNCHANGED`。
- **工作期間 HEAD 前進**：派工時 HEAD 是 `2141ab4`；commit 時是 `dbf7e2c`（其他 session 的 15 個 commit，Run 7 record、DOC-6 的 R1 與裁決、W-DOC-LIC、W-SRC-ATTR 的紀錄，以及新增的 `experiments/cwa_probe/results/ATTRIBUTION.md`）。`git diff --quiet 2141ab4 dbf7e2c -- DESIGN.md` 成立（exit 0），`src/`、`app/`、`tests/` 沒有變更，所以本 commit 沒有覆寫其他人的修改，對照所依據的程式不變。其中 `20261128-e2-route.md` 只在檔尾追加第 14 節（請求頻率的偏離，`decision-20261128-doc-lic-qda.md` C-1）；本 worklog 引用的第 237 行不變，`DESIGN.md` 對 W-E2-ROUTE 只寫「送出真實的路線請求」，沒有關於使用條件的陳述。工作目錄另有其他 session 未追蹤的 `docs/governance/records/worklog/20261128-doc-lic-2.md`，沒有 stage。
- 兩個 commit 都以 `git commit --only -m … -- <path>` 建立，沒有 stage `docs/review/ui-delta-review-20261120.zip`；沒有 push。

## 11. Audit status

- Required（Formal：每張 Ticket 一次 independent audit，治理 §4.1；Bindings 第 5 節）。H-3 的最低核對範圍見高風險類別 record 第 5 節。
- 進度：尚未派工（由 Orchestrator 依 Bindings 第 3.7 節派 R1）。本 worklog 第 8 節是 self-verification，不是 audit。

## 12. 追加：R1 之後的結案（2026-11-28；只追加，上文不改）

- **R1**：`docs/governance/records/audit/issue-74-c1-r1.md`（commit `0809e40`，agy，cycle 1 R1；SHA-256 `fe72577050707e2fbe088e6f3bc9cfb4eba47efcac44779113a900c0689a0f09`）。`Verdict: PASS`，blocking 0。受審 subject 是 `1531dab`（`DESIGN.md`）與本 worklog。R1 是 Reviewer closure；本節不是 audit 的一部分，只轉記結果。
- **R1-74-01**（Low，non-blocking，Accept-as-is）：第 6.1 節 `PL` 列（第 120 行）寫 `git grep -n "SpendAuthorization(" -- src app experiments` 只有 `experiments/pln_live/live_check.py:480`，漏了一筆。2026-11-28 在 HEAD `7ac49e9` 重新執行同一個指令（`src/`、`app/`、`experiments/` 與 `2141ab4` 的程式相同，只多了 `experiments/cwa_probe/results/ATTRIBUTION.md`）的完整結果：

  ```text
  experiments/e2/run_e2.py:158:    return SpendAuthorization(cap, path.resolve().relative_to(Path(REPO_ROOT).resolve()).as_posix())
  experiments/pln_live/live_check.py:480:    authorization = SpendAuthorization(cap, reference)    # the one object of this run (R-37-LIVE-1)
  src/moto_copilot/planner/llm/budget.py:4:`SpendAuthorization(cap_usd, reference)` is the only way to allow paid calls: `cap_usd` is the
  src/moto_copilot/planner/llm/budget.py:129:        return f"SpendAuthorization(cap_usd={self.cap_usd!r})"
  ```

  建立 `SpendAuthorization` 的位置是兩個實驗與技術檢查的命令列：`experiments/e2/run_e2.py:158`（E2 的 Runner，正式 E2 與 Pilot 都 NOT RUN）與 `experiments/pln_live/live_check.py:480`（W-PLN-LIVE-1）；`budget.py` 的兩筆是說明與 `repr`；`app/` 沒有任何一筆。`DESIGN.md` 的寫法（「沒有任何產品入口建立 `SpendAuthorization`；W-PLN-LIVE-1 的 `SpendAuthorization` 由技術檢查的腳本 `experiments/pln_live/live_check.py` 建立」）不受影響，所以不修改 `DESIGN.md`；第 6.1 節的那一句以本節為準。
- **C-1～C-3**：R1 第 3.3 節逐項判為 within contract（C-1、C-3 是資訊；C-2：六大能力一段沒有現況，在契約內，§4.3 的狀態由六步 Workflow 的現況滿足）。沒有交 Design Authority 的事項，沒有 routing signal。
- **之後的修改**：R1 之後沒有修改 `DESIGN.md`、`README.md` 或任何程式；本節是 record-only 的變更（Bindings 第 7 節）。
- **最終狀態：DONE**（cycle 1）。Remaining work：DOC-8 在第二階段與正式 E2 之後的再同步（§15.4，含 C-3）；SPEC-DOC v2 的 SIA 與 phase acceptance 在 DOC-8 之後。
