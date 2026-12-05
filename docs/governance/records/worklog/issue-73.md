# Worklog — Issue #73（DOC-6）：`DESIGN.md` 的現況、實作對應、How to Run 與 `README.md`

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-6（GitHub Issue #73），SPEC-DOC v2 第一部分（W-DOC-FINAL）的 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-doc.md` §15.1；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 257 是本次派工；與 DOC-5（#72）並行。本 Executor 沒有修改、沒有 stage run record） |
| 高風險類別 | **H-3**、**H-2**（§15.3 DOC-6 的標示）；本 worklog 第 0 節逐項判定 |
| 狀態 | cycle 1：實作 commit **`a5a138d`** 完成：**DONE_WITH_CONCERNS**（第 10 節；C-1 交 DA） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `b4ed9c6`。工作期間 DOC-5 的 Executor、Orchestrator 與 DA 在同一 checkout 加了 commit（`63335d5`、`c5b4e45`、`a44cc50`、`18a63d9`、`15c6cca`）；實作 commit 的 parent 是 `15c6cca` |
| 受審 subject | 實作 commit **`a5a138d`**（只有 `DESIGN.md`、`README.md`）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 0. 高風險類別的判定（`decision-20261117-high-risk-categories.md` 第 3、4 節；結案前以最終 diff 重新判定，結果相同）

| 類別 | 判定 | 依據與 self-verification（第 5 節的核對範圍） |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及（文字層面已核對）** | 沒有修改程式；文件只寫「金鑰只放在未追蹤的 `.env`，由專題負責人填入」與變數名稱 `CWA_API_KEY`（D-14 已記錄的名稱，不是值）。新增行掃描 `sk-ant-`、`CWA_API_KEY=` 為 0 筆（第 8.6 節）；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` = 0。沒有任何 API 呼叫、沒有支出 |
| H-2 私有騎乘資料與位置 | **涉及**（3.2 第 4 項：文件中的位置、路徑與隱私說明） | 新增行沒有座標樣式、`C:/Users`、`D:/`、`data/private`、`data/bmw`、`.gpx`、行程代號（`T` 加三位數）、使用者名稱（第 8.6 節）；私有路徑沒有新增；E2 的路線只以「四條公開路線」「公開地標」稱呼，沒有寫地標座標；隱私文字沿用 NFR2 的形式，沒有「只留在本機」之類的說法（第 8.5 節） |
| H-3 實驗與宣稱的誠信 | **涉及**（3.3 第 3、4 項：狀態、已執行／未執行的陳述與用語） | 每一句現況都有來源（第 7 節）；E1 Lite 只寫「已正式執行一次、結果見 §11」，§9.7、§6.2、§10 沒有任何數字；E2 只寫 NOT RUN 與凍結狀態；技術檢查（結構探測、W-PLN-LIVE-1）都標明不是 E1 Lite／E2 的結果、不是產品的驗證；用語清單（第 8.5 節） |
| H-4 決策關卡的 fail-closed 語義 | **不涉及** | 沒有修改 Validator、規則、工具或路線採用的程式；文件中規則的定義不變（DD-DOC-4，第 8.3 節） |

依該 record 第 5 節，Formal 的每票 audit 本來就必要；audit 由 Orchestrator 依 Bindings 第 3.7 節派工，本 Executor 不派。

## 1. Contract reference

契約鏈：OC-1 → SPEC-DOC v2 → Issue #73。

| 層 | 檔案或位置 | 識別（`git show a5a138d:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-DOC v2＝v1＋§15，`docs/governance/records/decisions/derivation-spec-doc.md`（最後的變更 `c91eb00`）：§5（DD-DOC-1～5、ST-\*、HR-\*、WD-\*）、§6.0、§14（CL-DOC-1～7）、§15.1～§15.4、§15.7 | `7338a7bac64ac43d1d2e1ec6de06d17876fa2f721583157cf6623918e8ed2c66` |
| Acceptor 的決定 | `docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`（D-1～D-26） | `f36a0193ea315af3ee116805fdeeb21574b004278825ab3e58643eb08db91bc5` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #73：§6.0＋§15.2＋DOC-6 的表＋引用行 | Body UTF-8 SHA-256 `642df77d2252be42c8aea04ff49300d58b78c1ce6328ab4e3319c691b51be6db`（派工與 run record 第 4 節所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub），以 derivation 的原文為契約；雜湊 NOT VERIFIED（本 Executor） |

