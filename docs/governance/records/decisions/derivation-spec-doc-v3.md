# Derivation：SPEC-DOC v3（W-DOC-FINAL 的最後部分）

| 欄位 | 內容 |
| --- | --- |
| 日期 | 2026-12-04 |
| 作者 | Design Authority（`gov-design-authority`，fresh context；OC-1 Run 7 事件 408 派工） |
| 所屬 Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`） |
| 上游 derivation | `derivation-oc1-remaining.md` 第 3 節 F4、第 6 節時程、第 7 節承接的 tracked items |
| 前版 | SPEC-DOC v1（`derivation-spec-doc.md` 第 1～14 節）、SPEC-DOC v2（同檔第 15、16 節）；v1、v2 的規則除本檔明文修改者外繼續有效 |
| 派工時的 HEAD | `3e33f61`（依派工者提供的 git status 快照；本 DA 的 Bash 無法執行，沒有以 git 指令核對，見第 13 節） |
| 狀態 | Derived contract（DA 依已接受的 OC-1 derive）；Tickets 由 Orchestrator 依 D-3 建立 Issue |

## 1. 依據的 Outcome Contract 條款

- OC-1 §2.1(6)：`README.md`（專題介紹、Installation、How to Run、Demo）與 `DESIGN.md` 各章，含 Results、Limitations，以及 Conclusion 的 Contributions、Future Work（D-4）。
- OC-1 §2.2：不修改 `docs/requirement/`、`docs/proposal/`、G1 裁決紀錄、G3 Frozen Baseline；UI 差異只寫在 `docs/ui/UI_CR01_DELTA.md`。
- AB-12：兩份文件依實際狀態更新；Installation、How to Run 實際跑過；Architecture、Flowchart、行號 Pseudocode 與實作一致；Results 只寫真實執行所得，未執行者標 NOT RUN。證據是實際執行的紀錄，以及文件與程式的對照。
- AB-13：pytest 全數通過；release gate 的機密與私有資料檢查通過；每份 Spec 的 SIA 已 closure、DA phase acceptance 已完成。本 Spec 的 SIA 是 OC-1 的最後一份，依治理 §4.7 作全部 derived Specs 的分配涵蓋核對（`derivation-oc1-remaining.md` F4）。
- OC-1 §3.2：AB-1、5、9、12 需要實際執行；未執行者 NOT RUN 或 BLOCKED，不得記為 PASS。OC-1 §5：知識庫深度是否足夠尚未確認（acceptor 向老師確認，D-53）。
- 課程上位契約 `docs/requirement/requirements_proposal.txt`：①～⑧、System Architecture（①②③ 編號並在文中說明）、Flowchart（Input→Processing→AI/Analytics→Decision→Output，必要時含 Decision、Loop、Exception、Human Interaction）、行號 Pseudocode、Final Handover 表（README 的 intro、Installation、How to Run、Demo；DESIGN 的 Architecture～Results、Limitations；Experiments 的 Dataset、Evaluation Metrics、Results、Comparison；Conclusion 的 Contributions、Limitations、Future Work）、「下一位開發者」的標準。
- acceptor 的決定：D-19（§9）、D-36、D-38、D-39、D-42、D-44、D-49、D-52、D-53、D-54、D-56、D-57（`decision-20261127-acceptor-authorizations.md`）。

## 2. Spec 的內容

SPEC-DOC v3 = 本檔第 5～8 節＋v1 第 5 節（DD-DOC-1～5 中未被本檔修改的部分、ST-1～ST-8、HR-1～HR-10、WD-1～WD-6、AF-1～AF-4）＋v2 第 15.2 節、CL-DOC-10 (3)。範圍：

1. 程式中過時的模組說明（TI-DOC-CODE-1 的殘項、TI-ING-STORE-DOCSTRING），只改 docstring，行為不變（DOC-10）。
2. `DESIGN.md` 中屬已 phase-accept 的 SPEC-KB、SPEC-ING 的內容、限制與 Conclusion（DOC-11，B3 之前）。
3. `README.md` 全文與 `docs/ui/UI_CR01_DELTA.md` 表尾新增的實作紀錄（DOC-12，以 B3 為基線）。
4. `DESIGN.md` 其餘的現況同步、實作對照、How to Run、Results、其餘限制與 Change Log（DOC-13，以 B3 為基線）。

**不屬於本 Spec**（SIA 不得記為已涵蓋）：`docs/spec/` 的任何修改（TI-DOC-SPEC-1，照舊揭露）；`docs/requirement/`、`docs/proposal/`、`docs/grill/`、`prototype/`、G3 Frozen 的 `docs/ui/` 文件；root `CLAUDE.md`、`AGENTS.md`（Q-ACC-DOC-1）；任何功能、行為或測試的修改；E1 Lite、E2 的重新執行；W-LIVE-2 的執行；新增圖片、截圖或 tooling；Final PPT、Final Video、push、發布（RB-1、RB-2）；AB-1～AB-13 的判定（W-OC1-JUDGE）。

## 3. Lane determination

**Formal。** 治理 §3.6-C：四個 execution units，彼此有依賴（DOC-13 依賴 DOC-11 與 B3）；SPEC-DOC 產物的變更須經 derive 與 audit（`decision-20261127-spec-doc-phase-acceptance.md` 第 6 節「SPEC-DOC 產物的變更控管」）。SIA 不適用 single-Ticket fast path（四張 Ticket）。

**張數與估計不同的理由。** 上游估計 2 張。本 DA 定為 4 張：

- Bindings 第 6 節的並行度 2 只允許「不修改同一批檔案」的 work items 同時執行。若把文件分成兩張，兩張都會修改 `DESIGN.md`，12/13 只能串行，12/14 的 SIA 會沒有餘裕。
- 改成依檔案切分：DOC-12 只改 `README.md` 與 DELTA，DOC-13 只改 `DESIGN.md`，兩張在 12/13 可以並行。
- 與 B3 無關的內容提前到 12/6～12/11：DOC-10 改程式說明，DOC-11 寫已 phase-accept 的 SPEC-KB、SPEC-ING 內容與 Conclusion。這樣可以降低 12/13 的工作量。
- 提前的部分不得寫任何現況陳述（第 5.2 節 DD-DOC3-3），以避免 v2 的 SIA-SDOC2-01（不同時間寫的現況互相矛盾）。

## 4. Boundary determination

**在 OC-1 boundary 內。** 依據：

1. 文件的範圍是 OC-1 §2.1(6)、AB-12、AB-13 明列的交付物；`derivation-oc1-remaining.md` F4 已把 SPEC-DOC v3 列為 OC-1 剩餘工作的一部分。
2. **程式的 docstring（DOC-10）**：TI-DOC-CODE-1 的 route 是「DA（derivation）；提前的單點修正需要 acceptor 的直接指示」（`decision-20261127-spec-doc-phase-acceptance.md` 第 6 節）。F4 把殘項明確交給 SPEC-DOC v3 的 derivation（「若獲准修改的 Ticket 沒有順便處理」），本檔就是那個 derivation，所以這是 derivation route，不是「提前的單點修正」。TI-ING-STORE-DOCSTRING 的 route 是「DA（SPEC-DOC v3，或 `history/` 下一次修改時）」（`decision-20261203-spec-ing-phase-acceptance.md` §4）。R-32-DOC-3 要求 `rule5.py` 的 L8、L9「下一次有 Ticket 修改 `rule5.py` 時一併補上」，DOC-10 就是那張 Ticket。DOC-10 只改 docstring、AST 相同，不改變行為。這些檔都不在 FM-6 或 D-39 的 E1、E2 凍結檔清單內；其中四個在 E2 的 EF-6 指紋中，HEAD 與凍結 commit 的差異照 TI-*-E2-VERIFY 的方式揭露（E2 的重現以凍結 commit 為準，D-39）。
3. **`docs/ui/UI_CR01_DELTA.md` 表尾新增（DOC-12）**：OC-1 §2.2 指定 UI 差異只寫在這個檔。它不是 G3 Frozen，狀態是「提案，等專題負責人確認」。新增的內容只記錄已實作的決定（D-42 等）與實作差異，不改寫既有段落、不改狀態列，也不代 acceptor 確認提案。位置與形式依 Q-DOC3-1（第 10 節，D-19 適用）。
4. 不新增 Must、不恢復 Scope Reduction、不改變任何 AB 的語義，也不需要新的網路、支出或私有資料授權（第 11 節）。

## 5. DA 決定（SPEC-DOC v3 的一部分）

### 5.1 基線與時間

| ID | 決定 |
| --- | --- |
| DD-DOC3-1 | **B3（程式與紀錄的基線）**：下列四項都成立後，主線上的 HEAD 就是 B3。(a) SPEC-CONF 的 phase acceptance record 已 commit，或 D-44 的終止紀錄已 commit（CONF-7 依 `decision-20261204-issue88-qda.md` 與 D-44 放掉並揭露）。(b) W-LIVE-2 Phase B 的 worklog 與它的 audit record 已 commit，或 Phase B 的終止紀錄（停止條件成立或沒有執行）已 commit。(c) DOC-10、DOC-11 已結案，或依第 9 節放掉。(d) R-1（W-PLN-ACQ／SPEC-ACQ）的處置已記錄：放掉並揭露（D-44），或已有 phase acceptance。Orchestrator 把 B3 的 SHA 寫進 DOC-12、DOC-13 的派工內容與 run record。**最遲 12/13 開始**：開始時 (a)～(d) 仍有不成立的，以當時的 HEAD 為 B3，不成立的項目照當時的紀錄如實寫（例如「W-LIVE-2 Phase B 沒有紀錄：NOT RUN」），不預先寫結果 |
| DD-DOC3-2 | **單一的現況標記**：DOC-12、DOC-13 寫的每一句現況陳述都以 B3 為準，日期與基線寫成同一個標記「現況（<B3 的 commit 日期>，程式基線 `<B3 短 SHA>`）」。依據的優先順序沿用 DD-DOC-2：B3 的追蹤中檔案；phase acceptance 與 run record；Lightweight 的 worklog 與 audit；FA ruling。彼此不一致時寫 NOT VERIFIED，並停止該項、route 至 DA |
| DD-DOC3-3 | **B3 之前的 Ticket（DOC-10、DOC-11）不寫現況陳述**。DOC-11 只描述已 phase-accept 的 SPEC-KB、SPEC-ING 在其 phase acceptance commit 上的內容與已知限制，並寫出 record 路徑；不得出現「現況」「目前」「已接上正式入口」「尚未」等狀態用語，也不得寫 W-LIVE-2、SPEC-CONF、CONF-7、R-1～R-3 或任何 AB 的狀態。需要現況的句子改寫成指向 §9.7 或 §11 的引用，由 DOC-13 承載 |
| DD-DOC3-4 | **DOC-13 的一致性檢查涵蓋全文**：DOC-13 依 CL-DOC-10 (3) 與其 AC(2) 的方式掃描 `DESIGN.md` 全文（含 DOC-11 寫的段落）。DOC-11 的文字若與 B3 的現況矛盾，DOC-13 可以修改那一處，在變更表寫明矛盾與依據，不需要另外 route。其他不屬 DOC-13 區段的修改照舊 route 至 DA |

### 5.2 區段分配（取代 DD-DOC-1 的分配；每一處只屬於一張 Ticket）

| Ticket | 可以修改的位置 |
| --- | --- |
| DOC-10 | `src/moto_copilot/__init__.py` 的模組說明；`src/moto_copilot/routes/__init__.py` 的模組說明；`src/moto_copilot/validator/rule5.py` 的模組說明；`src/moto_copilot/history/store.py` 的模組說明；`src/moto_copilot/routes/coverage.py` 第 53～55 行附近的 docstring（可選，第 6.1 節）；該 Ticket 的 worklog |
| DOC-11 | `DESIGN.md`：§5 表尾或節尾**新增**的小節「歷史 GPX 保存區（SPEC-ING）」；§7 全節（保留既有的設計句，以新增句子與引用 record 的方式寫入；§7 原有的狀態陳述交 DOC-13，見下）；§12 表尾**新增**的列（第 6.2 節所列）；§12 表之後**新增**的小節「Conclusion：Contributions 與 Future Work」（既有的 Future Work 一行移入該小節或保留在原位，二擇一，內容不刪）；§13 Change Log 表尾一列；該 Ticket 的 worklog |
| DOC-12 | `README.md` 全文；`docs/ui/UI_CR01_DELTA.md` **檔尾新增**的一節（Q-DOC3-1）；該 Ticket 的 worklog |
| DOC-13 | `DESIGN.md`：檔首的現況區塊（新的放最前面，2026-12-03 的區塊前加「以下是 2026-12-03 的狀態紀錄（歷史，不是現況）」）；§2 的括號狀態；§3、§3.1（Mermaid 區塊以外，含 R1-76-01 的第 194 行表頭）；§4.1～§4.3 的狀態陳述；§5 的狀態陳述（DOC-11 新增的小節除外）；§6 的狀態陳述；§7 中 DOC-11 之前既有的狀態句（若 DOC-11 已改寫為引用則不動）；§8（Algorithm 1 區塊以外）；§9.1（「範圍」欄除外）、§9.2、§9.5、§9.6、§9.7（以 B3 重寫標題與兩張表）；§10 全節；§11；§12 中 DOC-11 新增列以外的既有列與第 6.4 節所列的新增列；Conclusion 小節末尾**新增**一句引用 §11 的實際執行（只在 §11 有 W-LIVE-2 的結果時）；§13 Change Log 表尾一列；DD-DOC3-4 的例外；該 Ticket 的 worklog |

**保留的文字（沿用 DD-DOC-4，補充）**：§3 的 Mermaid 架構圖區塊、§3.1 的 Mermaid flowchart 區塊、§8 的 Algorithm 1 區塊（第 01～26 行）位元相同。Algorithm 1 沒有改，所以由它推得的 flowchart 也不改；實作的差異只寫在對照表與加句。另外保留：§1、§2 的需求文字、§4.2 的規則定義、§6.1～§6.3 的設計與驗收標準、§9.3、§9.4 的計畫內容、§13.1～§13.5、Change Log 既有的列（只在表尾新增）、acceptor 已確認的文字。`UI_CR01_DELTA.md` 既有的全部位元組不變（新增只在檔尾）。

### 5.3 How to Run（補充 HR-1～HR-10）

| ID | 決定 |
| --- | --- |
| HR-11 | **兩處各自實際執行**：DOC-12（`README.md`）與 DOC-13（`DESIGN.md` §10）都依 HR-10，在 B3 的全新 checkout 與全新 `.venv` 中，逐一執行自己文件列為「已驗證的步驟」的指令。兩份文件的指令字串必須相同（SIA 核對）。HR-1 的環境寫法照舊（Windows、Git Bash、Python 3.11.2；其他 NOT VERIFIED） |
| HR-12 | **正式入口 `--config`**：啟動形式依 DD-CONF-1 與 `derivation-w-live-2.md` §7.3 第 5 步，寫成 `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py -- --config <設定檔路徑>`（文件中只用 `<設定檔路徑>` 這類占位字；不寫 `../live2-data/` 或任何真實路徑，CL-CONF-12）。說明設定檔 `moto-app-config/1` 與它引用的資料檔的格式（依 DD-CONF-*，引用 B3 的程式與 SPEC-CONF record），以及「改設定要重新啟動」（Streamlit `cache_resource`）。**列為已實際執行的條件**：W-LIVE-2 Phase B (b) 在 commit C 上以這個形式執行過，而且 `git diff --quiet C..B3 -- app/ src/moto_copilot/product src/moto_copilot/planner src/moto_copilot/routing src/moto_copilot/routes src/moto_copilot/sources src/moto_copilot/kb src/moto_copilot/history`（`product/__main__.py` 的差異可以忽略）成立（TI-LIVE2-SUPERSEDED）。這時文件寫「已在 W-LIVE-2 實際執行（commit C；worklog 路徑）」。不成立或沒有紀錄時，放在「需要授權、本次沒有執行」。Ticket 自己**不**以真實資料啟動；可以只以不帶 `--config` 的啟動與 `/_stcore/health` 確認伺服器能啟動，並記錄頁面顯示的設定錯誤訊息（不讀任何資料檔） |
| HR-13 | **CLI `python -m moto_copilot.product plan`**：用法依 DD-CONF-16，exit code 依 DD-CONF-16、CL-CONF-14（0 PlanResult；2 參數、設定或 `RefuelUnsupported`／`BreakBlocked`／`--json` 無法寫入；3 追問；4 `PlannerUnavailable`／`PreparationFailed` 與程式錯誤）；追問時隱藏引用的行程描述（CL-CONF-13 的 `TX_CLI_QUOTE_HIDDEN`）。Ticket 實際執行的只有 `--help`，以及一個不需要金鑰、不讀任何資料檔的參數錯誤（例如缺少必填參數），並記錄 exit code。exit 0、3、4 寫成「依程式與測試」，寫出測試的檔名與函式名，不寫成已實際執行；W-LIVE-2 若以 CLI 執行過，依 HR-12 的條件引用 |
| HR-14 | **`python -m moto_copilot.history seed`**：Ticket 只執行 `--help`。用法、CL-ING-12（`role_status` 為 `provisional` 時拒絕；角色由使用者依 manifest 的雜湊確認）放在「需要授權、本次沒有執行」，因為真正執行會讀私有 GPX（RB-7） |
| HR-15 | **憑證**：`.env` 的兩行（D-56；`ANTHROPIC_API_KEY` 與氣象署授權碼的變數名稱，依 B3 的程式）只寫變數名稱與「由專題負責人親自填入、不進版控」，不寫值、不寫範例值；README 不得指示 Agent 或讀者把金鑰貼進命令列或設定檔 |

### 5.4 Results 與揭露

| ID | 決定 |
| --- | --- |
| RS-DOC3-1 | **W-LIVE-2 的結果**（TI-LIVE2-DOC）只取自 git 中的 W-LIVE-2 worklog、audit record 與 `experiments/cwa_probe/results/probe-<F>-live2.json`。可以寫的內容：模式（Snapshot Mode、路線是快照、預報與暮光終是當天取得的快照）、計畫狀態、規則 1～5 的三值結果、規則 4 UNKNOWN、引用的知識庫條目 `doc_id` 與出處、請求數、支出（估計，不是帳單）、Rider Profile 的來源（D-54：「一般的重型機車，不是騎士的車」）。**不得寫入**：ETA、各路段時刻、配速或類別門檻、涵蓋度摘要的數字、座標、行程代號、畫面擷取（D-57：證據留在 repo 外；`derivation-w-live-2.md` §10）。W-LIVE-2 不是 E1 Lite 或 E2 的結果。沒有紀錄的寫 NOT RUN；停止條件成立的寫 BLOCKED 並附原因 |
| RS-DOC3-2 | **E2 的重現**：E2 的重現以凍結 commit 為準（D-39）。KB-2、ING、CONF 與 DOC-10 改過 EF-6 指紋中的檔，所以 HEAD 的指紋與凍結清單不同（TI-KB-E2-VERIFY 的凍結 commit `73a6bfc`、TI-ING-E2-VERIFY、TI-CONF-E2-VERIFY）。§10 的 E2 那一列與 §12 寫明這一點，不寫成「在 HEAD 上可重現」 |
| RS-DOC3-3 | **放掉的項目**（D-44）：依當時的紀錄，R-1（PLANNER_ACQUIRE、產品中的即時取得、第一次規劃的加油）、R-3（CONF-7）若放掉，§9.7 與 §12 寫明，不寫成完成。CONF-7 放掉時用 `derivation-spec-conf.md` §6.7 的揭露文字（逐字）；CONF-7 結案時改寫 TI-CONF-LIVE-DOC 的內容（`live` 模式送出被引用地標與出發錨點的座標、不含名稱或代號，送往 FOSSGIS Valhalla；出發錨點應是公開地標；新快照存在設定的資料夾、不進 git、30 天內重用），同時寫明 TI-CONF-LIVE-RUN（沒有任何 work item 被授權以真實錨點送出 `live` 請求，NOT RUN）。CONF-6 已結案（事件 405），§6.6 的揭露文字**不使用** |
| RS-DOC3-4 | **知識庫的寫法**：維基百科的出處寫成「維基百科條目，2026-12-04 取得」，不稱為官方資料（D-52）；台21 的別名比 RD-05 的範圍寬（照 SPEC-KB phase acceptance §4 的寫法）；DD-KB-8：UNDERSTAND 與 REPLAN 不使用知識庫，Algorithm 1 第 01 行的 KB 輸入由詞彙表承載；TI-KB-DEPTH 的 G-1～G-4 逐項揭露（G-1 公路局的山區道路與管制資訊沒有取得，規則 4 沒有對應條目；G-2 騎乘安全中沒有休息的條目；G-3 油量與續航只有營業時間；G-4 車款規格依 D-41 不納入），並寫明知識庫深度是否足夠由專題負責人向老師確認（OC-1 §5、D-53）。不寫成知識庫已足夠或已驗證 |

### 5.5 Conclusion（W-DOC-FINAL 的 Contributions）

| ID | 決定 |
| --- | --- |
| CC-DOC3-1 | **位置**：§12 表之後新增小節「Conclusion：Contributions 與 Future Work」（§9.5 的對應「Conclusion → §12」維持；§9.5 那一列的「期末補上 Contributions」由 DOC-13 改為現況）。目錄只列一級章節，不修改 |
| CC-DOC3-2 | **內容**：依 §13.1 第 1818 行的方向（「確定性工具＋獨立驗證＋獨立 Oracle 評估」，並說明範圍變更）。每一項貢獻都要附 record 或結果檔的路徑。E1 Lite 的 H1 與 E2 的判讀只照結果檔與報告的原句（E2 的主要結果表照報告是「不支持 H2」，必須照寫）。不寫準確度的比較（不宣稱比 Google Maps 或一般導航準確）、不寫已驗證、不寫 W-LIVE-2 的結果（只由 DOC-13 加一句引用 §11）。Limitations 指向 §12 的表；Future Work 保留既有的 Won't 清單，可以加入本次揭露的缺口（KB 的 G-1～G-3、跨縣市規則 3、即時取得等），寫成「之後可以做」，不寫成已規劃的承諾 |

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

**Issue 內文的組成。** 內文由三部分組成：本節全文、該 Ticket 的第 6.x 節全文，以及一行引用：「Spec：SPEC-DOC v3，`docs/governance/records/decisions/derivation-spec-doc-v3.md`（commit <建立 Issue 時本檔所在的 commit>）第 5 節，以及它引用的 `derivation-spec-doc.md` 第 5 節、第 15.2 節；所屬 Outcome Contract：OC-1」。DOC-12、DOC-13 的派工內容另外寫明 B3 的 SHA（DD-DOC3-1）。

**禁令。**
- **私有資料**：不讀取、不列出、不搜尋 `data/`（含 `data/private/`）、任何 GPX 或保留行程。**不得以 `ls`、`test`、`find`、`cat` 或類似指令探測任何名為 `data` 或 `.env` 的路徑**。需要核對追蹤狀態時，只用 `git ls-files -- 'data/*' '.env'` 的計數。`cd`、`git worktree add` 或 `git clone` 失敗就立即停止。
- **repo 外的路徑**：不讀 repo 外的 `../live2-data/`、`../cwa-probe-raw/` 或任何 repo 外的資料夾。W-LIVE-2 的內容只讀 git 中的 worklog、audit 與結構摘要。
- **憑證與 LLM**：不讀 `.env` 或任何憑證，不設定、不印出 `ANTHROPIC_API_KEY` 或氣象署授權碼。**不呼叫任何 LLM API**，不建立 `SpendAuthorization`、`AnthropicTransport` 或任何 Anthropic client。
- **執行**：不執行 `experiments/` 下的任何腳本。
- **網路**：DOC-10、DOC-11 不發出任何對外的網路請求。DOC-12、DOC-13 只允許 HR-10 的 `pip` 連到 PyPI，以及 `localhost` 的啟動檢查。
- **搜尋**：一律指定明確的路徑（`DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/`、`prototype/`），不從 repo root 搜尋。

**可以修改的只有第 5.2 節分配給該 Ticket 的位置與該 Ticket 的 worklog。** 其他一律不改，包括：`tests/`、`experiments/`（含 FM-6 的 16 個檔、E1 的分析計畫、`experiments/freeze/`）、D-39 的 E2 凍結檔、`pyproject.toml`、`.streamlit/`、`.gitignore`、`docs/requirement/`、`docs/proposal/`、`docs/grill/`、`prototype/`、G3 Frozen 的 `docs/ui/` 文件、`docs/spec/`、`docs/cr/`、`docs/ticket/`、`docs/figures/`、`docs/review/`、`docs/handoff/`、`docs/governance/`（該 Ticket 的 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`。DOC-10 以外的 Ticket 也不改 `src/`、`app/`。不新增圖片、截圖、腳本或 tooling。必須修改其他位置時，停止並 route 至 Design Authority。

