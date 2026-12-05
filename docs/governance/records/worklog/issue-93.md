# Worklog — Issue #93（DOC-12）：`README.md` 全文與 DELTA 的實作紀錄（B3）

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-12（GitHub Issue #93），SPEC-DOC v3 的 Ticket（`docs/governance/records/decisions/derivation-spec-doc-v3.md` §6.3），cycle 1 |
| Lane | Formal（OC-1 Run 7；run record 事件 433 派工，與 DOC-13 並行） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**、**H-2**、**H-1**（Issue 的標示；第 0 節） |
| 狀態 | cycle 1：**DONE_WITH_CONCERNS**（第 11 節；沒有阻擋的事項，concerns 是記錄與交 SIA／DA 的核對） |
| B3 | `9fefbb7dd7a34f01bf40713680fb75603239911b`（commit 日期 2026-12-05，UTC+8）。現況標記一律寫「現況（2026-12-05，程式基線 `9fefbb7`）」（DD-DOC3-2） |
| 起點（BASE） | branch `oc1-run7-e2`，派工時 HEAD `6ebb9e9e0b7ccfd95bbafd641f104b407c79ce2f`。`git diff --name-only 9fefbb7 6ebb9e9` 只有 run record。`git status --short` 有 DOC-13 未 commit 的 `DESIGN.md` 與未追蹤的 `docs/review/ui-delta-review-20261120.zip`：本 Executor 沒有修改、沒有 stage、沒有 restore 或 checkout 它們（`DESIGN.md` 只以 `git show HEAD:DESIGN.md` 與唯讀的 Grep 讀過 §10 的指令字串） |
| 受審 subject | 本 worklog、`README.md` 與 `docs/ui/UI_CR01_DELTA.md` 的同一個 commit（`git commit --only`，只含這三個檔）；commit hash 在回報中，由派工者記入 run record |
| 日期 | 2026-12-05（本機時間 UTC+8） |

## 0. 高風險類別（`decision-20261117-high-risk-categories.md` §4、§5；結案前以最終 diff 重新判定，與開始時相同）

| 類別 | 判定 | 依據與 self-verification（E-7） |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **涉及**（文件中憑證的設定方式與付費呼叫的說明） | README 只寫變數名稱 `ANTHROPIC_API_KEY`、`CWA_API_KEY` 與「由專題負責人親自填入、不進版控」，沒有值或範例值；寫明不要把金鑰寫進命令列、設定檔或追蹤中的檔（HR-15）。付費呼叫（真實規劃、E2）都放在「需要授權、本次沒有執行」。本 Executor 沒有讀 `.env`、沒有設定或印出任何金鑰、沒有 LLM 呼叫。E-6 的 `sk-ant-`、`CWA-` 掃描 0 筆 |
| H-2 私有騎乘資料與位置 | **涉及**（隱私與第三方的說明、路徑占位字） | 設定檔路徑只用 `<設定檔路徑>`；W-LIVE-2 的保存區只寫「`.gitignore` 排除的私有資料夾（D-47）」，不寫路徑；沒有座標、行程代號、真實檔名、時刻、配速或涵蓋度的數字（E-6 掃描 0 筆）。隱私說明依 WD-2 寫「不進版控」「不送到第三方」「實際送出的是……」，並寫出 Anthropic、氣象署（只有結構探測）與 `live` 模式的路線服務（TI-CONF-LIVE-DOC）。本 Executor 沒有讀、列出或搜尋 `data/`，私有檔計數 0 |
| H-3 實驗與宣稱的誠信 | **涉及**（狀態與結果的陳述、How to Run 的「已驗證」） | 「已驗證的步驟」每一行都在 B3 的全新 checkout 與全新 `.venv` 中照文字執行（第 4 節）；`--config` 那一行依 HR-12 的條件寫成 W-LIVE-2 的實際執行（第 5 節）；exit 0、3、4 寫成「依程式與測試」。W-LIVE-2 只摘要 RS-DOC3-1 允許的內容，寫明不是 E1 Lite 或 E2 的結果、`citations` 為空、支出是估計或計入值。R-1 用 TX-R1-5 的固定文字與 D-61 的依據 |
| H-4 決策關卡的 fail-closed 語義 | **不涉及** | 沒有修改任何程式；文件只描述已接受的規則 |

## 1. Contract reference

