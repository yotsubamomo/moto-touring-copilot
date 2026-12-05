# Worklog — Issue #75（DOC-8）：E2 的結果與限制、`README.md` 的改寫與 §9.7 的最後同步

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-8（GitHub Issue #75），SPEC-DOC v2 第二部分唯一的 Ticket（`docs/governance/records/decisions/derivation-spec-doc.md` §16.2 與 §16 的 CL-DOC-8；W-DOC-FINAL），cycle 1 |
| Lane | Formal（同一 derivation 的 §15.1；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 310 是本次派工。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**、**H-2**（§16.2 的標示；第 0 節）。FM-6 不觸及 |
| 狀態 | cycle 1：`DESIGN.md` 與 `README.md` 的修改 commit `3da7fd7` 完成：**DONE_WITH_CONCERNS**（第 11 節；C-1～C-3 交 Design Authority，其餘記錄用） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `d5f157b`（`d5f157bf9e7892f590f3c1b1fc6d5beb5686d919`）；開始時 `git status --short` 只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（沒有觸及、不 stage）。`DESIGN.md`、`README.md` 與 HEAD 相同（blob 內容的 SHA-256 `18799ce9f79e6ecc29f25989c6b4bc4a1bb72505f4232daa040a35c730c06834`、`47369384881ee2beec6812aed7a90df8b703d98176c23a9c26b05c8fa9e72fb1`） |
| 受審 subject | `DESIGN.md` 與 `README.md` 的 commit **`3da7fd7`**（parent `d5f157b`）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-12-03（本機時間 `+08:00`） |

## 0. 高風險類別（`decision-20261117-high-risk-categories.md` §4；開始時依 derivation 的標示記錄，結案前以最終 diff 重新判定）

| 類別 | 判定 | 依據（該 record 第 3 節的判定項目） |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 3.1 的各項都不符合：沒有讀 `.env` 或環境變數中的憑證；沒有對外的網路、API、LLM 或 GitHub 呼叫；沒有支出。文件的新文字只引用已記錄的支出估計與金鑰的處理方式（「只放在未追蹤的 `.env`，由專題負責人填入」），沒有任何憑證值 |
| H-2 私有騎乘資料與位置 | **涉及**（§16.2 的標示） | 3.2：E2 使用由私有 GPX 導出的研究用配速表（D-25），E2 的結果與 E1 Lite 的結果是由它導出的彙總；文件只能逐字引用已追蹤、只有計數與比率的報告與補充說明檔，不得加入座標、行程代號、騎乘日期時間或私有路徑（§15.2「隱私」；WD-6） |
| H-3 實驗與宣稱的誠信 | **涉及**（§16.2 的標示；本 Ticket 的重點） | 3.3 第 3 項：§11 寫入 E2「已正式執行」與結果、Pilot「不是 E2 的結果」、H2 的判讀；第 4 項：保守估計與百分位數、降雨機率門檻與官方警特報、與 Google Maps 的比較、啟發式門檻、模擬與真實天氣的標示、H2 不得寫成「證明」或「否定」 |
| H-4 決策關卡的 fail-closed 語義 | **不涉及** | 3.4 的對象是程式；本 Ticket 沒有修改任何程式 |

結案前以最終 diff（第 9.2 節：只有 `DESIGN.md` 的檔首、§6.3、§9.2 兩列、§9.7、§11、§12、Change Log 一列與 `README.md`）重新判定：與開始時相同，沒有涉及未記錄的類別。

**紀錄的時點**：本 worklog 在 `DESIGN.md`／`README.md` 的 commit 之後、同一個 session 中寫成（中間沒有中斷）。

## 1. Contract reference

契約鏈：OC-1 → SPEC-DOC v2（v1＋§15＋§16）→ Issue #75。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show d5f157b:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-DOC v2，`docs/governance/records/decisions/derivation-spec-doc.md`：v1 的 §5（DD-DOC-1～DD-DOC-5、ST-\*、WD-\*）、§6.0 的共通規則、§14 的 CL-DOC-1～7；§15.2；§16 全文（§16.1、§16.2、CL-DOC-8，`33868da`） | `a7abc2a8833331aaf31c54b464ed9455ffa0149c87eddcd4823d6e0045ab5440`（等於事件 310 所記的 `a7abc2a8…5440`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3、4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #75：§6.0＋§15.2＋§16.2 的表＋引用行 | Body UTF-8 SHA-256 `9cdb88fdb941ba2ffa760f1b316e03d850cb630b56379ae7c9eb1eb123789946`（派工與 run record 事件 308 所記）。**本 Executor 沒有讀取 Issue**（派工禁止 GitHub 呼叫），以 derivation 的原文工作 |

**E2 的資料來源**（§16.2 範圍 (1)；只引用，不重算）：`experiments/e2/results/report-E2FM-20261129-01.md`（`9a6ca8760d501510d79802495213bc96e13772b64ef58b69e740862519d71146`）、`.json`（`a4c0b5a684deb72616ae0e193d2cec9147bdf7ec3d0ac00e6dbf6e5ace1cb654`）、`experiments/e2/results/notes-E2FM-20261129-01.md`（`8e97cbb198a21192ab9e2e8c0bc072ae1e0913d51b0a5663cd6bfe2d64d9d2be`）；三個值等於 audit `20261203-e2-run-c1-r1.md` 的受審 subject 欄。另讀：audit `20261203-e2-run-c1-r1.md`（PASS）、`20261203-e2-pilot-c1-r1.md`（PASS）、`20261129-e2-freeze-c1-r1.md`、`20261129-e2-data-c1-r1.md`、`20261129-e2-bank-c1-r1.md`、`20261128-doc-lic-c1-r1.md`（都是 PASS）；worklog `20261203-e2-run.md`、`20261203-e2-pilot.md`、`20261129-e2-freeze.md`、`20261128-e2-bank.md`、`20261128-doc-lic.md`；run record 事件 283～310。

**派工的追加限制**：只改 `DESIGN.md` 的檔首現況區塊、§6.3 的狀態陳述與 CL-DOC-8 (1) 的一句、§9.7、§11、§12、§9.2 的兩列（R1-73-02）、Change Log 一列，`README.md` 全文，以及本 worklog；不讀 Issue；不讀 `../e2-run-output/`、`../e2-freeze-data/`；不讀、不列出、不搜尋 `data/`，不讀 `.env`；搜尋都指定明確的路徑；沒有網路、API、LLM 或 GitHub 寫入；兩個 commit（文件、worklog），`-m` 在 `--` 之前；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不寫含 OS 使用者名稱的本機絕對路徑。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a526fbb3cb3970bfb`（`agent-a526fbb3cb3970bfb.meta.json`：`agentType` 是 `gov-executor`，`pickedEffortModel` 是 `claude-opus-5-5`，description「Executor: DOC-8 (#75)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 之前觀測到 {(`claude-opus-5-5`, `high`): 148 則}，只有一個元素，等於事件 310 的 mapping（`claude-opus-5-5`／`high`）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

- **修改（`DESIGN.md`）**：檔首新增 2026-12-03 的現況區塊（第 3～12 行），2026-11-28 的區塊逐字保留並在前面加一行「以下是 2026-11-28 的狀態紀錄（歷史，不是現況）。」；§6.3 的三行（第 830 行的現況句、第 909 行句尾加 CL-DOC-8 (1) 的一句、第 921 行 Pilot 的現況子句）；§9.2 的 `experiments/e2_data` 與 `experiments/cwa_probe`／`experiments/pln_live` 兩列；§9.7 全節（第 1305～1372 行）；§11 的前言、E2 列與新增的「E2 的結果」（第 1561～1632 行）；§12 的 8 列狀態與 14 列新列；Change Log 表尾一列（第 1769 行）。
- **修改（`README.md`）**：全文（DOC-8 的區段）。
- **沒有修改**：`DESIGN.md` 的其他位置（第 9.1 節：37 個不在範圍內的章節位元相同）；§10（見 C-1）；程式、測試、`experiments/`（含結果檔與 FM-6）、`docs/` 的其他檔（本 worklog 除外）、run record、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、GitHub Issue。

## 4. Work performed

1. 讀 `gov-executor` 的指示；Bindings m9（檔首、第 3.4～3.7、7 節）；治理本文 §3.5、§3.7、§3.8 與 Implementation Profile §3～§5、§9（依 `gov-executor` 的開始步驟）；`derivation-spec-doc.md` 的 §5、§6.0、§14、§15、§16 全文；`issue-72.md`（格式）；第 1 節列出的報告、補充說明檔、audit、worklog 與 decision records；`DESIGN.md` 的檔首、§6.3、§9.2、§9.7、§10、§11、§12、Change Log 與 `README.md` 全文；`experiments/e2_data/build_data.py`、`experiments/pln_live/live_check.py` 的匯入（R1-73-02）；兩個 `ATTRIBUTION.md`。
2. 修改：檔首、§6.3 與 §9.2 以 Edit 工具做精確的字串替換；§9.7 以 scratchpad 寫出新節後替換 `### 9.7` 到 `## 10. How to Run` 之間的文字；§11 的「E2 的結果」由 scratchpad 的範本產生，**表格列、`題目：` 行、`N = …` 行與 H2 段由腳本從報告的行逐字複製**（報告第 20、22、24～33、53～59、63、65、67～76、98、100、102～111、133～136 行），不重打；§12 以腳本做逐列的精確替換與插入；Change Log 以腳本在表尾加一列；`README.md` 以 Write 工具重寫。每個替換都先斷言舊字串在檔中恰好出現一次。
3. Self-verification（第 9 節）：保留區塊、範圍、§6.3 的原句、E2 數字的逐字對照、用語掃描、私有資料掃描、完整 pytest、契約 CLI、README「執行」一節的指令。
4. 本機 commit `3da7fd7`（只有 `DESIGN.md`、`README.md`），之後本 worklog 的 record-only commit。

