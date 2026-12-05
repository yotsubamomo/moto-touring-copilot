# Worklog：Issue #97（DOC-14）把 `DESIGN.md` 與 `README.md` 同步到程式基線 B4

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-14（GitHub Issue #97）。它是 SPEC-DOC v3.1 唯一的 Ticket（`docs/governance/records/decisions/derivation-ti-j-doc.md` §6.0、§6.1，commit `cc06d0b`），cycle 1 |
| Lane | Formal，走單 Ticket fast path。R1 同時是 SPEC-DOC v3.1 的 SIA。派工者是 OC-1 Run 7 的 Orchestrator（run record 事件 465） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`。本 Executor 沒有修改這份 run record，也沒有 stage 它 |
| 高風險類別 | **H-3**、**H-2**、**H-1**（見第 0 節）。所以必須做 independent audit；本 worklog **不是**「依 policy 未要求 audit」 |
| 狀態 | cycle 1：**DONE_WITH_CONCERNS**。Concerns 見第 11 節，都只是紀錄，或交給 SIA／DA 的事項 |
| B4 | `058b19eebb58a0e421e9f1a0d14817353377b313`。commit 日期 2026-12-05，以 `git log -1 --format=%cs` 取得（DD-DOC31-2）。現況標記是「現況（2026-12-05，程式基線 `058b19e`）」 |
| 起點（BASE） | `2c2bc31e7c784cff079edc16527adbd5bb2210b2`，branch `oc1-run7-e2`。工作在主 checkout 中進行，沒有建立 worktree，也沒有切換 branch。沒有 stage 未追蹤的 `docs/review/ui-delta-review-20261120.zip` |
| 受審 subject | `DESIGN.md`、`README.md` 與本 worklog 在同一個 commit 中（`git commit --only`，只含這三個檔）。commit hash 由派工者記入 run record。修改後的雜湊：`DESIGN.md` SHA-256 `b17c157243293456815fe9d0a662ed86fa957bc3ca15687182c7e0bcf37e6889`（564,224 bytes）；`README.md` SHA-256 `89ee7aebd3fdb04e55060603eb3f212cdd14e9e1d7d6f24c6448ed8633d6aab3`（36,332 bytes）。兩檔都是 LF，沒有 CR，沒有 BOM |
| 日期 | 2026-12-05（本機時間 `+08:00`） |

## 0. 高風險類別（`decision-20261117-high-risk-categories.md` §4、§5；結案前已用最終 diff 重新判定）

| 類別 | 判定 | 依據與 self-verification（E-7） |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **涉及**（§10 與 README 的憑證說明照舊，支出的陳述有更新） | 憑證段落（§10「憑證（`.env`）」、README 的對應段）沒有修改。新文字只寫紀錄中的 US$ 金額，並註明是估計或計入值、不是帳單（RS-DOC31-3）。本 Executor 沒有讀 `.env`、沒有建立任何 Anthropic client、沒有呼叫 LLM、沒有支出（E-8）。E-6 掃描 `sk-ant-` 的結果是 0 筆 |
| H-2 私有騎乘資料與位置 | **涉及** | W-LIVE-3 與 W-LIVE-4 的段落只寫 D-23 的公開地標名稱（埔里酒廠、武嶺）和 G+n 形式的規劃日期。沒有寫 ETA、時刻、餘裕、配速、門檻、涵蓋度數字、座標、行程代號、時間窗、候選數或里程。E-6 的結果：座標樣式 0、時刻樣式 0、`C:/Users` 0，`data/private`、`live2-data`、`cwa-probe-raw`、`evidence/live`、`user-01`、`LIVE2-PROFILE`、`SN-…` 都是 0。隱私說明沒有改動，仍然沒有宣稱檔案只留在使用者的電腦上 |
| H-3 實驗與宣稱的誠信 | **涉及**（重點） | 現況只使用單一的 B4 標記。B3 的事實都標成「B3 上的紀錄」。W-LIVE-3 與 W-LIVE-4 都寫明不是 E1 Lite 或 E2 的結果，也都寫出情境的設計目的。`citations` 照紀錄寫（W-LIVE-3 為空；W-LIVE-4 列出各次的 `doc_id`）。文件沒有寫因果，也沒有寫任何 AB 或 OC-1 的 PASS／FAIL；OC-1 只使用 RS-DOC31-7 的句子。V-1～V-5 逐字放入（第 8.4 節） |
| H-4 決策關卡的 fail-closed 語義 | **不涉及** | 沒有修改程式（E-9） |

## 1. Contract reference

契約鏈如下：OC-1 → SPEC-DOC v3.1（`derivation-ti-j-doc.md` §5、§6.0、§6.1；它引用 `derivation-spec-doc-v3.md` §5、§6.0 與 `derivation-spec-doc.md` §5、§15.2）→ Issue #97。Issue 原文由派工內容附上，依指示沒有呼叫 `gh`。

| 層 | 檔案或位置 |
| --- | --- |
| Spec | `docs/governance/records/decisions/derivation-ti-j-doc.md`：DD-DOC31-1～5、§5.2 的區段分配、HR-11／HR-12（v3.1）、RS-DOC31-1～8、§5.5、V-1～V-5（§5.6）、§6.0、§6.1 |
| B4 的採用 | `docs/governance/records/decisions/decision-20261205-g-rb.md`（事件 463） |
| SPEC-KB v1.1 | `derivation-spec-kb-v1.1.md` §5.1；`audit/issue-96-c1-r1b.md`；`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md` |
| W-LIVE-3 的來源 | git 中的 `worklog/20261205-live3.md` §15、`audit/20261205-live3-c1-r1.md`、`experiments/cwa_probe/results/probe-20261205-live3.json` |
| W-LIVE-4 的來源 | git 中的 `worklog/20261205-live4.md` §15～27、`audit/20261205-live4-c1-r1.md`、`experiments/cwa_probe/results/probe-20261205-live4.json`、`decision-20261205-g-rb.md` §1、§2.3 |
| W-AB12-B4 的來源 | `worklog/20261205-ab12-b4.md` §2、§4、§5；`audit/20261205-ab12-b4-c1-r1.md` |
| 不讀的範圍 | 沒有讀 repo 外的任何資料夾（W-LIVE-2／3／4 的 repo 外 evidence 對本 Ticket 是 L0） |

派工內容附了一個 derivation 的 SHA-256，它和 `derivation-ti-j-doc.md` 檔案本身的 SHA-256（`4ac18449…`）不一致。可能的原因是派工者雜湊的是 Issue 內文，而不是這個檔。本 Executor 以 commit `cc06d0b` 中的檔為準，沒有自行判定哪一個值正確（見第 11 節 C-1）。

## 2. Executing role and binding reference

| 項目 | 內容 |
| --- | --- |
| 角色 | Executor（`.claude/agents/gov-executor.md`） |
| Binding（觀測） | model `claude-opus-5-5`，effort high（Bindings 第 3.6 節；從本 session 的系統資訊觀測） |
| Bounded assignments | 沒有派工 `gov-investigator` 或 `gov-bounded-worker`，全部由本 Executor 自己執行並核對 |
| 自我審查 | 本 worklog 中的核對都是 self-verification，不是 independent audit |
| 工具上的限制 | 本 session 的 Bash 工具無法使用。git 指令改用 Git 附的 `bash.exe`，透過 PowerShell 執行暫存的 `.sh`。這些暫存檔放在 repo 外的 session 暫存區，沒有進 git |

## 3. 範圍與排除

- 修改的只有 `DESIGN.md`、`README.md` 中 §5.2 分配的位置（第 6 節逐區對照），以及本 worklog。
- 沒有修改的部分：§3 與 §3.1 的 Mermaid、Algorithm 1 的程式碼區塊、§1、§2、§9.3、§9.4、§13.1～§13.5、Change Log 既有的列、檔首既有的歷史區塊（2026-12-05 的 B3 區塊，以及 2026-12-03 和更早的區塊）、§11 的 E1 Lite 與 E2 小節、§11 W-LIVE-2 小節的既有行、全部的指令字串（第 9.1 節、第 5.1 節）。
- 沒有做文字潤飾，也沒有處理 R1-94-01／02、O-1（DD-DOC31-4）。
- 沒有讀取、列出或搜尋 `data/`；沒有用任何指令探測名為 `data` 或 `.env` 的路徑；私有檔計數只用 `git ls-files`；每次搜尋都指定明確路徑；沒有執行 `experiments/` 下的任何腳本；沒有啟動 Streamlit；沒有呼叫 LLM；沒有發出網路請求；沒有讀 repo 外的路徑（E-8）。

## 4. Work performed

1. 讀了 Issue #97 的原文（派工內容附上）、`derivation-ti-j-doc.md` 全文、`decision-20261205-g-rb.md`、SPEC-KB v1.1 的 derivation、R1b 與 phase acceptance-2，以及 W-LIVE-3、W-LIVE-4、W-AB12-B4 的 worklog 與 audit（各取規定的節），還有 `worklog/issue-93.md` §6 和 `worklog/issue-94.md`（格式參考）。
2. 取得 B4 的 commit 日期（2026-12-05），並核對下列「程式等於」的關係（第 5.2 節）：`9fefbb7`→`058b19e` 只差兩個檔；`9693339` 的程式等於 B3；`12b30ad`、`8ad5f8d` 的程式等於 B4。
3. 依 §5.2 依序修改：`DESIGN.md` 的檔首、§3、§3.1、§4、§5、§6、§7、§8、§9.1、§9.2、§9.5～§9.7、§10、§11、§12、Conclusion、Change Log；`README.md` 的目前狀態、結果摘要、安裝、已驗證的步驟、`--config`，以及其餘提到 W-LIVE-2 的句子。
4. 用全域取代把舊標記「現況（2026-12-05，程式基線 `9fefbb7`）」換成 B4 標記。之後把 B3 檔首區塊的標題行，以及 Change Log DOC-13 列中引用舊標記的文字，以 targeted Edit 還原成原文（保留區塊位元相同，第 9.1 節）。
5. 做了以下核對：§3、§8 對照表的函式（第 7 節）、E-10（第 8.1 節）、E-4（第 8.2 節）、E-6（第 8.3 節）、V-1～V-5 與 RS-DOC31-7 的逐字比對（第 8.4 節）、保留區塊的雜湊（第 9.1 節）、範圍（第 9.2 節）、E-9（第 5.2 節），以及完整的 pytest（第 9.3 節）。

## 5. HR-11、HR-12 的條件（v3.1）與程式凍結

### 5.1 HR-11：不重跑的條件（E-5 的指令字串）

用 Python 比對 BASE 與 subject 兩份文件中全部的 fenced code blocks，以及含 `.venv/Scripts` 或 `streamlit run` 的行內指令：

| 檔 | BASE 的 fenced blocks | subject 的 fenced blocks | 逐字相同 | 行內指令字串（BASE→subject） |
| --- | --- | --- | --- | --- |
| `DESIGN.md` | 15 | 15 | 是 | 9→9，集合相同 |
| `README.md` | 13 | 13 | 是 | 0→0 |

下表核對 12 行指令字串。每一行都用 `grep -c -F` 在 subject 中計數，並與 `worklog/20261205-ab12-b4.md` §4（第 1～11 行）和 `worklog/issue-93.md` §6（第 1～12 行）逐字比對：

| # | 指令 | README | DESIGN | ab12-b4 §4 | issue-93 §6 |
| --- | --- | --- | --- | --- | --- |
| 1 | `python -m venv .venv` | 1 | 1 | 相同 | 相同 |
| 2 | `.venv/Scripts/python.exe -m pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"` | 1 | 1 | 相同 | 相同 |
| 3 | `.venv/Scripts/python.exe -m pytest -q` | 1 | 1 | 相同 | 相同 |
| 4 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | 1 | 1 | 相同 | 相同 |
| 5 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py` | 1 | 1 | 相同 | 相同 |
| 6 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py` | 2（第 12 行是它的延伸） | 2 | 相同 | 相同 |
| 7 | `.venv/Scripts/python.exe -m streamlit run app/ui0_mock_app.py` | 1 | 1 | 相同 | 相同 |
| 8 | `python -m http.server 8765 --bind 127.0.0.1 --directory prototype` | 1 | 1 | 相同 | 相同 |
| 9 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan --help` | 1 | 1 | 相同 | 相同 |
| 10 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan` | 2（第 9 行是它的延伸） | 3（同上，另含 §10 命令列段） | 相同 | 相同 |
| 11 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.history seed --help` | 1 | 1 | 相同 | 相同 |
| 12 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py -- --config <設定檔路徑>` | 在 fenced block 中，與 BASE 相同 | 同左 | 不適用（ab12-b4 只有 11 個） | 相同 |