| 層 | 檔案或位置 |
| --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` |
| Spec | `docs/governance/records/decisions/derivation-spec-doc-v3.md` §5（DD-DOC3-1～4、§5.2 區段分配、HR-11～HR-15、RS-DOC3-1～4）、§6.0、§6.3、§9、§10（Q-DOC3-1）；`derivation-spec-doc.md` §5（ST-1～8、HR-1～10、WD-1～6、DD-DOC-5）、§6.0 的 E-4 詞表、CL-DOC-2、CL-DOC-10、§15.2 |
| Ticket | GitHub Issue #93。派工者提供的內文 SHA-256 `5f28bcc7a802570fa92c7c78a554562f07a377b85c7d5f149570f28e4c84d770`，本 Executor 以 `gh issue view 93` 取得內文後重算，一致 |
| 內容的依據 | R-1：`decision-20261205-r1-disposition.md` §5（TX-R1-5；{依據}＝「依專題負責人 2026-12-05 的決定（D-61）提前放掉」）。SPEC-CONF：`derivation-spec-conf.md`（DD-CONF-1～3、8、9、12、13、16～18；CL-CONF-12～14、18；§12、§21、§23 的 TI-CONF-*、TI-KB-ANCHOR）、`decision-20261204-spec-conf-phase-acceptance.md`（§1.3、§1.5、§4 的 TI-CONF-CITE-DISPLAY、§6.1）。W-LIVE-2：`worklog/20261204-live2.md` 第 15 節、`audit/20261205-live2-c1-r1.md`、`audit/20261205-live2-c1-r2.md`、`decision-20261205-live2-phaseb-resume.md` §4（TI-LIVE2-DOC 的請求數寫法）、`derivation-w-live-2.md` §14（TI-LIVE2-README、NV-12）。SPEC-ING：`derivation-spec-ing.md`（CL-ING-4、CL-ING-5、CL-ING-10、TI-ING-DOC、TI-ING-DELETE）、`decision-20261204-ing-seed-qda.md`（CL-ING-12）。SPEC-KB：`decision-20261204-spec-kb-phase-acceptance.md` §4（TI-KB-DEPTH、維基百科、台21）。acceptor：`decision-20261127-acceptor-authorizations.md` 的 D-23、D-24、D-41、D-42、D-43、D-47、D-49、D-52～D-54、D-57、D-61 |
| Bindings | m9（`docs/governance/project-bindings.md`）；Implementation Profile `impl-default` v2 |

**派工的追加限制**（事件 433）：只改 `README.md`、`docs/ui/UI_CR01_DELTA.md`（檔尾新增）與本 worklog；不碰 `DESIGN.md` 與 `issue-94.md`；commit 用 `git commit --only -F`，不 push，不 stage zip 檔；網路只限 `pip` 連 PyPI 與 `localhost`；不執行 `experiments/` 的腳本；不呼叫 LLM。

## 2. Executing role and binding

- 角色：Executor（`gov-executor`），Formal lane。
- Binding（Bindings 第 3.6 節）：本 Executor 的 transcript 中 assistant 訊息的 `(model, effort)` 觀測值是 `('claude-opus-5-5', 'high')` 295 則，集合只有一個元素，與 `gov-executor` 的 binding 一致。
- Bounded assignment：沒有使用（沒有派 `gov-investigator` 或 `gov-bounded-worker`）。

## 3. 變更表（E-3）

### 3.1 `README.md`（全文以 B3 同步；BASE 的 137 行 → 184 行〔**P8 更正（R1-93-02）**：這兩個數字是錯的（184 是 PowerShell `Measure-Object -Line` 不計空行的結果）。以 `git show 6ebb9e9:README.md | wc -l` 與 `git show 5327dde:README.md | wc -l` 重算，正確是 **BASE 136 行 → 264 行**〕；SHA-256 `8d13c8329c15bd4a79b0a284b0029a98af8318e91b930b7ce23904b9b0fca1a6`，LF）

| 位置 | 舊內容 | 新內容 | 依據 |
| --- | --- | --- | --- |
| 開頭三個設計要點 | 原文 | 不改 | WD-1 |
| 開頭新增「Planner 與資料取得的實際分工」 | — | TX-R1-5 逐字，{依據} 依 D-61（功能說明的一處） | `decision-20261205-r1-disposition.md` §5.1、§5.2 |
| 「目前狀態」 | 「截至 2026-12-03，程式基線 `d5f157b`」；正式入口「不能規劃」；多項「尚未實作」 | 標題改為單一標記「現況（2026-12-05，程式基線 `9fefbb7`）」，6 行：已實作（以合成資料測試）的範圍（加上 KB-v1、VOCAB-v1、保存區、設定檔與資料接線、天氣表、命令列 `plan`）；正式入口以 `--config` 可以規劃、不帶設定檔時只列缺少的設定；示範入口 ST-2；TX-R1-5 逐字（現況的一處）；`live` 的真實請求 NOT RUN、規則 4 是 UNKNOWN；E1 Lite、E2、W-LIVE-2 的執行與「W-LIVE-2 不是 E1 Lite 或 E2」；指向 §9.7 | SPEC-KB、SPEC-ING、SPEC-CONF 的 phase acceptance；TI-CONF-LIVE-RUN（`decision-20261204-spec-conf-phase-acceptance.md` §6.1）；`worklog/20261204-live2.md` §15 |
| 結果摘要：E1 Lite、E2 | 原文 | 不改（結果檔與報告的原句） | 既有基線 |
| 結果摘要：新增 W-LIVE-2 | — | 只摘要 RS-DOC3-1 允許的內容：模式（Snapshot Mode、路線快照、預報與暮光終是當天取得的快照、「資料快照」）、氣象署「兩次執行、共 6 個請求，第一次未被使用」與兩個結構摘要、Rider Profile（D-24，「一般的重型機車，不是騎士的車」）、四次規劃都是 CONDITIONAL、規則 1、2、3、5 PASS 與規則 4 UNKNOWN（Validator 的三值結果）、`citations` 都是空的、支出 US$2.444166（估計與計入值，不是帳單）、不進 git 的項目；指向 DESIGN §11 | `worklog/20261204-live2.md` §15.1～15.6；`decision-20261205-live2-phaseb-resume.md` §4；audit R1、R2 |
| 文件表 | 原文 | 不改（外部網址不變） | CL-DOC-7 |
| 安裝 | 2026-11-27 的執行紀錄 | 指令不變；執行紀錄改為 2026-12-05 在 `9fefbb7` 的全新 checkout；說明 `llm` extra 不在這裡安裝 | HR-2、HR-11；`pyproject.toml` 在 B3 |
| How to Run：已驗證的步驟 | 2026-11-28／2026-12-03 的紀錄；正式入口「v1 不能規劃」 | 小節「已驗證的步驟」：pytest、契約、示範入口、正式入口（不帶設定檔，列出頁面顯示的缺少項目）、UI-0、原型、`plan --help`、`plan`（缺少參數，exit 2）、`seed --help`；全部在 B3 實際執行 | HR-3～HR-8、HR-11、HR-13、HR-14；第 4 節 |
| How to Run：新增「正式入口的設定檔（`--config`）」 | — | HR-12 的指令字串與「已在 W-LIVE-2 實際執行（commit `2bc3ada`；worklog 路徑）」；設定檔 `moto-app-config/1` 的鍵與各引用檔的格式；預報快照要事先取得（TX-R1-5 的 HR-12 範圍）與取得方式；改設定要重新啟動（`st.cache_resource`）；Snapshot Mode 開關在 `--config` 時預設關閉、要先開啟；TI-KB-ANCHOR 的規則；FI-6 的路徑欄位與 CL-CONF-12 | HR-12；DD-CONF-2、3、8、9、17；`decision-20261204-spec-conf-phase-acceptance.md` §6.1；TI-KB-ANCHOR |
| How to Run：新增「命令列 `plan`」 | — | 用法（照 `--help` 的輸出）、參數說明、exit code 表：2 有一種情形本次實際執行，0、3、4 與其他 2 寫「依程式與測試」並列出 `tests/test_product_cli.py` 的函式；追問時的 `TX_CLI_QUOTE_HIDDEN` | HR-13；DD-CONF-16、CL-CONF-13、CL-CONF-14 |
| How to Run：「需要授權、本次沒有執行」 | 「需要授權的指令（不在本 README 的步驟中）」與 E2 的段落 | 改寫為 NOT RUN 的清單：真實規劃（`llm` extra、金鑰、支出上限與紀錄、私有檔）；`seed` 的用法、exit code 與 CL-ING-12；「更新 Profile」；`live` 請求（NOT RUN）；氣象署結構探測；`ingest`、E1 Lite、技術檢查、E2（指向 DESIGN §10；E2 的重現以凍結 commit 為準） | HR-9、HR-14；CL-ING-12；RS-DOC3-2 |
| How to Run：新增「憑證（`.env`）」 | 資料與隱私的最後一點 | 兩個變數名稱、由專題負責人填入、不進版控、產品不讀氣象署授權碼（D-43）、不要把金鑰寫進命令列或設定檔 | HR-15；`product/keys.py`、`product/backend.py` 第 91 行（`ENTRY_ENV_FILE` 是 repo 根目錄的 `.env`） |
| Demo | 「介面目前不顯示逐段的降雨機率」「正式入口在 v1 還不讀取目標 GPX」等 | WD-4 的說明不變；刪去過時的兩句，改為示範入口的路徑欄位不能修改、Snapshot Mode 固定開啟、示範情境沒有逐段的降雨機率 | WD-4；`app/mtc_app/form.py`（`disabled=demo is not None`、`snapshot_fixed`）；DD-CONF-12 (7) |
| 資料來源與授權 | 四列；鄉鎮檔「是否進 git 還沒有決定」 | 鄉鎮檔改為「不進 git」並寫重新產生的方式（TI-WX-GIT、TI-LIC-PUBLIC）；新增 KB-v1（發布者、取得日期、畫面只顯示標題與位置：TI-CONF-CITE-DISPLAY）與 VOCAB-v1（維基百科條目，2026-12-04 取得，不是官方資料；台21 的別名）兩列；OSM 列加上介面的出處顯示（DD-CONF-13）與路線快照的取得方式；新增 TI-KB-DEPTH 的一句（G-1～G-4、D-53，指向 §7、§12）；User-Agent 段落改為 D-49 與節流的現況，E1、E2 的歷史照實保留（TI-CONF-UA-DOC） | RS-DOC3-4；TI-KB-DEPTH；TI-CONF-UA-DOC；DD-CONF-13；`kb-v1.json`、`vocabulary-v1.json` 的內容（第 6 節） |
| 資料與隱私 | 五點 | 新增：保存區的位置規則、50 MB、去重複的範圍、沒有刪除介面與刪除方式（TI-ING-DOC、TI-ING-DELETE）；CL-ING-5 的手動處理 1～4（TX-ING-INCONSISTENT 所指的說明；寫明程式不會自動恢復、沒有以真實資料驗證）與 CL-ING-10 的過期；送往第三方的內容（Anthropic、氣象署只有結構探測、TI-CONF-LIVE-DOC 與 TI-CONF-LIVE-RUN）；W-LIVE-2 進 git 的範圍。WD-3 的輸入保護句不變 | TI-ING-DOC；CL-ING-5、CL-ING-10；TI-CONF-LIVE-DOC；RS-DOC3-3 |
| AI 使用 | 「正式入口還沒有接上真實的呼叫」 | 改為「正式入口的 Planner 在 W-LIVE-2 以真實 API 執行過」 | `worklog/20261204-live2.md` §15.3 |
| 選題與 Proposal 原稿 | 原文 | 不改 | — |

外部網址：與 BASE 相同的五個（YouTube、兩個 OSM、`data.gov.tw` 的兩個、`aiot-classwork`）之外沒有新增；D-49 的 User-Agent 字串含 repo 網址，README 只寫它是「可以識別本專題的固定字串」與常數名稱，沒有抄出網址。

### 3.2 `docs/ui/UI_CR01_DELTA.md`（檔尾新增第 14 節，43 行）

| 項目 | 內容 | 依據的 record | B3 的程式位置 |
| --- | --- | --- | --- |
| 節首 | 「這是實作紀錄，不是對本文件提案的確認」；檔首狀態不變、第 1～13 節不改、原型不重做；依 Q-DOC3-1 (A) | `derivation-spec-doc-v3.md` §10 | — |
| 14.1 天氣表 | 兩組的組名、合併規則、欄位、UNKNOWN、提醒與 TX-CONF-HORIZON；單向行程是兩組，不是第 10 節第一點的三列（照實寫出差異） | D-42；DD-CONF-12 | `app/mtc_app/results.py` 第 447～542 行；`app/mtc_app/texts.py` 第 424～447 行 |
| 14.2 Snapshot Mode | `st.toggle`；示範入口固定開啟；`live_routing` False 時固定開啟並顯示 TX-CONF-SNAPSHOT-ONLY；B3 的 `ConfiguredBackend.live_routing` True，可切換、預設關閉；關閉時的請求沒有被授權（TI-CONF-LIVE-RUN） | DD-CONF-9；SPEC-CONF phase acceptance §1.3、§6.1 | `app/mtc_app/form.py` 第 138～141、144～168、311、315 行；`app/mtc_app/results.py` 第 281 行；`src/moto_copilot/product/backend.py` 第 177 行 |
| 14.3 FI-6 路徑欄位 | `st.text_input` 與標籤；示範入口不能修改；`read_target_gpx` 的範圍、50 MB、TX-CONF-GPX-UNREADABLE、TX-CONF-GPX-LABEL；CL-CONF-12 | DD-CONF-8；CL-CONF-12 | `app/mtc_app/form.py` 第 167、306 行；`app/mtc_app/session.py` 第 172 行；`src/moto_copilot/product/backend.py` 第 230 行；`app/mtc_app/texts.py` 第 188 行 |
| 14.4 固定文字 | 只列 ID 與位置，逐字以 record 為準（不重抄） | DD-CONF-18 | `app/mtc_app/texts.py` 第 424～447、449～465 行 |
| 14.5 OSM 出處 | `route_source` 是 `routing` 時在路線確認區塊最後顯示；示範入口同樣顯示 | DD-CONF-13 | `app/mtc_app/results.py` 第 265～267 行 |

核對方式：每一個位置以 `git show 9fefbb7:<path>` 或 `git grep -n … 9fefbb7 -- <path>` 讀過；`git diff --name-only 9fefbb7 6ebb9e9` 只有 run record，所以 HEAD 與 B3 的程式相同。核對不到或不一致而沒有寫入的項目：沒有。只核對到一處與 DELTA 本文不同（14.1 的單向行程），照實寫在 14.1，不修改第 10 節。

## 4. HR-11：在 B3 的全新 checkout 與全新 `.venv` 中執行 README 的「已驗證的步驟」

- Checkout：`git -c core.autocrlf=false worktree add --detach ../b3-doc12 9fefbb7`，exit 0，`git status` 乾淨，HEAD `9fefbb7dd7a34f01bf40713680fb75603239911b`。全域的 `core.autocrlf` 是 `true`，所以建立時指定 `false`（工作樹的檔與 git 的 blob 相同，LF）。
- 執行環境：Windows 11、Git Bash、`python` 在 PATH 上是 Python 3.11.2（所以照 README 的 `python -m venv .venv` 原文執行）。所有指令在 worktree 的根目錄執行；執行前 `unset ANTHROPIC_API_KEY`（Streamlit 與命令列的部分）。
- 結束後：`git worktree remove --force ../b3-doc12`，exit 0；`git worktree list` 不再列出它，路徑不存在。

| # | 指令（README 原文） | exit code | 關鍵輸出 |
| --- | --- | --- | --- |
| 1 | `python -m venv .venv` | 0 | `.venv/Scripts/python.exe --version` → Python 3.11.2 |
| 2 | `.venv/Scripts/python.exe -m pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"` | 0 | 安裝成功（pip 22.3.1）；版本見下 |
| 3 | `.venv/Scripts/python.exe -m pytest -q` | 0 | `17377 passed in 669.70s` |
| 4 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | 0 | `data contracts v0.3`；`derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK` |
| 5 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py` | （伺服器） | 埠 8501；`http://localhost:8501/_stcore/health` → `ok`；停止後沒有回應 |
| 6 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py` | （伺服器） | 埠 8501；health → `ok`。以桌面 app 的內建瀏覽器開 `http://localhost:8501`、按「規劃」：頁面顯示「這個環境還沒有完成規劃所需的設定，這次沒有產生計畫。尚未提供：Planner（語言模型）的使用授權、公路與地標詞彙表、Rider Profile 設定檔、個人配速表、路線的解析、暮光終、加油站與路況的資料來源、規則 3（降雨機率）的判定。」Profile 區顯示「尚未設定歷史 GPX 與個人配速表的保存位置，目前不能上傳。」沒有讀任何資料檔。停止後埠不再 listen，分頁已關閉 |
| 7 | `.venv/Scripts/python.exe -m streamlit run app/ui0_mock_app.py` | （伺服器） | 埠 8501；health → `ok`；停止後沒有回應 |
| 8 | `python -m http.server 8765 --bind 127.0.0.1 --directory prototype` | （伺服器） | `GET http://127.0.0.1:8765/` → HTTP 200，內容與 `prototype/index.html` 相同；停止後沒有回應 |
| 9 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan --help` | 0 | 印出用法（README 的用法區塊照這個輸出） |
| 10 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan` | **2** | stderr「參數錯誤：參數不完整或無法辨識。請以 --help 查看用法。」不需要金鑰，沒有讀任何資料檔 |
| 11 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.history seed --help` | 0 | 印出用法（`--store` 的說明「an existing, empty, private folder」） |

`pip freeze`（第 2 步之後）：altair 6.3.0、anyio 4.16.0、attrs 26.1.0、certifi 2026.11.20、charset-normalizer 3.5.3、click 8.5.1、colorama 0.4.6、h11 0.16.0、idna 3.21、iniconfig 2.3.1、itsdangerous 2.2.0、Jinja2 3.1.6、jsonschema 4.26.0、jsonschema-specifications 2025.9.1、MarkupSafe 3.0.4、narwhals 2.30.0、numpy 2.4.6、packaging 26.4、pandas 3.1.2、pillow 13.0.0、pluggy 1.7.0、protobuf 7.36.2、pyarrow 26.0.1、pydeck 0.9.3、Pygments 2.21.0、pytest 9.2.0、python-dateutil 4.0.0、python-multipart 0.0.34、referencing 0.37.0、requests 2.34.2、rpds-py 2026.9.1、starlette 1.10.0、streamlit 1.67.0、typing_extensions 4.16.0、tzdata 2026.6、urllib3 2.8.0、uvicorn 0.55.0、watchdog 7.1.1、websockets 17.4。

## 5. HR-12～HR-14 的條件核對

- **HR-12（TI-LIVE2-SUPERSEDED）**：W-LIVE-2 Phase B (b) 在 commit `2bc3ada3bd0c8659e472057a71667de334c8c3de` 上以 Streamlit `app/main.py -- --config` 執行（`worklog/20261204-live2.md` §15.1、§15.2 第 5 步）。`git merge-base --is-ancestor 2bc3ada 9fefbb7` exit 0。`git diff --quiet 2bc3ada 9fefbb7 -- app/ src/moto_copilot/product src/moto_copilot/planner src/moto_copilot/routing src/moto_copilot/routes src/moto_copilot/sources src/moto_copilot/kb src/moto_copilot/history` **exit 0**（沒有差異，不需要用到 `product/__main__.py` 的例外）。所以 README 寫「已在 W-LIVE-2 實際執行（commit `2bc3ada`；`docs/governance/records/worklog/20261204-live2.md`）」，放在「正式入口的設定檔」小節，不在「已驗證的步驟」中，也不由本 Ticket 以真實資料啟動。
- **HR-13**：實際執行的只有 `--help`（exit 0）與缺少必填參數（exit 2）；exit 0、3、4 與其他的 2 寫「依程式與測試」，函式名以 `git grep -n "def test_" 9fefbb7 -- tests/test_product_cli.py` 核對存在。
- **HR-14**：只執行 `seed --help`；用法、exit code 與 CL-ING-12 放在「需要授權、本次沒有執行」。

## 6. README 的指令字串（HR-11；與 DOC-13 的 §10 字串核對用）

「已驗證的步驟」（第 4 節逐一執行）：

1. `python -m venv .venv`
2. `.venv/Scripts/python.exe -m pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"`
3. `.venv/Scripts/python.exe -m pytest -q`
4. `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json`
5. `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py`
6. `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py`
7. `.venv/Scripts/python.exe -m streamlit run app/ui0_mock_app.py`
8. `python -m http.server 8765 --bind 127.0.0.1 --directory prototype`
9. `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan --help`
10. `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan`
11. `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.history seed --help`