派工的追加內容：只改 `DESIGN.md` 檔首的現況區塊、§2／§4.1／§4.2／§5／§6／§7 的狀態句、§9.1、§9.2、§9.5、§9.6、§9.7、§10、`README.md` 全文、Change Log 一列與本 worklog；現況以派工時的 HEAD `b4ed9c6` 為準；「已驗證」的指令都要本次實際執行；README 的授權文字要與快照的 `source` 一致；commit 分兩次、`--only`。Orchestrator 在工作中途通知（事件 257 之後）：DOC-5 已 commit `63335d5`，須以目前的 `DESIGN.md` 為底，commit 之後核對 `## 11.` 到 `## 13.` 之前與 `63335d5` 位元相同、DOC-5 的 Change Log 列仍在（第 8.4 節）。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` subagent，fresh context），agentId **`a08112dae042e3857`**。
- Binding（Bindings 第 3.6 節；commit 之前掃描本 session 的 `subagents/agent-a08112dae042e3857.jsonl`）：實作 commit 之前觀測到 `('claude-opus-5-5', 'high')` **217 則**、本 worklog 的 commit 之前 **230 則**，集合都只有一個元素，等於有效 mapping。
- Bounded assignment：**`gov-investigator`**（task class `standard`），agentId **`ae14c02640f4e7c48`**，觀測 `('claude-sonnet-5-5', 'high')` **110 則**，單一值，等於 Bindings 第 3.4 節的 mapping。用途：唯讀蒐集 Run 7 各模組與 work item 的狀態與出處（12 個問題，附 `檔案:行`）。**採用方式**：當作待核對的線索；本 Executor 自己重新核對了用到的每一項（站點快照的 `source` 以程式讀出、CL-WX-3 原文、`rule3_provider` 沒有被 `app/` 匯入、各 audit 的 `Verdict` 行、W-PLN-LIVE-RUN worklog 檔首、W-E2-VOCAB worklog、SPEC-SRC §5.4 與 §13 的 CL、DD-E2-2、`derivation-e2-stage2-data.md` §3、`run_e2.py`／`probe.py`／`live_check.py` 的 `argparse`、`experiments/` 的匯入）。它回報的一項範圍偏離：Q10 的搜尋路徑誤含 `docs/handoff/`（不在派工的可讀清單內，但不是私有資料），它的結果沒有被採用。沒有 escalation 或替代。

## 3. 範圍與排除

- 修改：`DESIGN.md` 的檔首、§4.1、§4.2、§5（含「資料處理流程（GPX）」）、§6.1、§6.2、§6.3、§7、§9.1、§9.2、§9.5、§9.6、§9.7、§10、§13 的 Change Log 表（一列）；`README.md` 全文；本 worklog。
- §2 檢查過，沒有過時的狀態句（§2.3「已實作（以合成資料測試）」仍成立；「待專題負責人確認」依 A-7 不動），所以沒有修改。
- 沒有修改：§1、§2、§3、§3.1、§4.3、§8（DOC-7）、§9.3、§9.4、§11、§12（DOC-5）、§13.1～§13.5、程式、測試、`docs/spec/`、`docs/governance/`（本 worklog 除外）。
- **D-7 與 §9.3**：D-7 改變的是 §9.3 里程碑表的「12/5 凍結題庫」，但 §9.3 不在 DOC-6 的分配內；依 §15.2 的做法，D-7、D-9 的加句放在 §6.3（同一計畫的設計段落）與 §9.7；§9.3 節首既有的「現況以 §9.7 為準」指向說明（CL-DOC-1）仍適用。記為 C-2（給 DA 知悉）。

## 4. Work performed

1. 依 DD-DOC-2 的順序重新核對現況（不抄 v1 §4.1 的表）：`git ls-files src app experiments`；SPEC-SRC、SPEC-WX、SPEC-E2 的 phase acceptance；run record §4、§5、§7（CP-8）、§8.1 與事件 95～257；W-E1-RUN、W-PLN-LIVE-PREP／RUN、W-SRC-PROBE／PROBE-2／APIDOC、W-SRC-STATIONS／CONVERT、W-RTE-TOWN-FETCH／CONVERT、W-E2-VOCAB／GEO／ROUTE、E2D-1、E2D-2 的 worklog 與 audit；D-1～D-26。
2. 為避免與同一 checkout 中 DOC-5 的未 commit 修改混在一起，本 Executor 在 scratchpad 以 `b4ed9c6` 的 `DESIGN.md` 為底編輯，commit 前以 `git merge-file`（HEAD `15c6cca` 的版本為目前、`b4ed9c6` 為 base）合併；唯一的衝突是兩張 Ticket 都在 Change Log 表尾加列，處理為 DOC-5 的列在前、DOC-6 的列在後，兩列都保留。合併後確認工作目錄的 `DESIGN.md`、`README.md` 與 HEAD 相同、index 沒有其他 staged 的檔，才寫入並以 `git commit --only -- DESIGN.md README.md` 提交。
3. 依 §15.2 與 HR-\* 在 repo 外的暫時 worktree（`git -c core.autocrlf=false worktree add --detach`，`.venv` 以 junction 指向主 checkout 的 `.venv`）照文字執行「已驗證」的指令（第 8.1 節）；結束後移除 junction 與 worktree。
4. 第 8 節的範圍、保留文字、用語、私有資料與路徑的核對。

## 5. AC 表（§15.3 DOC-6 的 AC；§6.0 E-1～E-8）

| AC | 證據 | 判定 |
| --- | --- | --- |
| (1) §9.7 每列有依據；沒有未實作或沒有驗收證據的項目被寫成完成 | 第 7.3 節逐列的來源；ST-\* 用語；「已執行（E2 的資料準備）」只用於有 audit PASS 的資料 work items | 成立 |
| (2) §15.2 的用語全部成立 | 第 8.5 節 | 成立 |
| (3) 每一個「已驗證」指令有執行紀錄 | 第 8.1 節（6 個指令：pytest、契約 CLI、兩個入口、UI-0、原型伺服器）；安裝因不得連網移到「需要網路、本次沒有重新執行」（C-1） | 成立（安裝見 C-1） |
| (4) 出處與授權的文字與快照的 `source` 一致 | 第 8.7 節（程式核對：站點快照的 `attribution` 與 `source` 的 6 個欄位、CL-WX-3 的 `dataset` 與 `license` 都逐字出現在 README）；氣象署：紀錄中沒有授權文字，寫 NOT VERIFIED（C-3） | 成立（氣象署見 C-3） |
| (5) §5.3 的保留文字位元相同 | 第 8.3 節 | 成立 |
| (6) `git diff` 只含分配到的區段 | 第 8.2 節 | 成立 |
| E-1 pytest；文件讀取的測試 | 第 8.1 節：完整套件 `15841 passed`；讀到 `DESIGN.md`／`README.md` 字樣的 13 個測試檔 `2123 passed`；這些測試都讀固定 commit 的 `DESIGN.md` 或合成的 README，不讀工作目錄的這兩份文件 | 成立 |
| E-6 私有資料與憑證 | 第 8.6 節 | 成立 |
| E-8 沒有 LLM 呼叫與支出；網路 | 只有 `localhost`／`127.0.0.1` 的啟動檢查；沒有對外連線 | 成立 |

## 6. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-73-1 | 舊的「現況（2026-11-26）」段落（§4.1、§4.2、§5、§6.2、§6.3、§7）直接改寫為 2026-11-28 的現況；只有檔首的區塊依 §15.3 保留並標為歷史 | 那些段落是 DOC-1 寫的狀態句，不在 DD-DOC-4 的保留清單；§15.3 只對檔首要求保留 |
| D-73-2 | 規則 3 的產品判定寫成「已實作（以合成資料測試）；只接到 E2 的程式」，不寫成產品中可用 | SPEC-WX phase acceptance §5、§6 TI-WX-APP；`app/` 沒有匯入 `rule3_provider`（`git grep`） |
| D-73-3 | DOC-6 表中「真實預報只在探測與 E2 的資料工作中使用」改寫為「只在結構探測中取得並離線解析過；E2 要用的真實預報還沒有取得」 | W-E2-WX 尚未執行（CP-8）；E2D-2 只用合成資料。照 DA 的例句會把未發生的事寫成現況 |
| D-73-4 | E2D-1、E2D-2（`experiments/e2_data/`）不寫成 ST-1，而寫「已實作（以合成資料測試；Lightweight，audit PASS）」 | ST-1 限「所屬 Spec 已 phase-accept」；它們屬 `derivation-e2-stage2-data.md` 的 Lightweight work items |
| D-73-5 | 安裝的兩行不列為本次「已驗證」，移到新的小節「需要網路、本次沒有重新執行」，寫明 2026-11-27 在全新環境驗證過（issue-46 第 8.1 節）、`pyproject.toml` 之後沒有變更；README 的安裝文字不變（只加一句出處） | 派工禁止網路；§15.2「需要……網路的指令放在需要授權、本次沒有執行」。與 §15.3 (4)「已驗證至少含建立環境」的字面不一致，記為 C-1 交 DA |
| D-73-6 | README 中快照 `attribution` 內的兩個 URL 以反引號包住（不成為可點的連結），文字不變 | CL-DOC-7：之後的 work item 新增外部連結須有自己的證據要求；這兩個 URL 是快照的原文，不是新增的連結。其可用性 NOT VERIFIED（沒有發出網路請求） |
| D-73-7 | 路線服務與地名查詢（Valhalla、Nominatim）的授權與出處寫 NOT VERIFIED | 紀錄中沒有寫定 |
| D-73-8 | `§4.2` 的「實際的預報產品與時間解析度要等 C3 的真實 API 驗證」原句保留，句後加 2026-11-28 的現況註記；「規則 3 能判定的期間見 §12」指向 DOC-5 在 §12 加的 TI-SRC-HORIZON 列（`63335d5` 中已存在） | DD-DOC-4 的「句後新增引用紀錄的句子」 |

## 7. 變更表（E-3）

行號是 `a5a138d` 的 `DESIGN.md`。

### 7.1 `DESIGN.md` 的狀態句與加句

| 位置 | 舊內容（摘要） | 新內容（摘要） | 依據 |
| --- | --- | --- | --- |
| 檔首 第 3～11 行（新） | — | 2026-11-28 的現況區塊：已實作的新模組、兩個入口、以真實資料或請求執行過的、NOT RUN／尚未實作、專題負責人的決定 | `git ls-files`；SPEC-SRC／WX／E2 phase acceptance 的結論列；run record §5、CP-8；W-E1-RUN、W-SRC-PROBE、-PROBE-2、W-SRC-STATIONS-CONVERT、W-RTE-TOWN-CONVERT、W-PLN-LIVE-RUN、W-E2-GEO、W-E2-ROUTE 的 worklog；D-1～D-26 |
| 檔首 第 13 行起 | 2026-11-26 的區塊 | 逐字保留，前加「以下是 2026-11-26 的狀態紀錄（歷史，不是現況）。」 | §15.3、§5.3 |
| §4.1 現況段 | Planner 真實呼叫 BLOCKED；天氣等取得尚未實作 | 資料部分已實作（`sources`、`planner.weather`）；輸入由呼叫者提供（W-PLN-ACQ）；W-PLN-LIVE-1 一次技術檢查；正式入口沒有接上 | SPEC-SRC／WX phase acceptance；`worklog/20261128-pln-live-run.md` 第 1 節與檔首 |
| §4.2 現況段 | 規則 3 的產品判定 BLOCKED | 已實作（以合成資料測試，WX）；真實預報只在探測中；只接到 E2；規則 4 沒有真實來源 | SPEC-WX phase acceptance §4、§5、§6；`derivation-spec-wx.md` 第 145、197 行（W-APP-WX、TI-WX-APP） |
| §4.2「預報的時段與鄉鎮」句後 | — | 結構探測與 SPEC-SRC v2 採用的資料集的現況註記 | `derivation-spec-src.md` §13 CL-SRC-19、CL-SRC-25；`worklog/20261128-src-probe-2.md` 第 11 節 |
| §5 表：詞彙表、鄉鎮界線、氣象署預報、日出日沒、中油、路況情境檔 | 尚未實作／BLOCKED／尚未查證 | 各列加現況（原文保留）；鄉鎮界線的版本與授權（推定）；站點快照在 git；鄉鎮檔在 repo 外 | `worklog/20261128-rte-town-fetch.md`、`-convert.md`；CL-WX-3；`worklog/20261128-src-stations-convert.md`；SRC-3／5 的 audit；D-3、D-14 |
| §5 現況段、目標路線第 4 項 | 鄉鎮對應 BLOCKED | 已實作（以合成資料測試，WX-1）；真實資料的執行列舉 | 同上；`worklog/20261128-e2-route.md` |
| §6.1 開頭段、規則 1 的影響 | 以真實行程估 ETA 是 E1 Lite 的工作，NOT RUN | E1 Lite 已在 2026-11-28 正式執行，結果見 §11 | `worklog/20261128-e1-run.md`；run record 事件 102 |
| §6.2 現況段 | 正式執行 NOT RUN | 依 D-4、D-10、D-11、D-16 正式執行一次；結果檔路徑；audit PASS；數字只在 §11 | 同上；`audit/20261128-e1-run-c1-r1.md`（`Verdict: PASS`） |
| §6.2「參數的來源與凍結」句後 | — | D-6 加句 | D-6（acceptor record 第 1、2 節） |
| §6.3 現況段 | E2 尚未實作 | 程式已實作（SPEC-E2）；第一階段凍結；第二階段的完成與未進行項目；Pilot／正式 E2 NOT RUN；支出屬 D-1 | `decision-20261128-spec-e2-phase-acceptance.md` §4、§5、§7、§11；`derivation-e2-stage2-data.md` §3；run record 事件 223～255 |
| §6.3 真實行程題、時間相依 Oracle、12/5 凍結、Pilot、正式 E2 的開始日 | — | D-6、DD-E2-2、D-7／D-9、R-S6、D-7 的加句（原句保留） | acceptor record 第 1～3 節；`derivation-spec-e2.md` §5 DD-E2-2；phase acceptance §5 R-S6 |
| §7 現況 | 知識庫 BLOCKED（詞彙表內容由負責人決定） | 尚未實作、Spec 沒有 derive；D-5 的做法；E2 的詞彙檔不是產品的詞彙表 | D-5；`worklog/20261128-e2-vocab-geo.md` 第 1 節 |
| §9.1 說明句、表頭 | `9cc4773` | `b4ed9c6` | `git ls-tree` |
| §9.1 `routing`、`routes`、`sources`、`planner`、`validator`、E1 Lite、E2 列 | 舊狀態 | 新檔、狀態與真實執行（「範圍」欄不變） | 各 Spec phase acceptance；`git ls-files`；W-E2-ROUTE、W-RTE-TOWN-CONVERT、W-E1-RUN、W-PLN-LIVE-RUN 的 worklog |
| §9.1 新兩列 | — | 結構探測工具、Planner 的真實 API 技術檢查（範圍：技術檢查用） | `experiments/cwa_probe/`、`experiments/pln_live/` 的追蹤檔 |
| §9.1 技術選擇、PD-5 句後、預算 | — | `pyproject.toml` 未變；C3 氣象署半部（W-SRC-PROBE）的註記；D-1、D-2 與已使用額度 | `git diff 9cc4773 HEAD -- pyproject.toml`（空）；`derivation-spec-src.md` §5.4；run record 事件 122、129 |
| §9.2 `routes`、`sources`、`planner`、`experiments/e2` 列；新兩列 | — | `b4ed9c6` 的實際匯入（以 `grep '^from\|^import'` 核對） | 程式的匯入行 |
| §9.5、§9.6 | G-DOC、Issues #7～#46 | SPEC-DOC v2 第一部分；Issues #7～#74 | `derivation-spec-doc.md` §15；run record §4 |
| §9.7 | 2026-11-26 的兩張表 | 以 `b4ed9c6` 重寫（第 7.3 節） | 第 7.3 節 |
| §10 | 2026-11-27 的兩部分 | 三部分（第 7.2 節） | 第 8.1 節；`worklog/issue-46.md` 第 8.1 節；各指令的 `argparse` |
| §13 Change Log | — | DOC-6 一列（在 DOC-5 的列之後） | DD-DOC-1 |

### 7.2 §10 與 `README.md`

- **§10**：「已驗證的步驟」六個指令（第 8.1 節都執行過）；「需要網路、本次沒有重新執行」只有安裝的兩行（C-1）；「需要授權、本次沒有執行」七列：`ingest`、E1 Lite（已正式執行一次，不再重跑）、氣象署探測（`probe.py` 的 `argparse` 與 W-SRC-PROBE-2 worklog 的指令）、W-PLN-LIVE-1（`live_check.py` 與 W-PLN-LIVE-RUN worklog 的指令，`PYTHONPATH="src;app"`）、E2（`run_e2.py` 的子命令與 `--research-dir`）、C3、smoke 的 `--self-test`。沒有寫私有路徑。
- **README**：目前狀態（6 項）、安裝（指令不變，加出處句）、How to Run（指令與 2026-11-27 版相同，加「2026-11-28 照文字執行過」）、Demo（不變）、新的「資料來源與授權」表、資料與隱私（加 E1 結果表的一句；路線服務與地名查詢都算第三方的說法沿用）、AI 使用（Planner 的技術檢查一句）。保留 Proposal 的 PDF、PPTX、影片連結與課程 repo 連結（與 BASE 逐字相同，CL-DOC-7）。

### 7.3 §9.7 每一列的來源（DD-DOC-3）

| §9.7 的列 | 來源 |
| --- | --- |
| `contracts`、`ingest`、`pace`、`routes`（第一列）、`plan`、`planner`（第一列）、`validator`（第一列）、UI-0、正式入口、示範入口 | 2026-11-26 版 §9.7 的同列（DOC-1 的來源）＋`git diff 9cc4773 b4ed9c6 -- app`（空）；`ingest`／`pace` 加 `worklog/20261128-e1-run.md`；`plan` 加 WX-3（`git log -- src/moto_copilot/plan`） |
| `routing` | SPEC-R1；`worklog/20261128-e2-route.md`（18 個請求、四條路線採用、R3 依 CL-S2-7）；`audit/20261128-e2-route-c1-r1.md`（`Verdict: PASS`）；D-22、D-26 |
| `routes`：路段對應鄉鎮、界線轉換 | `decision-20261128-spec-wx-phase-acceptance.md` 結論列、§5、§6（TI-WX-GIT）；`worklog/20261128-rte-town-fetch.md`、`-convert.md`；`audit/20261128-rte-town-convert-c1-r1.md`（PASS）；D-20 |
| `sources`：client／預報、暮光終、加油站快照、路況情境 | `decision-20261128-spec-src-phase-acceptance.md` 結論列、§3.2、§5、§7；站點快照的 `source`、`note`（程式讀出）；`audit/20261128-src-stations-convert-c1-r1.md`（PASS）；D-3、D-14、D-15 |
| 規則 3 的產品判定與逐段天氣 | SPEC-WX phase acceptance §4、§5、§6（TI-WX-APP）；`app/` 與 `src/` 中只有 `experiments/e2` 匯入 `rule3_provider`（`grep`） |
| `planner`：LLM 的真實 API | `worklog/20261128-pln-live-run.md` 檔首與第 1 節；`audit/20261128-pln-live-run-c1-r1.md`（PASS）；run record 事件 122、129；D-12 |
| W-PLN-ACQ、W-PLN-RREQ、`kb`、詞彙表檔、Rider Profile 檔、正式入口的設定 | `git ls-files src/moto_copilot/kb`（0）；`derivation-spec-pln.md` 的 W-PLN-ACQ、W-PLN-KB 列；`decision-20261126-spec-app-phase-acceptance.md` 的 TI-APP-CONF-1；D-5；`decisions/` 中沒有 G-KB、G-ING、W-APP-CONF、W-APP-WX 的 derivation |
| E1 Lite | `worklog/20261128-e1-run.md`；`audit/20261128-e1-run-c1-r1.md`（PASS）；run record 事件 95～102；D-4、D-10、D-11、D-16 |
| E2 的程式、詞彙檔與路線、資料工具 | SPEC-E2 phase acceptance §4、§5、§7、§11；`worklog/20261128-e2-vocab-geo.md`、`20261128-e2-route.md`、`20261128-e2d1-town-oracle.md`、`20261128-e2d2-build-data.md`；`audit/20261128-e2-vocab-geo-c1-r1.md`、`20261128-e2-route-c1-r1.md`、`20261128-e2d1-town-oracle-c1-r1.md`、`20261128-e2d2-build-data-c2-r2.md`（都是 PASS；E2D-2 的 R1 是 BLOCKING、cycle 2 R2 PASS）；D-21～D-26 |
| 氣象署的結構探測、C3 | `worklog/20261128-src-probe.md`、`20261128-src-probe-2.md`；`audit/20261128-src-probe-c1-r1.md`、`20261128-src-probe-2-c1-r1.md`、`20261128-src-probe-2-tip21-c1-r1.md`（PASS）；`derivation-spec-src.md` §5.4（「也是 C3 氣象署半部的執行」）；D-13、D-17、D-18；`worklog/20261120-c3-smoke.md` |
| PD-5、API 的支出、OC-1 的 AB | `decision-20261120-pd5-model.md`；SPEC-E2 phase acceptance §4.3（`MODEL`）；D-1、D-2；run record 事件 122、129；三份 phase acceptance 的「狀態」節 |
| 第二表：W-E2-WX、DATA-RUN、TOWN-RUN、BANK、FREEZE、Pilot、正式 E2、AQ-E2-3 | `derivation-e2-stage2-data.md` §3.4、§3.7、§3.8、§6；run record CP-8；SPEC-E2 phase acceptance §5、§7、§8；D-7、D-24、D-25；CL-SRC-30 |
| 第二表：W-PLN-ACQ、W-APP-WX、TI-WX-GIT、G-KB、W-PLN-RREQ、G-ING、W-APP-CONF、W-TGPX-TURN | 同第一表的對應列；`decision-20261127-issue45-qda.md`（W-TGPX-TURN） |
| 第二表：產品中的真實路線請求與 LLM 呼叫、介面上的真實資料 | 2026-11-26 版的同列；正式入口不能規劃（SPEC-APP） |
| 第二表：氣象署開放資料的授權 | investigator 的 Q6 與本 Executor 的 `grep`（`derivation-spec-src.md`、`-wx.md`、探測 worklog 都沒有授權條款或 attribution） |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 「已驗證」指令的執行紀錄（HR-\*；§15.2）

環境：Windows、Git Bash；主 checkout 的 `.venv`（Python 3.11.2；`jsonschema 4.26.0`、`pytest 9.2.0`、`streamlit 1.67.0`；`anthropic` 也已安裝，來自 C3，本次沒有使用）。暫時 worktree `../doc6-pt`（`git -c core.autocrlf=false worktree add --detach`；`.venv` 是指向主 checkout `.venv` 的 junction，所以指令照文字執行）。`git ls-files -- 'data/*' '.env' \| wc -l` 在 worktree 中是 0。

| # | 指令（照文字） | Subject | Exit | 輸出摘要 |
| --- | --- | --- | --- | --- |
| 1 | `.venv/Scripts/python.exe -m pytest -q` | `a44cc50`（與 `a5a138d` 的 `src app tests experiments pyproject.toml` 相同：`git diff --quiet` exit 0） | 0 | `15841 passed in 498.76s (0:08:18)`（2026-11-28 20:37:13 → 20:45:34） |
| 2 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | `a44cc50` 與 `a5a138d` 各一次 | 0 | `derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK` |
| 3 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py` | `a44cc50` | 背景啟動 | log `Uvicorn server started on localhost:8501`；`http://localhost:8501/_stcore/health` 回 `ok`；`GET /` 200；之後停止，8501 沒有殘留的 listener |
| 4 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py` | `a44cc50` | 背景啟動 | 同上（health `ok`、`GET /` 200） |
| 5 | `.venv/Scripts/python.exe -m streamlit run app/ui0_mock_app.py` | `a44cc50` | 背景啟動 | 同上 |
| 6 | `python -m http.server 8765 --bind 127.0.0.1 --directory prototype` | `a44cc50` | 背景啟動 | `GET http://127.0.0.1:8765/` 200，58,429 bytes，SHA-256 前 16 位 `a7037f3cab9bb326` 等於 `git show HEAD:prototype/index.html`；之後停止（系統的 Python 3.11.2） |
| 7 | 讀到 `DESIGN.md`／`README.md` 字樣的測試：`.venv/Scripts/python.exe -m pytest -q $(git grep -l -e "DESIGN.md" -e "README.md" tests)`（13 個檔） | `a5a138d` | 0 | `2123 passed in 183.95s` |