結論：指令字串一字未改，subject 的程式等於 B4（第 5.2 節），因此 HR-11（v3.1）不重跑的條件成立。兩份文件引用 W-AB12-B4 的寫法是：受測 commit `8ad5f8d`（程式等於 `058b19e`）、`17382 passed`（約 11 分鐘）、`docs/governance/records/worklog/20261205-ab12-b4.md`。

### 5.2 E-9 與 HR-12 的條件

| 檢查 | 結果 |
| --- | --- |
| `git diff --quiet 058b19e -- src app tests pyproject.toml .streamlit`（working tree，commit 前） | exit **0** |
| `git diff --quiet 058b19e HEAD -- src app tests pyproject.toml .streamlit` | exit **0** |
| `git diff --name-only 2c2bc31 -- experiments`（working tree） | **空** |
| HR-12：`git diff --quiet 058b19e 12b30ad -- src app tests pyproject.toml .streamlit` | exit **0** |
| W-AB12-B4 的受測 commit：`git diff --quiet 058b19e 8ad5f8d -- …`（同一組路徑） | exit **0** |
| W-LIVE-3 的 HEAD：`git diff --quiet 9fefbb7 9693339 -- …`（同一組路徑） | exit **0**（程式等於 B3） |
| `git diff --name-status 9fefbb7 058b19e` | 只有 `src/moto_copilot/planner/llm/explain_kb.py`、`tests/test_planner_kb.py`，以及文件與紀錄；`experiments/` 只新增了 `cwa_probe/results/probe-20261205-live3.json` |
| `git diff --name-status 058b19e HEAD -- experiments` | 只新增了 `cwa_probe/results/probe-20261205-live4.json` |

HR-12 的條件成立。§10 與 README 的 `--config` 段都改寫為「已在 W-LIVE-4 實際執行（commit `12b30ad`，程式等於 `058b19e`；`docs/governance/records/worklog/20261205-live4.md` 第 21 節；Snapshot Mode）」，並說明這一步需要私有的設定與資料檔，不在全新的環境中執行。W-LIVE-2（`2bc3ada`）的那一句改成「B3 上的紀錄：W-LIVE-2 曾以同一個形式執行…，作為現況的證據已由 W-LIVE-4 取代」。伺服器選項沒有寫進文件。

E-9 在 commit 之後也要在 subject 上重做一次。結果記在回報中（不寫進本檔，因為 subject 的 hash 在 commit 之後才存在）。

## 6. 變更表（E-3）

行號是 subject 中的行號。「分配」指 `derivation-ti-j-doc.md` §5.2 的哪一列。依據的紀錄都以 §5.4 為準。

### 6.1 `DESIGN.md` 的檔首（新的第 3～10 行）

| 位置 | 舊內容 → 新內容 | 依據 | 分配 |
| --- | --- | --- | --- |
| 第 3～7 行（新增） | 新的 B4 現況區塊：B4 的定義（G-RB 事件 463；與 B3 只差 `explain_kb.py` 與它的測試）；B3 之後的程式變更（SPEC-KB v1.1、DD-KB-7 v1.1）；W-LIVE-3（B3）、W-LIVE-4（B4）、W-AB12-B4 的摘要；支出累計 US$6.629282；D-61、NOT RUN 與 NOT VERIFIED 同 B3 的紀錄；最後一句是 RS-DOC31-7 的 OC-1 句 | DD-DOC31-1、2；RS-DOC31-2、3、7；HR-11 | 檔首 |
| 第 9 行（新增） | 「> 以下是 2026-12-05（程式基線 `9fefbb7`）的狀態紀錄（歷史，不是現況）。」 | §5.2 檔首列的指定文字 | 檔首 |
| 第 11～16 行 | B3 區塊：位元相同（第 9.1 節 `header_b3_block`） | 保留 | — |

### 6.2 §3、§3.1、§4、§5、§6