## 5. AC 與共通規則的判定

| 條款 | 內容 | 證據 | 判定 |
| --- | --- | --- | --- |
| DOC-8 AC(1) | §11 的每個 E2 數字都能在報告或補充檔中逐字找到；對照表 | 第 6 節：34 個表格行逐字等於報告的行（腳本比對，0 行不符）；文中的數字逐一對到報告或補充說明檔的行 | 成立 |
| AC(2) | §15.2 的用語全部成立；H2 只照報告的原句，不寫成「證明」或「否定」；Pilot 不寫成結果 | 第 8 節的逐條核對；新增行與 README 中沒有「證明」「否定」「proved」「refuted」；H2 只出現報告原句「不支持 H2」；Pilot 每一處都寫「不是 E2 的結果」 | 成立 |
| AC(3) | §12 的每一列都有依據 | 第 7 節：14 列新列與 8 列更新列各有紀錄路徑 | 成立 |
| AC(4) | 出處的文字與 W-DOC-LIC 的紀錄一致 | 第 7.2 節的逐項對照 | 成立 |
| AC(5) | 保留的文字位元相同 | 第 9.1 節 | 成立 |
| AC(6) | `git diff` 只含分配到的區段 | 第 9.2 節：25 個 hunk 都在分配到的區段；`README.md` 是全文 | 成立 |
| AC(7)（CL-DOC-8） | §6.3 的原句位元相同，只在句尾之後加 (1) 的一句 | 第 9.3 節：第 909 行以原行為前綴，追加的部分等於 CL-DOC-8 (1) 的文字（腳本比對 True、True） | 成立 |
| AC(8) | §11 沒有不帶 (2) 的說明而引用或摘要 S-2 | §11 第 1623 行：S-2 的引用之後緊接 CL-DOC-8 (2) 的說明（固定文字、兩列都是 0、沒有提供嚴格多少的資訊）；README 沒有引用 S-2，只寫 CL-DOC-8 (3) 的事實；§12 新列寫明不單獨引用 S-2 | 成立 |
| AC(9) | §12 有 (3) 的一列 | §12「方案 A／B 的敏感度分析在本次的題目上沒有資訊」列，「限制」欄是 CL-DOC-8 (3) 的原句 | 成立 |
| AC(10) | 主要結果表的數字照 audit 重現的報告（VPY A1 0／8、A2 8／8、A3 8／8；違規 A1 8／8、A2 0／8、A3 0／8；「不支持 H2」），不另外計算、不加推論 | §11 第 1569、1572 行＝報告第 26、29 行；第 1578～1581 行＝報告第 53、55、56 行；README 第 28～30 行的三項等於報告第 55、56 行與第 53 行的判讀；沒有加入「A3 沒有嚴格優於 A2」之類的推論 | 成立 |
| §16.2 範圍 (1) | N＝13 與 N＝15 的分類、H2、15／15（驗收標準 2 的「至少 12 題」寫成達成）、支出的估計、Q11／Q12 分開、Pilot 只寫通過了執行前的條件 | §11 第 1561～1629 行 | 成立 |
| 範圍 (2) | §12 的 E2 限制 | 第 7 節 | 成立 |
| 範圍 (3) | 出處（OSM 與其貢獻者、ODbL 與 copyright 頁、fixthemap；氣象署的三項聲明；加油站與鄉鎮界線的 `source`；OSMF 的 Guidelines 頁沒有取得；兩個 `ATTRIBUTION.md`） | `README.md`「資料來源與授權」；`DESIGN.md` §11「E2 的資料出處」與 §9.7「外部資料與服務的出處」列；§12 的 OSM 出處列（C-2 記錄位置的選擇） | 成立 |
| 範圍 (4) | 介面不顯示逐段的降雨機率；規則 3 可判定期間的限制見 §12 | §9.7 的前言與「規則 3 的產品判定」列；`README.md` 的「目前狀態」與 Demo；檔首的「已實作」項 | 成立 |
| 範圍 (5) | §9.7 的最後同步（第二階段凍結、Pilot、正式執行）；R1-73-01；R1-73-02 | §9.7 新的列；前言改為「『說明』欄中以真實資料或真實請求執行過的項目……」；§9.2 兩列補上 `experiments/e2/` 的四個模組與 `app/mtc_demo/` | 成立 |
| 範圍 (6) | README：結果摘要（E1 Lite 與 E2，各指向 §11）、目前狀態、How to Run 中 E2 的執行列在「需要授權」、出處 | `README.md` 的「結果摘要」「目前狀態」「需要授權的指令」「資料來源與授權」 | 成立 |
| §15.2 保留的文字 | Algorithm 1 與 Mermaid 區塊位元相同；§1、§2、§4.2、§6.1、§6.2、§6.3 的設計與驗收標準、§9.3、§9.4、§13.1～§13.5 不改 | 第 9.1 節 | 成立 |
| §15.2 How to Run | 「已驗證」的指令要在派工時的 HEAD 上實際執行 | 第 9.5 節：README「執行」一節的五個指令都在 `d5f157b`（加上本次未 commit 的文件修改）上執行 | 成立（偏離見 C-7） |
| §15.2 隱私 | 不含座標、行程代號、私有路徑、騎乘日期時間；E2 的路線只寫公開地標的名稱 | 第 9.6 節；文件中 E2 的路線只寫 R1～R3 的代號，沒有寫路線或地標的名稱 | 成立 |
| §6.0 E-1 | pytest 與讀取文件的測試 | 第 9.4 節 | 成立 |
| §6.0 E-4 | 用語掃描 | 第 8.2 節（新增行與 `README.md` 全文） | 成立 |
| §6.0 E-5 | 範圍與保留區塊的雜湊 | 第 9.1、9.2 節 | 成立 |
| §6.0 E-6 | 私有資料與憑證 | 第 9.6 節：gate 0；新增行的座標樣式 0（唯一的樣式命中是金額）、`C:/Users` 0、`data/private` 0、`sk-ant-` 0 | 成立 |
| §6.0 E-7 | 高風險類別的 self-verification | 第 0 節與第 8、9 節 | 成立 |
| §6.0 E-8 | 沒有 LLM 呼叫、沒有支出；網路只在允許的範圍 | 只有 `localhost`／`127.0.0.1` 的啟動檢查（第 9.5 節）；沒有對外的請求 | 成立 |

## 6. E2 數字的對照表（文件的位置 → 來源的行）