- 只有 `localhost`／`127.0.0.1` 的連線；沒有對外網路、沒有 API 或 LLM 呼叫、沒有執行 `experiments/` 下的腳本。
- 兩個入口與 UI-0 的核對只到伺服器啟動與 health；畫面的操作沒有在本次重新核對（§10 已寫明）。
- 沒有執行：安裝（需要 PyPI，C-1）；`smoke_test.py --self-test`（派工不包含 `experiments/` 的腳本）。
- 結束後以 `cmd //c rmdir .venv` 只移除 junction（主 checkout 的 `.venv/Scripts/python.exe` 仍在），再 `git worktree remove --force ../doc6-pt`。

### 8.2 範圍（E-5、AC (6)）

- `git diff --name-only 15c6cca a5a138d`：`DESIGN.md`、`README.md`。`git diff --stat`：`DESIGN.md | 215`、`README.md | 37`，149 insertions、103 deletions。
- 以標題切節比較 `15c6cca` 與 `a5a138d` 的 `DESIGN.md`（scratchpad 的 `secdiff.py`）：有變更的只有檔首、§4.1、§4.2、§5、「資料處理流程（GPX）」、§6.1、§6.2、§6.3、§7、§9.1、§9.2、§9.5、§9.6、§9.7（標題的日期改變）、§10 與它的子節（新增「需要網路、本次沒有重新執行」）、§13 的 Change Log 表。**相同**：目錄、§1、§2 與 §2.1～§2.4、§3、§3.1、§4.3、「最小資料契約 v0.3」、§8、§9.3、§9.4、§11、§12、§13.1～§13.5。
- 12 個 fenced code block 全部保留（位元相同，§10 的安裝區塊只是搬到新小節）。