| 位置 | 舊內容 → 新內容 | 依據 | 分配 |
| --- | --- | --- | --- |
| 第 194 行（§3 前言） | 標記換成 B4；W-LIVE-2 → W-LIVE-2～4（W-LIVE-2、3 是 B3 上的紀錄） | DD-DOC31-2、3 | §3 |
| 第 211 行（§3 表頭） | 基線 `9fefbb7` → `058b19e`；核對紀錄 `issue-94.md` → `issue-97.md`（每個函式都在 `058b19e` 上以 `git grep` 核對，見第 7 節） | §5.2 §3 列；AC(3) | §3 |
| 第 218 行（`PL`） | 真實 API 的規劃：W-LIVE-2（4 次）、W-LIVE-3（4 次）在 B3 上，W-LIVE-4（5 次）在 B4 上 | RS-DOC31-1、2 | §3 |
| 第 219、220 行（`VA`、④） | W-LIVE-2 → W-LIVE-2～4（W-LIVE-2、3 是 B3 上的紀錄） | worklog live3 §15、live4 §15～27 | §3 |
| 第 224 行（`T2`） | 加入 W-LIVE-3（B3；3 個請求）與 W-LIVE-4（3 個請求）的取得 | probe live3／live4；RS-DOC31-1(1)、2(1) | §3 |
| 第 226、227 行（`T4`、`PM`） | W-LIVE-2 → W-LIVE-2～4：規則 4 都是 UNKNOWN；都沒有「更新 Profile」與上傳 | live3 §15、live4 §20 | §3 |
| 第 228 行（⑥） | 加入 `planner/llm/explain_kb.py`（`_KB_RULES`）與 DD-KB-7 v1.1 的實作狀態；W-LIVE-4 的出處事實（各次的 `citations`、S-F2 顯示 `KB-CWA-DUSK`、S-F1 沒有出處與 G-1），用的是 RS-DOC31-2 的用語；W-LIVE-2、3 改為 B3 上的紀錄 | RS-DOC31-2(3)(4)、RS-DOC31-4 | §3 ⑥ 列 |
| 第 230 行（⑧） | 介面上的真實資料：W-LIVE-2 一次、W-LIVE-3 一次（B3）、W-LIVE-4 兩次 | live3 §15、live4 §21 | §3 |
| 第 231 行（設定列） | `--config` → W-LIVE-4（commit `12b30ad`，程式等於 `058b19e`） | HR-12 | §3 設定列 |
| 第 240、241 行 | 標記換成 B4（內容仍然正確：E2 的程式自 `73a6bfc` 起沒有修改，已核對） | DD-DOC31-2 | §3 |
| 第 271 行（§3.1） | 標記換成 B4；W-LIVE-2～4 | DD-DOC31-2、3 | §3.1 |
| 第 326、328、330 行（§4.1） | 標記換成 B4；紀錄加入 `20261205-live3.md`、`20261205-live4.md` | DD-DOC31-2 | §4 |
| 第 334 行（§4.2） | 標記換成 B4；W-LIVE-2～4 | 同上 | §4 |
| 第 399、401、404、405 行（§4.3） | 標記換成 B4；W-LIVE-2～4；第 405 行寫出 W-LIVE-4 的引用事實（RS-DOC31-2 的用語）、W-LIVE-2、3 沒有引用，並註明引用不保證（§12） | RS-DOC31-2；V-5 | §4 |
| 第 417、419～422、425 行（§5 表） | 標記換成 B4；W-LIVE-2～4 的預報與日出日沒取得（W-LIVE-3、4 各一次請求組） | probe live3／live4 | §5 |
| 第 431 行（§5） | 氣象署請求：加入 W-LIVE-3（3 個）與 W-LIVE-4（3 個）；Anthropic 的部分加入 W-LIVE-2～4；累計 US$5.224340 → US$6.629282（估計，計入方法見 §9.7） | RS-DOC31-3 | §5 |
| 第 443、444、607、822 行 | 只把標記換成 B4（內容在 B4 仍然正確：`pyproject.toml` 自 `9cc4773` 起、`experiments/e1_lite` 的程式自 `b4ed9c6` 起都沒有變更，已用 `git log` 核對） | DD-DOC31-2 | §5、§6 |
| 第 873 行（§6.3） | E2 的重現改成 RS-DOC31-8 的寫法：以凍結 commit 為準（D-39）；HEAD（程式基線 `058b19e`）的 EF-6 指紋與凍結清單不同；SPEC-KB v1.1 沒有修改 D-39 的凍結檔（KB7-AC7） | RS-DOC31-8 | §6 |

### 6.3 §7、§8

| 位置 | 舊內容 → 新內容 | 依據 | 分配 |
| --- | --- | --- | --- |
| 第 992 行（§7 整合證據） | 加入 W-LIVE-4 的引用事實（RS-DOC31-2 的用語）；W-LIVE-2、W-LIVE-3 改為 B3 上的紀錄（`citations` 為空，重算的檢索結果中有相關條目） | RS-DOC31-2；§5.2 §7 列 | §7 |
| 第 1007 行（新增） | 在 DD-KB-7 的條目之後新增 **DD-KB-7 v1.1**：`_KB_RULES` 的第六條（摘要依 `git show 058b19e:src/moto_copilot/planner/llm/explain_kb.py`）；E2 凍結的 `prompts.py` 沒有修改；fail closed 的出處檢查不變；依據 record 是 derivation §5.1、R1b、phase acceptance-2。另寫明「實際執行的觀察只寫在 §11 與 §12」，不寫效果 | RS-DOC31-4；AC(4) | §7 |
| 第 1069、1071 行（§8） | 標記換成 B4；對照表頭基線改為 `058b19e`、核對紀錄改為 `issue-97.md` | §5.2 §8 | §8 |
| 第 1076、1084、1087、1095 行（第 01、09–15、18、26 行） | 標記換成 B4；W-LIVE-2～4（W-LIVE-2、3 是 B3 上的紀錄）；第 18 行：W-LIVE-2～4 都沒有進入重新規劃（live4 §20：沒有重新規劃） | live3 §15、live4 §20 | §8 |
| 第 1092 行（第 23 行） | 加入 `planner/llm/explain_kb.py`（`_KB_RULES`）與 DD-KB-7 v1.1；寫出 W-LIVE-2（B3）、W-LIVE-3（B3）、W-LIVE-4（B4）各自的說明與 `citations` 事實 | RS-DOC31-1(2)、2(3)(4)、4 | §8 |
| 第 1097 行 | 「在 `9fefbb7` 上沒有逐項重新核對」→「在 `9fefbb7` 與 `058b19e` 上都沒有逐項重新核對」（排序的程式自 `2141ab4` 起沒有變更，已用 `git log` 核對） | DD-DOC31-3 | §8 |

### 6.4 §9.1、§9.2、§9.5、§9.6

| 位置 | 舊內容 → 新內容 | 依據 | 分配 |
| --- | --- | --- | --- |
| 第 1124 行 | `ls-tree` 的基線改為 `058b19e`；註明 B4 之後 `experiments/` 只新增 W-LIVE-4 的摘要 | §5.2 §9 列；DD-DOC31-5 | §9 |
| 第 1126 行 | 表頭「位置（程式基線 `058b19e`）」 | DD-DOC31-2 | §9 |
| 第 1133、1136 行 | `llm` 的檔案清單加入 `explain_kb.py`；kb 列加入 SPEC-KB v1.1 | `git ls-tree 058b19e -- src/moto_copilot/planner/llm/`；RS-DOC31-4 | §9 |
| 第 1140、1153 行 | 只把標記換成 B4 | DD-DOC31-2 | §9 |
| 第 1145 行（cwa_probe 列） | 加入 `probe-20261205-live3.json` 與 `probe-20261205-live4.json`（後者是 B4 之後加入的） | `git ls-tree` | §9 |
| 第 1192 行（支出段） | 加入 W-LIVE-3 與 W-LIVE-4 的計入值，累計 US$6.629282，實際帳單 NOT VERIFIED | RS-DOC31-3 | §9 |
| 第 1200、1205～1208 行（§9.2） | 只把標記換成 B4。內容在 B4 仍然正確：B4 只改了 `explain_kb.py`，它的 import 沒有改變模組依賴 | DD-DOC31-2 | §9 |
| 第 1210 行（`app` 列） | 標記換成 B4；「在 `9fefbb7` 與 `058b19e` 都沒有逐項重新核對」；`app/` 不提到 `SpendAuthorization` 等名稱的核對改為在 `058b19e` 上（第 7.2 節） | DD-DOC31-3；第 7.2 節 | §9 |
| 第 1308 行（§9.5） | 改為依 SPEC-DOC v3.1（DOC-14，Issue #97）以 B4 同步；SPEC-DOC v3（DOC-10～13）以 B3 同步，已 phase-accepted（歷史） | derivation §6.1；`decision-20261205-spec-doc-v3-phase-acceptance.md` | §9 |
| 第 1316 行 | 只把標記換成 B4 | DD-DOC31-2 | §9 |
| 第 1328 行（§9.6） | Tickets #7～#95 → #7～#97；#96（SPEC-KB v1.1）、#97（SPEC-DOC v3.1）在同一份 run record 中 | run record 事件 465 | §9 |

### 6.5 §9.7