行號是 commit `3da7fd7` 的 `DESIGN.md`／`README.md` 與報告 `experiments/e2/results/report-E2FM-20261129-01.md`（R）、補充說明檔 `notes-E2FM-20261129-01.md`（N）的行。

### 6.1 表格（腳本逐行比對，34／34 相同）

| `DESIGN.md` 的行 | 內容 | 來源 |
| --- | --- | --- |
| 1567～1576 | 主要結果表（表頭、分隔線、8 個指標列） | R24～R33 |
| 1590～1599 | 全部題目表 | R24、R25（表頭）、R69～R75、R76 |
| 1605～1614 | 模擬預報題表 | R24、R25（表頭）、R104～R111 |
| 1618～1621 | 敏感度分析表 | R133～R136 |

### 6.2 文中的數字

| 文件的位置 | 數字或文字 | 來源 |
| --- | --- | --- |
| §11 第 1561 行 | `E2FM-20261129-01`、SHA-256 `6daba82b…1951`、`FM-20261120-01`、`E2-AP-v3`、`real`、`formal` | R5～R7 |
| §11 第 1563 行 | 原訂 15、13、2；跑完 15、13、2；沒有未計入；沒有停止；驗收標準 2 的其他條件不由報告判定 | R11～R15 |
| §11 第 1563 行 | 完成 15／15 題，驗收標準 2 的「至少 12 題」達成 | R12、R15（§16.2 範圍 (1) 指定的寫法） |
| §11 第 1563 行 | 估計 US$2.112178、88 次呼叫；W-PLN-LIVE-1 US$0.205356；Pilot US$0.46264；累計 US$2.780174；子額度 US$15.00；整體 US$30 | run record 事件 305、307（`run-20261127-oc1-run7.md` 第 333、335 行）；audit 第 3.2 節；D-34；D-1 |
| §11 第 1565 行 | 題目清單；N = 13、N_F = 8、N_I = 5、資料缺失題 = 0 | R20、R22（逐字） |
| §11 第 1578～1584 行 | H2 判讀與五個項目 | R53、R55～R59（逐字） |
| §11 第 1586 行 | VP-D1、NC-D1～NC-D6、D-A3-1、OR-NOTE、AE-NOTE、RT-D1 的摘要 | R35、R39～R45、R47、R50、R51 |
| §11 第 1588 行 | 題目清單；N = 15、N_F = 9、N_I = 6、資料缺失題 = 1 | R63、R65（逐字） |
| §11 第 1601 行 | A1 的 `no_answer` 1（`invalid_output`）是 Q12 的答案；NA-NOTE | R73、R108（A1 的 `no_answer` 1 在模擬題表）；audit 第 3.4 節（Q12-A1）；R48 |
| §11 第 1603 行 | 題目 Q11、Q12；N = 2、N_F = 1、N_I = 1、資料缺失題 = 1；模擬預報不是氣象署的預報 | R98、R100（逐字）；R148 |
| §11 第 1616 行 | 未納入的題數：0 | R138 |
| §11 第 1623 行 | S-1、S-2（引用）＋CL-DOC-8 (2) 的說明、S-3、S-4 | R140～R143；`derivation-spec-doc.md` CL-DOC-8 (2) |
| §11 第 1625 行 | 三個計數 0、0、0；45 個答案記錄 | N11～N13；N7 |
| §11 第 1627 行 | Pilot：3 題 × 3 組、`E2FM-20261203-01`、通過條件成立 | `20261203-e2-pilot.md` 第 11.6 節；audit `20261203-e2-pilot-c1-r1.md` 第 3.4 節；run record 事件 305 |
| §11 第 1629 行 | AP2-9 的項目；不和 Google Maps 比較；`ETA_safe` 不是 P90；≥70% 不是官方警特報；不作顯著性宣稱 | R147～R158 |
| §11 第 1451 行（E2 列） | 2026-12-03、`E2FM-20261129-01`、`E2-AP-v3`、15 題 | R5、R7、R12；audit 第 3.1 節（`run_at` 2026-12-03） |
| §6.3 第 830 行 | 15、13、2；只用 R1～R3；US$3.00、US$15.00 | R11；D-31；D-33、D-34 |
| 檔首第 6 行 | 15 題；13 題真實預報；「不支持 H2」；Q11、Q12 | R12、R18、R53、R98 |
| 檔首第 7 行 | W-E2-WX 兩次執行各 4 個請求；累計 US$2.780174 | run record 事件 283；事件 307 |
| §9.7「正式 E2」「E2 的 Pilot」「API 的支出」列 | US$2.112178、US$0.46264、US$0.205356、US$2.780174 | run record 事件 305、307 |
| `README.md` 第 28～30 行 | VPY A1 0/8、A2 8/8、A3 8/8；違規 A1 8/8、A2 0/8、A3 0/8；「不支持 H2」 | R55、R56、R53 |
| `README.md`「結果摘要」 | 15 題；13 題；2 題（Q11、Q12）；12/1 的預報 0–39；US$2.112178 | R12、R18、R98；`20261128-e2-bank.md` 的 C-9；事件 307 |
| `README.md`「結果摘要」的 E1 Lite | `supported`、16 趟、MAPE 9.97% 與 14.56% | `experiments/e1_lite/results/final/e1-results.md` 第 134、135 行（與 §11 既有的 H1 段相同） |

## 7. §12 每一列的依據

### 7.1 新列（14 列）

| 列 | 依據 |
| --- | --- |
| E2 的 Oracle 獨立的只有程式碼（OR-9） | R154；`derivation-spec-e2.md` OR-9 |
| Valid Plan Yield 與違規率依自己宣告的時間（VP-D1） | R35（AP2-\* 的揭露） |
| 數字一致率只對照民用暮光終 | R39～R45 |
| A2 與 A3 的差距不只來自 Validator | R147（含 GR-4） |
| 事前寫定而沒有驗證的設定與小題數 | R155、R156、R47；「每題只執行一次」：`20261203-e2-run.md` 的標題（15 題 × 3 個 arm × 1 次） |
| E2 沒有真實行程題（RT-D1） | R51、R158；`derivation-spec-e2.md` CL-E2-15 (1) |
| E2 沒有知識庫（CL-E2-17） | R147 的最後一句；`derivation-spec-e2.md` CL-E2-17；§9.7 的 `kb` 列。AQ-E2-3 的回答見 C-3 |
| 沒有暮光終不可用與營業時間不明的題 | `decision-20261129-e2d3-sim-dusk-qda.md` 第 2 節的揭露句（逐字）；N26～N28 |
| 規則 3 一次只讀一個縣市（TI-SRC-MULTICOUNTY） | `decision-20261129-e2d4-qda.md` 第 3 節；D-31；N30～N35 |
| 真實預報題都在 2026-12-01，預報 0–39 | `20261128-e2-bank.md` 第 443 行的 C-9；第 368 行；`decision-20261129-e2-wx-fetch-day.md`（`20261128-e2-bank.md` 第 300 行的引用） |
| 方案 A／B 的敏感度分析沒有資訊 | CL-DOC-8 (3)（逐字）；R135、R136；audit F-1 |
| 路線取得的請求頻率與通用的 User-Agent | N41（＝`decision-20261128-doc-lic-qda.md` C-1 (1) 指定的句子）；C-1 (2)、(3)；C-3（TI-LIC-UA） |
| 氣象署每個授權碼的請求上限 NOT VERIFIED（TI-CWA-LIMIT） | `decision-20261128-doc-lic2-qda.md` 第 3 項 |
| OpenStreetMap 出處的逐字寫法與產品的顯示 | `decision-20261128-doc-lic-qda.md` C-5；`decision-20261128-doc-lic2-qda.md` 第 1 項；`20261128-doc-lic.md` 第 122 行與 C-5 |

TI-E2-TIME-SECONDS：derivation §16.2 沒有列出（派工：「if the derivation lists it」），所以沒有加入（C-5）。

### 7.2 更新列（8 列；只改狀態，既有文字不刪除，除了被取代的狀態子句）