已在 W-LIVE-2 實際執行（HR-12）：

12. `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py -- --config <設定檔路徑>`

只作說明、不是要執行的步驟：`plan` 的用法區塊（`python -m moto_copilot.product plan [-h] --config CONFIG …`）、`seed` 的用法（`python -m moto_copilot.history seed --trip-manifest M --gpx-dir D --store S [--reserved-hashes R]`）、`experiments/cwa_probe/probe.py --key-env-name CWA_API_KEY`（NOT RUN）。

第 1～8 項與 `DESIGN.md` §10 在 HEAD 的字串相同（唯讀的 Grep）；第 9～12 項由 DOC-13 依同一組 HR 寫入，兩份文件的一致由 SIA 核對（SDOC3-AC4）。

## 7. AC 的逐項判定（E-2）

| AC | 判定 | 證據 |
| --- | --- | --- |
| (1) 範圍的每一項都已寫入 | **成立** | 第 3.1 節（README 的每一項：現況與結果摘要、HR-11～HR-15、Demo、資料來源與授權、資料與隱私）與第 3.2 節（DELTA 的五項）。不適用的：WD-5 的架構圖，README 沒有引用 `docs/figures/architecture.png`（BASE 也沒有），所以不需要標示；R-2（CONF-6）、R-3（CONF-7）的放掉文字不使用（兩者已結案；RS-DOC3-3） |
| (2) HR-11 與 HR-12～HR-14 | **成立** | 第 4、5 節：每一個「已驗證的步驟」的指令、exit code、關鍵輸出與套件版本；暫存的 checkout 已移除；HR-12 的 `git diff --quiet` exit 0 |
| (3) 單一的現況標記；舊標記掃描 | **成立** | 第 8.2 節：README 的現況只有一個標記；舊標記的命中都已分類 |
| (4) DELTA 既有位元組不變、狀態列沒改、每項附 record 與程式位置 | **成立** | 第 8.4 節：前綴 61,493 位元組的 SHA-256 前後相同；`git diff --numstat` 是 43 行新增、0 行刪除；第 4 行狀態列在前綴內；第 3.2 節的表 |
| (5) 用語與隱私掃描 | **成立** | 第 8.1、8.3 節：E-4 每一筆命中都已分類，沒有正面的違規說法；E-6 新增行 0 筆 |
| (6) `git diff --name-only` 只含分配的檔 | **成立** | 第 8.5 節 |