| 位置 | 舊內容 → 新內容 | 依據 | 分配 |
| --- | --- | --- | --- |
| 第 1376 行（標題） | 標記換成 B4 | DD-DOC31-2 | §9.7 |
| 第 1378 行（前言） | B4 的定義（G-RB 事件 463；與 B3、`2bc3ada`、`9693339` 的關係）；授權與委任 D-1～D-66；「也不寫 OC-1 任何 acceptance boundary 的判定結果」 | G-RB；RS-DOC31-7 | §9.7 |
| 第 1388、1400、1404 行 | routing、planner LLM、Rider Profile 的列：W-LIVE-2～4（W-LIVE-2、3 是 B3 上的紀錄）；Planner 的真實 API 規劃：W-LIVE-2 4 次、W-LIVE-3 4 次、W-LIVE-4 5 次 | live3 §15、live4 §15～27 | §9.7 |
| 第 1403 行（kb 列） | 加入 SPEC-KB v1.1（DD-KB-7 v1.1，phase-accepted） | RS-DOC31-4 | §9.7 kb 列 |
| 第 1411 行（E2 程式列） | 重現的寫法照 RS-DOC31-8 | RS-DOC31-8 | §9.7 |
| 第 1419 行（W-LIVE-2 列） | 改為「B3 上的紀錄」，已被 W-LIVE-4 取代作為現況的證據（TI-LIVE2-SUPERSEDED） | HR-12；TI-LIVE2-SUPERSEDED | §9.7 W-LIVE-2 列 |
| 第 1420～1422 行（新增） | 新增 W-LIVE-3（B3）、W-LIVE-4（B4）、W-AB12-B4 三列，各有紀錄、狀態、audit PASS、「不是 E1 Lite 或 E2 的結果」 | live3、live4、ab12-b4 的 worklog 與 audit | §9.7 |
| 第 1423 行（氣象署探測列） | 加入 W-LIVE-3 與 W-LIVE-4 的取得 | probe live3／live4 | §9.7 |
| 第 1427 行（支出列） | RS-DOC31-3 的全部內容：W-LIVE-3 的 (a)＋(b)、子額度 US$3.00（D-63）已用完；W-LIVE-4 的 (a)＋(b)、子額度 US$2.00（D-65）；累計 US$6.629282；整體額度 US$30；實際帳單 NOT VERIFIED | RS-DOC31-3 | §9.7 支出列 |
| 第 1428、1444 行（OC-1） | 舊的「沒有任何一項是 PASS」→ RS-DOC31-7 的句子（逐字） | RS-DOC31-7；AC(8) | §9.7 OC-1 列 |
| 第 1439 行 | 只把 W-LIVE-2 → W-LIVE-2～4 | DD-DOC31-3 | §9.7 |
| 第 1441 行（`citations` 列） | 依 RS-DOC31-2 改寫：W-LIVE-2、3 在 B3 上沒有引用；W-LIVE-4 在 B4 上以程式呼叫的三次都有引用，正式入口的兩次規劃中一次顯示出處、一次沒有；引用不保證（§12） | RS-DOC31-2；V-5 | §9.7 citations 列 |
| 第 1443 行（計費列） | W-LIVE-2～4 的計入 | RS-DOC31-3 | §9.7 |

### 6.6 §10

| 位置 | 舊內容 → 新內容 | 依據 | 分配 |
| --- | --- | --- | --- |
| 第 1448 行（前言） | 改為 HR-11（v3.1）的寫法：在程式基線 `058b19e` 的全新 checkout 與全新的 `.venv` 中照文字執行過（受測 commit `8ad5f8d`，程式等於 `058b19e`；`20261205-ab12-b4.md`）；B3 上同一組執行是歷史紀錄 | HR-11 | §10 |
| 第 1461 行 | 只把標記換成 B4 | DD-DOC31-2 | §10 |
| 第 1469 行（pytest） | `17377 passed`（約 12 分鐘）→「`17382 passed`，exit 0（約 11 分鐘；W-AB12-B4）」 | ab12-b4 §4 第 3 個指令 | §10 |
| 第 1489、1499、1513 行 | 只把標記換成 B4 | DD-DOC31-2 | §10 |
| 第 1497 行（health） | 「以 `--server.port` 指定」→「各以預設的連接埠依序啟動」（W-AB12-B4 的伺服器類指令都在預設的連接埠依序執行，ab12-b4 §4 第 5～7 個指令） | HR-11；ab12-b4 §4 | §10 |
| 第 1521 行（`--config`） | 依 HR-12 改寫（第 5.2 節） | HR-12 | §10 `--config` 段 |
| 第 1525 行 | W-LIVE-2～4（W-LIVE-2、3 是 B3 上的紀錄） | DD-DOC31-3 | §10 |
| 第 1563、1565 行（需要授權、本次沒有執行） | W-LIVE-4（B3 上的紀錄是 W-LIVE-2、W-LIVE-3）；W-LIVE-2～4 | TI-LIVE2-SUPERSEDED | §10 |
| 第 1567 行（E2 列） | 改成 RS-DOC31-8 的寫法 | RS-DOC31-8 | §10 E2 列 |
| 指令字串 | **一字不改**（第 5.1 節） | HR-11 | — |

### 6.7 §11

| 位置 | 舊內容 → 新內容 | 依據 | 分配 |
| --- | --- | --- | --- |
| 第 1573 行（前言） | 標記換成 B4；列出 W-LIVE-3（B3 上的四次規劃）與 W-LIVE-4（B4 上的五次規劃）的小節 | §5.2 §11 列 | §11 |
| 第 1762 行（新增一行） | RS-DOC31-1 第 5 項指定的一行（逐字）。位置是 W-LIVE-2 小節的粗體標題段之後、第一個條列（「- **執行的內容。**」）之前，兩者之間沒有空行（說明見第 11 節 C-2） | RS-DOC31-1(5) | §11 |
| 第 1774～1786 行（新增） | **W-LIVE-3 小節**：開頭寫明是 B3 上的紀錄。內容有：執行的內容（2026-12-05，HEAD `9693339`，程式等於 B3，D-23 的公開地標，四次規劃，G+9、G+2、G+9 與 S-D）；情境的設計目的（TI-L3-SCENARIO-DISCLOSE）；Snapshot Mode；氣象署 3 個請求；計畫狀態與規則 1～5 的三值結果及原因代碼；`attached`、`citations` 為空、重算的 `doc_id`；S-D 沒有出處；支出（RS-DOC31-3）；Rider Profile（D-54）；audit PASS；「不是 E1 Lite 或 E2 的結果，也不是 OC-1 的判定」 | RS-DOC31-1(1)～(5)；live3 §15；audit live3 | §11 |
| 第 1788～1804 行（新增） | **W-LIVE-4 小節**。內容有：執行的內容（HEAD `12b30ad`，程式等於 `058b19e`，S-E1～S-E3 與 W-LIVE-3 的 S-C1～S-C3 逐字相同，G+9、G+2、G+9）；情境的設計目的；Snapshot Mode；3 個請求都成功；規則的三值結果；`citations`（S-E1 DUSK＋TERRAIN、S-E2 DUSK、S-E3 DUSK＋TERRAIN，都在重算的檢索結果中）；S-F1（G+1）規則 1、3 PASS、規則 4 UNKNOWN、沒有出處、G-1；S-F2（G+2）顯示 `KB-CWA-DUSK` 的標題與位置；沒有重新規劃；V-2（逐字，在「- **內部欄位名稱。**」條列中）；支出（RS-DOC31-3）；Rider Profile（D-54）；audit PASS；不寫因果、不寫成一般行程都會附出處 | RS-DOC31-2(1)～(8)、RS-DOC31-3、V-2；live4 §15～27；audit live4 | §11 |
| E1 Lite、E2 小節與 W-LIVE-2 小節的既有行 | 位元相同（第 9.1 節） | 保留 | — |

### 6.8 §12 與 Conclusion

| 位置 | 舊內容 → 新內容 | 依據 | 分配 |
| --- | --- | --- | --- |
| 第 1825、1837、1839、1843～1846、1858、1875～1878、1886 行 | 標記換成 B4；W-LIVE-2 → W-LIVE-2～4（W-LIVE-2、3 是 B3 上的紀錄） | DD-DOC31-2、3 | §12 |
| 第 1848 行 | 介面上的出處顯示：W-LIVE-2、W-LIVE-3（B3 上的紀錄）、W-LIVE-4 | live4 §21 | §12 |
| 第 1861 行（路況） | W-LIVE-2～4 的規則 4 都是 UNKNOWN | live3 §15、live4 §20 | §12 |
| 第 1903 行 | W-LIVE-2 標為 B3 上的紀錄 | DD-DOC31-3 | §12 |
| 第 1904 行（E2 重現列） | RS-DOC31-8 | RS-DOC31-8 | §12 E2 列 |
| 第 1905 行（TI-CONF-CITE-DISPLAY 列） | 加入 W-LIVE-3 的事實（B3，沒有出處）與 W-LIVE-4 的事實（S-F2 顯示 `KB-CWA-DUSK` 的標題與位置，S-F1 沒有出處） | live3 §15、live4 §21 | §12 CITE-DISPLAY 列 |
| 第 1908、1909 行（表尾新增） | V-1、V-5（逐字，3 欄，與 §12 表頭的欄數相同） | §5.6 | §12 表尾 |
| 第 1924 行（Contribution 4） | 加一句事實：「B4 上的 W-LIVE-4 中，Planner 的說明使用並引用了知識庫的條目（§11）；這是少數幾次的觀察，引用是否出現不保證（§12）。」不寫因果、不寫已改善 | §5.5；RS-DOC31-2(5) | Conclusion |
| 第 1936 行（新增） | V-3（逐字），放在 Future Work 條列的最後 | §5.6 | Conclusion |
| 第 1938 行 | 改為指向 §11 的 W-LIVE-2～4（B3 上兩項：W-LIVE-2 四次、W-LIVE-3 四次，都沒有引用；B4 上一項：W-LIVE-4 五次，以程式呼叫的三次都有引用，正式入口兩次中一次顯示出處） | §5.5 | Conclusion |