| 列 | 修改 | 依據 |
| --- | --- | --- |
| 行程只有 21 趟、E2 只有 12–15 題 | 「對策」欄句尾加現況：15 題（13＋2），每題各執行一次，模擬題表「證據有限」 | R11、R100～R111 |
| 沿線加油站的判定 | 「加油站資料的取得尚未實作（G-SRC，§9.7）」改為站點快照已進 git、正式入口沒有接上 | §9.7 的 `sources`：加油站快照列（SPEC-SRC SRC-6，W-SRC-STATIONS-CONVERT） |
| 行程描述的輸入保護 | 「產品中的真實呼叫目前 BLOCKED」改為「正式入口的真實呼叫目前 NOT RUN」 | §9.7「產品中的真實路線請求與真實 LLM 呼叫：NOT RUN」 |
| Planner 的說明常被拒絕 | 句尾加現況：W-PLN-LIVE-1 與正式 E2 的 A3 以真實 API 執行過；正式入口沒有接上 | `20261128-pln-live-run.md`；R147（GR-3：A3 的產品提示不改） |
| E2 的時間不變題 | 句尾加現況：DD-E2-2、沒有跨時段題、沒有測到的兩種情形 | R151；`derivation-spec-e2.md` 第 5 節 |
| E2 只涵蓋一組凍結的路線 | 句尾加現況：只用 R1～R3、路線由代號給定 | D-31；R147、R150 |
| E2 的模擬天氣情境（CL-S2-10） | 「（第二階段，尚未建立）」改為「（第二階段，2026-11-29 凍結）」；句尾加現況：Q11、Q12 | `20261129-e2-freeze.md`；R96～R100、R148 |
| 加油站是靜態快照 | 現況子句改為站點快照已進 git（2024-05-24、不含台塑），營業時間由呼叫者給定，正式入口沒有接上 | §9.7 的 `sources` 兩列 |

「鄉鎮代號只在南投縣核對」列沒有修改（C-4）。

### 7.3 出處的文字與 W-DOC-LIC 的紀錄（AC(4)）

| 文件中的寫法 | 紀錄 |
| --- | --- |
| 地圖資料 © OpenStreetMap 貢獻者（© OpenStreetMap contributors），以 ODbL 提供，連到 `https://www.openstreetmap.org/copyright` | `decision-20261128-doc-lic-qda.md` C-5 (1)；`20261128-doc-lic.md` 第 81 行與 C-5；`experiments/e2/bank/ATTRIBUTION.md` 第 24 行（逐字） |
| FOSSGIS e.V. 營運的公開 Valhalla；錯誤可在 `https://www.openstreetmap.org/fixthemap` 回報 | C-5 (1)；`20261128-doc-lic.md` 第 82 行；`experiments/e2/bank/ATTRIBUTION.md` 第 25 行（逐字） |
| `experiments/e2/bank/` 中由 OSM 導出的部分依 ODbL 提供 | D-29；`experiments/e2/bank/ATTRIBUTION.md` 第 26 行 |
| 氣象署的三項聲明（提供機關／交通部中央氣象署　資料名稱…；依政府資料開放授權條款－第1版釋出；`https://data.gov.tw/license`） | C-2；`experiments/cwa_probe/results/ATTRIBUTION.md` 第 5～7 行；E2 的資料集代號取自 `experiments/e2/bank/ATTRIBUTION.md` 第 37～39 行（逐字） |
| OSMF 的 Attribution Guidelines 頁沒有取得（請求被重新導向，依規則沒有跟隨） | `decision-20261128-doc-lic2-qda.md` 第 1 項（逐字） |
| 每個授權碼的請求上限 NOT VERIFIED（使用說明所連結的文件沒有取得） | 同一 record 第 3 項 |
| 加油站與鄉鎮界線的出處 | `README.md` 既有的兩列不變（取自快照的 `source`，DOC-6 已核對） |
| 請求頻率的句子 | `decision-20261128-doc-lic-qda.md` C-1 (1) 指定的句子（逐字，與 N41 相同） |

## 8. 用語規則的核對

### 8.1 Checklist（派工的十條；任何違反都是 blocking）

| 規則 | 核對 | 結果 |
| --- | --- | --- |
| `ETA_safe` 不是百分位數或 P90 | 新增行與 README 中 `P90`、`百分位`、`分位數` 的命中都是否定句（第 8.2 節） | 成立 |
| 不宣稱個人配速比 Google Maps 準 | `Google` 的命中都是否定句或「B0 不是 Google Maps」 | 成立 |
| ≥70% 不是官方警特報 | `警特報` 的命中都是「不是官方（的）警特報」 | 成立 |
| 啟發式規則不稱為已驗證 | `已驗證` 的兩個命中是既有列中的否定句（「不宣稱這組設定已驗證」「不宣稱已驗證跨預報時段的正確對齊」）；新列寫「沒有驗證」 | 成立 |
| 隱私不宣稱檔案只留在使用者的電腦上 | `只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟` 都是 0；README 的隱私段沿用 NFR2 的「不進版控」「不送到第三方」 | 成立 |
| 技術檢查與 Pilot 不寫成 E1 Lite／E2 的結果 | Pilot 的每一處都寫「不是 E2 的結果」，§11 不列 Pilot 的任何答案或指標；技術檢查的段落位元相同 | 成立 |
| 模擬天氣不寫成真實 | Q11、Q12 的每一處都寫模擬、另成一表、不是氣象署的預報、不用來改變 H2 | 成立 |
| H2 不寫成「證明」或「否定」 | 新增行與 README 的 `證明`、`否定`、`proved`、`refuted` 都是 0；H2 只出現「不支持 H2」（報告原句） | 成立 |
| 現況與計畫分開 | 現況句都以「現況（日期）」或在 §9.7 的狀態欄呈現；§6.3 的設計原文沒有改寫；D-7 的預定日期維持在原句中，實際日期只在現況句 | 成立 |
| 沒有座標、行程代號、騎乘日期 | 第 9.6 節 | 成立 |

### 8.2 掃描（E-4）

對 `git diff -U0 -- DESIGN.md` 的 137 個新增行與 `README.md` 全文計數（commit 前的工作目錄，等於 `3da7fd7`）：

| 詞 | 新增行 | README | 分類 |
| --- | ---: | ---: | --- |
| `P90` | 1 | 0 | 否定句（「不是 P90」） |
| `百分位`／`分位數` | 1／1 | 1／1 | 否定句 |
| `警特報` | 2 | 2 | 否定句 |
| `Google` | 1 | 2 | 否定句 |
| `已驗證` | 2 | 0 | 否定句（既有列的原文，只因同一列更新狀態而出現在 diff 中） |
| `驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent` | 0 | 0 | — |
| `PASS` | 26 | 0 | audit 的 Verdict 引用、「沒有任何一項是 PASS」、規則 3 的判定結果（「規則 3 為 PASS」「不是錯誤的 PASS」「規則 3 都是 PASS」）；沒有用在 AB、OC-1、E2 或產品 |
| `完成` | 9 | 0 | 「未完成項目」的標題、Pilot 的設計原文（12/4 之前完成）、「沒有完成而不計入的題目」、驗收標準 2 的「完成 15／15 題」（§16.2 指定的寫法）、TI-RTE-THROTTLE 的「完成之前」、Change Log 的「已完成的 E2 項目」；沒有用來描述產品或啟發式門檻 |
| `支持` | 3 | 1 | 都是報告原句「不支持 H2」 |
| `準確` | 3 | 1 | 否定句（「不是預報準確度的驗證」「時間準確度不在 E2 的結論內」「不宣稱比 Google Maps 準確」） |

沒有未分類的命中。`DESIGN.md` 的其他部分不在本次的 diff 中，沿用 DOC-5～DOC-7 的掃描與 audit。

## 9. Verification（self-verification；不是 independent audit）

### 9.1 保留的文字（DD-DOC-4、E-5、AC(5)）

以 scratchpad 的 `verify_doc8.py` 與一段雜湊腳本比較 `d5f157b` 的 `DESIGN.md`（`18799ce9…6834`）與修改後的版本（`7cf49aa55b783706fcf3b9b3bb66349b0275f7b81b7604913087727182795f9a`）。章節以行首的 `#`～`###` 切開（兩版本都是 44 節，標題只有 §9.7 的日期改變）：