**用語**（違反任一條就是 audit 的 blocking finding；適用於修改後的全文，不只修改的部分）：
- `ETA_safe`（保守估計）不稱為 P90 或任何百分位數，也沒有涵蓋保證。
- 降雨機率 ≥70% 的規則（高降雨機率提醒）不稱為官方警特報。
- 不宣稱個人配速比 Google Maps 或一般導航準確。
- 折返判斷、對應鄉鎮的參數、熟悉度門檻等啟發式規則不描述為已驗證。
- 隱私說明不宣稱檔案只留在使用者的電腦上：Planner 的輸入會送往 Anthropic，氣象署請求會送往氣象署，`live` 模式的座標會送往路線服務。
- 技術檢查、Spike、合成資料與 W-LIVE-2 的結果不寫成 E1 Lite 或 E2 的結果。
- Snapshot Mode 的結果標示「資料快照」，預報與暮光終寫成「當天取得的快照」，不寫成即時資料。
- 設計寫定的功能不等於已完成，現況與預期分開寫。
- ST-1～ST-8 的狀態用語照舊；「PASS」不用在 AB、OC-1、E1 Lite、E2 或產品。

**隱私**（WD-6、CL-CONF-12、RS-DOC3-1）：
- 文件與 docstring 不含私有資料，也不含由它導出的位置、座標、行程代號、真實檔名、騎乘日期時間、ETA 或各路段時刻、配速或門檻、涵蓋度摘要的數字、使用者名稱、本機絕對路徑或金鑰。
- 路徑只用占位字。E2 與 W-LIVE-2 的路線只寫公開地標的名稱（D-23）。