### 6.9 Change Log

| 位置 | 舊內容 → 新內容 | 依據 | 分配 |
| --- | --- | --- | --- |
| 第 1993 行（新增） | DOC-14 的一列：SPEC-DOC v3.1、本檔路徑、修改的位置與依據摘要 | §5.2 Change Log 列 | §13 表尾 |
| 第 1992 行（DOC-13 列） | 全域取代把這一列的文字也改了，已還原成原文；位元相同（第 9.1 節 `changelog_existing`） | 保留 | — |

### 6.10 `README.md`

| 位置 | 舊內容 → 新內容 | 依據 | 分配 |
| --- | --- | --- | --- |
| 第 13 行（標題） | 「目前狀態：現況（2026-12-05，程式基線 `058b19e`）」 | DD-DOC31-2 | 目前狀態 |
| 第 15 行（新增） | B4 的定義（與 B3 只差 `explain_kb.py` 與它的測試） | DD-DOC31-1 | 目前狀態 |
| 第 17 行 | 知識庫加入「說明的附加規則含 DD-KB-7 v1.1 的第六條」 | RS-DOC31-4 | 目前狀態 |
| 第 18 行 | W-LIVE-2 → W-LIVE-4 | §5.2 README 第 16 行 | 目前狀態 |
| 第 21 行 | 加入 W-LIVE-4（程式等於 `058b19e`）、W-LIVE-2／3（B3，已被取代）、W-AB12-B4；都不是 E1 Lite 或 E2 的結果 | §5.2 README 第 19 行 | 目前狀態 |
| 第 38～46 行（新增） | **W-LIVE-4 段**。內容有：紀錄與 audit；公開地標；Snapshot Mode、資料快照、當天取得的快照；3 個請求；情境的設計目的（逐字相同，G+9、G+2、G+9；正式入口的 G+1、G+2）；Rider Profile（D-54）；三值結果；V-4（逐字）；支出（RS-DOC31-3）；由配速導出的值不進 git | RS-DOC31-2、3；V-4 | 結果摘要 |
| 第 48 行 | 原本的 W-LIVE-2 段縮寫成「W-LIVE-2、W-LIVE-3（B3 上的紀錄）」一段，寫明已被 B4 上的 W-LIVE-4 取代；加入 W-LIVE-3（`9693339`，程式等於 B3，沒有引用、沒有出處，US$0.555834） | RS-DOC31-1 | 結果摘要 |
| 第 72 行（安裝） | 依 HR-11 改寫（`058b19e` 的全新 checkout；受測 commit `8ad5f8d`；套件版本與 B3 的紀錄相同） | HR-11；ab12-b4 §5 | README 第 68 行 |
| 第 78 行（已驗證的步驟） | 依 HR-11 改寫 | HR-11 | README 第 74 行 |
| 第 133 行（`--config`） | 依 HR-12 改寫（W-LIVE-4、`12b30ad`、§21、Snapshot Mode）；W-LIVE-2 改為 B3 上的紀錄、已被取代 | HR-12 | README 第 129 行 |
| 第 152 行（`rider_profile`） | W-LIVE-2 標為 B3 上的紀錄；加上 W-LIVE-4 也是一般的重型機車、不是騎士的車（D-54）。依據：`derivation-w-live-4.md` 第 75、156 行（D-24／D-54 的一般值）、live4 worklog 第 541 行 | §5.2：紀錄支持時擴充 | README 其餘 |
| 第 167 行（錨點檔） | W-LIVE-2 標為 B3 上的紀錄。W-LIVE-3／4 的紀錄沒有寫錨點檔的內容，所以**保留原句（仍然正確）**，不擴充 | §5.2 的「仍然正確」 | README 其餘 |
| 第 196 行 | W-LIVE-2 → W-LIVE-4（B3 上的紀錄是 W-LIVE-2、W-LIVE-3） | TI-LIVE2-SUPERSEDED | README 其餘 |
| 第 206 行（氣象署授權） | W-LIVE-2 → W-LIVE-2～4（W-LIVE-3、4 依 D-63、D-65 的授權取得） | live3／live4 的 derivation | README 其餘 |
| 第 231 行（資料來源表） | 結構探測加入 W-LIVE-3 與 W-LIVE-4 各一次 | probe live3／live4 | README 其餘 |
| 第 245 行（私有資料夾） | 標為「這是 B3 上的紀錄」。W-LIVE-3／4 的資料夾名稱沒有在文件中寫出（L0），所以**保留原句（仍然正確）** | §5.2 的「仍然正確」 | README 其餘 |
| 第 258 行 | 進 git 的只有 worklog、審查紀錄與結構摘要：W-LIVE-2～4（live3／live4 的 worklog、audit、probe 摘要都已在 git 中追蹤，已用 `git ls-files --error-unmatch` 核對） | 第 5.2 節 | README 其餘 |
| 第 264 行（AI 使用） | W-LIVE-2～4；因為句中提到 W-LIVE-4 的 Planner，加上子字串「說明可能含內部欄位名稱，見 `DESIGN.md` §12」 | V-4 之後的規則 | README 其餘 |

## 7. 對照表的函式與 `git grep` 核對（AC(3)）

### 7.1 §3、§8 對照表

用 Python 解析 subject 中 §3 對照表（第 213～231 行）與 §8 對照表（第 1073～1095 行）的「實作」欄，取出每一組「`檔案`（`名稱`…）」與「`檔案` 的 `名稱`」。路徑規則是：`app/`、`experiments/` 開頭的照原樣，其餘加上 `src/moto_copilot/`。每一組都在 `git show 058b19e:<檔>` 中查找 `def`、`class` 或賦值。

- 共 **216 組**。其中 **193 組**的名稱就定義在所寫的檔中。
- 其餘 23 組都是表中寫成「呼叫」「其中呼叫」「建立」「以…建立」的引用，不是寫成「定義於」。這些名稱都另外在 `058b19e` 上用 `git grep` 找到定義，也確認所寫的檔確實引用了它：
  - `SpendAuthorization` 定義在 `planner/llm/budget.py`，`transport.py` 有 import。
  - `Rule3Input`、`StationInputs` 定義在 `planner/types.py`。`judge_rule3` 定義在 `validator/rule3.py`，`make_rule_result` 定義在 `validator/results.py`；`rule3_provider.py` 與 `product/route_tools.py` 都有引用。
  - `load_backend` 定義在 `product/backend.py`，`ProductBackend` 定義在 `app/mtc_app/backend.py`。`st.cache_resource`、`load_backend` 與 `backend.ProductBackend()` 都在 `app/main.py` 中使用。
  - `PlanContext` 定義在 `planner/run.py`，它的 `planner`、`resolve_route`、`route_tools`、`knowledge` 欄位都存在。`understand`、`replan`、`explain` 在 `planner/types.py`（`PlannerSteps`）與 `planner/llm/steps.py` 中定義。
  - `dusk_for_route` 定義在 `planner/weather.py`；`events_for`、`no_source` 定義在 `sources/road_events.py`；`build_rule3_input` 定義在 `planner/rule3_provider.py`。這些都由 `product/route_tools.py` import。
  - `recommend` 定義在 `validator/status.py`，`planner/replan.py` 有 import；`stop_reason`、`max_replans` 是 `replan.py` 中的欄位或值。
  - `evaluation_failed`、`infeasible`、`output_validation_error` 是 `planner/run.py` 中的 `result_kind` 值或函式；`validate_plan_response` 定義在 `plan/validate.py`，`run.py` 有 import。
- 表中所有路徑共 74 個（不重複），在 `058b19e` 上都存在，只有一個例外：第 231 行的 `mtc_app/backend.py`。它是 BASE 中就有的文字，寫在 `app/main.py` 的說明中，指的是 `app/mtc_app/backend.py`（這個檔存在）。這不屬於 DOC-14 的修改原因（DD-DOC31-4），所以沒有改，記為第 11 節 C-3。
- 本 Ticket 新加入的 `planner/llm/explain_kb.py`（`_KB_RULES`）：在 `058b19e` 的第 38 行定義。

### 7.2 §9.2 第 1210 行