### 8.3 DD-DOC-4 的保留文字（AC (5)）

| 區塊 | `b4ed9c6` | `15c6cca` | `a5a138d` |
| --- | --- | --- | --- |
| Algorithm 1 程式碼區塊（`Algorithm 1 (MVP)` 到結束的 fence） | `917da927bd6ba87b` | 同 | 同 |
| §3 的第一個 Mermaid 區塊 | `baa9c213fd1923ed` | 同 | 同 |
| §1～§3.1（`## 1. Problem` 到 `## 4. Components` 之前；含 §2 的需求文字與 Scope Matrix） | `8ccf6b314bca4e92` | 同 | 同 |
| §13.1 到檔尾 | `e8d2e24c0099436e` | 同 | 同 |

（SHA-256 的前 16 位，`git show <c>:DESIGN.md | awk … | sha256sum`。）§4.2 的規則定義、§6.1 的定義與算式、§6.2、§6.3 的設計：以逐行比較（scratchpad 的 `rewrites.txt`）確認這些區域中被改的行只有兩種：(a)「現況（2026-11-26）」的狀態句改寫；(b) 原行**只多一段連續插入的文字**（INSERT-ONLY；行號是 `15c6cca`：§4.2 第 336 行、§6.2 第 764 行、§6.3 第 833、848、891、893、897 行等），原文逐字在。§6.1 第 657、715 行只改其中的狀態子句（E1 Lite NOT RUN → 已正式執行），定義與算式沒有改。§9.1 的「範圍」欄：既有各列不變，新兩列的範圍寫「技術檢查用……」（同 `cr01_checks` 列的寫法，不新增 Must 或 Should）。