## 8. 掃描與核對

### 8.1 E-4 用語掃描

指令：`git grep -n -E "P90|P50|百分位|分位數|警特報|Google|已驗證|驗證過|只留在|不離開本機|只在記憶體|不寫入磁碟|多個 Agent|PASS|完成|即時|官方|維基百科|E1 Lite|E2|一般的重型機車|已接上" -- README.md docs/ui/UI_CR01_DELTA.md`（工作樹，修改後）。

`README.md` 全文的命中（行號是修改後的 README）：

| 行 | 詞 | 分類 |
| --- | --- | --- |
| 6 | 百分位、Google | 否定句（保留）：「不是百分位數」「不宣稱個人配速比 Google Maps 或一般導航準確」 |
| 7、232 | 官方、警特報 | 否定句（保留）：「不是官方的警特報」 |
| 9、17、160 | 即時 | 否定句（TX-R1-5 的固定文字）：「不在規劃時即時取得」 |
| 15、19、28、34、203、227、230、236、254、260 | E2、E1 Lite | E1 Lite、E2 的程式、執行與結果的引用；第 19 行另含「不是 E1 Lite 或 E2 的結果」（保留） |
| 34 | PASS | E2 報告中規則 3 的判定（既有文字，Validator 的三值結果；不是對 AB、OC-1、E1 Lite、E2 或產品的判定） |
| 36 | E1 Lite、E2 | 否定句：W-LIVE-2「不是 E1 Lite 或 E2 的結果」 |
| 40、148 | 一般的重型機車 | RS-DOC3-1 規定的寫法（D-54） |
| 41 | PASS | W-LIVE-2 中 Validator 的規則結果（RS-DOC3-1 允許的「規則 1～5 的三值結果」），不是 ST-7 禁止的對象 |
| 72、182、207 | 已驗證 | HR-11 的小節名稱「已驗證的步驟」與它的引用；指的是指令在 B3 的全新環境中實際執行過，不是產品或實驗的驗證 |
| 229 | 維基百科、官方 | RS-DOC3-4 的寫法：「維基百科條目，2026-12-04 取得；不是官方資料」 |
| 242 | 驗證過 | 否定句：「沒有以真實資料驗證過」（CL-ING-5） |