| 指令 | 結果 |
| --- | --- |
| `git grep -n -E "SpendAuthorization\|AnthropicTransport\|ValhallaClient\|http_transport\|anthropic" 058b19e -- app` | 沒有命中（exit 1） |
| `git grep -n "moto_copilot.product" 058b19e -- app` | `app/main.py` 有一行 import 和一行 docstring；`app/mtc_app/backend.py` 只有 docstring 中的一句說明，沒有 import |
| `app/main.py` 的 import | `argparse`、`streamlit`、`moto_copilot.product.backend`（`ENTRY_ENV_FILE`、`load_backend`）、`mtc_app` |
| `app/mtc_app/` 的 `moto_copilot` import | `plan`、`planner.form`、`planner.run`、`pace`（`classify`、`timed_rows`）、`history.reading`、`history.store`，與第 1210 行的描述一致 |

## 8. 掃描

### 8.1 E-10：舊標記

`git grep -n -E "9fefbb7|17377|2bc3ada|現況（2026-12-0" -- DESIGN.md README.md`。B4 的標記行不列入；B4 標記的出現次數是 DESIGN 75 次、README 1 次。每一筆命中的分類：

| 檔：行 | 內容 | 分類 |
| --- | --- | --- |
| DESIGN 3、5、7 | B4 區塊中提到 B3（`9fefbb7`）的定義與「同下方 B3 的紀錄」 | 已更新為 B4（指向 B3 的歷史） |
| DESIGN 9 | 「以下是 2026-12-05（程式基線 `9fefbb7`）的狀態紀錄（歷史，不是現況）。」 | 歷史區塊的引言（§5.2 指定的文字） |
| DESIGN 11（兩筆） | B3 區塊的標題與內文 | 歷史區塊（位元相同） |
| DESIGN 20 | 「現況（2026-12-03，程式基線 `d5f157b`）」 | 歷史區塊（位元相同） |
| DESIGN 218、228、992、1092 | 「B3（`9fefbb7`）上」與「B3 上的紀錄」 | B3 的歷史歸屬（已標明） |
| DESIGN 1097、1210 | 「在 `9fefbb7` 與 `058b19e` 上都沒有逐項重新核對」 | 已更新為 B4 |
| DESIGN 1308 | SPEC-DOC v3（DOC-10～13）以 B3 同步，已 phase-accepted | B3 的歷史歸屬（已標明） |
| DESIGN 1378（兩筆） | B4 與 B3、`2bc3ada`、`9693339` 的程式關係 | 已更新為 B4 |
| DESIGN 1419 | W-LIVE-2 列在 `2bc3ada` 上執行 | B3 的歷史歸屬（同列標為「B3 上的紀錄」） |
| DESIGN 1441、1905、1909、1938 | 「W-LIVE-2、W-LIVE-3 在 B3（`9fefbb7`）上」 | B3 的歷史歸屬（已標明） |
| DESIGN 1448 | B3 上同一組執行是歷史紀錄 | B3 的歷史歸屬（已標明） |
| DESIGN 1521 | 「B3 上的紀錄：W-LIVE-2 曾以同一個形式執行（commit `2bc3ada`…）」 | B3 的歷史歸屬（已標明） |
| DESIGN 1762 | RS-DOC31-1(5) 的一行 | B3 的歷史歸屬（已標明） |
| DESIGN 1763 | W-LIVE-2 小節的既有行「程式基線 `2bc3ada`」 | B3 的歷史歸屬（由第 1762 行標明；位元相同） |
| DESIGN 1774 | W-LIVE-3 小節開頭「以下是 B3（`9fefbb7`）上的紀錄」 | B3 的歷史歸屬（已標明） |
| DESIGN 1990、1992（多筆）、1993 | Change Log 既有的 DOC-12／DOC-13 列（含 `17377 passed`、`9fefbb7` 的標記），以及新的 DOC-14 列中「保留 `9fefbb7` 並寫明是 B3 上的紀錄」 | 歷史區塊（既有列位元相同）；DOC-14 列已標明 |
| README 15 | B4 的定義：「與之前的 B3（`9fefbb7`）只差…」 | 已更新為 B4 |
| README 48（兩筆） | 「以下是 B3（`9fefbb7`）上的紀錄」；W-LIVE-2 的 commit `2bc3ada` | B3 的歷史歸屬（已標明） |
| README 72、78 | 「與 B3（`9fefbb7`）上的紀錄…」「B3 上的同一組執行是歷史紀錄」 | B3 的歷史歸屬（已標明） |
| README 133 | 「B3 上的紀錄：W-LIVE-2 曾以同一個形式執行（commit `2bc3ada`…）」 | B3 的歷史歸屬（已標明） |

另外三組掃描：

- **「沒有任何一項是 PASS」**：DESIGN 第 16、26、35、44 行，都在檔首的歷史區塊中（B3 區塊與 12-03 以前的區塊，位元相同），分類為 B3 上的紀錄或歷史。現況中的 OC-1 句（DESIGN 第 7、1428、1444 行）都是 RS-DOC31-7。README 沒有命中。
- **「`citations` 都是空」**：DESIGN 第 15 行（B3 區塊，歷史）；第 228、992、1092 行（都標為 B3 上的 W-LIVE-2／W-LIVE-3）；第 1781 行（W-LIVE-3 小節，B3）；README 第 48 行（B3 段）。全部分類為 B3 上的紀錄（已標明）。
- **「W-LIVE-2」**：subject 中的每一處都屬於以下其中一類：(a) 改為「W-LIVE-2～4」並註明 W-LIVE-2、3 是 B3 上的紀錄；(b) 寫明是「B3 上的紀錄」；(c) 位在 W-LIVE-2 小節（由第 1762 行標明）、檔首歷史區塊或 Change Log 既有的列。沒有任何一處把 W-LIVE-2 當作現況的證據。README 的第 167、245 行屬於 (b)，原句保留（第 6.10 節）。

### 8.2 E-4：用語

詞表是 v3 的詞（`P90|P50|百分位|分位數|警特報|Google|已驗證|驗證過|只留在|不離開本機|只在記憶體|不寫入磁碟|多個 Agent|PASS|完成|即時|官方|維基百科|E1 Lite|E2|一般的重型機車|已接上`），再加上 `驗證|live|改善|使模型|因果|FAIL|AB-9|eta_safe|eta_typ|引用|出處`。

命中的行數：

- `DESIGN.md` 613 行。其中 514 行沒有修改：它們在 BASE 中已經存在，BASE 是經 issue-94 的 R1 審過的狀態，分類是「既有且正確」。另外 99 行是修改或新增的行。
- `README.md` 40 行。其中 27 行沒有修改（既有且正確），13 行是修改或新增的行。

每個詞在 BASE→subject 的行數變化，以及修改或新增行中的命中分類：

| 詞 | DESIGN（BASE→subject） | README（BASE→subject） | 修改或新增行中的命中：分類 |
| --- | --- | --- | --- |
| P90、百分位、分位數 | 14→15、5→6、19→20 | 0→0、1→1、1→1 | 都是 V-1 的「不是 P90，也不是任何百分位數」：新增且符合規則（逐字） |
| 警特報、官方、Google | 18→18、18→18、17→17 | 2→2、3→3、2→2 | 只是因為改了標記而落在修改行上，原句沒有改：既有且正確 |
| 已驗證、驗證過、驗證 | 19→19、9→9、150→152 | 3→4、1→1、8→8 | 「已驗證的步驟」是節名或引用（HR-11）；「不是產品的驗證」是否定句：新增且符合規則 |
| 只留在、不離開本機、只在記憶體、不寫入磁碟、多個 Agent、已接上 | 不變（0 或 2） | 0 | 沒有新增 |
| PASS | 77→85 | 2→3 | 新增的 PASS 都是規則 1～5 的結果（W-LIVE-3／4 的小節、README 的 W-LIVE-4 段），或是 audit record 的結論（「audit … PASS」）。沒有用在 AB、OC-1、E1 Lite、E2 或產品：新增且符合規則 |
| FAIL | 54→54 | 1→1 | 沒有新增 |
| 完成 | 66→68 | 0→0 | 「未完成項目」（節名）、「這不是完成」（D-61）、「整體還沒有完成」：既有用語，符合規則 |
| 即時 | 32→32 | 3→3 | 「即時取得沒有實作」「沒有即時的路況來源」（否定句，只是因為改了標記而落在修改行上）：既有且正確 |
| 維基百科 | 4→4 | 1→1 | kb 列中既有的詞彙表出處（D-52）：既有且正確 |
| E1 Lite、E2 | 107→116、243→260 | 5→6、12→13 | 新增的多是「不是 E1 Lite 或 E2 的結果」，以及 E2 重現的句子（RS-DOC31-8）：新增且符合規則 |
| 一般的重型機車 | 2→4 | 2→2 | W-LIVE-3／4 的 Rider Profile「一般的重型機車，不是騎士的車（D-54）」：新增且符合規則 |
| live | 28→37 | 7→8 | 都是 `live` 模式（NOT RUN）、檔名（`20261205-live3.md` 等、`pln_live`），或 `derivation-w-live-4.md`。沒有一處把結果寫成 live：新增且符合規則 |
| 改善、使模型 | 0→0 | 0→0 | 沒有命中 |
| 因果 | 0→2 | 0→0 | V-5 的「本文件不作因果的陳述」，以及 W-LIVE-4 小節結尾的「本文件不寫 DD-KB-7 v1.1 與引用之間的因果（§12）」。兩者都是否定的揭露，不是因果陳述：新增且符合規則 |
| AB-9 | 1→1 | 0→0 | 修改行中的一筆：§9.7 表中既有的「AB-9 與 ⑥ 的證據是否足夠的判定」（交給 W-OC1-JUDGE，不是判定）：既有且正確 |
| eta_safe、eta_typ | 5→8、6→9 | 0→0 | V-1、V-2、V-3 的逐字文字：新增且符合規則（識別字，不是數值） |
| 引用、出處 | 19→32、36→49 | 3→4、8→9 | W-LIVE-3／4 的引用事實與出處顯示，用 RS-DOC31-2 的用語：「在 B4（DD-KB-7 v1.1）上的這次執行中，Planner 的說明使用並引用了…」；V-4、V-5。沒有「已改善引用」或「新規則使模型引用」：新增且符合規則 |