| 區塊 | 方法 | 結果（兩版本的 SHA-256） |
| --- | --- | --- |
| 不在範圍內的 37 節的串接（§1～§6.2、§7～§9.1、§9.3～§9.6、§10、§13.1～§13.5 等） | 字串相等 | 相同，`5927af35e5c18e495de13e032c5f85372854421a67cd6f5c42b83fc83d3d477d` |
| §8 的 Algorithm 1 區塊（`text` fence） | 擷取 fence | 相同，`698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` |
| §3、§3.1 的兩個 Mermaid 區塊 | 擷取 fence | 相同，`2e32b9d88e324b0603e5f7cc530d3998edb8f9c69403632472c2cf61ac88258f` |
| `### 13.1` 到檔尾（§13.1～§13.5） | 字串相等 | 相同，`e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` |
| 檔首 2026-11-28、2026-11-26、2026-11-15 的三個歷史區塊（`> **現況（2026-11-28` 到 `## 目錄` 之前） | 字串相等 | 相同，`6287369854d1b8bf3eec844a3eabe7fffef367380f59aac966b7fc74b3862033` |
| §11 的「E1 Lite 的結果」段 | 字串相等 | 相同，`10cbfbffe3991c0b64af0515a2491c325c047bfaa163a84b64b3093ec1f487e6` |
| §11 的技術檢查段落、表與說明（`**技術檢查…**` 到 `## 12.`） | 字串相等 | 相同，`b7ed017f8b080e64a2eb61ac18df87fe677a3dcfb3abd8f869ef876e3dc6ec6e` |
| §12 的 Future Work 一行 | 字串相等 | 相同，`d32e459de07e806c9b38bee53cc7758dcbca72e82ed5f5ad4de50bca6d25b012` |
| §6.3 | 逐行比較 | 112 行對 112 行，只有 3 行不同（現況句、第 899→909 行的句尾追加、Pilot 的現況子句）；其餘 109 行（設計與驗收標準）相同 |
| §9.2 | 逐行比較 | 行數相同，只有 `experiments/e2_data` 與 `experiments/cwa_probe`／`pln_live` 兩列不同 |
| Change Log 表 | 逐行比較 | 既有各行是新表的前綴，新增 1 行 |
| §12 表 | 逐行比較 | 舊表 53 列的第一欄都還在；45 列位元相同，8 列只改狀態（第 7.2 節）；新表 67 列 |

### 9.2 範圍（E-5、AC(6)）

- 修改的檔：`DESIGN.md`、`README.md`（`git diff --stat`：`DESIGN.md | 175`、`README.md | 46`，`2 files changed, 170 insertions(+), 51 deletions(-)`；`--numstat`：`137 38 DESIGN.md`、`33 13 README.md`）。
- `git diff -U0 -- DESIGN.md` 的 25 個 hunk（舊檔的行）：`-2,0`（檔首）；`-820`、`-899`、`-911`（§6.3，第 816～926 行）；`-1133,2`（§9.2，第 1116～1137 行）；`-1295`～`-1359` 的 10 個 hunk（§9.7，第 1295～1360 行）；`-1434`、`-1439`、`-1548,0`（§11，第 1432～1562 行）；`-1570`～`-1606,2` 的 7 個 hunk（§12，第 1563～1621 行）；`-1670,0`（Change Log 表尾，`### 13.1` 在第 1672 行）。每一個 hunk 都在 DOC-8 的區段內。
- `README.md` 是全文（DOC-8 的區段）；11 個 hunk。
- 換行：兩個檔在工作目錄中以 LF 寫出（`core.autocrlf` 是 `true`，git 對工作目錄的 LF 檔給出換行的警告，commit 的 blob 是 LF）；commit 後的核對見第 9.7 節。

### 9.3 §6.3 的原句（AC(7)）

- 第 899 行（舊檔）以 `**方案 A 與方案 B 的敏感度分析（2026-11-15 裁決，O-5；…` 開頭、以「方案 B 的判定和方案 A 一樣要有合成案例與人工驗算。」結尾。新檔第 909 行以舊行的全部位元組為前綴（腳本：`n899.startswith(l899)` 是 True），追加的部分與 CL-DOC-8 (1) 引號內的文字相等（True）。原行的 SHA-256 在兩版本都是 `9ee2a13f389002ba490d0432291a87e326b0df94574946e71997cfbb8aabbc75`。
- 句子之間沒有加空白或換行，與該段落其他句子的接法相同。

### 9.4 測試與契約 CLI（E-1）

- `git grep -l -e "DESIGN.md" -e "README.md" tests` → 13 個檔：`test_app_page.py`、`test_contracts.py`、`test_e1_analysis_plan.py`、`test_e1_freeze.py`、`test_e2_analysis_plan.py`、`test_e2_analysis_plan_v2.py`、`test_e2_analysis_plan_v3.py`、`test_e2_groups.py`、`test_e2_runner.py`、`test_pace_table.py`、`test_pln_live.py`、`test_sources_road_events.py`、`test_streamlit_theme.py`。`README.md` 的命中都是測試在暫存目錄中自己寫出的合成檔或授權路徑的拒絕案例（`test_e1_freeze.py:464`、`test_e2_runner.py:405,1565-1566`、`test_pln_live.py:258,263`），不讀 repo 的 `README.md`。
- 執行：**完整 pytest**（這 13 個檔都包含在內；`test_app_*.py` 使用 Streamlit 的 AppTest，不需要網路）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（主 checkout、既有的 `.venv`，`DESIGN.md`／`README.md` 是本次的版本、尚未 commit）→ **`15841 passed in 890.25s (0:14:50)`**，exit 0；輸出中沒有 skipped 或 xfail。這次執行開始之後，§6.3 的一句與 `README.md` 的三句還有修改，所以在最終內容（`DESIGN.md` `7cf49aa5…5f9a`、`README.md` `8ed95092…344b`）上重跑上列 13 個檔：**`2123 passed in 383.21s (0:06:23)`**，exit 0。
- 契約 CLI：`PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` → `derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK`，exit 0。

### 9.5 README「執行」一節的指令（§15.2 How to Run）

在 `d5f157b`（加上本次未 commit 的文件修改；程式相同）的主 checkout、既有的 `.venv`：

| 指令 | 結果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q` | 第 9.4 節（加 `-p no:cacheprovider`，避免在 repo 中寫快取） |
| 契約 CLI | 四項 `OK`，exit 0 |
| `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py` | 加 `--server.port 8611 --server.headless true` 啟動；`http://localhost:8611/_stcore/health` 回 `ok`；之後停止 |
| `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py` | 加 `--server.port 8612 --server.headless true`；health 回 `ok`；之後停止 |
| `python -m http.server 8765 --bind 127.0.0.1 --directory prototype` | 以 `.venv/Scripts/python.exe` 執行；`http://127.0.0.1:8765/` 回 HTTP 200；之後停止 |

結束後 `netstat` 沒有這三個連接埠的 LISTENING。安裝的兩行需要連到 PyPI，沒有重新執行（README 照實寫 2026-11-27 的執行）。

### 9.6 私有資料與憑證（H-2、H-1；E-6）

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**（commit 前與 commit 後都是 0，第 9.7 節）。
- `git diff -U0 -- DESIGN.md README.md` 的新增行：座標樣式（兩個帶四位以上小數的數字並列）1 個命中，是金額（「US$0.205356）與 Pilot（US$0.46264）」），不是座標；`C:/Users`、`C:\Users`、OS 使用者名稱、`AppData`、`scratchpad`、`data/private`、`data/bmw`、`sk-ant-`、`.gpx`、`.fit`、`trip_id` 都是 0。
- 新增行中的日期：2024-05-24（資料集的更新日期）、2026-11-15、11-18、11-27、11-28、11-29、12-01（題目的規劃日期）、12-03、2027-01-31（日出日沒資料的範圍）；都是工作、資料或題目的日期，沒有騎乘日期。
- E2 的路線在文件中只以 R1～R3 的代號出現；沒有新增路線或地標的名稱。
- 本 Executor 沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有讀 `../e2-run-output/`、`../e2-freeze-data/`。