**P8 更正（R1-93-02）**：上表漏列下面兩行的命中（原表保留不改），補列與分類如下：

| 行 | 詞 | 分類 |
| --- | --- | --- |
| 26 | E1 Lite、Google | E1 Lite 結果檔的引用（既有文字，結果檔的原句）；「B0 不是 Google Maps 或任何導航服務」是否定句（保留） |
| 232 | E2 | 「E2 的模擬天氣情境」：模擬資料的標示（保留）；同一行的 `官方`、`警特報` 已在上表分類 |

`P90`、`P50`、`分位數`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`完成`、`已接上` 在 README 沒有命中。

`docs/ui/UI_CR01_DELTA.md`：新增的第 14 節（第 428 行以後）**0 筆**。第 1～427 行（既有位元組，位元相同，本 Ticket 不得修改）27 筆，不屬本 Ticket 的修改範圍，沒有修正。

沒有未分類的命中。

### 8.2 CL-DOC-10 的舊標記掃描（README）

指令：`git grep -n -E "現況（2026-12-0|現況（2026-11-|d5f157b|b4ed9c6|不能規劃|尚未實作|NOT RUN|BLOCKED|正式入口在 v1|期末補上|截至 2026" -- README.md`。

| 行 | 命中 | 分類 |
| --- | --- | --- |
| 13 | 「現況（2026-12-05，程式基線 `9fefbb7`）」 | 已更新：DD-DOC3-2 的 B3 標記本身 |
| 18、162、201、252 | NOT RUN | 仍然正確：`live` 模式的真實路線請求（TI-CONF-LIVE-RUN） |
| 190 | NOT RUN | 仍然正確：「需要授權、本次沒有執行」小節的標示（ST-5） |