沒有任何命中需要歸為「已修正」。

### 8.3 E-6：私有資料與憑證

- 私有檔計數：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 是 **0**。
- 在 `git diff -U0 2c2bc31 -- DESIGN.md README.md` 的新增行（176 行）上掃描：
  - 座標樣式（兩位整數加三位以上小數）：0
  - 時刻樣式 `\b[0-2]?\d:[0-5]\d\b`：0
  - `C:/Users`、`C:\Users`：0
  - OS 使用者名稱：0
  - `data/private`：0
  - `live2-data`：0
  - `cwa-probe-raw`：0
  - `evidence/live`：0
  - `user-01`：0
  - `LIVE2-PROFILE`：0
  - `SN-[0-9a-f]{6,}`：0
  - `sk-ant-`：0
  - `CWA-`：9 行。命中的 token 是 `KB-CWA-DUSK`（17 次）、`KB-CWA-TERRAIN`（8 次）、`KB-CWA-TOWN`、`KB-CWA-POP`、`KB-CWA-ALTITUDE`、`TI-CWA-LIMIT`（各 1 次）。這些都是知識庫的 `doc_id` 或 tracked item 的代號，不是授權碼：符合規則。
- 新增行中的 US$ 金額都能在紀錄中找到：0.045592、0.510242、0.555834、5.780174 在 live3 的 audit 中；0.049108、0.80、0.849108、6.629282 在 live4 的 audit 與 `derivation-ti-j-doc.md` 中；其餘金額（2.444166、2.40、0.205356、2.112178、0.46264、15.00、24、30、3.00、2.00、5.224340）在 BASE 中已經存在，或在 D-1／D-63／D-65 的紀錄中。

### 8.4 逐字文字（AC(6)、(7)、(8)）

用 Python 從 `derivation-ti-j-doc.md` 的 fenced blocks 取出 V-1～V-5，以整句做子字串比對：

| 文字 | 位置（subject 的行號） | 結果 |
| --- | --- | --- |
| V-1 | DESIGN 第 1908 行（§12 表尾，3 欄；§12 表頭第 1822 行也是 3 欄） | 逐字 |
| V-2 | DESIGN 第 1799 行（§11 W-LIVE-4 小節的「- **內部欄位名稱。**」條列中） | 逐字 |
| V-3 | DESIGN 第 1936 行（Future Work） | 逐字 |
| V-4 | README 第 44 行（結果摘要 W-LIVE-4 段） | 逐字 |
| V-5 | DESIGN 第 1909 行（§12 表尾，3 欄） | 逐字 |
| RS-DOC31-7 | DESIGN 第 7、1428、1444 行 | 逐字；舊的 OC-1 句只留在歷史區塊（第 16、26、35、44 行） |
| RS-DOC31-1(5) | DESIGN 第 1762 行 | 逐字 |
| README 中其他提到 W-LIVE-4 Planner 說明的句子 | 第 264 行含規定的子字串。第 48 行提到的是 W-LIVE-2／3 的說明，W-LIVE-4 只出現在「逐字相同的情境」與「已被取代」中，不是在講 W-LIVE-4 的 Planner 說明 | 符合 |

## 9. Verification（self-verification，不是 independent audit）

### 9.1 保留的文字（AC(9)，E-5）

用暫存的 Python 腳本，以 SHA-256 比對 BASE（`git show 2c2bc31:DESIGN.md`）與 working tree 的各個區塊。結果是 **ALL BLOCKS IDENTICAL**：

| 區塊 | SHA-256 | 行數 |
| --- | --- | --- |
| §3 的 Mermaid | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` | 31 |
| §3.1 的 Mermaid | `2b65a551ba1d5c87752b8f78decfb813470cce88ea3c0af41e9d5e9a3f3dd6b6` | 34 |
| Algorithm 1 | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` | 34 |
| §13.1 至檔尾 | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` | 348 |
| Change Log 既有的列（表頭至 DOC-13 列） | `7cf68236af55a44252aa5628b97104e25ecc9abaaefbadec7526fa69016a9751` | 51 |
| 檔首 12-03 與更早的歷史區塊 | `2ce5cb6b11e2b62804435e2e560df49e9166d7ea039bbf63e4f942281ee4dcc2` | 34 |
| 檔首 B3 區塊 | `77bed9e357c0ac80b9761549a7e45f27af4d70189373f2e438233d4a7e225077` | 6 |
| §11 E1 Lite 小節 | `970db9fd65386f86146da547599e9fbeccaba455550e9dc7aaa36820ab03c7d3` | 106 |
| §11 E2 小節 | `090a79d3aaf6bf1b122de457edb8d09e14b3d988676e197675f52672cdb16369` | 72 |
| §11 W-LIVE-2 小節的既有行（去掉第 1762 行之後） | `75dbccfec296ea66bf459556aa1bf9225a5a627c893593f7de8712a0217ae711` | 12 |
| §1、§2 | `b1686f8a080dfd6772e39ab09c1bac1533e0bf8b75724ddcceeaa1bb5fb52d3d` | 84 |
| §9.3、§9.4 | `8809d384ed842a91be29584cbccf623c47dc917f4c2734bb96fdd05def5709f1` | 87 |

全部的指令字串見第 5.1 節：fenced blocks 與行內指令都逐字相同。

### 9.2 範圍（AC(11)，E-5）

- Commit 前，`git diff --name-only 2c2bc31` 是 `DESIGN.md`、`README.md`。`git status --porcelain` 另外只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`，它沒有 stage。
- Commit 後的 `git diff --name-only 2c2bc31 <subject>` 應該只有三個檔（`DESIGN.md`、`README.md`、本 worklog）。結果記在回報中。
- `DESIGN.md` 有 89 個 hunk，`README.md` 有 16 個 hunk，每一個都對應到第 6 節中 §5.2 的某一列。`git diff --stat 2c2bc31` 的結果：DESIGN.md 265 行、README.md 50 行（184 insertions、131 deletions）。

### 9.3 測試（AC(12)，E-1）

- 在 subject 的 working tree（程式等於 B4）上執行完整的 `.venv/Scripts/python.exe -m pytest -q`。摘要行是 **`17382 passed in 1333.65s (0:22:13)`**，exit 0。輸出中沒有 warning、skip、xfail、fail 或 error 的字樣。花的時間比 W-AB12-B4 長，因為同一台機器上同時在做其他核對。
- `git grep -n -E "DESIGN\.md|README\.md" -- tests src app`：測試中讀 `DESIGN.md` 的，只有 `tests/test_e2_analysis_plan_v2.py` 第 74 行與 `tests/test_e2_analysis_plan_v3.py` 第 94 行，兩者都用 `git show <凍結的 SPEC commit>:DESIGN.md` 讀取固定的 commit，不讀 working tree。其餘命中是合成的 `README.md`（`tests/test_e2_runner.py`、`tests/test_pln_live.py`、`tests/test_e1_freeze.py` 在暫存資料夾中建立的檔），或是註解與字串。文件的修改不影響測試。

### 9.4 Commit

`git commit --only -F <UTF-8 的訊息檔> -- DESIGN.md README.md docs/governance/records/worklog/issue-97.md`。Commit 前確認暫存的內容沒有 `.env`、GPX 或 `data/` 下的檔。沒有 push、沒有開 PR、沒有修改 Issue。