### 8.4 DOC-5 的區段（Orchestrator 的要求）

- `git show 63335d5:DESIGN.md` 與 `git show a5a138d:DESIGN.md` 從 `## 11. Results` 到 `## 13. Change Log` 之前的 SHA-256：兩者都是 `9784bec81fbb427026c26bca54fb8da4b6fea70a53b84b533f2ffc0fcdb518f3`（**位元相同**）。
- `a5a138d` 中「W-DOC-FINAL DOC-5（Issue #72）」的 Change Log 列 1 筆、「W-DOC-FINAL DOC-6（Issue #73）」1 筆，DOC-6 的列在 DOC-5 的列之後、是獨立的一列。
- `git diff --quiet 63335d5 15c6cca -- DESIGN.md README.md` exit 0：合併的底就是 DOC-5 commit 之後的版本。

### 8.5 用語（§15.2；E-4）

以詞表（`P90`、`P50`、`百分位`、`分位數`、`警特報`、`Google`、`已驗證`、`驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`PASS`、`完成`）掃描兩份文件全文：`DESIGN.md` 命中行 179（新增或修改的 29 行），`README.md` 新增或修改的 3 行。新增或修改行的 43 個命中逐一分類（scratchpad 的 `wording-new.txt`）：

| 類別 | 命中 | 處理 |
| --- | --- | --- |
| 否定句或「不記為 PASS」 | 「沒有任何一項是 PASS」「C3 整體不是 PASS／沒有被判定為 PASS」「不是百分位數」「不是官方的警特報」「不宣稱……比 Google Maps……準確」 | 保留 |
| 引用 audit 或 gate 的判定（ST-7） | 「audit PASS」「`Verdict: PASS`」「UI Delta Gate……PASS／ACCEPTED」 | 保留：都是紀錄中的審查或 gate 結果，不是產品、E1 Lite 或 E2 的 PASS |
| 計畫與時程中的「完成」 | 「M2 完成初版」「Pilot 在 12/4 之前完成」「可以在第二階段之前完成」「未完成項目」「尚未完成」 | 保留：是計畫或否定，不是現況的完成宣稱 |
| 節名 | 「已驗證的步驟」 | 保留（HR-\* 的節名；指令的執行，不是產品的驗證） |
| 既有原文 | §7「警特報說明」 | 原文（知識庫的內容清單） |
| **已修正** | 「組裝程式已完成」→「已實作（以合成資料測試）」；§9.7「已完成（E2 的資料準備）」→「已執行（E2 的資料準備）」 | ST-8：「完成」不用來描述實驗的工作 |

§15.2 逐條：`ETA_safe` 不稱 P90 或百分位數、沒有涵蓋保證（README 第 6 行）——成立；不宣稱個人配速比 Google Maps 準（README 第 6 行；DESIGN 沒有新增相關句）——成立；≥70% 不稱官方警特報（README 第 7、98 行）——成立；啟發式不寫成已驗證（§9.7：補點 100 m、200 m、1 m「沒有驗證」；鄉鎮代號只在南投縣核對）——成立；隱私不宣稱檔案只留在本機（掃描 0 筆）——成立；技術檢查不寫成 E1 Lite／E2 的結果（結構探測、W-PLN-LIVE-1、C3 都標明）——成立；現況與預期分開（第二表都是未完成、NOT RUN 或未決；計畫只以「依 D-x」的加句呈現）——成立；沒有座標、行程代號、騎乘日期（第 8.6 節）——成立。E2 的路線只寫「四條公開路線」（D-23 的地標名稱沒有寫進文件）。

### 8.6 私有資料與憑證（E-6）

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l`：0。
- 兩份文件的新增行（`diff` 的 `>` 行）掃描：兩個四位以上小數並列的座標樣式、`C:/Users`、`D:/`、`data/private`、`data/bmw`、`sk-ant-`、使用者名稱、`.gpx`、`T[0-9]{3}`：**0 筆**。`git diff 15c6cca a5a138d` 的 `+` 行中 `sk-ant-`、`CWA_API_KEY=`：0 筆。
- 文件中提到的 `data/` 只有原有的「不讀取 `data/`」與 RB-7 的說明，沒有新增私有路徑。