`d5f157b`、`b4ed9c6`、「不能規劃」、「尚未實作」、「BLOCKED」、「正式入口在 v1」、「期末補上」、「截至 2026」：0 筆。README 中的日期另有 2026-11-28、2026-12-03（E1 Lite、E2 的執行日）、2026-12-04（KB、詞彙表的取得日）、2026-12-05（W-LIVE-2、HR-11），都是事件日期，不是另一個現況標記。

### 8.3 E-6 私有資料與憑證

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**（commit 前後各一次）。
- `git diff -U0 9fefbb7 -- README.md docs/ui/UI_CR01_DELTA.md` 的新增行 146 行，以下樣式都是 **0 筆**：座標（兩個帶四位以上小數的數字並列）、時刻 `\b[0-2]?\d:[0-5]\d\b`、`C:/Users`、`data/private`、`live2-data`、`sk-ant-`、`CWA-`。
- 本 worklog 以同樣的樣式另行掃描：座標、時刻 0 筆；`C:/Users`、`data/private`、`live2-data`、`sk-ant-`、`CWA-` 的命中都在本節列出掃描樣式的那一行、第 0 節 H-1 列（說明掃描的樣式）與第 9 節「沒有讀 `../live2-data/`」的否定句，不是路徑、資料或金鑰。