### 9.7 Commit 之後的核對

- Commit `3da7fd7`（`3da7fd72953d04bccdc3cb582aa23173557edb65`，parent `d5f157b`），以 `git commit --only -m … -m … -- DESIGN.md README.md` 建立；commit 之前 `git diff --cached --name-only` 是空的。
- `git diff --name-only d5f157b 3da7fd7` → `DESIGN.md`、`README.md`。
- Commit 中的 blob：`DESIGN.md` SHA-256 `7cf49aa55b783706fcf3b9b3bb66349b0275f7b81b7604913087727182795f9a`、`README.md` `8ed950928b2275a9abfdfd741da80c80d98b559c96242efdf6d5556efc7f344b`；兩者都沒有 CR，與工作目錄的檔位元相同（就是第 9.1 節核對的版本）。
- Commit message：第一行 `[Modify] – …`（en-dash），空一行之後是 `[Additions]`／`[Modification]`／`[Fix]` 的各行；沒有 `Co-Authored-By` 或工具的標記（`git log -1 --format=%B | grep -ciE "co-authored|claude"` → 0）。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0。
- `git status --short`：只有本 worklog（未追蹤，之後 commit）與 `docs/review/ui-delta-review-20261120.zip`（未追蹤，沒有 stage）。

## 10. Decisions and assumptions

- **D-75-1 檔首的做法**：照 DOC-6 的做法新增 2026-12-03 的區塊、把 2026-11-28 的區塊逐字保留並標為歷史（DD-DOC-4 的「檔首現有的狀態說明逐字保留」）。新區塊的「已實作」項只寫「與下面 2026-11-28 的紀錄相同」，因為 `b4ed9c6..d5f157b` 沒有 `.py` 的變更（`git log b4ed9c6..HEAD -- src app experiments tests pyproject.toml` 只有 8 個資料、清單與結果檔的 commit）。
- **D-75-2 §6.3 的狀態陳述**：「§6.3 的狀態陳述」讀作第 820 行的現況句與第 911 行的「Pilot 目前 NOT RUN」。第 866 行的「（現況：…DD-E2-2…）」仍然正確，沒有改；第 909、915 行 D-7 的預定日期是加句的決定內容（不是現況陳述），沒有改，實際日期寫在第 830 行的現況句。
- **D-75-3 §9.7 第二表**：已執行或已建立的 E2 項目（W-E2-WX、W-E2-DATA-RUN／TOWN-RUN、W-E2-BANK、W-E2-FREEZE、W-E2-PILOT、W-E2-RUN）從「未完成」表移到第一表；AQ-E2-3 的列改併入 `kb` 列的說明（E2 在沒有知識庫的情況下凍結與執行），不寫 AQ-E2-3 已有回答（C-3）；「氣象署開放資料的授權條款與出處文字 NOT VERIFIED」列改為仍未核對的 TI-CWA-LIMIT，出處本身已由 W-DOC-LIC 與 W-SRC-ATTR 寫定；新增 TI-SRC-MULTICOUNTY、TI-RTE-THROTTLE 與 E2 的實際帳單三列，因為它們是 E2 與出處的紀錄中仍未解決的項目。
- **D-75-4 §11 的表格**：三張結果表與敏感度分析表全部逐字收錄（不只主要結果表），以便 §16.2 範圍 (1) 的「N＝13 與 N＝15 的分類」與「Q11、Q12 分開寫」都能逐字對到報告；報告每張表之後重複的揭露只在主要結果表之後摘要一次，並寫明原文見報告。S-2 以引用加 CL-DOC-8 (2) 的說明呈現（不省略，以免讀者自己從報告讀到 S-2 而沒有說明）。
- **D-75-5 出處的位置**：`DESIGN.md` 沒有分配給 DOC-8 的資料來源章節（§5 不在範圍內），所以 E2 的資料出處寫在 §11「E2 的資料出處」段、§9.7「外部資料與服務的出處」列與 §12 的 OSM 出處列；完整的表在 `README.md`（C-2）。
- **D-75-6 §12 中與 E2 無關的過時狀態**：DOC-8 擁有 §12。三處過時的現況子句（加油站資料的取得「尚未實作」兩處、輸入保護的「BLOCKED」）與一處沒有反映 W-PLN-LIVE-1／E2 的 A3 的說明，依 §9.7 的現況只改狀態子句或在句尾加現況，沒有刪除限制（C-8）。
- **D-75-7 README 的執行紀錄**：README 的「執行」一節寫 2026-11-28 的執行（§10）與本次在 `d5f157b` 上的再執行；本次的偏離（連接埠、`http.server` 用 `.venv` 的 Python）記在第 9.5 節與 C-7。
- **D-75-8 新的外部連結**：`https://www.openstreetmap.org/copyright` 與 `https://www.openstreetmap.org/fixthemap` 是 §16.2 範圍 (3) 要求的出處連結，文字與兩個 `ATTRIBUTION.md` 逐字相同；依 CL-DOC-7 沒有發出網路請求，可用性 NOT VERIFIED（C-6）。

## 11. Concerns

- **C-1（給 Design Authority）**：`DESIGN.md` §10「需要授權、本次沒有執行」表的 E2 列仍寫「**NOT RUN**。需要第二階段凍結的題庫與資料（尚未完成，§9.7）…」，「已驗證的步驟」的前言也只寫 2026-11-28。§10 不在 DOC-8 的區段內（DD-DOC-1 分配給 DOC-4／DOC-6），所以沒有修改；README 寫明「該表的狀態欄是 2026-11-28 的紀錄，各項的現況以 §9.7 為準」。是否以 SIA 前的 work item 同步 §10，由 DA 決定。
- **C-2（給 Design Authority）**：§16.2 範圍 (3) 寫「`README.md` 與 `DESIGN.md` 的資料來源」，但 `DESIGN.md` 的資料章節（§5）不在 DOC-8 的區段內。本次把 E2 的出處放在 §11、§9.7 與 §12（D-75-5）。請 DA 確認這個位置符合範圍 (3)，或指定 §5 的處理。
- **C-3（給 Design Authority；記錄）**：CL-E2-17 (2) 要求知識庫在第二階段之前沒有完成並經審查時，第二階段在 AQ-E2-3 有回答之前不進行。本次讀到的紀錄（`decision-20261127-acceptor-authorizations.md`、`decision-20261129-*.md`、run record 事件 283～310、W-E2-FREEZE 的 worklog 與 audit）中沒有找到 AQ-E2-3 的回答。文件只寫 E2 在沒有知識庫的情況下凍結與執行與報告的揭露，沒有寫 AQ-E2-3 已有回答。紀錄是否在其他位置，請 DA 或 Orchestrator 核對。
- **C-4（記錄）**：§12「鄉鎮代號與氣象署鄉鎮預報的對應只在南投縣核對」列的「預定：臺中市、嘉義縣、嘉義市在 E2 的真實預報取得（W-E2-WX）時核對；尚未執行」。W-E2-WX 已執行，但本次讀到的紀錄中沒有找到這項核對的結果，所以沒有修改這一列（不推定已核對或未核對）。SIA 可以一併核對。
- **C-5（記錄）**：TI-E2-TIME-SECONDS（`decision-20261129-e2-forecast-seconds.md`）沒有列在 derivation §16.2，依派工沒有加入 §12。
- **C-6（記錄）**：兩個新的外部連結的可用性 NOT VERIFIED（CL-DOC-7；D-75-8）。
- **C-7（記錄）**：README「執行」一節的再執行有兩處沒有照文字：Streamlit 以 `--server.port 8611／8612 --server.headless true` 啟動（避免與其他程序的 8501 衝突、不自動開啟瀏覽器；`.streamlit/config.toml` 本身已是 headless），原型伺服器以 `.venv/Scripts/python.exe` 執行；回應都正常。
- **C-8（記錄）**：§12 中四處與 E2 無關的狀態更新（D-75-6）。它們只更新現況，依據都是 §9.7 已記錄的狀態；Reviewer 若認為超出 §16.2，可以只撤回這四處而不影響其他內容。
- **C-9（給 Design Authority；記錄）**：CL-DOC-8 (1) 的固定句寫「模擬預報題中沒有一題的方案 A 與方案 B 結果不同」；audit F-1 記錄 Q12 的規則 3 結果在兩個方案下不同（UNKNOWN 對 PASS），而預期狀態相同、兩個數都是 0。依派工逐字使用 CL-DOC-8 的文字（§6.3 第 909 行），§11 與 §12 的寫法都只說「兩個數都是 0」「沒有使兩個方案的結果不同」，沒有另外的推論。