### 8.7 出處與授權的文字（AC (4)）

以程式讀出站點快照（`src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`）的 `attribution` 與 `source`，去掉 README 的反引號後比對：`attribution`（去掉開頭的「加油站資料來源：」與句號）逐字在 README 中；`source` 的 `dataset`、`licence`、`provider`、`dataset_updated`、`retrieved`、`url` 都逐字在 README 中。鄉鎮界線：CL-WX-3 的 `dataset`（`內政部國土測繪中心 鄉鎮市區界線(TWD97經緯度)（data.gov.tw 資料集 7441，版本 1140318）`）與 `license`（`政府資料開放授權條款－第1版（https://data.gov.tw/license）`）逐字在 README 中，並寫明代碼對應是推定（CL-WX-3、`worklog/20261128-rte-town-convert.md`）。氣象署：紀錄中沒有授權文字，README 寫 NOT VERIFIED（C-3）。

### 8.8 連結

README 的 repo 內相對連結（`DESIGN.md`、`docs/proposal/*`、`docs/proposal/source/*`、`docs/governance/project-bindings.md`）與 BASE 相同、都是追蹤中的檔。兩份文件新增的程式碼樣式路徑以 `git ls-files` 核對：143 個存在；其餘是 glob（`app/ui0_*.py`、`derivation-spec-*.md`）、前文已寫出完整路徑的簡寫、刻意寫「尚未建立」的 `src/moto_copilot/kb/`，以及本 worklog（本次 commit）。