### 8.4 DELTA 的位元組核對

- 修改前：61,493 位元組，SHA-256 `97efe47b9855ba240d29975e1c8507c978fb5c7047b0040c3a4ceb3c21911894`，blob `7060d8cd74a1c431fd366af1dba4480a681c38c3`（等於 `git rev-parse 9fefbb7:docs/ui/UI_CR01_DELTA.md`），LF、檔尾有換行。
- 以 Python 只在檔尾附加（附加的文字以換行開頭、沒有 CR）。修改後：67,026 位元組，SHA-256 `c515f99e6546588949cda344a343f4384744b051205451326f12ceee3a1ce7bc`，blob `5d4c6a9c3b5bc7850e5b5bce35a81190be715da1`；**前 61,493 位元組的 SHA-256 等於修改前的值**；沒有 CR。
- `git diff --numstat 9fefbb7 -- docs/ui/UI_CR01_DELTA.md`：`43	0`，唯一的 hunk 在第 427 行之後。

### 8.5 E-5 範圍

- 本 commit 只含 `README.md`、`docs/ui/UI_CR01_DELTA.md`、`docs/governance/records/worklog/issue-93.md`（`git commit --only`；commit 後以 `git show --name-only` 核對，結果在回報）。
- `git diff --name-only 6ebb9e9..<subject>` 只有這三個檔；`git diff --name-only 9fefbb7..<subject>` 另有派工者在 B3 之後修改的 run record。
- README 的 blob `564f8948aa7a3ee6e11dd4c95659fd0d47bc3d44`（LF，沒有 CR）。

### 8.6 E-1

`git grep -n -E "DESIGN\.md|README\.md|UI_CR01_DELTA" -- tests src app` 有命中：`tests/test_app_page.py`（第 72、1273 行）與 `tests/test_app_results.py`（第 77、1340 行）讀取 `UI_CR01_DELTA.md`，斷言某些文字「在 DELTA 中」；`tests/test_e1_freeze.py`、`tests/test_e2_runner.py`、`tests/test_pln_live.py` 的 `README.md` 是測試自己建立的合成檔或路徑字串；`src/`、`app/` 的命中都是說明中的引用。依 E-1 改為執行完整 pytest：

- 環境：repo 外的暫存 worktree（`git -c core.autocrlf=false worktree add --detach ../doc12-pytest HEAD`，HEAD `6ebb9e9e0b7ccfd95bbafd641f104b407c79ce2f`），把本 Ticket 的 `README.md` 與 `docs/ui/UI_CR01_DELTA.md` 複製進去；`git status --short` 只有這兩個檔。使用主 checkout 既有的 `.venv`（第 10 節第 7 項）。
- 受測的 blob：`README.md` `a8fbec2228bd728e8f7b2c9fdffce9c8ad0fee01`，`docs/ui/UI_CR01_DELTA.md` `5d4c6a9c3b5bc7850e5b5bce35a81190be715da1`（等於本 commit 的 DELTA）。
- 結果：`.venv/Scripts/python.exe -m pytest -q` **exit 0**，`17377 passed in 650.87s`。之後 `git worktree remove --force ../doc12-pytest`，exit 0，路徑不存在。
- 受測之後 README 另改了一句（「改設定要重新啟動」那一點改為只說設定檔，並寫出 `app/main.py`），所以 commit 的 README blob 是第 8.5 節的值，與受測的 blob 不同。沒有測試讀取 repo 的 `README.md`（上面的 E-1 命中中，`README.md` 都是測試自己建立的合成檔或字串），所以沒有重跑；DELTA 沒有再改。

## 9. E-8：LLM、支出與網路

- 沒有任何 LLM 呼叫、沒有建立任何 Anthropic client，支出 US$0。
- 網路：`pip` 連 PyPI（第 4 節第 2 步）；`localhost`／`127.0.0.1` 的啟動檢查與內建瀏覽器開 `http://localhost:8501`（第 4 節第 6 步）；`gh issue view 93`（讀 Issue 內文）。沒有其他對外連線。
- 沒有執行 `experiments/` 下的任何腳本；沒有讀 `.env`、`data/`、`../live2-data/`、`../cwa-probe-raw/`。

## 10. 偏離、實作選擇、NOT VERIFIED

**偏離與實作選擇**