## 12. 回報摘要

- 狀態：**DONE_WITH_CONCERNS**。
- Commits：文件 `3da7fd7`；本 worklog 在之後的 record-only commit。沒有 push。
- 剩餘工作：SPEC-DOC v2 的 Spec Integration Audit（DOC-5～DOC-8）與 DA 的 phase acceptance（§16.2「之後」列）；C-1～C-3、C-9 交 DA。

## 13. Targeted correction（cycle 1，R1 之前；CL-DOC-9；只追加，第 0～12 節不改寫）

| 欄位 | 內容 |
| --- | --- |
| 依據 | Orchestrator 的 targeted correction 指示（事件 312 之後）；`derivation-spec-doc.md` §16 的 **CL-DOC-9**（`8ff3e59`）；D-36（`decision-20261127-acceptor-authorizations.md` 第 10 節，`60b3a25`） |
| 起點 | HEAD `60b3a25`（`60b3a2575f6a7a6d213caa2ce7877ca2740e5229`）；`DESIGN.md`、`README.md` 與 `3da7fd7` 的內容相同（`7cf49aa5…5f9a`、`8ed95092…344b`） |
| Subject | commit **`12aff6d`**（parent `60b3a25`）：`DESIGN.md` blob SHA-256 `2ce722fbdc7ff59535fb547ce9a948a44c0dc5e02124217b251cf31515d86dcd`、`README.md` `4f59cf26ee7e407735179dcb29dc090078b08b04350c05ae5484461474ed9f09`；兩者沒有 CR，與工作目錄位元相同 |
| 狀態 | **DONE**（第 11 節的 C-1、C-3、C-9 由 CL-DOC-9 處理；C-2 由 CL-DOC-9 (3) 接受） |
| Binding | 同一個 agent（agentId `a526fbb3cb3970bfb`，`gov-executor`，`claude-opus-5-5`／`high`）續做；沒有 bounded assignments |

### 13.1 變更（舊文字 → 新文字）

所有替換都由腳本以「舊字串恰好出現一次」的斷言執行；CL-DOC-9 的三段文字由腳本從 `derivation-spec-doc.md` 的 CL-DOC-9 列的「」中直接擷取，不重打。

| # | 位置（`12aff6d` 的行） | 舊文字（`3da7fd7`） | 新文字 | 依據 |
| --- | --- | --- | --- | --- |
| 1 | `DESIGN.md` §6.3 第 909 行，原句之後 | CL-DOC-8 (1) 的句子（「…模擬預報題中沒有一題的方案 A 與方案 B 結果不同（Q11 在兩個方案下都是 FAIL），模擬預報那一列是 0／0；…」） | CL-DOC-9 (1) 的 §6.3 替換句（「…模擬預報那一列的兩個數都是 0：Q11 在兩個方案下都是 FAIL；Q12 的規則 3 在方案 A 是 UNKNOWN、在方案 B 是 PASS，但它不是額外的規則 3 FAIL，兩個方案的預期狀態也都是 CONDITIONAL。上一句『必然至少是 1』…」），逐字 | CL-DOC-9 (1) |
| 2 | `DESIGN.md` §12「方案 A／B 的敏感度分析在本次的題目上沒有資訊」列的「限制」欄（第 1701 行） | CL-DOC-8 (3) 的句子（「…真實預報題沒有規則 3 的 FAIL，模擬題的設計沒有使兩個方案的結果不同（audit F-1）。」） | CL-DOC-9 (1) 的 §12 替換列（「…真實預報題在兩個方案下的規則 3 都是 PASS；模擬題中 Q11 …，Q12 的規則 3 雖然不同（方案 A UNKNOWN、方案 B PASS），但不是額外的 FAIL、預期狀態也相同，所以兩列的『額外的規則 3 FAIL』與『由可行轉為不可行』都是 0（audit F-1）。」），逐字；同列「對策」欄的引用由「CL-DOC-8」改為「CL-DOC-8、CL-DOC-9」 | CL-DOC-9 (1) |
| 3 | `DESIGN.md` §11 第 1623 行，S-2 之後的說明 | 只寫「模擬的 Q11 在兩個方案下都是 FAIL」 | 在該說明的句末（引用的括號之後）加 CL-DOC-9 的句子「Q12 的規則 3 在兩個方案下不同（UNKNOWN 與 PASS），但不計入這兩個數」並標「（CL-DOC-9）」 | CL-DOC-9 (1) |
| 4 | `DESIGN.md` §10「需要授權、本次沒有執行」表的 E2 列（第 1440 行），只改「狀態與所需的授權」欄 | 「**NOT RUN**。需要第二階段凍結的題庫與資料（尚未完成，§9.7）、RB-4 的子額度與專題負責人的執行指示；`verify` 與 `run` 以 `--research-dir` 讀研究用配速表（RB-7，D-25 授權的兩個檔）」 | 「**已正式執行一次**（2026-12-03，W-E2-RUN，D-34、D-35；結果見 §11）。之後的任何執行都需要 RB-4 的子額度與專題負責人的執行指示；`verify` 與 `run` 以 `--research-dir` 讀研究用配速表（RB-7，D-25 授權的兩個檔）」 | CL-DOC-9 (2)（第 11 節的 C-1） |
| 5a | `DESIGN.md` §9.7 的 `kb` 列（第 1332 行） | 「E2 在沒有知識庫的情況下凍結與執行：A2 沒有知識庫工具，A3 的說明沒有出處（E2 報告的揭露，§12）。」 | 「E2 在沒有知識庫的情況下執行（A2 沒有知識庫工具，A3 的說明沒有知識庫的出處），依 D-36（`decisions/decision-20261127-acceptor-authorizations.md` 第 10 節；在正式 E2 執行之後才記錄），報告與 §12 揭露。」 | CL-DOC-9 (4)；D-36 |
| 5b | `DESIGN.md` §12「E2 沒有知識庫（CL-E2-17）」列（第 1697 行） | 「限制」欄「…不存在：A2 沒有知識庫工具，A3 的說明沒有出處。」；「對策」欄以「知識庫尚未實作（§9.7）」結束 | 「限制」欄改為「…不存在：E2 在沒有知識庫的情況下執行（A2 沒有知識庫工具，A3 的說明沒有知識庫的出處）。」；「對策」欄句尾加「依 D-36（…第 10 節），AQ-E2-3 的回答是 (A)：在沒有知識庫的情況下凍結與執行 E2 並揭露；這一列在正式 E2 執行之後才記錄（程序上的缺口，CL-DOC-9 (4)）」 | CL-DOC-9 (4)；D-36 |
| 5c | `DESIGN.md` §9.7 前言（第 1307 行）的專題負責人決定 | 「D-1～D-35」 | 「D-1～D-36」 | D-36 |
| 6a | `README.md` 第 32 行（「結果摘要」的敏感度說明） | 「真實預報題沒有規則 3 的 FAIL（…0–39），模擬題的設計也沒有使方案 A 與方案 B 的結果不同，所以…」（與 CL-DOC-8 (3) 同樣的錯誤事實） | 「真實預報題在兩個方案下的規則 3 都是 PASS（…0–39）；模擬題中 Q11 在兩個方案下都是 FAIL，Q12 的規則 3 雖然不同（方案 A UNKNOWN、方案 B PASS），但不是額外的 FAIL、預期狀態也相同。所以敏感度分析的兩個數都是 0，…」 | CL-DOC-9 (1)（README 受影響） |
| 6b | `README.md` 第 96 行 | 「（該表的狀態欄是 2026-11-28 的紀錄，各項的現況以 §9.7 為準）」 | 「（該表的狀態欄除了 E2 那一列都是 2026-11-28 的紀錄，各項的現況以 §9.7 為準）」 | 第 4 項使原句不再正確 |