## 9. Audit status

Formal：independent audit **必要**（Bindings 第 5 節；H-2、H-3）。尚未開始；由 Orchestrator 派工。本 worklog 的驗證是 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| ID | 內容 | 對象 |
| --- | --- | --- |
| **C-1** | §15.3 DOC-6 範圍 (4) 寫「已驗證的步驟（至少：建立環境、`pytest`、示範入口）」，但 §15.2 與派工規定需要網路的指令放在不得寫成已驗證的小節、派工禁止網路。本 Executor 把安裝（建立環境）放在「需要網路、本次沒有重新執行」，引用 2026-11-27 全新環境的紀錄（issue-46 §8.1），`pyproject.toml` 之後沒有變更。是否接受這個讀法，或要在下一個允許連網的 work item 重新執行安裝 | **Design Authority** |
| C-2 | D-7 改變了 §9.3 里程碑表的 12/5 凍結，但 §9.3 不屬任何 DOC Ticket；本 Executor 把 D-7、D-9 的加句放在 §6.3 與 §9.7，§9.3 的原文與節首指向說明不變 | Design Authority（知悉；DOC-8 或之後的再同步時決定是否需要） |
| C-3 | 氣象署開放資料的授權條款與 attribution 在紀錄中沒有寫定（`derivation-spec-src.md` 第 55 行只說「授權條款的出處由 v2 決定」，v2 沒有寫）。README 與 §9.7 寫 NOT VERIFIED；§15.3 (5) 假定可以由快照的 `source` 與 CL-WX-3 取得，但它們只涵蓋加油站與鄉鎮界線。路線服務與地名查詢的授權同樣 NOT VERIFIED | **Design Authority** |
| C-4 | README 中站點快照 `attribution` 的兩個 URL 原文照錄（以反引號包住，不成為連結）；可用性 NOT VERIFIED（CL-DOC-7 的做法，沒有發出請求） | Reviewer（知悉） |
| C-5 | 本次的 pytest 與入口檢查使用既有的 `.venv`，不是全新環境；§10 已寫明 | 知悉 |
| C-6 | 與 DOC-5 共用 checkout：以 scratchpad＋`git merge-file` 隔離，commit 時工作目錄只有本 Ticket 的兩個檔（第 4 節）。DOC-7 之後修改 §3、§4.3、§8 時，以 `a5a138d` 為底不會與本 Ticket 衝突 | Orchestrator（知悉） |

Remaining work：independent audit（Orchestrator）；C-1、C-3 的 DA 裁決；第二部分（DOC-8，正式 E2 之後）的 §9.7 最後同步與 README 的結果摘要。

## 11. Artifacts、commit 與最終驗證