**依賴 SPEC-CONF 的 SIA 或 W-LIVE-2 的內容**：依當時的紀錄如實寫入；沒有結果寫 NOT RUN／BLOCKED，不預先寫結果。

**共通的充分證據要求**（沿用 v1 §6.0 的 E-1～E-8，修改如下）：
- E-1：DOC-10 記錄受審 subject 上完整 `.venv/Scripts/python.exe -m pytest -q` 的摘要行，全數通過，不新增 xfail 或 skip。DOC-11～DOC-13 記錄 `git grep -n -E "DESIGN\.md|README\.md|UI_CR01_DELTA" -- tests src app` 的結果（確認沒有測試讀取這些文件）；有命中時改為執行完整 pytest。
- E-2：逐條列出每一項 AC 的證據與判定。
- E-3：變更表：位置、舊內容、新內容、依據（DD-DOC3-2 的來源）。
- E-4：用語掃描。以限定路徑的 `git grep -n -E` 掃描該 Ticket 修改的檔的全文。詞表是 v1 E-4 的詞再加 `即時`、`官方`、`維基百科`、`E1 Lite`、`E2`、`一般的重型機車`、`已接上`。每一筆命中都要分類。
- E-5：範圍。`git diff --name-only <BASE>..<subject>` 只含第 5.2 節分配的檔；每個 hunk 都落在分配的位置；保留區塊以 SHA-256 前後比對證明位元相同。
- E-6：私有資料與憑證。`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 是 0。以 `git diff -U0` 的新增行掃描以下樣式，結果記在 worklog：座標樣式（兩個帶四位以上小數的數字並列）、時刻樣式（`\b[0-2]?\d:[0-5]\d\b`，每一筆命中都要分類為「固定文字、使用方式或已有紀錄的公開時刻」或「已移除」）、`C:/Users`、`data/private`、`live2-data`、`sk-ant-`、`CWA-`。
- E-7：對標示的高風險類別作 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）。
- E-8：沒有 LLM 呼叫、沒有支出；網路只限上列的範圍。

規格沒有寫的事依治理 §2.4 route 至 Design Authority，不自行補上。

### 6.1 DOC-10 程式中過時的模組說明（行為不變）

| 欄位 | 內容 |
| --- | --- |
| 範圍 | (1) `src/moto_copilot/__init__.py` 第 3 行「Only the data-contract package exists so far…」改為不會過時的說明：列出套件的子模組，或指向 `DESIGN.md` §9.1，不寫「目前只有」之類的狀態。(2) `src/moto_copilot/routes/__init__.py` 第 1 行「Route catalog (Pre-Spec Technical Spike, M1-B).」改為描述現在的職責（切段、檢查點、涵蓋比例、鄉鎮對應；依 B3 之前 HEAD 的模組內容），F-SIA-RTE-02。(3) `src/moto_copilot/validator/rule5.py` 的模組說明在既有的「Limits (R5-6; …L1 to L7)」之後補上 L8、L9（`decision-20261121-issue32-qda.md` 第 573、574 行的語義，用英文，與既有的寫法一致），並更新那一行的引用範圍。(4) `src/moto_copilot/history/store.py` 第 26～28 行附近過寬的恢復句，依 CL-ING-4 改寫（`derivation-spec-ing.md` 的 CL-ING-4 全文；不得寫成程式會自動恢復；指向 CL-ING-5 的手動步驟）。(5) **可選**：`src/moto_copilot/routes/coverage.py` 第 53～55 行的「defines」一句（TI-RTE-26-1）。只能依 CL-RTE-4 第 3 項的讀法改寫，而且 `tests/test_routes_coverage.py` 第 757、1571 行對 `coverage.__doc__` 的斷言必須照舊通過；做不到就不改，在 worklog 記錄 |
| 檔 | 上列五個 `.py` 檔；`docs/governance/records/worklog/issue-<n>.md` |
| AC | (1) 範圍 (1)～(4) 都已修改；(5) 有修改或寫明不修改的理由。(2) **行為不變**：每個修改的檔，修改前後以 `ast.dump` 比對，去掉模組、類別、函式的 docstring 節點之後完全相同；比對的指令與結果記在 worklog。(3) 完整 pytest 在 subject 上全數通過；**不修改任何測試**。`test_r5_6_the_module_docstring_states_the_limits`（需要 "pattern matching" 與 "does not claim to find every error"）、`test_e7_wording` 與 coverage 的 docstring 斷言都照舊通過。若有斷言與修改衝突，停止並 route 至 DA，不改測試。(4) 新的說明符合第 6.0 節的用語：不寫已驗證、不宣稱找出所有錯誤、不寫自動恢復。(5) `git diff --name-only` 只含上列的檔。(6) TI-APP-PAGEDOC-1 已由 ING-3（#81）處理：`app/mtc_app/page.py` 不在範圍內，worklog 只引用 `docs/governance/records/worklog/issue-81.md` 第 57～58 行 |
| 依賴 | 沒有 Ticket 依賴。**時間條件**：必須在 W-LIVE-2 Phase B 開始之前結案（`derivation-w-live-2.md` §5.3：Phase B 期間不得有修改 `routes/`、`history/` 等入口路徑檔的工作）。同一時間有其他 work item 修改這五個檔中的任何一個時，DOC-10 等它結束。12/11 結束時仍未結案就放掉：尚未 commit 的不 commit；已 commit 但 audit 沒有通過的，由 Orchestrator 在 B3 之前 revert；殘項由 DOC-13 在 §12 揭露 |
| 高風險類別 | **H-3**（程式說明是對行為與限制的宣稱；L8、L9 是規則 5 的限制）。H-4 不涉及：AC(2) 證明判定的程式碼沒有改變。H-1、H-2 不涉及 |
| 時程 | 12/5～12/8 執行與 R1；最遲 12/11 結案 |

### 6.2 DOC-11 `DESIGN.md`：SPEC-KB、SPEC-ING 的內容、限制與 Conclusion（B3 之前）

| 欄位 | 內容 |
| --- | --- |
| 範圍 | **§7 Domain Knowledge**：KB-v1（10 個條目，SHA-256 `02fff4a8…` 照 SPEC-KB phase acceptance 的寫法）與 VOCAB-v1（8 個來源、19 個選項）的格式、讀取、關鍵字檢索與出處；EXPLAIN 使用檢索結果產生 `citations`；DD-KB-8；RS-DOC3-4 的維基百科寫法、台21 的別名、TI-KB-DEPTH 的 G-1～G-4；實際執行的部分只寫「見 §11」。依據是 `decision-20261204-spec-kb-phase-acceptance.md` 與 `derivation-spec-kb.md`，寫出 commit。**§5 新增小節「歷史 GPX 保存區（SPEC-ING）」**：保存區的結構、以內容去重複的範圍、行程清單接續編號、50 MB 的上限、保留行程與被排除行程的處理（只引用已在紀錄中的規則，不寫私有內容）。依據是 `derivation-spec-ing.md`、`decision-20261203-spec-ing-phase-acceptance.md`。**§12 表尾新增的列**：CL-ING-5 的已知限制 (1)～(3) 與手動恢復步驟 1～4（含 ING-3 的 C-7），並寫明程式不會自動恢復；留下的 `store.lock` 與時鐘倒退（ING-2 的 C-2、C-3）；沒有刪除資料的介面（TI-ING-DELETE；只揭露刪除的手動方式）；CL-B1-11 第 4 項的殘餘（內容相同、名稱不同的檔；`python -m moto_copilot.ingest` 的重建指令維持原狀，FM-6）——§12 已有同義的列就不重複；TI-KB-DEPTH 的 G-1～G-4（一列或分列）；維基百科出處的性質；台21 的別名。**Conclusion 小節**：CC-DOC3-1、CC-DOC3-2。**Change Log** 表尾一列 |
| 檔 | `DESIGN.md`；worklog |
| AC | (1) 上列每一項都已寫入，或寫明已有同義的文字（位置）。(2) **DD-DOC3-3**：新增與修改的文字中沒有現況陳述；以 `git diff -U0` 的新增行掃描「現況」「目前」「尚未」「已接上」「正式入口」「W-LIVE-2」「CONF-7」「PASS」，每一筆命中都要分類為「引用或指向」或「已移除」。(3) 每一句內容都能追到 SPEC-KB、SPEC-ING 的 record 或其 phase acceptance commit 上的檔（E-3）。(4) Contributions 每一項都附 record 或結果檔的路徑；E1 Lite、E2 的判讀與結果檔、報告的原句一致；用語符合第 6.0 節。(5) 保留區塊位元相同（Algorithm 1、§3 與 §3.1 的 Mermaid、§13.1～§13.5、Change Log 既有的列）。(6) `git diff` 的每個 hunk 都在第 5.2 節分配給 DOC-11 的位置 |
| 依賴 | 沒有 Ticket 依賴；SPEC-KB、SPEC-ING 已 phase accept。不得與其他修改 `DESIGN.md` 的 work item 同時進行。可以與 DOC-10 並行（不同的檔），但仍受並行度 2 的限制 |
| 高風險類別 | **H-3**（Contributions、結果的引用、知識庫深度的揭露）、**H-2**（保存區與隱私的說明；不得寫入私有內容） |
| 時程 | 12/6～12/11 執行與 R1；DOC-13 開始之前結案 |

### 6.3 DOC-12 `README.md` 全文與 DELTA 的實作紀錄（B3）

| 欄位 | 內容 |
| --- | --- |
| 範圍 | **`README.md` 全文以 B3 同步**：<br>- 「目前狀態」（3～6 行，依 DD-DOC-5 的形式，連到 §9.7）與結果摘要。W-LIVE-2 依 RS-DOC3-1，只摘要並指向 §11。<br>- 安裝與 How to Run：HR-11～HR-15。內容含：`--config` 的啟動形式、格式說明與「改設定要重新啟動」（TI-LIVE2-README、TI-CONF-DOC 的 README 部分、NV-12）；CLI 的用法與 exit code；`seed` 的用法與 CL-ING-12；「需要授權、本次沒有執行」的指令。<br>- Demo：WD-4；不新增截圖。<br>- 資料來源與授權：維基百科條目與取得日期（D-52）；OSM 出處（DD-CONF-13）；User-Agent（TI-CONF-UA-DOC，若 README 提到路線服務）；TI-WX-GIT、TI-LIC-PUBLIC 的重新產生方式照既有寫法；KB 的深度揭露（TI-KB-DEPTH，一句加指向 §7、§12）。<br>- 資料與隱私：保存區的位置規則與手動刪除、恢復（TI-ING-DOC；CL-ING-5 的步驟）。送往第三方的內容（Anthropic、氣象署，以及 CONF-7 結案時的 TI-CONF-LIVE-DOC；放掉時寫只用既有快照）。只有正式入口詞彙表中有錨點的地標才能規劃（TI-KB-ANCHOR，只寫規則，不寫座標）。<br><br>**`docs/ui/UI_CR01_DELTA.md`**：依 Q-DOC3-1 的答案，在檔尾新增一節「實作紀錄（SPEC-CONF，程式基線 `<B3>`）」。內容只寫在 B3 的程式中核對過、而且有 record 的項目：D-42 的天氣表（列的分組與合併規則）；DD-CONF-9（`live_routing` 為 False 時 Snapshot Mode 固定開啟；CONF-7 結案時依當時的程式）；FI-6 的路徑欄位；DD-CONF-18 的 TX-CONF-* 固定文字的出處（引用 record，不重抄大段文字）；OSM 出處的顯示（DD-CONF-13）。每一項寫明依據的 record，並寫明「這是實作紀錄，不是對本文件提案的確認」。核對不到或不一致的項目不寫，記在 worklog |
| 檔 | `README.md`；`docs/ui/UI_CR01_DELTA.md`；worklog |
| AC | (1) 範圍的每一項都已寫入，或寫明不適用的理由與依據。(2) HR-11：在 B3 的全新 checkout 與全新 `.venv` 中照 README 執行每一個「已驗證的步驟」；worklog 記錄指令、exit code、關鍵輸出與 `pip` 的套件版本；暫存的 checkout 已移除。HR-12～HR-14 的列各依條件放在正確的小節，條件的核對（含 TI-LIVE2-SUPERSEDED 的 `git diff --quiet`）記在 worklog。(3) README 的現況全部使用 DD-DOC3-2 的單一標記，與 B3 的紀錄一致；以 CL-DOC-10 AC(2) 的方式掃描舊標記（「現況（2026-12-0」、`d5f157b`、「不能規劃」、「尚未實作」、「NOT RUN」等），每一筆命中都要分類。(4) DELTA：既有的位元組不變（擷取原檔長度的前綴，以 SHA-256 比對）；狀態列沒有修改；新增的每一項都附 record 與 B3 的程式位置。(5) 第 6.0 節的用語與隱私掃描（E-4、E-6）。(6) `git diff --name-only` 只含上列的檔 |
| 依賴 | B3（DD-DOC3-1）；Q-DOC3-1 的答案（Issue 建立前已依 D-19 採用並記錄）。與 DOC-13 並行（不同的檔、互不相依） |
| 高風險類別 | **H-3**（狀態與結果的陳述、How to Run 的「已驗證」）、**H-2**（隱私與第三方的說明、路徑占位字）、**H-1**（憑證的設定方式、付費呼叫的說明） |
| 時程 | 12/13 執行；12/13～12/14 R1 |

### 6.4 DOC-13 `DESIGN.md` 的現況同步、對照、How to Run、Results 與其餘限制（B3）

| 欄位 | 內容 |
| --- | --- |
| 範圍 | 第 5.2 節分配給 DOC-13 的全部位置，以 B3 同步：<br>(1) **檔首**的新現況區塊。<br>(2) **對照**（AF-1）：§3、§3.1、§4.3、§8 的對照表涵蓋 ①～⑧、架構圖的每個元件、Algorithm 1 的第 01～26 行，對到 B3 的模組與函式，包含 `kb`、`history`、`product`、`app/main.py` 的設定入口。第 08 行的現況照 TI-CONF-DOC：路線之後由主程式確定性地綁定工具；PLANNER_ACQUIRE 依 R-1 的紀錄寫成未做（放掉）或已做。第 01、23 行照 DD-KB-8。R1-76-01：第 194 行的表頭基線改為 B3。<br>(3) **模組現況**：§9.1、§9.2、§9.5（含 Contributions 那一列）、§9.6；§9.7 以 B3 重寫兩張表（DD-DOC-5 的欄位）。<br>(4) **How to Run**：§10 依 HR-11～HR-15。E2 那一列依 RS-DOC3-2。<br>(5) **Results**：§11 依 RS-DOC3-1 新增 W-LIVE-2（TI-LIVE2-DOC）。<br>(6) **§12 既有列的更新**：R1-75-02（「Planner 的說明常被拒絕」那一列改寫為單一的現況）；路線請求頻率與 User-Agent 那一列（TI-RTE-THROTTLE、TI-LIC-UA、TI-CONF-UA-DOC：`b16c15b` 起送出 D-49 的字串並節流；E1、E2 當時的情形照實；`valhalla.py` 的 `USER_AGENT` 是 client 層的值；在 HEAD 重跑 E1、E2 會送出新的 UA、會被節流，並需要網路授權）；OSM 出處那一列（TI-OSM-ATTR，依 DD-CONF-13 的實作）；加油站那一列中「正式入口還沒有接上」；示範入口出發油量那一列中 W-APP-CONF 的句子；TI-CWA-LIMIT、TI-PLN-BR5-1、TI-57-3、TI-SRC-MULTICOUNTY（D-31）、TI-SRC-HORIZON、TI-E2-TIME-SECONDS、TI-S2-SIM-NOTE、TI-DOC-SPEC-1 依紀錄更新或維持。<br>(7) **§12 新增的列**：Snapshot Mode 只用既有快照時的限制；規則 4 在產品中是 UNKNOWN；預報快照的期間；改設定要重新啟動（`cache_resource`）；TI-CONF-FUEL-FMT（出發油量顯示為整數，規劃使用一位小數）；TI-KB-ANCHOR（只有 D-23 的六個地標有錨點；RD-01～RD-08、LM-07～LM-11 是 `routing_unavailable`）；RS-DOC3-3 的放掉或結案的寫法與 TI-CONF-LIVE-RUN；RS-DOC3-2 的 E2 重現；DOC-10 的結果（結案時寫指紋的差異；放掉時寫 TI-DOC-CODE-1、TI-ING-STORE-DOCSTRING 的殘項）。<br>(8) 若 §11 有 W-LIVE-2 的結果，在 Conclusion 末尾加一句指向它。<br>(9) DD-DOC3-4 的全文一致性檢查。<br>(10) Change Log 表尾一列 |
| 檔 | `DESIGN.md`；worklog |
| AC | (1) 範圍的每一項都已處理，worklog 逐項列出位置、舊內容、新內容、依據。(2) **單一基線**：全文的現況陳述都使用 DD-DOC3-2 的標記。以 CL-DOC-10 AC(2) 的方式掃描舊標記（「現況（2026-12-0」、「現況（2026-11-」、`d5f157b`、`b4ed9c6`（歷史區塊以外）、「不能規劃」、「尚未實作」、「NOT RUN」、「BLOCKED」、「正式入口在 v1」、「期末補上」等），每一筆命中都判定為「已更新」「仍然正確」或「歷史紀錄（已標明）」；不得留下與 §9.7、§11 矛盾的陳述（含 DOC-11 的段落）。(3) **對照的完整性**：①～⑧、架構圖的元件、Algorithm 1 的 01～26 行，每一項都有 B3 的檔案路徑與函式名稱，或標 ST-3／ST-4 與 work item；以 `git grep` 或讀檔確認每個引用的函式在 B3 存在，結果記在 worklog。發現語義不同而沒有紀錄定為分階段實作時，依 AF-2 停止該項並 route。(4) HR-11 的實際執行與 HR-12～HR-14 的條件核對（同 DOC-12 AC(2)）。§10 的指令與 DOC-12 的 README 字串相同；DOC-12 尚未結案時，以 Issue 的派工內容核對，差異交 SIA。(5) §11 只含 RS-DOC3-1 允許的內容；以 E-6 的時刻與座標樣式掃描新增行。(6) 保留區塊位元相同（Algorithm 1、§3 與 §3.1 的 Mermaid、§13.1～§13.5、Change Log 既有的列）。(7) 第 6.0 節的用語與隱私掃描。(8) `git diff` 的每個 hunk 都在第 5.2 節分配給 DOC-13 的位置或 DD-DOC3-4 的例外 |
| 依賴 | **DOC-11 結案**（同一個檔）；B3。與 DOC-12 並行 |
| 高風險類別 | **H-3**、**H-2**、**H-1**（同 DOC-12 的理由；另含 §11 的實際執行結果） |
| 時程 | 12/13 執行；12/13～12/14 R1 |

## 7. 分配到的 acceptance boundary 部分

| AB | 分配給 SPEC-DOC v3 的部分 |
| --- | --- |
| AB-12 | **主要部分（重新判定）**：兩份文件依 B3 與既有紀錄的實際狀態更新；Installation、How to Run 在 B3 的全新環境實際跑過（DOC-12、DOC-13，HR-11）；Architecture、Flowchart、行號 Pseudocode 與 B3 實作的對照（DOC-13）；Results 只寫真實執行所得，未執行者標 NOT RUN（DOC-13 的 §11，DOC-12 的摘要）。v2 phase acceptance 記 AB-12 在 `b145060` 上 PASS，並寫「之後若文件或程式改變，需要再判定」。本 Spec 的 phase acceptance 在 SIA 的 subject 上重新判定 AB-12 |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance；release gate 的 `git ls-files` 私有資料檢查。**另外**：本 Spec 的 SIA 依治理 §4.7 核對全部 derived Specs 與 Lightweight work items 的分配合起來涵蓋 AB-1～AB-13（第 8.1 節 SDOC3-AC9） |
| AB-1 | 「依 `README.md` 的指令」的部分（TI-LIVE2-README，DOC-12）。**不因本 Spec 記為 PASS**；實際執行屬 W-LIVE-2，判定屬 W-OC1-JUDGE |
| AB-9 | 文件部分：知識庫深度的揭露（TI-KB-DEPTH，D-53）；§7、§11 中知識庫與實際執行紀錄的陳述。**不因本 Spec 記為 PASS** |
| AB-5 | 文件部分：預報快照的期間、規則 3 可判定期間、跨縣市的限制（D-31）的陳述。**不因本 Spec 記為 PASS** |
| AB-4 | 文件部分：典型與保守估計的用語，保守估計不稱為 P90 或百分位數 |
| AB-10 | 文件部分：NFR1 的出處、NFR2 的隱私與送往第三方的內容（含 TI-CONF-LIVE-DOC）、NFR4 的 UNKNOWN、NFR5 的模擬與快照標示 |
| AB-11 | 文件部分：E2 的重現以凍結 commit 為準（RS-DOC3-2）；程式說明的修改不觸及 D-39 的凍結檔（DOC-10） |

## 8. Spec 層級的驗收與 implementation readiness

### 8.1 Spec 層級的 AC（SIA 的核對）

- SDOC3-AC1：四張 Ticket 都已結案，或依第 9 節放掉並揭露。各自的 audit 已 closure。
- SDOC3-AC2：`DESIGN.md`、`README.md` 的現況全部使用同一個 B3 標記，彼此一致，也與 §9.7、§11 及 B3 的紀錄一致。不得有不同時間的現況並存（v2 的 SIA-SDOC2-01 不得重現）。
- SDOC3-AC3：對照涵蓋 ①～⑧、架構圖、Algorithm 1 的 01～26 行。引用的函式在 subject 上存在。第 01、08、23 行的寫法符合 DD-KB-8、TI-CONF-DOC 與 R-1 的紀錄。
- SDOC3-AC4：How to Run：README 與 §10 的「已驗證的步驟」字串相同，都在 B3 的全新環境實際執行過，紀錄在 DOC-12、DOC-13 的 worklog。subject 與 B3 之間若有程式差異，SIA 判斷是否需要重跑。引用 W-LIVE-2 的列，HR-12 的條件成立。
- SDOC3-AC5：Results 只有真實執行所得，未執行的標 NOT RUN 或 BLOCKED。W-LIVE-2 沒有 RS-DOC3-1 禁止的內容，也沒有寫成 E1 Lite、E2 的結果。
- SDOC3-AC6：第 9 節的每一個 tracked item 在文件中都有位置，或有寫明的處置。D-44 放掉的項目沒有寫成完成。
- SDOC3-AC7：Conclusion 的 Contributions 存在，每一項都附依據；用語符合 CC-DOC3-2。
- SDOC3-AC8：用語、隱私與憑證：在 subject 上掃描 `DESIGN.md`、`README.md`、DELTA 新增的一節、DOC-10 的五個 docstring 全文，以 E-4、E-6 的詞表；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的計數是 0。
- SDOC3-AC9（治理 §4.7；AB-13）：**全部分配的涵蓋核對**。SIA 讀以下每一份 derivation 的「分配到的 acceptance boundary 部分」，以及各自的 phase acceptance 或 closure record，作一張 AB-1～AB-13 × work item 的表，標出每一格的 evidence 狀態（已 phase accept 或 closure、BLOCKED、放掉並揭露、只有文件）：
  - derived Specs：SPEC-B1、SPEC-UI0、SPEC-R1、SPEC-E1、SPEC-RTE、SPEC-CON、SPEC-VAL、SPEC-PLN、SPEC-APP、SPEC-SRC、SPEC-WX、SPEC-E2、SPEC-DOC v1、v2、v3、SPEC-KB、SPEC-ING、SPEC-CONF，以及 SPEC-ACQ（若已 derive）。
  - Lightweight work items：`derivation-e2-stage2-data.md`、`derivation-e2-run.md`、`derivation-w-live-2.md`，以及 AB-11 的凍結 evidence（E1 的 `FM-20261120-01`、E2 的 `E2FM-20261129-01`）。

  這張表要核對三件事：每一項 AB 的每一個部分都有分配的 owner；沒有 AB 的部分落在所有分配之外；BLOCKED 或放掉的部分都有揭露的位置。核對結果寫在 SIA record。**這不是 AB 的判定**（屬 W-OC1-JUDGE），只確認分配的涵蓋；發現缺口是 blocking finding。
- SDOC3-AC10：release gate：subject 上完整 pytest 全數通過（記錄摘要行），私有資料檢查通過。

### 8.2 已知不在本 Spec 涵蓋內、SIA 不得記為已涵蓋

TI-DOC-SPEC-1（SPEC-001 的同步，照舊揭露）；root `CLAUDE.md` 的 Commands（Q-ACC-DOC-1）；NV-DOC-EXT 與 #44 C-1（acceptor）；其他作業系統、Python 版本與瀏覽器（NV-PY，NOT VERIFIED）；Mermaid 在 GitHub 上的實際顯示（NOT VERIFIED，除非 Ticket 能以既有工具驗證）；W-LIVE-2 以外的真實資料、真實 API 在產品中的表現；知識庫深度是否足夠（acceptor 向老師確認）；Final PPT、Final Video、截圖；GitHub Issues 的狀態；push 與發布。

### 8.3 Implementation readiness

- DOC-10、DOC-11：現在就可以派工，所需的依據都已 commit。
- DOC-12、DOC-13：要等 B3 成立。最遲 12/13 依 DD-DOC3-1 開始。
- Q-DOC3-1：依 D-19 採用建議選項，在 DOC-12 的 Issue 建立前記錄。

## 9. Tracked items 的歸屬

| 項目 | 來源 | 歸屬 |
| --- | --- | --- |
| W-DOC-FINAL | `decision-20261127-spec-doc-phase-acceptance.md` §6；`derivation-oc1-remaining.md` §7 | DOC-11（Conclusion）、DOC-12、DOC-13 |
| R1-75-01 | `audit/issue-75-c1-r1.md` | **已關閉**：DOC-9 的 Change Log 列（`DESIGN.md` 第 1770 行）已補上 CL-DOC-9 與 D-36；Change Log 只在表尾新增，不再修改。SIA 確認 |
| R1-75-02 | `audit/issue-75-c1-r1.md` 第 140 行 | DOC-13（§12 那一列改寫為單一的現況） |
| R1-76-01 | `audit/issue-76-c1-r1.md`；v2 phase acceptance §5 | DOC-13（`DESIGN.md` 第 194 行的表頭基線） |
| TI-DOC-CODE-1 的殘項 | v1 phase acceptance §6 | DOC-10（`__init__.py`、`routes/__init__.py`、`rule5.py` 的 L8、L9、`coverage.py` 可選）。TI-APP-PAGEDOC-1 已由 #81 處理（`worklog/issue-81.md` 第 57～58 行），SIA 確認 |
| TI-ING-STORE-DOCSTRING | `decision-20261203-spec-ing-phase-acceptance.md` §4；`decision-20261203-issue80-qda.md` 第 4 項 | DOC-10 |
| R-32-DOC-3 的程式部分 | `decision-20261121-issue32-qda.md` 第 581 行 | DOC-10 |
| TI-KB-DEPTH（D-53） | SPEC-KB phase acceptance §4 | DOC-11（§7、§12）；DOC-12（README 一句） |
| TI-KB-E2-VERIFY | 同上 | DOC-13（RS-DOC3-2） |
| 維基百科的出處（D-52） | 同上 | DOC-11（§7）；DOC-12（README 的資料來源） |
| 台21 的別名 | 同上 | DOC-11 |
| DD-KB-8 | 同上；`derivation-spec-kb.md` | DOC-11（§7）；DOC-13（§8 第 01、23 行） |
| TI-ING-DOC | `decision-20261203-spec-ing-phase-acceptance.md` §4 | DOC-11（§5 小節、§12 的 CL-ING-5、50 MB、去重範圍）；DOC-12（README 的手動恢復、刪除、`seed`）；DOC-13（§9.1、§9.7、§10） |
| CL-ING-12（`seed`） | `decision-20261204-ing-seed-qda.md` 第 120 行 | DOC-12、DOC-13（HR-14） |
| TI-ING-DELETE | `derivation-spec-ing.md` §12 | DOC-11（§12）；DOC-12（README） |
| CL-B1-11 第 4 項的殘餘 | `derivation-spec-ing.md` 第 175 行 | DOC-11（§12；已有同義的列就不重複） |
| TI-ING-E2-VERIFY | SPEC-ING phase acceptance §4 | DOC-13（RS-DOC3-2） |
| TI-CONF-DOC | `derivation-spec-conf.md` §12 | DOC-13（§8、§9.1、§9.7、§10、§12）；DOC-12（README 的 How to Run；DELTA 依 Q-DOC3-1） |
| TI-CONF-FUEL-FMT | `derivation-spec-conf.md` §21 | DOC-13（§12） |
| TI-KB-ANCHOR | `derivation-spec-conf.md` §12；`derivation-w-live-2.md` §14 | DOC-13（§12）；DOC-12（README 的規則） |
| TI-CONF-UA-DOC | `derivation-spec-conf.md` §23 | DOC-13（§12 的 UA 那一列）；DOC-12（若 README 提到） |
| TI-CONF-LIVE-DOC／CONF-7 的放掉文字（§6.7） | `derivation-spec-conf.md` §6.7、§23 | DOC-12、DOC-13（RS-DOC3-3，依 B3 的紀錄二擇一） |
| CONF-6 的放掉文字（§6.6） | `derivation-spec-conf.md` §6.6 | **不使用**：CONF-6 已結案（run record 事件 405）。SIA 確認 |
| TI-CONF-LIVE-RUN | `derivation-spec-conf.md` §23 | DOC-13（NOT RUN 的揭露，只在 CONF-7 結案時） |
| TI-CONF-E2-VERIFY | `derivation-spec-conf.md` §12 | DOC-13（RS-DOC3-2） |
| CLI 用法與 exit code（DD-CONF-16、CL-CONF-13、CL-CONF-14） | `derivation-spec-conf.md` | DOC-12、DOC-13（HR-13） |
| `cache_resource` 要重新啟動 | `derivation-spec-conf.md` §9 | DOC-12、DOC-13（HR-12、§12） |
| CL-CONF-12（FI-6 只用合成或空白的路徑） | `derivation-spec-conf.md` §21 | 第 6.0 節的隱私規則（全部 Ticket） |
| TI-LIVE2-README（NV-12） | `derivation-w-live-2.md` §14 | DOC-12 |
| TI-LIVE2-DOC | 同上 | DOC-13（§11，RS-DOC3-1） |
| TI-LIVE2-SUPERSEDED | `derivation-w-live-2.md` §5.3 | HR-12 的條件（DOC-12、DOC-13）；DOC-10 必須在 Phase B 之前結案 |
| D-44 的 R-1、R-2、R-3 | `decision-20261127-acceptor-authorizations.md` D-44 | DOC-13（§9.7、§12）、DOC-12（README 的現況），依 B3 的紀錄（RS-DOC3-3）。R-2（CONF-6）已結案 |
| SPEC-ACQ 承接的 TI-CWA-LIMIT、TI-PLN-BR5-1、TI-57-3 | `derivation-oc1-remaining.md` §7 | DOC-13（§12 依 R-1 的紀錄更新或維持） |
| v2 phase acceptance §5 的 TI-SRC-MULTICOUNTY、TI-RTE-THROTTLE、TI-OSM-ATTR、TI-SRC-HORIZON、TI-WX-APP、TI-LIC-UA、TI-LIC-PUBLIC、TI-CWA-LIMIT、TI-E2-TIME-SECONDS、TI-S2-SIM-NOTE、TI-DOC-SPEC-1 | `decision-20261203-spec-doc-v2-phase-acceptance.md` §5 | DOC-13（§12、§9.7 依 B3 的紀錄更新或維持）；TI-WX-GIT、TI-LIC-PUBLIC 的 README 部分屬 DOC-12 |
| AB-12 的重新判定 | v2 phase acceptance | 本 Spec 的 phase acceptance |
| AB-13 的全部分配涵蓋核對 | `derivation-oc1-remaining.md` F4；治理 §4.7 | 本 Spec 的 SIA（SDOC3-AC9） |
| 課程的要求（①～⑧、Architecture、Flowchart、行號 Pseudocode、How to Run、Results、Limitations、Conclusion） | `requirements_proposal.txt`；OC-1 AB-12 | DOC-13（對照、§10、§11、§12）；DOC-11（Conclusion）；DOC-12（README） |
| Q-ACC-DOC-1、NV-DOC-EXT、#44 C-1 | v1 phase acceptance §6 | acceptor（不變；不擋本 Spec） |
| NV-PY | 各 phase acceptance | HR-1（照舊 NOT VERIFIED） |

**NOT FOUND：沒有。** 派工點名的每一項都找到來源並分配。補充：R1-75-01 已由 DOC-9 的列關閉；CONF-6 的揭露文字因 CONF-6 結案而不使用；TI-APP-PAGEDOC-1 已由 #81 處理。

## 10. 需要 acceptor 或其他 authority 的事項

**Q-DOC3-1（UI 實作紀錄的位置；D-19 適用）。** 天氣表的分組（D-42）、Snapshot Mode 的固定開啟（DD-CONF-9）等已實作的介面決定要記在哪裡？

- (A) 在 `docs/ui/UI_CR01_DELTA.md` 的檔尾新增一節「實作紀錄（SPEC-CONF，程式基線 `<B3>`）」。只新增，不改既有段落與狀態列，並寫明「這是實作紀錄，不是對本文件提案的確認」（**Recommended**）
- (B) 不修改 DELTA，只寫在 `DESIGN.md` §9.6 與 §12

建議的理由：OC-1 §2.2 與 root `CLAUDE.md` 都規定 UI 差異寫在 DELTA；DELTA §10 本身寫明列數「在 Streamlit 實作時決定」，D-42 就是這個決定。

**D-19 適用**：這是文件位置的選擇，不屬 RB-1、超出額度的支出、Bindings 的修改、憑證、刪除，也不是只有 acceptor 能提供的內容（`decision-20261127-acceptor-authorizations.md` §9 第 2、3 項）。Orchestrator 依 D-19 採 (A)，記錄後寫進 DOC-12 的 Issue。

**其他（不需要新的提問）：**

- Q-ACC-DOC-1（root `CLAUDE.md` 的 Commands）照舊屬 acceptor。D-19 不適用（root `CLAUDE.md` 的修改屬 Bindings 的一部分）。不擋本 Spec。
- 知識庫深度由 acceptor 向老師確認（D-53），不擋本 Spec。
- push、發布、合併屬 RB-1、RB-2。
- 不需要任何支出、網路（PyPI 除外）、憑證或私有資料的授權。

## 11. 是否改變 accepted 語義；escalation

- **不改變 accepted 語義。** 本 Spec 只把已接受的決定與已發生的執行寫進文件，並修改不影響行為的程式說明（治理 §5.3 第 2 類）。以下都是 DA 在已接受的契約內的實作細節：Ticket 由 2 張改為 4 張；B3 的定義；區段分配；Conclusion 的位置（§9.5 已寫定「Conclusion → §12」）。v1、v2 的規則中被本檔修改的只有 DD-DOC-1 的區段分配，以及 v1 §6.0 對 `src/` 與 `docs/ui/` 的全面禁止（只對 DOC-10 的五個檔與 DOC-12 的 DELTA 檔尾放寬）。
- **Boundary 能確立**（第 4 節），不需要 fail-closed 的 acceptor 決定。
- **Escalation：沒有。** E-DA/D1 不成立：設計問題都能以現有證據裁決。E-DA/D2 不成立：本 DA 對這些問題沒有被 FA ruling 或 Reviewer finding 推翻的先前決定。

## 12. 受影響的 work items、時程與 evidence

**時程（D-38、D-39；並行度 2）：**

| 日期 | 工作 |
| --- | --- |
| 12/5～12/8 | DOC-10（與 CONF-7 並行：檔案不重疊；12/11 為最後期限） |
| 12/6～12/11 | DOC-11（與 DOC-10 共用第二個並行名額；DESIGN.md 只有它在改） |
| 12/11～12/12 | CONF-7 截止（D-44）；SPEC-CONF SIA 與 phase acceptance；SPEC-ACQ 的處置；W-LIVE-2 Phase B（12/12；開始前 DOC-10 必須已結案） |
| 12/12 晚～12/13 | Orchestrator 確定 B3 並記錄 |
| 12/13 | DOC-12 與 DOC-13 並行執行；R1（agy；不可用時依 m8 改用 Claude 路徑） |
| 12/14 | R1 收尾；SPEC-DOC v3 SIA（agy），含 SDOC3-AC9 的全部分配涵蓋核對與 release gate |
| 12/15 | SPEC-DOC v3 phase acceptance（引用已 closure 的 SIA）與 AB-12 的重新判定；W-OC1-JUDGE |
| 12/16 | Final Handover（acceptor；RB-1、RB-2） |

**落後時的處理：**

- DOC-10 放掉時，依第 6.1 節處理，殘項由 DOC-13 揭露。
- DOC-11 在 12/11 沒有結案時，它的範圍併入 DOC-13。這時 DOC-13 要承擔第 6.2 節的全部內容，Orchestrator 在 run record 記錄。
- SIA 是 BLOCKING 時，以新的修正 Ticket（DOC-14，依 CL-DOC-10 的前例）在 12/14～12/15 處理，再做 SIA 的 R2。
- SIA 不能豁免（治理 §4.7）。12/15 結束時 SIA 仍沒有 closure，本 Spec 就沒有 phase acceptance，AB-12、AB-13 在 W-OC1-JUDGE 中不得記為 PASS，並如實揭露。

**受影響的 work items：**

| work item | 影響 |
| --- | --- |
| W-LIVE-2 | 開始 Phase B 之前，DOC-10 必須已結案。它的 worklog 是 DOC-12、DOC-13 的輸入 |
| SPEC-CONF（CONF-7、SIA、phase acceptance） | 是 B3 的條件。CONF-7 放掉或結案，決定 RS-DOC3-3 的寫法 |
| SPEC-ACQ | 是 B3 的條件之一（R-1 的處置） |
| W-OC1-JUDGE | 在本 Spec 的 SIA closure 與 phase acceptance 之後進行 |

**Evidence**：各 Ticket 的 worklog（第 6.0 節的 E-1～E-8）、Ticket 的 audit records（`issue-<n>-c<cycle>-<r1|r2|alt>.md`）、SIA record（`spec-SPEC-DOC-v3-c<cycle>-…`）、phase acceptance record。

## 13. 執行紀錄

- **Bash 無法執行**：每一次都回報「Claude Code did not run this command: the set-up that it runs before each command takes up nearly all that the shell on Windows accepts」。因此本 DA 只用 Read、Grep、Glob、Write，沒有執行任何 git、雜湊或其他指令。
- **核對的範圍**：現況是讀工作目錄的檔案所得，可能含尚未 commit 的 CONF-7 修改（派工時的 git status 顯示 `src/moto_copilot/product/backend.py`、`resolver.py` 與兩個測試檔被修改，另有一個未追蹤的測試檔）。DOC-10 的五個檔不在這些修改之中。
- **讀過的檔**：
  - `docs/governance/project-bindings.md`（m9）；治理本文 §1.2、§2.1、§2.4、§2.5、§3.1～§3.6、§4.7、§5.1～§5.3。
  - `docs/governance/records/outcome-contract.md`。
  - `docs/governance/records/decisions/` 中的：`derivation-oc1-remaining.md`；`derivation-spec-doc.md`（v1、v2 全文）；`decision-20261127-spec-doc-phase-acceptance.md`；`decision-20261203-spec-doc-v2-phase-acceptance.md`；`decision-20261127-acceptor-authorizations.md`；`decision-20261204-spec-kb-phase-acceptance.md`；`decision-20261203-spec-ing-phase-acceptance.md`；`decision-20261203-issue80-qda.md`（相關列）；`decision-20261204-ing-seed-qda.md`（相關列）；`derivation-spec-ing.md`；`derivation-spec-conf.md`；`derivation-w-live-2.md`；`decision-20261121-issue32-qda.md`（L8、L9、R-32-DOC-3）；`decision-20261121-spec-val-phase-acceptance.md`（相關列）；`decision-20261117-high-risk-categories.md`（類別名稱）；全部 derivation 的 AB 分配列（以 Grep 擷取）。
  - `docs/governance/records/audit/` 中的 `issue-75-c1-r1.md`、`issue-76-c1-r1.md`（相關列）；`docs/governance/records/worklog/issue-75.md`、`issue-76.md`、`issue-81.md`（相關列）；`docs/governance/records/run/run-20261127-oc1-run7.md`（事件 391～408）。
  - `DESIGN.md`（結構與相關段落）；`README.md`（標題）；`docs/ui/UI_CR01_DELTA.md`（狀態與相關段落）；`docs/requirement/requirements_proposal.txt`。
  - `src/moto_copilot/__init__.py`、`routes/__init__.py`、`routes/coverage.py`、`validator/rule5.py`、`history/store.py`、`product/__main__.py`、`history/__main__.py`（相關行）；`tests/test_routes_coverage.py`、rule5 的測試（相關斷言）。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有讀 repo 外的資料夾；沒有連網；沒有修改 `DESIGN.md`、`README.md`、任何程式或測試；沒有派工 subagent；沒有 commit。本檔是唯一寫入的檔。

Decision: SPEC-DOC v3 derived（Formal；在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation）。
- **Tickets**：四張。DOC-10 程式說明，行為不變，W-LIVE-2 Phase B 之前結案。DOC-11 `DESIGN.md` 的 SPEC-KB、SPEC-ING 內容、限制與 Conclusion，B3 之前，不寫現況。DOC-12 `README.md` 全文與 DELTA 檔尾的實作紀錄，B3。DOC-13 `DESIGN.md` 其餘的現況、對照、How to Run、Results 與限制，B3，依賴 DOC-11。DOC-12 與 DOC-13 在 12/13 並行。
- **基線**：全部現況以單一的 B3 標記。依賴 SPEC-CONF SIA 或 W-LIVE-2 的內容照當時的紀錄寫，沒有結果寫 NOT RUN／BLOCKED。
- **AB**：AB-12 由本 Spec 的 phase acceptance 重新判定。AB-13 的全部分配涵蓋核對由本 Spec 的 SIA 進行（SDOC3-AC9）。
- **acceptor**：Q-DOC3-1 依 D-19 採 (A)。NOT FOUND：無。