檔首、§9.2 與 Change Log 沒有修改（Change Log 的 DOC-8 列寫「依 CL-DOC-8 在敏感度分析的段落句尾之後加一句（原句不改）」，句子的位置與做法不變，沒有改寫該列）。`README.md` 沒有提到知識庫，所以第 5 項不影響它。

### 13.2 範圍與保留的文字

- `git diff --stat 9094530 12aff6d -- DESIGN.md README.md`（等於 `3da7fd7..12aff6d` 的兩個檔）：`DESIGN.md | 14`、`README.md | 4`，`9 insertions(+), 9 deletions(-)`。`git diff -U0` 的 hunk：`DESIGN.md` 的 `-909`、`-1307`、`-1332`、`-1440`、`-1623`、`-1697`、`-1701`（各一行換一行）；`README.md` 的 `-32`、`-96`。就是上表的各處。
- 以章節切開比較 `3da7fd7` 與新版本：44 節中只有 §6.3、§9.7、§10 的「需要授權、本次沒有執行」小節、§11、§12 五節不同，各節內的行數不變、不同的行就是上表的行；其餘 39 節的串接位元相同。§10 的其他小節（`## 10. How to Run` 的前言、「已驗證的步驟」、「需要網路、本次沒有重新執行」）與該表的其他列都沒有改，HR-\* 的內容不變。
- 保留區塊的 SHA-256（`d5f157b`、`3da7fd7`、新版本三者相同）：Algorithm 1 區塊 `698acddebff6343c…`、兩個 Mermaid 區塊 `2e32b9d88e324b06…`、`### 13.1` 到檔尾 `e8d2e24c0099436e…`、檔首的三個歷史區塊 `6287369854d1b8bf…`、§6.3 第 899 行的原句 `9ee2a13f389002ba490d0432291a87e326b0df94574946e71997cfbb8aabbc75`（新檔第 909 行仍以它為前綴）。
- 逐字核對（腳本）：§6.3 第 909 行原句之後的文字等於 CL-DOC-9 的 §6.3 替換句（True）；§12 該列的「限制」欄等於 CL-DOC-9 的 §12 替換列（True）；CL-DOC-9 的 Q12 句子在 §11 中（True）。
- 用語與私有資料（新增的 9＋2 行）：`P90`、`百分位`、`警特報`、`Google`、`已驗證`、`證明`、`否定`、`只留在`、`不離開本機`、`完成` 都是 0；`PASS` 7 個命中都是規則 3 的判定結果或「不把…記為 PASS」的否定句。座標樣式 0；`C:/Users`、OS 使用者名稱、`data/private`、`sk-ant-` 0。`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0。

### 13.3 測試

- 讀取文件的 13 個測試檔（第 9.4 節的同一份清單，`git grep -l -e "DESIGN.md" -e "README.md" tests`），在最終內容上：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider <13 個檔>` → **`2123 passed in 314.51s (0:05:14)`**，exit 0；沒有 skipped 或 xfail。
- 契約 CLI：四項 `OK`，exit 0。
- 完整 pytest 沒有重跑（只改文件；第 9.4 節的完整執行之後沒有程式變更）。

### 13.4 Commit

- 文件：`12aff6d`，`git commit --only -m "[Modify] – Apply the CL-DOC-9 correction to the DOC-8 text (Issue #75)" -m "[Fix] …" -- DESIGN.md README.md`；commit 之前 `git diff --cached --name-only` 是空的；message 沒有 attribution（`grep -ciE "co-authored|claude"` → 0）。
- 本節在之後的 record-only commit。沒有 push；`docs/review/ui-delta-review-20261120.zip` 沒有 stage。

## 14. 結案（R1 之後；只追加，第 0～13 節與 `DESIGN.md` 都不改寫）

| 欄位 | 內容 |
| --- | --- |
| R1 | `docs/governance/records/audit/issue-75-c1-r1.md`（commit `414f132`，run record 事件 314 之前的 commit）；`primary_reviewer`：agy；受審 subject：worktree 的 detached HEAD `d5472eb`，BASE `d5f157b`，實作 commit `3da7fd7` 與 `12aff6d` |
| Verdict | **PASS**，blocking 0；第 11 節的 C-4～C-8 都判為可以接受 |
| 完整 pytest（Orchestrator 在全新的 worktree，`d5472eb`） | `15841 passed` |
| 最終 subject | `DESIGN.md`、`README.md` 是 `12aff6d` 的版本（blob SHA-256 `2ce722fb…6dcd`、`4f59cf26…9f09`）；本節之後沒有修改 |
| 狀態 | **DONE** |

### 14.1 R1 的 findings（都是 Low、non-blocking，disposition 是 Accept-as-is）

| ID | 內容 | 本 Executor 的處理 |
| --- | --- | --- |
| R1-75-01 | Change Log 的 DOC-8 列（`DESIGN.md` 第 1769 行）在 `12aff6d` 之後沒有補上 CL-DOC-9、§10 E2 列的更新與 D-36 的引用（只寫 CL-DOC-8） | 不修改（Accept-as-is）。這三項的依據與逐處的變更記在第 13 節 |
| R1-75-02 | §12「Planner 的說明常被拒絕，只顯示固定模板」列（第 1679 行）保留原句「…產品中的真實 LLM 呼叫 BLOCKED（W-PLN-LIVE）…」，並在句尾附加現況 | 不修改（Accept-as-is）。附加的「現況」句是第 7.2 節的狀態更新（D-75-6、C-8）；原句依「既有的列不刪改，只更新狀態」保留 |

### 14.2 第 11 節 concerns 的結果

| Concern | 結果 | 依據 |
| --- | --- | --- |
| C-1（§10 的 E2 列） | 已處理：CL-DOC-9 (2) 把 §10 的 E2 那一列加入 DOC-8 的區段；`12aff6d` 把它改為已正式執行並指向 §11（第 13.1 節第 4 項） | `derivation-spec-doc.md` §16 CL-DOC-9 (2) |
| C-2（出處的位置） | 接受：§5 不分配給 DOC-8；E2 的出處在 §11、§9.7、§12、`README.md` 與兩個 `ATTRIBUTION.md` | CL-DOC-9 (3) |
| C-3（AQ-E2-3） | 已處理：DA 確認措辭正確並記錄程序上的缺口；AQ-E2-3 依 D-19 採 (A)，記為 **D-36**（在正式 E2 執行之後才記錄，E2 不重跑）；`12aff6d` 在 §9.7 與 §12 引用 D-36（第 13.1 節第 5 項） | CL-DOC-9 (4)；`decision-20261127-acceptor-authorizations.md` 第 10 節的 D-36 |
| C-4（鄉鎮代號的核對） | R1 判為可以接受；該列沒有修改 | `issue-75-c1-r1.md` |
| C-5（TI-E2-TIME-SECONDS 不在 §16.2） | R1 判為可以接受 | 同上 |
| C-6（新的外部連結 NOT VERIFIED） | R1 判為可以接受 | 同上；CL-DOC-7 |
| C-7（README 再執行時的連接埠與 Python） | R1 判為可以接受 | 同上 |
| C-8（§12 的四處非 E2 狀態更新） | R1 判為可以接受（與 §9.7 的事實相符）；相關的 R1-75-02 見第 14.1 節 | 同上 |
| C-9（CL-DOC-8 (1) 的事實） | 已處理：DA 確認 CL-DOC-8 的「沒有一題的結果不同」是錯的（Q12 的規則 3 是 UNKNOWN 對 PASS，只是不計入兩個數），以 CL-DOC-9 (1) 的文字替換 §6.3 的加句、§12 的列，並在 §11 補 Q12 的句子；`README.md` 同步（第 13.1 節第 1～3、6a 項） | CL-DOC-9 (1) |

### 14.3 剩餘

- 本 Ticket 沒有剩餘的工作。之後是 SPEC-DOC v2 的 Spec Integration Audit（DOC-5～DOC-8）與 Design Authority 的 phase acceptance（§16.2 的「之後」列），不屬本 Executor。
- 本節以 `git commit --only` 只 commit 本檔；沒有 push。