1. 環境的寫法：HR-1 與 README 都寫 Python 3.11.2；PATH 上的 `python` 就是 3.11.2，所以照 README 原文用 `python -m venv .venv`，沒有改用 `py -3.11`。
2. 暫存的 checkout 以 `core.autocrlf=false` 建立（HR-10 要求記錄 `core.autocrlf`；全域設定是 `true`）。
3. 不帶 `--config` 的正式入口：除了 `/_stcore/health`，另以內建瀏覽器按一次「規劃」，記錄頁面顯示的設定錯誤訊息（HR-12 允許記錄這個訊息）；沒有輸入任何資料、沒有上傳、沒有讀任何資料檔。
4. TX-R1-5 在 README 出現兩次（開頭的功能說明與「目前狀態」各一次），都是逐字的固定文字（`decision-20261205-r1-disposition.md` §5.2 的 DOC-12 列：現況與功能說明各一處）；How to Run 中預報快照要事先取得的說明用 TX-R1-5 的第三句（「正式入口使用事先取得的預報快照，不在規劃時即時取得」）。
5. HR-8 的 `experiments/llm_smoke_test/smoke_test.py --self-test` 沒有列入：派工禁止執行 `experiments/` 下的任何腳本，沒有實際跑過就不列入 README（HR-8）。
6. README 沒有寫 `llm` extra 的安裝指令：本 Ticket 沒有執行它，所以只寫套件名稱與版本條件（`pyproject.toml` 的宣告），放在「需要授權、本次沒有執行」。
7. E-1 的完整 pytest 在 HEAD（`6ebb9e9`）加上本 Ticket 的兩個文件的暫存 worktree 中執行，使用主 checkout 既有的 `.venv`（不是全新環境；HR-11 的全新環境 pytest 是第 4 節第 3 步）。主 checkout 的工作樹有 DOC-13 未 commit 的 `DESIGN.md`，所以不在主 checkout 執行。
8. 本 worklog 的時刻：只寫日期，不寫時刻（E-6）。
9. 網路：派工的網路範圍寫 `pip` 連 PyPI 與 `localhost`；另外以 `gh issue view 93`（唯讀）取得 Issue 內文，用來核對派工指定的內文 SHA-256。這是 GitHub 的讀取，沒有修改 Issue，照實揭露。

**NOT VERIFIED**

- 其他作業系統、Python 版本與瀏覽器（NV-PY，HR-1）。
- `--config` 的啟動在 `9fefbb7` 上沒有由本 Ticket 重跑；它的「已執行」依 HR-12 的條件引用 W-LIVE-2（`2bc3ada`，程式差異為 0）。
- README 引用的 W-LIVE-2 內容只取自 git 中的 worklog、audit 與結構摘要；repo 外的證據沒有讀（派工禁止）。
- Markdown 在 GitHub 上的實際顯示沒有檢查。

## 11. Concerns 與交接

1. **DOC-13 的字串一致（SDOC3-AC4）**：README 新增了第 9～12 項指令（第 6 節）。DOC-13 的 §10 需要相同的字串；本 Ticket 不能修改 `DESIGN.md`，由 SIA 核對。
2. **DELTA 第 10 節與實作的差異**：單向行程的天氣表在第 10 節寫「三列」，D-42／DD-CONF-12 的實作是兩組；14.1 照實寫出，第 10 節沒有修改（既有位元組不變）。DELTA 的狀態仍是「提案」，是否確認屬專題負責人。
3. **W-LIVE-2 的 `citations` 為空**：README 照實寫「這次沒有任何一次說明引用知識庫的條目」；它對 AB-9 是否足夠由 W-OC1-JUDGE 判定，本 Ticket 不判定任何 AB。
4. 沒有需要 Design Authority 裁決的問題：規格沒有涵蓋而停止的項目，沒有。

## 12. P8：R1 結果與更正

- **R1（cycle 1）**：**Verdict: PASS**，record `docs/governance/records/audit/issue-93-c1-r1.md`（run record 事件 434，commit `ae04015`）。沒有 blocking finding。
- **R1-93-01**（Low，non-blocking）：以 `gh issue view 93` 唯讀核對 Issue 內文，超出 §6.0 的網路字面範圍（PyPI 與 `localhost`）。Disposition：**accept-as-is**（第 10 節第 9 項已揭露）；本 P8 沒有任何網路請求。
- **R1-93-02**（Low，non-blocking）：worklog 的兩處筆誤或漏列。Disposition：**在本次 P8 更正**。(1) 第 3.1 節標題的 README 行數，以 `wc -l` 重算為 BASE（`6ebb9e9`）136 行、`5327dde` 264 行；(2) 第 8.1 節補列 README 第 26 行（`E1 Lite`、否定句中的 `Google`）與第 232 行（`E2`）的命中並分類。兩處都在原處標「P8 更正（R1-93-02）」，原來的文字保留。
- **派工者補驗的 NV-1**（run record 事件 434）：`UI_CR01_DELTA.md` 前 61,493 bytes 的 SHA-256 與 BASE 相同；HR-12 的 `git diff --quiet 2bc3ada 9fefbb7 -- …` exit 0；私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 是 0。
- 本 P8 只修改本 worklog；`README.md`、`docs/ui/UI_CR01_DELTA.md` 與 `5327dde` 相同，交付文件的內容沒有改變。

## 13. Audit

依 Bindings 第 3.7 節由派工者派 R1；本 Executor 沒有自行派 audit，也沒有把自己 context 內的檢查記為 audit。狀態：等待 R1。（P8 補記：R1 已完成，Verdict PASS，見第 12 節。）