## 10. AC 的逐項判定（E-2）

| AC | 證據 | 判定 |
| --- | --- | --- |
| (1) 範圍的每一項都已處理，變更表逐項列出 | 第 6 節：§6.1 範圍的 (1)～(10) 都有對應的列；(10) 是第 8.1 節 | 符合 |
| (2) 單一基線 | B4 的標記 DESIGN 75 次、README 1 次；E-10 的每一筆命中都已分類（第 8.1 節）；README 的目前狀態與 DESIGN 的檔首、§9.7、§11 一致（同一組事實與數字） | 符合 |
| (3) 對照 | 第 7 節：216 組全部可追溯，表頭寫 B4 與本 worklog | 符合（第 231 行的 `mtc_app/backend.py` 是既有的寫法，見 C-3） |
| (4) §7 的 DD-KB-7 v1.1 | 第 1007 行：依據 record 三份；沒有寫效果 | 符合 |
| (5) How to Run | 第 5 節：HR-11 不重跑的條件成立（指令逐字相同、程式等於 B4）；`17382 passed`；HR-12 的條件 exit 0；W-LIVE-2 只作為 B3 上的紀錄出現 | 符合 |
| (6) Results | 第 6.7 節：W-LIVE-3、W-LIVE-4 小節含 RS-DOC31-1、2 的必要元素；V-2 逐字；情境的設計目的與「逐字相同」都已寫出；S-F1 沒有出處與 G-1 都已寫出；支出依 RS-DOC31-3 | 符合 |
| (7) 限制 | 第 8.4 節：V-1、V-3、V-4、V-5 逐字；README 中規定的子字串 | 符合 |
| (8) OC-1 句 | RS-DOC31-7 出現在第 7、1428、1444 行；全文沒有任何 AB 或 OC-1 的 PASS／FAIL（第 8.2 節） | 符合 |
| (9) 保留區塊 | 第 9.1 節：ALL BLOCKS IDENTICAL；指令字串逐字相同 | 符合 |
| (10) 寫法與隱私 | 第 8.2、8.3 節：每一筆命中都已分類，沒有違反 | 符合 |
| (11) 程式凍結與範圍 | 第 5.2 節：E-9 exit 0；`experiments` 為空；只改了三個檔 | 符合（subject 上的重做結果見回報） |
| (12) pytest 與私有檔 | 第 9.3 節：`17382 passed`，exit 0；私有檔計數 0 | 符合 |

## 11. Concerns 與交接

- **C-1（記錄）**：派工內容所附的 derivation SHA-256，與 `derivation-ti-j-doc.md` 檔案的 SHA-256（`4ac18449…`）不同。推測派工者雜湊的是 Issue 內文。本 Executor 以 commit `cc06d0b` 中的檔為準。請 Orchestrator 確認這個值指的是什麼。
- **C-2（解讀，交 SIA）**：RS-DOC31-1(5) 要求新的一行放在 W-LIVE-2 小節「第一個段落之前」。本 Executor 把它放在小節的粗體標題段（「**W-LIVE-2：以產品實際規劃…**」）之後、第一個條列之前，兩者之間沒有空行。原因是：粗體標題段在既有的 hash 邊界上同時是 E2 小節的結束點；而且第一個「內容」段落是條列。如果 SIA 認為應該放在標題段之前，只需要移動這一行，保留區塊的 hash 不受影響（第 9.1 節的比對會先去掉這一行）。這屬於可能有兩種讀法的地方，但兩種讀法都不改變任何語義，所以沒有停止。
- **C-3（記錄，不屬本 Ticket 的修改原因）**：§3 表中正式入口的設定列（第 231 行）寫的是 `mtc_app/backend.py`。依表頭的路徑規則，它應寫作 `app/mtc_app/backend.py`。這是 BASE 中就有的文字（DOC-13），與 B4、W-LIVE-3／4 無關。依 DD-DOC31-4，不做不屬上述原因的修改。
- **C-4（記錄）**：README 第 167 行（錨點檔）與第 245 行（私有資料夾）保留 W-LIVE-2 的原句，並標為 B3 上的紀錄。原因是 W-LIVE-3／4 在 git 中的紀錄沒有寫這兩項（§5.2 的「仍然正確」）。
- **C-5（記錄）**：§10 第 1497 行原本寫「以 `--server.port` 指定」，改為「各以預設的連接埠依序啟動」。依據是 W-AB12-B4 的伺服器類指令都在預設的連接埠依序執行（ab12-b4 §4 第 5～7 個指令）。新文字沒有寫埠號。
- 剩餘的工作：independent audit（R1 兼 SPEC-DOC v3.1 的 SIA），由 Orchestrator 依 Bindings 第 3.7 節派工。Orchestrator 在 subject 的全新 worktree 上執行完整的 pytest 與私有檔計數，作為派工者證據。

## 12. NOT RUN／BLOCKED／NOT VERIFIED

- How to Run 的指令沒有重跑（依 HR-11 v3.1，引用 W-AB12-B4）。
- 沒有啟動 Streamlit，也沒有執行 `experiments/` 下的任何腳本。
- W-LIVE-3、W-LIVE-4 的 repo 外 evidence 沒有讀（L0）；文件只寫 git 中的紀錄所記載的內容。
- 實際帳單：NOT VERIFIED（照紀錄）。

## 13. 回報摘要

DOC-14 cycle 1：DONE_WITH_CONCERNS。兩份文件以 B4 `058b19e` 的單一現況標記同步，B3 的事實都標明為 B3 上的紀錄。W-LIVE-3、W-LIVE-4、W-AB12-B4、SPEC-KB v1.1 與 V-1～V-5 都放在 §5.2 指定的位置。程式凍結（E-9 exit 0），保留區塊位元相同，指令字串逐字相同。私有檔計數 0。pytest 是 `17382 passed`。Independent audit 是必要的，尚未進行。

## 14. P8：R1 結果與後續（closure update，orch-default §7）

本節是 subject `f64c741` 之後補寫的結案紀錄。只修改本 worklog，沒有修改 `DESIGN.md`、`README.md` 或其他檔，也沒有重跑 pytest。下列事實都已在 HEAD `327b57f`（branch `oc1-run7-e2`）上核對過，核對方式是讀取或計算 SHA-256；每一列都附上對應的 record 與位置。

| 項目 | 結果 | 依據（已核對） |
| --- | --- | --- |
| R1（agy），同時是 SPEC-DOC v3.1 的 SIA | **Verdict: PASS**。blocking 0、non-blocking 0。本 worklog 的 C-1～C-4 都判定為**非 finding**；C-5 與 commit 操作（先 `git add` 新的 worklog，再 `git commit --only`）也是非 finding | `docs/governance/records/audit/issue-97-c1-r1.md`：SHA-256 `ae82b884b3b22b6a05fee19cf35fcc1fc0b04087f5e9c5b4044b1a7c20d213ec`（重算相同）；§4（C-1～C-5 與 commit 操作）、§6（Findings）、最後一行 `Verdict: PASS`；run record 事件 467 |
| 派工者的完整套件 `fs97` | 在 `f64c741` 的全新 worktree、全新的 Python 3.11.2 venv 上執行：`17382 passed in 1359.06s`，exit 0。worktree 已移除 | run record 事件 466 |
| Phase acceptance | **ACCEPT with conditions**。它的條件 C-1（R1 的存取核對）由 Orchestrator 在事件 468 補記，存取掃描命中 0，條件已滿足。保留區塊數的差異（agy 記 13，本 worklog 第 9.1 節記 12）判定為區塊分界的計數口徑不同：§5.2 要求的十個區塊兩邊都比對過，而且都位元相同，所以不影響接受 | `docs/governance/records/decisions/decision-20261205-spec-doc-v3.1-phase-acceptance.md`：SHA-256 `e336c397783004d1dc08d8517b7f839f50ff2493d338264d63a9fcc0311c9bb5`；第 1 節第 7 項、第 3 節；run record 事件 468 |

**後續：**

- 不需要 correction。DOC-14 已依 orch-default §7 結案（事件 467）。
- GitHub Issue #97 的關閉屬於 RB-1，保留給 acceptor。本 Executor 沒有操作 Issue。
- AB 與 OC-1 的再判定屬於 W-OC1-JUDGE。本 worklog 與 DOC-14 都不判定任何 AB 或 OC-1。
- Phase acceptance 新增了 TI-97-CLOSE-BLOCK：在 run record §8.1 補上 #97 的 P1～P9 結案區塊。它由 Orchestrator 負責，不屬於本 Executor。

**本次補寫的操作：** 只修改本 worklog，以 `git commit --only -F <UTF-8 訊息檔> -- docs/governance/records/worklog/issue-97.md` 提交。沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有列出 repo root；沒有讀 repo 外的路徑；沒有呼叫 LLM，也沒有發出網路請求；沒有 push。