| 項目 | 值 |
| --- | --- |
| 實作 commit | `a5a138d`（parent `15c6cca`）：`DESIGN.md`、`README.md` |
| `DESIGN.md`（`a5a138d` 的 blob，SHA-256） | `97e06851082039df924d1a8e4bad92150a838746a7b3eb2ed6b42f729b0514b4` |
| `README.md`（`a5a138d` 的 blob，SHA-256） | `47369384881ee2beec6812aed7a90df8b703d98176c23a9c26b05c8fa9e72fb1` |
| 本 worklog | 之後的 record-only commit（`git commit --only -- docs/governance/records/worklog/issue-73.md`） |
| 沒有 stage | `docs/review/ui-delta-review-20261120.zip`、run record |

## 12. 沒有做的事

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令（只有 `git ls-files` 的計數），沒有讀 `.env`、GPX、保留行程或憑證；沒有在 repo 根目錄執行 `ls`；沒有對外網路、GitHub、API 或 LLM 呼叫；沒有執行 `experiments/` 下的腳本；沒有修改程式、測試、`docs/spec/`、run record 或其他 records；沒有 push、PR 或 merge；沒有派工 `gov-investigator` 以外的 subagent。

## 13. Closure（P8，cycle 1；record-only 的附加，2026-11-28）

本節是 R1 之後的附加；第 0～12 節與 `DESIGN.md`、`README.md` 都沒有改寫。受審 subject 仍是 `a5a138d`（`git diff --quiet a5a138d HEAD -- DESIGN.md README.md` 在本節寫作前的 HEAD 上 exit 0；工作目錄中未 commit 的 `DESIGN.md` 修改屬 DOC-7，本節沒有觸及）。

### 13.1 R1 的結果

- Record：`docs/governance/records/audit/issue-73-c1-r1.md`（commit `97dc4e2`；blob SHA-256 `0f9ddcfc1270c431e5b9859a4b6bc58bf6a0acd7da59b2a4621d9cf0f69ff4de`），`primary_reviewer` agy，cycle 1 R1。
- 最後一行 `Verdict: PASS`；blocking 0；non-blocking 2（R1-73-01、R1-73-02，都是 Low）。R1 PASS 即 Reviewer closure，不需要 R2。
- Run record 的紀錄是 commit `2134a57`（Orchestrator；本 Executor 沒有修改 run record）。

### 13.2 Non-blocking findings 的處置

| ID | 內容 | Disposition（R1 record） | Owner |
| --- | --- | --- | --- |
| R1-73-01 | §9.7 前言（`a5a138d` 的 `DESIGN.md` 第 1289 行）提到「『真實資料或請求』一欄」，但第一張表沒有這一欄，該內容在「說明」欄 | **Accept-as-is**（不阻擋 DOC-6 結案）；在 DOC-8（W-DOC-FINAL 第二部分）把該句改為指向「說明」欄 | DOC-8 的 Executor（Orchestrator 派工） |
| R1-73-02 | §9.2 漏列兩個 `src/` 以外的匯入：`experiments/e2_data/build_data.py` → `experiments/e2/runner.py`；`experiments/pln_live/live_check.py` → `app/mtc_demo` | **Accept-as-is**（不阻擋 DOC-6 結案）；在 DOC-8 視需要補齊 | DOC-8 的 Executor（Orchestrator 派工） |

本 cycle 沒有修改 `DESIGN.md`；兩項都交給 DOC-8，不是本 Ticket 的未完成部分。

### 13.3 Concerns 的最終狀態

| ID | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **在契約內，不需要 correction**（安裝放在「需要網路、本次沒有重新執行」的寫法符合 HR-\* 的目的） | Design Authority：`docs/governance/records/decisions/decision-20261128-issue73-qda.md`（`f055a2f`）第 1 節 |
| C-2 | **可以接受，不需要之後的指標**（§9.3 是保留文字，節首已有指向 §9.7 的說明） | 同上，第 2 節 |
| C-3 | **在契約內**；DA 另 derive Lightweight 的 W-DOC-LIC（三個外部服務的使用條款與 attribution）。W-DOC-LIC 已執行（`0efce61`，worklog `docs/governance/records/worklog/20261128-doc-lic.md`），它的結果由 DOC-8 寫入 README 與 `DESIGN.md`；在那之前兩份文件維持 NOT VERIFIED | 同上，第 3 節；run record（Orchestrator 的通知） |
| C-4 | **Within contract**（URL 是快照原文、以反引號包住，不是新增的可點連結；可用性 NOT VERIFIED 照 CL-DOC-7） | R1 record §3.3 |
| C-5 | **Within contract**（§10 已寫明使用既有的 `.venv`） | R1 record §3.3 |
| C-6 | **Within contract**（§11～§12 與 `63335d5` 位元相同，兩列 Change Log 都完整） | R1 record §3.3 |
| C-7 | **程序偏離，非阻斷，沒有實質影響**（investigator 的搜尋誤含 `docs/handoff/`；不是私有資料，結果沒有被採用，引用的事實都由 Executor 重新核對） | R1 record §3.3 |

沒有未解的 blocking finding，也沒有影響完成的未決 design ambiguity。

### 13.4 最終狀態

- **DOC-6（#73）cycle 1：DONE。** 實作 `a5a138d`；worklog `769ada0` 與本節的 record-only commit；R1 PASS（`97dc4e2`）；C-1～C-3 由 DA 裁決（`f055a2f`），C-4～C-7 由 R1 判定。
- 本 Ticket 的結案不是 SPEC-DOC v2 的 SIA 或 phase acceptance（在 DOC-8 之後），也不使 AB-12 或 OC-1 的任何 acceptance boundary 成為 PASS。
- Remaining work（不屬本 Ticket）：DOC-8 處理 R1-73-01、R1-73-02、W-DOC-LIC 的出處與授權、E2 的結果與 §9.7 的最後同步；NV-DOC-EXT（外部連結的可用性）維持原狀。
- Binding：本節由同一個 Executor（`a08112dae042e3857`，`claude-opus-5-5`／`high`）續做；觀測值記在第 2 節，本節的 commit 前再核對一次（單一值）。
- 本節沒有讀取 `data/` 或 `.env`，沒有網路、API 或 LLM 呼叫，沒有修改 `DESIGN.md`、`README.md` 或 run record。
