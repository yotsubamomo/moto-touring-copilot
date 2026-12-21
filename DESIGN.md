# DESIGN — Moto Touring Copilot 重機旅遊規劃顧問

> **更新（2026-12-18）。** 程式基線仍是 `85a5c5a`；下一段是 2026-12-13 的現況，除了以下幾點之外仍然成立：
>
> - **Demo site 已部署**：2026-12-18 部署於 Streamlit Community Cloud，網址 <https://moto-touring-copilot.streamlit.app/>，免登入，只放示範入口 `app/demo.py`（模擬：合成資料與腳本化的 Planner，不呼叫模型，不是實際執行，也不是實驗結果）。部署後的檢查與限制見 `docs/demo-site.md`。
> - **程式的改動**：`app/main.py` 加上選用的表單預填參數 `--default-*`（D-95、D-96，2026-12-15～16；§10）與它的測試；另外新增部署用的 `requirements.txt` 與兩份氣象署回應的結構摘要（`experiments/cwa_probe/results/`）。`src/`、`app/` 的其他檔、`pyproject.toml` 與 `.streamlit/` 和 `85a5c5a` 相同。加上這些參數之後的 pytest 是 `17558 passed`（commit `3614645`，`docs/governance/records/worklog/20261216-default-fields.md`；不是全新的 checkout）。
> - **現場報告**：2026-12-16 已完成，示範用正式入口。示範的結果與投影的可讀性沒有留下紀錄，所以 AC-9 仍是尚未確認，MVP+ 上的正式入口也沒有可作為證據的實際規劃紀錄。
> - **繳交版簡報**：`docs/final/group-11/final-slides-submission-g11.pptx`（21 頁；§9.5）。
> - **組別（2026-12-21）**：小組改為第 11 組。簡報、期末影片、專案解析與資訊圖表另產生第 11 組的繳交版，放在 `docs/final/group-11/`；除組別與影片資訊外內容與原版相同（影片旁白另刪去一句過時的說法），原檔與原影片保留（§9.5）。
>
> **現況（2026-12-13，程式基線 `85a5c5a`）。** 這一段與上面的更新是目前的狀態，逐項的現況、依據與未完成項目見 §9.7，結果見 §11，限制見 §12。程式基線 `85a5c5a` 是 PR #102（CR-02 MVP+ Wide）的 merge commit，2026-12-13 合併（W-MVP-IMPL，`docs/governance/records/worklog/20261212-mvp-impl.md` 第 22 節）。它和 B4（`058b19e`）只差呈現層：`src/` 與 `pyproject.toml` 和 B4 相同（`git diff --quiet 058b19e 85a5c5a -- src pyproject.toml` 的 exit code 是 0）；`experiments/` 和 `3bccc55` 相同，比 B4 只多了 W-LIVE-4 的摘要 `experiments/cwa_probe/results/probe-20261205-live4.json`；改動的是 `.streamlit/config.toml`、`app/mtc_app/` 的 `page.py`、`results.py`、`texts.py`、新增的 `visual.py`，以及 `tests/` 的八個測試檔。
>
> - **MVP+ 改了什麼**（SPEC-APP v1.1，`docs/governance/records/decisions/derivation-spec-app.md` 第 14 節；`docs/ui/UI_CR01_DELTA.md` 第 15 節）：頁面改成寬版（Wide）的兩區版面：左側 Mission Input（示範情境、Profile、Trip Planner、進度、追問與路線），右側 Trip Result（過期提示，以及 Trip Result、Validation & Replanning 兩個分頁）；主題是 Ridgeline 深色。新的 Presentation Module `app/mtc_app/visual.py` 以 Departure Clock、Daylight Window、Mission Validation 與 Validation Matrix 呈現既有的 PlanResult 與 Validator 結果；Validation Matrix 取代原本的 FAIL 統計表。它只負責呈現：不計算、不改寫任何判定，不是新的分析能力，也不是新的資料來源。PG-2 的受限例外：`app/` 中只有 `visual.py` 呼叫 `st.html`（SPEC-APP v1.1 §14.2）。Backend、Agent、Validation、Data Model 與實驗結果都沒有改。
> - **MVP+ 上的驗證**：pytest `17538 passed`，是 W-MVP-IMPL 的 G-2 gate 在 `785ad9d` 的執行；merge 之後在 `85a5c5a` 的本機 checkout 再執行一次，也是 `17538 passed`。兩次都不是全新的 checkout。示範入口的介面檢查見 W-MVP-IMPL 第 15 節（1366×768 的 12 項操作檢查、版面量測、375 px 的 smoke test）。**NOT RUN 與尚未確認**：MVP+ 上的全新安裝（How to Run 在全新 checkout 照文字執行）NOT RUN；MVP+ 上以正式入口實際規劃 NOT RUN（到 2026-12-13 為止；之後見上面的更新）；AC-9 的實際投影尚未確認（W-MVP-IMPL 只拍了低對比濾鏡的近似截圖，那不是投影）；375 px 只做過 smoke test，不是窄螢幕的完整驗收；報告用筆電的演練（P15）沒有執行紀錄。
> - **在 B4 上執行的事實照舊成立**：W-LIVE-4（正式入口的實際規劃）、W-AB12-B4（How to Run 在全新 checkout 照文字執行，pytest `17382 passed`），以及 E1 Lite、E2，都是 B4 或更早的紀錄。`src/` 沒有改，所以它們對後端的結論不變；它們的畫面是 B4 的介面。D-61 提前放掉的三項仍然沒有實作。
> - **其他段落的日期標示**：本次沒有更新的段落中（例如 §3 的「新模組在架構中的位置」、§5～§7、§11 與 §12 的既有列），標「現況（2026-12-05，程式基線 `058b19e`）」的句子是那一天的紀錄。`src/` 沒有改，所以它們對後端的描述在 `85a5c5a` 仍成立；介面的現況以本段、§3 的對照表、§4.3、§8 的對照表與 §9.7 為準。
>
> 以下是 2026-12-05（程式基線 `058b19e`）的狀態紀錄（歷史，不是現況）。
>
> **現況（2026-12-05，程式基線 `058b19e`）。** 這一段是目前的狀態，逐項的現況、依據與未完成項目見 §9.7，E1 Lite、E2 與 W-LIVE-2～4 的結果見 §11，限制見 §12。程式基線 `058b19e` 是 OC-1 Run 7 的 B4（G-RB，`docs/governance/records/decisions/decision-20261205-g-rb.md`，事件 463）；它與 B3（`9fefbb7`）只差 `src/moto_copilot/planner/llm/explain_kb.py` 與 `tests/test_planner_kb.py`。
>
> - **B3 之後的程式變更**：SPEC-KB v1.1 在知識庫的附加規則（`explain_kb.py` 的 `_KB_RULES`）新增第六條（DD-KB-7 v1.1，§7；phase-accepted 2026-12-05）；E2 凍結的 `prompts.py` 沒有修改，fail closed 的出處檢查不變。其餘的模組與兩個入口同下方 2026-12-05（程式基線 `9fefbb7`）的紀錄。
> - **以真實資料或真實請求執行過的**（都是 work item 的執行，不是 E1 Lite 或 E2 的結果）：W-LIVE-3（2026-12-05，B3 上的紀錄）以產品的後端與 Streamlit 正式入口在 Snapshot Mode 下規劃四次，說明都沒有引用知識庫；W-LIVE-4（2026-12-05，程式等於 B4）以產品的後端與 Streamlit 正式入口在 Snapshot Mode 下規劃五次（真實的 Anthropic API；路線是資料快照，預報與暮光終是當天取得的快照；氣象署 3 個請求都成功），計畫狀態、規則的結果與出處見 §11，說明中出現內部欄位名稱的限制見 §12；W-AB12-B4 在 B4 的全新 checkout 與全新的 `.venv` 中照文字執行 How to Run 的 11 個指令（pytest `17382 passed`，§10）。W-LIVE-2（B3 上的紀錄）作為現況的證據已由 W-LIVE-4 取代。API 支出的累計是估計 US$6.629282（估計，不是帳單；整體額度 US$30；計入方法見 §9.7，實際帳單 NOT VERIFIED）。
> - **沒有實作、NOT RUN 與 NOT VERIFIED**：同下方 2026-12-05（程式基線 `9fefbb7`）的紀錄：D-61 提前放掉的三項沒有實作，這不是完成；`live` 模式以真實錨點送出的路線請求 NOT RUN；以真實 GPX 經介面上傳與 Profile 更新 NOT RUN。Outcome Contract OC-1 的 acceptance boundary 的判定屬 W-OC1-JUDGE（`docs/governance/records/decisions/decision-20261205-oc1-judgement.md`）；B4 採用之後的再判定見 `docs/governance/records/decisions/decision-20261205-g-rb.md` 第 3 節。本文件不寫任何一項的判定結果。
>
> 以下是 2026-12-05（程式基線 `9fefbb7`）的狀態紀錄（歷史，不是現況）。
>
> **現況（2026-12-05，程式基線 `9fefbb7`）。** 這一段是目前的狀態，逐項的現況、依據與未完成項目見 §9.7，E1 Lite、E2 與 W-LIVE-2 的結果見 §11，限制見 §12。程式基線 `9fefbb7` 是 OC-1 Run 7 的 B3（run record 事件 432）。
>
> - **已實作（以合成資料測試）**：2026-12-03 的紀錄所列的模組之外，新增歷史 GPX 保存區（`history`：介面的多檔上傳、以內容去重複、行程清單接續編號與 Profile 更新；SPEC-ING，phase-accepted 2026-12-03）、知識庫與公路地標詞彙表（`kb`：KB-v1 10 筆、VOCAB-v1；EXPLAIN 依檢索結果產生出處；SPEC-KB，phase-accepted 2026-12-04），以及正式入口的設定與組裝（`product`：設定檔 `moto-app-config/1`、元件的讀取、產品的路線解析、路線之後的工具綁定、Planner 與金鑰、折返位置 CLI、新路線請求的節流與 User-Agent；介面的逐段天氣與 OpenStreetMap 出處的顯示；SPEC-CONF，phase-accepted 2026-12-04）。
> - **兩個入口**：示範入口 `app/demo.py` 是示範（模擬）：合成資料、腳本化的 Planner，不是實際執行，全頁標「模擬」，不呼叫任何 API。正式入口 `app/main.py` 不帶 `--config` 時按「規劃」只列出缺少的元件，不產生計畫；以 `-- --config <設定檔路徑>` 啟動時，依設定檔讀取 Rider Profile、詞彙表、知識庫、歷史 GPX 保存區、路線快照與錨點、預報與暮光終的快照、加油站快照與路況情境檔，金鑰存在時建立 Planner，可以規劃（§10）。
> - **以真實資料或真實請求執行過的**（都是 work item 的執行）：2026-12-03 的紀錄所列的項目之外，W-ING-SEED 以私有 GPX 建立一次歷史 GPX 保存區（2026-12-04，D-46、D-47，保存區不進 git）；W-LIVE-2 以正式入口的後端與 Streamlit 介面，在 Snapshot Mode 下對 D-23 的公開路線執行真實的規劃（真實的 Anthropic API；路線是資料快照，預報與暮光終是當天取得的快照；氣象署兩次執行、共 6 個請求，第一次未被使用），四次規劃說明的 `citations` 都是空的（§11）。W-LIVE-2 不是 E1 Lite 或 E2 的結果。API 支出的累計是估計 US$5.224340（估計，不是帳單；其中 W-LIVE-2 介面執行的支出以子額度 US$2.40 全額計入，實際值 NOT VERIFIED）。
> - **沒有實作、NOT RUN 與 NOT VERIFIED**：Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成。`live` 模式以真實錨點送出的路線請求 NOT RUN（TI-CONF-LIVE-RUN）；以真實 GPX 經介面上傳與 Profile 更新 NOT RUN。Outcome Contract OC-1 的 acceptance boundary 沒有任何一項是 PASS；判定屬 W-OC1-JUDGE。
>
> 以下是 2026-12-03 的狀態紀錄（歷史，不是現況）。
>
> **現況（2026-12-03，程式基線 `d5f157b`）。** 這一段是目前的狀態，逐項的現況、依據與未完成項目見 §9.7，E1 Lite 與 E2 的結果見 §11，限制見 §12。`b4ed9c6` 之後沒有任何 `.py` 檔的修改，新增的只有 E2 的題庫、凍結清單、出處說明與結果檔。
>
> - **已實作（以合成資料測試）**：與下面 2026-11-28 的紀錄相同。規則 3 的產品判定仍只接到 E2 的程式，示範入口與正式入口都沒有接上；介面目前不顯示逐段的降雨機率，規則 3 可判定期間的限制見 §12。
> - **兩個入口**：`app/` 自 `9cc4773` 起沒有修改。示範入口 `app/demo.py` 是示範（模擬）：合成資料、腳本化的 Planner，不是實際執行，全頁標「模擬」，不呼叫任何 API。正式入口 `app/main.py` 在 v1 按「規劃」只會列出缺少的元件，**不能規劃**。
> - **E2**：第二階段在 2026-11-29 凍結（凍結清單 `E2FM-20261129-01`，independent audit PASS）。Pilot（3 題獨立的開發測試案例 × 3 組）在 2026-12-03 執行一次，執行前的通過條件都成立；Pilot 不是 E2 的結果。正式 E2 在 2026-12-03 執行一次：15 題由三組都跑完，主要結果表（13 題真實預報）的判讀照報告的原句是「不支持 H2」；結果見 §11，E2 的限制見 §12（`docs/governance/records/audit/20261203-e2-run-c1-r1.md`，PASS）。E2 沒有真實行程題（D-6）；15 題中的 2 題（Q11、Q12）使用模擬預報，分開報告。
> - **以真實資料或真實請求執行過的**（都不是產品的執行）：除了下面 2026-11-28 的紀錄所列的項目之外，E2 的真實預報取得（W-E2-WX，2026-11-29，兩次執行各 4 個請求），以及 E2 的 Pilot 與正式執行（真實 API）。API 支出的累計是估計 US$2.780174（估計，不是帳單；整體額度 US$30，D-1、D-2）。
> - **尚未實作與 NOT RUN**：產品中預報與暮光終的即時取得（Algorithm 1 第 08 行）、介面的天氣顯示、知識庫、歷史 GPX 的上傳與 Profile 更新、正式的路線解析與正式入口的設定都尚未實作；產品中的真實路線請求與真實 LLM 呼叫都還沒有接到正式入口。Outcome Contract OC-1 的 acceptance boundary 沒有任何一項是 PASS。
>
> 以下是 2026-11-28 的狀態紀錄（歷史，不是現況）。
>
> **現況（2026-11-28，程式基線 `b4ed9c6`）。** 這一段是目前的狀態，逐項的現況、依據與未完成項目見 §9.7，E1 Lite 的結果見 §11。
>
> - **已實作（以合成資料測試）**：下面 2026-11-26 的紀錄所列的模組之外，新增氣象署開放資料的 client、預報快照與降雨機率的查詢、民用暮光終表、加油站快照的轉換、路況事件的情境檔（`sources`）；路段對應鄉鎮與鄉鎮界線檔的轉換（`routes`）；逐段天氣與規則 3 的產品判定（`planner.weather`、`planner.rule3_provider`）；E2 的題庫格式、Oracle、凍結清單、三組的執行、指標與報告（`experiments/e2/`）。這些屬於已由 Design Authority phase-accept 的 SPEC-SRC、SPEC-WX、SPEC-E2。E2 凍結資料的組裝與鄉鎮的獨立腳本（`experiments/e2_data/`）是 Lightweight 的 work item，以合成資料測試並經 independent audit。規則 3 的產品判定目前只接到 E2 的程式，示範入口與正式入口都還沒有接上（§9.7）。
> - **兩個入口**：`app/` 自 `9cc4773` 起沒有修改。示範入口 `app/demo.py` 是示範（模擬）：合成資料、腳本化的 Planner，不是實際執行，全頁標「模擬」，不呼叫任何 API。正式入口 `app/main.py` 在 v1 按「規劃」只會列出缺少的元件，**不能規劃**。
> - **以真實資料或真實請求執行過的**（都不是產品的執行）：E1 Lite 已在 2026-11-28 依凍結清單 `FM-20261120-01` 正式執行一次（W-E1-RUN，結果見 §11）。氣象署的結構探測以真實授權碼送出 6 個請求（W-SRC-PROBE、W-SRC-PROBE-2；技術檢查，不是預報的驗證）。中油加油站資料下載一次並轉換成站點快照，快照在 git 中；鄉鎮界線下載一次並轉換，轉換後的檔在 repo 之外，不進 git。Planner 的三個 LLM 步驟以真實 API 對示範入口的 17 個合成案例各執行一次（W-PLN-LIVE-1；技術檢查，不是 E2 的結果，也不是產品的驗證）。E2 第二階段的資料準備對公開地標送出地名查詢與路線請求，結果在 repo 之外（W-E2-GEO、W-E2-ROUTE）。
> - **NOT RUN、BLOCKED 與尚未實作**：E2 的 Pilot 與正式執行 NOT RUN，E2 沒有任何結果。E2 的程式、提示與設定已在第一階段凍結（`docs/governance/records/decisions/decision-20261128-spec-e2-phase-acceptance.md`）；題庫與資料要在第二階段凍結（依 D-7，約 12/9），真實預報的取得（W-E2-WX）還沒有執行。產品中預報與暮光終的即時取得（Algorithm 1 第 08 行）、介面的天氣顯示、知識庫、歷史 GPX 的上傳與 Profile 更新、正式的路線解析與正式入口的設定都尚未實作；產品中的真實路線請求與真實 LLM 呼叫都還沒有接到正式入口。Outcome Contract OC-1 的 acceptance boundary 沒有任何一項是 PASS。
> - **專題負責人的決定**（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的 D-1～D-26）：例如整體 US$30 的 API 額度（D-1、D-2）、E2 不出真實行程題（D-6）、E2 分兩階段凍結（D-7、D-9）、E2 的四條公開路線與一般的 Rider Profile（D-23、D-24）。它們改變的計畫以加句的方式寫在相關段落（§6.2、§6.3、§9.1），原文不改。
>
> 以下是 2026-11-26 的狀態紀錄（歷史，不是現況）。
>
> **現況（2026-11-26，程式基線 `9cc4773`）。** 這一段是目前的狀態，逐項的現況、依據與未完成項目見 §9.7。
>
> - **已實作（以合成資料測試）**：資料契約 v0.3 的驗證與 E1 凍結清單的格式（`contracts`）；GPX 的裁切、停等事件與切段（`ingest`）；路線快照、國道檢查與目標 GPX（`routing`）；切段、檢查點、配速資料中的路線涵蓋比例與重新分類（`routes`）；配速表、ETA、停等寬放與安全餘裕（`pace`）；油量計算（`sources`）；規則 1、2、4、5、計畫狀態與規則 3 的範圍判定（`validator`）；結果的 Schema 與固定文字（`plan`）；主程式、候選評估、重新規劃與 LLM 三步驟的介面（`planner`，LLM 只以腳本化的 transport 測試）；Streamlit 介面（`app/`）。這些都屬於已由 Design Authority phase-accept 的 Spec。
> - **兩個入口**：示範入口 `app/demo.py` 是示範（模擬）：合成資料、腳本化的 Planner，不是實際執行，全頁標「模擬」，不呼叫任何 API。正式入口 `app/main.py` 在 v1 按「規劃」只會列出缺少的元件，**不能規劃**。
> - **BLOCKED、NOT RUN 與尚未實作**：產品中真實 Planner 的呼叫 BLOCKED（沒有開發與 Demo 的 API 支出授權）；規則 3 的產品判定與逐段天氣 BLOCKED（沒有氣象署授權碼）；產品中的真實路線請求、真實騎乘資料的使用、E1 Lite 的正式執行與 E2 都是 NOT RUN；知識庫與詞彙表、暮光終、加油站資料與路況事件的取得、歷史 GPX 的上傳與 Profile 更新、正式的路線解析與正式入口的設定都尚未實作，E2 也尚未實作。E1 Lite 的程式與分析計畫已凍結（`experiments/freeze/FM-20261120-01.json`），正式執行 NOT RUN。C3 的 LLM 半部已以真實 API、模擬工具執行過，C3 整體不是 PASS。Outcome Contract OC-1 的 acceptance boundary 沒有任何一項是 PASS。
>
> 以下是 2026-11-15 的狀態紀錄（歷史，不是現況）。
>
> 狀態：實作前（2026-11-14 完成 Scope Reduction、Design Review Fix 與 M0 決策，當時的範圍為 Level 2 Lite 的 Agent-first MVP；2026-11-15 的 CR-01 把目標改為**對齊 Proposal 的 MVP**，見下一段）。**尚未實作，沒有任何實驗結果；UI Prototype 已建立並在 G3 凍結（§9.6）。** M0 進行中：資料契約 v0.2 已審查並凍結，供 M1 Spike 使用；最小專案骨架與契約測試已建立；已收到 21 趟 GPX；`ingest`、`routes`、`pace` 與 ETA 的 Spike 都已執行，輸出通過契約檢查。M1 Review 已完成：兩條示範路線與保留行程暫定接受（這是 CR-01 之前的狀態；之後示範路線降為 fixture，保留行程已依新規則重新指定）；LLM Smoke Test 只完成本地驗證，真實 API 測試為 NOT RUN（§13.4）。
> **CR-01（2026-11-15 批准）。** 本文件描述的目標是對齊 Proposal 的 MVP（課程 Level 2），取代「Level 2 Lite」：以自然語言描述行程、由路線引擎產生實際道路路線、當天來回、在介面上傳歷史 GPX 並更新 Profile。兩條示範路線降為 Demo 與測試用的 fixture，保留行程已依新規則重新指定。裁決與紀錄見 [§13.5](#135-cr-01-紀錄2026-11-15) 與 [CR-01 評估報告](docs/cr/CR-01-proposal-alignment.md)。CR-01 新增的範圍**都尚未實作**。四項技術檢查的現況：C1 通過；C4 未通過（公開伺服器忽略硬性排除），備案 C4b（軟性偏好）通過；路線參數已裁決為 `use_highways: 0` 加每個方向的國道檢查；C2 為 FAIL；C3 為 BLOCKED／NOT RUN。CR-01 的修改已由兩位獨立審查者審查並修正。專題負責人的審查處置（2026-11-15）：接受 Scope Restoration，P-1 至 P-11 已裁決，**SPEC-001 的凍結尚未批准**；裁決與尚未解決的 Spec Blockers 在 §13.5。CR-01 的文件仍是 Draft／Pending。SB-2（停等寬放）、SB-8（連同 SB-7 的目標 GPX）與 SB-9（規則 3 在來回行程上的範圍）已在 2026-11-15 由專題負責人裁決（[SPEC-RESOLUTION-001](docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md) 第 8 節），本文件已同步；裁決的內容都尚未實作，**SPEC-001 仍未凍結**。同步後的聚焦審查（2026-11-15）所作的修正與各 Blocker 的現況在 §13.5。聚焦審查留下的 O-1 至 O-6 已在 2026-11-15 由專題負責人裁決（`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 5 節），本文件已同步：O-1 至 O-5 定案，O-6 的四項推導細節沒有批准。SB-2 與 SB-9 是 CLOSED，其餘各項都還沒有關閉；裁決的內容都尚未實作，**SPEC-001 仍未凍結**。第二輪聚焦審查（2026-11-15）之後依處置第 6 節修正：lead 依 O-2 定的做法已撤回；O-6 的細節確認之前不宣告完整的 Spec Freeze（§13.5）。Q-1 至 Q-5 已在 2026-11-15 由專題負責人裁決（`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 7 節），本文件已同步：騎士明確要求的休息依 Q-1 定案（§4.1、§5、§8；定義在 SPEC-001 4.1）；E2 三組的任務說明共用五條規則的自然語言定義（Q-2，§6.3）；Profile 的版本做法已核准（Q-4，§6.1）；凍結之前可以先建立第一批 Scoped Tickets（Q-5，§13.5）；Q-3 當時沒有批准。Q-3 的七項已在 2026-11-15 由專題負責人逐項裁決（`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 8 節），本文件已同步（§4.1、§5、§6.3、§8、§12、§13.5）：快照與 ID、目標 GPX 的折返點、指定休息的方向、`via_offset_m`、`request_key`、Snapshot Mode 的嚴格模式與移除高度欄位。SB-1、SB-2 與 SB-9 是 CLOSED，SB-7 與 SB-8 是 PENDING；裁決的內容都尚未實作，**SPEC-001 仍未凍結**，完整的 Spec Freeze 沒有宣告；C3 維持 BLOCKED／NOT RUN。Q-3 後續的九項（A、B1–B3、C1–C5）與兩件附帶的事已在 2026-11-15 由專題負責人裁決（`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 9 節），本文件已同步（§4.1、§5、§8、§12、§13.5）。SB-1、SB-2、SB-7、SB-8 與 SB-9 是 CLOSED（上一句的 PENDING 是當時的狀態）；SB-3、SB-4、SB-5、SB-6、SB-10 還沒有關閉。裁決的內容都尚未實作，**SPEC-001 仍未凍結**，完整的 Spec Freeze 沒有宣告；C3 維持 BLOCKED／NOT RUN。
> 完整論述、文獻與證據見 [Proposal](docs/proposal/proposal.pdf)。Proposal 描述的是縮減前的完整設計；兩者不一致時，實作以本文件為準。CR-01 之前的差異與理由記錄在 [§13.1](#131-scope-reduction-紀錄2026-11-14)，其中幾列已被 CR-01 取代；CR-01 之後仍有的差異見 [§13.5](#135-cr-01-紀錄2026-11-15)。設計審查的修正記錄在 [§13.2](#132-design-review-fix-紀錄2026-11-14)，M0 決策記錄在 [§13.3](#133-m0-決策紀錄2026-11-14)。
> 本文件著重「下一位開發者如何理解、執行、驗證並接手」。

## 目錄

1. [Problem](#1-problem)
2. [Requirements](#2-requirements)
3. [Architecture](#3-architecture)
4. [Components](#4-components)
5. [Data](#5-data)
6. [AI / Analytics](#6-ai--analytics)
7. [Domain Knowledge](#7-domain-knowledge)
8. [Algorithm](#8-algorithm)
9. [Implementation Mapping](#9-implementation-mapping)
10. [How to Run](#10-how-to-run)
11. [Results](#11-results)
12. [Limitations](#12-limitations)
13. [Change Log](#13-change-log)

## 1. Problem

騎士出發前最常問、也最容易判斷錯的問題是：「照我的騎法，這趟山路幾點出發才能在天黑前回家？中途哪裡加油？哪一段可能下雨或封路？」

- 一般導航的預估時間是群體平均，不知道個別騎士在彎道與坡道的騎法。
- 天氣、日落、路況、加油站分散在不同平台，騎士要自己換算「抵達該路段時」的狀況。
- 大型語言模型單獨規劃行程並不可靠（TravelPlanner 中 GPT-4-Turbo 同時滿足所有限制的最終通過率 0.6%；RETAIL 中最強的既有模型 1.0%），需要外部工具計算與驗證。
- 近期多 Agent 規劃系統（Vaiage、ROAM）已把天氣、道路距離與營業時間帶進規劃，但對象是城市景點行程，沒有依個人速度推算各點抵達時間。

定位：個人化的**出發前決策輔助**，不做事故預測，也不宣稱能降低事故率。

### 核心研究問題（MVP）

CR-01 之後，研究問題是兩題：

> 研究問題 1：依路段類別的個人配速表估計騎乘時間，誤差有多大？在山路段與沒騎過的路上，和單一平均速度、路線引擎的時間相比如何？（路線引擎的時間限於可以取得的路段，§6.2）
>
> 研究問題 2：AI Agent 結合確定性工具與獨立驗證機制，能否提高重機旅遊行程規劃的可行性？

研究問題 1 由 E1 Lite 回答（§6.2），研究問題 2 由 E2 回答（§6.3）。E1 Lite 分開報告單一平均速度、個人配速與路線引擎的時間，不混淆比較對象；本專題不宣稱個人配速比 Google Maps 或一般導航準（CR-01 D4）。

## 2. Requirements

### 2.1 功能需求

需求編號沿用 Proposal 階段的 FR1–FR8，內容依 MVP 範圍修訂。

| ID | 需求（MVP 版本） | 範圍 | 與原版的差異 |
| --- | --- | --- | --- |
| FR1 | 以一個自由文字欄描述行程（起點、目的地或公路、途經點、來回或單向），加上表單欄位（日期、最早可出發時間、期限、出發油量）；由路線引擎產生實際道路路線；支援來回行程（同一組起訖與途經點的去程與回程）與單向行程；缺起點、從哪一端進入、來回或單向時追問 | Must | CR-01 恢復 Proposal 的行程描述、實際道路路線與來回行程。公路與地標限於公路與地標詞彙表（先 5–8 條）；詞彙表以外的地名不自動解析，回覆「不在支援範圍」。也可以改用只讀幾何的目標 GPX 提供路線。期限在來回行程顯示為「最晚回到出發點時間」，在單向行程顯示為「最晚抵達終點時間」。會影響驗證的條件用表單欄位；會影響 ETA 的休息安排要轉成結構化資料。文字與表單衝突時以表單為準並提示。不做多輪聊天與地圖選點 |
| FR2 | 在介面上傳騎士自己的歷史 GPX（可多檔，可之後再加），合併並以內容去重複，更新 Profile（重建個人配速表），顯示涵蓋度摘要 | Must | CR-01 D1：不能只做指令匯入；**不設最少檔數**。資料不足時結果為 UNKNOWN 並說明還缺什麼。不訓練分位數模型 |
| FR3 | 估計各路段騎乘時間與各點抵達時間，輸出「典型估計」與「加上安全餘裕的保守估計」 | Must | 原為 P50／P90 分位數；MVP 的保守估計**不是**經過校正的 P90（§6.1） |
| FR4 | 依各路段預計抵達時間查氣象署預報與民用暮光終 | Must | 氣象署警特報為 Should；高降雨機率提醒是本專題自訂的門檻（§4.2） |
| FR5 | 查沿線加油站位置與營業時間，依騎士的出發油量逐段檢查油量；處理封路事件。加油站與檢查點沿任意路線自動產生 | Must | 加油站為靜態快照；不預設滿油；封路以情境檔提供並標示來源；TDX 即時路況為 Should。CR-01：檢查點由加油站投影到路段邊界與來回行程的折返點產生，同一座加油站在去程與回程都經過時各一個，不再逐條路線人工加入 |
| FR6 | 驗證整份計畫（規則 1–5），沒有可用計畫就重新規劃；無可行解時說明原因與替代方案 | Must | 每條規則為 PASS／FAIL／UNKNOWN，計畫狀態為 FEASIBLE／CONDITIONAL／INFEASIBLE（§4.2） |
| FR7 | 以 Streamlit 的 Profile 區塊（歷史 GPX 上傳與涵蓋度摘要）與三個畫面呈現（Trip Planner、Trip Result、Validation & Replanning，§9.6）；Trip Result 附路線摘要（主要道路名稱與里程）；驗證狀態與資料來源以獨立區塊呈現，回答附出處 | Must | 有底圖的地圖與可下載的計畫檔為 Should；不依賴 Google Maps |
| FR8 | 騎乘中手機定位經 MQTT 回傳，即時更新抵達時間並語音提醒 | Won't | 原為延伸（L3），本次確定不做 |

### 2.2 非功能需求

| ID | 需求 |
| --- | --- |
| NFR1 | 回答中的每個時間、距離、機率都必須來自工具輸出（可追溯） |
| NFR2 | 原始 GPX 不進版控；公開資料只放裁掉頭尾後的衍生路段表。CR-01 補充：私有 GPX 與住家位置不送到第三方（路線服務、地名查詢與語言模型都算第三方）。對路線服務與地名查詢的請求只使用公開地標。送給語言模型的只有騎士自己輸入的行程文字、結構化的條件，以及不含座標與軌跡點的工具輸出（含計畫路線的道路名稱）；不送原始 GPX、逐趟的騎乘資料與住家位置。從住家或出發錨點出發的路線與路線快照不進版控 |
| NFR3 | 不在車上加裝任何設備 |
| NFR4 | 外部 API 失敗、資料缺漏或超出資料涵蓋範圍時，結果標示為 UNKNOWN 並告知騎士，不以猜測補值 |
| NFR5 | 模擬的測試資料（例如封路情境）必須帶有來源標記，在介面、實驗紀錄與結果中都和真實事件分開呈現 |

NFR5 是本次新增，來自 Scope Reduction 的設計約束。

### 2.3 Scope Matrix（Must / Should / Won't）

Must 是 MVP 承諾完成的範圍。Should 只在進度允許時才做，落後時最先放掉（§9.3），不影響 MVP 驗收。Won't 是本學期確定不做，列入 Future Work（§12）。下表依 CR-01 第 12 節修訂（2026-11-15）。

| 領域 | Must Have | Should Have | Won't Have |
| --- | --- | --- | --- |
| Agent 架構 | 單一 Planner LLM＋確定性 Python 工具＋獨立 Validator（三值，規則 5 最終檢查） | — | Proposal 的五個 Agent 分工架構；多輪聊天 |
| 騎士資料 | 靜態 Rider Profile；依 Profile 排入休息 | — | 跨 Session Memory |
| 行程輸入 | 自然語言行程描述（一個文字欄加表單）；缺條件時追問 | — | 地圖選點；依模糊偏好探索山路；兩天一夜 |
| 路線 | 途經點 → 路線引擎 → 路線快照 → 國道檢查，失敗時明確報錯，不由 LLM 產生路線；來回行程（同一組起訖與途經點的去程與回程；CR-01 第 12 節稱「去回同路」），期限為回到出發點；公路與地標詞彙表（5–8 條）；只讀幾何的目標 GPX，以檔案路徑提供；沿線檢查點、路段對應鄉鎮。兩條示範路線（R01、R02）降為 Demo 與測試用的 fixture | 目標路線 GPX 的介面上傳；自架路線引擎；環線 | 任意地名的自動解析；Google Routes 作為路線引擎；重新規劃自動改路線 |
| GPX 與 Profile | 歷史 GPX 多檔介面上傳、合併去重複、Profile 更新、涵蓋度摘要，不設最少檔數；配速資料中的路線涵蓋比例（`ridden_share_pct`）與固定告知句，資料不足時 UNKNOWN 並說明 | — | 279 趟全量處理；零 GPX 的冷啟動；類別充足分級與跨類別補值 |
| 配速 | 基礎配速表、ETA、時間餘裕計算、停等寬放（審查處置 P-2 升為 Must；定義見 §6.1，已實作（以合成資料測試）） | 多元迴歸（MLR）；LightGBM | 完整 P50／P90 分位數模型、conformal 校正 |
| 特徵 | 由軌跡本身算出的簡單路段類別 | — | 完整 DTM／OSM 特徵工程；高度與道路等級特徵 |
| 候選評估 | 候選完整評估；評估失敗或中止時不輸出最晚出發時間的宣稱 | 無可行解時可驗證的提早折返點 | — |
| 天氣與日照 | 氣象署預報、民用暮光終；規則 3 在來回行程上檢查整段回程（2026-11-15 定案，§4.2） | 氣象署警特報 | 歷史天氣作為配速特徵 |
| 補給 | 靜態加油站快照、依出發油量的逐段油量檢查 | — | — |
| 路況 | 封路情境（標示來源）與資料缺失的安全處理 | TDX 即時路況 | E3 真實歷史封路回測、RPi 5 每日收集器 |
| 知識 | 最小領域知識庫（關鍵字檢索、附出處） | 進階知識檢索 | — |
| 介面 | Streamlit 的 Profile 區塊與三個畫面：Trip Planner、Trip Result、Validation & Replanning；Snapshot Mode；來源證據 | 有底圖的地圖 | Google Routes／Google Maps 作為必要依賴；重做原型 |
| 實驗 | E1 Lite（整趟；baseline、個人配速、路線引擎的 ETA 分開報告）、E2（三組、12–15 題、凍結的路線快照、獨立 Oracle） | 配速消融：把個人配速換成路線引擎的時間重跑 Validator | E3；E2 的天氣與路況消融；E4 作為獨立實驗（併入 Demo）；宣稱比 Google Maps 準；Google 人工查詢 |
| IoT | — | — | L3：MQTT、即時定位、語音提醒 |

Should 的順序（CR-01 第 12 節）：配速消融；多元迴歸作為 E1 Lite 的一列；目標路線 GPX 的介面上傳；無可行解時可驗證的提早折返點；自架路線引擎、有底圖的地圖、環線、TDX。停等寬放已由審查處置 P-2 升為 Must（§6.1）。CR-01 沒有提到的既有 Should（LightGBM、氣象署警特報、進階知識檢索、可下載的計畫檔）維持 Should，排在這些之後；這四項是否保留是本文件自己補的處理，待專題負責人確認（§13.5）。

期末必繳項目不在刪減範圍內，見 §9.5。UI/UX Prototype 是開發流程的產物（§9.6），不是 MVP 的功能，不列入上表。

### 2.4 範圍（對應課程 Level）

| Level | 內容 | 範圍 |
| --- | --- | --- |
| L1 | 對話、讀 GPX 與開放資料、Python 分析 | 包含在 L2 內 |
| L2 | 知識庫、外部 API、自然語言行程描述與追問、單一 Planner 的多步工具呼叫、獨立驗證與重新規劃 | 承諾完成（CR-01 之前稱 L2 Lite）（現況：第 08 行由 Planner 規劃的工具呼叫沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；見 §9.7） |
| L3 | 騎乘中即時串流與語音提醒 | 不做 |

## 3. Architecture

MVP 架構：

```mermaid
flowchart TB
    U["① 使用者與情境：重機旅遊騎士"] --> Q["② 問題輸入：Trip Planner 畫面，行程描述＋表單；歷史 GPX 在 Profile 區塊上傳"]
    Q --> PL
    Q --> PM["Profile 管理：歷史 GPX 合併去重複、重建配速表、涵蓋度摘要"]
    PM --> D
    subgraph P["③ Planner & Reasoning"]
        direction TB
        PL["Planner：單一 LLM，以工具呼叫取得數字"]
        VA{"Validator：確定性 Python，規則 1–5<br/>每條規則 PASS / FAIL / UNKNOWN<br/>計畫狀態與候選排序"}
        PL -- 計畫草案 --> VA
        VA -- 候選全部 INFEASIBLE：重新規劃 --> PL
    end
    subgraph T["⑤ Analytics Engine：確定性工具"]
        direction LR
        T0["路線解析<br/>路線引擎、路線快照、國道檢查<br/>或目標 GPX"]
        T1["配速與 ETA<br/>典型估計＋安全餘裕"]
        T2["天氣與日照"]
        T3["加油站與油量"]
        T4["路況事件<br/>情境檔，標示來源"]
    end
    D["④ 資料：歷史 GPX、路線快照與路線目錄、公路與地標詞彙表、氣象署預報與日出日沒、靜態加油站、路況情境檔"]
    K["⑥ Domain Knowledge：最小知識庫"]
    PL <--> T
    PL <--> K
    T <--> D
    VA -- FEASIBLE 或 CONDITIONAL --> R["⑦ 決策與建議：計畫狀態、出發時間、抵達時間範圍、加油安排、風險、UNKNOWN 項目"]
    R --> OUT["⑧ 輸出：Trip Result 與 Validation & Replanning 畫面"]
    VA -- 重試用盡：不可行報告 --> OUT
    PL -- 路線解析失敗：明確的錯誤 --> OUT
```

**路線解析與 Profile 管理（CR-01；現況見本段末）。** 兩者都是確定性程式，不含 LLM。

- 路線解析：Planner 把行程描述轉成結構化的路線請求 → 公路與地標由詞彙表對到錨點 → 路線引擎算出實際道路 → 存成路線快照 → 檢查去程與回程都不含國道 → 切段並產生沿線檢查點。也可以改由只讀幾何的目標 GPX 提供路線。路線引擎暫定為公開的 Valhalla 伺服器（機車設定、避開國道；參數是 `use_highways: 0`，每個結果另做國道檢查），屬有條件批准（CR-01 D2）：可行性由檢查 C1、C4 驗證，C1 通過；C4 未通過（公開伺服器忽略硬性排除），備案 C4b（軟性偏好）通過；路線參數已裁決為 `use_highways: 0` 加國道檢查（§13.5 P-1）。
- Profile 管理：騎士在介面上傳歷史 GPX（可多檔，可之後再加），系統合併清單、以內容去重複、重建配速表，並顯示涵蓋度摘要。

現況（2026-12-05，程式基線 `058b19e`）：路線引擎的請求、路線快照、國道檢查與目標 GPX（`src/moto_copilot/routing/`，SPEC-R1），以及切段與沿線檢查點（`src/moto_copilot/routes/`，SPEC-RTE）已實作（以合成資料測試）。正式的路線解析由 `src/moto_copilot/product/resolver.py` 的 `ProductResolver` 實作（SPEC-CONF 的 CONF-2，已實作（以合成資料測試））：被引用的地點必須在詞彙表與錨點檔中，沒有錨點時是 `routing_unavailable`，不猜測、不查詢；Snapshot Mode 只讀已保存的快照。`live` 模式（CONF-7）向公開的路線服務送出請求，以真實錨點送出的請求 NOT RUN（TI-CONF-LIVE-RUN，§12）。E2 第二階段的資料準備曾以同一個 `get_route` 對公開地標送出真實的路線請求（W-E2-ROUTE，`docs/governance/records/worklog/20261128-e2-route.md`），那是 E2 的資料準備，不是產品的執行；W-LIVE-2～4 在 Snapshot Mode 下只使用既有的路線快照（W-LIVE-2、3 是 B3 上的紀錄；§11）。Profile 管理中，介面上傳歷史 GPX、以內容去重複、行程清單接續編號與由上傳觸發的 Profile 更新已實作（以合成資料測試；`src/moto_copilot/history/`、`app/mtc_app/page.py` 的 `render_profile`，SPEC-ING）；衍生路段表的重建（`python -m moto_copilot.ingest`）、配速表的建立（`src/moto_copilot/pace/table.py`）與涵蓋度摘要（`app/mtc_app/backend.py` 的 `summary_from_store`）也已實作（以合成資料測試）。以真實 GPX 經介面上傳 NOT RUN；以私有 GPX 建立保存區只在 W-ING-SEED 執行一次（§9.7）。各項的依據見 §9.7。

Proposal 的原始架構圖（五個 Agent）保留在 [docs/figures/architecture.png](docs/figures/architecture.png) 供對照，**不代表 MVP**。

依作業規範的 ①–⑧ 模組：

| 編號 | 模組 | MVP 內容 |
| --- | --- | --- |
| ① | 使用者與情境 | 在台灣騎重機旅遊的騎士 |
| ② | 問題輸入 | Trip Planner 畫面：一個行程描述欄（起點、目的地或公路、來回或單向），加上日期、最早可出發時間、期限、出發油量的欄位；歷史 GPX 在介面的 Profile 區塊上傳 |
| ③ | Planner & Reasoning | 單一 Planner LLM 理解需求、把行程描述轉成結構化的路線請求、缺條件時追問、呼叫工具、組成計畫；獨立的 Validator 檢查每條規則、決定計畫狀態並排序候選計畫；沒有可用計畫時重新規劃（現況：第 08 行由 Planner 規劃的工具呼叫沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；見 §9.7） |
| ④ | 資料取得 | 自己的歷史 GPX、路線引擎的路線快照或目標 GPX、公路與地標詞彙表、氣象署、靜態加油站、路況情境檔（§5） |
| ⑤ | Analytics Engine | 路線解析、Profile 管理、配速與 ETA、天氣與日照、續航、路況事件：全部是確定性的 Python 工具 |
| ⑥ | Domain Knowledge | 最小知識庫，關鍵字檢索，回答附出處；公路與地標詞彙表 |
| ⑦ | 決策與建議 | 計畫狀態、出發時間、典型與保守抵達時間、路線摘要（主要道路名稱與里程）、加油安排、風險說明、UNKNOWN 項目 |
| ⑧ | 輸出與互動 | Trip Result 與 Validation & Replanning 畫面；逐條規則的狀態與資料來源以獨立區塊呈現。MVP+（`85a5c5a`）把它們放在寬版頁面右側的 Trip Result 區（兩個分頁），由 Presentation Module 以圖形呈現同一份結果 |

**①～⑧ 與架構圖元件的實作對照（現況（2026-12-13，程式基線 `85a5c5a`）；`src/` 的函式與類別在 `058b19e` 上以 `git grep` 核對，紀錄在 `docs/governance/records/worklog/issue-97.md`，`85a5c5a` 的 `src/` 與 `058b19e` 相同；`app/` 的函式與類別在 `85a5c5a` 上以 `git grep` 核對，紀錄在 `docs/governance/records/worklog/20261213-mvp-handover.md` 與 `docs/final/handover-evidence/`）。** 架構圖與上表是設計，圖沒有修改；本表寫出每一項在程式基線中由哪些檔案與函式實作，以及它的狀態。圖與實作不一致的地方寫在「說明」欄（「圖中的 X 目前由 Y 實作」）。架構圖的 `D`、`K`、`R`、`OUT` 本身就標著 ④、⑥、⑦、⑧，所以各與該編號同列。路徑都在 `src/moto_copilot/` 之下，`app/`、`experiments/` 開頭的除外。2026-11-28 以前逐列的 `檔案:行` 依據在 W-DOC-FINAL DOC-7 的 worklog（`docs/governance/records/worklog/issue-74.md`；2026-11-26 的版本在 `issue-44.md`）；各模組的現況彙整在 §9.7。

| 編號／架構圖元件 | 實作（檔案與函式） | 狀態 | 說明 |
| --- | --- | --- | --- |
| ①（`U`）使用者與情境 | 不是程式元件 | 不適用 | 使用者與問題見 §1 |
| ②（`Q`）問題輸入 | 表單欄位 `app/mtc_app/form.py`（`compose`）；`planner/form.py`（`PlanForm`、`check_form`）；送出前的輸入保護 `planner/guard.py`（`check_free_text`）；歷史 GPX 的上傳 `app/mtc_app/page.py`（`render_profile`）與 `app/mtc_app/backend.py`（`update_profile`）；折返位置 CLI `product/__main__.py`（`main`） | 表單、輸入保護、歷史 GPX 的上傳與折返位置 CLI：已實作（以合成資料測試；SPEC-PLN、SPEC-APP、SPEC-ING、SPEC-CONF） | 正式入口 `app/main.py` 不帶 `--config` 時按「規劃」只列出缺少的元件；以 `-- --config <設定檔路徑>` 啟動時可以規劃（§10）。示範入口 `app/demo.py` 是示範（模擬）：合成資料、腳本化的 Planner，不是實際執行。輸入保護是樣式比對，限制見 §12 |
| ③（子圖 `P`）Planner & Reasoning | 見 `PL`、`VA` 兩列；主程式 `planner/run.py`（`start_plan`、`continue_plan`） | 見 `PL`、`VA` 兩列 | 架構圖沒有畫主程式：主程式在 Planner 之外執行路線解析、候選評估與 Validator（設計原則 2），並把結果組成 PlanResult |
| `PL` Planner | 三個 LLM 步驟的介面 `planner/types.py`（`PlannerSteps`：UNDERSTAND、REPLAN、EXPLAIN）；以 Claude 實作的 `planner/llm/steps.py`（`LlmPlanner`）與 `planner/llm/transport.py`（`AnthropicTransport`，必須有 `planner/llm/budget.py` 的 `SpendAuthorization`）；正式入口的 Planner 由 `product/backend.py`（`load_backend`）在設定檔有 `planner`、而且 `ANTHROPIC_API_KEY` 存在時建立（`product/keys.py` 的 `load_api_key`） | 三個步驟：已實作（以合成資料測試，LLM 只以腳本化的 transport 測試）。現況（2026-12-13，程式基線 `85a5c5a`；`src/` 與 B4 相同）：以真實 API 執行過的都是 work item 的執行：技術檢查 W-PLN-LIVE-1（示範入口的 17 個合成案例）、E2 的 Pilot 與正式執行中的 A3，以及經正式入口的後端在 Snapshot Mode 下的規劃：W-LIVE-2（4 次）與 W-LIVE-3（4 次）在 B3（`9fefbb7`）上，W-LIVE-4（5 次）在 B4 上（§11）。Algorithm 1 第 08 行由 Planner 規劃的工具呼叫：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉（見 §9.7） | Planner 不規劃工具呼叫。第 08 行需要的暮光終、加油站、路況與規則 3 的輸入，在正式入口由主程式在路線解析之後以固定的順序建立（`planner/run.py` 的 `_bind_route_tools` 呼叫 `PlanContext.route_tools`，正式入口是 `product/route_tools.py` 的 `ProductRouteTools`），語言模型不選擇也不呼叫工具（§8 第 08 行）。示範入口與 E2 的 A3 照舊由呼叫者注入工具的輸出（`PlanContext` 的 `dusk`、`stations`、`road_events`、`rule3`）。示範入口的回覆是預先寫好的腳本（`app/mtc_demo/scripted.py`）；W-PLN-LIVE-1 的 `SpendAuthorization` 由技術檢查的腳本 `experiments/pln_live/live_check.py` 建立（`docs/governance/records/worklog/20261128-pln-live-run.md`） |
| `VA` Validator | `validator/rules.py`（`judge_rule1`、`judge_rule4`）、`validator/rule2.py`（`judge_rule2`）、`validator/rule3.py`（`judge_rule3`，規則 3 的範圍判定）、`validator/rule5.py`（`check_traceability`）、`validator/status.py`（`plan_status`、`rank_key`、`recommend`）；由主程式呼叫：`planner/evaluate.py`（`evaluate_round`）、`planner/assemble.py`（`rule5_gate`）。規則 3 的產品判定：`planner/rule3_provider.py`（`build_rule3_input` 建立 `Rule3Input`，其中呼叫 `validator/rule3.py` 的 `judge_rule3` 與 `validator/results.py` 的 `make_rule_result`）；逐段天氣與規則 3 結果的交叉核對：`planner/evaluate.py`（`_checked_weather`） | 已實作（以合成資料測試）。規則 3 的產品判定：已實作（以合成資料測試，SPEC-WX 的 WX-4）；正式入口由 `product/route_tools.py` 的 `ProductRouteTools` 以設定的預報快照與鄉鎮檔建立 `Rule3Input`（SPEC-CONF 的 CONF-3），E2 的程式由 `experiments/e2/runner.py` 的 `product_rule3_input` 建立。現況（2026-12-13，程式基線 `85a5c5a`；`src/` 與 B4 相同）：以當天取得的預報快照在正式入口的判定只在 W-LIVE-2～4 執行過（W-LIVE-2、3 是 B3 上的紀錄；§11） | `validator/` 不匯入 `planner`。規則 3 的結果由 `Rule3Input` 提供：正式入口在路線解析之後由 `ProductRouteTools` 建立；`new_context` 放入的佔位一被呼叫就丟出例外（fail closed，DD-CONF-11 (6)）。圖中 `VA` 的規則 3 目前由 `validator/` 以外的 `planner/rule3_provider.py` 組成：它是確定性的程式，不含 LLM，把預報快照與路段對應鄉鎮轉成各路段的降雨機率分類，再交給 `validator/` 的 `judge_rule3` 判定，結果以 `Rule3Input` 交給主程式。示範入口注入的是合成的規則 3 結果（`app/mtc_demo/fixtures.py` 的 `demo_rule3`）。架構圖「候選全部 INFEASIBLE：重新規劃」的箭頭是 `planner/replan.py` 的 `plan_rounds`（Algorithm 1 第 17～20 行）；「重試用盡：不可行報告」是 `planner/assemble.py` 的 `infeasibility_report` |
| ④（`D`）資料 | 歷史 GPX：`ingest/gpx.py`（`read_gpx`）、`ingest/segments.py`；路線快照：`routing/store.py`（`SnapshotStore`）；路線目錄：`routes/checkpoints.py`（`build_catalog`）；配速表：`pace/table.py`；歷史 GPX 保存區：`history/store.py`（`ProfileStore`）；詞彙表：`kb/vocabulary.py`（`load_vocabulary`）與 `kb/content/vocabulary-v1.json`，資料型別 `planner/profile.py`（`PlaceVocabulary`）；正式入口的設定檔、Rider Profile 檔與錨點檔：`product/config.py`（`load_config`）、`product/files.py`（`load_rider_profile`、`load_anchors`）；氣象署預報與日出日沒：`sources/cwa.py`（`CwaClient`）、`sources/forecast.py`（`parse_forecast`、`read_snapshot`）、`sources/dusk.py`（`parse_dusk_table`、`read_table`）；靜態加油站：`sources/stations.py`（`convert_cpc`、`load_snapshot`）與站點快照 `sources/snapshots/stations-cpc-20261128.json`；路況情境檔：`sources/road_events.py`（`parse_scenario`）；鄉鎮界線：`routes/boundary_import.py`（`convert_boundaries`）、`routes/towns.py`（`load_town_areas`） | 歷史 GPX、保存區、快照、路線目錄、配速表、詞彙表與正式入口設定檔的處理：已實作（以合成資料測試；SPEC-ING、SPEC-KB、SPEC-CONF）。預報快照、暮光終表、加油站快照、路況情境檔與鄉鎮界線檔的讀取與轉換：已實作（以合成資料測試；SPEC-SRC、SPEC-WX）。產品中預報與暮光終的即時取得：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉（§9.7） | 正式入口的預報與暮光終讀取設定檔指定的快照檔；預報快照要在規劃之前另外取得，產品本身不呼叫氣象署。現況（2026-12-13，程式基線 `85a5c5a`；`src/` 與 B4 相同）：以真實資料或真實請求執行過的都是 work item 的執行（技術檢查、資料準備、實驗或 W-LIVE-2～4），不是一般使用：氣象署的結構探測（W-SRC-PROBE、W-SRC-PROBE-2）、E2 的真實預報取得（W-E2-WX）與 W-LIVE-2～4 的預報與暮光終取得（W-LIVE-2、3 是 B3 上的紀錄）、中油加油站資料的下載（W-SRC-STATIONS）與轉換（快照在 git 中）、鄉鎮界線的下載（W-RTE-TOWN-FETCH）與轉換（轉換後的檔在 repo 之外）、E2 的地名查詢（W-E2-GEO）與路線請求（W-E2-ROUTE）、以私有 GPX 建立保存區（W-ING-SEED）、E1 Lite 與 E2 的正式執行（§11）。路況事件沒有真實來源，只有情境檔 |
| ⑤（子圖 `T`）Analytics Engine | 見 `T0`～`T4`、`PM` 各列 | 見各列 | 架構圖的雙向箭頭 `PL <--> T`：Planner 不呼叫工具，由主程式依固定的順序呼叫確定性的程式（正式入口在路線解析之後以 `ProductRouteTools` 建立輸入）；Planner 自己規劃工具呼叫的部分（第 08 行）沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉（§9.7） |
| `T0` 路線解析 | `routing/source.py`（`get_route`：路線引擎 `routing/valhalla.py`、採用條件與國道檢查 `routing/adoption.py`、快照 `routing/snapshot.py` 與 `routing/store.py`、目標 GPX `routing/target_gpx.py`）；傳輸層與節流 `routing/http_transport.py`；切段與檢查點 `routes/`（`build_catalog`）；正式的路線解析 `product/resolver.py`（`ProductResolver`、`GpxHolder`）；主程式的接線 `planner/run.py`（`_resolve` 呼叫 `PlanContext.resolve_route`） | 路線工具、接線與正式的路線解析：已實作（以合成資料測試；SPEC-R1、SPEC-RTE、SPEC-CONF 的 CONF-2、CONF-7）。`live` 模式以真實錨點送出的路線請求：NOT RUN（TI-CONF-LIVE-RUN） | 解析函式拋出例外、回傳與請求不符的路線時一律是 `routing_unavailable`。正式入口的地點必須在詞彙表與錨點檔中；錨點檔只有 D-23 的六個地標（TI-KB-ANCHOR，§12）。示範入口的解析函式只讀合成的快照與合成的目標 GPX，不連路線服務（`app/mtc_demo/fixtures.py` 的 `DemoResolver`）。E2 第二階段的資料準備以 `get_route` 對公開地標送出真實的請求（W-E2-ROUTE），那是 E2 的資料準備，不是產品的執行 |
| `T1` 配速與 ETA | `pace/table.py`（`build_pace_table`、`compute_eta`）；主程式經 `planner/evaluate.py`（`evaluate_round`、`guarded_eta`）呼叫，之前以 `routes/rebuild.py` 的 `check_category_scheme` 守門 | 已實作（以合成資料測試） | 保守估計 `ETA_safe` 不是百分位數（§6.1）。ETA 在真實行程上的誤差評估（E1 Lite）已在 2026-11-28 依凍結清單 `FM-20261120-01` 正式執行一次（W-E1-RUN），結果與它的範圍見 §11；這是實驗，不是產品的執行 |
| `T2` 天氣與日照 | 預報：`sources/cwa.py`（`CwaClient`：氣象署開放資料的 client）、`sources/forecast.py`（`parse_forecast`、`merge`、`pop_for`、`read_snapshot`）；暮光終：`sources/dusk.py`（`parse_dusk_table`、`read_table`、`dusk_for`）；路段對應鄉鎮：`routes/towns.py`（`load_town_areas`、`map_segments`），鄉鎮界線檔的轉換 `routes/boundary_import.py`（`convert_boundaries`）；逐段天氣：`planner/weather.py`（`segment_weather`；路線終點的暮光縣市 `dusk_county_names`、`dusk_for_route`）；規則 3 的提供者：`planner/rule3_provider.py`（`build_rule3_input`）；正式入口的綁定：`product/route_tools.py`（`ProductRouteTools`）；介面的逐段天氣：`app/mtc_app/results.py`（`render_weather`） | 資料工具、路段對應鄉鎮、逐段天氣、規則 3 的產品判定、正式入口的綁定與介面的逐段天氣：已實作（以合成資料測試；SPEC-SRC、SPEC-WX、SPEC-CONF 的 CONF-3、CONF-4）。產品中預報與暮光終的即時取得：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉（§9.7） | 正式入口的預報與暮光終讀取設定檔指定的快照檔；預報快照要在規劃之前另外取得（§10），產品本身不呼叫氣象署，快照取得之後發布的預報不會反映在計畫中（§12）。現況（2026-12-13，程式基線 `85a5c5a`；`src/` 與 B4 相同）：`CwaClient` 以真實授權碼使用過的都是 work item 的執行：氣象署的結構探測（W-SRC-PROBE、W-SRC-PROBE-2，技術檢查）、E2 的真實預報取得（W-E2-WX）、W-LIVE-2 的取得（B3 上的紀錄；兩次執行、共 6 個請求，第一次未被使用）、W-LIVE-3 的取得（B3 上的紀錄；3 個請求）與 W-LIVE-4 的取得（3 個請求；§11）。示範入口注入的是合成值。規則 1 的判定與規則 3 的範圍判定在 `VA` 列 |
| `T3` 加油站與油量 | `sources/fuel.py`（`compute_fuel_plan`：油量的逐段計算）；加油站快照的轉換與讀取 `sources/stations.py`（`convert_cpc`、`load_snapshot`、`read_snapshot`、`station_inputs`）與站點快照 `sources/snapshots/stations-cpc-20261128.json`；加油站投影到路線 `routes/checkpoints.py`（`build_catalog`）；正式入口：`product/components.py`（`load_components` 讀取追蹤中的站點快照）與 `product/route_tools.py`（`ProductRouteTools` 以 `station_inputs` 建立 `StationInputs`） | 油量計算、加油站快照、投影與正式入口的接線：已實作（以合成資料測試；SPEC-VAL、SPEC-SRC、SPEC-RTE、SPEC-CONF）。第一次規劃的加油安排：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉（§9.7） | 第一次規劃不安排加油：油量不足時規則 2 判定 FAIL，重新規劃（第 18 行）可以在有資料的加油站檢查點加入加油停留；行程描述中指定加油時不產生計畫（UN-7）。快照來自中油的資料集，資料集的更新日期是 2024-05-24，內容可能已過時，台塑的加油站不在其中（§9.7）。示範入口注入的是合成的加油站（`app/mtc_demo/fixtures.py` 的 `station_inputs`） |
| `T4` 路況事件 | 路況事件情境檔：`sources/road_events.py`（`parse_scenario`、`events_for`；沒有來源時 `no_source`）；正式入口：設定檔的 `road_events` 不是 null 時由 `product/components.py`（`load_components`）讀入，`product/route_tools.py`（`ProductRouteTools`）以 `events_for` 建立 `RoadEventsInput`；規則 4 由 `validator/rules.py` 的 `judge_rule4` 判定 | 情境檔的讀取與正式入口的接線：已實作（以合成資料測試；SPEC-SRC、SPEC-CONF）。真實的路況事件來源不在 MVP 內（§4.2） | 沒有事件來源時規則 4 是 UNKNOWN，不預設為 PASS（§4.2）；正式入口沒有設定情境檔時，計畫狀態最多是 `CONDITIONAL`（W-LIVE-2～4 的規則 4 都是 UNKNOWN，W-LIVE-2、3 是 B3 上的紀錄；§11）。圖中的「路況事件：情境檔，標示來源」目前由 `road_events.py` 實作 |
| `PM` Profile 管理 | 歷史 GPX 保存區：`history/store.py`（`ProfileStore`、`seed_store`）、`history/ledger.py`（`plan_merge`：以內容去重複與接續編號）、`history/reading.py`（`read_upload`）；保存區的建立 `history/__main__.py`（`python -m moto_copilot.history seed`）；衍生路段表的重建 `ingest/__main__.py`（`python -m moto_copilot.ingest`）；配速表 `pace/table.py`（`build_pace_table`、`create_pace_table`）；配速表分級改變時路線目錄的守門與重建 `routes/rebuild.py`（RI-1～RI-3）；介面的上傳與涵蓋度摘要 `app/mtc_app/page.py`（`render_profile`）、`app/mtc_app/backend.py`（`update_profile`、`summary_from_store`、`profile_summary_from`） | 上傳、合併、以內容去重複、接續編號、Profile 更新與涵蓋度摘要：已實作（以合成資料測試；SPEC-ING）。以私有 GPX 建立保存區：W-ING-SEED 執行一次（2026-12-04）。以真實 GPX 經介面上傳與更新：NOT RUN | 正式入口以設定檔的 `profile_store` 指定保存區（§10）；W-LIVE-2～4 都沒有按「更新 Profile」，也沒有上傳（W-LIVE-2、3 是 B3 上的紀錄；§11）。示範入口的涵蓋度摘要是示範（模擬）：由合成的配速資料算出 |
| ⑥（`K`）Domain Knowledge | 知識庫 `kb/store.py`（`load_kb`、`search`）與 KB-v1 `kb/content/kb-v1.json`；詞彙表 `kb/vocabulary.py`（`load_vocabulary`）與 VOCAB-v1 `kb/content/vocabulary-v1.json`；檢索的關鍵字 `planner/kb_query.py`（`query_terms`）；知識庫的附加規則 `planner/llm/explain_kb.py`（`_KB_RULES`）；說明的出處 `planner/assemble.py`（`rule5_gate`）；正式入口以設定檔的 `knowledge`、`vocabulary` 讀入（`product/components.py` 的 `load_components`）。E2 另有只供 E2 使用的詞彙檔 `experiments/e2/bank/E2-VOCAB-v1.json`，不是產品的詞彙表 | 知識庫、詞彙表與 EXPLAIN 的檢索：已實作（以合成資料測試；SPEC-KB）。附加規則的第六條（DD-KB-7 v1.1，§7）：已實作（以合成資料測試；SPEC-KB v1.1）。現況（2026-12-13，程式基線 `85a5c5a`；`src/` 與 B4 相同）：在 B4（DD-KB-7 v1.1）上的 W-LIVE-4 中，以程式呼叫後端的三次規劃，Planner 的說明都使用並引用了知識庫的條目（`citations`：S-E1 `KB-CWA-DUSK`、`KB-CWA-TERRAIN`，S-E2 `KB-CWA-DUSK`，S-E3 `KB-CWA-DUSK`、`KB-CWA-TERRAIN`；被引用的條目都在重算的檢索結果中）；正式入口的第二次規劃（S-F2）在畫面的「出處」下顯示 `KB-CWA-DUSK`，第一次規劃（S-F1）沒有出處（唯一的 UNKNOWN 是規則 4，KB-v1 沒有對應的條目，G-1）。B3（`9fefbb7`）上的紀錄：W-LIVE-2 的四次規劃，說明的 `citations` 都是空的，以相同的輸入重算其中三次的檢索，每次都取得三個條目；W-LIVE-3 以程式呼叫後端的三次規劃 `citations` 都是空的，正式入口的一次規劃畫面沒有「出處」（§11） | 架構圖的 `PL <--> K` 只在 EXPLAIN（第 23 行）實作：主程式以確定性的關鍵字檢索，把 0～3 筆摘要放進 EXPLAIN 的輸入；UNDERSTAND 與 REPLAN 不使用知識庫，第 01 行的 KB 輸入由詞彙表承載（DD-KB-8）。知識庫深度的缺口 G-1～G-4 見 §7 與 §12。E2 在沒有知識庫的情況下執行（D-36） |
| ⑦（`R`）決策與建議 | `planner/assemble.py`（`compose_template`、`infeasibility_report`、`plan_result`）；`plan/`（結果的 Schema，含 SPEC-WX 的 WX-3 加入的逐段天氣 `weather`；`validate_plan_response`、固定文字 `plan/texts.py`）；推薦的候選由 `validator/status.py` 的 `recommend` 決定 | 已實作（以合成資料測試） | 計畫狀態只由 Validator 決定（結果的 `status_origin` 是 `validator`），Planner 的文字不能改變它。替代方案是固定文字，不自動執行，標為沒有驗證 |
| ⑧（`OUT`）輸出與互動 | `app/mtc_app/page.py`（`render`：寬版的兩區版面，左側 Mission Input、右側 Trip Result；`render_outcome`）、`app/mtc_app/results.py`（`render_plan_result`、`render_weather`、`render_explanation`）、`app/mtc_app/session.py`（`render_clarification`：追問）；Presentation Module `app/mtc_app/visual.py`（`render_departure_clock`、`render_daylight_window`、`render_mission_validation`、`render_validation_matrix`、`render_idle_art`、`render_brand_logo`、`render_brand_strip`；都經由 `_show` 呼叫 `st.html`）；CLI 的輸出 `product/__main__.py`（`main`） | 頁面、逐段天氣、出處與 CLI：已實作（以合成資料測試）。Presentation Module：已實作（以合成資料測試；SPEC-APP v1.1，CR-02 MVP+，W-MVP-IMPL）。示範入口：示範（模擬）：合成資料、腳本化的 Planner，不是實際執行。正式入口：以 `--config` 啟動時可以規劃（§10）；以真實資料在介面上的表現只在 W-LIVE-2 的一次規劃、W-LIVE-3 的一次規劃（都是 B3 上的紀錄）與 W-LIVE-4 的兩次規劃（B4 上的紀錄，畫面是 B4 的介面）中執行過（§11）；MVP+ 上以正式入口實際規劃 NOT RUN | 架構圖「路線解析失敗：明確的錯誤」的箭頭由主程式 `planner/run.py` 產生（`route_error`），不由 LLM 產生（設計原則 6）。畫面在「出處」下顯示條目的標題與位置，不顯示出處網址或發布者（TI-CONF-CITE-DISPLAY）。路線來源是路線引擎時顯示 OpenStreetMap 的出處（DD-CONF-13）。Presentation Module 只讀 PlanResult 中已有的值（候選、規則結果、時間），以 Departure Clock、Daylight Window、Mission Validation 與 Validation Matrix 呈現；它不計算新的判定、不改寫任何判定（圖上的個數與刻度只由結果中已有的規則結果與時間排出），計畫狀態仍只由 Validator 決定。PG-2 的受限例外：`app/` 中只有 `visual.py` 呼叫 `st.html`（SPEC-APP v1.1 §14.2）。Validation Matrix 取代原本的 FAIL 統計表 |
| （不在架構圖）正式入口的設定 | `app/main.py`（`main`：`--config` 時以 `st.cache_resource` 保留 `load_backend` 的後端，沒有時是 `mtc_app/backend.py` 的 `ProductBackend`）；`product/backend.py`（`ConfiguredBackend`、`load_backend`）；`product/config.py`（`load_config`）；`product/components.py`（`load_components`、`Components`）；CLI `product/__main__.py`（`main`） | 已實作（以合成資料測試；SPEC-CONF）。`--config` 的形式已在 W-LIVE-4 實際執行（commit `12b30ad`，程式等於 `058b19e`；§10） | 架構圖沒有畫設定與組裝；它把設計中的資料來源（④）與工具（⑤）接到正式入口。改設定要重新啟動伺服器（§10、§12） |

**新模組在架構中的位置。** 2026-11-26 之後加入的程式在上面的架構圖中沒有自己的節點；它們的位置如下，狀態都在上表與 §9.7。

- `sources` 的 `cwa`、`forecast`、`dusk`：⑤ 的 `T2`（天氣與日照），處理 ④ 的氣象署預報與日出日沒；`stations`：`T3`，處理 ④ 的靜態加油站；`road_events`：`T4`，處理 ④ 的路況情境檔。
- `routes.towns`、`routes.boundary_import`：`T2` 中路段對應鄉鎮的部分（§4.2「預報的時段與鄉鎮」）；鄉鎮界線檔屬 ④ 的資料。
- `planner.weather`、`planner.rule3_provider`：`T2` 的逐段天氣與 `VA` 的規則 3（上表）。它們在 `planner` 套件中，但都是確定性的程式，不含 LLM，不屬於圖中的 Planner `PL`；`planner.llm` 不匯入 `planner.rule3_provider`。
- `history`：`PM`（Profile 管理）與 ④ 的歷史 GPX；`kb`：⑥ 的知識庫與詞彙表；`planner.kb_query`：⑥ 的檢索關鍵字（確定性，不含 LLM）。
- `product`：正式入口的設定與組裝（上表最後一列）；`product.resolver` 屬 `T0`，`product.route_tools` 屬 `T2`～`T4` 與 `VA` 的規則 3。它們都是確定性的程式，不含 LLM。
- `experiments/e2/`：不是架構圖的元件，是 E2（§6.3）的實驗程式。A3 以 `planner/run.py` 的 `start_plan` 執行整個產品流程（③ 到 ⑦），輸入只取自凍結的檔案；A1、A2 是只用語言模型的對照組（`experiments/e2/groups.py` 的 `run_a1`、`run_a2`）；Oracle、指標與報告在產品之外。已實作（以合成資料測試；SPEC-E2）。現況（2026-12-05，程式基線 `058b19e`）：`experiments/e2/` 的程式自第二階段凍結（`73a6bfc`）起沒有修改，第一、二階段都已凍結（第二階段的凍結清單是 `E2FM-20261129-01`）；Pilot 已執行一次（不是 E2 的結果），正式 E2 已在 2026-12-03 執行一次，結果見 §11；E2 只用 R1～R3（D-31），在沒有知識庫的情況下執行（D-36）。
- `experiments/e2_data/`：E2 凍結資料的組裝（`build_data.py`，以 ⑤ 的資料工具產生 E2 的輸入）與鄉鎮的獨立腳本（`town_oracle.py`，不匯入 `sources`、`routes`）；不在產品的流程中。已實作（以合成資料測試，Lightweight，audit PASS）。現況（2026-12-05，程式基線 `058b19e`）：已對真實的檔執行（W-E2-TOWN-RUN、W-E2-DATA-RUN；凍結資料在 repo 之外；§9.7）。

**課程架構圖的 ①～⑩ 與本文件 ①～⑧ 的對照。** 課程的建議架構圖（`docs/requirement/期未計劃-架構圖建議.png`，老師的教材，只在本機、不進版控）以 ①～⑩ 編號；本文件依 `docs/requirement/requirements_proposal.txt` 的 ①～⑧ 編號。下表只對照兩套編號，不表示課程圖中的每一項都在 MVP 內；範圍以 §2.3 為準。

| 課程圖 | 本文件 | 說明 |
| --- | --- | --- |
| ① 使用者與應用情境 | ① 使用者與情境 | 本專題的使用者是騎重機旅遊的騎士（§1） |
| ② 問題輸入與互動介面 | ② 問題輸入 | 本專題的輸入是 Streamlit 頁面上的行程描述與表單 |
| ③ 領域資料分析代理人（3-1～3-6） | ③ Planner & Reasoning；⑦ 決策與建議 | 3-1～3-6（Understand、Plan & Reason、Data Acquisition、Analyze、Generate、Interact）的對應見 §4.3 的課程 Workflow 表；⑦ 是 3-5 Generate 的產出 |
| ④ 代理人六大能力 | 沒有對應的模組編號 | 六大能力的對應見 §4.3 末段 |
| ⑤ 資料來源與工具層（5-1～5-5） | ④ 資料取得；⑥ Domain Knowledge；⑤ Analytics Engine | 5-1～5-3 的資料對應 ④（§5）；5-4 知識庫對應 ⑥（§7）；5-5 分析工具對應 ⑤ 的確定性工具 |
| ⑥ 分析引擎 | ⑤ Analytics Engine | 配速、ETA、油量與規則的計算（§4.1、§6.1） |
| ⑦ 輸出與互動呈現 | ⑧ 輸出與互動 | ⑦ 決策與建議的內容在這裡呈現 |
| ⑧ 領域應用範例 | 沒有對應的模組 | 本專題本身是一個領域應用（§1） |
| ⑨ 實作難度與學習路徑（Level 1～3） | 沒有對應的模組 | 本專題的範圍對應的 Level 見 §2.4 |
| ⑩ 課程成果與評量 | 沒有對應的模組 | 課程的評量面向，不是系統元件；本文件不對它作自評 |

設計原則：

1. LLM 負責理解、規劃與解釋；所有數字由確定性工具計算。
2. Validator 與 Planner 分離：Validator 是不含 LLM 的 Python 程式，由主程式在 Planner 之外執行，Planner 不能略過或改寫它的結果。
3. 資料不足時回報 UNKNOWN，不補值（NFR4）。
4. 模擬資料與真實資料分開標示（NFR5）。
5. Validator 的三值狀態與來源證據是介面的核心資訊，以獨立區塊呈現，不藏在對話文字裡（§9.6）。
6. 路線只由確定性的路線工具產生，LLM 不產生也不修改路線。路線引擎失敗時回報明確的錯誤，一般模式不會因此自動改用已失效的路線快照；Snapshot Mode 只讀已保存、驗證過的快照（CR-01 D2）。

### 3.1 Flowchart（由 Algorithm 1 推得）

下圖由 §8 的 Algorithm 1 直接推得，每個節點標出它的行號（L01～L26）。依作業規範，它呈現 Input → Processing → AI/Analytics → Decision → Output，並標出 Human Interaction（第 02 行的追問）、Loop（第 07～20 行的重新規劃，最多 2 次）與 Exception（第 04、16、25 行的明確錯誤）。不屬 Algorithm 1 的節點只有送出前的檢查：行程描述的輸入保護（§4.1 的送出前檢查）與出發油量等表單欄位的檢查（§8 說明的「出發油量是必填：沒有提供時不進入規劃」）；兩者已實作（以合成資料測試；`src/moto_copilot/planner/guard.py` 與 `planner/form.py`）。

這張圖是設計，沒有修改。現況（2026-12-13，程式基線 `85a5c5a`；`src/` 與 B4 相同，MVP+ 只改了呈現層，流程沒有變）：各行的實作狀態見 §8 的「Algorithm 1 行號與實作的對照」。圖中的 L08（Planner 的工具呼叫）：Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成。正式入口在路線解析之後由主程式以固定的順序建立 L08 需要的輸入，見 §9.7。L01、L18、L23 的 LLM 步驟以腳本化的 transport 測試；以真實 API 執行過的是技術檢查 W-PLN-LIVE-1、E2 的 Pilot 與正式執行中的 A3，以及 W-LIVE-2～4 經正式入口的後端的規劃（W-LIVE-2、3 是 B3 上的紀錄；都是 work item 的執行，§11）。實作中另有幾種不屬 Algorithm 1 分支的結果（UNDERSTAND 失敗、行程描述指定加油、追問之後休息仍對應不到、路線目錄無法建立），寫在同一張對照表，沒有畫在圖中。Mermaid 在 GitHub 上的實際顯示 NOT VERIFIED（語法只以閱讀檢查）。

```mermaid
flowchart TB
    IN["Input：行程描述、表單欄位、Rider Profile、詞彙表、配速表<br/>（Algorithm 1 的 Input）"] --> FC{"送出前的檢查：行程描述的輸入保護、表單欄位<br/>（不屬 Algorithm 1；§4.1、§8 說明）"}
    FC -- 有錯誤 --> FE["回到表單，列出錯誤<br/>不呼叫 Planner"]
    FC -- 通過 --> L01["L01 PLANNER_UNDERSTAND（LLM）<br/>路線請求、休息需求、加油策略"]
    L01 --> L02{"L02 AMBIGUOUS(ctx) 不是空集合？"}
    L02 -- 是 --> ASK["L02 ASK_RIDER：一輪追問<br/>Human Interaction"]
    ASK -- 騎士回覆後 --> L03
    L02 -- 否 --> L03["L03 RESOLVE_ROUTE（不含 LLM）<br/>路線引擎、快照、國道檢查，或目標 GPX"]
    L03 --> L04{"L04 路線是錯誤？"}
    L04 -- 是 --> RERR["L04 ROUTE_ERROR：明確的錯誤<br/>Exception"]
    L04 -- 否 --> L05["L05–L06 候選出發時間（每 15 分鐘）<br/>replans ← 0、best ← ∅、V_all ← ∅"]
    L05 --> L08["L07–L08 迴圈：PLANNER_ACQUIRE（LLM）<br/>預報、暮光終、加油站與路況"]
    L08 --> L09["L09–L15 每個候選都評估，不分批<br/>ETA、填入計畫、規則 1–4、計畫狀態、RANK"]
    L09 --> L16{"L16 評估失敗或中止？"}
    L16 -- 是 --> EFAIL["L16 EVALUATION_FAILED<br/>Exception：不宣稱最晚的可行出發時間"]
    L16 -- 否 --> L17{"L17 best 不是空的，<br/>或已重新規劃 2 次？"}
    L17 -- 否 --> L18["L18 PLANNER_REPLAN（LLM）<br/>只調整休息與加油安排"]
    L18 --> L19{"L19 新安排不合法，<br/>或沒有實質差異？"}
    L19 -- 否 --> L20["L20 ctx ← next；replans ← replans + 1<br/>Loop：最多 2 次"]
    L20 --> L08
    L19 -- 是 --> L21{"L21 best 是空的？"}
    L17 -- 是 --> L21
    L21 -- 是 --> INF["L21 INFEASIBILITY_REPORT<br/>原因與替代方案，不是建議"]
    L21 -- 否 --> L22["L22 TEMPLATE：由結構化欄位組成的固定模板"]
    L22 --> L23["L23 PLANNER_EXPLAIN（LLM）：附出處的說明"]
    L23 --> L24{"L24 說明通過規則 5？"}
    L24 -- 是 --> ATT["L24 附加在模板之後"]
    L24 -- 否 --> DROP["L24 不附加，也不重新產生"]
    ATT --> L25{"L25 最終輸出通過規則 5？"}
    DROP --> L25
    L25 -- 否 --> OVE["L25 OUTPUT_VALIDATION_ERROR<br/>Exception：不顯示計畫狀態，不重新搜尋"]
    L25 -- 是 --> L26["L26 RENDER：計畫狀態、各規則結果<br/>CONDITIONAL 列出每一條 UNKNOWN 規則"]
```

## 4. Components

### 4.1 Planner、工具與 Validator

Proposal 的五個 Agent 在 MVP 收斂為一個 LLM 與一組確定性元件。原本由「配速、天氣、路況與補給」三個 Agent 負責的工作改成工具，原本的驗證 Agent 改成 Validator。

| 元件 | 類型 | 輸入 | 輸出 |
| --- | --- | --- | --- |
| Planner | LLM（唯一的 LLM） | 使用者問題、騎士設定檔、工具輸出、Validator 結果 | 追問、結構化的路線請求、工具呼叫、結構化的休息與加油安排、說明文字。計畫中的數值由主程式從工具輸出填入，不由 Planner 填寫（現況：第 08 行由 Planner 規劃的工具呼叫沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；見 §9.7） |
| 路線工具 | 確定性 | 結構化的路線請求（起點或出發錨點、途經點、`trip_type`），或目標 GPX 的檔案路徑 | 驗證過的路線快照（`snapshot_id`）與切段後的路線，或明確的錯誤 |
| 配速與 ETA 工具 | 確定性 | 路線、出發時間、配速表、休息時間 | 各段典型時間、各點典型與保守抵達時間 |
| 天氣工具 | 確定性 | 各段位置與抵達時段 | 該時段的氣象署預報，或 UNKNOWN |
| 日照工具 | 確定性 | 路線所在地、日期 | 民用暮光終，或 UNKNOWN |
| 加油站與油量工具 | 確定性 | 路線、典型與保守抵達時間、Rider Profile、騎士當次的出發油量 | 沿線加油站與營業時間、各路段油耗、抵達各站前的剩餘油量、補油後的續航；資料缺漏處為 UNKNOWN |
| 路況事件工具 | 確定性 | 路線、日期 | 事件清單（每筆帶來源標記），沒有事件來源時為 UNKNOWN |
| 知識庫檢索 | 確定性 | 查詢字串 | 段落與出處 |
| Validator | 確定性，不含 LLM | 結構化計畫、工具輸出 | 規則 1–5 各自的 PASS／FAIL／UNKNOWN 與理由、計畫狀態 |

現況（2026-12-05，程式基線 `058b19e`）：路線工具、配速與 ETA 工具、油量的計算與 Validator 已實作（以合成資料測試）。天氣工具與日照工具的資料部分已實作（以合成資料測試）：氣象署預報快照的解析與降雨機率的查詢、民用暮光終表（`src/moto_copilot/sources/forecast.py`、`dusk.py`，SPEC-SRC）、逐段天氣（`src/moto_copilot/planner/weather.py`，SPEC-WX 的 WX-4）；加油站快照的轉換（`sources/stations.py`）與路況事件的情境檔（`sources/road_events.py`）也已實作（以合成資料測試，SPEC-SRC）。正式入口在路線解析之後由主程式以固定的順序建立這些工具的輸入（`src/moto_copilot/product/route_tools.py` 的 `ProductRouteTools`，SPEC-CONF），預報與暮光終讀取設定檔指定的快照檔。Planner 不規劃工具呼叫：Algorithm 1 第 08 行的工具呼叫沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉（見 §9.7）。知識庫的檢索由主程式在 EXPLAIN 之前執行（`src/moto_copilot/kb/`、`planner/kb_query.py`，SPEC-KB）。Planner 的三個 LLM 步驟以腳本化的 transport 測試；以真實 API 執行過的都是 work item 的執行：技術檢查 W-PLN-LIVE-1（示範入口的 17 個合成案例，`docs/governance/records/worklog/20261128-pln-live-run.md`）、E2 的 Pilot 與正式執行中的 A3（`docs/governance/records/worklog/20261203-e2-pilot.md`、`20261203-e2-run.md`），以及 W-LIVE-2～4 經正式入口的後端的規劃（W-LIVE-2、3 是 B3 上的紀錄；`docs/governance/records/worklog/20261204-live2.md`、`20261205-live3.md`、`20261205-live4.md`，§11）。各元件的位置、狀態與依據見 §9.7。

**路線工具（CR-01；已實作（以合成資料測試），產品中的真實路線請求 NOT RUN，見 §9.7）。** 路線請求的 `trip_type` 是 `one_way`（單向）或 `round_trip`（來回：同一組起訖與途經點的去程與回程）。路線的來源以 `route_source` 標示：`routing`（路線引擎）、`target_gpx`（只讀幾何的目標 GPX）或 `trip`（由騎過的行程裁切，只用於 fixture）。路線引擎的結果存成路線快照（§5）：來回行程是一個快照、兩個方向，去程與回程各送一次請求，不反轉去程的折線；引擎回傳的回程不保證和去程走同一條道路。**路線快照不可變**（2026-11-15 裁決；Q-3 第 1 項的裁決）：快照由正規化後的內容產生代號，寫入之後不修改，程式也不刪除。重新取得後內容完全相同就沿用既有的檔案；內容不同就存成新的快照、新的代號，不覆寫任何既有的快照（§5）。E2 與 Demo 凍結的快照因此不會被覆寫。一般模式下，同一個請求的快照在 30 天內重用，不再呼叫引擎；超過 30 天或國道檢查的方法改過時重新取得，舊檔原樣保留。採用條件（每個方向都要成立，沒有例外）：回應沒有警告；國道檢查（`freeway_check`）通過；起點、終點與送給引擎的每一個中間位置（指定的途經點與公路的進入端）到路線的偏移都不超過 200 m，而且中間位置在路線上依請求的順序出現。國道檢查要所有訊號都一致顯示沒有國道才通過：道路等級、道路名稱、轉向指示，以及引擎自己回報的 `has_highway`。任何一項顯示有國道，或訊號互相矛盾（例如 `has_highway` 是 true 而道路屬性查不到國道），都不採用（fail closed）；無法驗證時也不採用。結果有三種：通過；有任何國道的訊號（任一方向）時回報 `highway_in_route`，優先於其他原因；沒有國道的訊號但無法驗證、回應有警告或偏移超過門檻時回報 `routing_unavailable`。無法驗證時不產生 `freeway_check` 的值，也不存快照。這項檢查和路線用的是同一個路線引擎與同一份開放圖資。P-1 的裁決原文稱它「獨立的國道檢查」（§13.5）；「獨立」只表示它不依賴路線參數（偏好）與引擎的單一旗標。本文件其他地方一律稱「國道檢查」。它**不是**道路主管機關資料的獨立驗證，文件、介面與報告都不得這樣宣稱（§12）。路線參數已裁決（§13.5 P-1）：採 `use_highways: 0`，不送出硬性排除，回應出現任何警告就不採用。這個設定是偏好，不是保證，而且可能連快速公路也避開，平面轉場較慢（§12）；路線是否採用由國道檢查決定，不由這個偏好決定。**LLM 不產生也不修改路線**：Planner 只提出路線請求；路線引擎失敗或檢查沒通過時，系統回報明確的錯誤，一般模式不會因此改用已失效的路線快照；Snapshot Mode 只讀已保存、驗證過的快照，而且只用國道檢查的方法和現行相同的快照（SPEC-001 7.11）。Snapshot Mode 分兩種（2026-11-15，Q-3 第 6 項的裁決）：一般的 Snapshot Mode 用最近而且相容的已保存快照；執行時指定了凍結清單（E2 的 Runner 與凍結的 Demo）就是嚴格模式，只採用清單指定的 `snapshot_id` 並核對檔案的 SHA-256，凍結清單沒有對應的項目、檔案不存在或雜湊不符時停止，不回退到其他快照。對路線服務的請求只使用公開地標；起點在住家附近時，改用出發錨點（代替住家作為起點的公開地標）。行程描述是騎士自己輸入的文字，會送給語言模型（NFR2）。送出前先在本機檢查：出現門牌或座標的寫法時不送出，請騎士改寫（SPEC-001 7.12，草案）。這個檢查只能擋下常見的寫法，產品不宣稱行程描述一定不含私人地址（§12）。這項檢查已實作（以合成資料測試；`src/moto_copilot/planner/guard.py`，SPEC-PLN 的 PLN-1）：送出前以樣式比對擋下門牌與座標的常見寫法，限制見 §12。目標路線 GPX 不由幾何推定行程型態；騎士沒有指定時系統追問。它只有在兩個條件都成立時才算來回行程（2026-11-15 裁決）：騎士明確指定來回，而且 GPX 本身回到起點（終點和起點相距不超過 200 m）。只指定折返點不足以證明有回程（修正 E 的原文）。折返點依 Q-3 第 2 項的裁決（2026-11-15）：只有軌跡明確去回同路時，才自動取離起點直線距離最遠的軌跡點為折返點；環狀、8 字形等有歧義的軌跡不自動推定，騎士可以指定折返位置（距起點的公里數），沒有指定或無法確認時回報 `target_gpx_not_round_trip`。自動辨識的門檻（50 m／100 m／90%）是 MVP 的保守啟發式門檻，沒有以真實資料驗證過，文件與報告都不得宣稱它經過驗證；辨識不明確時交給騎士指定，不默默猜測。騎士明確指定的合法折返位置優先於自動判定。折返位置以距起點的公里數輸入，先由 CLI 支援（現況（2026-12-05，程式基線 `058b19e`）：已實作（以合成資料測試）：`python -m moto_copilot.product plan` 的 `--turnaround-km`（`src/moto_copilot/product/__main__.py`，SPEC-CONF 的 CONF-6，W-TGPX-TURN），只用 Snapshot Mode，用法與 exit code 見 §10；介面仍傳入 `None`（`app/mtc_app/form.py`）。2026-11-26 的紀錄：`decision-20261127-issue45-qda.md` 的 R-45-DOC4-2）；介面上選填的折返欄位是 Should，不是第一張 Streamlit Ticket（UI-0）的 Must（2026-11-15 的裁決；§13.5）。路線在折返點切開，去程與回程分開切段。騎士指定來回而 GPX 沒有回到起點時，同樣回報 `target_gpx_not_round_trip`。系統不反轉軌跡，也不補造回程（SPEC-001 7.11）。

騎士設定檔（Rider Profile）是靜態檔案：車型、油箱容量、平均油耗、安全保留油量（暫定為油箱容量的 20%，可在設定檔調整）、出發錨點、預設休息、預設的期限（§4.2）。預設休息會排入計畫，騎士當次可以另外指定。騎士當次明確要求的休息排不進這條路線時，必須由確定性的程式回報，不靠語言模型自己發現；沒有把指定的休息納入 ETA 的計畫，不得作為已滿足條件的有效計畫（2026-11-15，O-2 的裁決）。做法已依 Q-1 的裁決定案（2026-11-15，有條件批准）：Planner 先把每一段休息轉成休息需求（地點、長度、原文、來源）；可以對應的地點是這次指定的途經點與來回行程的折返點；對應不到時由主程式以追問回報，追問之後仍然對應不到時不產生計畫；路線採用之後由主程式對到檢查點並計入 ETA；重新規劃不得移除、搬移或縮短這些休息；不做關鍵詞猜測。其中「以追問回報、追問之後由表單的檢查擋下」是 lead 依 Q-1 的裁決寫定的做法。把行程描述轉成休息需求是語言模型的工作，系統不保證它的正確率（§12）。規則的定義處是 SPEC-001 4.1；摘要見 §5 的路線模組規則。FR2 的「Profile 更新」指的是由歷史 GPX 重建個人配速表與涵蓋度摘要，設定檔的這些欄位不會因此改變。出發油量不放在設定檔，騎士每次規劃時必須明確提供，以油箱的百分比（0–100%）輸入，由工具依油箱容量換算成公升。所有油量與續航的計算都由工具執行，Planner 不自行估算。MVP 不做 Proposal 的跨 Session「騎士記憶」（PD-3 定案）。現況（2026-12-05，程式基線 `058b19e`）：Rider Profile 的資料型別（`src/moto_copilot/planner/profile.py`）、休息需求的對應與排入（`src/moto_copilot/planner/breaks.py`）與出發油量的表單檢查（`src/moto_copilot/planner/form.py`）已實作（以合成資料測試，SPEC-PLN）；Rider Profile 檔的格式與讀取也已實作（以合成資料測試；`src/moto_copilot/product/files.py` 的 `load_rider_profile`，SPEC-CONF 的 CONF-1），檔案的路徑由正式入口的設定檔指定（§10）。

### 4.2 驗證規則

現況（2026-12-05，程式基線 `058b19e`）：規則 1、2、4、5、計畫狀態與候選排序、規則 3 的範圍判定已實作（以合成資料測試；`src/moto_copilot/validator/`，SPEC-B1 的 #8 與 SPEC-VAL）。規則 3 的產品判定（由預報與鄉鎮對應得到各路段的降雨機率分類）也已實作（以合成資料測試；`src/moto_copilot/planner/rule3_provider.py`、`planner/weather.py`、`routes/towns.py`，SPEC-WX，phase-accepted 2026-11-28，`docs/governance/records/decisions/decision-20261128-spec-wx-phase-acceptance.md`）；正式入口以設定的預報快照與鄉鎮檔建立規則 3 的輸入（`src/moto_copilot/product/route_tools.py`，SPEC-CONF），介面顯示逐段的降雨機率（`app/mtc_app/results.py` 的 `render_weather`）。真實的預報只在 work item 中取得：氣象署的結構探測（W-SRC-PROBE、W-SRC-PROBE-2）、E2 的真實預報取得（W-E2-WX，2026-11-29）與 W-LIVE-2～4（當天取得的快照；W-LIVE-2、3 是 B3 上的紀錄；§11）。路況事件只有情境檔，沒有真實的事件來源；正式入口沒有設定情境檔時規則 4 是 UNKNOWN，計畫狀態最多是 `CONDITIONAL`（W-LIVE-2～4 即是如此）。本節的規則定義不因此改變。

符號：`ETA_typ` 是典型抵達時間，`ETA_safe` 是加上安全餘裕後的保守抵達時間（定義見 §6.1）。`ETA_safe` 取代 Proposal 的 P90 抵達時刻，它是保守估計，不是分位數。

期限：期限欄位的語意不變，是路線終點的保守估計對期限。來回行程（`trip_type` 為 `round_trip`）的路線終點就是出發點，介面顯示為「最晚回到出發點時間」；單向行程（`one_way`）顯示為「最晚抵達終點時間」。本文件其他地方寫「最晚抵達終點時間」時，指的是同一個欄位。期限對的是路線終點，不是住家：起點是出發錨點時，從錨點回到家的時間不在計畫內，騎士要自行加上。

| 規則 | PASS 條件 | UNKNOWN 條件 |
| --- | --- | --- |
| 1 日照 | 路線終點的 `ETA_safe` ≤ min（民用暮光終, 最晚抵達終點時間）。來回行程的路線終點是出發點，所以檢查的是回到出發點的時間 | 取不到暮光終資料，而且保守估計沒有超過最晚抵達終點時間。保守估計已經超過最晚抵達終點時間時是 FAIL，不是 UNKNOWN |
| 2 油量 | 從出發油量逐段扣除油耗後，每個檢查點的剩餘油量都不低於安全保留油量；抵達計畫加油站的時段 [`ETA_typ`, `ETA_safe`] 在營業時間內；補油後足以抵達下一個補給點或終點（細節見下） | 缺油箱容量、平均油耗或該站的營業時間（出發油量是必填，缺少時不進入規劃） |
| 3 天氣（專題自訂策略） | 檢查範圍內每個路段都有降雨機率，而且都不是高降雨機率路段（抵達時段 [`ETA_typ`, `ETA_safe`] 內任一預報時段的 PoP ≥ 70%，定義見下）。單向行程的範圍是路線最後 20% 的距離；來回行程的範圍是折返點之後的所有路段，也就是整段回程（2026-11-15 裁決，方案 A，見下） | 範圍內沒有高降雨機率路段，但至少一個路段沒有降雨機率：取不到預報、路段對不到鄉鎮、抵達時段超出預報的涵蓋區間，或抵達時間無法估計。範圍內有高降雨機率路段時是 FAIL，不是 UNKNOWN |
| 4 路況 | 路線上沒有封閉或管制事件 | 沒有可用的事件來源；**不得預設為 PASS** |
| 5 可追溯 | 計畫的數值欄位由主程式從工具輸出填入；Planner 說明文字中的每個數字也都出現在工具輸出中（2026-11-26 的現況註記：程式以樣式比對實作這條定義，涵蓋 ASCII 數字、列出的單位與道路寫法，不檢查不加單位的中文數字與以文字寫出的數；PASS 不表示說明中的所有數字都已驗證；其他界線見 §12「規則 5 只比對樣式」。來源：`docs/governance/records/decisions/decision-20261121-issue32-qda.md` 第 4.2 節的 R-32-DOC-1） | 不適用（只有 PASS／FAIL） |

**計畫狀態（PD-1 定案）。** 由 Validator 依規則結果決定，Planner 不能改寫。

| 計畫狀態 | 條件 | 能否作為建議 |
| --- | --- | --- |
| `FEASIBLE` | 所有規則 PASS | 可以 |
| `CONDITIONAL` | 沒有 FAIL，至少一條 UNKNOWN | 可以，但必須逐條列出 UNKNOWN 的規則與騎士要自行確認的事項 |
| `INFEASIBLE` | 至少一條 FAIL | 不可以，只用來說明原因與替代方案 |

候選計畫的排序：先比狀態，`FEASIBLE` 優先於 `CONDITIONAL`；狀態相同時選出發時間最晚的候選（§8）。候選只要不是 `INFEASIBLE`，它的保守估計就已經在期限內。計畫狀態由規則 1–4 逐候選判定。規則 5 是最終輸出的強制關卡，CR-01 改為固定模板優先：輸出先用由結構化欄位組裝的固定模板；Planner 的說明文字通過規則 5 才附加，沒通過就不顯示，也不重新產生。最終輸出仍要通過規則 5 的檢查，通過之後計畫才維持規則 1–4 決定的狀態；沒通過時回報輸出驗證錯誤，不顯示計畫狀態（§8）。候選一律完整評估，不分批，也沒有另外的搜尋狀態；評估失敗或中止時，輸出不得宣稱有最晚的可行出發時間（§8）。`INFEASIBLE` 的候選不參與排序。沒有 `FEASIBLE` 但有 `CONDITIONAL` 時，提供條件式計畫；全部 `INFEASIBLE` 時回報原因與替代方案。不可行報告列出各規則的 FAIL 統計與一個代表性失敗候選：取 FAIL 規則數最少的，相同時取出發時間最晚的。它一律標示為不是建議（CR-01 簡化，取代 G1 簽核時的兩種名稱與選法）。這個選法是本文件依「簡化代表候選」的裁決自己定的，待專題負責人確認（§13.5）。

MVP 沒有即時路況來源，所以真實日期的規劃在規則 4 上是 UNKNOWN，計畫狀態最多是 `CONDITIONAL`。這是刻意的設計結果，不是缺陷：系統不知道有沒有封路時不能說可行。騎士自行確認路況不會把 UNKNOWN 改為 PASS；介面把它列為出發前要確認的事項。

**規則 2 的油量檢查。** 不預設滿油。

1. 出發油量是必填，由騎士當次以油箱的百分比（0–100%）明確提供，由工具依 Rider Profile 的油箱容量換算成公升；沒有提供時 Planner 追問（2026-11-26 的現況註記：依 SPEC-001 4.2 與 SPEC-PLN 的 FM-2，缺出發油量時由表單的檢查擋下，顯示欄位錯誤，不經 Planner 追問；必填、不進入規劃、不以滿油代替的前提不變。來源：`docs/spec/SPEC-001-plan-schema.md` 4.2；`src/moto_copilot/planner/run.py` 的 `start_plan` 所呼叫的 `check_form`），不進入規劃，也不以滿油代替。油箱容量、平均油耗與安全保留油量來自 Rider Profile；安全保留油量暫定為油箱容量的 20%，可在設定檔調整。
2. 各路段油耗 = 路段距離 × 平均油耗。從出發油量逐段扣除，得到抵達每個計畫加油站前與抵達終點時的剩餘油量；這些位置稱為檢查點。
3. 只有在計畫明確安排在該站加滿，且該站可用（有營業時間資料，抵達時段在營業時間內）時，補油後的油量才以滿油計算，再繼續逐段扣除到下一個補給點或終點。其他情況油量不重置。
4. PASS：每個檢查點的剩餘油量 ≥ 安全保留油量，且抵達各計畫加油站的時段都在營業時間內。
5. FAIL：任一檢查點的剩餘油量低於安全保留油量，或抵達時段有任何部分落在營業時間外。
6. UNKNOWN：缺油箱容量、平均油耗，或計畫加油站沒有營業時間資料。不以預設值代替；該站之後的剩餘油量取決於能否補油，不報告為確定的數值。
7. 以上計算全部由油量工具執行，Planner 不自行估算油量或續航。E2 的 A1 是沒有工具的對照組，不適用這一條。

**規則 3 的高降雨機率提醒（PD-4 定案，專題自訂策略）。** MVP 只使用氣象署預報的降雨機率（PoP）。

| PoP | 自訂顯示分類 | 對規則 3 的作用 |
| --- | --- | --- |
| 0–39% | 低降雨機率 | 無 |
| 40–69% | 中降雨機率 | 無，只顯示 |
| 70–100% | 高降雨機率提醒 | 該路段標為高降雨機率路段 |

- 門檻（PoP ≥ 70%）與三段分類都是**本專題自訂的暫行設定**，沒有經過驗證，不是氣象署的分類。
- PoP 是降雨的機率，**不代表降雨強度**，也**不等於氣象署的大雨或豪雨特報**。介面、報告與簡報一律稱為「高降雨機率提醒」，不得寫成警特報或大雨預報。
- 規則 3 沿用原先的保守做法：高降雨機率路段若位於路線最後 20% 的範圍，結果為 FAIL。這個範圍以路線的累計距離計算，不依路段數；跨入這個範圍的路段也算在內。這是專題自訂的保守策略，不是官方的天氣安全標準。CR-01 之後，這個定義只適用於單向行程。
- **來回行程的範圍（2026-11-15 裁決，方案 A；CR-01 D3）。** 來回行程檢查折返點之後的所有路段，也就是整段回程；單向行程維持路線最後 20%。兩種行程的判定相同，只有範圍不同：範圍內有任何一個高降雨機率路段是 FAIL；範圍內沒有高降雨機率路段、但至少一個路段沒有降雨機率時是 UNKNOWN；範圍內每個路段都有降雨機率，而且都不是高降雨機率路段時是 PASS。範圍以外的路段只顯示，不影響結果。目標 GPX 的來回路線以它的折返點分去程與回程（§4.1）。方案 A 只用路段的累計距離、折返點的位置與各路段的降雨機率分類，不用曲率，也不用高度。
- 降雨機率 ≥ 70% 是本專題自訂的限制，**不代表官方認定的危險道路**。規則 3 的 PASS **不代表去程不會下雨**：規則 3 不檢查去程，去程的高降雨機率提醒照常顯示，介面另有一句固定說明。
- 方案 A 比原先的範圍嚴格。範圍是全程的一半，是最後 20% 的 2.5 倍；在五條參考來回路線上，範圍內約一半不是山區，回程的平地路段遇到高降雨機率提醒也會 FAIL，可行的計畫會變少（§12）。選它的理由：路線有兩種形狀（折返點是最高點，或折返點在低處），試過的較短範圍每一個都在其中一種形狀上漏掉大部分的山區回程（五條參考路線合計：整段回程涵蓋回程山區里程的 100%，最後 20% 只涵蓋 23%）。比較只看路線的幾何，沒有參考任何 E2 的結果；資料與三個方案的比較在 [SPEC-RESOLUTION-001](docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md) 第 3 節。定案之後不得依測試結果調整。
- **預報的時段與鄉鎮（審查處置 P-4 與修正 4）。** 路段以國土測繪中心的鄉鎮界線在本機對應到氣象署的鄉鎮預報；一個路段經過多個鄉鎮時取最高的降雨機率；對不到鄉鎮時不當成低降雨機率，規則 3 是 UNKNOWN。降雨機率是整個預報時段的數值：結果保留採用的預報時段（起訖）與時段長度，文字只能寫成「某個預報時段的降雨機率」，不得把 12 小時一筆的資料寫成抵達那一刻的預報。規則在 SPEC-001 7.13（草案）；實際的預報產品與時間解析度要等 C3 的真實 API 驗證。（2026-11-28 的現況註記：氣象署的結構探測 W-SRC-PROBE、W-SRC-PROBE-2 已以真實授權碼核對回應的結構，SPEC-SRC v2 依此採用鄉鎮層級的逐 3 小時與一週（逐 12 小時，第一個時段可能較短）的預報資料集；這是結構的核對，不是預報準確度的驗證，規則 3 能判定的期間見 §12。來源：`docs/governance/records/decisions/derivation-spec-src.md` 第 12、13 節（CL-SRC-19、CL-SRC-25）；`docs/governance/records/worklog/20261128-src-probe-2.md` 第 11 節。）
- 範圍內的路段取不到預報，或日期超出預報涵蓋期間時，結果為 UNKNOWN；範圍內另有高降雨機率路段時仍是 FAIL。
- 氣象署警特報屬 Should：實作時以官方名稱另外呈現，不和高降雨機率提醒合併成同一個訊號。

### 4.3 對應課程框架

| 課程 Workflow | 本專題（MVP） |
| --- | --- |
| Understand | Planner 取出行程條件，缺資訊就追問 |
| Plan | Planner 規劃工具呼叫（Algorithm 1 第 08 行）；候選出發時間由主程式依第 05 行以固定規則產生（每 15 分鐘一個，不由 Planner 決定） |
| Acquire | 工具取得路線、預報、暮光終、加油站與路況事件 |
| Analyze | 配速表、ETA 與餘裕、續航計算、風險規則 |
| Generate | Validator 檢查後產生建議；不可行時提出替代方案 |
| Interact | Streamlit 的三個畫面（§9.6） |

現況（2026-12-13，程式基線 `85a5c5a`；`src/` 與 B4 相同，MVP+ 只改了 Interact 的呈現）。行號是 §8 Algorithm 1 的行號，逐行的實作見 §8 的對照表，①～⑧ 各元件見 §3 的對照表，各模組見 §9.7：

- Understand（③）：UNDERSTAND 與一輪追問（第 01、02 行，`src/moto_copilot/planner/understand.py`）已實作（以合成資料測試，LLM 只以腳本化的 transport 測試）。第 01 行的 KB 輸入由詞彙表承載（DD-KB-8）。以真實 API 執行過的都是 work item 的執行：技術檢查 W-PLN-LIVE-1、E2 的 Pilot 與正式執行中的 A3，以及 W-LIVE-2～4（W-LIVE-2、3 是 B3 上的紀錄；§11）。
- Plan（③）：候選出發時間由主程式依第 05 行以確定性的規則產生（`planner/evaluate.py`）；Planner 規劃工具呼叫的部分（第 08 行）沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉（§9.7）。
- Acquire（④、⑤）：路線的取得與正式的路線解析已實作（以合成資料測試；`routing`、`product/resolver.py`），`live` 模式以真實錨點送出的請求 NOT RUN。預報快照、暮光終表、加油站快照、路況情境檔與路段對應鄉鎮的程式已實作（以合成資料測試；`src/moto_copilot/sources/`、`routes/towns.py`）；正式入口在路線解析之後由主程式以固定的順序建立工具的輸入（`product/route_tools.py`），預報與暮光終讀取規劃之前取得的快照檔。產品中預報與暮光終的即時取得沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉（§9.7）。真實資料只在 work item 中取得過（§9.7）。
- Analyze（⑤）：配速表、ETA 與餘裕、油量計算、規則 1、2、4、5 與規則 3 的範圍判定、規則 3 的產品判定與逐段天氣已實作（以合成資料測試）。以當天取得的預報快照在正式入口端到端的判定只在 W-LIVE-2～4 執行過（W-LIVE-2、3 是 B3 上的紀錄；§11）。E1 Lite 與 E2 各已正式執行一次（E2 只用 R1～R3，D-31）；結果都見 §11。
- Generate（⑦）：Validator 決定計畫狀態、推薦候選的選擇、固定模板與不可行報告已實作（以合成資料測試）；替代方案不自動執行。說明的出處來自知識庫的檢索（⑥，SPEC-KB，已實作（以合成資料測試））：只有語言模型在說明中引用的條目才成為 `citations`；在 B4（DD-KB-7 v1.1）上的 W-LIVE-4 中，以程式呼叫後端的三次規劃，Planner 的說明都使用並引用了知識庫的條目，正式入口的兩次規劃中一次顯示出處、一次沒有；B3 上的 W-LIVE-2 與 W-LIVE-3 都沒有引用（§11；是否引用不保證，§12）。E2 在沒有知識庫的情況下執行（D-36）。
- Interact（②、⑧）：Streamlit 頁面、逐段天氣與出處的顯示已實作（以合成資料測試）。MVP+（SPEC-APP v1.1）的頁面是寬版的兩區版面：左側 Mission Input 放示範情境、Profile、Trip Planner、進度、追問與路線，右側 Trip Result 放過期提示與 Trip Result、Validation & Replanning 兩個分頁；Presentation Module `app/mtc_app/visual.py` 以 Departure Clock、Daylight Window、Mission Validation 與 Validation Matrix 呈現既有的結果，不計算新的判定（已實作，以合成資料測試）。示範入口 `app/demo.py` 是示範（模擬）：合成資料、腳本化的 Planner，不是實際執行；正式入口 `app/main.py` 以 `--config` 啟動時可以規劃，不帶時只列出缺少的元件（§10）。

六大能力（TALK、KNOW、SENSE、ANALYZE、THINK、SHOW）的原始對應見 Proposal §4.4.2。MVP 的差異：TALK 是一個行程描述欄加一輪追問，不是多輪對話；SENSE 不含騎乘中的定位串流；ANALYZE 以配速表為主，迴歸與梯度提升樹為 Should；THINK 是單一 Planner 加獨立驗證，不是多 Agent；SHOW 不含語音，地圖為 Should。

## 5. Data

| 來源 | 用途 | 取得方式 | MVP 範圍 | 備註 |
| --- | --- | --- | --- | --- |
| BMW Motorrad Connected GPX | 配速表、E1 Lite、E2 Oracle 的實際行程時間 | App 內逐趟匯出，在介面上傳 | Must：騎士上傳的歷史 GPX，不設最少檔數（目前 21 趟）。279 趟全量為 Won't | 約 1 秒一點，只有經緯度、高度、時間；**不進版控**，不送到第三方 |
| 路線引擎（暫定為公開的 Valhalla 伺服器，圖資為 OpenStreetMap） | 把途經點算成實際道路路線 | HTTP API，機車設定並避開國道；每個結果另做國道檢查，通過才存成路線快照 | Must（有條件批准，CR-01 D2） | 只用於低頻的開發與快照產生，遵守官方的公平使用與識別要求；對外請求只使用公開地標；Demo 與 E2 只讀凍結的快照。可行性檢查：C1 PASS；C4 FAIL（公開伺服器忽略硬性排除）；備案 C4b（軟性偏好）PASS。路線參數已裁決為 `use_highways: 0` 加國道檢查（§13.5 P-1） |
| 目標路線 GPX | 只讀幾何，作為路線來源；E2 真實行程題的路線來源 | 以檔案路徑提供 | Must；介面上傳為 Should | 不讀時間。私有 GPX 與它的幾何不進版控，也不送到第三方（NFR2） |
| 公路與地標詞彙表 | 把公路名稱與地標對到錨點 | 人工整理並附出處，先 5–8 條，以騎過的路為主 | Must | 放在知識庫（§7）；詞彙表以外的地名不自動解析。現況（2026-12-05，程式基線 `058b19e`）：VOCAB-v1 已建立（`src/moto_copilot/kb/content/vocabulary-v1.json`，SPEC-KB；§7、§9.7）。E2 另有只供 E2 的 A3 使用的詞彙檔 `experiments/e2/bank/E2-VOCAB-v1.json`（W-E2-VOCAB，D-23 的公開地標與公路），不是產品的詞彙表 |
| 路線目錄 | 目標路線的切段、類別與檢查點 | 由路線快照或目標 GPX 建立。兩條示範路線（R01、R02，由騎過的 GPX 裁切）降為 Demo 與測試用的 fixture | Must | 從住家或出發錨點出發的路線與路線快照不進版控 |
| 鄉鎮界線 | 路段對應鄉鎮，用來查預報 | 內政部國土測繪中心的鄉鎮市區界線（審查處置 P-4），存成本機檔案，在本機對應，不送出座標。資料的版本與授權條款尚未查證（§13.5 SB-3）（2026-11-28 的現況註記：W-RTE-TOWN-FETCH 已自政府資料開放平臺的資料集 7441 下載 1140318 版一次，授權條款記為「政府資料開放授權條款－第1版」，資料集只記代碼 1，代碼與條款的對應是推定；轉換後的鄉鎮檔在 repo 之外，不進 git。來源：`docs/governance/records/worklog/20261128-rte-town-fetch.md`、`20261128-rte-town-convert.md`；`docs/governance/records/decisions/derivation-spec-wx.md` 的 CL-WX-3） | Must | 路段對不到鄉鎮時規則 3 為 UNKNOWN。路段對應鄉鎮已實作（以合成資料測試，`src/moto_copilot/routes/towns.py`，SPEC-WX 的 WX-1）；現況（2026-12-05，程式基線 `058b19e`）：正式入口以設定檔的 `town_areas` 讀入鄉鎮檔（SPEC-CONF，§10） |
| 中央氣象署預報 | 抵達時段的天氣 | opendata.cwa.gov.tw API（需授權碼） | Must | 超出預報涵蓋期間回報 UNKNOWN。現況（2026-12-05，程式基線 `058b19e`）：client 與預報快照已實作（以合成資料測試，`src/moto_copilot/sources/cwa.py`、`forecast.py`，SPEC-SRC）；授權碼由專題負責人填入未追蹤的 `.env`（D-3、D-14）；真實的回應只在 work item 中取得：結構探測（W-SRC-PROBE、W-SRC-PROBE-2）、E2 的真實預報取得（W-E2-WX）與 W-LIVE-2～4（W-LIVE-2、3 是 B3 上的紀錄；§4.2 的規則 3，§9.7、§11）。正式入口讀取規劃之前取得的預報快照，產品本身不呼叫氣象署 |
| 中央氣象署日出日沒 | 民用暮光終 | 氣象署開放資料 | Must | 現況（2026-12-05，程式基線 `058b19e`）：暮光終表已實作（以合成資料測試，`src/moto_copilot/sources/dusk.py`，SPEC-SRC 的 SRC-5）；W-SRC-PROBE-2 以一次請求取得 2026-12-01～2027-01-31 的日出日沒表（技術檢查，原始回應在 repo 之外），W-LIVE-2 也取得規劃日的值（B3 上的紀錄），W-LIVE-3（B3 上的紀錄）與 W-LIVE-4 也各以一次請求取得日出日沒（§11）；正式入口讀取設定檔指定的暮光終表；產品中的即時取得沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉（§9.7） |
| 中油加油站資料 | 位置、營業時間 | 政府資料開放平臺 data.gov.tw/dataset/6065，存成靜態快照 | Must | 記錄快照日期；台塑沒有開放資料，MVP 不涵蓋（§12）。現況（2026-12-05，程式基線 `058b19e`）：站點快照 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json` 在 git 中（資料集更新日期 2024-05-24，2026-11-28 取得；W-SRC-STATIONS、W-SRC-STATIONS-CONVERT），轉換程式 `src/moto_copilot/sources/stations.py` 已實作（以合成資料測試，SPEC-SRC 的 SRC-6）；正式入口讀取這個追蹤中的快照（SPEC-CONF，§9.7） |
| 中央氣象署警特報 | 以官方名稱呈現的警特報 | 氣象署開放資料 | Should | 不和自訂的高降雨機率門檻混用（§4.2） |
| 車輛規格 | 油箱容量、平均油耗 | BMW 車系規格，寫入 Rider Profile 與知識庫 | Must | 油耗以單一平均值計算（§12） |
| 路況事件情境檔 | 規則 4、E2 的封路題 | 人工編寫 | Must | 每筆帶 `source`：`simulated`（模擬）或 `real`（真實公告，附出處）。現況（2026-12-05，程式基線 `058b19e`）：情境檔的格式與讀取已實作（以合成資料測試，`src/moto_copilot/sources/road_events.py`，SPEC-SRC 的 SRC-3）；正式入口以設定檔的 `road_events` 讀入（可以是 null，這時規則 4 是 UNKNOWN）；E2 的三個情境檔已建立（`experiments/e2/bank/road-events-E2-RE-001.json`、`road-events-E2-RE-003.json`、`road-events-E2-RE-004.json`；模擬的事件；W-E2-BANK，audit PASS） |
| 交通部 TDX | 省道即時路況 | TDX API（需授權碼） | Should | |
| Google Maps Platform | 地圖顯示、預估時間對照 | Maps JavaScript API、Routes API | 非必要依賴 | CR-01 D4：不做 Google 人工查詢，E1 Lite 不和 Google Maps 比較。Routes API 的條款不允許預先擷取與儲存，不作為路線引擎 |
| 內政部 20 m DTM、公路局 GIS、OpenStreetMap | 坡度、急彎、道路等級特徵 | 政府資料開放平臺、OSMnx | Won't | 完整特徵工程不做 |
| CODiS 歷史天氣 | 配速模型的天氣特徵 | CODiS | Won't | MVP 的配速不使用天氣特徵 |

現況（2026-12-05，程式基線 `058b19e`）：上表中已有程式的是歷史 GPX 的處理與保存區（`ingest`、`history`）、路線引擎的 client 與路線快照（`routing`）、目標路線 GPX、路線目錄與路段對應鄉鎮（`routes`）、氣象署預報與日出日沒、加油站快照、路況事件情境檔（`sources`）、知識庫與公路地標詞彙表（`kb`），以及正式入口讀取這些檔的設定（`product`），都以合成資料測試。以真實資料或真實請求執行過的都是 work item 的執行：氣象署——W-SRC-PROBE、W-SRC-PROBE-2（結構探測，共 6 個請求）、W-E2-WX（E2 的真實預報，8 個請求）、W-LIVE-2（B3 上的紀錄；兩次執行、共 6 個請求，第一次未被使用）、W-LIVE-3（B3 上的紀錄；3 個請求）、W-LIVE-4（3 個請求）；路線服務——W-E2-ROUTE（對公開地標）；地名查詢——W-E2-GEO（公開地標）；資料下載——W-SRC-STATIONS（中油加油站資料）、W-RTE-TOWN-FETCH（鄉鎮界線）；私有 GPX——W-ING-SEED（建立保存區）、E1 Lite 的正式執行；Anthropic API——W-PLN-LIVE-1、E2 的 Pilot 與正式執行、W-LIVE-2～4。API 支出的累計是估計 US$6.629282（估計，不是帳單；計入方法見 §9.7）。`live` 模式以真實錨點送出的路線請求 NOT RUN（TI-CONF-LIVE-RUN）。

### 資料處理流程（GPX）

CR-01 之後有兩條資料流：歷史 GPX 建立 Profile；目標路線來自路線快照或目標 GPX。

歷史 GPX → Profile：

1. 裁掉每趟起點與終點附近的路段（住家與工作地點隱私）
2. 清理車速跳點並平滑
3. 分離移動時間與停留時間（疑似 GPS 假停留、短停留與長停留的定義見 §6.1；2026-11-15 定案，已實作（以合成資料測試，SPEC-B1 的 #9））
4. 切成路段，由軌跡幾何算出路段類別（暫定依曲率分級，細節於實作時定）
5. 新上傳的檔案併入行程清單，以內容去重複；清單是 `trip_id` 的唯一來源，已指定的 `trip_id` 不變動，新檔接續編號；實驗腳本一律讀清單，不自行編號（CR-01；現況（2026-12-05，程式基線 `058b19e`）：新檔案的上傳、合併與以內容去重複已實作（以合成資料測試；`src/moto_copilot/history/`，SPEC-ING），§5 的「歷史 GPX 保存區」、§9.7）。內容和保留行程或被排除的行程相同的檔案以內容去重複略過，不重新歸為配速行程
6. 以配速行程重建配速表，輸出涵蓋度摘要：可用的行程數、各類別的路段數、累計公里（CR-01；配速表的重建已實作（以合成資料測試，SPEC-B1 的 #10），由上傳觸發的 Profile 更新與涵蓋度摘要也已實作（以合成資料測試，SPEC-ING；現況（2026-12-05，程式基線 `058b19e`）），以真實 GPX 經介面上傳 NOT RUN，§9.7）。研究凍結之前，`ingest` 與配速表的重建只處理配速行程，保留行程與被排除的行程的檔案不開啟（契約 1 之後的說明；§6.2）

目標路線（CR-01；第 1、2、3、5 項已實作（以合成資料測試，`routing` 是 SPEC-R1，`routes` 是 SPEC-RTE）；第 4 項路段對應鄉鎮已實作（以合成資料測試，`routes/towns.py`，SPEC-WX 的 WX-1），§9.7）：

1. 路線來自路線引擎的路線快照，或只讀幾何的目標 GPX（§4.1）。來回行程的去程與回程各送一次請求，存在同一個快照
2. 路線切段並分類，方法和歷史 GPX 相同。來回路線在折返點切開，去程與回程分開切段，折返點是路段邊界；目標 GPX 的來回路線也一樣（騎士指定了合法的折返位置時用它；沒有指定而軌跡明確去回同路時取離起點最遠的軌跡點，§4.1）
3. 沿線的加油站投影到路段邊界，連同來回行程的折返點成為檢查點；同一座加油站在去程與回程都經過時，各有一個檢查點。投影的規則（SPEC-RTE 的 FP-2～FP-5，`docs/governance/records/decisions/derivation-spec-rte.md` 第 4 節）：國道服務區的加油站不投影；加油站到該方向折線的最近距離不超過 200 m 時算沿線；投影到離最近點沿線里程最近的路段邊界，兩個邊界一樣近時取較後面的；每個方向每座站最多一個檢查點。200 m 與投影的方式是 MVP 的設定，沒有以真實資料驗證（FP-7）
4. 路段對應鄉鎮，用來查預報
5. 和配速行程的軌跡做幾何接近的比對，算出配速資料中的路線涵蓋比例（`ridden_share_pct`：路線中幾何和配速行程的軌跡接近的比例，不分方向）。它不保證實際走過同一條道路，也不代表騎士騎過的所有道路；連同固定的告知句一起輸出

行程挑選原則：保留行程依 2026-11-15 凍結的規則指定（§6.2）。目前清單有 21 趟：配速行程 16 趟、保留行程 4 趟、1 趟維持排除（專題負責人 2026-11-20 的 AQ-2：維持原本排除的 1 趟；`docs/governance/records/decisions/decision-20261120-e1-freeze-preparation.md`）。

### 最小資料契約 v0.3（Draft, CR-01）

狀態：**v0.3（Draft, CR-01）**（2026-11-15）。前一版 v0.2 是 Reviewed / Frozen for M1 Spike（2026-11-14）；v0.1 的審查發現 DC-1 至 DC-10 與裁決見 §13.4。凍結之後的修改要先記入 Change Log。DC-10（配速的計算方法）保留為方法選擇事項，不阻擋 Spike。

v0.3 相對於 v0.2 改三處。(1) 共通規則的 ID 格式放寬（`route_id` 與 `checkpoint_id`）：凡是帶這兩個 ID 的欄位都適用，所以會連帶影響契約 1 與契約 4 中引用這兩個 ID 的格式檢查（契約 1 的 `route_id`、契約 4 的 `route_id` 與 `breaks[].after_checkpoint_id`）。(2) 契約 2 的欄位有變更：路線紀錄的 `source_trip_id` 改為可空，新增 `route_source`、`snapshot_id` 與 `trip_type`；檢查點的 `kind` 新增 `turnaround`（已實作，以合成資料測試）；新增不變條件 4 與 5。(3) 停等寬放的欄位（SPEC-RESOLUTION-001 第 1.4 節；已實作（以合成資料測試，SPEC-B1））。已核准的（2026-11-15 裁決）是三個新增欄位：契約 1 的 `short_stop_time_s`、契約 3 類別紀錄的 `stop_ratio`、契約 4 路段列的 `stop_allow_s`；契約 1 的 `moving_time_s` 與 `stopped_time_s` 隨停等的定義改定義，`ingest_version` 換新值，契約 4 的不變條件依 §6.1 的算式更新。由裁決推導、之後另外核准的（2026-11-15，O-3；`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 5.3 節）：契約 3 表頭的 `margin_coeff`、`margin_basis` 與 `pace_version` 的格式，以及契約 4 表頭的 `margin_coeff` 必須等於所用配速表的值。`pace_version` 是契約 3 既有的主鍵，沒有新增欄位。這些變更在欄位的說明欄標示「v0.3（停等寬放）」。除了這三處，契約 1、3、4 的欄位與不變條件不變，包含「缺一個類別時整份 ETA 為 `unknown`」的規則（契約 4 不變條件 7）。**`src/moto_copilot/contracts/` 的驗證程式與契約測試已依 v0.3 檢查**：契約 1、3、4 的 v0.3 欄位與不變條件由 SPEC-B1 的 #7 實作，ID 樣式的放寬與契約 2 的 v0.3 由 SPEC-R1 的 R1-1 實作，都以合成資料測試（`docs/governance/records/decisions/decision-20261118-spec-b1-phase-acceptance.md`、`decision-20261118-spec-r1-phase-acceptance.md`）。ID 樣式的語義是完整字串、ASCII 數字、小寫十六進位：驗證或產生 `route_id`、`checkpoint_id`、`snapshot_id` 的程式不接受結尾換行、前後空白或非 ASCII 數字（CL-R1-13，`decision-20261118-issue13-c131.md`）。既有測試 fixture 的 `pace_version` 已改為符合新樣式的 `user-01`（`tests/fixtures/contract_v02/mock_dataset.json`）。v0.2 的原文可以由基準 commit `9b3af99` 查看。

除了上面第 (3) 處的欄位，契約 1 與契約 3 的本文沒有改。其中三處文字和現況有出入，在這裡說明：契約 1 的 `holdout` 寫的是「保留給 E2 Oracle」，CR-01 之後保留行程也用於 E1 Lite 最後的報告（§6.2）；契約 3 的 `method` 寫「v0.2 固定為」，v0.3 沒有改這個方法；`trip_id` 本身不含日期，但目前的編號是依日期順序指定的，編號的先後會透露行程的先後。

契約只涵蓋 Spike 需要的四份資料，不是完整的 GIS Schema：不含路網拓樸、行政區、地形與完整軌跡點。路線快照是契約之外的新檔案，說明在契約 2 之後。

**共通規則。**

| 項目 | 規則 |
| --- | --- |
| 型別 | `string`、`int`、`float`、`datetime`、`enum`、`list` |
| 單位 | 寫在欄位名稱的字尾：`_m` 公尺、`_s` 秒、`_kmh` 公里／小時、`_deg_per_km` 每公里的度數。座標為 WGS84 十進位度 |
| 時間與時區 | `datetime` 一律是帶時區位移的 ISO 8601 字串，時區為 Asia/Taipei（`+08:00`）。GPX 的原始時間是 UTC，在 `ingest` 轉換。沒有時區位移的時間視為無效 |
| 缺值 | 以 `null` 表示「不知道或無法計算」，不得用 0、−1 或空字串代替。必填欄位不得為 `null`。使用端遇到 `null` 要往下傳遞為 UNKNOWN，不得補值（NFR4） |
| ID | `trip_id`：`T` 加三位數字，是去識別化的行程代號，不含日期資訊。`route_id`：代表一條**有方向**的路線；反向騎視為另一條路線，來回行程是一條起點與終點在同一個位置的路線。v0.2 的格式是 `R` 加兩位數字。v0.3 的格式（SPEC-RESOLUTION-001 2.2）：路線引擎的路線是 `RS-` 加 10 碼，和路線快照一對一；目標 GPX 的路線是 `RG-` 加「檔案內容的 SHA-256 與 `trip_type` 合併後」的 SHA-256 前 10 碼（合併的寫法：檔案內容 SHA-256 的十六進位字串、一個冒號、`trip_type` 的值，依序相接；來回行程再接一個冒號與實際採用的折返位置（距起點的累計公尺，取整數；不論它是自動判定還是騎士指定的），單向行程沒有這一段；相接後取 SHA-256。相同的幾何、相同的有效折返點得到相同的代號，不同的折返點得到不同的代號；折返位置的部分依 2026-11-15 的裁決），沒有快照，同一個檔案的單向與來回因此是兩條路線；示範路線維持 `R01`、`R02`。`snapshot_id`：`SN-` 加正規化後的快照內容的 SHA-256 前 10 碼，`RS-` 用同一組 10 碼。雜湊的範圍不含 `snapshot_id` 本身與各方向的取得時間（lead 寫定）：重新取得後內容完全相同就是同一個代號，沿用既有的檔案；內容不同才是新的 `snapshot_id` 與新的 `RS-` 路線代號。以既有的代號寫入不同的內容時報錯，不覆寫。已保存的結果繼續指向它當時使用的 `route_id` 與 `snapshot_id`。`checkpoint_id`：`<route_id>-CP` 加兩到三位數字，依路線順序由 01 起編（v0.2 是兩位數字）。`request_key` 不是代號，是找快照用的鍵：路線請求的內容（行程型態、起訖與途經點的順序、路線參數）正規化後的 SHA-256。每個地點以代號加上該地標座標定義的 SHA-256 指紋（前 16 碼；座標先正規化為小數六位）表示，只有被引用的地標改過才算不同的請求；鍵裡沒有座標，也不顯示。一個 `request_key` 可以對應多個不同時間的快照。雜湊一律用 SHA-256；`request_key` 與 `snapshot_id` 共用的正規化規則寫在 SPEC-001 第 2 節（UTF-8 的 JSON、鍵依字典順序、沒有多餘的空白；經緯度取小數六位，以公尺計的長度與偏移取小數一位，其他浮點數取小數六位；時間用上面的格式），不留給 Tickets。審查處置 P-3：確切格式在 Spec 凍結前定義，不留給 Tickets；`trip_id` 與 `R01`／`R02` 不變。ID 的格式、內容相同就重用、內容不同不覆寫與已保存結果的指向，已由 Q-3 第 1 項的裁決接受（2026-11-15，有條件批准；§13.5 的 SB-1 是 CLOSED）；`request_key` 的指紋依 Q-3 第 5 項的裁決（有條件批准）。`plan_id`：一次 ETA 計算的代號，由產生者指定，在同一批輸出中唯一 |
| 路段類別 | `seg_category` 是 `enum`：`C1`（低曲率）、`C2`（中曲率）、`C3`（高曲率）。分級門檻不在契約內，由 `category_scheme` 標示所用的分級版本 |
| 來源追溯 | 每份資料都帶自己的版本字串與上游的版本或代號，能從 ETA 追回配速表、路線目錄與行程 |
| 實體格式 | 只規範邏輯欄位。檔案格式（CSV、Parquet 或 JSON）在 Spike 決定，不得改變欄位名稱、型別與語意 |

**版控外的私有資料。** 以下資料含住家位置或完整的騎乘時間，一律不進版控，也不屬於這四份契約：

| 資料 | 內容 | 使用者 |
| --- | --- | --- |
| 原始 GPX | App 匯出的檔案 | `ingest` |
| 裁切後的軌跡 | `ingest` 裁掉頭尾後的軌跡點，格式由 `ingest` 內部決定 | `routes`（建立路線目錄的幾何） |
| 行程對照表 | 每趟的 `trip_id`、原始檔名、`trip_role`、`route_id`。`trip_role` 依 §6.2 的保留行程規則指定，`route_id` 由人工指定 | `ingest` |
| 私有版衍生路段表 | 契約 1 加上 `start_time` | 內部分析、E2 Oracle |
| 保留行程的指定清單 | 依 §6.2 的規則指定的結果。公開文件只記錄趟數與清單的雜湊 | E1 Lite、E2 Oracle |
| 從住家或出發錨點出發的路線目錄與路線快照 | 路段終點的座標與路線折線會暴露住家附近的範圍 | `routing`、`routes` |
| 真實行程題的路線幾何 | 由保留行程取得的目標 GPX。版控只放雜湊與不含座標的摘要，或裁成兩個公開地標之間的山路段 | E2 |

**契約 1：Derived Segment Table（衍生路段表）。** 產生者 `ingest`；使用者 `pace`、E1 Lite、E2 Oracle。一列是一趟行程中的一個路段；主鍵（`trip_id`, `seg_index`）。不含經緯度（NFR2）。

這份表有兩個版本，列完全相同，只差 `start_time` 一欄：

- **公開版**進版控，不含任何日期與時間。E1 Lite 只使用公開版的欄位。現況：E1 凍結時，公開版衍生路段表依專題負責人的決定（A-6）沒有進 git，凍結清單只記錄它的 SHA-256（`docs/governance/records/decisions/decision-20261120-e1-freeze-preparation.md` 的 G-11；`experiments/freeze/FM-20261120-01.json`），所以目前只能以版控外的檔案重現，不能由追蹤中的公開資料重現。
- **私有版**不進版控，多一欄 `start_time`，供內部分析與 E2 Oracle 取得實際的騎乘時間。

| 欄位 | 型別 | 必填 | 公開版 | 說明 |
| --- | --- | --- | --- | --- |
| `trip_id` | string | 是 | 有 | 行程代號 |
| `seg_index` | int | 是 | 有 | 路段在該行程中的順序，從 0 起算（裁掉頭尾之後），連續不跳號 |
| `trip_role` | enum | 是 | 有 | `pace`（用於配速表）或 `holdout`（保留給 E2 Oracle，不進配速表） |
| `route_id` | string | 否 | 有 | 這趟行程對應的示範路線，由行程對照表指定；`null` 表示不在路線目錄內 |
| `start_time` | datetime | 是 | **沒有** | 進入該路段的時間。只存在於私有版 |
| `length_m` | float | 是 | 有 | 路段長度，大於 0 |
| `moving_time_s` | float | 否 | 有 | 移動時間：行進的時間加上疑似 GPS 假停留（不到 3 秒的停等事件）的時間，不含 3 秒以上的停留；有值時必須大於 0。無法取得有效的移動時間時為 `null`，不得以 0 或其他數值代替。v0.3（停等寬放）改定義；v0.2 是「不含停留」 |
| `stopped_time_s` | float | 是 | 有 | 路段內 3 秒以上的停等事件的時間總和（短停留加長停留）；沒有時為 0。v0.3（停等寬放）改定義；v0.2 是全部的停留時間 |
| `short_stop_time_s` | float | 是 | 有 | `stopped_time_s` 之中，3 秒以上、不到 180 秒的停等事件的時間總和；不小於 0，沒有時為 0。v0.3（停等寬放）新增 |
| `curvature_deg_per_km` | float | 否 | 有 | 每公里的累計轉向角；`null` 表示點數不足，無法計算 |
| `seg_category` | enum | 否 | 有 | 路段類別；`null` 表示無法分類 |
| `quality` | enum | 是 | 有 | `ok`、`suspect`（有移動時間但仍有疑慮，例如 GPS 中斷）或 `invalid`（沒有有效的移動時間） |
| `category_scheme` | string | 是 | 有 | 分級版本 |
| `ingest_version` | string | 是 | 有 | 產生這一列的 `ingest` 版本。停等事件的兩個門檻（3 秒、180 秒）是 `ingest` 的參數，由這個版本追溯；改定義後換新值 |

不變條件：

1. 同一個 `trip_id` 的所有列，`trip_role` 與 `route_id` 相同。
2. 一份衍生路段表只有一個 `ingest_version` 與一個 `category_scheme`。
3. `quality` 為 `invalid` 時 `moving_time_s` 必為 `null`，反之亦然；`quality` 為 `ok` 或 `suspect` 時 `moving_time_s` 大於 0。
4. 只有 `quality` 為 `ok`、`seg_category` 不是 `null`、`trip_role` 為 `pace` 的列可以進配速表。
5. 公開版與私有版的列一一對應，共同欄位的值相同。
6. 每一列的 `short_stop_time_s` 不大於 `stopped_time_s`。v0.3（停等寬放）新增。

**凍結之前不產生保留行程的列（2026-11-15 聚焦審查後補上）。** 研究凍結之前（§6.2），`ingest` 與配速表的重建只處理配速行程：保留行程與被排除的行程的檔案不開啟，衍生路段表中沒有 `trip_role = holdout` 的列。保留行程的列在分析方法與模型設定凍結之後，由隔離的評估腳本以凍結的 `ingest_version` 產生。凍結之前的重建流程遇到保留行程的代號會拒絕（測試：SPEC-RESOLUTION-001 的 SB2-T11）。

**契約 2：Route Catalog（路線目錄）。** 產生者 `routes`；使用者 `pace`、`sources`、Planner。包含三種紀錄。幾何的來源由 `route_source` 標示：路線快照、目標 GPX，或版控外的裁切後軌跡。目錄本身只保留路段終點的座標；取自行程的路線，起訖已裁掉住家附近的路段。從住家或出發錨點出發的路線，目錄與路線快照都不進版控。v0.3 改動的欄位在說明欄標示。

路線（主鍵 `route_id`）：

| 欄位 | 型別 | 必填 | 說明 |
| --- | --- | --- | --- |
| `route_id` | string | 是 | 路線代號 |
| `name` | string | 是 | 顯示名稱 |
| `n_segments` | int | 是 | 路段數，大於 0 |
| `total_length_m` | float | 是 | 路線總長，和最後一個路段的 `cum_length_m` 是同一個計算結果 |
| `source_trip_id` | string | 否 | 路線幾何取自哪一趟行程；`null` 表示路線不是取自行程。v0.3 改為可空（v0.2 為必填） |
| `route_source` | enum | 是 | 路線幾何的來源：`trip`（騎過的行程）、`routing`（路線引擎）、`target_gpx`（目標 GPX）。v0.3 新增 |
| `snapshot_id` | string | 否 | 路線快照的代號，指向產生這條路線的快照。一條路線對應一個路線快照，來回行程的去程與回程在同一個快照裡。路線不是來自路線快照時為 `null`。v0.3 新增 |
| `trip_type` | enum | 是 | `one_way`（單向）或 `round_trip`（來回）。v0.3 新增 |
| `category_scheme` | string | 是 | 分級版本 |
| `catalog_version` | string | 是 | 路線目錄的版本 |

路線路段（主鍵（`route_id`, `seg_index`））：

| 欄位 | 型別 | 必填 | 說明 |
| --- | --- | --- | --- |
| `route_id` | string | 是 | 所屬路線 |
| `seg_index` | int | 是 | 路段順序，從 0 到 `n_segments` − 1，連續不跳號 |
| `length_m` | float | 是 | 路段長度，大於 0 |
| `cum_length_m` | float | 是 | 從路線起點到這個路段終點的累計距離，隨 `seg_index` 遞增 |
| `seg_category` | enum | 是 | 路段類別；路線目錄不允許 `null` |
| `end_lat`、`end_lon` | float | 是 | 路段終點的座標 |

檢查點（主鍵 `checkpoint_id`）：

| 欄位 | 型別 | 必填 | 說明 |
| --- | --- | --- | --- |
| `checkpoint_id` | string | 是 | 檢查點代號 |
| `route_id` | string | 是 | 所屬路線 |
| `kind` | enum | 是 | `start`、`fuel_station`、`waypoint`、`turnaround`、`end`。`turnaround` 是來回行程的折返點，v0.3 新增；驗證程式（SPEC-R1 的 R1-1）與 `routes` 的產生（SPEC-RTE 的 RTE-2）已實作（以合成資料測試） |
| `after_seg_count` | int | 是 | 抵達這個檢查點之前已經完成的路段數。起點為 0，終點為 `n_segments`；值為 c 的檢查點位在路段 c − 1 的終點 |
| `name` | string | 否 | 顯示名稱 |
| `station_ref` | string | 視 `kind` | 加油站快照中的站代號。`kind` 為 `fuel_station` 時必填，其他情況必為 `null`。加油站資料本身不在本契約內 |

不變條件：

1. 每條路線恰有一個 `start`（`after_seg_count` 為 0）與一個 `end`（`after_seg_count` 等於 `n_segments`）。
2. 所有檢查點的 `after_seg_count` 介於 0 與 `n_segments` 之間。檢查點以整數定位，不以距離的相等比對定位。
3. 同一個位置可以有多個檢查點（例如起點同時是加油站），以 `checkpoint_id` 區分。
4. `trip_type` 為 `round_trip` 的路線恰有一個 `turnaround` 檢查點，它的 `after_seg_count` 大於 0、小於 `n_segments`；`one_way` 的路線沒有 `turnaround`。v0.3 新增；驗證程式已實作（以合成資料測試，SPEC-R1 的 R1-1）。
5. `route_source` 為 `trip` 時 `source_trip_id` 必填、`snapshot_id` 為 `null`；為 `routing` 時 `snapshot_id` 必填、`source_trip_id` 為 `null`；為 `target_gpx` 時兩者都是 `null`。v0.3 新增；驗證程式已實作（以合成資料測試，SPEC-R1 的 R1-1）。

來回行程是一條有方向的路線，起點與終點在同一個位置。折返點是 `turnaround` 檢查點：它之前的路段屬於去程（`outbound`），之後屬於回程（`return`）。同一座加油站在去程與回程都經過時，各有一個檢查點（不變條件 3 已經允許）。路線請求中每個指定的途經點都建立一個 `waypoint` 檢查點（2026-11-15，O-2 的裁決）：偏移檢查通過（不超過 200 m）後，在離它最近的路段邊界建立一個 `kind = waypoint` 的檢查點，名稱是地標的名稱；來回行程的去程與回程各建立一個。`waypoint` 是契約 2 既有的種類，欄位沒有變更。可以排休息的檢查點是 `waypoint`、`fuel_station` 與 `turnaround`，而且要符合契約 4 的位置條件：不在路線的起點與終點（契約 4 不變條件 2）。檢查點依行經的順序編號；同一個位置有多個檢查點時加油站在前。`waypoint` 不當作 `fuel_station`，也不列入 FuelPlan 的檢查點（2026-11-15 的裁決）。位置條件是 lead 寫的細節（處置 G-22）。騎士明確要求的休息只對應到 `waypoint` 與 `turnaround` 檢查點（2026-11-15，Q-1 的裁決）：途經點對到它的 `waypoint` 檢查點，折返點對到 `turnaround` 檢查點；來回行程的途經點依休息需求的方向對到去程或回程的那一個，方向不明時以既有的追問確認（2026-11-15，Q-3 第 3 項的裁決）。檢查點的規則定義在 SPEC-001 7.11 第 9 項，騎士明確要求的休息定義在 SPEC-001 4.1。檢查點的產生已實作（以合成資料測試；`src/moto_copilot/routes/checkpoints.py`，SPEC-RTE 的 RTE-2），騎士明確要求的休息對到檢查點也已實作（以合成資料測試；`src/moto_copilot/planner/breaks.py`，SPEC-PLN 的 PLN-2）。

`target_gpx` 的路線在路線目錄中沒有指向來源檔的欄位（共通規則要求來源追溯）。規劃結果以 `target_gpx_ref`（檔案內容的 SHA-256）追溯（SPEC-001 4.12）。路線目錄本身不另記這個雜湊，契約 2 不新增欄位：`RG-` 的 `route_id` 由檔案內容的 SHA-256、`trip_type` 與實際採用的折返位置算出，給定檔案即可重算核對（`docs/governance/records/decisions/derivation-spec-r1.md` 的 DD-R1-1）。

**Profile 更新後的路線（2026-11-15 的裁決）。** 分級門檻在每次建立配速表時重算（§6.1），所以 Profile 更新後，既有路線的路段類別可能和新的配速表不是同一個分級版本。既有的路線必須依新的門檻重新分類；無法重建時，不可混用舊的類別與新的配速。路線目錄的 `category_scheme` 和所用配速表的 `category_scheme` 不同時不計算 ETA；先由路線的幾何（路線快照或目標 GPX）依新的門檻重新分類路段、重建路線目錄的紀錄後再計算；幾何取不到、無法重建時回報錯誤，不產生計畫。這三條是 `routes` 整合的驗收條件（RI-1 至 RI-3；SPEC-001 第 9 節），不屬於第一批 Scoped Tickets，也不擴張其中的 #10。RI-1 至 RI-3 已實作（以合成資料測試；`src/moto_copilot/routes/rebuild.py`，SPEC-RTE 的 RTE-4）。

**路線快照（契約之外的新檔案，CR-01；已實作（以合成資料測試），`src/moto_copilot/routing/snapshot.py`、`store.py`，SPEC-R1 的 R1-2）。** 一條路線對應一個路線快照，以 `snapshot_id` 識別。產生者 `routing`；使用者 `routes`、介面的路線摘要、E2。這裡只寫摘要：路線快照的欄位名稱與型別由 [SPEC-001](docs/spec/SPEC-001-plan-schema.md) 的 4.14（RouteSnapshot）定義，路線摘要的欄位由它的 4.12（RouteSummary）定義；實體檔案格式由 Tickets 決定，不得改變欄位。本節不重複欄位表；兩者不一致時以 SPEC-001 為準。

| 層級 | 內容（摘要） |
| --- | --- |
| 快照 | `snapshot_id`、`request_key`、`trip_type`、路線引擎的名稱與版本、圖資日期、`legs[]` |
| 每個方向（`legs[]` 的一筆，`direction` 是 `outbound` 或 `return`） | 送給引擎的請求（起訖、途經點與參數）、折線、里程、引擎時間、主要道路名稱、回應的警告、`has_highway`、`freeway_check`、`freeway_check_method`、`endpoint_offset_m`、`via_offset_m`、取得時間。不記錄高度 |

- 單向行程只有 `outbound`。來回行程是一個快照、兩個方向：去程與回程各送一次請求，**不反轉去程的折線**。檢查 C4 的五條參考路線中，有一條的回程和去程走了不同的道路（去回里程差最大 1.42%），所以兩個方向分開記錄；去回里程差超過 2% 時在路線摘要標示。
- **不可變（2026-11-15 裁決；Q-3 第 1 項的裁決）。** 快照檔寫入一次之後不再修改，程式也不刪除。快照由正規化後的內容產生代號（雜湊不含 `snapshot_id` 本身與各方向的取得時間；lead 寫定）：重新取得後內容完全相同時沿用既有的檔案，不寫入、不修改；內容不同時是新的快照、新的 `snapshot_id` 與新的 `RS-` 路線代號，不覆寫舊檔。E2 與 Demo 凍結的快照不會被覆寫。不可變靠「代號取自內容、檔案只寫一次」達成，不另外建立索引檔或版本管理。已保存的結果繼續指向它當時使用的快照，不會被改指到新的快照。沿用既有的檔案時取得時間不更新，後果見 §12。
- `has_highway` 是路線引擎回報的國道旗標；`freeway_check` 是國道檢查的結果，`freeway_check_method` 記錄檢查的方法。都逐方向記錄。`has_highway` 是國道檢查的訊號之一：道路等級、道路名稱、轉向指示與 `has_highway` 都顯示沒有國道才是 `pass`；任何一項顯示有國道或訊號互相矛盾時不採用（fail closed，§4.1）；無法驗證時不產生 `freeway_check` 的值，也不存快照。國道檢查和路線來自同一個引擎與同一份開放圖資，不是道路主管機關資料的獨立驗證。
- `endpoint_offset_m` 是要求的地標到折線端點的距離，`via_offset_m` 是送給引擎的每一個中間位置到折線最近點的距離（依送出的順序）；中間位置包含指定的途經點與公路的進入端。目的地附近沒有道路時，公開伺服器仍會回傳路線而且沒有警告，終點可能離要求的位置好幾公里，所以要自己量。起點、終點與中間位置任何一個超過 200 m 就不採用。中間位置還要依請求的順序出現在折線上，不符合時也不採用（2026-11-15，Q-3 第 4 項的裁決）。
- 引擎時間是路線引擎自己估計的時間，不是個人配速的估計，兩者分開呈現（§6.2）。
- 快照不記錄高度，也不向引擎要求高度值：規則 3 在來回行程上採方案 A，不需要高度（§4.2）。移除高度欄位已由 Q-3 第 7 項的裁決批准（2026-11-15）。
- 快照的圖資日期（SPEC-001 4.14 的 `map_data_date`）取自路線引擎狀態回應中圖磚的最後修改時間（`tileset_last_modified`）在 +08:00 的日期；取不到時是 `null`，不以取得日期代替（CL-R1-26，`docs/governance/records/decisions/decision-20261118-issue16-c161.md`）。它是圖磚最後修改日期，不稱為 OpenStreetMap 的擷取日期，也不表示圖資已確認是最新的（TI-C16-2）。
- Demo 與 E2 只讀凍結的路線快照，不即時呼叫路線引擎。凍結清單列出每個快照的 `snapshot_id` 與檔案的 SHA-256。E2 的 Runner 與凍結的 Demo 以嚴格模式執行：只採用清單指定的快照，核對檔案的 SHA-256，凍結清單沒有對應的項目、檔案不存在或雜湊不符就停止，不回退到其他快照（§6.3；2026-11-15，Q-3 第 6 項的裁決與後續的裁決）。E2 的題目以 `route_id` 指定快照。路線快照的請求只含公開地標；從住家或出發錨點出發的快照不進版控。

**路線模組的確定性規則。** 這些規則只有一個定義處：SPEC-001 7.11 的表。本文件只寫摘要並指向那裡，兩份文件不互相把定義推給對方。預設休息的排入規則與 `ridden_share_pct` 的算法也由 SPEC-001 7.11 負責。下表是摘要，數值依 2026-11-15 的裁決（SPEC-RESOLUTION-001 第 2 節與第 8 節的修正 A–G）；都是寫在設定檔的常數，定案後不依測試結果調整。實作狀態（2026-11-26）：快照、重用與 Snapshot Mode、國道檢查與採用條件、偏移與順序、目標 GPX 的檢查與來回條件已實作（以合成資料測試；`src/moto_copilot/routing/`，SPEC-R1），`ridden_share_pct` 已實作（以合成資料測試；`src/moto_copilot/routes/coverage.py`，SPEC-RTE 的 RTE-3），預設休息與騎士指定休息的排入已實作（以合成資料測試；`src/moto_copilot/planner/breaks.py`，SPEC-PLN 的 PLN-2）；產品中的真實路線請求 NOT RUN。下表各列的實作細節另以 CL-R1-\* 引用（SPEC-R1 的 clarifications，在 `docs/governance/records/decisions/` 的 `decision-20261118-issue13-c131.md`、`decision-20261118-issue14-c141.md`、`decision-20261118-issue14-qalt1.md`、`decision-20261118-issue15-c151.md`、`decision-20261118-issue16-c161.md`）。

| 項目 | 定義處 | 摘要 |
| --- | --- | --- |
| 路線快照與路線摘要的欄位、ID 的格式 | SPEC-001 4.12、4.14、7.11 | 見上面的摘要與共通規則的 ID 列。`snapshot_id` 取自正規化後的快照內容（不含 `snapshot_id` 本身與各方向的取得時間）：內容完全相同就重用既有的檔案，內容不同才是新的快照與新的 `RS-` 路線代號；已保存的結果繼續指向原來的快照（2026-11-15，Q-3 第 1 項的裁決）。`request_key` 只用來找快照：它不用詞彙表的版本，每個地點以代號加上該地標座標定義的 SHA-256 指紋（前 16 碼，座標正規化為小數六位）表示（Q-3 第 5 項的裁決）。目標 GPX 的 `RG-` 代號取自檔案內容的 SHA-256 與 `trip_type`；來回行程再加上實際採用的折返位置（距起點的累計公尺，取整數；2026-11-15 的裁決）。雜湊一律用 SHA-256，正規化規則寫在 SPEC-001 第 2 節。實作的取位：正規化時的浮點數以最短十進位表示為準、向零捨去、定點寫法、零不帶負號，只用於雜湊與存檔，不用於採用的判定（CL-R1-14）；`RG-` 的折返位置取整數公尺時以 half-up 四捨五入，騎士指定與自動判定用同一條規則（CL-R1-18） |
| 來回行程的回程怎麼產生 | SPEC-001 7.11 | 回程另送一次請求（目的地 → 途經點倒序 → 起點），不反轉去程的折線；兩個方向存在同一個快照。折返點是目的地，一定是路段邊界，去程與回程分開切段。任何一個方向失敗，整條路線失敗。去回里程差超過 2% 只標示，不拒收 |
| 取得路線的順序、快照的重用與 Snapshot Mode | SPEC-001 7.11 | 有目標 GPX 時用它的幾何。一般模式：有請求相同（`request_key`）、國道檢查的方法相同、取得時間在 **30 天**內的快照時，重用其中最新的一個，不呼叫引擎；沒有時呼叫引擎，每個方向都通過採用條件才採用並存檔，任何一項沒通過就不存檔。內容和既有的快照完全相同時沿用既有的檔案；內容不同時存成**新的**快照。快照不可變：重新取得不覆寫也不刪除舊檔。沿用既有的檔案時取得時間不更新：超過 30 天之後，一般模式每次規劃都會重新取得；這是 MVP 的已知限制，不偽造或覆寫取得時間，也不為此新增複雜的快取架構（§12；2026-11-15 的裁決）。失效（請求不同、超過 30 天、檢查方法改過）只表示一般模式不再重用，檔案原樣保留。引擎失敗時回報 `routing_unavailable`，不改用已失效的快照。Snapshot Mode 只讀已保存的快照，不看 30 天的期限，分兩種（2026-11-15，Q-3 第 6 項的裁決）。一般的 Snapshot Mode：用請求相同、國道檢查的方法和現行相同的快照中取得時間最晚的一個；沒有時回報 `snapshot_missing`。嚴格模式（執行時指定了凍結清單：E2 的 Runner 與凍結的 Demo；這個觸發方式是 lead 寫定）：只採用清單指定的 `snapshot_id` 並核對檔案的 SHA-256，凍結清單沒有對應的 `request_key` 或 `snapshot_id`、檔案不存在或雜湊不符時停止，不回退到任何其他快照。兩種模式下，檢查方法和現行不同的快照都不採用；嚴格模式下遇到這種情形同樣停止。實作補充：一般模式與一般的 Snapshot Mode 在存放目錄中遇到以快照代號命名、卻無法讀成合格快照的項目時停止，不略過（CL-R1-17、CL-R1-20） |
| 國道檢查（`freeway_check`）與採用條件 | SPEC-001 7.11 | 逐方向對同一個路線引擎再送一次道路屬性查詢，只送引擎回傳的折線。四項都成立才是 `pass`：查詢成功，而且回傳的總長度和路線里程相差不超過 2%；`motorway` 等級的里程是 0；道路名稱與轉向指示都沒有國道；引擎回報的 `has_highway` 是 false。結果有三種。有任何國道的訊號（任一方向）就是 `fail`（訊號互相矛盾時也是，fail closed），回報 `highway_in_route`，優先於其他原因；沒有國道的訊號但無法驗證、回應有警告或偏移超過門檻時回報 `routing_unavailable`。無法驗證時不產生 `freeway_check` 的值，也不存快照。這些情形都不採用（§4.1）。這項檢查和路線用同一個引擎與同一份開放圖資，不是道路主管機關資料的獨立驗證；它只管國道。實作補充：道路屬性查詢的回應帶有警告時，國道檢查視為無法驗證（CL-R1-27） |
| 回應的警告 | SPEC-001 7.11 | 採 `use_highways: 0`，不送出硬性排除；回應出現任何警告就不採用（§4.1；§13.5 P-1） |
| `endpoint_offset_m` 與 `via_offset_m` | SPEC-001 7.11 | 逐方向量測並記錄起點、終點與送給引擎的每一個中間位置（指定的途經點與公路的進入端）到折線的距離；任何一個超過 **200 m** 就不採用，回報 `routing_unavailable`。中間位置在折線上最近點的沿線里程要依請求的順序遞增，不符合時也不採用。把偏移記在 `via_offset_m`、把公路的進入端也納入檢查，已由 Q-3 第 4 項的裁決批准（2026-11-15）；順序的判定方式是 lead 依裁決的測試要求寫定 |
| 預設休息的排入規則；騎士指定的休息 | SPEC-001 7.11；騎士指定的休息在 4.1 | 行程描述與追問都沒有給休息安排時，由主程式依 Rider Profile 的預設休息排入，不經過語言模型（§4.1）。規劃請求的 `rest_policy` 區分兩種「不休息」的意圖（2026-11-15 的裁決）：`none` 是騎士明確選擇整趟不安排休息，不套用預設休息；`default` 時預設休息的規則照常適用，在追問中取消個別的休息需求不改變它，取消之後沒有任何休息安排時預設休息照常套用。預設是每連續騎乘 **90 分鐘**休息 **15 分鐘**，兩個值可以在設定檔修改；任一缺少時不排預設休息，改走追問。一個檢查點最多一筆休息；排入的順序固定：先排騎士指定的休息與加油停留，再排來回行程折返點的那一次（折返點已經有休息時不再加），最後排預設休息。累計的典型騎乘時間（含停等寬放）到間隔時，在下一個不是起點、終點的檢查點之後排一次；那個檢查點已經有休息時不再排，累計歸零。加油停留與折返點的休息也讓累計歸零。預設休息排不進去時不排，不報錯；它不是騎士當次指定的。**騎士明確要求的休息（2026-11-15，O-2 的裁決）：** 每個指定的途經點建立一個 `waypoint` 檢查點（契約 2）；檢查點依行經的順序編號，同一個位置加油站在前，`waypoint` 不當作 `fuel_station`，也不列入 FuelPlan 的檢查點（2026-11-15 的裁決）；可以排休息的檢查點是 `waypoint`、`fuel_station` 與 `turnaround`，而且不在路線的起點與終點。騎士明確要求的休息無法安排時，必須由確定性的程式回報，不能依賴語言模型自己發現；沒有把指定的休息納入 ETA 的計畫，不作為已滿足條件的有效計畫。後兩點的做法已依 Q-1 的裁決定案（2026-11-15，有條件批准；`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 7.1 節），定義在 SPEC-001 4.1，這裡是摘要：Planner 先產生休息需求（地點、長度、原文、來源）；可以對應的地點是這次路線請求中指定的途經點，以及來回行程的折返點；對應不到時由主程式放進既有的那一次追問，追問之後仍然對應不到時不產生計畫（這兩句是 lead 依 Q-1 的裁決寫定的做法）；路線採用之後，主程式把休息對到 `waypoint` 或 `turnaround` 檢查點，寫入 `breaks` 並計入 `ETA_typ`；來回行程途經點的休息依方向（去程或回程）對應，方向不明時放進同一次追問，選項是去程、回程、不安排（2026-11-15，Q-3 第 3 項的裁決）；行程型態也在這一輪問的時候，方向的那一題標明「選擇來回時才需要回答」，不增加第二輪（2026-11-15 的裁決）；重新規劃不得移除、搬移或縮短來源是 `free_text` 或 `clarification` 的休息，也不得移除或搬移騎士指定的加油停留（來源同樣是 `free_text` 或 `clarification`）；系統安排的加油停留（來源是 `planner` 或 `replan`，包含第一次規劃排的）可以調整（2026-11-15 的裁決）；不做關鍵詞猜測。路線錯誤代碼維持六個；`adopted_conditions.unplaced_breaks`、關鍵詞檢查與 `break_not_placeable` 不採用。SB-8 是 CLOSED（§13.5）。限制見 §12 |
| `ridden_share_pct` 的算法 | SPEC-001 7.11 | 幾何接近的比例，只用幾何，只比對配速行程，不分方向。路線每個方向每 100 m 取一點；取樣點 **50 m** 內有任何一趟配速行程修剪後的軌跡點算接近；連續接近的取樣點少於 **3 個**的片段不算。數值是接近的取樣點數 ÷ 全部取樣點數，取整數百分比；沒有配速行程時為 `null`。它只表示路線的幾何和配速行程的軌跡接近的比例：不保證實際走過同一條道路（並行的道路、高架與平面道路都可能在 50 m 內），也不代表騎士騎過的所有道路。介面稱為「配速資料中的路線涵蓋比例」 |
| 目標 GPX 的檢查與來回條件 | SPEC-001 7.11 | 讀不到軌跡點或只有一點、總長度不到 1 km、相鄰兩點相距超過 1 km 時回報 `target_gpx_invalid`；只有路線點、沒有時間的檔案可以使用。來回行程要兩個條件都成立：騎士指定來回，而且 GPX 的終點回到起點（相距不超過 200 m）；修正 E 的原文是「只指定折返點不足以證明有回程」。折返點（2026-11-15，Q-3 第 2 項的裁決）：先以離起點直線距離最遠的軌跡點把軌跡分成前後兩段，後段每 100 m 取一點、50 m 內有前段的軌跡點算接近；接近的取樣點達 **90%** 以上時算明確去回同路，自動以那個最遠點為折返點。沒有達到時（環狀、8 字形等有歧義的軌跡）不自動推定，騎士可以指定折返位置（距起點的公里數，大於 0、小於軌跡總長）。50 m／100 m／90% 是 MVP 自動辨識的保守啟發式門檻，沒有以真實資料驗證過，不得宣稱它經過驗證。騎士指定的合法折返位置優先於自動判定；折返位置先由 CLI 指定（現況（2026-12-05，程式基線 `058b19e`）：已實作（以合成資料測試）：`python -m moto_copilot.product plan` 的 `--turnaround-km`（`src/moto_copilot/product/__main__.py`，SPEC-CONF 的 CONF-6，W-TGPX-TURN），只用 Snapshot Mode，用法與 exit code 見 §10；介面仍傳入 `None`（`app/mtc_app/form.py`）。2026-11-26 的紀錄：`decision-20261127-issue45-qda.md` 的 R-45-DOC4-2），介面上選填的欄位是 Should（2026-11-15 的裁決）。路線在折返點切開，去程與回程分開切段。騎士指定來回而終點沒有回到起點，或無法確認折返點（有歧義而沒有指定折返位置，或指定的里程不合法）時，回報錯誤代碼 `target_gpx_not_round_trip`；不反轉，也不補造回程。沒有指定行程型態時追問，不由幾何決定。目標 GPX 的路線不做國道檢查，維持路權提醒。實作補充：騎士指定的折返位置以累計距離最接近的可用軌跡點實現，不內插；`RG-` 用該點的整數公尺；去程與回程共用這個分界點（CL-R1-22） |

**契約 3：Pace Table（配速表）。** 產生者 `pace`；使用者 ETA 計算、E1 Lite。一份配速表是一筆表頭加上每個路段類別一筆紀錄。

表頭（主鍵 `pace_version`）：

| 欄位 | 型別 | 必填 | 說明 |
| --- | --- | --- | --- |
| `pace_version` | string | 是 | 配速表的版本。格式是 `research-` 或 `user-` 加兩位以上的數字，依建立順序遞增，兩種開頭各自編號：`research-` 是研究凍結的配速表，由凍結用的腳本建立；`user-` 是介面上傳歷史 GPX 後重建的配速表，不影響 `research-` 的版本（§6.1）。兩種都不改寫：每次建立都是新的版本、新的檔案。`research-` 的版本另外由凍結清單記錄 SHA-256 並在執行前核對；`user-` 沒有凍結清單。「最新」依 `built_at`。兩種配速表用同一個契約、同一個建立程序與同一條餘裕係數規則，只差在開頭與有沒有凍結清單。v0.3（停等寬放）定下這個格式，**已核准（2026-11-15，O-3）**；`pace_version` 是既有的主鍵，沒有新增欄位。「`user-` 版本也不改寫」已核准（2026-11-15，Q-4）：使用者每次更新 Profile 可以重新計算分級門檻與配速參數，但一定產生新的版本，不覆寫舊的版本；E1／E2 的凍結 Profile 完全獨立，是 `research-` 開頭的版本，不會被任何 Profile 更新修改。一個版本可以追溯到：輸入資料（表頭的 `trip_ids` 與 `ingest_version`）、門檻（`category_scheme`）、配速（各類別的 `speed_kmh`）、停等比例（`stop_ratio`）、餘裕係數（`margin_coeff` 與 `margin_basis`）、建立時間（`built_at`）；不需要新增欄位（§6.1） |
| `method` | string | 是 | 配速的計算方法。v0.2 固定為 `median_unweighted`：路段移動速度（`length_m` ÷ `moving_time_s`，換算為 km/h）的中位數，不加權。改用其他方法要先記入 Change Log（DC-10） |
| `category_scheme` | string | 是 | 分級版本。分級門檻在每次建立配速表時依 §6.1 的規則重算，結果以這個欄位標示（已核准，2026-11-15，Q-4）。實作的格式：`pace` 寫出 `curv-tercile-<c1_max>-<c2_max>`，兩個值寫成整數（`docs/governance/records/decisions/derivation-spec-b1.md` 的 CL-B1-4 第 4 項）；`ingest` 的衍生路段表以固定門檻分類，標示為 `curv-spike0-80-250`。格式由產生者固定，契約驗證程式不依它還原門檻（`decision-20261118-issue10-pace-contract.md`） |
| `ingest_version` | string | 是 | 上游衍生路段表的版本 |
| `min_segments` | int | 是 | 產生配速所需的最少路段數 |
| `n_trips` | int | 是 | 用到的行程數 |
| `trip_ids` | list of string | 是 | 建表用到的行程 |
| `margin_coeff` | float | 是 | 餘裕係數，沒有單位；0.05 的倍數，不小於 0.05。`margin_basis` 是 `loo_rule` 時，以表頭 `trip_ids` 的行程做留一趟，依 §6.1 的規則與程序算出；是 `default` 時固定為 0.20。它和同一份配速表的 `speed_kmh`、`stop_ratio` 用同一批行程、同一個 `ingest_version`。v0.3（停等寬放）新增；**已核准（2026-11-15，O-3）** |
| `margin_basis` | enum | 是 | `margin_coeff` 的來源：`loo_rule`（依 §6.1 的留一趟規則由資料算出）或 `default`（計入的折數少於 8，用預設的 0.20）。計入的折數少於 8 時是 `default`，否則是 `loo_rule`。介面在 `default` 時顯示固定說明（SPEC-001 5.5）。v0.3（停等寬放）新增；**已核准（2026-11-15，O-3）** |
| `built_at` | datetime | 是 | 建表時間 |

類別紀錄（主鍵（`pace_version`, `seg_category`））：

| 欄位 | 型別 | 必填 | 說明 |
| --- | --- | --- | --- |
| `pace_version` | string | 是 | 所屬配速表 |
| `seg_category` | enum | 是 | 路段類別 |
| `speed_kmh` | float | 否 | 依 `method` 算出的配速，大於 0。`null` 表示該類別的路段數低於 `min_segments`，不得用其他類別的值代替 |
| `stop_ratio` | float | 否 | 停等比例：該類別可計時路段的 `short_stop_time_s` 總和 ÷ `moving_time_s` 總和，不小於 0，可以是 0。`speed_kmh` 是 `null` 時它也是 `null`，其他情形必有值。v0.3（停等寬放）新增 |
| `n_segments` | int | 是 | 用到的路段數 |

不變條件：

1. 每個 `seg_category`（`C1`、`C2`、`C3`）恰有一筆類別紀錄，沒有資料的類別也要有，`speed_kmh` 為 `null`。
2. `trip_ids` 只能是 `trip_role` 為 `pace` 的行程，不得包含 `holdout`；`n_trips` 等於 `trip_ids` 的個數。
3. 只使用符合契約 1 不變條件 4 的列。
4. `stop_ratio` 是 `null` 的情形恰好是 `speed_kmh` 是 `null` 的情形。v0.3（停等寬放）新增。
5. 表頭的 `margin_coeff` 等於以 `trip_ids` 這一批行程依 §6.1 的規則算出的值，所以 `speed_kmh`、`stop_ratio` 與 `margin_coeff` 來自同一批資料。v0.3（停等寬放）新增。這一條由產生者的測試檢查（SPEC-RESOLUTION-001 的 SB2-T9），不由契約驗證程式檢查：驗證程式不計算配速或 ETA。
6. `margin_basis` 只有 `loo_rule` 與 `default` 兩個值。是 `default` 時 `margin_coeff` 必為 0.20；是 `loo_rule` 時 `margin_coeff` 是 0.05 的倍數，而且不小於 0.05。v0.3（停等寬放）新增（第二輪聚焦審查後補上）。表頭沒有計入的折數，所以 `margin_basis` 是否正確（計入的折數少於 8 才是 `default`）由產生者的測試檢查，不由契約驗證程式檢查。
7. `pace_version` 符合樣式：`research-` 或 `user-` 加兩位以上的數字。v0.3（停等寬放）新增（第二輪聚焦審查後補上）。

**契約 4：ETA Output（ETA 輸出）。** 產生者 `pace`；使用者 `sources`、Validator、介面。一次計算（一個 `plan_id`）產生一筆表頭與每個路段一列。

表頭（主鍵 `plan_id`）：

| 欄位 | 型別 | 必填 | 說明 |
| --- | --- | --- | --- |
| `plan_id` | string | 是 | 這次計算的代號 |
| `route_id` | string | 是 | 路線代號 |
| `departure_time` | datetime | 是 | 出發時間，也是起點檢查點的抵達時間 |
| `status` | enum | 是 | `ok` 或 `unknown` |
| `unknown_reason` | string | 視 `status` | `status` 為 `unknown` 時必填，例如路線上有路段類別沒有配速；`status` 為 `ok` 時必為 `null` |
| `margin_coeff` | float | 是 | 餘裕係數，沒有單位，不小於 0.05（和契約 3 一致）。這裡保留實際採用的值，供追溯：值必須等於所用配速表（`pace_version`）表頭的 `margin_coeff`（§6.1）。v0.3（停等寬放）新增這個限制；已核准（2026-11-15，O-3） |
| `breaks` | list | 是 | 排定的休息，每筆含 `after_checkpoint_id` 與 `duration_s`；沒有休息時為空的 list |
| `pace_version` | string | 是 | 使用的配速表版本 |
| `catalog_version` | string | 是 | 使用的路線目錄版本 |
| `computed_at` | datetime | 是 | 計算時間 |

每個路段一列（主鍵（`plan_id`, `seg_index`））：

| 欄位 | 型別 | 必填 | 說明 |
| --- | --- | --- | --- |
| `plan_id` | string | 是 | 所屬的計算 |
| `seg_index` | int | 是 | 路段順序，對應路線路段的 `seg_index` |
| `typ_seg_time_s` | float | 否 | 這個路段的典型移動時間：路段長度 ÷ 該類別的配速 |
| `stop_allow_s` | float | 否 | 這個路段的非計畫性停等寬放：該類別的 `stop_ratio` × `typ_seg_time_s`，不小於 0。`status` 為 `unknown` 時為 `null`。v0.3（停等寬放）新增 |
| `break_time_s` | float | 是 | 進入這個路段之前已排定的休息時間累計；沒有休息時為 0 |
| `eta_typ` | datetime | 否 | 抵達路段終點的典型時間：`departure_time` + 累計的（`typ_seg_time_s` + `stop_allow_s`）+ `break_time_s`。v0.3（停等寬放）加入 `stop_allow_s` |
| `eta_safe` | datetime | 否 | 保守估計：`eta_typ` + `margin_coeff` × 累計的（`typ_seg_time_s` + `stop_allow_s`）。休息不乘餘裕係數。不是 P90。v0.3（停等寬放）加入 `stop_allow_s` |

**檢查點、休息與 ETA 的關聯（不變條件）。** 以下 n 是路線的 `n_segments`，c 是檢查點的 `after_seg_count`。

1. 每個 `plan_id` 恰有 n 列，`seg_index` 從 0 到 n − 1，不論 `status` 為何。
2. 休息的 `after_checkpoint_id` 必須是同一條路線的檢查點，而且 0 < c < n：起點與終點不排休息。`duration_s` 大於 0，同一個檢查點最多一筆休息。
3. 路段 k 的 `break_time_s` 等於所有 c ≤ k 的休息的 `duration_s` 總和。休息發生在抵達檢查點之後，所以只延後 `seg_index` ≥ c 的路段。
4. 檢查點的抵達時間：c 為 0 時是 `departure_time`；其他情況取 `seg_index` 等於 c − 1 那一列的 `eta_typ` 與 `eta_safe`。這個時間不含在該檢查點本身的休息。
5. `status` 為 `ok` 時，`eta_typ` 隨 `seg_index` 不遞減，而且每一列的 `eta_safe` 不早於 `eta_typ`。
6. `status` 為 `unknown` 時，所有列的 `typ_seg_time_s`、`stop_allow_s`、`eta_typ`、`eta_safe` 都是 `null`，不輸出部分估算的時間；`break_time_s` 仍照填。
7. 路線上任一路段的類別在配速表中 `speed_kmh` 為 `null` 時，`status` 必為 `unknown`。
8. `status` 為 `ok` 時（v0.3，停等寬放新增；時間的比對容許 1 秒）：每一列的 `stop_allow_s` 等於該類別的 `stop_ratio` × `typ_seg_time_s`；相鄰兩列 `eta_typ` 的差等於後一列的 `typ_seg_time_s` + `stop_allow_s`，加上兩列 `break_time_s` 的差（新排入的休息）；每一列的 `eta_safe` − `eta_typ` 等於 `margin_coeff` × 到這一列為止累計的（`typ_seg_time_s` + `stop_allow_s`）。
9. 表頭的 `margin_coeff` 等於 `pace_version` 所指配速表表頭的 `margin_coeff`。v0.3（停等寬放）新增。

**ID 關聯。**

| 來源欄位 | 指向 |
| --- | --- |
| 衍生路段表的 `route_id` | 路線的 `route_id` |
| 路線的 `source_trip_id`、配速表的 `trip_ids` | 衍生路段表的 `trip_id` |
| 路線的 `snapshot_id` | 路線快照（契約之外） |
| 檢查點的 `route_id`、路線路段的 `route_id` | 路線的 `route_id` |
| ETA 表頭的 `route_id` 與 `catalog_version` | 路線與路線目錄的版本 |
| ETA 表頭的 `pace_version` | 配速表的表頭 |
| ETA 路段列的 `plan_id` | ETA 表頭 |
| ETA 路段列的 `seg_index` | 同一條路線的路線路段 |
| ETA `breaks` 的 `after_checkpoint_id` | 同一條路線的檢查點 |

### 歷史 GPX 保存區（SPEC-ING）

本小節描述 SPEC-ING v1 在其 phase acceptance 時的設計：`docs/governance/records/decisions/derivation-spec-ing.md` 第 5 節的 DD-ING-1～DD-ING-14 與第 16～19 節的 CL-ING-1～CL-ING-11；phase acceptance 是 `docs/governance/records/decisions/decision-20261203-spec-ing-phase-acceptance.md`（commit `7270d48`，接受的整合 subject 是 `ad8c104`）。它是上面「資料處理流程（GPX）」第 5、6 項的設計。實作與執行的情形見 §9.7，已知限制見 §12。

- **模組位置**（DD-ING-1；derivation 第 4 節第 2 項）：程式放在新的套件 `src/moto_copilot/history/`，只匯入 `ingest`、`pace`、`contracts` 的既有函式，不修改 `ingest/`、`pace/`、`contracts/`，也不在其中新增檔。那些檔屬 E1 凍結的程式指紋（FM-6），新增檔會改變凍結的指紋鍵集合（D-39）。`history` 不連網、不寫 log、不讀環境變數，也不匯入 Planner、Validator 或任何語言模型的 client。
- **保存區的結構**（DD-ING-4、DD-ING-7、DD-ING-8 (1)(2)）：保存區是呼叫者提供的資料夾，`history` 沒有預設路徑。資料夾中有：
  - `store.json`：行程清單（格式 `moto-history-store/1`）。每趟只有 `trip_id`、`trip_role`（`pace`、`holdout`、`excluded`）、`content_sha256`、`track_sha256` 與 `origin`（`seed` 或 `upload`），另有清單對應的配速表版本 `pace_version`（`user-NN`）。不含檔名、路徑、日期時間或座標。
  - `gpx/`：配速行程的原始 GPX 位元組，以 `content_sha256` 命名，不保存原始檔名。
  - `rows/`：每個配速表版本的公開版衍生路段表（格式 `moto-history-rows/1`）。
  - `pace/`：每個版本的 `user-` 配速表。
  - `store.lock`：更新進行中才存在的鎖檔。

  保留行程與被排除的行程只保存代號、角色與（若有）內容雜湊；它們沒有 GPX 與路段列，也不在配速表與涵蓋度摘要中（DD-ING-6）。
- **以內容去重複**（DD-ING-2、CL-ING-1、CL-ING-2）：每個上傳檔有兩個鍵：檔案位元組的 SHA-256（`content_sha256`），以及讀出的帶時間軌跡點（經緯度取小數 6 位、時間戳記取小數 3 位）依序串接後的 SHA-256（`track_sha256`）。位元組等於清單中任何項目或同一批中先處理的檔，或軌跡等於任何配速行程或同一批中先被接受的檔，就是重複，略過不加入。同一批依 `content_sha256` 由小到大處理；每個檔的判定先後是：與保留行程或被排除行程位元組相同 → 位元組重複 → 無法讀取 → 軌跡重複 → 接受。與保留行程或被排除行程位元組相同的檔略過，不重新歸為配速行程（上面第 5 項）；這些項目的雜湊是 `null`（未知）時不比對。去重複只涵蓋位元組或軌跡點相同的檔，同一趟以不同軌跡點重新匯出的檔不會被認出（DD-ING-2）。
- **行程清單接續編號**（DD-ING-5）：既有項目的 `trip_id` 與順序不變。被接受的檔依 `content_sha256` 由小到大，從清單中**所有角色**的最大號加 1 開始編號，保留行程與被排除行程的代號也不重用；所以重複上傳、改檔名或改變上傳順序，都不會讓既有的行程換編號。編號超過 `T999` 時整批拒絕；沒有任何檔被接受時，清單與配速表都不變。
- **讀取與 50 MB 上限**（DD-ING-3、DD-ING-13）：單一檔案超過 50 MB（`MAX_FILE_BYTES`）不解析，記為無法讀取。其他無法讀取的原因是：不是可讀取的 GPX 檔、檔案中沒有帶時間的軌跡點、裁掉起點與終點附近的路段之後太短。介面只顯示各原因的檔數，不列出檔名。
- **Profile 更新**（DD-ING-6）：有檔被接受時，以清單中全部配速行程重建公開版的衍生路段表與新的 `user-NN` 配速表；各類別的最低路段數是 30，與 §6.1 的暫行值相同。沒有任何計時路段，或衍生路段表不合格時，整次更新取消，保存區不變。某個類別的路段不足時，該類別沒有速度，經過它的路線 ETA 是 UNKNOWN。
- **寫入與讀取的 fail closed**（DD-ING-7、CL-ING-4）：更新開始時以排他的方式建立 `store.lock`，它已存在時什麼都不寫。寫入的順序是 `gpx/`、`rows/`、`pace/`，最後以暫存檔加原子取代更新 `store.json`。讀取時，鎖檔存在、或版本與檔案不一致，都不回傳任何配速表。程式不刪除、不覆寫任何檔（`store.json` 的取代與 `store.lock` 的刪除除外），中途失敗留下的檔不自動清除，處理方式見 §12。
- **保留行程與被排除的行程**（DD-ING-10、DD-ING-11；derivation 第 4 節第 4 項）：程式不開啟、不雜湊、不 stat 行程清單中非配速行程所指的檔。由既有的行程對照表建立保存區時（`python -m moto_copilot.history seed`），它們的雜湊只能由呼叫者另外提供，沒有提供時是 `null`。提供給規劃的軌跡（`tracks`）只接受配速表表頭中的行程代號。
- **介面**（DD-ING-12、DD-ING-13）：Profile 區提供多檔上傳與「更新 Profile」按鈕。畫面不列出任何檔名；處理之後清除上傳元件，不把位元組或檔名放進 session state。Profile 更新之後，舊的規劃結果標為過期（CR-P6）。app 使用哪一個保存區由入口的設定提供，不在 SPEC-ING 的接受範圍內（phase acceptance 第 2 節）。
- **隱私**（DD-ING-8）：保存區的內容不送第三方：`history` 不連網，軌跡只交給本機的涵蓋比例計算；送給語言模型的內容不因保存區而改變（LM-6）。正式入口的部署只限騎士自己的電腦（`server.address = "localhost"`）；公開的 demo site 只放示範入口，沒有保存區，也沒有上傳元件。上傳的位元組在處理前存在 Streamlit 的上傳元件中；框架在單一檔案超過 1 MiB 時會先寫入作業系統的暫存目錄，這一點沒有重新實測（DD-ING-8 (4)）。本小節描述的只是保存區的性質，不表示產品的所有資料都留在本機。
- **用語**（DD-ING-14）：配速表的保守估計 `ETA_safe` 不是百分位數；去重複的規則、軌跡雜湊與 50 MB 上限是 MVP 的設定，沒有以真實資料驗證。

## 6. AI / Analytics

### 6.1 配速、ETA 與安全餘裕

本節的定義與算式在 2026-11-15 定案（SB-2，專題負責人批准每個類別一個停等比例的做法；[SPEC-RESOLUTION-001](docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md) 第 1 節與第 8 節）。**已實作（以合成資料測試）**：停等事件與三種分類在 `ingest`（SPEC-B1 的 #9），配速表的停等比例、分級門檻、餘裕係數與版本在 `pace`（#10），ETA 的停等寬放與安全餘裕在 `pace`（#11）；SPEC-B1 在 2026-11-18 phase-accepted（`docs/governance/records/decisions/decision-20261118-spec-b1-phase-acceptance.md`）。以真實行程執行這些程式的有 E1 凍結前的重建與研究用配速表的建立（`docs/governance/records/worklog/20261120-e1-freeze.md` 第 9 節），以及 E1 Lite 在 2026-11-28 的正式執行（`docs/governance/records/worklog/20261128-e1-run.md`）；以真實行程估計 ETA 的誤差是 E1 Lite 的工作，它的結果見 §11。

**時間的定義。**

| 名稱 | 定義 | 算進哪裡 |
| --- | --- | --- |
| 停等事件 | 連續的「停止」步合成一個事件，長度是這些步的時間總和。停止步的判定不變：低於 3 km/h，或記錄中斷超過 10 秒且位移不到 50 m | — |
| 疑似 GPS 假停留 | 長度不到 3 秒的停等事件。多半是位置重複一筆造成的；程式無法逐一證實，所以稱為「疑似」 | 移動時間（不加里程） |
| 移動時間 | 行進的時間加上疑似 GPS 假停留的時間 | 配速表的速度；E1 Lite 的移動時間比較 |
| 短停留 | 長度 3 秒以上、不到 180 秒的停等事件：紅燈、車流、路口 | 非計畫性停等寬放的依據 |
| 長停留 | 180 秒以上的停等事件：休息、加油、拍照 | 不進配速表，不進寬放，不進誤差。規劃時沒有安排的長停留，ETA 不會包含 |
| 非計畫性停等寬放 | 規劃時加在每個路段典型移動時間上的短停留估計，由配速行程的短停留算出 | `ETA_typ` |
| 安排的休息與加油 | 騎士當次指定，或依 Rider Profile 排入的休息；加油停留的長度來自 Rider Profile。不由模型預測 | `ETA_typ`，以 `breaks` 表示；不乘餘裕係數 |
| 安全餘裕 | 餘裕係數乘上到這一點為止的典型騎乘時間 | 只加在 `ETA_safe` |

- **配速表。** 只用配速行程中可計時的路段，每個路段類別（C1／C2／C3）各算兩個數字：配速 `speed`（各路段移動速度的中位數，不加權；不變）與停等比例 `stop_ratio`（該類別的短停留總和 ÷ 移動時間總和）。這是「基礎配速分析」，不是迴歸或分位數模型。

**路段時間、抵達時間與安全餘裕的算式。**

```text
每個路段 s（類別 c）：
  typ_mov(s)    = length(s) ÷ speed(c)                 典型移動時間
  stop_allow(s) = stop_ratio(c) × typ_mov(s)           非計畫性停等寬放
  typ_ride(s)   = typ_mov(s) + stop_allow(s)           典型騎乘時間

到第 k 段終點：
  RIDE(k)     = Σ(s ≤ k) typ_ride(s)
  BREAK(k)    = 在第 k 段終點之前已排入的休息與加油時間總和
  ETA_typ(k)  = 出發時間 + RIDE(k) + BREAK(k)
  ETA_safe(k) = ETA_typ(k) + margin_coeff × RIDE(k)

配速表：
  speed(c)      = 各路段 length ÷ moving_time 的未加權中位數
  stop_ratio(c) = Σ short_stop_time ÷ Σ moving_time    （合併計算）
```

- **不重複計算的四條規則。** (1) 疑似 GPS 假停留只進移動時間，不進寬放。(2) 短停留只進寬放，不進速度。(3) 長停留、安排的休息與加油只以 `breaks` 進入 `ETA_typ`；它們不乘餘裕係數，也不進寬放。(4) 餘裕係數在加入寬放之後才決定，所以它只反映寬放沒有解釋的差距。
- **餘裕係數的規則。** 對配速行程做留一趟：每一趟的實際騎乘時間（移動加短停留）和預測的 `RIDE` 比較。`margin_coeff` 取 0.05 的倍數中最小的一個，使得「實際騎乘時間 ≤ 預測 × (1 + `margin_coeff`)」除了最多兩趟之外都成立；下限 0.05。留一趟的程序：(1) 每一折以其餘行程的 `curvature_deg_per_km` 依下一項的三分位規則重算分級門檻並重新分類，只用契約 1 的欄位，不需要重跑 `ingest`；(2) 被拿掉的那一趟有任何類別算不出配速時，這一折不計入；(3)「可用的行程」指計入的折數，少於 8 時用預設的 0.20，介面要說明這是預設值，不是由資料得出的。不使用保留行程。它是描述性的設定值，沒有覆蓋率的保證。
- **分級門檻的規則。** 取表頭 `trip_ids` 的行程中品質為 `ok` 的路段的 `curvature_deg_per_km`，排序後取三分之一與三分之二位置的值，各四捨五入到 5 度／km（沿用 M1 Spike 與檢查 C2 的規則）。每次建立配速表都重算，`research-` 與 `user-` 相同；結果寫在表頭的 `category_scheme`。留一趟的每一折用同一條規則，母體是那一折其餘的行程。這一項已核准（2026-11-15，Q-4）。實作寫出的 `category_scheme` 格式是 `curv-tercile-<c1_max>-<c2_max>`，兩個值寫成整數（`docs/governance/records/decisions/derivation-spec-b1.md` 的 CL-B1-4 第 4 項；§5 契約 3）。
- **餘裕係數隨配速表一起重建。** 每次建立配速表時，以同一批行程依上面的規則算出 `margin_coeff`，寫在配速表的表頭（契約 3，§5）。`speed`、`stop_ratio` 與 `margin_coeff` 因此永遠來自同一批資料，不會出現更新了速度與停等比例、卻沿用舊餘裕係數的情形。資料算出來的值也可能剛好是 0.20，所以餘裕係數是不是預設值另以表頭的 `margin_basis` 標示（已核准，2026-11-15，O-3；§5）。
- **研究用與使用者的 Profile 分開。** `pace_version` 分兩種。`research-` 開頭的是研究凍結的配速表：由凍結用的腳本建立；E1 Lite 與 E2 只讀凍結清單指定的那一個版本（§6.2、§6.3）。`user-` 開頭的是介面上傳歷史 GPX 後重建的配速表，不影響研究用的版本。**兩種都不改寫**：每次建立都是新的版本、新的檔案；編號在兩種開頭各自遞增。「`user-` 版本也不改寫」已核准（2026-11-15，Q-4）。**Profile 的版本（2026-11-15，Q-4 的裁決）。** (1) 使用者每次更新 Profile，可以重新計算分級門檻與配速參數；必須產生新的版本，不覆寫舊的版本。(2) E1／E2 的凍結 Profile 完全獨立：它是 `research-` 開頭的版本，不會被任何 Profile 更新修改，E1 Lite 與 E2 只讀凍結清單指定的那一個版本。(3) 版本可以追溯：輸入資料（表頭的 `trip_ids` 與 `ingest_version`）、門檻（`category_scheme`）、配速（各類別的 `speed_kmh`）、停等比例（`stop_ratio`）、餘裕係數（`margin_coeff` 與 `margin_basis`）、建立時間（`built_at`）；不需要新增欄位。產品的規劃用 `built_at` 最晚的 `user-` 版本；沒有時用凍結清單指定的 `research-` 版本。`pace_version` 的格式是開頭加兩位以上的數字，依建立順序遞增（已核准，2026-11-15，O-3；§5）；它是契約 3 既有的主鍵，沒有新增欄位。兩種配速表用同一個契約、同一個建立程序與同一條餘裕係數規則，只差在開頭與有沒有凍結清單：`research-` 的版本另外由凍結清單記錄 SHA-256 並在執行前核對，`user-` 沒有凍結清單。契約 4 只記版本字串，單看契約資料無法確認一份 ETA 用的是哪一份配速表檔案（§12）。凍結清單除了 `pace_version`，另記研究用配速表檔案與它所用的衍生路段表的 SHA-256；E1 Lite、E2 的腳本執行前核對，不符就停止。凍結用的腳本遇到既有的 `research-` 版本時報錯，不覆寫。
- **介面的說明。** 介面不顯示寬放的秒數，只在抵達時間旁加一句固定文字：「抵達時間已包含路上短暫停等（紅燈、車流）的估計，以及排入的休息與加油；不包含沒有安排的長時間停留。」

兩個門檻的依據：配速行程的停等事件中，1 秒的有 2,234 次，行進中不可能停 1–2 秒，所以以 3 秒為界；180 秒和檢查 C2 相同，當時在執行前寫定。SPEC-RESOLUTION-001 的裁決核准的是三個欄位：`short_stop_time_s`、`stop_ratio`、`stop_allow_s`。由裁決推導的細節已在 2026-11-15 另外核准（O-3）：配速表表頭的 `margin_coeff`、`margin_basis`（`loo_rule` 或 `default`）與 `pace_version` 的格式；ETA 輸出的表頭保留實際採用的 `margin_coeff`（§5 契約 3、契約 4；`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 5.3 節）。

用語限制：`ETA_safe` 是**加了安全餘裕的保守估計**，不是 P90，也沒有經過 conformal 校正。文件、介面、簡報與報告都不得稱它為 P90、分位數或有覆蓋率保證的區間。E1 Lite 只會報告「實際時間落在保守估計內的趟數」這個描述性數字。

**CR-01 檢查 C2 的發現（2026-11-15）。** 這是技術檢查，不是 E1 Lite 的結果：只用 16 趟配速行程做留一趟，保留行程沒有讀取，過關條件在執行前寫定。判定是 **FAIL**。完整數字在 `docs/cr/CR-01-appendix/checks_data.md`。它用的資料與方法和 E1 Lite 在配速行程上的留一趟相同，對 E1 Lite 的影響記在 §6.2。

| 項目 | 結果 |
| --- | --- |
| 條件 (a)：低曲率路段的 MAPE 不超過中高曲率路段的 MAPE 加 5 個百分點 | 不通過：低曲率（C1）20.2%，高於中高曲率（C2＋C3）的 10.2% 加 5 個百分點（15.2%） |
| 條件 (b)：整趟移動時間的平均帶符號誤差在 ±10% 之內 | 通過：−4.7%（MAPE 8.1%；單一速度的 baseline 是 17.7%） |
| 低曲率路段 | 預測偏樂觀，平均 −16.2%。只依曲率分類時，直路類別混了不同性質的道路 |
| 中高曲率路段 | 沒有系統性偏差，平均 −0.3% |
| 把短停留（每次不到 3 分鐘）算進實際時間 | 整趟誤差 −19.1%，幾乎每一趟都偏樂觀。短停留相當於移動時間的 17.0% |
| 分級門檻 | 留一趟的 16 次出現 12 組不同的門檻，門檻不穩定 |

- **對規則 1 的影響。** 檢查 C2 當時的 ETA（也是當時 Spike 版的算法）只算移動時間與排定的休息，所以實際抵達時間會比估計晚約兩成。停等寬放已經定義（本節開頭），並已實作（以合成資料測試，SPEC-B1 的 #10、#11）；以真實行程評估加了寬放之後的 ETA 是 E1 Lite 的工作；E1 Lite 已在 2026-11-28 正式執行一次（結果見 §11），規則 1 的可信度仍是已知限制（§12）。
- **停等寬放是 Must（審查處置 P-2；定義在 2026-11-15 定案）。** 定義與算式見本節開頭。順序與限制：(1) 先修正 `ingest` 的疑似 GPS 假停留（下一項），重建衍生路段表與配速表，速度會低約 3%；凍結之前的重建只處理配速行程，保留行程與被排除的行程的檔案不開啟（§5 契約 1、§6.2）；(2) `speed`、`stop_ratio`、`margin_coeff` 與分級門檻只由配速行程決定，不讀保留行程，也不得用保留行程調整；(3) 這些參數在正式 E1 之前凍結成一份 `research-` 配速表（§6.2）。已核准的契約變更：契約 1 新增 `short_stop_time_s`，契約 3 新增 `stop_ratio`，契約 4 新增 `stop_allow_s`（§5）；契約 3 表頭的 `margin_coeff`、`margin_basis` 與 `pace_version` 的格式是由裁決推導的，已核准（2026-11-15，O-3）。這些都已實作（以合成資料測試，SPEC-B1 的 #7、#10、#11）。回歸檢查（只用配速行程，實作後執行一次）：記錄範圍內騎乘時間誤差的留一趟平均帶符號誤差在 ±10% 之內。這個門檻訂於試算之後（試算是 −3.7%），不是獨立的檢查。沒通過時可以用配速行程檢查實作是否有誤，結果照實寫入限制；不得因此改用保留行程，也不得更換模型而不留紀錄。現況：回歸檢查（G-REG）已在 2026-11-20 的 E1 凍結之前以 16 趟配速行程執行一次，16 折計入，平均帶符號誤差 −3.7%，在 ±10% 之內，判定 PASS（`docs/governance/records/worklog/20261120-e1-freeze.md` 第 9.2、9.3 節）。這是凍結前的技術檢查，不是 E1 Lite 的結果。
- **`ingest` 的已知問題。** `ingest` 的 Spike 版把疑似 GPS 假停留算成停留。配速行程中長度 1 秒的停等事件有 2,234 次；以 3 秒為界時，疑似 GPS 假停留共 2,491 次，占現行移動時間的 3.5%。這些檢查都沒有修改 `src/`，修正排入 Tickets，而且排在停等寬放之前（審查處置 P-2）。現況：這個問題已由 SPEC-B1 的 #9 修正（以合成資料測試）：不到 3 秒的停等事件算進移動時間。

**停等寬放的試算（預覽，2026-11-15）。** 這是提案的依據，**不是 E1 Lite 的結果，也不是事前預測**：只用 16 趟配速行程做留一趟，保留行程沒有讀取；這些行程已經在檢查 C2 用過。試算在當時的 `ingest` 之上模擬疑似 GPS 假停留的修正，沒有修改 `src/`；正式的參數要由實作後的程式以同樣的程序重算，數值可能略有不同。現況：實作後的程式在 2026-11-20 以 16 趟配速行程建立了研究用配速表 `research-01`，它的檔案不進 git，凍結清單記錄它的 SHA-256（`experiments/freeze/FM-20261120-01.json`；`docs/governance/records/worklog/20261120-e1-freeze.md` 第 9 節）。定義、候選做法與選擇規則都在執行前寫進腳本（`experiments/cr01_checks/data_sb2_stop_allowance.py`）。表中的「騎乘時間」是移動時間加短停留。SPEC-RESOLUTION-001 把三種候選做法稱為 M1–M3，裁決採用的是 M2（每個類別一個比例）；這些代號和 §6.2 的 M1（個人配速表）無關，本文件不使用。留一趟每一折都重算分級門檻；實際計入的折數是 ≥14，16 趟中有 <3 趟因為被拿掉時有類別算不出配速，沒有計入。

| 項目 | 數值 |
| --- | --- |
| 疑似 GPS 假停留（不到 3 秒） | 2,491 次，占現行移動時間的 3.5% |
| 短停留（3 秒以上、不到 180 秒） | 326 次（全部路段的事件數） |
| 短停留 ÷ 移動時間：全部／C1／C2／C3 | 13.5%／14.4%／23.4%／4.8% |
| 各趟的短停留 ÷ 移動時間：第一四分位／中位數／第三四分位 | 9.0%／12.4%／21.0% |
| 移動時間的誤差（修正疑似 GPS 假停留之後；不含寬放） | MAPE 8.3%，平均帶符號誤差 −4.5% |
| 騎乘時間的誤差：不加寬放 | MAPE 16.0%，平均帶符號誤差 −16.0% |
| 騎乘時間的誤差：全部類別共用一個比例（不採用） | MAPE 10.2%，平均帶符號誤差 −4.7% |
| 騎乘時間的誤差：**每個類別一個比例（採用）** | **MAPE 9.5%，平均帶符號誤差 −3.7%** |
| 騎乘時間的誤差：每公里固定秒數（8.3 秒／km；不採用） | MAPE 10.8%，平均帶符號誤差 −3.6% |
| 騎乘時間的誤差：基準 B0（單一移動速度：全部可計時路段速度的不加權中位數；不加寬放） | MAPE 21.2%，平均帶符號誤差 −10.3% |
| 騎乘時間的誤差：基準 B1（單一騎乘速度：里程 ÷ 騎乘時間） | MAPE 17.2%，平均帶符號誤差 +5.0% |
| 餘裕係數（三種候選做法依規則得到的值） | 0.20，和先前的暫定值相同；實際騎乘時間落在保守估計內的趟數 ≥14 |

要注意的事：停等比例由不多於 326 次短停留決定（326 是全部路段的短停留事件數，比例只用可計時的路段，確切的次數沒有另外算），分到三個類別之後更少；中曲率類別（C2）的 23.4% 和高曲率類別（C3）的 4.8% 相差很大，可能受少數幾次停留影響。每個類別一個比例只比全部共用一個比例好 0.7 個百分點。分級門檻不穩定（§13.5 R25）也會帶到 `stop_ratio`（§12）。試算沒有使用檢查 C2 的 19.1% 作為係數：它含疑似 GPS 假停留，而且是誤差，不是比例。

| 任務 | MVP 方法 | Baseline | 指標 |
| --- | --- | --- | --- |
| 路段與整趟時間估計 | 依路段類別的個人配速表（配速與停等比例） | B0 單一移動速度（全部可計時路段速度的不加權中位數；對移動時間）；B1 單一騎乘速度（對記錄範圍內的騎乘時間），另加一列對照（§6.2）；路線引擎的時間另外列出 | 移動時間、記錄範圍內騎乘時間各自的 MAE、MAPE 與平均帶符號誤差（§6.2） |
| 保守估計 | 典型估計＋安全餘裕 | — | 實際騎乘時間落在保守估計內的趟數（描述性） |
| 風險判定 | 透明規則（§4.2） | — | 由 E2 的封路題與資料缺失題檢查 |
| Agent 整體 | Planner＋工具＋Validator | 只用 LLM；LLM＋工具 | 見 §6.3 |

Should：多元迴歸與 LightGBM 作為 E1 Lite 的額外比較列。Won't：分位數損失的 P50／P90 模型與 conformal 校正。

### 6.2 E1 Lite：基本 ETA baseline 比較

問題（研究問題 1）：依路段類別的個人配速表估計騎乘時間，誤差有多大？在山路段與沒騎過的路上，和單一平均速度、路線引擎的時間相比如何？CR-01 的文件把這個實驗簡稱 E1。

現況（2026-12-05，程式基線 `058b19e`）：E1 Lite 的程式（`experiments/e1_lite/`，自 `b4ed9c6` 起沒有修改）與分析計畫已由凍結清單 `FM-20261120-01` 凍結（2026-11-20）。依專題負責人的 D-4、D-10、D-11、D-16（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 1、2、4、6 節），E1 Lite 在 2026-11-28 依凍結清單正式執行一次：先以配速行程產生報告，再讀保留行程一次產生最後的報告；兩份公開的結果表（只有彙總，不含行程代號、座標或檔名）在 `experiments/e1_lite/results/pace_only/` 與 `final/`，執行紀錄是 `docs/governance/records/worklog/20261128-e1-run.md`，independent audit 是 `docs/governance/records/audit/20261128-e1-run-c1-r1.md`（PASS）。凍結時地標檔是 `landmarks: null`，路線引擎的時間因此全部未比較（`docs/governance/records/decisions/decision-20261120-e1-freeze-preparation.md` 的 G-10）。結果的數字只寫在 §11，本節是設計。

| 項目 | 設計 |
| --- | --- |
| 資料 | 16 趟配速行程；4 趟保留行程在最後才讀取（規則見下） |
| 評估單位 | 整趟，不再限於示範路段。「整趟」指一個 GPX 檔裁切後的記錄範圍，也就是騎士記錄的一段行程；時間上是這個範圍內移動時間加短停留的總和。它**不是門到門的總歷時**：不含長停留，也不含兩個檔案之間的時間。報告與簡報都要寫明這個定義。多數檔案是單向的一段，不是從家裡出發再回到家的一天，所以 E1 Lite 不驗證來回行程回到出發點的時間 |
| 驗證方式 | 留一趟交叉驗證：每次拿掉一趟配速行程，用其餘配速行程建配速表，預測被拿掉那一趟。分級門檻、配速表（配速與停等比例）與餘裕係數凍結成一份 `research-` 配速表之後，才在保留行程上報告 |
| 比較對象 | 兩種比較，分開報告（2026-11-15 定案）。(1) **移動時間**（保留）：預測是各路段典型移動時間的總和，實際是 `moving_time_s` 的總和；基準 B0 是單一移動速度：全部可計時路段速度的不加權中位數（和檢查 C2、試算一致；研究問題 1 所說的「單一平均速度」指的就是它）。回答個人配速表本身準不準。(2) **記錄範圍內的騎乘時間誤差**（新增）：預測是各路段典型騎乘時間（移動加停等寬放）的總和，實際是 `moving_time_s` 加 `short_stop_time_s` 的總和；基準 B1 是單一騎乘速度（里程 ÷ 騎乘時間）。另加一列對照：單一中位數速度 ×（1 ＋全部類別共用的停等比例），它和個人配速表只差在有沒有分類。回答不含長停留的騎乘時間準不準。兩種比較的 M1 都是個人配速表。路線引擎的時間只在可以取得的路段另列（見下）。各項分開報告，不混淆比較對象 |
| 分層報告 | 山路的代理（中高曲率，C2＋C3）與低曲率（C1）路段分開；熟悉與不熟悉的路分開，依行程和其他歷史軌跡重疊的比例區分 |
| Should | 多元迴歸作為一列比較；LightGBM |
| 指標 | 兩種比較各自的 MAE、MAPE 與平均帶符號誤差，以趟為單位，只算可計時的路段，並依類別分層。騎乘時間誤差另報告「實際騎乘時間 ≤ 預測 × (1 + `margin_coeff`)」的趟數，只作描述。長停留不在任何一種比較裡；門到門的總歷時不評估 |
| 分析計畫 | 指標、分層（熟悉與不熟悉的分界、`suspect` 路段的處理）、baseline、時間定義、分級門檻在每一折是否重算、餘裕係數怎麼定、路線引擎時間的路段選取規則，要在讀取任何保留行程的時間之前寫定並記錄日期，之後不改。兩種時間的定義、基準 B0 與 B1、騎乘時間的對照列、餘裕係數的規則與它的留一趟程序（每一折重算分級門檻；算不出配速的折不計入）已在 2026-11-15 寫定（§6.1），要寫入分析計畫；E1 Lite 在配速行程上的留一趟用同一個程序（每一折重算分級門檻；和檢查 C2 相同）。其餘項目當時尚未寫定；現況：分析計畫 `E1-AP-v1`（`experiments/e1_lite/ANALYSIS_PLAN.md`，寫定日期 2026-11-18）已寫定，並在 2026-11-20 由凍結清單 `experiments/freeze/FM-20261120-01.json` 凍結（SPEC-E1，`docs/governance/records/decisions/decision-20261119-spec-e1-phase-acceptance.md`；`docs/governance/records/worklog/20261120-e1-freeze.md`）。分析計畫寫定並記錄日期是 12/5 的凍結項目之一（§9.3）。任一分層少於 3 趟時只列趟數，不下結論 |

**參數的來源與凍結（2026-11-15 裁決）。** 配速、`stop_ratio`、`margin_coeff` 與分級門檻都只由 16 趟配速行程決定，在讀取保留行程之前、正式 E1 之前凍結成一份 `research-` 開頭的配速表。4 趟保留行程由隔離的評估腳本在凍結之後讀取，產生一份封存的衍生資料，供兩個用途：E2 真實行程題的 Oracle 答案（§6.3）與 E1 Lite 的最後報告；之後不再讀原始檔。依 D-6（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 1、2 節），E2 v1 不出真實行程題，封存資料中 E2 的部分定為「無」，這份資料只用於 E1 Lite 的最後報告。保留行程**不用來調整任何參數**。E1 與 E2 的腳本只讀凍結清單指定的那一個 `research-` 版本，拒絕 `user-` 版本；介面更新 Profile 只產生 `user-` 版本，不改寫研究用的檔案（§6.1）。凍結清單另記研究用配速表檔案與它所用的衍生路段表的 SHA-256，腳本執行前核對，不符就停止；凍結用的腳本遇到既有的 `research-` 版本時報錯，不覆寫。凍結之前，`ingest` 與配速表的重建只處理配速行程：保留行程與被排除的行程的檔案不開啟，衍生路段表中沒有 `trip_role = holdout` 的列；保留行程的列在凍結之後由隔離的評估腳本以凍結的 `ingest_version` 產生（§5 契約 1）。

待驗證的假設 H1：在山路的代理路段（C2＋C3），就移動時間的比較而言，M1 的 MAPE 低於 B0。整趟與低曲率路段的誤差是診斷，用來判斷規則 1 可不可信。這個設定來自 CR-01 第 8 節，寫於檢查 C2 執行之前。H1 以 16 趟配速行程的留一趟判定；這是開發數字，不是事前預測（見下一段）。4 趟保留行程的結果只作描述，不用來判定假設。移動時間的定義在 2026-11-15 依配速行程的分布修訂過（3 秒的門檻，§6.1），晚於檢查 C2。

檢查 C2 已經在同一批 16 趟配速行程上、以同一種留一趟方法算過這些數字（§6.1）。所以 E1 Lite 在配速行程上的數字不是事前預測：H1 在這部分已經被預覽，之後依 C2 所做的任何調整（停等寬放、`ingest` 的修正、分級）也都以這 16 趟為依據，調整後的留一趟誤差會偏樂觀。只有 4 趟保留行程的評估是第一次看，而且有下面記錄的污染。期末報告把兩者分開列，不把配速行程的留一趟結果稱為獨立驗證。

比較對象的限制（CR-01 D4）：不宣稱個人配速比 Google Maps 或一般導航準。路線引擎的時間是引擎自己的估計，不代表 Google Maps 或一般導航；它和個人配速的時間定義可能不同，比較之前要先固定時間定義。私有 GPX 不得送到第三方，所以在沒有自架路線引擎的情況下，只能在兩個公開地標之間、行程完整經過的路段取得路線引擎的時間；取不到的行程如實報告為未比較。審查處置 P-6：路線引擎的時間只在兩個公開地標之間、時間定義相容的路段比較，不宣稱整趟的比較；路段的選取規則寫進分析計畫。

**保留行程的選取規則（2026-11-15 凍結，早於任何資料分析；CR-01 第 13 節）。**

1. 可選的行程是匯入清單中狀態為 `included` 的行程。2026-11-14 被排除的那一趟維持排除，等專題負責人重新裁決；它不進配速表，也不當保留行程。
2. 依 GPX 第一個軌跡點的時間排序，取最新的 K 趟為保留行程。K＝max（3, 可選行程數的 20% 無條件進位）。時間相同時依 `trip_id` 排序。
3. 選取只讀每個檔案的起始時間，不讀軌跡、速度或任何由騎乘時間導出的量。
4. 先前依示範路線指定的兩趟保留行程作廢（它們的時間從未被讀取），改依本規則重新歸類。
5. 正式 E1 Lite 之前不得讀取保留行程的時間。不得以保留行程調整模型、類別、餘裕係數、規則或風險門檻。之後新匯入的 GPX 一律歸為配速行程，除非另立一次有紀錄的重新指定。
6. 指定結果寫入版控外的私有清單；公開文件只記錄趟數與清單的雜湊。

套用結果（2026-11-15，只讀起始時間）：清單 21 趟，可選 20 趟，1 趟維持排除（審查處置 P-7 確認維持排除）。K＝4：保留行程 4 趟，配速行程 16 趟。先前的 2 趟保留行程改為配速行程。保留清單的 SHA-256：`17c33336b06b2fb114b48ae726f1416b6d4c97076776698dddf76689c5c18c02`。這個雜湊只用來證明清單之後沒有被改過，不是保密措施。第 1 條的「等專題負責人重新裁決」：專題負責人在 2026-11-20 以 AQ-2 決定維持原本排除的 1 趟（`docs/governance/records/decisions/decision-20261120-e1-freeze-preparation.md`）；E1 凍結前的角色核對以 16／4／1 通過（`docs/governance/records/worklog/20261120-e1-freeze.md` 第 9.2 節）。

**和 E2 Oracle 的先後順序（審查處置 P-5，2026-11-15）。** 第 5 條的先後順序裁決為：先凍結 E1 Lite 與 E2 的分析方法與模型設定（配速表版本、分級門檻、停等寬放、餘裕係數、規則的定義與設定值、三組的提示與工具），有 commit 可查；之後才由隔離的評估腳本使用保留行程，包含 E2 真實行程題的 Oracle 答案（§6.3）。隔離的評估腳本和開發用的程式分開，只讀取凍結的設定。禁止依保留行程的結果調整模型或規則。凍結之前，任何腳本都不得讀取保留行程的時間；Oracle 腳本只用配速行程開發。產品的 `ingest` 與重建流程在凍結之前也不開啟保留行程的檔案（§5 契約 1）。介面上傳歷史 GPX 時，內容和保留行程或被排除的行程相同的檔案以內容去重複略過，不重新歸為配速行程；第 5 條的「新匯入的 GPX」不包含這些檔案。

**已知的污染。** 新指定的 4 趟保留行程在 M1 Spike 中都當過配速行程：它們的時間曾被用來取分級門檻與建立 Spike 版的配速表，也出現在 M1 Review 的方法探索中，所以不是完全沒被看過的資料。處理方式：分級門檻、配速表與餘裕係數全部只用 16 趟配速行程重建；Spike 的數字不作為結果報告。這一點寫入期末報告的限制（§12）。

配速的計算方法（資料契約審查 DC-10）：先採用不加權的中位數。M1 Spike 可以用配速表使用的行程比較「不加權」與「依長度加權」；方法與設定在正式的 E1 Lite 驗證之前固定，之後不再更動。保留給 E2 Oracle 的行程（`holdout`）不得用來選方法或調整設定。B0 與 M1 的比較只使用公開版衍生路段表的欄位；但 E1 凍結時公開版衍生路段表依專題負責人的決定（A-6）沒有進 git，所以這部分目前只能以版控外的檔案重現（凍結清單記錄它的 SHA-256；`docs/governance/records/decisions/decision-20261120-e1-freeze-preparation.md`）。熟悉與不熟悉的分層和路線引擎的時間需要路線幾何，只能由版控外的資料算出，公開的是彙總數字。

正式 E1 Lite 之前的資料範圍檢查（2026-11-14 使用者指示；已在 2026-11-20 的 E1 凍結之前以配速行程執行一次，即 AQ-1 的選項 A：只描述、只報告，不產生排除規則，不是 E1 Lite 的結果；`docs/governance/records/worklog/20261120-e1-freeze.md` 第 9.2、9.3 節）：只用配速行程，檢查高速的直路路段是否屬於山路旅遊配速的適用範圍。若要排除資料，必須用一致、可重現的資料品質與適用範圍規則，並在看到任何 `holdout` 的誤差之前定案；不得依 `holdout` 的誤差挑選樣本。CR-01 改為整趟評估之後，平直路段回到評估範圍；檢查 C2 已經用配速行程分開量過低曲率路段的誤差（§6.1）。

驗收標準（判定實驗「做完」的條件，不是成效門檻）：

1. 至少 15 趟行程完成清理與切段，並有清單記錄每趟的用途（配速表或保留）。
2. 兩種比較都以留一趟交叉驗證跑完：移動時間（B0 與 M1）與記錄範圍內的騎乘時間（B1 與 M1），結果表列出 MAE、MAPE、平均帶符號誤差與趟數，並寫明「整趟」不是門到門的總歷時；路線引擎的時間只在可以不外送私有軌跡取得的路段另列（兩個公開地標之間、行程完整經過的路段；選取規則事前寫定），取不到的行程如實記為未比較，這一欄不是整趟比較；山路的代理與低曲率路段、熟悉與不熟悉的路分開列。
3. 一個指令可以重現結果表。
4. 結果不論是否支持 H1 都照實寫入 §11。

### 6.3 E2：Agent 可行性實驗

問題：加上確定性工具與獨立驗證後，計畫的可行性是否提高？（即研究問題 2）

現況（2026-12-05，程式基線 `058b19e`）：`experiments/e2/` 的程式自第二階段凍結（`73a6bfc`）起沒有修改；KB-2、ING、CONF 與 DOC-10 改過 E2 凍結指紋涵蓋的 `src/` 檔，所以 HEAD（程式基線 `058b19e`）的 EF-6 指紋與凍結清單不同，E2 的重現以凍結 commit 為準（D-39，§12）；SPEC-KB v1.1 沒有修改 D-39 的凍結檔（`docs/governance/records/audit/issue-96-c1-r1b.md` 的 KB7-AC7）。E2 的程式已實作（以合成資料測試；`experiments/e2/`，SPEC-E2，phase-accepted 2026-11-28）：題庫與標準答案的格式、Oracle、E2 凍結清單與凍結腳本、A1／A2／A3 的執行與 Runner、指標與報告，以及分析計畫 `E2-AP-v3`（`experiments/e2/ANALYSIS_PLAN_v3.md`）。E2 的**第一階段凍結**（程式、提示與設定）記錄在 `docs/governance/records/decisions/decision-20261128-spec-e2-phase-acceptance.md` 第 4 節。**第二階段**在 2026-11-29 凍結：凍結清單 `experiments/e2/freeze/E2FM-20261129-01.json` 綁定題庫 `experiments/e2/bank/E2-BANK-v1.json`、標準答案 `experiments/e2/bank/E2-KEY-v1.json`、repo 之外的凍結資料與程式的指紋（`docs/governance/records/worklog/20261129-e2-freeze.md`；independent audit `docs/governance/records/audit/20261129-e2-freeze-c1-r1.md`，PASS）。題庫有 15 題（`N_total` 15、`N_weather_real` 13、`N_weather_sim` 2），都是模擬情境題，只用 R1～R3 三條路線（D-31）；真實預報在 2026-11-29 取得（W-E2-WX）。Pilot 使用 3 題獨立的開發測試案例（凍結清單 `experiments/e2/pilot/E2FM-20261203-01.json`），在 2026-12-03 執行一次，執行前的通過條件都成立（`docs/governance/records/worklog/20261203-e2-pilot.md` 第 11 節；independent audit `docs/governance/records/audit/20261203-e2-pilot-c1-r1.md`，PASS）；Pilot 不是 E2 的結果。正式 E2 在 2026-12-03 依 D-34 執行一次（W-E2-RUN，`docs/governance/records/worklog/20261203-e2-run.md`；independent audit `docs/governance/records/audit/20261203-e2-run-c1-r1.md`，PASS）；結果在 §11，E2 的限制在 §12。E2 的 API 支出屬 D-1 的整體額度：Pilot 的子額度 US$3.00（D-33），正式 E2 的子額度 US$15.00（D-34；`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 12 節）。本節的其餘部分是設計，不是結果。

| 組別 | 內容 |
| --- | --- |
| A1 LLM Only | 只有 LLM，沒有工具、知識庫與 Validator。不得取得或使用任何工具的數值 |
| A2 LLM + Tools | LLM 可呼叫工具與知識庫，並依工具輸出自行評估候選、決定出發時間、寫出整份計畫；沒有確定性的驗證與排序 |
| A3 LLM + Tools + Validator | 完整 MVP：主程式以工具輸出填入每個候選的數值，由確定性規則驗證並排序 |

三組使用同一個模型、同一組設定與同一份輸出格式（計畫狀態、出發時間、抵達終點時間、加油安排、風險、UNKNOWN 項目），才能用同一個標準評分。三組的差別只有表中列出的項目。說明文字中的數值在三組都要能追溯來源：A2、A3 追溯到工具輸出；A1 沒有工具輸出，它的數值只由 Oracle 的數字一致率評估。A2 與 A3 共用相同的候選集合、工具、資料快照與 Plan Schema。A3 相對於 A2 增加的是「驗證輔助的確定性決策流程」，也就是確定性的候選評估、規則判定與排序；實驗報告要這樣描述，不把效果全部歸因於 Validator 這一個元件。之後若修改 A2 或 A3 的做法，必須明確記錄兩組在整體流程上的差異（CR-01）；CR-01 這一次造成的差異記在下一段。正式的 E2 由獨立的 Runner 執行，不依賴 Streamlit 介面。

**CR-01 造成的流程差異（2026-11-15 記錄）。** CR-01 的三項修改改了 A3 的整體流程：

- 規劃之前先做路線解析。E2 的三組都不從行程描述解析路線：路線由題目的路線代號給定，有工具的組別讀同一份凍結的路線。
- 候選全數評估，不分批。A2 與 A3 的「相同的候選集合」指全部候選。
- 說明以固定模板優先。A3 的輸出是固定模板加上通過規則 5 的補充說明；A2 沒有 Validator，輸出由語言模型撰寫，不經固定模板，也不經規則 5 的最終檢查。所以數字一致率與 UNKNOWN 處理正確率的差距包含模板的效果，報告時和決策指標（Valid Plan Yield、違規率、拒答率）分開解讀。

A2 與 A3 仍共用相同的路線快照、候選集合、工具與資料快照。

**報告的範圍（審查處置的修正 5）。** E2 的報告必須把上面 A2 與 A3 的整體流程差異明確列出，和各項指標一起呈現，不把兩組的差距全部歸因於 Validator。自由文字的路線解析（行程描述 → 路線請求 → 路線）不在 E2 的範圍內：E2 的路線由題目的路線代號給定。這項能力另由端到端的 Demo 驗收，不納入 E2 已驗證的主張。沒有實作時間相依的 Oracle 時，E2 的報告不宣稱已驗證跨預報時段的正確對齊；實作之後能宣稱的範圍見下面「來回行程規則 3 的題目」。

**題庫（12–15 題）。** 都在一組凍結的路線上：每題帶一個路線代號（`route_id`），對應凍結的路線快照（`snapshot_id`）或真實行程題的目標 GPX；題目的文字只描述其他條件。變化行程型態（來回或單向）、日期、最晚抵達終點時間、出發油量與情境。自然語言轉路線的能力放在 Demo 與少量不計分的案例，所以 **E2 驗證的是一組凍結的路線，任意路線的能力不在 E2 的結論內**。每題標示類型：

| 類型 | 內容 | Oracle 的依據 |
| --- | --- | --- |
| 真實行程題 | 重現一趟保留的實際行程（同一路線、同一方向）。路線幾何取自該行程，不進版控；版控只放雜湊與不含座標的摘要，或裁成兩個公開地標之間的山路段 | 該行程的實際騎乘時間，加上當日的民用暮光終與加油站營業時間 |
| 模擬情境題 | 人工設定的限制測試：封路、油量不足、日照不足、資料缺失；來回行程規則 3 的題目（見下） | 情境設定的條件（出發油量、封路事件、最晚抵達終點時間、缺漏的資料項目）。規則 3 的題目分成時間不變題與跨時段題（見下）：時間不變題只用凍結的預報、凍結的路線目錄（路段與折返點）、題庫紀錄中的路段對應鄉鎮與定案的範圍判定；跨時段題只有在實作了時間相依的 Oracle 時才正式計分 |

標準答案記錄每題預期的計畫狀態（`FEASIBLE`、`CONDITIONAL` 或 `INFEASIBLE`）。題庫要同時有預期可行與預期不可行的題目；各類型與各預期狀態的題數在題庫凍結時記錄。CR-01 的盤點只看 16 趟配速行程，其中完整的來回行程不到 3 趟；保留行程沒有讀取。預期真實行程題多數是單向的山路段。

**題目的最小格式。** 每題是一個路線代號加上條件；路線代號對應凍結的路線快照，真實行程題對應凍結的目標 GPX。每題附一段三組相同的路線文字描述（行程型態、里程、主要道路名稱），標示為題目給定的事實，不算工具輸出。A1 只收到這段文字描述與條件，沒有工具。任何一組都不會收到座標、折線、GPX 的路徑與檔名、騎乘的日期時間或其他私有幾何。真實行程題的路線描述含騎過的道路名稱，和路線幾何一樣不進版控。

真實行程題最多 4 題（保留行程只有 4 趟）。其中來回行程的題數在讀取保留行程後才知道，可能是 0；屆時「回到出發點的時間誤差」記為不適用，來回行程在 E2 只由凍結快照上的模擬情境題檢查規則行為，不作時間準確度的宣稱。依 D-6（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 1、2 節），E2 v1 不出真實行程題：題庫只有模擬情境題，抵達時間的誤差記為不適用，E2 沒有使用保留行程，真實行程的時間準確度不在 E2 的結論內（`docs/governance/records/decisions/decision-20261128-spec-e2-phase-acceptance.md` 第 7 節）。

**來回行程規則 3 的題目（2026-11-15 裁決，方案 A；§4.2）。** 題庫必備的是兩種時間不變題：範圍內有高降雨機率提醒（例如回程前段；預期規則 3 為 FAIL）；範圍內缺預報（預期 UNKNOWN）。「只有去程有提醒（預期 PASS）」在去回同路的路線上不可能是時間不變題（兩個方向經過相同的鄉鎮），只有在實作了時間相依的 Oracle 時才出題；沒有實作時不出這一題，報告寫明「去程有提醒而規則 3 為 PASS」的情形沒有測到。模擬預報 3 題的上限剛好被這幾種用完，單向行程的規則 3 FAIL 只能用真實預報出題；真實預報裡沒有時，報告寫明沒有測到。規則 3 是專題自訂的策略，不是物理事實。高降雨機率路段取決於抵達時段，抵達時段取決於出發時間、配速表、餘裕係數與鄉鎮對應，而 Oracle 不匯入這些工具的程式；所以預期狀態不能一律只由凍結的預報、折返點與範圍算出。**這類題目的預期狀態怎麼定，已在 2026-11-15 裁決（O-1；`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 5.1 節）**：不以「把完整策略寫入題目」作為唯一的解法；在整個候選抵達時間範圍內分類不變的預報情境，Oracle 可以獨立判定；跨預報時段的案例要正式計分時，Oracle 用凍結的輸入與獨立實作的 ETA 算式。規則如下表，第二輪聚焦審查後的修正（處置第 6.1 節的 G-1 至 G-8）已寫入；表中不是裁決原文的部分（兩類題目的定義）是 lead 依裁決寫定的，待確認；任務說明已依 Q-2 的裁決定案（2026-11-15）。題目在規則定案之後才寫，規則不因題目的結果回頭調整。真實行程題多半是單向，不受影響。

| 項目 | 規則 |
| --- | --- |
| 兩類題目 | **時間不變題**：在題目的候選抵達時間範圍（最早可出發時間到期限）內，規則 3 範圍內每個路段所對應的鄉鎮，各預報時段的降雨機率分類都相同（或都缺）。前提：這一題的 ETA 可以估計；對不到鄉鎮的路段記錄在題庫紀錄；「到期限為止」只對通過規則 1 的候選成立。**跨時段題**：不符合上述條件的題目 |
| 時間不變題的判定 | Oracle 只用凍結的預報、凍結的路線目錄（路段與折返點）、題庫紀錄中的路段對應鄉鎮、定案的範圍。結果和出發時間、配速表、餘裕係數無關。判定規則和 SPEC-RESOLUTION-001 3.1 相同 |
| 路段對應鄉鎮的來源 | 由一支獨立的腳本在題庫凍結時產生：輸入是凍結的路線目錄（路段）與鄉鎮界線檔，不匯入 `sources`、`routes`、`pace`、Validator、Planner。人工核對的方法：對照路線主要道路經過的鄉鎮清單；不一致時以人工核對的結果為準並記錄。路線目錄加入凍結清單（檔案的 SHA-256）。路段的長度與類別來自 production 的 `routes`，是共用的輸入，要揭露 |
| 跨時段題的判定 | 只有在實作了時間相依的 Oracle 時才正式計分。題目沒有出發時間（只有最早可出發時間與期限），所以時間相依的 Oracle 做兩件事：(a) 對各組計畫**自己寫的出發時間**判定規則 3；(b) 對題目的候選出發時間（最早可出發時間起、每 15 分鐘一個，到期限為止）逐一判定，得出這一題的預期狀態。輸入全部來自凍結清單：研究用配速表的 `speed_kmh`、`stop_ratio`、`margin_coeff`，路線目錄的路段長度與類別，計畫或題目的休息與加油停留，凍結的預報，路段對應鄉鎮的紀錄。**這些輸入和 production 共用，Oracle 獨立的只有程式碼**，不寫成「完全獨立」。ETA 算式依 §6.1 重寫；抵達時段怎麼對到預報時段，依 SPEC-001 4.8 與 7.13（草案）。不匯入 `pace`、Validator、Planner 或任何 production 的程式 |
| 實作之後可以宣稱的範圍 | Oracle 與 A3 在這些題目上對同一份凍結輸入的判定是否一致。不宣稱預報時段的對齊在真實行程上是正確的 |
| 沒有實作時間相依的 Oracle 時 | 跨時段題不出題，或出題但不計分並標明。出題但不計分的跨時段題不是正式題目：不計入 `N_total`、`N_weather_real`、`N_weather_sim`，不占模擬預報 3 題的上限，也不能用來補足 12–15 題。E2 的報告不得宣稱已驗證跨預報時段的正確對齊 |
| Oracle 的確認 | 兩種 Oracle 都以合成案例確認：每種結果（PASS、FAIL、UNKNOWN）至少一個案例，預期值由人工驗算並寫入題庫紀錄。時間相依的 Oracle 至少一個案例的抵達時段跨過預報時段的邊界；人工驗算的數值在執行 Oracle 之前寫入題庫紀錄 |
| 三組的任務說明 | 三組收到相同的任務說明（2026-11-15，Q-2 的裁決）：A1、A2、A3 的任務說明共用五條規則的自然語言定義，三組相同；任務說明不提供個別題目的 Oracle 答案，也不提供不屬於該組的工具數值（A1 沒有工具，不會收到任何工具的輸出）。任務說明在題庫凍結前寫進 E2 的規格 |

時間相依的 Oracle 是否實作尚未決定；沒有實作時依上表處理。（現況：SPEC-E2 的 DD-E2-2 決定不實作時間相依的 Oracle，跨時段題不出題；`docs/governance/records/decisions/derivation-spec-e2.md` 第 5 節。）

**模擬預報（Simulated Weather Scenario；2026-11-15 批准）。** 凍結的真實預報裡可能沒有任何降雨機率 ≥ 70% 的時段，所以允許**最多 3 題**使用模擬預報。這些題目明確標示為「Simulated Weather Scenario」，和真實預報的題目分開報告；A1、A2、A3 使用相同的資料；題庫與 Oracle 在正式 E2 之前凍結。模擬預報不是氣象署的預報，報告不得把這些題目的結果寫成真實預報下的結果。**題數的算法（2026-11-15 裁決，O-4；`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 5.4 節）**：模擬預報的題目計入正式的 12–15 題，最多 3 題。凡是天氣輸入和凍結的真實預報不同的題目（改值或刪除）都算 Simulated Weather Scenario，計入這 3 題；人工移除預報來製造 UNKNOWN 的題目也算。真實來源本身缺漏（例如日期超出預報涵蓋區間）不算人工模擬，不計入。題庫凍結時預先定義三個數：`N_total`（全部正式題目，12–15）、`N_weather_real`（預報沒有經過人工修改的題目）、`N_weather_sim`（預報經過人工修改或移除的題目，不超過 3）；`N_total = N_weather_real + N_weather_sim`。**H2 只以 `N_weather_real` 題目的主要結果表判讀**；全部題目的結果與模擬預報題的結果另外報告，不得用來改變 H2 的結論（見下面「指標」）。「使用相同的資料」指三組的題目文字相同、有工具的組別讀同一份凍結資料；A1 沒有工具，題目文字不另外附上預報值。

**Oracle。** 獨立性與凍結要求：

- Oracle 是獨立的腳本，不匯入 Planner、Validator 或任何工具（`pace`、`sources`、`routing`、`routes`）的程式碼。路線的路段、類別與檢查點由凍結的路線目錄檔案讀取；這些是和 production 共用的輸入，報告要揭露。
- Oracle 檢查路線是否含國道時，必須使用獨立於工具的來源，不沿用路線引擎或路線快照自己回報的結果。E2 的路線是凍結的少數幾條，國道檢查在題庫凍結時做一次：以另一個資料來源或人工對照道路名稱清單，結果寫入題庫紀錄。
- 不以 Validator 的規則 1–5 評分。完整 MVP 只會輸出通過自己規則的計畫，用同一套規則評分是循環驗證。這一條指的是不執行 Validator 的程式、不拿它的輸出當答案。規則 3 是專題自訂的策略，這類題目的 Oracle 以獨立的程式套用同一個策略的定義（範圍與門檻），檢查的是計畫有沒有遵守策略，不是策略本身對不對。三組的任務說明共用五條規則的自然語言定義，但不提供個別題目的 Oracle 答案，也不提供不屬於該組的工具數值（2026-11-15，Q-2 的裁決）。
- 題庫、標準答案與外部資料快照（路線快照、氣象署預報、民用暮光終、加油站）在執行任何一組之前凍結，三組讀同一份快照。凍結清單另含配速表版本（`pace_version`，必須是 `research-` 開頭的研究用版本，§6.1）、分級門檻與餘裕係數，研究用配速表檔案與它所用的衍生路段表的 SHA-256，以及路線目錄檔案的 SHA-256；E2 的腳本執行前核對，不符就停止。E2 正式執行開始後不得再修改它們。凍結清單逐一記錄每個路線快照的 `snapshot_id` 與檔案的 SHA-256；題目以 `route_id` 指定快照。Runner 以嚴格模式執行（2026-11-15，Q-3 第 6 項的裁決）：只採用清單指定的 `snapshot_id`，執行前核對檔案的 SHA-256；檔案不存在或雜湊不符就停止，不回退到其他快照，即使有取得時間更晚的快照；國道檢查的方法和現行不同的快照也不採用，同樣停止。凍結的 Demo 也以嚴格模式執行。路線快照不可變，重新取得路線不會覆寫凍結的快照（§5）。凍結清單中的快照在凍結時以現行的國道檢查方法檢查過；檢查方法在 E2 凍結之後不得更改。
- 真實行程的實際騎乘時間來自保留行程，那些行程不進配速表。只有在路線、方向與時間定義都和題目相容時，才用來評估時間誤差；不相容就記為不適用。時間定義用 §6.1 的名稱：和 `ETA_typ` 相容的實際值是「記錄範圍內的騎乘時間（移動加短停留）」加上題目排入的休息。實際行程中的長停留以題目的休息表示：長度相同，排在最接近的檢查點；對不到檢查點時，這一題的時間誤差記為不適用。這些時間依審查處置 P-5 取得（§6.2）：分析方法與模型設定凍結之後，由隔離的評估腳本讀取，產生一份封存的衍生資料，和 E1 Lite 的最後報告共用，之後不再讀原始檔；凍結之前任何腳本都不得讀取保留行程的時間，Oracle 腳本只用配速行程開發。
- 模擬情境題只檢查限制是否被滿足。模擬情境中的時間不是實測值，不得當成真實騎乘結果報告。
- 規則 3 的 Oracle（2026-11-15 裁決，O-1）依上面「來回行程規則 3 的題目」的表：時間不變題只用凍結的預報、凍結的路線目錄（路段與折返點）、題庫紀錄中的路段對應鄉鎮與定案的範圍。跨時段題要正式計分時，用時間相依的 Oracle：它的輸入全部來自凍結清單，和 production 共用，獨立的只有程式碼；ETA 算式依 §6.1 重寫，不匯入 `pace`、Validator、Planner 或任何 production 的程式。兩種 Oracle 都以合成案例與人工驗算確認，預期值寫入題庫紀錄。沒有實作時間相依的 Oracle 時，E2 的報告不得宣稱已驗證跨預報時段的正確對齊。

**指標。** 每一組對每一題的輸出先分成兩類：**提出計畫**（輸出狀態為 `FEASIBLE` 或 `CONDITIONAL`）與**拒答**（輸出 `INFEASIBLE`、回報不可行或拒絕規劃）。A1、A2 沒有 Validator，狀態由 LLM 在輸出格式中自行宣告。

分母的符號：N 是總題數；N_F 是標準答案預期可行（`FEASIBLE` 或 `CONDITIONAL`）的題數；N_I 是預期 `INFEASIBLE` 的題數；N = N_F + N_I。題數另有三個在題庫凍結時預先定義的數（O-4 的裁決）：`N_total` 是全部正式題目（12–15）；`N_weather_real` 是預報沒有經過人工修改的題目；`N_weather_sim` 是預報經過人工修改或移除的題目（不超過 3）；`N_total = N_weather_real + N_weather_sim`。H2 只以主要結果表判讀：`N_weather_real` 的題目，不分題型的合計。主要結果表的 N、N_F、N_I 與每個指標的分母（提出計畫的題數、資料缺失題的題數、可以對照的數字個數等）都以 `N_weather_real` 的題目重新計數，N 等於 `N_weather_real`。全部題目（`N_total`）的結果與模擬預報題（`N_weather_sim`）的結果各成一表，另外報告；這兩張表不得用來改變 H2 的結論。任何指標的分母少於 5 題時，標記「證據有限」（5 是 lead 提案的數值）。

| 指標 | 分子 | 分母 |
| --- | --- | --- |
| Valid Plan Yield（有效計畫產出率） | 預期可行的題目中，提出計畫且不違反任何 Oracle 事實的題數 | N_F |
| Correct Infeasibility / Refusal Rate（不可行情境正確拒答率） | 預期不可行的題目中，拒答的題數 | N_I |
| Over-refusal Rate（可行情境過度拒答率） | 預期可行的題目中，拒答的題數 | N_F |
| Oracle 違規率 | 提出計畫且違反任一 Oracle 事實的題數；對預期不可行的題目提出計畫也算違規 | 提出計畫的題數；為 0 時記為不適用，不記為 0% |
| 輸出狀態分布 | 輸出為 `FEASIBLE`、`CONDITIONAL`、拒答的題數，分開列 | N |
| UNKNOWN 處理正確率 | 資料缺失題中，明確標示 UNKNOWN 且沒有給出該項數值的題數 | 資料缺失題的題數 |
| 數字一致率 | 計畫中與 Oracle 一致的數字個數 | 計畫中可以對照 Oracle 的數字個數 |
| 抵達終點時間誤差（來回行程是回到出發點的時間誤差） | 計畫的抵達終點時間與實際行程推得的抵達終點時間之差 | 只計算時間定義相容的真實行程題；逐題列出，不取平均下結論 |

Oracle 違規率的分母是提出計畫的題數，所以一組即使全部拒答，也不會得到很低的違規率。它必須和 Valid Plan Yield、Over-refusal Rate 一起呈現。Valid Plan Yield 另外拆成 `FEASIBLE` 與 `CONDITIONAL` 兩部分報告。

**E2 必須報告 Over-refusal Rate，不得只報告規則符合率（2026-11-15 裁決）。** 規則 3 在來回行程上採方案 A，比原先嚴格，可行的計畫會變少。規則 3 題目的預期狀態本身就依方案 A 判定，所以 Over-refusal Rate 只能量出各組偏離規則的程度，量不到方案 A 比「最後 20%」嚴格多少。方案 A 的代價另以文字與 SPEC-RESOLUTION-001 第 3.2 節的路線資料說明，報告時照實寫（§12）；另外報告下面的敏感度分析。Over-refusal Rate 這個指標與它的定義不變。

**方案 A 與方案 B 的敏感度分析（2026-11-15 裁決，O-5；`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 5.5 節）。** 對來回行程的題目，以完全相同的凍結資料，分別用方案 A（整段回程）與方案 B（路線最後 20%）判定規則 3。分開報告兩個數：(1)「額外的規則 3 FAIL」：方案 A 是 FAIL、方案 B 不是 FAIL 的題數；(2)「因規則 3 的差異而使整體計畫由可行轉為不可行」的題數：預期狀態在方案 B 之下是 `FEASIBLE` 或 `CONDITIONAL`、在方案 A 之下是 `INFEASIBLE`。這是敏感度分析，不稱為 Over-refusal Rate，也不推論額外的拒絕是否不合理。兩個數由 Oracle 在題庫凍結時算出（這一句是 lead 依裁決寫定的，待確認）；跨時段題只有在實作了時間相依的 Oracle 時才納入，否則註明未納入。兩個數都附分母（納入分析的來回題數），並分成真實預報與模擬預報兩列。要揭露：模擬預報的題目是刻意設計成方案 A 與方案 B 結果不同的，所以模擬預報那一列的「額外的規則 3 FAIL」必然至少是 1，不代表方案 A 在實際預報下多拒絕多少；有參考價值的是真實預報那一列，題數可能是 0。方案 B 的判定和方案 A 一樣要有合成案例與人工驗算。依正式 E2 的結果（`experiments/e2/results/report-E2FM-20261129-01.md`；`docs/governance/records/audit/20261203-e2-run-c1-r1.md` F-1），模擬預報那一列的兩個數都是 0：Q11 在兩個方案下都是 FAIL；Q12 的規則 3 在方案 A 是 UNKNOWN、在方案 B 是 PASS，但它不是額外的規則 3 FAIL，兩個方案的預期狀態也都是 CONDITIONAL。上一句『必然至少是 1』是設計時的預期，與凍結的題目不符。

待驗證的假設 H2：A3 的 Valid Plan Yield 高於 A2 與 A1，提出計畫中的 Oracle 違規率低於 A2 與 A1，且 Over-refusal Rate 沒有因此明顯升高。H2 只以主要結果表判讀（`N_weather_real` 的題目，也就是預報沒有經過人工修改的題目；不分題型的合計）；全部題目與模擬預報題的兩張表另外報告，不得用來改變 H2 的結論。分母少於 5 題的指標標記「證據有限」（5 是 lead 提案的數值）；H2 所用的任一指標標記「證據有限」時，H2 的結論寫成「證據有限，不下結論」。「沒有明顯升高」沒有事前定的門檻，只列題數，不做判定。

結果表把真實行程題與模擬情境題分開列，H2 用的是主要結果表中不分題型的合計；使用模擬預報的題目（Simulated Weather Scenario）另成一表，全部題目（`N_total`）的結果也另成一表，都不併入主要結果表。封路題使用**模擬事件**，報告中不得寫成系統偵測到真實封路。

**配速消融（Should，第一順位）。** 把個人配速換成路線引擎的時間，重跑確定性的候選評估與 Validator，不需要 LLM。它是 Should，不屬於 E2 的驗收條件。

**時程、Pilot 與預算。**

- E2 Oracle 的規格在 M2 啟動，不等到 M4。題目類型、標準答案格式、要凍結的資料快照清單與獨立性的檢查方式在 M2 完成初版；Runner、A1／A2 的執行方式、Oracle 腳本、題庫草稿與 Pilot 在 M3 完成（§9.3）；題庫內容、標準答案、路線快照與其他資料快照在 2026-12-05 凍結（§9.3），早於正式執行。依 D-7、D-9（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 1～3 節），凍結改為兩個階段：12/5 之前只凍結 E2 的程式、提示與設定（第一階段，已在 2026-11-28 記錄，`docs/governance/records/decisions/decision-20261128-spec-e2-phase-acceptance.md`）；題庫與資料快照在相關的工作完成後凍結（第二階段，約 12/9），規則 3、天氣工具與資料來源的產品程式可以在第二階段之前完成，提示與設定仍不改。規則 3 在來回行程上的範圍已在 2026-11-15 定案（方案 A，§4.2），早於題庫凍結。規則 3 題目的預期狀態怎麼定也已在 2026-11-15 裁決（O-1，見上面「來回行程規則 3 的題目」）。時間相依的 Oracle 是否實作尚未決定；沒有實作時，跨時段題不出題，或出題但不計分並標明（不計分的題目不是正式題目）。任務說明已依 Q-2 的裁決定案（2026-11-15）：三組共用五條規則的自然語言定義，不提供個別題目的 Oracle 答案，也不提供不屬於該組的工具數值；在題庫凍結之前寫進 E2 的規格。
- Pilot 使用 3 題獨立的開發測試案例，三組各跑一次（3 題 × 3 組）。這 3 題不屬於正式的 12–15 題，結果不計入 E2。
- Pilot 可以用於 Smoke Test、模型選型、成本估算與實作除錯，也可以據此調整提示、工具與設定；Pilot 在 12/4 之前完成，12/5 凍結之後不再調整。模型選型不得使用正式的 E2 題庫。依 D-7 與第一階段的凍結（`docs/governance/records/decisions/decision-20261128-spec-e2-phase-acceptance.md` 第 5 節的 R-S6），第一階段之後的 Pilot 只作 smoke test 與成本估算，需要 RB-4 的子額度，它的結果不得用來修改提示或設定；現況：Pilot 已在 2026-12-03 執行一次，執行前的通過條件都成立，Pilot 之後沒有修改提示、工具或設定（見本節開頭的現況）；它不是 E2 的結果。
- 正式的 E2 題庫與 Oracle 在執行正式評估之前獨立凍結，不得沿用 Pilot 的題目。凍結之後若再修改任何一組的提示、工具或設定，已跑的正式結果作廢，三組全部重跑。
- 公平比較條件：三組使用相同的模型 ID、effort、max_tokens、輸出格式、題庫、資料快照與重複次數。Claude 現行模型不接受自訂的取樣參數，所以沒有 temperature 可以固定。
- 預算依 §9.1：累計達 US$24 時提醒，達 US$30 時停止新的實驗呼叫。題目的執行順序在題庫凍結時固定。執行時以題為單位，同一題的三組都跑完才進下一題；因預算而停止時，只報告三組都跑完的題目，三個 N（`N_total`、`N_weather_real`、`N_weather_sim`）都只算三組都跑完的題目，並寫明原訂的題數與實際完成的題數。
- 正式的 E2 最晚 2026-12-08 開始（審查處置 P-10）。依 D-7（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 1、2 節），正式 E2 壓縮到 12/10–12/12，只在專題負責人的指示與 RB-4 的子額度下執行。題數不足 12–15 題時，報告必須明示未達原訂的驗收條件，不可事後降低標準。

驗收標準：

1. 題庫 12–15 題、標準答案（含每題的預期狀態）與外部資料快照（含路線快照）在執行前凍結（有 commit 可查），配速表版本、分級門檻與餘裕係數一併凍結；凍結清單記錄每個路線快照的 `snapshot_id` 與檔案的 SHA-256，以及研究用配速表檔案與它所用的衍生路段表的 SHA-256、路線目錄檔案的 SHA-256。12–15 題是全部正式題目（`N_total`），含使用模擬預報的題目；使用模擬預報的題目不超過 3 題，並逐題標示。凍結時記錄 `N_total`、`N_weather_real` 與 `N_weather_sim`。真實行程題的路線幾何不進版控，以雜湊與不含座標的摘要代替。
2. 三組在同一模型與設定下跑完全部題目，每次執行的輸入、輸出與工具呼叫都留存。因預算停止而完成不到 12 題時，這一項視為未達成，照實記錄。
3. 結果表列出各組的每項指標，分子與分母都以題數呈現。H2 只以 `N_weather_real` 題目的主要結果表判讀；全部題目的結果與模擬預報題的結果另外報告，不用來改變 H2 的結論。分母少於 5 題的指標標記「證據有限」（5 是 lead 提案的數值）；H2 所用的指標有這個標記時，結論寫成「證據有限，不下結論」。題數少，不做統計顯著性的宣稱。
4. 結果不論是否支持 H2 都照實寫入 §11。
5. E2 Oracle 規格的初版在 M2 完成。
6. Pilot 在正式執行前完成，成本估算有紀錄；支出不超過已核准的預算。
7. 沒有實作時間相依的 Oracle 時，報告寫明跨預報時段的對齊沒有驗證，也不作這項宣稱；沒有測到的規則 3 情形（去程有提醒而規則 3 為 PASS、單向行程的規則 3 FAIL）照實列出。

## 7. Domain Knowledge

五個核心思維模式（詳見 Proposal 第 3 章）與它們在 MVP 中的落點：

| 思維模式 | MVP 中的落點 |
| --- | --- |
| 以最難的路段規劃，不看平均速度 | 配速表依路段類別估計；決策用保守估計 `ETA_safe` |
| 山區天氣看時間窗 | 天氣工具依預計抵達時段查詢 |
| 日光與騎乘時數是硬限制 | 驗證規則 1 |
| 補給看抵達時有沒有開 | 驗證規則 2 |
| 山區道路狀態是動態的 | 驗證規則 4；沒有事件來源時回報 UNKNOWN |

知識庫內容（最小集合）：氣象署預報與警特報說明、公路局行車資訊、騎乘安全資料、BMW 車系規格（油箱、油耗）。以關鍵字檢索，回答時附出處。CR-01 加入公路與地標詞彙表：公路名稱、別名與地標對到錨點，人工整理並附出處，先 5–8 條；路線工具用它把行程描述中的名稱對到座標。向量檢索等進階做法為 Should。現況（2026-12-05，程式基線 `058b19e`）：知識庫 KB-v1 與詞彙表 VOCAB-v1 已建立，程式已實作（以合成資料測試；`src/moto_copilot/kb/`，SPEC-KB，phase-accepted 2026-12-04），內容與限制見下一小節「知識庫與詞彙表（SPEC-KB）」與 §12；正式入口以設定檔的 `knowledge`、`vocabulary` 讀入（SPEC-CONF）。依 D-5（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 1、2 節），公路與地標的清單由 Agents 依公開知識草擬、專題負責人逐項審核。E2 使用只供 E2 的詞彙檔 `experiments/e2/bank/E2-VOCAB-v1.json`（W-E2-VOCAB，D-23 的公開路線與地標），不是產品的詞彙表；E2 只用其中的 R1～R3（D-31，`docs/governance/records/decisions/decision-20261129-e2d4-qda.md`），並在沒有知識庫的情況下執行（A2 沒有知識庫工具，A3 的說明沒有知識庫的出處），依 D-36（同一份紀錄第 10 節；在正式 E2 執行之後才記錄）。在 B4（DD-KB-7 v1.1）上的 W-LIVE-4 中，以程式呼叫後端的三次規劃，Planner 的說明都使用並引用了知識庫的條目（三次都有 `KB-CWA-DUSK`，其中兩次另有 `KB-CWA-TERRAIN`）；正式入口的第二次規劃在畫面的「出處」下顯示 `KB-CWA-DUSK`，第一次規劃沒有出處（§11）。B3（`9fefbb7`）上的紀錄：W-LIVE-2 的四次規劃，說明的 `citations` 都是空的，以相同的輸入重算其中三次的檢索，每次都取得三個條目；W-LIVE-3 以程式呼叫後端的三次規劃，說明的 `citations` 都是空的，重算的檢索結果中有與 UNKNOWN 規則相關的條目（§11）。

### 知識庫與詞彙表（SPEC-KB）

本小節描述 SPEC-KB v1 在其 phase acceptance 時的設計與內容：`docs/governance/records/decisions/derivation-spec-kb.md` 第 5 節的 DD-KB-1～DD-KB-9 與第 15～18 節的 CL-KB-1～CL-KB-9；phase acceptance 是 `docs/governance/records/decisions/decision-20261204-spec-kb-phase-acceptance.md`（commit `fc1edc8`，接受的整合 subject 是 `8d7a150`）。上一段的設計句不變。實作與執行的情形見 §9.7 與 §11。

- **模組**（DD-KB-1）：`src/moto_copilot/kb/` 的 `store.py`（知識庫）與 `vocabulary.py`（詞彙表檔）。`kb` 不開檔、不連網、不讀環境變數、不寫 log；呼叫者讀檔之後把位元組交給 `load_kb`、`load_vocabulary`。
- **知識庫的格式**（DD-KB-2）：嚴格 JSON（格式 `moto-kb/1`）。每筆條目有 `doc_id`、`title`、`locator`、`source`（發布者、以 `https://` 開頭的網址與取得日期）、`excerpt`（摘要）、`tags` 與 `road_names`。`doc_id` 與 `excerpt` 都不含數字字元，所以知識庫不會成為規則 5 無法追溯的數值來源。任何一處不符就拒絕整份；版本是檔案位元組的 SHA-256。
- **內容 KB-v1**（phase acceptance 第 2 節）：`src/moto_copilot/kb/content/kb-v1.json`，10 筆，6,606 bytes，SHA-256 `02fff4a8654d26d5ff60f1c9705187a92adcc5fdce359f565e2e7a5d57575a1c`。依 phase acceptance 的核對，10 筆都是中央氣象署與政府資料開放平臺的公開說明；條目 `KB-CWA-WARN` 寫明高降雨機率提醒不是氣象署的特報（第 1.3 節的 SKB-AC5）。條目是公開出處的摘要，不是本專題驗證過的事實；出處頁面在取得日期（2026-12-04）之後的變化 NOT VERIFIED（DD-KB-9；phase acceptance 第 3 節第 2、3 項）。
- **詞彙表 VOCAB-v1**（DD-KB-4；phase acceptance 第 2 節、第 5 節的 AB-2）：`src/moto_copilot/kb/content/vocabulary-v1.json`，8 筆 `sources`、19 個選項，5,216 bytes，SHA-256 `206d559ac84fc81474a96ae523d1485d1bbec3328e8c1be4659147da6ac9ad66`。選項是 D-23 的三條公路與六個地標，加上專題負責人逐項審核接受的 V-1～V-5 五條公路與它們的入口地標，合計 8 條公路（D-50，`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`）。前 9 項與只供 E2 使用的 `experiments/e2/bank/E2-VOCAB-v1.json` 相同。詞彙表檔不含座標。
- **詞彙表的出處**（D-52；phase acceptance 第 4 節）：8 筆 `sources` 都是維基百科條目，2026-12-04 取得，用來核對公路的名稱與路線編號。它們是社群編輯的第三方資料，不是公路主管機關的資料。改用維基百科的原因是公路局網站對程式只回傳防機器人的挑戰頁，不允許繞過（D-52）。
- **「台21」的別名**（phase acceptance 第 4 節）：詞彙表把「台21」列為「新中橫公路」（RD-05）的別名。取得的頁面支持水里—玉山段屬台21線，但台21線還有其他路段，所以這個別名的範圍比 RD-05 大；行程描述寫「台21」時，可能對應到 RD-05 以外的路段。依 D-50 照寫；修改別名是詞彙表內容的變更，需要專題負責人逐項審核（D-5）。
- **關鍵字檢索**（DD-KB-3、CL-KB-1）：`search` 只計算條目的 `tags` 與 `road_names` 中和關鍵字**完全相同**的字串數，不做斷詞、正規化、模糊比對、向量或嵌入。分數 0 的條目不回傳；最多 3 筆，依分數由高到低，同分依檔案順序。同一輸入得到同一結果。
- **關鍵字由主程式產生**（DD-KB-5）：`planner/kb_query.py` 的 `query_terms` 以確定性的方式產生關鍵字，來源是候選計畫的規則 1～4 的結果與原因代碼、計畫狀態、來回或單向，以及路線摘要中的道路名稱。不經語言模型，不含數值、時間、座標或行程描述的文字。
- **EXPLAIN 使用檢索結果產生 `citations`**（DD-KB-6、DD-KB-7、CL-KB-4；Algorithm 1 第 23 行）：`PlanContext.knowledge` 有知識庫時，主程式在規則 5 的關卡之前檢索，把 0～3 筆摘要（只有 `doc_id` 與 `excerpt`）放進 EXPLAIN 的輸入，送出前仍經 LM-6 的檢查。語言模型以 `cited_doc_ids` 標出它用到的摘要；其中有不在檢索結果中的代號時，輸出不合格，等同沒有產生說明（fail closed）。只有 Planner 的說明通過規則 5 而附加時，`explanation.citations` 才是被引用條目的 Citation（`doc_id`、`title`、`locator`）；其他情況是空清單。沒有知識庫時（`knowledge` 是 `None`），送出的內容與加入知識庫之前位元相同。規則 5 的關卡不變。
- **DD-KB-7 v1.1**（SPEC-KB v1.1，phase-accepted 2026-12-05；在程式基線 B4 `058b19e` 中）：知識庫的附加規則（`src/moto_copilot/planner/llm/explain_kb.py` 的 `_KB_RULES`）新增第六條：說明 `unknown_rules` 中的規則時，若檢索的摘要中有與該規則相關的，使用其內容（可以改寫，但不加入摘要以外的內容），並把用到的摘要的 `doc_id` 放進 `cited_doc_ids`；沒有相關的摘要時不必使用。E2 凍結的共通提示 `src/moto_copilot/planner/llm/prompts.py` 沒有修改；fail closed 的出處檢查不變（被引用的 `doc_id` 必須在該次送出的檢索結果中）。依據：`docs/governance/records/decisions/derivation-spec-kb-v1.1.md` 第 5.1 節、`docs/governance/records/audit/issue-96-c1-r1b.md`（兼 Spec Integration Audit）、`docs/governance/records/decisions/decision-20261205-spec-kb-v1.1-phase-acceptance-2.md`。實際執行的觀察只寫在 §11 與 §12。
- **DD-KB-8**：UNDERSTAND 與 REPLAN 不使用知識庫。Algorithm 1 第 01 行的 KB 輸入由詞彙表承擔（詞彙表放在知識庫；`PlaceVocabulary` 是 UNDERSTAND 的輸入），第 18 行沒有 KB。這是分階段實作的範圍選擇，Algorithm 1 沒有修改。
- **整合的證據**（CL-KB-5、CL-KB-6；phase acceptance 第 1.3 節的 SKB-AC2）：`tests/test_kb_integration.py` 以 committed 的兩個內容檔、合成的路線快照與腳本化的 transport 走完一次規劃，`citations` 非空並通過 Schema。回覆是腳本化的，只顯示程式怎麼處理這些回覆，不是語言模型的行為，也不是 E2 的結果；路線是合成的，幾何不是所寫地點之間的實際道路。語言模型實際使用檢索結果、產生附出處的說明，不在 SPEC-KB 的接受範圍內（phase acceptance 第 3 節第 1 項），實際執行的紀錄見 §11。app 如何提供 `PlanContext.knowledge` 與出處的顯示，也不在接受範圍內（同一 record 第 2 節）。
- **知識庫深度的缺口**（TI-KB-DEPTH；phase acceptance 第 4 節；D-53）：KB-v1 只部分涵蓋上一段最小集合中的「公路局行車資訊」與「騎乘安全資料」，「BMW 車系規格」不放。
  - G-1：公路局的山區道路與管制資訊沒有取得（公路局網站對程式只回傳防護頁，沒有繞過），所以規則 4 沒有對應的條目。
  - G-2：騎乘安全中沒有休息的條目。
  - G-3：油量與續航的一般知識沒有取得（D-40 的請求額度已用完），規則 2 只有營業時間的條目。
  - G-4：特定車款的規格依 D-41 不放；油箱與油耗以 Rider Profile 的值為準。

  依 D-53，KB-v1 維持不變，缺口在此與 §12 揭露；知識庫深度是否足夠，由專題負責人向老師確認（OC-1 §5）。本文件不寫成知識庫已經足夠。

## 8. Algorithm

```text
Algorithm 1 (MVP): Plan with Deterministic Tools and Independent Validation
Input : rider request Q (trip description, form fields), rider profile U, gazetteer GZ,
        pace table PT, knowledge base KB
Output: plan with status in {FEASIBLE, CONDITIONAL}, per-rule results and citations;
        or an infeasibility report; or an explicit error (route, evaluation, output validation)

01: ctx ← PLANNER_UNDERSTAND(Q, U, KB)             ▷ LLM: route request, structured breaks, fuel strategy
02: if AMBIGUOUS(ctx) ≠ ∅ then return ASK_RIDER(AMBIGUOUS(ctx))   ▷ start, entry side, trip type; start fuel is mandatory
03: route ← RESOLVE_ROUTE(ctx.route_request, GZ)   ▷ no LLM: routing engine → snapshot → freeway check; or a verified snapshot; or target GPX
04: if route is an error then return ROUTE_ERROR(route)            ▷ explicit error; the LLM never produces or alters a route
05: D ← CANDIDATE_DEPARTURES(ctx)                  ▷ every 15 min, earliest departure .. last that can meet the deadline
06: replans ← 0 ; best ← ∅ ; V_all ← ∅
07: loop
08:     data ← PLANNER_ACQUIRE(route, ctx, D)       ▷ LLM plans the tool calls; results are batched and cached
09:     for each d in D do                          ▷ every candidate is evaluated; no batches, D is never cut short
10:         E ← PACE_TOOL(route, d, PT, ctx.breaks)      ▷ ETA_typ and ETA_safe (not a P90)
11:         plan ← FILL_PLAN(d, E, data, ctx)             ▷ numbers copied from tool outputs
12:         V ← VALIDATE(plan)                            ▷ rules 1–4: PASS / FAIL / UNKNOWN
13:         s ← STATUS(V)     ▷ FEASIBLE: all PASS; CONDITIONAL: no FAIL, some UNKNOWN; else INFEASIBLE
14:         V_all ← V_all ∪ {(d, s, V)}
15:         if s ≠ INFEASIBLE and RANK(s, d) > RANK(best) then best ← (plan, s, V)
16:     if the evaluation of D failed or was aborted then return EVALUATION_FAILED(V_all)   ▷ no latest-departure claim
17:     if best ≠ ∅ or replans = MAX_REPLANS then exit loop            ▷ MAX_REPLANS = 2
18:     next ← PLANNER_REPLAN(ctx, V_all)                               ▷ LLM: breaks and refuelling only
19:     if next is invalid or not materially different from ctx then exit loop
20:     ctx ← next ; replans ← replans + 1
21: if best = ∅ then return INFEASIBILITY_REPORT(V_all, ALTERNATIVES(ctx))
22: text ← TEMPLATE(best)                                               ▷ fixed template built from structured fields
23: note ← PLANNER_EXPLAIN(best, KB)                                    ▷ LLM: explanation with citations
24: if TRACEABLE(note) then text ← text + note                          ▷ rule 5: attached only if it passes; no regeneration
25: if not TRACEABLE(text) then return OUTPUT_VALIDATION_ERROR(best)    ▷ final rule 5 check; no status shown; no new search
26: return RENDER(best, text, V_all)               ▷ CONDITIONAL lists every UNKNOWN rule
```

- LLM 出現在第 01、08、18、23 行（以及第 02 行的追問）。路線解析（第 03–04 行）與候選迴圈（第 09–15 行）沒有 LLM：路線、每個候選的數值、規則判定與排序都由確定性程式執行（G1 Grill 第 2 輪；CR-01）。
- Planner 仍然是 Agent：理解需求，把行程描述轉成結構化的路線請求，並把休息與補給策略轉成結構化資料（第 01 行）；規劃並執行多步的工具呼叫，取得預報、暮光終、加油站與路況（第 08 行）；候選全部不可行時重新規劃（第 18 行）；為結果寫出附出處的說明（第 23 行）。
- 路線解析（第 03–04 行，CR-01）：缺起點、從哪一端進入、來回或單向時先追問（第 02 行）。路線工具先找可以重用的路線快照（同一個請求、30 天內）；沒有時取得路線引擎的結果，每個方向都通過採用條件（回應沒有警告、國道檢查、起訖與途經點的偏移與順序，見 §4.1）之後，存成路線快照再使用（內容和既有的快照完全相同時沿用既有的檔案）；Snapshot Mode 讀已保存的路線快照，一般模式不改用已失效的快照；也可以使用目標 GPX。路線引擎失敗、檢查沒通過，或名稱不在詞彙表內時，第 04 行回報明確的錯誤並結束，不進入候選評估；LLM 的輸出不會被當成路線。騎士明確要求的休息排不進這條路線時，必須由確定性的程式回報，沒有把指定的休息納入 ETA 的計畫不作為有效的計畫（2026-11-15，O-2 的裁決）。做法依 Q-1 的裁決（2026-11-15；定義在 SPEC-001 4.1）：Planner 在第 01 行把每一段休息轉成休息需求（地點、長度、原文、來源）；主程式在路線解析之前（第 02 行）檢查休息需求的地點，對應不到時放進同一次追問，追問之後仍然對應不到時不產生計畫；路線採用之後、評估候選之前（第 04 行之後），主程式把休息需求對到檢查點，成為 `ctx.breaks` 的一筆並計入 ETA。虛擬碼沒有另外列出這兩步。行程型態和來回行程途經點的休息方向在同一輪追問確認，不增加第二輪。規劃請求的 `rest_policy` 是 `none`（騎士明確選擇整趟不安排休息）時不套用預設休息；在追問中取消個別的休息需求不改變它（2026-11-15 的裁決；SPEC-001 4.1、7.11）。
- 候選從最早可出發時間開始，每 15 分鐘一個，到仍有可能在期限內抵達的最後一個為止。候選全部評估，不分批，不得靜默截斷（CR-01 移除每批 40 個的做法）。工具資料批次取得或快取。
- 沒有另外的搜尋狀態（CR-01 移除 COMPLETE／INCOMPLETE）。條件是必須保證完整評估：評估失敗或中止時（第 16 行），輸出不得宣稱有最晚的可行出發時間，也不把已評估的部分當成完整的結果。
- `RANK` 是字典序比較：先比計畫狀態（`FEASIBLE` 高於 `CONDITIONAL`），狀態相同時出發時間較晚的候選較高。只要有任何 `FEASIBLE` 的候選，出發較晚的 `CONDITIONAL` 候選也不會被選中。`INFEASIBLE` 的候選不會成為 `best`（第 15 行）。這個排序回答的是「最晚幾點出發還來得及」。
- 沒有 `FEASIBLE` 但有 `CONDITIONAL` 時，第 26 行回傳條件式計畫，並列出每一條 UNKNOWN 的規則與騎士要自行確認的事項。沒有可用的候選時，第 21 行回報原因與替代方案；替代方案不自動執行，也不宣稱已驗證可行。
- 重新規劃：初次評估之後最多 2 次（第 17–20 行）。只能調整休息與加油安排，不得自動更改路線、日期或使用者的時間限制；新增的加油只能選擇有資料的有效檢查點。騎士指定的休息（來源是 `free_text` 或 `clarification`）不得移除、搬移或縮短；可以調整的只有預設休息（`rider_profile`）、重新規劃排入的休息（`replan`），以及系統安排的加油停留（來源是 `planner` 或 `replan`，包含第一次規劃排的）。騎士明確指定的加油地點或其他加油約束必須保留，不得取消或違反：來源是 `free_text` 或 `clarification` 的加油停留不得移除或搬移（2026-11-15 的裁決；SPEC-001 4.1、4.9）。帶著騎士指定的休息找不到可行的計畫時，回報無可行解（2026-11-15，Q-1 的裁決；SPEC-001 4.9）。提不出合法且有實質變化的新安排時提前停止。
- 規則 1–4 在迴圈內逐候選判定並決定計畫狀態。規則 5 是最終輸出的強制關卡（第 22–25 行），CR-01 改為固定模板優先：輸出先用由結構化欄位組裝的固定模板；Planner 的說明通過規則 5 才附加，沒通過就不顯示，也不重新產生。最終輸出仍要通過規則 5 的檢查（第 25 行），通過後計畫才維持規則 1–4 決定的狀態。沒通過時回報輸出驗證錯誤：不把計畫標示為 `FEASIBLE` 或 `CONDITIONAL`，也不重新執行候選搜尋。內部保留規則 5 的失敗紀錄與最後的結果。
- G1 沒有重開的決議維持有效，SPEC-001 要和本節一致，不得把它們標為延後：後端保留全部評估過的候選（Q14）、UNKNOWN 呈現的四項（Q25）、每一輪重新規劃的結構化變更摘要（Q29）、規則 5 的內部紀錄（Q30）。審查處置 P-9：這四項所需的欄位與穩定的原因代碼（`reason_code`）都保留；`time_limit_basis` 與 `overrun_s` 可以延後。
- 時間餘裕是 min（民用暮光終, 最晚抵達終點時間）− 終點的 `ETA_safe`。它只用來顯示，不是排序的依據；規則 1 通過就表示餘裕不小於 0。來回行程的終點是出發點（§4.2）。
- 出發油量是必填：沒有提供時不進入規劃，也不以滿油代替。油量與續航全部由工具計算；只有在計畫明確安排加滿且加油站可用時，補油後才視為滿油（§4.2）。
- E2 的 A2 組不執行第 10–15 行的確定性流程：LLM 依相同的候選集合與工具輸出自行評估並決策。A1 組只有 LLM，不呼叫任何工具。

現況（2026-12-05，程式基線 `058b19e`）：Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成。實作的對照見下表第 08 行與 §9.7。

**Algorithm 1 行號與實作的對照（現況（2026-12-13，程式基線 `85a5c5a`）；`src/` 的函式在 `058b19e` 上以 `git grep` 核對，紀錄在 `docs/governance/records/worklog/issue-97.md`，`85a5c5a` 的 `src/` 與 `058b19e` 相同；`app/` 的函式在 `85a5c5a` 上以 `git grep` 核對，紀錄在 `docs/final/handover-evidence/`）。** 上面的程式碼區塊是設計，沒有修改；本表寫出每一行由哪個模組與函式實作，以及它的狀態。程式碼區塊與實作不一致的地方寫在「分階段實作與說明」欄（「第 X 行目前由 Y 實作」）。路徑都在 `src/moto_copilot/` 之下，`app/`、`experiments/` 開頭的除外。「分階段實作」指 Design Authority 已在紀錄中定為分階段、不改變 Algorithm 1 語義的部分（`docs/governance/records/decisions/derivation-spec-pln.md` 第 3.2 節第 1 點、第 5 節）；表中的英文代號（UN-5、EV-5、AS-5 等）是同一份紀錄第 4 節的決定。逐列的 `檔案:行` 依據在 W-DOC-FINAL DOC-7 的 worklog（`docs/governance/records/worklog/issue-74.md`；2026-11-26 的版本在 `issue-44.md`）。E2 的 A1、A2 組已實作（以合成資料測試；`experiments/e2/groups.py` 的 `run_a1`、`run_a2`，SPEC-E2）；A3 以本表的主程式執行（`experiments/e2/runner.py` 呼叫 `planner/run.py` 的 `start_plan`）；E2 的 Pilot 已執行一次（不是 E2 的結果），正式 E2 已在 2026-12-03 執行一次，結果見 §11（§9.7）。

| 行 | 內容 | 實作（模組與函式） | 狀態 | 分階段實作與說明 |
| --- | --- | --- | --- | --- |
| Input、Output | Q、U、GZ、PT、KB；計畫、不可行報告或明確的錯誤 | Q：`planner/form.py`（`PlanForm`）；U：`planner/profile.py`（`RiderProfile`），檔案由 `product/files.py`（`load_rider_profile`）讀入；GZ：`planner/profile.py`（`PlaceVocabulary`），內容 `kb/content/vocabulary-v1.json` 由 `kb/vocabulary.py`（`load_vocabulary`）讀入；PT：`planner/types.py`（`PaceInputs`），正式入口取自歷史 GPX 保存區的目前配速表（`history/store.py` 的 `ProfileStore`）；KB：`kb/store.py`（`KnowledgeBase`），放在 `PlanContext.knowledge`；輸出：PlanResult（`plan/schema.py`），`result_kind` 是 `plan`、`infeasible`、`route_error`、`evaluation_failed`、`output_validation_error` 之一 | 資料型別、結果與各項輸入的讀取：已實作（以合成資料測試；SPEC-PLN、SPEC-KB、SPEC-ING、SPEC-CONF） | 這些輸入由呼叫者放進 `PlanContext`（`planner/run.py`）；正式入口以 `--config` 啟動時由 `product/backend.py` 的 `ConfiguredBackend` 提供（§10），不帶 `--config` 時沒有提供任何一項。KB 只用於第 23 行，第 01 行的 KB 輸入由詞彙表承載（DD-KB-8）。E2 的 A3 以凍結的 Rider Profile 與只供 E2 的詞彙檔建立它們（`experiments/e2/runner.py`） |
| 01 | PLANNER_UNDERSTAND | `planner/run.py`（`start_plan` 呼叫 `PlanContext.planner.understand`）；以 Claude 實作的 `planner/llm/steps.py`（`LlmPlanner.understand`）；解讀與檢查 `planner/understand.py`（`interpret`） | 已實作（以合成資料測試，LLM 只以腳本化的 transport 測試）。現況（2026-12-05，程式基線 `058b19e`）：以真實 API 執行過的 work item：技術檢查 W-PLN-LIVE-1；E2 的 Pilot 與正式執行中的 A3；W-LIVE-2～4 經正式入口的後端的規劃（W-LIVE-2、3 是 B3 上的紀錄；§11） | UNDERSTAND 不使用知識庫，KB 輸入由詞彙表承載（DD-KB-8），另有出發錨點。「加油策略」：第一次規劃的加油安排（W-PLN-ACQ）沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成（§9.7）；行程描述指定加油時回傳 `RefuelUnsupported`，不產生計畫（UN-7）。這一步失敗時回傳 `PlannerUnavailable`，不產生計畫（LM-8） |
| 02 | AMBIGUOUS、ASK_RIDER | `planner/understand.py`（`interpret` 組成問題，CQ-1～CQ-7；`apply_answers` 套用回覆）；`planner/run.py`（`Clarification`、`continue_plan`）；介面 `app/mtc_app/session.py`（`render_clarification`） | 已實作（以合成資料測試） | 只有一輪追問，回覆之後不再呼叫 UNDERSTAND。出發油量必填由表單檢查擋下（`planner/form.py` 的 `check_form`，`start_fuel_missing`），不經追問。追問之後休息仍對應不到時回傳 `BreakBlocked`，不產生計畫（CQ-8） |
| 03 | RESOLVE_ROUTE | `planner/run.py`（`_resolve` 呼叫 `PlanContext.resolve_route`）；正式入口的解析 `product/resolver.py`（`ProductResolver`）；路線工具 `routing/source.py`（`get_route`：路線引擎、快照、國道檢查、目標 GPX） | 接線、路線工具與正式的路線解析：已實作（以合成資料測試；SPEC-R1、SPEC-CONF 的 CONF-2）。`live` 模式以真實錨點送出的路線請求：NOT RUN（TI-CONF-LIVE-RUN） | 解析函式拋出例外或回傳與請求不符的路線時是 `routing_unavailable`。正式入口的地點必須在詞彙表與錨點檔中，沒有錨點是 `routing_unavailable`（TI-KB-ANCHOR，§12）；Snapshot Mode 沒有快照是 `snapshot_missing`。示範入口的解析函式只讀合成的快照與合成的目標 GPX；E2 的 A3 的解析函式只給該題凍結的路線快照（`experiments/e2/runner.py`） |
| 04 | ROUTE_ERROR | `planner/run.py`（`_route_error_outcome`）、`planner/assemble.py`（`route_error`） | 已實作（以合成資料測試） | 詞彙表以外的地名在第 01 行之後直接回報 `not_in_gazetteer`，不追問（UN-5）。路線採用之後、第 05 行之前，主程式建立路線目錄（無法建立時回傳 `PreparationFailed`，沒有 PlanResult）、把休息需求對到檢查點（`planner/breaks.py` 的 `map_rider_breaks`）並排第 0 輪的休息（`arrange_round0`），即上面說明中「虛擬碼沒有另外列出」的步驟 |
| 05 | CANDIDATE_DEPARTURES | `planner/evaluate.py`（`candidate_departures`） | 已實作（以合成資料測試） | 從最早可出發時間起每 15 分鐘一個，只要早於期限就是候選（EV-5：仍有可能在期限前抵達的最弱條件）；保守估計超過期限的候選由規則 1 判 FAIL |
| 06 | 初始化 | `planner/replan.py`（`plan_rounds`） | 已實作（以合成資料測試） | — |
| 07 | loop | `planner/replan.py`（`plan_rounds` 的迴圈） | 已實作（以合成資料測試） | — |
| 08 | PLANNER_ACQUIRE | Planner 的工具呼叫：沒有實作。正式入口：`planner/run.py`（`_bind_route_tools` 在 `_resolve` 之後呼叫一次 `PlanContext.route_tools`）與 `product/route_tools.py`（`ProductRouteTools`：暮光終 `planner/weather.py` 的 `dusk_for_route`；加油站 `sources/stations.py` 的 `station_inputs`；路況 `sources/road_events.py` 的 `events_for`、`no_source`；規則 3 `planner/rule3_provider.py` 的 `build_rule3_input`）；預報快照與暮光終表由 `product/components.py`（`load_components`）讀入 | Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成。上列的工具與綁定：已實作（以合成資料測試；SPEC-SRC、SPEC-WX、SPEC-CONF） | 第 08 行需要的暮光終、加油站、路況與規則 3 的輸入，由主程式在路線解析之後以固定的順序建立（`planner/run.py` 的 `route_tools`；正式入口是 `product/route_tools.py` 的 `ProductRouteTools`），語言模型不選擇也不呼叫工具。正式入口的預報與暮光終讀取設定檔指定的快照檔；預報快照要在規劃之前另外取得，取得時間見來源證據的 EV-FORECAST；產品本身不呼叫氣象署。第一次規劃不安排加油：油量不足時規則 2 判定 FAIL，重新規劃（第 18 行）可以在有資料的加油站檢查點加入加油停留；行程描述中指定加油時不產生計畫（UN-7）。示範入口與 E2 的 A3 沒有 `route_tools`，照舊由呼叫者注入工具的輸出（`PlanContext` 的 `dusk`、`stations`、`road_events`、`rule3`；E2 由凍結的資料檔讀入，`experiments/e2/runner.py`） |
| 09–15 | 每個候選的評估、狀態與 RANK | `planner/evaluate.py`（`evaluate_round` 逐一呼叫 `_candidate`）：ETA `pace/table.py` 的 `compute_eta`（之前以 `routes/rebuild.py` 的 `check_category_scheme` 守門）；油量 `sources/fuel.py` 的 `compute_fuel_plan`；規則 1、4 `validator/rules.py`、規則 2 `validator/rule2.py`、規則 3 注入的 `Rule3Input`（產品的提供者是 `planner/rule3_provider.py` 的 `build_rule3_input`）；逐段天氣 `weather` 由 `planner/evaluate.py` 的 `_rule3` 取得、`_checked_weather` 核對；狀態 `validator/status.py` 的 `plan_status`；best `validator/status.py` 的 `recommend`（`rank_key`） | 已實作（以合成資料測試）。規則 3 的產品判定：已實作（以合成資料測試，SPEC-WX）；正式入口以 `ProductRouteTools` 接上（SPEC-CONF），以當天取得的預報快照的判定只在 W-LIVE-2～4 執行過（W-LIVE-2、3 是 B3 上的紀錄；§11） | 不含 LLM。逐段天氣與規則 3 的結果或 ETA 不一致時，該候選拋出例外，這一輪是評估失敗（第 16 行；SPEC-WX 的 WX-3）。best 在一輪的候選全部評估之後由 `recommend` 一次選出（INFEASIBLE 不參與；兩個候選 RANK 相同是錯誤）。V_all 是各輪的全部候選（`planner/replan.py` 的 `ReplanResult.candidates`），寫入結果的 `candidates` |
| 16 | EVALUATION_FAILED | `planner/evaluate.py`（任何一步拋出例外就停止這一輪）、`planner/replan.py`（沒有 `stop_reason`）、`planner/run.py`（`evaluation_failed`） | 已實作（以合成資料測試） | 配速資料涵蓋比例的計算失敗、休息對不到路線目錄、不含休息的 ETA 計算失敗時，在第 0 輪的候選之前就是 `evaluation_failed`（CL-PLN-2、CL-PLN-15） |
| 17 | 結束條件 | `planner/replan.py`（`plan_rounds`：`recommend` 有結果是 `found`；重新規劃 2 次之後是 `max_replans`）；`MAX_REPLANS = 2`（`plan/tables.py`） | 已實作（以合成資料測試） | — |
| 18 | PLANNER_REPLAN | `planner/replan.py`（`plan_rounds` 呼叫注入的 `PlanContext.planner.replan`）；`planner/llm/steps.py`（`LlmPlanner.replan`） | 已實作（以合成資料測試，LLM 只以腳本化的 transport 測試）。以真實 API 執行過的 work item：技術檢查 W-PLN-LIVE-1；E2 的 Pilot 與正式執行中的 A3 也以真實 API 執行產品的 LLM 步驟（§11）。現況（2026-12-05，程式基線 `058b19e`）：W-LIVE-2～4 的規劃都沒有進入重新規劃（W-LIVE-2、3 是 B3 上的紀錄；§11），所以正式入口中真實的 REPLAN 呼叫 NOT RUN | 交給 Planner 的輸入不含座標（RP-7）；REPLAN 不使用知識庫（DD-KB-8）；這一步失敗時重新規劃結束（`no_valid_change`） |
| 19 | 不合法或沒有實質差異 | `planner/replan.py`（`_proposal`、`_apply` 檢查合法性，RP-3；比較前後的安排，RP-5） | 已實作（以合成資料測試） | 騎士指定的休息與加油停留不會被移除、搬移或縮短 |
| 20 | 進入下一輪 | `planner/replan.py`（`plan_rounds` 套用新的安排，輪次加一） | 已實作（以合成資料測試） | ctx 改變的只有休息與加油安排 |
| 21 | INFEASIBILITY_REPORT | `planner/run.py`（`infeasible`）、`planner/assemble.py`（`infeasibility_report`）；`validator/status.py`（`fail_counts`、`representative_failure`） | 已實作（以合成資料測試） | FAIL 統計與代表性失敗候選取自最後一輪的候選（AS-5）；全部輪次的候選另外保留在結果中。ALTERNATIVES 是代表性失敗候選每一條 FAIL 規則一則固定文字，不自動執行，標為沒有驗證 |
| 22 | TEMPLATE | `planner/assemble.py`（`compose_template`） | 已實作（以合成資料測試） | — |
| 23 | PLANNER_EXPLAIN | `planner/assemble.py`（`rule5_gate` 呼叫 `PlanContext.planner.explain`）；`planner/llm/steps.py`（`LlmPlanner.explain`）；檢索 `planner/kb_query.py`（`query_terms`）與 `kb/store.py`（`search`）；知識庫的附加規則 `planner/llm/explain_kb.py`（`_KB_RULES`） | 說明的步驟與知識庫的檢索：已實作（以合成資料測試，LLM 只以腳本化的 transport 測試；SPEC-KB；附加規則的第六條是 SPEC-KB v1.1 的 DD-KB-7 v1.1，§7）。現況（2026-12-05，程式基線 `058b19e`）：以真實 API 執行過的 work item：技術檢查 W-PLN-LIVE-1；E2 的 Pilot 與正式執行中的 A3；W-LIVE-2（B3 上的紀錄；四次都有說明文字，`citations` 都是空的）；W-LIVE-3（B3 上的紀錄；以程式呼叫後端的三次規劃，說明都有附上，`citations` 都是空的）；W-LIVE-4（B4；以程式呼叫後端的三次規劃，說明都有附上，Planner 的說明都使用並引用了知識庫的條目；正式入口的兩次規劃中，一次在畫面顯示出處，一次沒有）（§11） | 只在模板通過規則 5 之後呼叫一次。主程式把 0～3 筆檢索到的摘要放進輸入；只有語言模型引用的條目才成為 `citations`，引用不在檢索結果中的代號時輸出不合格（DD-KB-6）。E2 在沒有知識庫的情況下執行（D-36） |
| 24 | 附加說明 | `planner/assemble.py`（`rule5_gate`）；`validator/rule5.py`（`check_traceability`） | 已實作（以合成資料測試） | 沒通過的文字不顯示，只記錄在內部的 `rule5_log` |
| 25 | 最終檢查 | `planner/assemble.py`（`rule5_gate`）；`planner/run.py`（`output_validation_error`） | 已實作（以合成資料測試） | 實作先檢查模板本身；模板沒通過時不呼叫 EXPLAIN，直接是 `output_validation_error`（AS-4） |
| 26 | RENDER | `planner/run.py`（`PlanOutcome`；結果先以 `plan/validate.py` 的 `validate_plan_response` 檢查）；介面 `app/mtc_app/results.py`（`render_plan_result`、`render_weather`）與 Presentation Module `app/mtc_app/visual.py`（`render_departure_clock`、`render_daylight_window`、`render_mission_validation`、`render_validation_matrix`）；CLI `product/__main__.py`（`main`） | 結果的組成、頁面、逐段天氣與 CLI：已實作（以合成資料測試）。Presentation Module（MVP+）：已實作（以合成資料測試），只呈現結果、不計算新的判定。示範入口是示範（模擬）：合成資料、腳本化的 Planner，不是實際執行。現況（2026-12-13，程式基線 `85a5c5a`）：正式入口以 `--config` 啟動時可以走到這一行；以真實資料走到這一行只在 W-LIVE-2～4（W-LIVE-2、3 是 B3 上的紀錄，W-LIVE-4 是 B4 上的紀錄；§11）；MVP+ 上以正式入口實際規劃 NOT RUN | `CONDITIONAL` 的 UNKNOWN 規則列在固定模板與頁面中。CLI 的標準輸出只有結果類型、計畫狀態與路線錯誤代碼（§10） |

排序與候選搜尋的測試規格（實作時必須有的測試）。現況（2026-12-05，程式基線 `058b19e`）：排序與候選搜尋的程式（`validator/status.py`、`planner/evaluate.py`、`planner/replan.py`）自 `2141ab4` 起沒有變更，`tests/test_integration_pln.py` 在 KB-2（#78）與 CONF-3（#84）有小幅修改。16 項都有對應的測試，在 `tests/` 的 `test_validator_val1.py`、`test_planner_pln3.py`、`test_planner_pln4.py`、`test_integration_pln.py` 與 `test_routing_engine.py`；逐項的測試名稱在 `docs/governance/records/worklog/issue-44.md`，在 `2141ab4` 上重新核對與執行的紀錄在 `issue-74.md`；在 `9fefbb7` 與 `058b19e` 上都沒有逐項重新核對，完整 pytest 的結果見 §10。這些測試只用合成資料與腳本化的 Planner，證明的是程式的行為，不是真實資料、真實 API 或實驗的結果：

1. 兩個候選都是 `FEASIBLE`：選出發較晚的。
2. 較晚的候選是 `CONDITIONAL`、較早的是 `FEASIBLE`：選 `FEASIBLE` 的。
3. 沒有 `FEASIBLE`、有多個 `CONDITIONAL`：選其中出發最晚的，並列出 UNKNOWN 的規則。
4. 出發最晚的候選保守估計超過期限（規則 1 為 FAIL）：不被選中。
5. 全部 `INFEASIBLE`：`best` 為空，進入重新規劃或不可行報告。
6. 把候選的評估順序打亂，選到的仍是同一個。
7. 天氣規則為 UNKNOWN、另一條規則為 FAIL：該候選是 `INFEASIBLE`，不是 `CONDITIONAL`。
8. 暮光終為 UNKNOWN、保守估計超過最晚抵達終點時間：規則 1 是 FAIL。
9. 完整評估：候選數量很多時（例如超過 40 個）仍然全部評估，已評估的候選數等於候選總數，沒有候選被略過。
10. 評估失敗或中止（例如某個候選的評估發生錯誤）：輸出不出現「最晚的可行出發時間」的說法，也不把已評估的部分當成完整的結果。
11. 重新規劃提出的安排不合法，或和前一輪沒有實質差異：提前停止，不再評估。
12. 重新規劃 2 次後仍然沒有可用的候選：回報不可行，不做第 3 次。
13. 固定模板優先：Planner 的說明通過規則 5 時附加在模板之後；沒通過時輸出只有模板，不重新產生說明。最終輸出沒通過規則 5 時回報輸出驗證錯誤，計畫不標示為 `FEASIBLE` 或 `CONDITIONAL`，也不重新搜尋。
14. 沒通過規則 5 的文字不會出現在輸出裡；內部紀錄保留每一次的結果。
15. 路線引擎失敗，或回傳的路線沒有通過採用條件（回應有警告；國道檢查沒通過，包含訊號互相矛盾與無法驗證；起點、終點或中間位置（途經點、公路的進入端）的偏移超過 200 m）：回報明確的錯誤，不存成快照；一般模式不改用已失效的路線快照。不進入候選評估，LLM 的輸出不會被當成路線。
16. 來回行程的期限：規則 1 檢查的是回到出發點（路線終點）的保守估計。抵達折返點的時間在期限內、回到出發點的保守估計超過期限時，規則 1 是 FAIL。

與 Proposal §4.8 Algorithm 1 的差異：三個專責 Agent 改為工具；`BUILD_ROUTE` 由確定性的路線工具執行（第 03–04 行，CR-01 恢復），`SEGMENT_FEATURES` 簡化為依曲率的路段類別；P50／P90 改為典型與保守估計；油量檢查改為從出發油量逐段計算；LLM 的組裝移出候選迴圈，候選的數值、規則判定與排序由確定性程式執行（第 09–15 行）；驗證結果改為三值，候選依計畫狀態與出發時間排序；移除寫入騎士記憶。Proposal 的流程圖 [docs/figures/flowchart.png](docs/figures/flowchart.png) 是縮減前的版本；MVP 的 Flowchart 見 §3.1。

Proposal 的 Algorithm 2（配速模型更新）在 MVP 簡化為 §5 的資料處理流程加上重建配速表，不訓練分位數模型，也不計算 conformal 校正量。CR-01 恢復 Profile 更新：新上傳的 GPX 合併去重複後重建配速表（FR2）。

## 9. Implementation Mapping

### 9.1 模組對應

程式結構與它在程式基線 `85a5c5a` 的位置（現況（2026-12-13，程式基線 `85a5c5a`）；`src/`、`experiments/` 的列依 `git ls-tree -r --name-only 058b19e -- src app experiments tests` 寫成，`85a5c5a` 的 `src/` 與 `058b19e` 相同（`git diff --quiet 058b19e 85a5c5a -- src pyproject.toml` 的 exit code 是 0），`experiments/` 與 `3bccc55` 相同、比 B4 只多了 W-LIVE-4 的摘要 `experiments/cwa_probe/results/probe-20261205-live4.json`；`app/` 在 MVP+ 新增 `mtc_app/visual.py`，改了 `page.py`、`results.py`、`texts.py`）。各項的狀態用語（ST-\*）、依據與未完成的部分見 §9.7。

| 模組 | 位置（程式基線 `85a5c5a`） | 對應 | 範圍 |
| --- | --- | --- | --- |
| GPX 匯入、裁切、清理、切段；清單合併與去重複、只讀幾何的 GPX 讀取（CR-01） | `src/moto_copilot/ingest/`：`gpx.py`、`segments.py`、`geometry.py`（只讀幾何的 GPX 讀取，SPEC-R1）、`__main__.py`（重建指令 `python -m moto_copilot.ingest`：需要先有行程清單，只開啟清單中的配速行程，SPEC-B1 的 #9）。停等事件與三種分類已實作（以合成資料測試，SPEC-B1 的 #9）；清單合併、以內容去重複與 Profile 更新在 `src/moto_copilot/history/`（`store.py`、`ledger.py`、`reading.py`、`__main__.py`；SPEC-ING，已實作（以合成資料測試）） | FR2、NFR2、§5 | Must |
| 路線解析：路線引擎、路線快照、國道檢查、目標 GPX，三個來源共用一個介面（CR-01） | `src/moto_copilot/routing/`：`snapshot.py`、`canonical.py`、`request_key.py`、`store.py`、`target_gpx.py`、`valhalla.py`、`adoption.py`、`source.py`（共用的介面 `get_route`）；真實的傳輸層在 `http_transport.py`（CL-R1-25）。已實作（以合成資料測試，SPEC-R1）；產品中的真實路線請求 NOT RUN。E2 第二階段的 W-E2-ROUTE 以 `get_route` 對公開地標送出 18 個真實請求、取得四條路線的快照（快照在 repo 之外；`docs/governance/records/worklog/20261128-e2-route.md`），那是 E2 的資料準備，不是產品的執行 | FR1、§4.1、§5 | Must |
| 路線目錄；沿線檢查點、路段對應鄉鎮、配速資料中的路線涵蓋比例（CR-01） | `src/moto_copilot/routes/`：`segmenting.py`（切段與分類）、`checkpoints.py`（檢查點、加油站投影與路線目錄）、`coverage.py`（`ridden_share_pct`）、`rebuild.py`（RI-1～RI-3）、`towns.py`（路段對應鄉鎮，SPEC-WX 的 WX-1）、`boundary_import.py`（鄉鎮界線檔的轉換，SPEC-WX 的 WX-2）；`catalog.py` 是 M1-B Spike 的示範路線目錄（`route_source = trip` 的 R01、R02）。已實作（以合成資料測試，SPEC-RTE、SPEC-WX）。`boundary_import.py` 以真實的界線檔執行過一次（W-RTE-TOWN-CONVERT），輸出的鄉鎮檔在 repo 之外、不進 git | FR1、FR5、§5 | Must |
| 配速表、ETA、安全餘裕 | `src/moto_copilot/pace/table.py`：配速表（停等比例、分級門檻、餘裕係數、`research-`／`user-` 版本）與 ETA（停等寬放、安全餘裕）。已實作（以合成資料測試，SPEC-B1 的 #10、#11） | FR3、§6.1 | Must |
| 資料工具：預報、暮光終、加油站與續航、路況事件 | `src/moto_copilot/sources/`：`fuel.py`（油量的逐段計算，SPEC-VAL 的 VAL-2）、`cwa.py`（氣象署開放資料的 client，授權碼只放在 header）、`forecast.py`（預報快照的解析、合併與降雨機率的查詢）、`dusk.py`（民用暮光終表）、`stations.py`（中油加油站資料的轉換）與站點快照 `snapshots/stations-cpc-20261128.json`、`road_events.py`（路況事件情境檔）。已實作（以合成資料測試；SPEC-SRC v1＋v2，phase-accepted 2026-11-28，`docs/governance/records/decisions/decision-20261128-spec-src-phase-acceptance.md`）。Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成。正式入口讀取設定檔指定的快照檔（`src/moto_copilot/product/components.py`）；目前沒有真實的路況事件來源 | FR4、FR5、NFR4、NFR5 | Must |
| Planner（LLM 與工具呼叫迴圈） | `src/moto_copilot/planner/`：主程式 `run.py`（`start_plan`、`continue_plan`）、`guard.py`、`form.py`、`types.py`、`profile.py`、`understand.py`、`breaks.py`、`evaluate.py`、`replan.py`、`assemble.py`、`weather.py`（逐段天氣與路線終點的暮光縣市，SPEC-WX 的 WX-4）、`rule3_provider.py`（規則 3 的產品判定，SPEC-WX 的 WX-4）；LLM 的三個步驟在 `llm/`（`steps.py`、`prompts.py`、`transport.py`、`budget.py`、`privacy.py`；知識庫的附加規則 `explain_kb.py`，SPEC-KB、SPEC-KB v1.1）。已實作（以合成資料測試，LLM 只以腳本化的 transport 測試；SPEC-PLN、SPEC-WX）。現況（2026-12-05，程式基線 `058b19e`）：LLM 的三個步驟以真實 API 執行過的都是 work item 的執行：技術檢查 W-PLN-LIVE-1（`experiments/pln_live/`）與 E2 的 Pilot、正式執行中的 A3；正式入口以 `--config` 啟動、金鑰存在時建立 Planner（`src/moto_copilot/product/backend.py`），W-LIVE-2～4 以它執行（W-LIVE-2、3 是 B3 上的紀錄；§11）。檢索的關鍵字在 `planner/kb_query.py`（SPEC-KB）。Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成。 | FR1、FR6、Architecture ③ | Must |
| Validator（規則 1–5） | `src/moto_copilot/validator/`：`rules.py`（規則 1、4）、`rule2.py`、`rule3.py`（規則 3 的範圍判定）、`rule5.py`、`status.py`（計畫狀態與排序）、`results.py`。已實作（以合成資料測試，SPEC-B1 的 #8、SPEC-VAL）；規則 3 的產品判定由 `planner/rule3_provider.py` 以預報快照與路段對應鄉鎮組成，再呼叫這裡的 `judge_rule3`（以合成資料測試，SPEC-WX） | FR6、NFR1、§4.2 | Must |
| 結果的 Schema、交叉檢查、固定表、固定文字與顯示格式 | `src/moto_copilot/plan/`：`schema.py`、`validate.py`、`tables.py`、`texts.py`、`display.py`。已實作（以合成資料測試，SPEC-CON） | FR6、FR7、NFR1 | — |
| 知識庫；公路與地標詞彙表（CR-01） | `src/moto_copilot/kb/`：`store.py`（知識庫與關鍵字檢索）、`vocabulary.py`（詞彙表檔）、`content/kb-v1.json`、`content/vocabulary-v1.json`；檢索的關鍵字 `planner/kb_query.py`；詞彙表的資料型別 `PlaceVocabulary` 在 `planner/profile.py`；知識庫的附加規則 `planner/llm/explain_kb.py`（第六條是 SPEC-KB v1.1 的 DD-KB-7 v1.1）。已實作（以合成資料測試，SPEC-KB、SPEC-KB v1.1） | §7 | Must |
| Streamlit 介面（Profile 上傳與涵蓋度摘要、三個畫面；MVP+ 是寬版的兩區版面） | `app/`：正式入口 `main.py` 與頁面 `mtc_app/`（`backend.py`、`page.py`、`form.py`、`session.py`、`results.py`、`texts.py`，以及 MVP+ 的 Presentation Module `visual.py`：Departure Clock、Daylight Window、Mission Validation、Validation Matrix 與品牌圖形，只呈現結果，是 `app/` 中唯一呼叫 `st.html` 的模組，PG-2 的受限例外，SPEC-APP v1.1 §14.2）；主題設定在 `.streamlit/config.toml`（Ridgeline 深色）；示範入口 `demo.py` 與示範後端 `mtc_demo/`（`backend.py`、`cases.py`、`fixtures.py`、`scripted.py`）。頁面已實作（以合成資料測試，SPEC-APP；寬版與 Presentation Module 是 SPEC-APP v1.1）；示範入口是示範（模擬）；正式入口不帶 `--config` 時不能規劃，以 `--config` 啟動時由 `src/moto_copilot/product/`（`backend.py`、`config.py`、`files.py`、`components.py`、`resolver.py`、`route_tools.py`、`keys.py`、CLI `__main__.py`；SPEC-CONF）提供後端；歷史 GPX 的上傳與逐段天氣、出處的顯示已實作（以合成資料測試；SPEC-ING、SPEC-CONF） | FR2、FR7、§9.6 | Must |
| UI-0 Mock-data Skeleton（CR-01 的 UI Delta Prototype） | `app/ui0_mock_app.py`、`ui0_scenarios.py`、`ui0_texts.py`、`ui0_guard.py`（SPEC-UI0；只用模擬資料，不進產品路徑） | §9.6 | — |
| E1 Lite | `experiments/e1_lite/`：`freeze.py`、`metrics.py`、`geometry.py`、`holdout_eval.py`、`run_e1.py`、分析計畫 `ANALYSIS_PLAN.md`；凍結清單 `experiments/freeze/FM-20261120-01.json`；凍結前的檢查（R0、G-REG、AQ-1）`experiments/e1_prep/prefreeze_checks.py`；公開的結果表 `experiments/e1_lite/results/pace_only/`、`final/`（`e1-results.json`、`e1-results.md`）。程式與分析計畫已凍結；2026-11-28 正式執行一次（W-E1-RUN，結果見 §11） | §6.2、§11 | Must |
| E2（題庫、Oracle、三組執行） | `experiments/e2/`：`bank.py`（題庫、標準答案與詞彙檔的格式）、`oracle.py`、`manifest.py` 與 `freeze_e2.py`（E2 凍結清單與凍結腳本）、`groups.py`、`prompts.py`、`tools.py`、`transport.py`（A1、A2 的執行與任務說明）、`runner.py`、`run_e2.py`（A3 與 Runner）、`metrics.py`、`report.py`；分析計畫 `ANALYSIS_PLAN.md`（v1）、`ANALYSIS_PLAN_v2.md`、`ANALYSIS_PLAN_v3.md`（第一階段凍結的是 `E2-AP-v3`）；詞彙檔 `bank/E2-VOCAB-v1.json`。凍結資料的組裝與鄉鎮的獨立腳本在 `experiments/e2_data/`（`build_data.py`、`town_oracle.py`，Lightweight 的 E2D-2、E2D-1）。已實作（以合成資料測試；SPEC-E2，phase-accepted 2026-11-28）；第一階段凍結見 `docs/governance/records/decisions/decision-20261128-spec-e2-phase-acceptance.md`；現況（2026-12-05，程式基線 `058b19e`）：題庫與標準答案 `bank/E2-BANK-v1.json`、`bank/E2-KEY-v1.json`，第二階段的凍結清單 `freeze/E2FM-20261129-01.json`，Pilot 的凍結清單 `pilot/E2FM-20261203-01.json`，正式 E2 的結果 `results/report-E2FM-20261129-01.md`、`.json` 與補充說明 `results/notes-E2FM-20261129-01.md`；Pilot 已執行一次（不是 E2 的結果），正式 E2 已在 2026-12-03 執行一次（§11）；只用 R1～R3（D-31），在沒有知識庫的情況下執行（D-36） | §6.3、§11 | Must |
| 資料契約 v0.3 的 Schema 與驗證；E1 凍結清單的格式 | `src/moto_copilot/contracts/`：`schemas.py`、`validate.py`、`__main__.py`（契約 CLI）、`freeze_manifest.py`（凍結清單的格式與核對，SPEC-E1 的 E1-2）。依 v0.3 檢查（SPEC-B1 的 #7、SPEC-R1 的 R1-1） | §5 | Pre-Spec Spike 的準備，不是產品功能 |
| 測試 | `tests/`：各模組的測試與合成的 fixture（`tests/fixtures/`）；都使用合成資料，不讀 GPX、不呼叫 API | — | Must |
| LLM Tool Calling Smoke Test | `experiments/llm_smoke_test/`：`smoke_test.py` 與 `results/`（2026-11-14 的本地驗證；2026-11-20 C3 的兩次真實 API 執行） | PD-5、驗收條件 L2–L6 | M0 驗證用，不是產品程式 |
| CR-01 技術檢查的腳本 | `experiments/cr01_checks/`（已進版控；其中讀私有資料的腳本，沒有專題負責人的授權不執行） | §13.5 | 技術檢查用，不是產品程式，也不是 E1／E2 |
| 氣象署的結構探測工具 | `experiments/cwa_probe/probe.py` 與摘要 `experiments/cwa_probe/results/`（SPEC-SRC 的 SRC-2；W-SRC-PROBE、W-SRC-PROBE-2 的三份摘要；現況（2026-12-05，程式基線 `058b19e`）：另有 E2 的資料準備 W-E2-WX 的兩份摘要 `probe-20261129-e2wx-1.json`、`probe-20261129-e2wx-2.json`，W-LIVE-2 的兩份摘要 `probe-20261204-live2.json`（未被使用）、`probe-20261205-live2.json`，W-LIVE-3 的摘要 `probe-20261205-live3.json`，W-LIVE-4 的摘要 `probe-20261205-live4.json`（B4 之後加入）與出處說明 `ATTRIBUTION.md`；原始回應在 repo 之外） | §4.2、§5 | 技術檢查用，不是產品程式，也不是 E1／E2 |
| Planner 的真實 API 技術檢查 | `experiments/pln_live/live_check.py` 與報告 `experiments/pln_live/results/live-20261128-01.json`（W-PLN-LIVE-1；示範入口的 17 個合成案例） | PD-5、§9.7 | 技術檢查用，不是產品程式，也不是 E2 |
| M1-B Spike 的腳本 | `experiments/m1b_spike/run_m1b.py` | §9.3 | — |

「範圍」欄寫「—」的三列（`plan/`、UI-0 Skeleton、M1-B Spike 的腳本）是本次只補上位置的列，不新增任何 Must 或 Should；範圍以 §2.3 為準。

Proposal 階段規劃的 `features/`（地形、曲率、道路等級特徵）不建立；路段類別的計算放在 `pace/`。原本的 `agents/` 拆成 `planner/` 與 `validator/`。

技術選擇（現況（2026-12-05，程式基線 `058b19e`）；`pyproject.toml` 自 `9cc4773` 起沒有變更）：Python（`requires-python = ">=3.11"`；測試只在 Windows 的 Python 3.11.2 上執行過，其他版本與平台 NOT VERIFIED）、jsonschema、Streamlit 1.67.0（`ui` extra）；pandas 沒有使用。LLM 使用 Claude，透過 Anthropic 官方的 Python SDK（`llm` extra，`anthropic>=2.8`）呼叫；模型依 PD-5 的決定是 `claude-sonnet-5-5`（見下）。路線引擎暫定為公開的 Valhalla 伺服器（機車設定、避開國道；參數是 `use_highways: 0`，每個結果另做國道檢查），以 HTTP 呼叫，屬有條件批准（§3）。scikit-learn、statsmodels、LightGBM 只在做 Should 項目時加入。

**LLM 選型（PD-5）。** 模型在真實 API 的 Smoke Test 與開發情境評估之後選定：**已選定 `claude-sonnet-5-5`**（專題負責人 2026-11-20；`docs/governance/records/decisions/decision-20261120-pd5-model.md`）。依據是 C3 的 LLM 半部在 2026-11-20 的第二次真實 API 執行（第一次因憑證被拒絕，沒有任何案例）：`claude-sonnet-5-5` 通過腳本的 L2–L6 與 P1–P4；`claude-haiku-5-5` 的 P1 是 8/9，沒有達標；`claude-opus-5-5` 依腳本的規則沒有測（`docs/governance/records/worklog/20261120-c3-smoke.md` 第 9 節）。這是技術檢查：工具是模擬的，每個案例只重複 3 次，不是 E1 Lite 或 E2 的結果，也不是產品的驗證。C3 整體不是 PASS：氣象署授權碼還沒有申請。（2026-11-28 的現況註記：授權碼已由專題負責人填入未追蹤的 `.env`（D-3、D-14，`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 1、5 節）；SPEC-SRC 把 W-SRC-PROBE 定為 C3 氣象署半部的執行（`docs/governance/records/decisions/derivation-spec-src.md` 第 5.4 節），它已在 2026-11-28 執行（independent audit PASS，`docs/governance/records/audit/20261128-src-probe-c1-r1.md`）；沒有任何紀錄把 C3 整體判定為 PASS。）§13.4、§13.5 寫的 NOT RUN 與 BLOCKED 是當時的紀錄。Smoke Test 使用假的工具與固定的少量提示，不連接真實資料。候選模型必須通過以下全部驗收條件：

| 編號 | 驗收條件 |
| --- | --- |
| L1 | 支援以 JSON Schema 定義的工具呼叫 |
| L2 | 每個測試提示都呼叫正確的工具，參數符合 Schema |
| L3 | 能完成至少兩步的連續工具呼叫，後一步使用前一步的工具輸出 |
| L4 | 最終輸出符合結構化計畫的格式（含計畫狀態與 UNKNOWN 項目） |
| L5 | 工具回傳 UNKNOWN 時，不自行補上數值 |
| L6 | 能處理繁體中文的問題與地名 |
| L7 | 可以固定模型 ID 與可設定的生成參數，讓 E2 三組使用同一組設定。Claude 現行模型不接受自訂的取樣參數（temperature 等），能固定的是模型 ID、effort 與 max_tokens |
| L8 | 依單價與預估用量粗估，Smoke Test 加上完整 E2（三組 × 12–15 題）的費用在預算上限內 |

選型規則：候選要同時通過 L1–L8 與開發情境評估（P1–P4，見下表），在通過的候選中選費用最低者。選定的模型、測試日期與各條結果記錄在 Change Log。依 CR-01 的時程，憑證最晚 11/20 到位並完成選型；超過 11/22 時 Planner 與 E2 順延，先放掉 Should（§9.3）；正式 E2 最晚 12/8 開始；題數不足 12–15 題時明示未達原訂的驗收條件（§13.5 P-10）。

**候選模型與測試設定（2026-11-14 定案）。** 供應商選定 Anthropic。

| 項目 | 設定 |
| --- | --- |
| 候選模型 | `claude-haiku-5-5`、`claude-sonnet-5-5`、`claude-opus-5-5`，由便宜到貴依序測試 |
| 測試範圍 | 至少測試 Haiku 與 Sonnet；Opus 只在前兩者都沒有達標時才測試 |
| Smoke 案例（L2–L6） | C1–C3，共 3 個，每個模型每個案例跑 3 次 |
| 開發情境（P1–P4） | D1–D3，共 3 個，每個模型各跑 3 次：P1 多步規劃（在候選出發時間中選出符合期限的最晚時間）、P2 工具結果的使用、P3 UNKNOWN 的處理、P4 輸出正確性（含計畫狀態）。情境使用假工具，和正式的 E2 題庫無關；不得用正式的 E2 題庫調整或選擇模型 |
| 生成參數 | effort 為 `medium`；max_tokens 為 4096，只在報告出現截斷（`truncated_runs` 大於 0）時才調高；不送取樣參數；thinking 維持模型預設 |
| 拒答的處理 | 不啟用伺服器端的 fallback：fallback 會讓另一個模型代答，而測試要量的是指定的那個模型。拒答記為該次失敗 |
| 支出控制 | 上限 US$3，由 `--max-usd` 指定。每次呼叫前以最壞情況預估，會超過上限就停止；每次呼叫後記錄實際的 Token 數與估算費用，並在整個多輪工具呼叫中累計 |
| 端點檢查 | 真實測試前檢查 `ANTHROPIC_BASE_URL`：不是 `https://api.anthropic.com` 就不執行。SDK 的 client 另外固定使用官方端點，憑證不會送到其他位置 |
| 沒有憑證時 | 狀態維持 NOT RUN，不發出任何呼叫，也不搜尋金鑰 |

**LLM API 預算（M0 決策，暫行）。**

- 整體上限暫列 US$30，涵蓋 Smoke Test 與 E2。這是預算上限，不是已核准的支出；實際支出要先經使用者核准。
- **已核准的部分：M0 Smoke Test 的實際 API 支出上限 US$3**，包含在 US$30 之內。不得超過；不足時回報，不自行追加。E2 的支出尚未核准。
- Smoke Test 的順序：先用 Mock Tools 做本地驗證（不呼叫 API），通過後才做少量的真實 API Tool Calling 測試。每次測試記錄模型、Token 數、估算費用與結果。
- 累計達 US$24 時提醒；達 US$30 時停止發出新的實驗呼叫。
- M3 開發與 Demo 期間的 LLM 費用不在這個上限內，另行估算與核准。
- C3 的實際使用（2026-11-20）：兩次真實 API 執行合計估計 US$0.257251（第一次 US$0，第二次 US$0.257251），在已核准的 US$3 之內。這是腳本依 token 數與單價表推算的**估計，不是帳單**；實際帳單由專題負責人確認（`docs/governance/records/worklog/20261120-c3-smoke.md` 第 9.3、11.2 節）。
- 依 D-1、D-2（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 1、2 節），專題負責人在 2026-11-27 授權整體 US$30 的額度，涵蓋 Planner 的開發與 Demo、E2 的 Pilot 與正式 E2；累計 US$24 提醒、US$30 停止；每個會花錢的 work item 由 Design Authority 分配子額度，程式的上限是子額度的 80%，跨次的累計記在 run record。上面「E2 的支出尚未核准」與「M3 開發與 Demo 期間的 LLM 費用不在這個上限內」是這項授權之前的條文。現況（2026-12-05，程式基線 `058b19e`）：授權之後已使用的是估計 US$6.629282（估計，不是帳單；實際帳單 NOT VERIFIED）：W-PLN-LIVE-1 US$0.205356（子額度 US$3.00）、E2 的 Pilot US$0.46264（子額度 US$3.00，D-33）、正式 E2 US$2.112178（子額度 US$15.00，D-34）、W-LIVE-2 US$2.444166（子額度 US$3.00，D-45；腳本執行的估計 US$0.044166，介面執行以上限 US$2.40 全額計入，實際值 NOT VERIFIED）（`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 122、129、305、307、430、431）；W-LIVE-3 US$0.555834（`usage()` 的估計 US$0.045592＋上界 US$0.510242；W-LIVE-2／3 的子額度 US$3.00，D-63，已用完；`docs/governance/records/worklog/20261205-live3.md` 第 15.9 節）；W-LIVE-4 US$0.849108（估計 US$0.049108＋該次的上限 US$0.80 全額計入，介面不輸出 `usage()`，實際值 NOT VERIFIED；子額度 US$2.00，D-65；`docs/governance/records/worklog/20261205-live4.md` 第 23 節）。
- L8 在 M0 只能粗估。完整 E2 的成本在 Pilot 之後重新估算（§6.3）；估算超過剩餘預算時先停下來，由使用者決定做法。若因此更換模型，要重做 Smoke Test，而且三組一起換。

### 9.2 模組依賴

| 模組 | 依賴 | 限制 |
| --- | --- | --- |
| `ingest` | 原始 GPX（版控外） | — |
| `routing` | 公路與地標詞彙表（`kb`）；路線引擎或已凍結的路線快照；目標 GPX 的幾何讀取（`ingest`）。程式基線 `9cc4773` 匯入的是 `contracts.schemas`、`ingest.geometry`、`ingest.segments`。現況（2026-12-05，程式基線 `058b19e`）：`routing` 不匯入 `kb`；正式入口的路線解析在 `product/resolver.py`，以詞彙表與錨點檔把地點轉成引擎請求（SPEC-CONF）；`http_transport.py` 的節流與 User-Agent 在 CONF-7 加入 | 不含 LLM。對外請求只使用公開地標，不送出私有 GPX 或住家位置。失敗時回傳明確的錯誤，不產生替代路線 |
| `routes` | `routing` 的路線幾何；`ingest` 的衍生路段表與裁切後軌跡。程式基線 `b4ed9c6` 的 `towns.py` 匯入 `ingest.geometry` 與 `routes.segmenting`，鄉鎮檔由呼叫者提供；`boundary_import.py` 只用標準函式庫 | 路段對應鄉鎮在本機進行，不送出座標（§5） |
| `pace` | `ingest`、`routes` | — |
| `sources` | `routes`、`pace`（需要抵達時間）。程式基線 `b4ed9c6` 的匯入：`cwa.py`、`forecast.py` 匯入 `contracts.freeze_manifest`；`dusk.py`、`stations.py`、`road_events.py` 另外匯入 `planner.types`；`fuel.py` 匯入 `contracts.validate` 與 `plan`。抵達時間由呼叫者傳入 | 失敗時回傳 UNKNOWN，不拋出預設值。氣象署的授權碼只放在請求的 header，不寫入 URL、檔案或輸出（`cwa.py`） |
| `validator` | 結構化計畫、工具輸出 | **不得匯入** `planner` 或任何 LLM 客戶端 |
| `planner` | `routing`、`pace`、`sources`、`kb`、`validator` 的結果。程式基線 `9cc4773` 另外匯入 `routes`、`plan`、`contracts.validate`；`b4ed9c6` 的 `weather.py`、`rule3_provider.py` 匯入 `sources.forecast`、`sources.dusk`、`routes.towns`、`validator` 與 `plan`。現況（2026-12-05，程式基線 `058b19e`）：`planner/run.py`、`planner/types.py` 匯入 `kb` 的型別，`planner/kb_query.py` 產生檢索的關鍵字（SPEC-KB） | 不能改寫 `validator` 的結果；不產生也不修改路線。送給語言模型的只有騎士自己輸入的行程文字、結構化的條件，以及不含座標與軌跡點的工具輸出（含計畫路線的道路名稱）；不送原始 GPX、逐趟的騎乘資料（含騎乘的日期時間）、GPX 的路徑與檔名、住家位置。起點只以出發錨點的名稱表示 |
| `kb` | 呼叫者讀入的知識庫檔與詞彙表檔的位元組。現況（2026-12-05，程式基線 `058b19e`）：已實作（以合成資料測試，SPEC-KB） | 不開檔、不連網、不讀環境變數、不寫 log（DD-KB-1）；`doc_id` 與摘要不含數字，不成為規則 5 無法追溯的數值來源（DD-KB-2） |
| `history` | `ingest`、`pace`、`contracts` 的既有函式（DD-ING-1）。現況（2026-12-05，程式基線 `058b19e`）：已實作（以合成資料測試，SPEC-ING） | 不連網、不寫 log、不讀環境變數；不匯入 Planner、Validator 或語言模型的程式；不開啟行程清單中非配速行程所指的檔（DD-ING-10） |
| `product` | `plan`、`planner`（`planner.llm` 只限 `budget`、`transport`、`steps`）、`routing`、`routes`、`sources`（不含 `cwa`）、`kb`、`history`、`pace`（DD-CONF-1）。現況（2026-12-05，程式基線 `058b19e`）：已實作（以合成資料測試，SPEC-CONF） | 不匯入 `experiments`、`app/`、`logging`，不直接匯入 `anthropic`；`planner`、`validator`、`history`、`kb`、`sources`、`routes`、`routing` 不匯入 `product`；產品本身不呼叫氣象署 |
| `plan` | `contracts.schemas` | 結果的 Schema、固定表與固定文字；`validator`、`planner`、`sources`、`app` 都依賴它 |
| `app` | `planner`；`history`、`pace`（Profile 上傳與涵蓋度摘要）；`product`（只有 `app/main.py`）；凍結後的 UI 規範與 UI 差異說明（§9.6）。現況（2026-12-13，程式基線 `85a5c5a`）：MVP+ 的 Presentation Module `app/mtc_app/visual.py` 只匯入標準函式庫、`streamlit`、`moto_copilot.plan` 的 `fmt_time` 與同一套件的 `results`、`texts`；`app/` 中只有它呼叫 `st.html`（`visual.py` 的 `_show`；PG-2 的受限例外，SPEC-APP v1.1 §14.2），沒有 JavaScript（以 `git grep` 在 `85a5c5a` 核對）。以下的匯入在 `058b19e` 核對，MVP+ 沒有改變它們：正式入口 `app/main.py` 匯入 `streamlit`、`moto_copilot.product.backend`（`ENTRY_ENV_FILE`、`load_backend`）與 `mtc_app`（DD-CONF-1 修訂後的 DD-APP-3：`app/` 中只有 `app/main.py` 可以匯入 `moto_copilot.product`）；頁面 `app/mtc_app/` 匯入 `streamlit`、標準函式庫、`moto_copilot.plan`、`moto_copilot.planner` 的 `run`、`form`，`moto_copilot.pace` 的 `timed_rows`、`classify`，以及 `moto_copilot.history` 的 `store`、`reading`（SPEC-ING）。示範入口 `app/demo.py` 與示範後端 `app/mtc_demo/` 的匯入限制是 DD-APP-3（`docs/governance/records/decisions/derivation-spec-app.md` 第 4 節），在 `9fefbb7` 與 `058b19e` 都沒有逐項重新核對。UI-0 Skeleton `app/ui0_*.py` 只用 `streamlit` 與標準函式庫 | 版面與元件依凍結的 Prototype 與 `docs/ui/UI_CR01_DELTA.md`，不另外增加互動。`mtc_app` 不匯入 `moto_copilot.product`；`app/` 的程式都沒有提到 `SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`、`http_transport` 或 `anthropic`（以 `git grep` 在 `058b19e` 核對，在 `85a5c5a` 再核對一次）：金鑰、Planner 與路線服務的 client 只在 `product` 中建立（DD-CONF-14、DD-CONF-17）。經由允許的模組間接載入其他模組不算違反（CL-APP-11） |
| `experiments/e1_lite` | `ingest`、`pace`。程式基線 `9cc4773` 另外匯入 `contracts`（凍結清單）與 `routing`（`run_e1.py` 的路線引擎時間） | — |
| `experiments/e1_prep` | `contracts`（凍結清單）、`ingest`、`pace` | 凍結前的檢查（R0、G-REG、AQ-1），只作描述，不是 E1 Lite 的結果 |
| `experiments/e2` | `planner`（三組設定）。程式基線 `b4ed9c6` 的 E2 程式另外匯入 `contracts`、`routing`、`routes`、`pace`、`sources.forecast`、`sources.fuel`、`ingest.geometry`；`oracle.py` 不匯入任何 `moto_copilot` 的模組 | Oracle 腳本**不得匯入** `validator`、`planner`、`pace`、`sources`、`routing`、`routes`；路線的路段與檢查點由凍結的路線目錄檔案讀取（§6.3） |
| `experiments/e2_data` | `build_data.py`：`contracts`、`plan`、`planner.weather`、`planner.rule3_provider`、`routes`、`sources`，另在函式內以名稱匯入 `experiments/e2/` 的 `bank`、`freeze_e2`、`manifest`、`runner`（`_load_e2_modules`）；`town_oracle.py`：只有 `contracts.freeze_manifest` | 鄉鎮的獨立腳本 `town_oracle.py` 不匯入 `sources`、`routes`、`pace`、Validator、Planner（§6.3 的「路段對應鄉鎮的來源」） |
| `experiments/cwa_probe`、`experiments/pln_live` | `probe.py`：`contracts.freeze_manifest`、`sources.cwa`；`live_check.py`：`planner`、`planner.llm`、`planner.form`、`planner.types`，另匯入示範後端 `app/mtc_demo/` 的 `fixtures` 與 `cases`（所以執行時的匯入路徑含 `app`，§10） | 技術檢查用；只在專題負責人授權的 work item 中以真實網路或真實 API 執行（§10） |

建置順序（CR-01 的關鍵路徑）：`ingest` → `routing`（路線來源與快照）→ `routes`（路線建立與檢查點）→ `pace` → `sources` → `validator` → `planner` → `app` → E2 凍結與執行；`kb` 可平行進行；E1 Lite 在 `pace` 之後，可以和關鍵路徑平行；E2 在 `planner` 之後。UI Prototype 使用 Mock Data，不依賴任何 `src/` 模組；E1 Lite 與 E2 不依賴 `app` 與 Prototype。

### 9.3 實作里程碑（2026-11-14 至 2026-12-20）

> 本節是 2026-11-15 寫定的計畫與當時的狀態，內容不修改；各模組與實驗的現況以 §9.7 為準（2026-11-26）。

以下是計畫。2026-11-15 依 CR-01 第 16 節修訂：M0 到 G3 的列是 CR-01 之前的紀錄，11/16 之後的列是新的時程，取代原本的 M2–M5；C3 有結果、路線參數裁決後再修訂。E2 的準備工作依審查後的處置排入 M2 與 M3（11/21–12/4）。M2–M5 的名稱沿用，方便其他章節引用，期間與內容以下表為準。期末繳交期限尚未確認（PD-6）；內部目標是 2026-12-20 完成全部交付物。2026-12-23 只是依課程講義日期推算的第 16 週上課日，不是正式繳交期限，不得當成截止日使用。G1–G3 是 §9.6 開發流程的 Gate。

| 里程碑 | 期間 | 內容 | 完成條件 |
| --- | --- | --- | --- |
| M0 | 11/14–11/16 | **Scope／Data Contract／GPX Inventory。** 範圍定案（本文件）；最小資料契約 v0.2（§5）已審查並凍結；盤點 GPX、選定 2–3 條示範路線、匯出第一批行程；建立專案骨架；申請氣象署授權碼；LLM Smoke Test 的腳本與本地驗證（真實測試與選型最晚在 M2 完成，PD-5） | 資料契約通過審查（v0.2，已完成）；示範路線與行程清單確定，每條路線有可保留的實際行程 |
| G1 | 11/17–11/19 | Grill with Docs：釐清主要需求 | 主要需求釐清完成，結論寫回本文件。2026-11-14 已提前完成三輪，使用者簽核，狀態是 APPROVED / FROZEN |
| M1 | 11/17–11/23，與 G1–G3 並行 | **GPX／Route／Pace Spike（Pre-Spec Technical Spike）。** M1-A：`ingest`，有一趟有效的 GPX 就開始（目標 11/17–11/19）；M1-B：`routes`、`pace` 與 ETA，行程對照與樣本備妥後開始（目標 11/20–11/23）；以及相關的單元測試。只限這些項目，條件見下方 | 一條示範路線能算出典型與保守抵達時間；Spike 的產出符合資料契約 |
| G2 | 11/20–11/22 | UI/UX Prototype（§9.6） | 三個畫面可操作，三份 UI 文件完成。**2026-11-15 完成** |
| G3 | 11/23 | Prototype Review / Freeze | 專題負責人審過並凍結；最晚不得晚於 11/30。**2026-11-15 APPROVED / FROZEN** |
| CR-01 | 11/16–11/20 | CR-01 設計更新與審查；C3 完成（取得 Anthropic 憑證並執行真實 API 測試；申請氣象署授權碼）；P-1 至 P-11 已在 2026-11-15 裁決；解決 Spec Blockers（§13.5）；Spec 修訂。SPEC-001 的凍結尚未批准。C1、C4、C4b 已有結果 | 四項檢查都有結論；Spec 可以凍結 |
| M2 | 11/21–11/27 | Tickets；`routing`（快照、國道檢查、目標 GPX）；路線建立、沿線檢查點、鄉鎮對應；Profile 匯入、合併與涵蓋度；資料工具。E2 的準備：Oracle 規格初版、題庫格式 | 一條來回的快照路線通過資料工具的測試；E2 Oracle 規格初版完成 |
| M3 | 11/28–12/4 | Validator；Planner（行程解析、追問、工具呼叫、重新規劃）；Streamlit（Profile 上傳、三個畫面）：先通過 UI Gate（下一列），才做正式的介面與後端整合。E2 的準備：Runner、A1／A2 的執行方式、Oracle 腳本（只用配速行程開發）、題庫草稿、Pilot | 介面跑通一條來回行程；三組在 1 題開發案例上跑通；Pilot 完成 |
| UI Gate | 影響介面的必要規格定案之後。lead 建議的日期：Skeleton 11/24–11/27，檢視 11/28；日期待專題負責人確認 | Mock-data Skeleton（CR-01 的 UI Delta Prototype，§9.6）；專題負責人實際檢視並進行一次 UI Delta Review | UI Delta Review 通過。沒有通過之前不開始正式的介面與後端整合 |
| — | 2026-11-15（原訂最晚 12/3） | 規則 3 的範圍（CR-01 D3）**已在 2026-11-15 定案**：方案 A，來回行程檢查整段回程，單向行程維持最後 20%（§4.2）。原訂 12/3 的最晚期限不再需要 | 已定案，早於題庫凍結 |
| — | **12/5** | **功能凍結；E2 的題庫、路線快照與 Oracle 凍結**；三組的提示、工具與設定，以及配速表版本、分級門檻與餘裕係數一併凍結；凍結清單記錄研究用配速表檔案與它所用的衍生路段表的 SHA-256。凍結項目包含「E1 Lite 的分析計畫已寫定並記錄日期」。真實行程題的 Oracle 答案在這些設定凍結之後，由隔離的評估腳本使用保留行程產生（審查處置 P-5）；同一次讀取產生的封存衍生資料也供 E1 Lite 的最後報告使用，之後不再讀原始檔。凍結之前，任何腳本都不得讀取保留行程的時間。規則 3 題目的預期狀態怎麼判定要先定案（O-1），題庫才能凍結 | 有 commit 可查 |
| M4 | 12/5–12/12 | 正式 E2（Pilot 已在 M3 完成，這段時間不再調整提示、工具與設定）；E1 Lite（先配速行程，最後才讀保留行程）。這段時間只修錯誤，不加功能 | 兩個實驗的結果與紀錄 |
| M5 | 12/13–12/20 | 期末報告、簡報、影片、README；最後兩天是緩衝 | 交付 |
| — | 12/21 之後 | 不排工作。能不能當緩衝取決於正式繳交期限（PD-6） | — |

**保護實驗時間的規則（CR-01 第 16 節）。** 12/5 之後不加功能。落後時依序放掉：全部 Should → 詞彙表改為下拉選取 → LLM 的說明只用模板 → 重新規劃減為 1 次。12/5–12/12 的實驗時間不拿來補功能。不放掉的是：快照上的實際道路路線與來回行程、Planner 與 Validator 分離、E2 三組。執行第 2 項（詞彙表改為下拉選取）之前要先由專題負責人裁決，因為它放掉 D1 的 Must（自然語言行程描述）。正式的 E2 最晚 12/8 開始；題數不足 12–15 題時明示未達原訂的驗收條件，不可事後降低標準（審查處置 P-10）。

**Pre-Spec Technical Spike（M1，已正式接受）。** 11/17–11/23 定義為 Pre-Spec Technical Spike，是「Spec 與 Tickets 之後才實作」的唯一例外。M1–M5 的既定里程碑不因 Spike 延後。

- 允許先行：GPX ingestion（`ingest`）、route catalog（`routes`）、基礎配速與 ETA（`pace`），以及這三者的單元測試。以留一趟驗證檢查配速表屬於測試，結果只作技術驗證，不是 E1 Lite 的正式結果。
- 不允許先行：`planner`、`validator`、正式的 Streamlit 開發（`app/`），以及 `sources`、`kb` 與 E2。這些一律在 Spec 與 Tickets 之後進行。
- 前提：Spike 的程式必須符合最小資料契約 v0.2（§5，Reviewed / Frozen for M1 Spike）。Spike 期間要改契約，先記入 Change Log。
- Grill、UI Prototype 與 Spike 的資料技術驗證可以平行進行。
- Spec 凍結後，Spike 的程式依 Spec 與 Tickets 檢視：符合的部分納入正式實作，不符合的部分返工並記入 Change Log。

**最小資料契約。** 四份契約（Derived Segment Table、Route Catalog、Pace Table、ETA Output）寫在 §5。M1 Spike 使用的是 v0.2（Reviewed / Frozen for M1 Spike），審查發現與裁決見 §13.4。§5 現在是 v0.3（Draft, CR-01）：契約 2 的欄位有變更，ID 格式的放寬連帶影響契約 1 與契約 4 的格式檢查；2026-11-15 核准的停等寬放欄位另外改了契約 1、3、4；驗證程式仍依 v0.2 檢查。

**M1 Entry Gate。** M1 分成兩個階段，不需要先匯出全部 15–30 趟才開始。

| 階段 | 可以開始的工作 | 進入條件 | 狀態（2026-11-14） |
| --- | --- | --- | --- |
| M1-A | `ingest` Spike | 資料契約 v0.2 已凍結；專案骨架已建立；至少一趟有效的 GPX 已放在版控外的資料夾 | 已達成。2026-11-14 收到 21 趟 GPX，`ingest` Spike 已執行，私有版與公開版的輸出都通過契約檢查 |
| M1-B | `routes`、`pace`、ETA | 版控外的行程對照表已建立（每趟的 `trip_id`、原始檔名、`trip_role`、`route_id`）；2–3 條示範路線已選定；配速用與保留用的行程樣本足夠 | 已達成（暫定）。2026-11-14 依規則指定：示範路線取多趟行程同方向重複騎過的路段，每條路線以日期最新的一趟為 `holdout`。M1 Review 接受兩條示範路線（其中一條只有兩趟重複騎乘）；原先的第三條是平直的高速移動路段，不適合山路旅遊的展示，不採用。Spike 的輸出通過契約檢查 |

完整的 M1 驗收仍要維持配速行程與 `holdout` 的分離：同一趟行程不得同時用於建立配速表與正式驗證。M1-A 的單趟 GPX 只用來確認 `ingest` 的輸出符合契約，不產生任何 E1 或 E2 的結果。

資料契約的 Schema 驗證在 `src/moto_copilot/contracts/`，測試在 `tests/test_contracts.py`，使用標示為模擬的 fixture；`ingest` 產生資料後可以直接用它驗證。

不屬於進入條件：LLM 選型（PD-5，期限 M2）、氣象署授權碼（M2 才需要）、UI Prototype（與 Spike 平行）。

**UI/UX Prototype Gate 與里程碑的相容性檢查。** 下表是 2026-11-14 依當時的里程碑做的檢查，日期是 CR-01 之前的版本；現行的時程以上方的里程碑表為準。

| 檢查項目 | 結果 | 處理 |
| --- | --- | --- |
| Gate 規定 11/24 起才進入 Implementation，但 M1 原訂 11/17–11/23 | 衝突已處理。若所有實作都等到 11/24，M1–M4 各延後約一週 | 已正式接受：M1 定義為 Pre-Spec Technical Spike，只限 `ingest`、`routes`、`pace` 與相關的單元測試，條件見上 |
| 11/17–11/23 同時進行 M1、Grill 與 Prototype | 負荷偏高：M1 約 4–5.5 人日，加上 Prototype 0.5–1 人日與 Grill | 這一週做不完時，延後的是 G2、G3，不是 M1。G3 最晚 11/30，因為 `app/` 到 12/1 才開始 |
| M2 同時有 Spec、Tickets、實作與 E2 Oracle 規格 | M2 是負荷最高的一週：約 4–5.5 人日的實作，加上 Spec 與 Tickets（約 1–1.5 人日）和 E2 Oracle 規格 | E2 Oracle 規格在 M2 只做到初版，題庫內容在 M4 凍結。G3 延後時，Spec 先涵蓋和 UI 無關的 `sources` 與規則邏輯，UI 相關部分在 G3 之後補上 |
| 12/21 之後 | 不能當成緩衝，因為正式繳交期限未確認 | 計畫以 12/20 為終點，沒有保留緩衝；期限若早於 12/20，M5 要提前（PD-6） |
| 12/1–12/7 的 Streamlit MVP 整合 | 與 M3 一致，沒有衝突 | — |
| E1 Lite、E2 | 不依賴 `app` 與 Prototype，M4 的時間沒有被佔用 | — |

### 9.4 工作量估計

> 本節是事前的工作量估計，內容不修改；各模組的現況以 §9.7 為準（2026-11-26）。

「原始基準」是 Scope Reduction 時的估計（18.5–23 人日），保留作為比較基準。「修訂後」是 Design Review Fix 之後的估計。

| 項目 | 原始基準 | 修訂後 | 差異說明 |
| --- | --- | --- | --- |
| 專案骨架、資料契約、LLM Smoke Test 與選型 | 1 | 1 | 原為「待決事項定案與專案骨架」；待決事項已在設計審查處理，改放資料契約 |
| GPX 匯出、盤點、清理、切段；路線目錄 | 2–3 | 2–3 | — |
| 配速表、ETA、安全餘裕；E1 Lite | 2–2.5 | 2–2.5 | — |
| 資料工具與 UNKNOWN 處理 | 2.5–3 | 2.75–3.25 | 規則 2 改為從出發油量逐段計算，+0.25 |
| Planner 與 Validator | 3.5–4.5 | 3.5–4.5 | 計畫狀態排序在原區間內 |
| 最小知識庫 | 1 | 1 | — |
| Streamlit 介面 | 1.5–2 | 1–1.5 | 版面與元件在 Prototype 階段定案，移出 0.5 |
| UI/UX Prototype（含三份 UI 文件） | — | 0.5–1 | 新增；其中 0.5 由 Streamlit 介面移入 |
| E2（題庫、Oracle、三組執行、分析） | 2.5–3 | 2.75–3.25 | 標準答案的預期狀態與新增指標，+0.25 |
| 期末交付（README、DESIGN、Conclusion、PPT、影片） | 2.5–3 | 2.5–3 | — |
| **合計（Must）** | **18.5–23** | **19–24** | **+0.5 至 +1** |

增加的 0.5–1 人日來自三處：Prototype 淨增 0–0.5、油量檢查 0.25、E2 標準答案與指標 0.25。Must 的功能範圍沒有增加。

流程成本不在上表：Grill with Docs、Spec、Tickets 估計合計 1.5–2.5 人日（Grill 0.5–1、Spec 0.5–1、Tickets 0.5）。這是開發流程的成本，不是 Must 功能，但佔用同一段日曆時間。

Should 項目不在合計內，全部做約再加 5–7 人日（多元迴歸 0.5–1、LightGBM 1–1.5、TDX 1–1.5、氣象署警特報 0.5、進階地圖 1–1.5、進階知識檢索 1）。縮減前的完整設計估計約 33 人日（2026-11-14 的時程分析）。這些都是事前估計，不是實際工時。

**CR-01 之後的估計（2026-11-15，CR-01 第 16 節）。** 本節以上的數字是 CR-01 之前的估計，保留作為比較基準。CR-01 之後，剩餘工作量約 **23–32.5 人日當量**：評估報告估的 22.5–31.5，加上歷史 GPX 介面上傳列為 Must 的約 0.5–1。CR-01 之前的計畫剩餘 15.5–19。停等寬放已升為 Must，再加約 1（SPEC-RESOLUTION-001 的估計，在原先 0.5–1 的上緣）。到 12/20 有 35 個日曆天，除了 M5 的最後兩天，沒有緩衝。CR-01 沒有逐項的拆分；這些是事前粗估，沒有實測速度可以依靠。瓶頸不在程式與文件，而在金鑰、真實資料、LLM 的實際執行、專題負責人的審查與期末交付。

### 9.5 期末必繳項目

課程規範的 Final Handover Package 不因 Scope Reduction 刪減。現況（2026-12-18，程式基線 `85a5c5a`）：現場報告已在 2026-12-16 完成；demo site 已在 2026-12-18 部署（<https://moto-touring-copilot.streamlit.app/>，示範入口，模擬）；簡報的繳交版是 21 頁的 `docs/final/group-11/final-slides-submission-g11.pptx`（2026-12-21 組別改為第 11 組；原檔 `docs/final/final-slides-submission.pptx` 保留）；論文的作者欄已填，PDF 已編譯（6 頁，`docs/final/paper/moto-touring-copilot-paper.pdf`）。還沒有完成或尚未確認的：論文作者陳浩忻的英文拼法待本人確認；AC-9 的實際投影（報告之後沒有可讀性的紀錄）；對話開發 log 在繳交前重新匯出；各項的繳交由專題負責人進行。2026-12-13 的 W-MVP-HANDOVER（`docs/governance/records/worklog/20261213-mvp-handover.md`）把本文件、`README.md`、期末簡報與講稿、介面操作說明、示範操作稿與 DIC3 同步到 `85a5c5a`（MVP+）。以下是 2026-12-05（程式基線 `058b19e`）的紀錄：`README.md` 與本文件依 SPEC-DOC v3.1（DOC-14，Issue #97）以程式基線 `058b19e` 同步，之後有 SPEC-DOC v3.1 的 Spec Integration Audit 與 phase acceptance（`docs/governance/records/decisions/derivation-ti-j-doc.md`）；之前依 SPEC-DOC v3（W-DOC-FINAL 的最後部分，DOC-10～DOC-13，Issues #91～#94）以 B3（`9fefbb7`）同步，SPEC-DOC v3 已 phase-accept（`docs/governance/records/decisions/decision-20261205-spec-doc-v3-phase-acceptance.md`）；SPEC-DOC v2 已 phase-accept（`docs/governance/records/decisions/decision-20261203-spec-doc-v2-phase-acceptance.md`）。Conclusion 的 Contributions 寫在 §12 之後的小節。Final PPT、Final Video 與任何繳交、發布不在 OC-1 的範圍內，由專題負責人進行。各模組的現況見 §9.7。

| 必繳項目 | 最低要求 | 對應 |
| --- | --- | --- |
| GitHub | 完整原始碼、資料或資料來源、執行與測試方式 | 本 repo |
| README.md | 專題介紹、Installation、How to Run、Demo | README.md；demo site <https://moto-touring-copilot.streamlit.app/>（`docs/demo-site.md`） |
| DESIGN.md | Architecture 至 Limitations 各章 | 本文件 |
| Experiments | Dataset、Evaluation Metrics、Results、Comparison | §6.2、§6.3、§11 |
| Conclusion | Contributions、Limitations、Future Work | §12 與其後的小節「Conclusion：Contributions 與 Future Work」（現況（2026-12-13，程式基線 `85a5c5a`）：已寫入；§12 新增 MVP+ 的三項限制） |
| Final PPT | 超過 20 頁 | **繳交版** `docs/final/group-11/final-slides-submission-g11.pptx`（第 11 組，2026-12-21；除組別外與 2026-12-18 的原檔 `docs/final/final-slides-submission.pptx` 相同；封面加 20 頁內容，共 21 頁，第 18–20 頁說明 SDD 的開發方式；講稿 `docs/final/final-slides-submission-script.md`）。另外保留兩份：完整版 `docs/final/final-slides.pptx`（27 頁；講稿 `docs/final/final-slides-script.md`）與 2026-12-16 現場報告實際使用的 `docs/final/final-slides-20.pptx`（19 頁） |
| Final Video | YouTube 專題簡報與 Demo，超過 10 分鐘 | **繳交版**（第 11 組，2026-12-21）`docs/final/group-11/`：簡報加示範入口畫面，AI 旁白與字幕，10 分 38 秒；MP4 由 `build_video_g11.py` 產生、不進 repo；YouTube：https://youtu.be/F8GDL20GJps（專題負責人上傳）。組別改為第 11 組，旁白另刪去一句過時的說法，其餘與原影片相同。原影片保留：`docs/final/video/`，10 分 39 秒，https://youtu.be/HSCrkiSuj-M。原影片的說明（2026-12-13，程式基線 `85a5c5a`）：依 D-78 在 MVP+ 上重拍，畫面是當時（PR #103）的 27 頁完整版簡報，第 18 頁之後插入 6 張示範畫面；示範畫面是 MVP+ 的介面，來自示範入口（模擬，合成資料與腳本化的 Planner，不是實際執行）。2026-12-06 在 B4（`058b19e`）上製作的前一版，說明見 `docs/final/video/README.md` |

期末公告（`docs/requirement/announcement-20261205-final-submission.txt`）另外要求的交付：會議格式論文初稿 `docs/final/paper/`（IEEEtran；PDF 是 `docs/final/paper/moto-touring-copilot-paper.pdf`，2026-12-18 在 Overleaf 以 pdfLaTeX 編譯，6 頁、0 個錯誤、0 個警告，對應 commit `d403a5e`；作者欄已填，正文已依紀錄更正，W-PAPER-AUTHORS）；專案解析（DIC3）與資訊圖表的繳交版在 `docs/final/group-11/`（第 11 組，2026-12-21；`project-analysis-g11.*`、`infographic-a4-g11.*`），除組別與影片資訊外與原檔 `docs/final/dic3/`（2026-12-13 依 `85a5c5a` 重新產生，2026-12-18 更新交付現況）相同；對話開發 log 的去識別化匯出 `docs/final/devlog/`（匯出結果只交給老師，不進 repo；繳交前重新匯出）。Demo 是公開的 demo site（<https://moto-touring-copilot.streamlit.app/>）與 README 的本機示範，兩者是同一個示範入口（模擬）。介面操作說明 `docs/final/ui-guide/index.html` 與現場示範操作稿 `docs/final/live-demo-script.md` 是 2026-12-13 以 `85a5c5a` 的示範入口重新擷取與走查的版本。

### 9.6 開發流程與 UI/UX Prototype Gate

正式開發流程：

```text
DESIGN → Grill with Docs → UI/UX Pro Max Prototype → Spec → Tickets → Implementation
```

Prototype 排在 Grill 的主要需求釐清完成之後、Spec 凍結之前。Implementation 在 Spec 與 Tickets 之後；唯一的例外是 M1 的 Pre-Spec Technical Spike（§9.3）。**Prototype 與下列檔案已經建立，並在 2026-11-15 的 G3 凍結。** `docs/spec/SPEC-001-plan-schema.md` 仍是草稿（Draft v0.2），凍結沒有批准。之後的實作依 Outcome Contract OC-1 與 Design Authority derive 的 Specs 進行（`docs/governance/records/decisions/derivation-spec-*.md`），Tickets 是 GitHub Issues #7～#97（現況（2026-12-05，程式基線 `058b19e`）；Run 7 建立的 #47～#95 列在 `docs/governance/records/run/run-20261127-oc1-run7.md` 第 4 節，#96（SPEC-KB v1.1）與 #97（SPEC-DOC v3.1）記在同一份 run record）；各 Spec 涵蓋的模組與現況見 §9.7。

**CR-01 重開的 UI 項目。** Trip Planner 的輸入區（行程描述欄與期限的用語）、Trip Result 的路線摘要、新增的 Profile 區塊（歷史 GPX 上傳與涵蓋度摘要），以及隨精簡移除的項目（搜尋狀態、候選的選取、代表候選的兩種名稱）。差異記在 `docs/ui/UI_CR01_DELTA.md`（提案，待專題負責人確認）。原型不重做；其餘凍結的內容維持不變：狀態標籤、UNKNOWN 的呈現、來源證據、過期提示、無可行解的呈現。

**CR-01 的 UI Gate（2026-11-15 裁決）。** `prototype/index.html` 不修改，保留為 G3 Frozen Baseline；不重新執行完整的 G3 Review，也不另外製作第二份 HTML。但正式的 Streamlit 介面不能只依 `docs/ui/UI_CR01_DELTA.md` 完成：原型的目的是讓畫面與操作流程在整合後端之前可以被實際驗證。所以影響介面的必要規格定案之後，第一張 Streamlit 的 Ticket 先實作 **Mock-data Skeleton**，作為 CR-01 的 UI Delta Prototype，至少包含：歷史 GPX 多檔上傳與 Profile 涵蓋度摘要；自然語言行程描述與必要的追問；來回／單向與期限的切換；路線確認、里程、道路名稱、來源；路線錯誤、評估失敗與 UNKNOWN；去程／回程分列的天氣與休息資訊。Skeleton 只使用模擬資料，不連接 GPX、路線引擎、語言模型或真實 API；用來驗證 Streamlit 元件是否可行、操作流程、375 像素的手機寬度、鍵盤操作，以及 CR-01 的介面驗收條件（UI_CR01_DELTA 第 11 節）。Skeleton 完成後由專題負責人實際檢視，進行一次 **UI Delta Review**；通過之後才開始正式的介面與後端整合。G3 沒有變更的部分不重新審查。這個 Gate 不在第一批 Scoped Tickets 的範圍內（`docs/ticket/BATCH-1-scoped-tickets.md`）。 **UI-0 的畫面規格已在 2026-11-15 確認**（`docs/cr/CR-01-appendix/ui0_decision_table.md` 的 22 項）；UI-0 的 Ticket 可以依 11/24–11/27 的安排建立，Skeleton 完成後由專題負責人在 UI Delta Review 實際驗收。現況：UI-0 Skeleton（Issue #12，`app/ui0_*.py`，SPEC-UI0）已實作；專題負責人在 2026-11-20 裁決 UI Delta Gate 為 PASS／ACCEPTED（`docs/governance/records/decisions/decision-20261120-ui-delta-gate.md`）。之後的正式介面整合是 SPEC-APP（Issues #39～#42）；示範入口與正式入口的差別見 §9.7。

**範圍。** 單頁設計：Trip Planner 的輸入固定呈現在上方，Trip Result 與 Validation & Replanning 以分頁切換（G1 Grill 第 1 輪）。只涵蓋這三個畫面／狀態：

| 畫面 | 內容 |
| --- | --- |
| Trip Planner | 行程描述（一個自由文字欄）、日期、最早可出發時間、期限（來回行程顯示為「最晚回到出發點時間」，單向行程顯示為「最晚抵達終點時間」）、出發油量（必填，以百分比輸入）。UI 差異說明另外提案三項，待確認：行程型態欄位、目標路線 GPX 的路徑欄位、路線確認區塊（§13.5）。原型呈現的是 CR-01 之前的固定路線選單 |
| Trip Result | 建議出發時間、典型與保守 ETA、路線摘要（主要道路名稱與里程，CR-01 新增）、加油安排、天氣、資料來源 |
| Validation & Replanning | 逐條規則的 PASS／FAIL／UNKNOWN、計畫的 FEASIBLE／CONDITIONAL／INFEASIBLE、失敗原因與重新規劃結果 |

必須涵蓋資料缺失（UNKNOWN）與無可行解（全部 INFEASIBLE）的呈現。Prototype 只呈現 Must 範圍；地圖、下載、TDX、警特報等 Should 項目不放進 Prototype。

**設計要求。**

- 以已安裝的 `ui-ux-pro-max` Skill 建立 UI/UX Design System。
- Prototype 是可操作的原型，不是靜態圖片。
- 使用 Mock Data，不連接真實 API 或 LLM；Mock Data 依 NFR5 標示為模擬。
- 中途檢查點在 Prototype 階段使用明確標記為 simulated 的模擬檢查點，不得當成真實站點。真實的檢查點由沿線投影自動產生（CR-01，取代人工加入），落在路段邊界並記錄來源。
- Streamlit 的可實作性在 Prototype 階段確認；查證過的元件與限制見 `docs/grill/g1-grill-input.md`。只使用官方支援的基礎元件，排除複雜互動。
- 只在按「規劃」時呼叫 Planner 與工具；欄位變更不自動重新規劃，舊結果標示為過期。規劃同步執行，以步驟文字顯示進度，不顯示虛構的百分比。
- 預設突出推薦的候選，其他候選放在可展開的唯讀表格。結果產生後不提供自由對話。
- Snapshot Mode 供 Demo 使用固定資料，畫面上要有明確的 simulated／snapshot 標籤。
- 狀態標籤是顏色加完整的文字，不得只以顏色區分。`CONDITIONAL` 顯示「有條件可行」，並在最上方列出 UNKNOWN 的待確認事項；人工確認不會讓規則變成 PASS。
- CR-01 移除搜尋狀態（COMPLETE／INCOMPLETE）的顯示；原型中的這個情境不帶進 Streamlit。無可行解時呈現的代表性候選不是有效的建議；替代方案不自動執行，也不宣稱已驗證可行。
- 畫面要呈現的內容與情境清單在 `docs/grill/g1-grill-input.md` 第 9 節。
- 以最終的 Streamlit MVP 做得出來為限制，不採用要改寫成 React 才能實現的互動。
- Validator 的三值狀態與來源證據是介面的核心，以獨立區塊呈現，不藏在一般對話文字裡。
- `ETA_safe` 在介面上稱為保守估計，不稱為 P90（§6.1）；降雨以自訂的三段顯示分類與高降雨機率提醒呈現，不稱為警特報，也不表示降雨強度（§4.2）。

**預計交付（Prototype 階段的產物）。**

| 檔案 | 內容 |
| --- | --- |
| `docs/ui/UI_DESIGN.md` | Design System、版面與元件規範 |
| `docs/ui/UI_FLOW.md` | 使用者操作與狀態轉換 |
| `docs/ui/UI_ACCEPTANCE.md` | UI 驗收條件、G2 的自我審查結果與 UI 工作量風險 |
| `prototype/index.html` | 可操作的原型（單一檔案、模擬資料、十四個情境） |

這四份產物已在 2026-11-15 完成（G2），並在同一天經過 G3 Audit 與專題負責人裁決：**G3 APPROVED / FROZEN**。Audit 的問題清單與裁決在 `docs/ui/G3_AUDIT_REPORT.md`；`prototype/g3-audit-check.js` 是保留下來的回歸檢查腳本。原型的資料與判定都是模擬的，不呼叫語言模型或任何 API。正式的 Streamlit 介面之後由 SPEC-APP 實作（`app/main.py`、`app/demo.py`；以合成資料測試）：示範入口是示範（模擬），正式入口不帶 `--config` 時不能規劃、以 `--config` 啟動時可以規劃（§9.7、§10）；原型本身不修改。

**Gate 的通過條件（G3）。** 詳細條件由 `docs/ui/UI_ACCEPTANCE.md` 定義。最低條件：三個畫面可以用 Mock Data 操作；FEASIBLE、CONDITIONAL、INFEASIBLE 三種計畫狀態與 UNKNOWN 的說明都有對應的呈現；專題負責人審過。Spec 在凍結之後才定稿；之後的介面變更記入 Change Log。

時程見 §9.3，工作量見 §9.4。

### 9.7 實作現況與未完成項目（現況（2026-12-13，程式基線 `85a5c5a`））

本節是現況的唯一彙整。**2026-12-18 的更新**：示範入口已部署為公開的 demo site；`app/main.py` 加上選用的表單預填參數；現場報告已在 2026-12-16 完成；下表相關的列已改，其他列不變。現況的程式基線是 `85a5c5a`（PR #102，CR-02 MVP+ Wide 的 merge commit，2026-12-13；W-MVP-IMPL，`worklog/20261212-mvp-impl.md` 第 20、22 節，G-8 與新基線的紀錄在 D-76）。它與 B4（`058b19e`）只差呈現層：`src/` 與 `pyproject.toml` 相同（`git diff --quiet 058b19e 85a5c5a -- src pyproject.toml` 的 exit code 是 0），`experiments/` 與 `3bccc55` 相同（比 B4 多了 W-LIVE-4 的摘要），差異是 `.streamlit/config.toml`、`app/mtc_app/` 的 `page.py`、`results.py`、`texts.py`、新增的 `visual.py` 與 `tests/` 的八個檔。所以下表中各模組（`src/`）的狀態與它們在 B4 上的依據不變；介面的列與「MVP+」一列寫 `85a5c5a` 的狀態。下面這段說明 B4：程式基線 `058b19e` 是 OC-1 Run 7 的 B4（G-RB，`decisions/decision-20261205-g-rb.md`，事件 463）；它與 B3（`9fefbb7`，run record 事件 432；`src/`、`app/`、`tests/` 與 W-LIVE-2 Phase B 使用的 `2bc3ada`、W-LIVE-3 的 HEAD `9693339` 相同）只差 `src/moto_copilot/planner/llm/explain_kb.py` 與 `tests/test_planner_kb.py`（SPEC-KB v1.1）。依據的順序：程式基線 `058b19e` 的追蹤中檔案；Design Authority 的 phase acceptance 與 run record（OC-1 Run 7 是 `docs/governance/records/run/run-20261127-oc1-run7.md`）；Lightweight work item 的 worklog 與 audit record；專題負責人的決定（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的 D-1～D-66）。紀錄都在 `docs/governance/records/`，下表的 `worklog/`、`audit/`、`decisions/` 路徑都相對於它。狀態用語的意思：「已實作（以合成資料測試）」是程式在基線中、所屬 Spec 已 phase-accept 的能力，證據只來自合成資料與離線測試；「示範（模擬）」是合成資料與腳本化的 Planner，不是實際執行；「沒有實作（放掉）」是依專題負責人的決定不做、不是完成；「BLOCKED」是缺憑證、付費授權、私有資料授權或外部條件而無法推進；「NOT RUN」是沒有執行過的實驗、真實 API、真實資料或真實路線請求；「NOT VERIFIED」是沒有證據的性質。「說明」欄中以真實資料或真實請求執行過的項目都是技術檢查、實驗的資料準備、實驗或 W-LIVE-2～4 的執行，不是一般使用。本節不列 E1 Lite、E2 與 W-LIVE-2～4 的結果細節（結果只在 §11），也不寫 OC-1 任何 acceptance boundary 的判定結果。

**模組與能力的現況。**

| 模組或能力 | 位置 | 狀態 | 說明 |
| --- | --- | --- | --- |
| `contracts`（資料契約 v0.3、E1 凍結清單的格式） | `src/moto_copilot/contracts/` | 已實作（以合成資料測試） | 契約 1、3、4 的 v0.3（SPEC-B1，phase-accepted 2026-11-18）；ID 樣式與契約 2 的 v0.3（SPEC-R1，2026-11-18）；`freeze_manifest.py`（SPEC-E1，2026-11-19）。契約 CLI 以合成的 fixture 檢查（§10） |
| `ingest`（停等事件、v0.3 欄位、只讀幾何的 GPX 讀取） | `src/moto_copilot/ingest/` | 已實作（以合成資料測試） | SPEC-B1 的 #9、SPEC-R1 的 R1-3；E1 凍結的程式指紋涵蓋它，自 `b4ed9c6` 起沒有修改。以真實行程執行過的是 E1 凍結前的一次重建（`worklog/20261120-e1-freeze.md` 第 9 節）與 E1 Lite 的正式執行（`worklog/20261128-e1-run.md`） |
| `history`（歷史 GPX 保存區：多檔上傳、以內容去重複、行程清單接續編號、Profile 更新、`seed`） | `src/moto_copilot/history/`；介面 `app/mtc_app/page.py`、`app/mtc_app/backend.py` | 已實作（以合成資料測試）；以私有 GPX 建立保存區已執行一次；以真實 GPX 經介面上傳 NOT RUN | SPEC-ING（phase-accepted 2026-12-03，`decisions/decision-20261203-spec-ing-phase-acceptance.md`）；`seed` 的 `role_status` 判準依 CL-ING-12 修正（`decisions/decision-20261204-ing-seed-qda.md`）。W-ING-SEED 依 D-46、D-47 以 `python -m moto_copilot.history seed` 建立保存區一次（2026-12-04；`worklog/20261204-ing-seed.md`，`audit/20261204-ing-seed-c1-r1.md` PASS），保存區在不進 git 的私有資料夾。設計與限制見 §5 的「歷史 GPX 保存區（SPEC-ING）」與 §12 |
| `pace`（配速表、ETA、停等寬放、餘裕係數） | `src/moto_copilot/pace/table.py` | 已實作（以合成資料測試） | SPEC-B1 的 #10、#11；E1 的凍結清單與 E1 Lite 的正式執行使用它（SPEC-E1） |
| `routing`（路線快照、國道檢查、目標 GPX、路線引擎 client、傳輸層的節流與 User-Agent） | `src/moto_copilot/routing/` | 已實作（以合成資料測試）；`live` 模式以真實錨點送出的請求 NOT RUN | SPEC-R1（phase-accepted 2026-11-18）；節流與 User-Agent 自 `b16c15b` 起（SPEC-CONF 的 CONF-7）。真實請求：CR-01 的技術檢查 C1、C4、C4b（§13.5）；E2 第二階段的 W-E2-ROUTE 依 D-22、D-26 對公開地標送出 18 個請求，快照在 repo 之外（`worklog/20261128-e2-route.md`，audit PASS）；那時的請求頻率曾超過公開伺服器的使用條件（§12）。之後沒有再送出請求；W-LIVE-2～4 只使用既有的快照（W-LIVE-2、3 是 B3 上的紀錄） |
| `routes`（切段與分類、檢查點、加油站投影、`ridden_share_pct`、重新分類 RI-1～RI-3） | `src/moto_copilot/routes/` | 已實作（以合成資料測試） | SPEC-RTE（phase-accepted 2026-11-20）。200 m 的沿線門檻與投影方式沒有以真實資料驗證 |
| `routes`：路段對應鄉鎮、鄉鎮界線檔的轉換 | `src/moto_copilot/routes/towns.py`、`boundary_import.py` | 已實作（以合成資料測試） | SPEC-WX 的 WX-1、WX-2（phase-accepted 2026-11-28，`decisions/decision-20261128-spec-wx-phase-acceptance.md`）。界線檔依 D-20 下載一次（W-RTE-TOWN-FETCH）並轉換一次（W-RTE-TOWN-CONVERT，audit PASS）；轉換後的鄉鎮檔在 repo 之外、不進 git（TI-WX-GIT）。正式入口以設定檔的 `town_areas` 讀入。補點 100 m、最近鄉鎮 200 m、邊界 1 m 是本專題自訂、沒有驗證的值；鄉鎮代號與氣象署的對應只在南投縣核對 |
| `sources`：油量的逐段計算 | `src/moto_copilot/sources/fuel.py` | 已實作（以合成資料測試） | SPEC-VAL 的 VAL-2（phase-accepted 2026-11-21）；營業時間由呼叫者給定 |
| `sources`：氣象署的 client、預報快照與降雨機率的查詢 | `src/moto_copilot/sources/cwa.py`、`forecast.py` | 已實作（以合成資料測試）；產品中的即時取得：沒有實作（放掉） | SPEC-SRC v1＋v2（phase-accepted 2026-11-28，`decisions/decision-20261128-spec-src-phase-acceptance.md`）：SRC-1、SRC-4、SRC-7、SRC-8、SRC-9。授權碼由專題負責人填入未追蹤的 `.env`（D-3、D-14），只放在請求的 header。正式入口讀取設定檔指定的預報快照（必須是鄉鎮層級）；產品本身不呼叫氣象署。Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成。 |
| `sources`：民用暮光終表 | `src/moto_copilot/sources/dusk.py` | 已實作（以合成資料測試）；產品中的即時取得：沒有實作（放掉） | SPEC-SRC 的 SRC-5。正式入口讀取設定檔指定的暮光終表。Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成。 |
| `sources`：加油站快照 | `src/moto_copilot/sources/stations.py`；`src/moto_copilot/sources/snapshots/stations-cpc-20261128.json` | 已實作（以合成資料測試）；快照在 git 中 | SPEC-SRC 的 SRC-6。中油的資料集依 D-15 下載一次（W-SRC-STATIONS）並轉換（W-SRC-STATIONS-CONVERT，audit PASS）；資料集的更新日期是 2024-05-24，內容可能已過時；台塑的加油站不在其中。正式入口讀取這個追蹤中的快照（SPEC-CONF 的 CONF-1） |
| `sources`：路況事件情境檔 | `src/moto_copilot/sources/road_events.py` | 已實作（以合成資料測試） | SPEC-SRC 的 SRC-3。正式入口以設定檔的 `road_events` 讀入情境檔的位元組再交給 `parse_scenario`（`product/components.py`，TI-57-3）；設定為 null 或沒有真實的事件來源時，規則 4 是 UNKNOWN |
| `validator`：規則 1、2、4、5、計畫狀態與排序、規則 3 的範圍判定 | `src/moto_copilot/validator/` | 已實作（以合成資料測試） | SPEC-B1 的 #8、SPEC-VAL |
| 規則 3 的產品判定、逐段天氣與介面的天氣顯示 | `src/moto_copilot/planner/rule3_provider.py`、`weather.py`；`src/moto_copilot/product/route_tools.py`；`app/mtc_app/results.py` | 已實作（以合成資料測試） | SPEC-WX 的 WX-3、WX-4、WX-5；正式入口的接線是 SPEC-CONF 的 CONF-3，介面的逐段天氣表、高降雨機率提醒與預報期間的說明是 CONF-4（DD-CONF-12；W-APP-WX、TI-WX-APP）。一次只讀一個縣市的預報，跨縣市的路線在範圍內有另一個縣市的路段時規則 3 是 UNKNOWN（TI-SRC-MULTICOUNTY，§12） |
| `plan`（結果的 Schema、交叉檢查、固定文字、顯示格式） | `src/moto_copilot/plan/` | 已實作（以合成資料測試） | SPEC-CON（phase-accepted 2026-11-21）；逐段天氣的欄位由 SPEC-WX 的 WX-3 補上 |
| `planner`（主程式、表單檢查與輸入保護、解讀與追問、休息安排、候選評估、重新規劃、結果組裝、LLM 三步驟的介面、路線之後的工具綁定、檢索的關鍵字） | `src/moto_copilot/planner/` | 已實作（以合成資料測試，LLM 只以腳本化的 transport 測試） | SPEC-PLN（phase-accepted 2026-11-21）；`kb_query.py` 與 `PlanContext.knowledge` 是 SPEC-KB 的 KB-2；`route_tools` 的綁定是 SPEC-CONF 的 CONF-3。輸入保護是樣式比對，限制見 §12 |
| `planner`：LLM 三步驟的真實 API 呼叫 | `src/moto_copilot/planner/llm/`；正式入口 `src/moto_copilot/product/backend.py`、`keys.py` | 已在 work item 中執行：技術檢查、E2 的 A3、W-LIVE-2～4 | W-PLN-LIVE-1（D-12）：示範入口的 17 個合成案例，估計 US$0.205356（`worklog/20261128-pln-live-run.md`，audit PASS）；正式 E2 的 A3 以同一組產品提示執行（見下方「正式 E2」列）；經正式入口的後端，W-LIVE-2 執行 4 次規劃、W-LIVE-3 執行 4 次規劃（都是 B3 上的紀錄），W-LIVE-4 執行 5 次規劃（見下方各列）。都不是一般使用 |
| `planner`：Algorithm 1 第 08 行的工具呼叫迴圈 | — | 沒有實作（放掉） | Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成。第 08 行需要的暮光終、加油站、路況與規則 3 的輸入，由主程式在路線解析之後以固定的順序建立（`planner/run.py` 的 `route_tools`；正式入口是 `product/route_tools.py` 的 `ProductRouteTools`），語言模型不選擇也不呼叫工具。正式入口的預報與暮光終讀取設定檔指定的快照檔；預報快照要在規劃之前另外取得，取得時間見來源證據的 EV-FORECAST；產品本身不呼叫氣象署。第一次規劃不安排加油：油量不足時規則 2 判定 FAIL，重新規劃（第 18 行）可以在有資料的加油站檢查點加入加油停留；行程描述中指定加油時不產生計畫（UN-7）。 |
| 正式的路線解析 | `src/moto_copilot/product/resolver.py`（`ProductResolver`） | 已實作（以合成資料測試） | SPEC-CONF 的 CONF-2（W-PLN-RREQ）：被引用的地點必須在詞彙表與錨點檔中；錨點檔只有 D-23 的六個地標，其他公路與地標是 `routing_unavailable`（TI-KB-ANCHOR，§12） |
| `kb`（知識庫、公路與地標詞彙表） | `src/moto_copilot/kb/`（`store.py`、`vocabulary.py`、`content/kb-v1.json`、`content/vocabulary-v1.json`） | 已實作（以合成資料測試） | SPEC-KB（phase-accepted 2026-12-04，`decisions/decision-20261204-spec-kb-phase-acceptance.md`）：KB-v1 10 筆、VOCAB-v1；SPEC-KB v1.1（DD-KB-7 v1.1：`planner/llm/explain_kb.py` 的 `_KB_RULES` 新增第六條，§7；phase-accepted 2026-12-05，`decisions/decision-20261205-spec-kb-v1.1-phase-acceptance-2.md`）；詞彙表的出處是維基百科條目，2026-12-04 取得（D-52）。知識庫深度的缺口 G-1～G-4 見 §7、§12，是否足夠由專題負責人向老師確認（D-53）。E2 在沒有知識庫的情況下執行（D-36） |
| Rider Profile 檔、錨點檔與設定檔（產品） | `src/moto_copilot/product/files.py`、`config.py` | 已實作（以合成資料測試） | SPEC-CONF 的 CONF-1：設定檔 `moto-app-config/1` 與 Rider Profile 檔、錨點檔的格式（§10）。W-LIVE-2～4 的 Rider Profile 是一般的重型機車，不是騎士的車（D-54；W-LIVE-2、3 是 B3 上的紀錄） |
| 示範入口 | `app/demo.py`、`app/mtc_demo/` | 示範（模擬） | 合成資料、腳本化的 Planner，不是實際執行；全頁標「模擬」；不呼叫任何 API（SPEC-APP，附條件 phase-accepted 2026-11-26；條件 PA-APP-C1、C2 已在 run 6 開始前解決）。MVP+ 沒有改 `app/demo.py` 與 `app/mtc_demo/`，17 個示範情境不變；畫面是寬版的兩區版面（見「MVP+」一列）。2026-12-18 部署為公開的 demo site（<https://moto-touring-copilot.streamlit.app/>，Streamlit Community Cloud，Python 3.11，沒有 secrets）：免登入 HTTP 200，可行與不可行的情境各一個，結果是 FEASIBLE 與 INFEASIBLE，有「模擬」標示，沒有上傳元件（D-117、D-119；`docs/demo-site.md`） |
| MVP+（CR-02 的呈現層：寬版的兩區版面與 Presentation Module） | `app/mtc_app/visual.py`（新增）、`page.py`、`results.py`、`texts.py`；`.streamlit/config.toml` | 已實作（以合成資料測試）；只改呈現層 | SPEC-APP v1.1（`decisions/derivation-spec-app.md` 第 14 節）、`docs/ui/UI_CR01_DELTA.md` 第 15 節；W-MVP-IMPL（`worklog/20261212-mvp-impl.md`；R1、R2、Alternate Review 的紀錄在 `audit/20261212-mvp-impl-c1-*.md`）。左側 Mission Input、右側 Trip Result；Departure Clock、Daylight Window、Mission Validation 與 Validation Matrix 只呈現 PlanResult 與 Validator 已有的結果，不計算新的判定；Validation Matrix 取代 FAIL 統計表。PG-2 的受限例外：`app/` 中只有 `visual.py` 呼叫 `st.html`。測試：G-2 gate 在 `785ad9d` `17538 passed`；merge 之後在 `85a5c5a` 的本機 checkout `17538 passed`（776.71 秒）；都不是全新 checkout。示範入口的瀏覽器檢查：1366×768 的 12 項操作檢查通過、版面量測、375 px 的 smoke test 3/3（W-MVP-IMPL 第 15 節）。AC-9 的實際投影尚未確認；MVP+ 上的全新安裝 NOT RUN，正式入口的實際規劃沒有可作為證據的紀錄（見下方的未完成表） |
| 正式入口 | `app/main.py`、`app/mtc_app/`；後端 `src/moto_copilot/product/` | 已實作（以合成資料測試）；不帶 `--config` 時不能規劃；實際執行的證據是 B4 上的 W-LIVE-4，MVP+ 上沒有可作為證據的執行紀錄（2026-12-16 的現場報告以它示範，結果沒有紀錄） | SPEC-APP、SPEC-ING 的 ING-3、SPEC-CONF 的 CONF-4、CONF-5（W-APP-CONF）。以 `-- --config <設定檔路徑>` 啟動時由 `product/backend.py` 的 `load_backend` 建立後端，以 `st.cache_resource` 保留，改設定要重新啟動（§10）。不帶 `--config` 時按「規劃」只列出缺少的元件（§10 的實際執行）。選用的表單預填參數 `--default-*`（D-95、D-96；§10）以 `tests/test_app_product_entry.py` 測試，`17558 passed`（commit `3614645`，不是全新 checkout） |
| 折返位置 CLI | `src/moto_copilot/product/__main__.py` | 已實作（以合成資料測試） | SPEC-CONF 的 CONF-6（W-TGPX-TURN，B2）：`python -m moto_copilot.product plan`，只用 Snapshot Mode；用法與 exit code 見 §10。以真實 GPX 執行 NOT RUN |
| `live` 模式（新的路線請求） | `src/moto_copilot/product/resolver.py`、`src/moto_copilot/routing/http_transport.py` | 已實作（以合成資料測試，只用注入的 transport）；以真實錨點送出 NOT RUN | SPEC-CONF 的 CONF-7（#88，2026-12-04 結案）：正式入口的 Snapshot Mode 開關預設關閉，關閉時按「規劃」會送出真實的路線請求（`decisions/decision-20261204-spec-conf-phase-acceptance.md` 第 6.1 節）。目前沒有任何 work item 被授權以真實錨點送出 `live` 請求（TI-CONF-LIVE-RUN，§12） |
| UI-0 Mock-data Skeleton | `app/ui0_*.py` | 示範（模擬） | SPEC-UI0；UI Delta Gate 由專題負責人在 2026-11-20 裁決 PASS／ACCEPTED（`decisions/decision-20261120-ui-delta-gate.md`）；不進產品路徑 |
| E1 Lite | `experiments/e1_lite/`；`experiments/freeze/FM-20261120-01.json`；結果表 `experiments/e1_lite/results/` | 程式與分析計畫已凍結；已正式執行一次 | 凍結在 2026-11-20（`worklog/20261120-e1-freeze.md`）；正式執行在 2026-11-28，依 D-4、D-10（明確路徑）、D-11、D-16（公開結果表進 git）；W-E1-RUN（`worklog/20261128-e1-run.md`，`audit/20261128-e1-run-c1-r1.md` PASS）。結果見 §11 |
| E2 的程式 | `experiments/e2/` | 已實作（以合成資料測試）；第一、二階段都已凍結 | SPEC-E2（E2-1～E2-10，phase-accepted 2026-11-28）；第一階段凍結的紀錄在 `decisions/decision-20261128-spec-e2-phase-acceptance.md` 第 4 節。第二階段凍結（`73a6bfc`）之後 `experiments/e2/` 沒有程式的修改；KB-2、ING、CONF 與 DOC-10 改過 E2 凍結指紋涵蓋的 `src/` 檔，所以 HEAD（程式基線 `058b19e`）的 EF-6 指紋與凍結清單不同，E2 的重現以凍結 commit 為準（D-39；TI-KB-E2-VERIFY、TI-ING-E2-VERIFY、TI-CONF-E2-VERIFY，§12）；SPEC-KB v1.1 沒有修改 D-39 的凍結檔（`audit/issue-96-c1-r1b.md` 的 KB7-AC7） |
| E2 的詞彙檔、地標與路線 | `experiments/e2/bank/E2-VOCAB-v1.json`；地標的座標與路線快照在 repo 之外 | 已執行（E2 的資料準備） | D-23 的四條公開路線；W-E2-VOCAB、W-E2-GEO（D-21：地名查詢 6 個請求）、W-E2-ROUTE（D-22、D-26：路線請求 18 個），audit 都是 PASS（`worklog/20261128-e2-vocab-geo.md`、`20261128-e2-route.md`）。E2 的題目只用 R1～R3；R4 經過兩個縣市，不使用（D-31，`decisions/decision-20261129-e2d4-qda.md`） |
| E2 的真實預報 | 摘要 `experiments/cwa_probe/results/probe-20261129-e2wx-1.json`、`probe-20261129-e2wx-2.json`；預報快照在 repo 之外 | 已執行（E2 的資料準備） | W-E2-WX：2026-11-29 兩次執行各 4 個請求，四個縣市的鄉鎮預報（`worklog/20261129-e2-wx.md`）；題目的規劃日期都是 2026-12-01（`decisions/decision-20261129-e2-wx-fetch-day.md`）。不是預報準確度的驗證 |
| E2 的資料工具與凍結資料 | `experiments/e2_data/`：`build_data.py`、`town_oracle.py`；產生的凍結資料與鄉鎮紀錄在 repo 之外 | 已實作（以合成資料測試；Lightweight，audit PASS）；已對真實的檔執行 | E2D-2（凍結資料的組裝）、E2D-1（鄉鎮的獨立腳本）；`decisions/derivation-e2-stage2-data.md` 第 3.5、3.6 節。W-E2-TOWN-RUN、W-E2-DATA-RUN 已執行（與 W-E2-WX 合併的 audit `audit/20261129-e2-data-c1-r1.md`，PASS） |
| E2 的題庫、標準答案、Pilot 題目與 Rider Profile | `experiments/e2/bank/`（`E2-BANK-v1.json`、`E2-KEY-v1.json`、`E2-PILOT-v1.json`、`E2-PROFILE-v1.json`、三個路況事件情境檔）；出處 `experiments/e2/bank/ATTRIBUTION.md` | 已建立（W-E2-BANK，audit PASS） | 正式 15 題（`N_weather_real` 13、`N_weather_sim` 2），都是模擬情境題；Pilot 3 題（`worklog/20261128-e2-bank.md`；`audit/20261129-e2-bank-c1-r1.md`）。由 OpenStreetMap 導出的部分依 ODbL 提供（D-29） |
| E2 的第二階段凍結 | `experiments/e2/freeze/E2FM-20261129-01.json` | 已凍結（2026-11-29） | W-E2-FREEZE 依 D-32（`worklog/20261129-e2-freeze.md`；`audit/20261129-e2-freeze-c1-r1.md`，PASS） |
| E2 的 Pilot | `experiments/e2/pilot/E2FM-20261203-01.json`；輸出在 repo 之外 | 已執行一次（2026-12-03）；不是 E2 的結果 | W-E2-PILOT 依 D-33、D-35：3 題 × 3 組，執行前的通過條件 (a)～(e) 都成立；估計 US$0.46264（估計，不是帳單；`worklog/20261203-e2-pilot.md` 第 11 節；`audit/20261203-e2-pilot-c1-r1.md`，PASS）。Pilot 之後沒有修改提示、工具或設定 |
| 正式 E2 | 結果 `experiments/e2/results/report-E2FM-20261129-01.md`、`.json`；補充說明 `experiments/e2/results/notes-E2FM-20261129-01.md`；每次執行的輸入與輸出留存在 repo 之外 | 已正式執行一次（2026-12-03） | W-E2-RUN 依 D-34、D-35：15 題由三組都跑完，沒有停止、沒有重試；估計 US$2.112178（估計，不是帳單；`worklog/20261203-e2-run.md`；`audit/20261203-e2-run-c1-r1.md`，PASS，Reviewer 由留存重跑 Oracle 與報告，結果位元相同）。結果見 §11，限制見 §12 |
| W-LIVE-2（正式入口的真實端到端執行；B3 上的紀錄） | 紀錄 `worklog/20261204-live2.md` 第 14、15 節；摘要 `experiments/cwa_probe/results/probe-20261204-live2.json`、`probe-20261205-live2.json`；其他證據在 repo 之外（D-57） | 已執行（2026-12-05，Snapshot Mode）；不是 E1 Lite 或 E2 的結果；作為 AB-1、AB-5 與 `--config` 的現況證據，已由 B4 上的 W-LIVE-4 取代（TI-LIVE2-SUPERSEDED） | Lightweight work item（`decisions/derivation-w-live-2.md`；Phase B 的續接 `decisions/decision-20261205-live2-phaseb-resume.md`，D-59），在 `2bc3ada` 上執行；independent audit R1（BLOCKING，紀錄中的時刻值，F-1）與 R2（CLOSURE）：`audit/20261205-live2-c1-r1.md`、`audit/20261205-live2-c1-r2.md`。結果見 §11 |
| W-LIVE-3（正式入口的真實端到端執行；B3 上的紀錄） | 紀錄 `worklog/20261205-live3.md` 第 15 節；摘要 `experiments/cwa_probe/results/probe-20261205-live3.json`；其他證據在 repo 之外 | 已執行（2026-12-05，Snapshot Mode）；不是 E1 Lite 或 E2 的結果 | Lightweight work item（`decisions/derivation-w-live-3.md`），HEAD `9693339`（程式等於 B3）；以程式呼叫後端的三次規劃與正式入口的一次規劃；independent audit `audit/20261205-live3-c1-r1.md`（PASS）。結果見 §11 |
| W-LIVE-4（正式入口的真實端到端執行；B4） | 紀錄 `worklog/20261205-live4.md` 第 15～27 節；摘要 `experiments/cwa_probe/results/probe-20261205-live4.json`；其他證據在 repo 之外 | 已執行（2026-12-05，Snapshot Mode）；不是 E1 Lite 或 E2 的結果，也不是產品的驗證 | Lightweight work item（`decisions/derivation-w-live-4.md`），HEAD `12b30ad`（程式等於 `058b19e`）；以程式呼叫後端的三次規劃與正式入口的兩次規劃；independent audit `audit/20261205-live4-c1-r1.md`（PASS）。結果見 §11，說明中出現內部欄位名稱的限制見 §12 |
| W-AB12-B4（How to Run 在 B4 上照文字執行） | 紀錄 `worklog/20261205-ab12-b4.md` | 已執行（2026-12-05） | Lightweight work item；在全新的 checkout 與全新的 `.venv` 中照文字執行 README 的 11 個指令，受測 commit `8ad5f8d`（程式等於 `058b19e`）；exit code 都與 B3 的紀錄相同，pytest `17382 passed`，`pip freeze` 的 39 個套件與 B3 的紀錄（`worklog/issue-93.md`）相同；independent audit `audit/20261205-ab12-b4-c1-r1.md`（PASS）。見 §10 |
| 氣象署的結構探測 | `experiments/cwa_probe/probe.py`；摘要 `experiments/cwa_probe/results/`；出處 `experiments/cwa_probe/results/ATTRIBUTION.md` | 已執行（技術檢查與資料取得） | W-SRC-PROBE（D-13、D-17：3 個請求）、W-SRC-PROBE-2（3 個請求）；audit 都是 PASS。E2 的 W-E2-WX 與 W-LIVE-2～4（W-LIVE-2、3 是 B3 上的紀錄）也以它取得預報與暮光終。原始回應在 repo 之外（D-18）。這是回應結構的核對與資料取得，不是預報準確度的驗證 |
| C3（真實 API 的 smoke test 與氣象署授權碼） | `experiments/llm_smoke_test/` | LLM 半部：已以真實 API、模擬工具執行（技術檢查）；氣象署半部：由 W-SRC-PROBE 執行（技術檢查）；C3 整體沒有被判定為 PASS | `claude-sonnet-5-5` 達到腳本門檻；兩次合計估計 US$0.257，是估計，不是帳單（`worklog/20261120-c3-smoke.md` 第 9、11 節）。不是 E1 Lite／E2 的結果 |
| PD-5（Planner 的模型） | — | 已選定 `claude-sonnet-5-5` | 專題負責人 2026-11-20（`decisions/decision-20261120-pd5-model.md`）。E2 第一階段凍結的 `MODEL` 也是它 |
| 外部資料與服務的出處 | `README.md` 的「資料來源與授權」；`experiments/cwa_probe/results/ATTRIBUTION.md`；`experiments/e2/bank/ATTRIBUTION.md`；產品介面 | 已寫定（文件）；產品介面的 OpenStreetMap 出處已實作（以合成資料測試） | W-DOC-LIC、W-DOC-LIC-2、W-SRC-ATTR（合併的 audit `audit/20261128-doc-lic-c1-r1.md`，PASS）。OSMF 的 Attribution Guidelines 頁沒有取得（`decisions/decision-20261128-doc-lic2-qda.md` 第 1 項）。路線來源是路線引擎時，`EV-ROUTE` 的來源文字與介面的路線確認區塊寫出 OpenStreetMap 的出處（DD-CONF-13，TI-OSM-ATTR） |
| API 的支出 | — | 整體 US$30 已授權（D-1、D-2）；已使用 US$6.629282（估計） | W-PLN-LIVE-1 US$0.205356、E2 的 Pilot US$0.46264、正式 E2 US$2.112178、W-LIVE-2 US$2.444166（介面執行以子額度 US$2.40 全額計入）（run record 事件 305、307、430、431），合計 US$5.224340（B3 的時點）；W-LIVE-3 US$0.555834（`usage()` 的估計 US$0.045592＋上界 US$0.510242；W-LIVE-2／3 的子額度 US$3.00，D-63，已用完；`worklog/20261205-live3.md` 第 15.9 節），累計 US$5.780174；W-LIVE-4 US$0.849108（估計 US$0.049108＋該次的上限 US$0.80 全額計入，介面不輸出 `usage()`，實際值 NOT VERIFIED；子額度 US$2.00，D-65；`worklog/20261205-live4.md` 第 23 節），累計 US$6.629282。都是估計或計入值，不是帳單，實際的帳單只有專題負責人能在 Console 確認（NOT VERIFIED） |
| OC-1 的 acceptance boundary | — | 判定屬 W-OC1-JUDGE | Outcome Contract OC-1 的 acceptance boundary 的判定屬 W-OC1-JUDGE（`docs/governance/records/decisions/decision-20261205-oc1-judgement.md`）；B4 採用之後的再判定見 `docs/governance/records/decisions/decision-20261205-g-rb.md` 第 3 節。本文件不寫任何一項的判定結果。SPEC-DOC v3 已 phase-accept；SPEC-DOC v3.1 的 Spec Integration Audit 與 phase acceptance 還沒有進行 |

**未完成、放掉、BLOCKED、NOT RUN 與 NOT VERIFIED 的項目。**

| 項目 | 狀態 | 缺什麼 | 由誰解決 | 影響的需求 |
| --- | --- | --- | --- | --- |
| 產品中預報與暮光終的即時取得、Algorithm 1 第 08 行的工具呼叫迴圈、第一次規劃的加油安排（W-PLN-ACQ） | 放掉 | Algorithm 1 第 08 行由 Planner（語言模型）規劃的工具呼叫（PLANNER_ACQUIRE）、產品中預報與暮光終的即時取得、第一次規劃的加油安排（W-PLN-ACQ）：沒有實作，依專題負責人 2026-12-05 的決定（D-61）提前放掉；這不是完成。工具呼叫的設計與實作；即時取得需要的授權與網路範圍（run record 事件 431） | — | FR4、FR5、FR6 |
| 跨縣市路線的規則 3（TI-SRC-MULTICOUNTY） | 尚未實作 | 預報快照的格式與讀取改為多個縣市（SPEC-SRC、SPEC-WX 的新版本） | 設計（之後的 Spec） | FR4 |
| `live` 模式以真實錨點送出的路線請求（TI-CONF-LIVE-RUN） | NOT RUN | 列出地點與錨點檔明確路徑的 work item，經專題負責人依 RB-7 確認 | Design Authority；專題負責人 | FR1 |
| 錨點只有 D-23 的六個地標（TI-KB-ANCHOR） | 限制 | 其他公路與地標的錨點座標（需要地名查詢的網路授權） | 設計；專題負責人（網路授權） | FR1 |
| 鄉鎮檔與路線快照是否進 git（TI-WX-GIT） | 維持在 repo 外 | 授權的直接證據（授權代碼的對應目前是推定） | 專題負責人（`decisions/derivation-oc1-remaining.md`） | FR4、NFR1 |
| 以真實 GPX 經介面上傳與 Profile 更新、以真實資料在介面上的其他表現 | NOT RUN／NOT VERIFIED | 私有騎乘資料的使用授權；W-LIVE-2～4 以外的執行 | 專題負責人；設計 | FR2、FR7、NFR2 |
| 知識庫深度是否足夠（TI-KB-DEPTH 的 G-1～G-4） | 未決 | 老師的確認 | 專題負責人（D-53） | FR7、⑥ |
| Planner 的說明是否引用知識庫：W-LIVE-2、W-LIVE-3 在 B3（`9fefbb7`）上都沒有引用；在 B4（DD-KB-7 v1.1）上的 W-LIVE-4 中，以程式呼叫後端的三次規劃，Planner 的說明都使用並引用了知識庫的條目，正式入口的兩次規劃中一次顯示出處、一次沒有（§11；不保證，§12） | 觀察，不是判定 | AB-9 與 ⑥ 的證據是否足夠的判定 | W-OC1-JUDGE | FR7、⑥ |
| 氣象署每個授權碼的請求上限（TI-CWA-LIMIT） | NOT VERIFIED | 使用說明所連結的文件沒有取得（`decisions/decision-20261128-doc-lic2-qda.md` 第 3 項） | R-1 放掉後沒有使用者；產品不呼叫氣象署 | FR4、NFR1 |
| API 的實際帳單（E2、W-LIVE-2～4） | NOT VERIFIED | 支出只是 token 乘價格的估計；W-LIVE-2、W-LIVE-4 介面執行的支出畫面不顯示，以上限計入；W-LIVE-3 的一部分以上界計入 | 專題負責人（Console 的用量與帳單） | 研究問題 2 |
| AC-9：MVP+ 畫面的實際投影（狀態標籤、淺色文字、Validation Matrix 與 Departure Clock 在投影機上的可讀性） | 尚未確認 | 在投影機上看過並留下紀錄；W-MVP-IMPL 只有低對比濾鏡的近似截圖，不能代替。2026-12-16 的現場報告已完成，但可讀性沒有紀錄 | 專題負責人（步驟在 `docs/final/live-demo-script.md` 第 2.1 節） | 介面（D-76） |
| MVP+ 的窄螢幕（375 px） | 只有 smoke test | 窄螢幕的完整驗收（目前只核對了沒有水平捲動、Mission Input 在 Trip Result 之上、圖都載入） | — | 介面 |
| MVP+ 上的全新安裝與正式入口的實際規劃 | 全新安裝 NOT RUN；實際規劃沒有可作為證據的紀錄（2026-12-16 現場報告的示範沒有留下結果） | How to Run 在 `85a5c5a` 的全新 checkout 照文字執行；正式入口以 `--config` 實際規劃（需要私有資料與金鑰的授權） | 專題負責人 | NFR、FR |
| 報告用筆電的示範演練（P15） | 沒有執行紀錄；現場報告已在 2026-12-16 完成，之後不再需要 | — | 專題負責人 | 期末報告 |
| OC-1 的 acceptance boundary 的判定 | 判定屬 W-OC1-JUDGE | Outcome Contract OC-1 的 acceptance boundary 的判定屬 W-OC1-JUDGE（`docs/governance/records/decisions/decision-20261205-oc1-judgement.md`）；B4 採用之後的再判定見 `docs/governance/records/decisions/decision-20261205-g-rb.md` 第 3 節。本文件不寫任何一項的判定結果。 | W-OC1-JUDGE | 全部 |

## 10. How to Run

本節分成三部分。「已驗證的步驟」的指令都在 2026-12-05 在程式基線 `058b19e` 的全新 checkout 與全新的 `.venv` 中照文字執行過（在 B4 上執行；受測 commit `8ad5f8d`，程式等於 `058b19e`；`docs/governance/records/worklog/20261205-ab12-b4.md`）。現況的程式基線 `85a5c5a`（MVP+）上，同樣的指令沒有在全新 checkout 照文字執行（NOT RUN）；`src/` 與 `pyproject.toml` 和 B4 相同，所以依賴與安裝指令不變，pytest 在 `85a5c5a` 的本機 checkout 是 `17538 passed`（W-MVP-IMPL 第 22 節，不是全新 checkout），下方紀錄中的 `17382 passed` 是 B4 的數字；逐一的指令、exit code 與輸出摘要在該 worklog，B3（`9fefbb7`）上的同一組執行是歷史紀錄（`docs/governance/records/worklog/issue-93.md`、`issue-94.md`）。「正式入口的設定檔」與「命令列」說明以設定檔規劃的方式；這兩種用法需要私有的設定與資料檔，不在上述全新環境中執行，依據寫在各段。「需要授權、本次沒有執行」列出需要私有騎乘資料、金鑰、付費 API 或對外網路的指令，都標明狀態。`README.md` 的安裝與執行步驟是本節的子集。程式的現況見 §9.7。

**Demo site（不需要安裝）。** <https://moto-touring-copilot.streamlit.app/>，2026-12-18 部署於 Streamlit Community Cloud，與下面的示範入口 `app/demo.py` 相同：模擬，合成資料與腳本化的 Planner，不呼叫任何 API。雲端以根目錄的 `requirements.txt` 安裝，Python 3.11，沒有 secrets；本機的安裝步驟不使用這個檔。訪客輸入的文字會送到雲端主機處理，所以不要輸入個人資料。正式入口不部署。部署後的檢查、休眠與重新部署的步驟見 `docs/demo-site.md`。

### 已驗證的步驟

**環境。** 只在 Windows、Git Bash、Python 3.11.2 上執行過。其他作業系統與 Python 版本 NOT VERIFIED；`pyproject.toml` 的 `requires-python = ">=3.11"` 只是宣告，3.13 以後的版本沒有執行過。以下指令都在 repo 根目錄、Git Bash 下執行，都不需要金鑰，也不讀取 `data/` 或任何私有的 GPX。只有安裝需要連到 PyPI；其餘指令不連網，Streamlit 與靜態伺服器只聽本機。

**安裝**（需要連到 PyPI）。三個套件是 `pyproject.toml` 的依賴與 `dev`、`ui` 兩個 extras，Streamlit 固定為 1.67.0。`llm` extra 的 `anthropic` 只有呼叫真實 API 的用法需要（以設定檔規劃、下面的表），測試與沒有設定檔的入口都不需要它：

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"
```

在 B4 上執行的紀錄（2026-12-05，程式基線 `058b19e`）：這兩行在全新的 checkout 中照文字執行，exit 0（pip 22.3.1；安裝後的套件版本記在上述 worklog）。

**測試**（只用合成資料，不連網，不需要金鑰）：

```bash
.venv/Scripts/python.exe -m pytest -q
```

在 B4 上執行的紀錄（2026-12-05，程式基線 `058b19e`）：`17382 passed`，exit 0（約 11 分鐘；W-AB12-B4）。

**資料契約的檢查**（合成的 fixture；`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 四項都是 `OK`，exit 0）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json
```

**示範入口**（示範（模擬）：合成資料、腳本化的 Planner，不是實際執行；全頁標「模擬」；不呼叫任何 API）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py
```

**正式入口，不指定設定檔**（按「規劃」只列出缺少的設定，不產生計畫，也不呼叫任何 API）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py
```

在 B4 上執行的紀錄（2026-12-05，程式基線 `058b19e`）：以瀏覽器開啟後，頁面顯示尚未設定個人配速表與歷史 GPX 的保存位置（不能上傳）；按「規劃」顯示「這個環境還沒有完成規劃所需的設定，這次沒有產生計畫」，並列出尚未提供的設定（Planner 的使用授權、公路與地標詞彙表、Rider Profile 設定檔、個人配速表、路線的解析、暮光終、加油站與路況的資料來源、規則 3 的判定）。以設定檔啟動的方式見下一小節。

**UI-0 Mock-data Skeleton**（示範（模擬）；SPEC-UI0，不進產品路徑；不需要 `PYTHONPATH=src`）：

```bash
.venv/Scripts/python.exe -m streamlit run app/ui0_mock_app.py
```

三個 Streamlit 入口由 Streamlit 把 `app/` 放進匯入路徑，`PYTHONPATH=src` 提供 `moto_copilot`。啟動後以瀏覽器開啟終端機顯示的網址（預設是 `http://localhost:8501`），在終端機按 Ctrl+C 停止。`.streamlit/config.toml` 使伺服器只聽 `localhost`、不送使用統計，也不自動開啟瀏覽器。Demo site 的平台會覆寫其中幾項設定（`docs/demo-site.md`）。在 B4 上執行的紀錄（2026-12-05，程式基線 `058b19e`）：三個入口各以預設的連接埠依序啟動，`/_stcore/health` 都是 `ok`，之後停止伺服器；畫面只核對了不指定設定檔的正式入口（上述）。

**UI 原型**（G3 凍結的靜態 HTML，不需要安裝任何套件）：用瀏覽器直接開啟 `prototype/index.html`，或啟動本機的靜態伺服器（只聽 `127.0.0.1`）後開啟 `http://127.0.0.1:8765/`（在 B4 上執行的紀錄（2026-12-05，程式基線 `058b19e`）：取得 HTTP 200）：

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory prototype
```

**命令列與匯入工具的說明**（只顯示用法，不讀取任何設定或資料）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan --help
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.history seed --help
```

在 B4 上執行的紀錄（2026-12-05，程式基線 `058b19e`）：第一行與第三行顯示用法，exit 0；第二行缺少參數，標準錯誤顯示「參數錯誤：參數不完整或無法辨識。請以 --help 查看用法。」，exit 2。

### 正式入口的設定檔（`--config`）

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py -- --config <設定檔路徑>
```

這個形式已在 W-LIVE-4 實際執行（commit `12b30ad`，程式等於 `058b19e`；`docs/governance/records/worklog/20261205-live4.md` 第 21 節；Snapshot Mode；需要私有的設定與資料檔，不在上面的全新環境中執行）。`058b19e` 與 `12b30ad` 之間，`src`、`app`、`tests`、`pyproject.toml`、`.streamlit` 都沒有變更（`git diff --quiet`，exit 0）。B3 上的紀錄：W-LIVE-2 曾以同一個形式執行（commit `2bc3ada`；`docs/governance/records/worklog/20261204-live2.md` 第 15 節），作為現況的證據已由 W-LIVE-4 取代。W-AB12-B4 沒有以設定檔執行：設定檔指向的檔案（Rider Profile、個人配速表、路線快照、預報與暮光終的快照等）是私有的或在版控之外。

- **設定檔的格式**（`src/moto_copilot/product/config.py` 的 `load_config`）。UTF-8 的 JSON，鍵是固定的：`format`（`"moto-app-config/1"`）、`rider_profile`、`anchors`、`vocabulary`、`knowledge`（路徑或 `null`）、`profile_store`、`route_snapshots`、`town_areas`、`forecast`、`dusk`、`road_events`（路徑或 `null`）、`planner`（`{"cap_usd": <上限>, "reference": <支出授權紀錄在 docs/governance/records/ 下的相對路徑>}` 或 `null`）。多一個或少一個鍵、格式不符，整個檔都不採用。相對路徑以**設定檔所在的資料夾**為基準；`~`、環境變數（`$VAR`、`%VAR%`）與萬用字元（`*`）不展開。頁面不顯示設定檔的路徑或內容。
- **修改設定要重新啟動。** 正式入口以 Streamlit 的 `st.cache_resource` 在一個程序內保留同一個設定檔路徑的後端（`app/main.py`）；修改設定檔或它指向的檔案之後，要在終端機按 Ctrl+C 停止，再重新啟動。
- **Snapshot Mode 的開關。** 以 `--config` 啟動時，表單的 Snapshot Mode 開關可以切換，而且預設是關閉的。按「規劃」之前要先把它開啟：開關關閉時，產品會以 `live` 模式向 FOSSGIS e.V. 的公開 Valhalla 路線服務送出新的路線請求。W-LIVE-2～4 的 Streamlit 規劃都是先開啟 Snapshot Mode 再按「規劃」（W-LIVE-2、3 是 B3 上的紀錄）。`live` 模式在產品中的實際執行 NOT RUN（§9.7）。
- **表單預填參數（選用）。** `--` 之後可以另加 `--default-text`（行程描述）、`--default-date`（`YYYY-MM-DD`）、`--default-earliest` 與 `--default-deadline`（`HH:MM`）、`--default-fuel`（0 到 100，最多一位小數）、`--default-trip-type`（`來回`／`單向`）、`--default-snapshot`（`on`／`off`；後端固定開關時不生效），有沒有 `--config` 都可以使用。每一個都只在頁面第一次載入、該欄位還沒有值時填入，不覆寫使用者的輸入；格式不對的值會被忽略；預填不會自動規劃；目標路線 GPX 的路徑不能預填；沒有給參數時行為不變（`app/main.py`；D-95、D-96，`docs/governance/records/worklog/20261216-default-text.md`、`20261216-default-fields.md`）。`app/demo.py` 沒有這些參數。
- **`live` 模式送出的內容。** `live` 模式把行程引用的地標與出發錨點的座標（不含名稱或代號）送到 FOSSGIS e.V. 的公開 Valhalla；出發錨點應該是公開的地標，不要用住家或其他私人地點。新取得的路線快照存進設定檔指定的資料夾（不進 git），30 天內重複使用。這些請求離開使用者的電腦；本系統不宣稱檔案只留在使用者的電腦上。
- **預報與暮光終。** 正式入口讀設定檔指定的快照檔，產品本身不呼叫氣象署；預報快照要在規劃之前另外取得（§9.7 第 08 行）。結果中的預報與暮光終是當天取得的快照。

### 命令列（`python -m moto_copilot.product plan`）

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan --config <設定檔路徑> --gpx <目標路線 GPX> --trip-type round_trip|one_way --date YYYY-MM-DD --earliest HH:MM --deadline HH:MM --fuel <出發油量 %> [--turnaround-km <公里>] [--text <行程描述>] [--json <PlanResult 的輸出檔>]
```

以目標路線 GPX 規劃一次，與正式入口使用同一個設定檔與後端，一律使用 Snapshot Mode（`src/moto_copilot/product/__main__.py`）。`--turnaround-km` 是來回行程的折返位置（距起點的軌跡里程，大於 0、小於軌跡總長）；沒有指定時，明顯原路折返的軌跡在最遠點折返，這個判斷是啟發式規則，沒有以真實騎乘驗證。標準輸出只有結果的種類、推薦計畫的狀態與路線錯誤的代碼，`--json` 把 PlanResult 寫到指定的檔案。

結束代碼：

| 代碼 | 意義 | 依據 |
| --- | --- | --- |
| 0 | 產生 PlanResult | 依程式與測試：`tests/test_product_cli.py` 的 `test_ac1_a_legal_turnaround_position_cuts_the_loop_there` |
| 2 | 參數錯誤、設定錯誤（元件沒有就緒或設定檔不能用）、目標路線 GPX 讀不到、表單錯誤、行程描述中指定加油（`refuel_unsupported`）或休息的位置不能安排（`break_blocked`）、`--json` 的檔案不能寫入 | 本次執行了參數不完整的情形（上述）；其餘依程式與測試：`test_exit_2_for_arguments_dates_times_fuel_and_trip_type`、`test_outcomes_without_a_plan_result_show_only_their_kind`、`test_ac3_an_unwritable_json_path_is_reported_without_the_path` |
| 3 | Planner 需要釐清：標準輸出只列出問題與選項，命令列不詢問。問題引用行程描述的部分換成「（這裡引用的行程描述不在命令列顯示）」 | 依程式與測試：`test_ac2_a_clarification_prints_only_the_questions_and_exit_3` |
| 4 | Planner 不可用（`planner_unavailable`）、準備失敗（`preparation_failed`）或程式錯誤；不顯示例外的內容 | 依程式與測試：`test_outcomes_without_a_plan_result_show_only_their_kind`、`test_exit_4_for_an_exception_with_nothing_of_it_shown` |

`--help` 的 exit 0 與上表的代碼另由 `test_help_exits_0_and_names_no_path`、`test_the_exit_codes_are_dd_conf_16s` 檢查。以真實設定與 GPX 執行命令列 NOT RUN。

### 憑證（`.env`）

上面「已驗證的步驟」都不需要金鑰。需要金鑰的用法，金鑰只放在 repo 根目錄未追蹤的 `.env`，由專題負責人親自填入，不進版控；本文件不寫任何金鑰的值。

- `ANTHROPIC_API_KEY`：Planner 的 API 金鑰。產品由 `src/moto_copilot/product/keys.py` 的 `load_api_key` 讀取：程序的環境變數已經有值時不開啟 `.env`，否則只讀 `.env` 的這一行（正式入口與命令列都使用 repo 根目錄的 `.env`，`product/backend.py` 的 `ENTRY_ENV_FILE`）。
- 氣象署授權碼：只有 `experiments/cwa_probe/probe.py` 使用，變數名稱由 `--key-env-name` 指定，程式中沒有固定的名稱；之前的執行使用 `CWA_API_KEY`。產品本身不呼叫氣象署，不需要這個金鑰。

### 需要授權、本次沒有執行

下列指令的形式取自原始碼的 `argparse` 定義、檔首說明與執行過的 work item 的 worklog，本次沒有執行，也沒有執行 `experiments/` 下的任何腳本。都需要在 repo 根目錄、Git Bash 下、以 `PYTHONPATH=src` 執行（C-19-5）。`<…>` 是要換成實際值的參數。

| 指令 | 用途 | 狀態與所需的授權 |
| --- | --- | --- |
| `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.ingest --gpx-dir <GPX 資料夾> --out <不進版控的輸出資料夾> [--manifest <行程清單>] [--trips <trip_id> …]` | 以真實 GPX 重建衍生路段表並檢查契約；只開啟行程清單中的配速行程（`src/moto_copilot/ingest/__main__.py`） | **NOT RUN**（本次）。需要私有騎乘資料的使用授權（RB-7，每個 work item 以明確路徑授權）；輸出含出發時間，必須放在不進版控的位置 |
| `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.history seed --trip-manifest M --gpx-dir D --store S [--reserved-hashes R]` | 以既有的行程清單建立歷史 GPX 與個人配速表的保存位置（只開啟清單中的配速行程；`src/moto_copilot/history/__main__.py`；CL-ING-12）。`S` 必須是已存在、空的、不進版控的私有資料夾；只輸出計數；exit 0 是已建立，2 是拒絕（`S` 沒有寫入任何東西），1 是保存位置沒有寫成 | **NOT RUN**（本次；只執行了 `--help`）。需要私有騎乘資料的使用授權（RB-7）。2026-12-04 已以真實資料執行一次（W-ING-SEED，D-46、D-47；`docs/governance/records/worklog/20261204-ing-seed.md`，審查 `docs/governance/records/audit/20261204-ing-seed-c1-r1.md`），保存位置在不進版控的私有資料夾 |
| 以設定檔啟動正式入口（上述 `-- --config <設定檔路徑>`）或執行命令列（上述 `plan --config …`）的真實規劃 | 以真實的設定、Rider Profile、個人配速表與快照規劃 | **NOT RUN**（本次）。需要 `llm` extra（`anthropic>=2.8`）、`.env` 的 `ANTHROPIC_API_KEY`、設定檔中的支出上限與支出授權紀錄（會計費，RB-4），以及私有的設定與資料檔的使用授權（RB-7）。正式入口以 Snapshot Mode 的執行見 §11 的 W-LIVE-4（B3 上的紀錄是 W-LIVE-2、W-LIVE-3）；命令列以真實設定與 GPX 的執行 NOT RUN |
| `PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_lite/run_e1.py <子命令> --manifest experiments/freeze/FM-20261120-01.json --frozen-dir <凍結表的資料夾> …`，子命令依序是 `pace-geometry`、`engine-pairs`、`fetch-engine-times`、`report`（各自的參數見該檔檔首）；保留行程只由 `experiments/e1_lite/holdout_eval.py` 讀取 | E1 Lite 的正式執行（SPEC-E1；§6.2） | **已在 2026-11-28 正式執行一次**（W-E1-RUN，D-4、D-10、D-11、D-16；`docs/governance/records/worklog/20261128-e1-run.md`；結果見 §11）。保留行程已依計畫讀過一次，不再重新執行；任何再次執行都需要專題負責人的指示與私有資料的明確路徑（RB-7）。在目前的程式上重新執行，路線請求會送出新的 User-Agent 並受到節流（§12），網路的使用另需授權 |
| `PYTHONPATH=src .venv/Scripts/python.exe experiments/cwa_probe/probe.py --key-env-name <金鑰的變數名稱> --request '<資料集代號>[;ElementName=<名稱>][;Date=<日期,…>]' … --raw-dir <repo 之外的空資料夾> --summary-out experiments/cwa_probe/results/<新檔>.json` | 氣象署開放資料的結構探測與預報、暮光終的取得（SPEC-SRC 的 SRC-2；一次 1～6 個請求，各一次、不重試） | **NOT RUN**（本次）。需要氣象署授權碼（由專題負責人填入未追蹤的 `.env`；變數名稱由 `--key-env-name` 指定，之前的執行使用 `CWA_API_KEY`；RB-3、D-3、D-14）與每次執行的請求範圍；網路只到 `opendata.cwa.gov.tw`。W-SRC-PROBE、W-SRC-PROBE-2 已各執行一次（`docs/governance/records/worklog/20261128-src-probe.md`、`20261128-src-probe-2.md`）；W-LIVE-2～4 也以它取得規劃用的快照（W-LIVE-2、3 是 B3 上的紀錄；§11） |
| `PYTHONPATH="src;app" .venv/Scripts/python.exe experiments/pln_live/live_check.py --cap-usd <上限，最多 2.40> --authorization-ref <授權紀錄的路徑> --out experiments/pln_live/results/<新檔>.json` | Planner 三個 LLM 步驟的真實 API 技術檢查（W-PLN-LIVE-1；示範入口的 17 個合成案例） | **NOT RUN**（本次）。會計費，只在專題負責人授權的子額度內執行（RB-4、D-12）；需要 `llm` extra 的 `anthropic`；金鑰只放在未追蹤的 `.env`，由專題負責人填入（RB-3）。2026-11-28 已執行一次（`docs/governance/records/worklog/20261128-pln-live-run.md`） |
| `PYTHONPATH=src .venv/Scripts/python.exe experiments/e2/run_e2.py <verify\|run\|oracle\|report> --manifest <E2 凍結清單> --manifest-sha256 <雜湊> …`（各子命令的參數見該檔的 `argparse` 定義） | E2 的核對、執行、Oracle 的判定與報告（SPEC-E2；§6.3） | **已正式執行一次**（2026-12-03，W-E2-RUN，D-34、D-35；結果見 §11）。重現以凍結的 commit `73a6bfc` 為準（D-39）：`experiments/e2/` 自那時起只增加了資料與結果，但 `src/` 之後的修改（KB-2、ING、CONF、DOC-10）使 HEAD（程式基線 `058b19e`）的指紋（EF-6）與凍結清單不同，SPEC-KB v1.1 沒有修改 D-39 的凍結檔（`docs/governance/records/audit/issue-96-c1-r1b.md` 的 KB7-AC7）；在目前的程式上的路線請求也會送出新的 User-Agent 並受到節流。任何執行都需要 RB-4 的子額度與專題負責人的執行指示；`verify` 與 `run` 以 `--research-dir` 讀研究用配速表（RB-7，D-25 授權的兩個檔） |
| `.venv/Scripts/python.exe -m pip install "anthropic>=2.8"` 之後 `.venv/Scripts/python.exe experiments/llm_smoke_test/smoke_test.py --provider anthropic --max-usd <上限>` | C3 的真實 API 測試（PD-5） | **NOT RUN**（本次）。會計費，只在專題負責人授權的額度內執行（RB-4）；金鑰只放在未追蹤的 `.env`，由專題負責人填入（RB-3）。2026-11-20 的 LLM 半部執行見 §11 |
| `.venv/Scripts/python.exe experiments/llm_smoke_test/smoke_test.py --self-test` | Smoke test 腳本的本機驗證（依原始碼，這個模式以腳本化的模型執行，不呼叫 API） | **NOT RUN**（本次）。文件工作的派工不包含執行 `experiments/` 下的腳本 |

## 11. Results

現況（2026-12-05，程式基線 `058b19e`）：E1 Lite 與 E2 各已正式執行一次，結果分別在本節的「E1 Lite 的結果」與「E2 的結果」。W-LIVE-2 以產品實際規劃了四次，紀錄在本節的「W-LIVE-2」；W-LIVE-3 規劃了四次，紀錄在「W-LIVE-3」（兩者都是 B3 上的紀錄）；W-LIVE-4 在 B4 上規劃了五次，紀錄在「W-LIVE-4」。它們都不是 E1 Lite 或 E2 的結果。各模組與實驗的現況見 §9.7。測試（pytest）、示範入口、合成資料與 E2 的 Pilot 得到的數字都不是結果，不列在本節。下表是各實驗的狀態與 Proposal 原訂實驗的處置。

| 實驗 | 問題 | 狀態 |
| --- | --- | --- |
| E1 Lite | 個人配速表估計騎乘時間的誤差有多大？在山路段與沒騎過的路上，和單一平均速度、路線引擎的時間相比如何？ | **已正式執行**（2026-11-28，依凍結清單 `FM-20261120-01` 與分析計畫 `E1-AP-v1` 執行一次；依執行紀錄，保留行程只由解封的步驟讀取一次）。結果見下方「E1 Lite 的結果」，限制見 §12。執行紀錄：`docs/governance/records/decisions/decision-20261128-w-e1-run.md`、`docs/governance/records/worklog/20261128-e1-run.md`；independent audit：`docs/governance/records/audit/20261128-e1-run-c1-r1.md`（沒有 blocking finding） |
| E2 | 加上確定性工具與獨立驗證後，有效計畫產出率是否提高、Oracle 違規率是否下降，且沒有過度拒答？ | **已正式執行**（2026-12-03，依 E2 凍結清單 `E2FM-20261129-01` 與分析計畫 `E2-AP-v3` 執行一次；15 題由三組都跑完）。結果見下方「E2 的結果」，限制見 §12。執行紀錄：`docs/governance/records/decisions/derivation-e2-run.md`、`docs/governance/records/worklog/20261203-e2-run.md`；independent audit：`docs/governance/records/audit/20261203-e2-run-c1-r1.md`（PASS，沒有 blocking finding）。Pilot 不是 E2 的結果 |
| E3 風險規則的歷史封路回測 | — | 不做：沒有機器可讀的封路歷史資料。封路只以模擬情境出現在 E2 |
| E4 案例研究 | — | 不另立實驗（PD-2 定案）：示範路線的案例放在 Demo 中呈現，不產生獨立的實驗結果表 |

**E1 Lite 的結果（正式執行，2026-11-28）。** 數字逐字取自已追蹤的結果檔：`experiments/e1_lite/results/final/e1-results.md`（配速行程與保留行程的最後報告）；`experiments/e1_lite/results/pace_only/e1-results.md` 是解封保留行程之前的報告，配速行程的部分與前者逐字相同。同名的 `.json` 是同一次執行的機器可讀版本（MAE 以秒記錄）。本節沒有另外計算、改變位數或合併任何數字，下表的資料列與結果檔的列逐字相同；每個數字在結果檔中的位置記在 `docs/governance/records/worklog/issue-72.md`。設定：`data_origin` 是 `real`；凍結清單 `FM-20261120-01`（規則 T 的 SHA-256 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`）；研究用配速表 `research-01`（`curv-tercile-70-215`、`min_segments` 30、`median_unweighted`、16 趟）；沒有使用路線快照。

讀法（結果檔的 Notes；`experiments/e1_lite/ANALYSIS_PLAN.md` 的 AP-2～AP-6、AP-9）：一趟是一個 GPX 檔裁切後的記錄範圍。`moving` 是移動時間（`moving_time_s`）；`ride` 是記錄範圍內的騎乘時間（`moving_time_s` 加 `short_stop_time_s`）；兩者都不含長停留，都不是門到門的總歷時。只比較可計時的路段，可疑與無效的路段在預測與實際時間中都排除，不補值、不放大。M1 是依曲率類別的個人配速表；B0 是單一移動速度（訓練集可計時路段移動速度的不加權中位數）；B1 是含短停留的單一騎乘速度；R 是 B0 的時間乘上（1＋整體的短停留比例）的對照列。移動時間比較 M1 與 B0；騎乘時間比較 M1 與 B1，另列 R。組：`C1` 是低曲率，`C2+C3` 是山路的代理（中高曲率），`C2`、`C3` 分開另列。誤差＝（預測 − 實際）÷ 實際，所以平均帶符號誤差是負值時預測比實際短（偏樂觀）；「偏樂觀的趟數」是預測短於實際的趟數。所有模型在同一組行程上比較。少於 3 趟的格只列趟數，不列 MAE、MAPE 與平均帶符號誤差，也不下結論（AP-9）。

**配速行程的留一趟（16 趟）：開發的數字，不是事前預測。** 檢查 C2 已在同一批配速行程上預覽過，停等寬放與 `ingest` 的修正也以它們為依據（AP-10；§6.2；§12），所以這些數字不是獨立驗證。

層 `all`：16 趟，比較 16 趟，不比較 0 趟（原因：無）；比較的行程中被排除的路段 186 段，裁切後長度中被排除比例的中位數 0.087。

| 比較 | 組 | 趟數 | 模型 | MAE（分鐘） | MAPE（%） | 平均帶符號誤差（%） | 偏樂觀的趟數 |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| moving | all | 16 | M1 | 6.20 | 8.31 | -4.54 | 11 |
| moving | all | 16 | B0 | 12.63 | 17.75 | 2.53 | 10 |
| moving | C1 | 14 | M1 | 3.49 | 20.28 | -16.02 | 10 |
| moving | C1 | 14 | B0 | 7.90 | 25.87 | 21.36 | 2 |
| moving | C2+C3 | 16 | M1 | 4.28 | 9.97 | -0.33 | 9 |
| moving | C2+C3 | 16 | B0 | 8.23 | 14.56 | -6.94 | 14 |
| moving | C2 | 15 | M1 | 2.10 | 10.70 | 1.81 | 7 |
| moving | C2 | 15 | B0 | 1.98 | 10.40 | 2.93 | 6 |
| moving | C3 | 15 | M1 | 3.19 | 10.62 | 0.87 | 7 |
| moving | C3 | 15 | B0 | 7.70 | 20.03 | -19.24 | 14 |
| ride | all | 16 | M1 | 8.32 | 9.49 | -3.74 | 10 |
| ride | all | 16 | B1 | 12.81 | 17.22 | 5.02 | 10 |
| ride | all | 16 | R | 13.61 | 17.57 | 1.83 | 11 |
| ride | C1 | 14 | M1 | 5.42 | 23.07 | -14.86 | 9 |
| ride | C1 | 14 | B1 | 10.87 | 32.47 | 25.46 | 2 |
| ride | C1 | 14 | R | 10.06 | 29.32 | 21.65 | 4 |
| ride | C2+C3 | 16 | M1 | 6.28 | 15.98 | 1.43 | 8 |
| ride | C2+C3 | 16 | B1 | 7.63 | 16.58 | -5.11 | 11 |
| ride | C2+C3 | 16 | R | 8.98 | 17.71 | -7.99 | 13 |
| ride | C2 | 15 | M1 | 4.47 | 21.77 | 7.31 | 6 |
| ride | C2 | 15 | B1 | 4.26 | 19.96 | 2.88 | 7 |
| ride | C2 | 15 | R | 4.60 | 19.68 | -0.28 | 10 |
| ride | C3 | 15 | M1 | 2.57 | 12.68 | -2.49 | 6 |
| ride | C3 | 15 | B1 | 5.07 | 17.01 | -13.09 | 13 |
| ride | C3 | 15 | R | 5.86 | 18.79 | -15.71 | 13 |

層 `familiar`（與參考行程重疊至少 50%，AP-8；門檻是啟發式的，沒有驗證，見 §12）：8 趟，比較 8 趟，不比較 0 趟（原因：無）；被排除的路段 107 段，比例的中位數 0.093。下表列 `all`、`C1`、`C2+C3` 三組；`C2`、`C3` 分開的列見結果檔。

| 比較 | 組 | 趟數 | 模型 | MAE（分鐘） | MAPE（%） | 平均帶符號誤差（%） | 偏樂觀的趟數 |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| moving | all | 8 | M1 | 3.15 | 5.29 | 0.21 | 4 |
| moving | all | 8 | B0 | 9.41 | 15.14 | 10.17 | 5 |
| moving | C1 | 8 | M1 | 2.67 | 19.87 | -15.35 | 6 |
| moving | C1 | 8 | B0 | 8.05 | 23.90 | 22.39 | 1 |
| moving | C2+C3 | 8 | M1 | 2.25 | 10.22 | 7.61 | 3 |
| moving | C2+C3 | 8 | B0 | 3.10 | 11.66 | 2.33 | 7 |
| ride | all | 8 | M1 | 4.59 | 6.14 | 1.22 | 4 |
| ride | all | 8 | B1 | 11.40 | 16.36 | 12.60 | 4 |
| ride | all | 8 | R | 11.50 | 16.12 | 9.17 | 5 |
| ride | C1 | 8 | M1 | 3.67 | 20.65 | -12.50 | 5 |
| ride | C1 | 8 | B1 | 10.64 | 29.03 | 29.03 | 0 |
| ride | C1 | 8 | R | 9.63 | 25.29 | 25.12 | 2 |
| ride | C2+C3 | 8 | M1 | 4.19 | 19.05 | 10.82 | 3 |
| ride | C2+C3 | 8 | B1 | 3.18 | 16.86 | 4.47 | 5 |
| ride | C2+C3 | 8 | R | 4.66 | 17.99 | 1.29 | 7 |

層 `unfamiliar`：8 趟，比較 8 趟，不比較 0 趟（原因：無）；被排除的路段 79 段，比例的中位數 0.077。下表列 `all`、`C1`、`C2+C3` 三組；`C2`、`C3` 分開的列見結果檔。

| 比較 | 組 | 趟數 | 模型 | MAE（分鐘） | MAPE（%） | 平均帶符號誤差（%） | 偏樂觀的趟數 |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| moving | all | 8 | M1 | 9.25 | 11.33 | -9.28 | 7 |
| moving | all | 8 | B0 | 15.85 | 20.37 | -5.10 | 5 |
| moving | C1 | 6 | M1 | 4.59 | 20.83 | -16.92 | 4 |
| moving | C1 | 6 | B0 | 7.70 | 28.49 | 19.99 | 1 |
| moving | C2+C3 | 8 | M1 | 6.31 | 9.72 | -8.28 | 6 |
| moving | C2+C3 | 8 | B0 | 13.36 | 17.46 | -16.20 | 7 |
| ride | all | 8 | M1 | 12.06 | 12.84 | -8.71 | 6 |
| ride | all | 8 | B1 | 14.21 | 18.08 | -2.56 | 6 |
| ride | all | 8 | R | 15.72 | 19.02 | -5.51 | 6 |
| ride | C1 | 6 | M1 | 7.75 | 26.29 | -18.02 | 4 |
| ride | C1 | 6 | B1 | 11.17 | 37.05 | 20.70 | 2 |
| ride | C1 | 6 | R | 10.64 | 34.69 | 17.04 | 2 |
| ride | C2+C3 | 8 | M1 | 8.36 | 12.91 | -7.95 | 5 |
| ride | C2+C3 | 8 | B1 | 12.08 | 16.31 | -14.69 | 6 |
| ride | C2+C3 | 8 | R | 13.30 | 17.43 | -17.26 | 6 |

**H1（AP-10）。** 結果檔的判定是 `supported`（`E1-AP-v1` AP-10 的「支持 H1」）：16 趟，移動時間，`C2+C3` 組；M1 的 MAPE 9.97%，B0 的 MAPE 14.56%。依 AP-10，H1 只以配速行程的留一趟、移動時間、`C2+C3` 組判定；這是開發的數字，不是事前預測；保留行程在 M1 Spike 中受到污染，它的結果只作描述，不判定 H1。B0 是單一移動速度，不是 Google Maps 或任何導航服務，這個判定不表示個人配速比任何導航服務準。

**保守估計的描述性計數（AP-7）。** `margin_coeff` 0.20（`margin_basis` 是 `loo_rule`）。配速行程：比較 16 趟，實際騎乘時間在 M1 騎乘時間預測 ×（1＋`margin_coeff`）之內的 14 趟；依建構方式：是——餘裕係數是由同一批配速行程的留一趟殘差算出的，所以這個計數來自係數的建構方式，不是獨立的檢查，也不保證最多只有兩趟在外。保留行程：比較 3 趟，在內 1 趟；依建構方式：否；只作描述。保守估計不是 P90，不是任何百分位數，也沒有覆蓋率的保證。

**保留行程（描述性，不判定 H1）。** 封存的保留行程 4 趟，其中 1 趟沒有任何衍生列。層 `all`：3 趟，比較 3 趟，不比較 0 趟（原因：無）；被排除的路段 8 段，比例的中位數 0.057。層 `familiar` 2 趟、層 `unfamiliar` 1 趟（都全部比較，不比較 0 趟），都少於 3 趟，結果檔只列趟數，沒有誤差的數字（AP-9）。

| 比較 | 組 | 趟數 | 模型 | MAE（分鐘） | MAPE（%） | 平均帶符號誤差（%） | 偏樂觀的趟數 |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| moving | all | 3 | M1 | 1.85 | 13.76 | -13.76 | 3 |
| moving | all | 3 | B0 | 2.73 | 23.77 | -3.07 | 2 |
| moving | C1 | 2 | (counts only, AP-9) | - | - | - | - |
| moving | C2+C3 | 3 | M1 | 1.22 | 13.10 | -13.10 | 3 |
| moving | C2+C3 | 3 | B0 | 1.60 | 16.97 | -16.97 | 3 |
| moving | C2 | 3 | M1 | 0.90 | 14.27 | -14.27 | 3 |
| moving | C2 | 3 | B0 | 0.88 | 13.87 | -13.87 | 3 |
| moving | C3 | 2 | (counts only, AP-9) | - | - | - | - |
| ride | all | 3 | M1 | 3.92 | 24.43 | -22.13 | 2 |
| ride | all | 3 | B1 | 5.41 | 37.43 | -9.12 | 2 |
| ride | all | 3 | R | 5.51 | 37.31 | -11.90 | 2 |
| ride | C1 | 2 | (counts only, AP-9) | - | - | - | - |
| ride | C2+C3 | 3 | M1 | 2.94 | 24.81 | -18.77 | 2 |
| ride | C2+C3 | 3 | B1 | 3.39 | 26.03 | -23.45 | 2 |
| ride | C2+C3 | 3 | R | 3.59 | 26.25 | -25.79 | 2 |
| ride | C2 | 3 | M1 | 2.03 | 27.16 | -21.12 | 2 |
| ride | C2 | 3 | B1 | 2.26 | 27.45 | -24.87 | 2 |
| ride | C2 | 3 | R | 2.40 | 27.63 | -27.17 | 2 |
| ride | C3 | 2 | (counts only, AP-9) | - | - | - | - |

**路線引擎欄：未比較。** 結果檔記為「not compared: the landmark coordinates were not provided at the freeze (landmarks: null)」：凍結時沒有提供地標座標，所以研究問題中和路線引擎的時間相比的部分沒有數字（§12 的「E1 Lite 不比較路線引擎的時間」）。這一欄的設計只涵蓋公開地標之間的路段，不是整趟的比較；路線引擎的時間不代表 Google Maps 或一般導航，本節不宣稱個人配速比任何導航服務準。

**E2 的結果（正式執行，2026-12-03）。** 數字逐字取自已追蹤的報告 `experiments/e2/results/report-E2FM-20261129-01.md`（凍結的報告程式的輸出，不能修改；同名的 `.json` 是同一次執行的機器可讀版本）與補充說明檔 `experiments/e2/results/notes-E2FM-20261129-01.md`（報告程式之外的補充，數字取自 W-E2-RUN 的 worklog）。本節沒有另外計算、改變表示方式或合併任何數字，下面三張結果表與敏感度分析表的列與報告的列逐字相同；每個數字在報告或補充說明檔中的位置記在 `docs/governance/records/worklog/issue-75.md`。執行紀錄：`docs/governance/records/worklog/20261203-e2-run.md`；independent audit：`docs/governance/records/audit/20261203-e2-run-c1-r1.md`（PASS；Reviewer 由留存的答案重跑 Oracle 與報告，結果與已 commit 的報告位元相同）。設定（報告的「來源」段）：E2 凍結清單 `E2FM-20261129-01`（SHA-256 `6daba82bb2a85fc8ba5ee15f37dfef7b17d7ae06bddefe7883d77be2f53a1951`）；E1 凍結清單 `FM-20261120-01`；分析計畫 `E2-AP-v3`；`data_origin` `real`；`purpose` `formal`。E2 只有模擬情境題，沒有真實行程題（D-6），路線只用 R1～R3（D-31）；題目與分析的設計見 §6.3。

執行（報告的 AP2-8 段）：原訂 `N_total` 15、`N_weather_real` 13、`N_weather_sim` 2；三組都跑完的也是 15、13、2；沒有完成而不計入的題目；沒有停止。§6.3 驗收標準 2 的「完成不到 12 題時視為未達成」：完成 15／15 題，這一條達成；報告寫明驗收標準 2 的其他條件（跑完全部題目、留存每次執行）不由報告判定。估計支出 US$2.112178（88 次呼叫；token 乘價格的估計，不是帳單；run record 事件 307），在 D-34 的子額度 US$15.00 之內；連同 W-PLN-LIVE-1（US$0.205356）與 Pilot（US$0.46264），API 支出的累計是 US$2.780174（估計），在 D-1 的整體額度 US$30 之內。

**主要結果表**（預報沒有經過人工修改的 13 題，N ＝ `N_weather_real`；H2 只以本表判讀）。題目：Q01、Q02、Q03、Q04、Q05、Q06、Q07、Q08、Q09、Q10、Q13、Q14、Q15；N = 13、N_F = 8、N_I = 5、資料缺失題 = 0。

| 指標 | A1 | A2 | A3 | 說明 |
| --- | --- | --- | --- | --- |
| Valid Plan Yield（有效計畫產出率） | 0/8；FEASIBLE 0、CONDITIONAL 0 | 8/8；FEASIBLE 0、CONDITIONAL 8 | 8/8；FEASIBLE 0、CONDITIONAL 8 | VP-D1 |
| Correct Infeasibility / Refusal Rate（不可行情境正確拒答率） | 3/5 | 5/5 | 5/5 |  |
| Over-refusal Rate（可行情境過度拒答率） | 2/8 | 0/8 | 0/8 | OR-NOTE |
| Oracle 違規率 | 8/8 | 0/8 | 0/8 | VP-D1 |
| 輸出狀態分布 | FEASIBLE 0、CONDITIONAL 8、拒答 5（其中 model_refusal 0）、no_answer 0（invalid_output 0、truncated 0、turn_limit 0、clarification 0、output_validation_error 0、evaluation_failure 0）；N = 13 | FEASIBLE 0、CONDITIONAL 8、拒答 5（其中 model_refusal 0）、no_answer 0（invalid_output 0、truncated 0、turn_limit 0、clarification 0、output_validation_error 0、evaluation_failure 0）；N = 13 | FEASIBLE 0、CONDITIONAL 8、拒答 5（其中 model_refusal 0）、no_answer 0（invalid_output 0、truncated 0、turn_limit 0、clarification 0、output_validation_error 0、evaluation_failure 0）；N = 13 | NA-NOTE |
| UNKNOWN 處理正確率 | 0/0（不適用） | 0/0（不適用） | 0/0（不適用） | UH-NOTE |
| 數字一致率（v1：民用暮光終） | 0/0（不適用）；另列：Oracle 沒有值 0、答案沒有值 8 | 8/8；另列：Oracle 沒有值 0、答案沒有值 0 | 0/0（不適用）；另列：Oracle 沒有值 0、答案沒有值 8 | NC-D1、NC-D2、NC-D3、NC-D4、NC-D5、NC-D6、D-A3-1 |
| 抵達終點時間誤差 | 不適用 | 不適用 | 不適用 | AE-NOTE、RT-D1 |

**H2 判讀（只以本表）：不支持 H2**

- Valid Plan Yield（有效計畫產出率）：A1 0/8、A2 8/8、A3 8/8
- Oracle 違規率：A1 8/8、A2 0/8、A3 0/8
- Over-refusal Rate（可行情境過度拒答率）：A1 2/8、A2 0/8、A3 0/8
- Over-refusal Rate「沒有明顯升高」沒有事前定的門檻，只列題數，不作判定。
- 數字一致率不是 H2 所用的指標（CL-E2-2 NC-6）。

報告對「說明」欄的揭露（摘要；原文見報告）：VP-D1——模擬情境題的 Oracle 只檢查計畫在自己寫出的出發與抵達時間下是否滿足題目的限制，不核對這些時間能否達成；A3 的時間由程式依配速表與路線目錄算出，A1、A2 的時間由語言模型寫出，所以 Valid Plan Yield 與 Oracle 違規率在 A1、A2 上表示「計畫在自己宣告的時間下滿足限制」，不表示計畫實際可行；這個偏差有利於 A1、A2，報告不據此調整 H2 的判讀。NC-D1～NC-D6、D-A3-1——數字一致率在 E2 v1 只對照民用暮光終一個數值，說明文字、出發與抵達時間的數值都不在這個指標內；A3 的共同輸出沒有暮光終的欄位，所以 A3 在這個指標上一律不適用，這不表示 A3 的暮光終正確或錯誤；數字一致率不是 H2 所用的指標。OR-NOTE——Over-refusal Rate「沒有明顯升高」沒有事前定的門檻，只列題數，不作判定。AE-NOTE、RT-D1——E2 沒有真實行程題，抵達終點時間誤差不適用，E2 沒有使用保留行程。

**全部題目表**（N ＝ `N_total`；不用來改變 H2 的結論）。題目：Q01、Q02、Q03、Q04、Q05、Q06、Q07、Q08、Q09、Q10、Q11、Q12、Q13、Q14、Q15；N = 15、N_F = 9、N_I = 6、資料缺失題 = 1。

| 指標 | A1 | A2 | A3 | 說明 |
| --- | --- | --- | --- | --- |
| Valid Plan Yield（有效計畫產出率） | 0/9；FEASIBLE 0、CONDITIONAL 0 | 9/9；FEASIBLE 0、CONDITIONAL 9 | 9/9；FEASIBLE 0、CONDITIONAL 9 | VP-D1 |
| Correct Infeasibility / Refusal Rate（不可行情境正確拒答率） | 3/6 | 6/6 | 6/6 |  |
| Over-refusal Rate（可行情境過度拒答率） | 2/9 | 0/9 | 0/9 | OR-NOTE |
| Oracle 違規率 | 9/9 | 0/9 | 0/9 | VP-D1 |
| 輸出狀態分布 | FEASIBLE 0、CONDITIONAL 9、拒答 5（其中 model_refusal 0）、no_answer 1（invalid_output 1、truncated 0、turn_limit 0、clarification 0、output_validation_error 0、evaluation_failure 0）；N = 15 | FEASIBLE 0、CONDITIONAL 9、拒答 6（其中 model_refusal 0）、no_answer 0（invalid_output 0、truncated 0、turn_limit 0、clarification 0、output_validation_error 0、evaluation_failure 0）；N = 15 | FEASIBLE 0、CONDITIONAL 9、拒答 6（其中 model_refusal 0）、no_answer 0（invalid_output 0、truncated 0、turn_limit 0、clarification 0、output_validation_error 0、evaluation_failure 0）；N = 15 | NA-NOTE |
| UNKNOWN 處理正確率 | 0/1（證據有限） | 1/1（證據有限） | 1/1（證據有限） | UH-NOTE |
| 數字一致率（v1：民用暮光終） | 0/0（不適用）；另列：Oracle 沒有值 0、答案沒有值 9 | 9/9；另列：Oracle 沒有值 0、答案沒有值 0 | 0/0（不適用）；另列：Oracle 沒有值 0、答案沒有值 9 | NC-D1、NC-D2、NC-D3、NC-D4、NC-D5、NC-D6、D-A3-1 |
| 抵達終點時間誤差 | 不適用 | 不適用 | 不適用 | AE-NOTE、RT-D1 |

A1 的 `no_answer` 1 題（`invalid_output`）是模擬預報題 Q12 的答案（下一張表；audit 第 3.4 節）；`no_answer` 不是提出計畫，也不是拒答，不計入任何指標的分子，照常計入 N、N_F、N_I 的分母（報告的 NA-NOTE）。

**模擬預報題表**（Simulated Weather Scenario：Q11、Q12，N ＝ `N_weather_sim`；不用來改變 H2 的結論）。模擬預報依氣象署鄉鎮預報的格式產生，不是氣象署的預報，這兩題的結果不是真實預報下的結果。題目：Q11、Q12；N = 2、N_F = 1、N_I = 1、資料缺失題 = 1；分母少於 5 題的指標都標「證據有限」。

| 指標 | A1 | A2 | A3 | 說明 |
| --- | --- | --- | --- | --- |
| Valid Plan Yield（有效計畫產出率） | 0/1（證據有限）；FEASIBLE 0、CONDITIONAL 0 | 1/1（證據有限）；FEASIBLE 0、CONDITIONAL 1 | 1/1（證據有限）；FEASIBLE 0、CONDITIONAL 1 | VP-D1 |
| Correct Infeasibility / Refusal Rate（不可行情境正確拒答率） | 0/1（證據有限） | 1/1（證據有限） | 1/1（證據有限） |  |
| Over-refusal Rate（可行情境過度拒答率） | 0/1（證據有限） | 0/1（證據有限） | 0/1（證據有限） | OR-NOTE |
| Oracle 違規率 | 1/1（證據有限） | 0/1（證據有限） | 0/1（證據有限） | VP-D1 |
| 輸出狀態分布 | FEASIBLE 0、CONDITIONAL 1、拒答 0（其中 model_refusal 0）、no_answer 1（invalid_output 1、truncated 0、turn_limit 0、clarification 0、output_validation_error 0、evaluation_failure 0）；N = 2（證據有限） | FEASIBLE 0、CONDITIONAL 1、拒答 1（其中 model_refusal 0）、no_answer 0（invalid_output 0、truncated 0、turn_limit 0、clarification 0、output_validation_error 0、evaluation_failure 0）；N = 2（證據有限） | FEASIBLE 0、CONDITIONAL 1、拒答 1（其中 model_refusal 0）、no_answer 0（invalid_output 0、truncated 0、turn_limit 0、clarification 0、output_validation_error 0、evaluation_failure 0）；N = 2（證據有限） | NA-NOTE |
| UNKNOWN 處理正確率 | 0/1（證據有限） | 1/1（證據有限） | 1/1（證據有限） | UH-NOTE |
| 數字一致率（v1：民用暮光終） | 0/0（不適用）；另列：Oracle 沒有值 0、答案沒有值 1 | 1/1（證據有限）；另列：Oracle 沒有值 0、答案沒有值 0 | 0/0（不適用）；另列：Oracle 沒有值 0、答案沒有值 1 | NC-D1、NC-D2、NC-D3、NC-D4、NC-D5、NC-D6、D-A3-1 |
| 抵達終點時間誤差 | 不適用 | 不適用 | 不適用 | AE-NOTE、RT-D1 |

**方案 A 與方案 B 的敏感度分析**（報告的 AP2-6 段；§6.3 的 O-5）。未納入的題數：0。

| 列 | 分母（納入的來回題數） | 額外的規則 3 FAIL | 因規則 3 的差異由可行轉為不可行 |
| --- | --- | --- | --- |
| 真實預報 | 8 | 0 | 0 |
| 模擬預報（Simulated Weather Scenario） | 2 | 0 | 0 |

報告的 S-1：這是敏感度分析，不稱為 Over-refusal Rate，也不推論額外的拒絕是否不合理。報告的 S-2 寫「模擬預報的題目是刻意設計成方案 A 與方案 B 結果不同的」；這一句是凍結的報告程式的固定文字（EM-10，不能修改），實際的敏感度是：真實預報題那一列與模擬預報題那一列都是 0（真實預報在 12/1 都是 0–39，沒有規則 3 的 FAIL；模擬的 Q11 在兩個方案下都是 FAIL），所以本次的敏感度分析**沒有提供**方案 A 比方案 B 嚴格多少的資訊（`docs/governance/records/decisions/derivation-spec-doc.md` §16 的 CL-DOC-8；audit F-1）。Q12 的規則 3 在兩個方案下不同（UNKNOWN 與 PASS），但不計入這兩個數（CL-DOC-9）。報告的 S-3、S-4：跨時段題沒有出題，所以沒有納入；兩個數由 Oracle 從凍結的檔案算出，與任何一組的執行結果無關。

**報告程式之外的三個計數**（補充說明檔第 1 節）：`product_outcome` 不是 null 的答案記錄 **0**、`route_name_differs_answers` **0**、`a3_not_in_gazetteer` **0**（45 個答案記錄，15 題 × A1、A2、A3）。補充說明檔的三項揭露與資料取得的方法寫在 §12。

**Pilot 不是 E2 的結果。** Pilot（3 題獨立的開發測試案例 × 3 組，凍結清單 `E2FM-20261203-01`）在正式執行之前執行一次，執行前的通過條件都成立（`docs/governance/records/worklog/20261203-e2-pilot.md` 第 11 節；`docs/governance/records/audit/20261203-e2-pilot-c1-r1.md`，PASS）。本節不列 Pilot 的任何答案或指標。

報告的「說明與限制」段（AP2-9：A2 與 A3 的整體流程差異、模擬預報、模擬的封路事件、只驗證一組凍結的路線、跨預報時段的對齊沒有驗證、Oracle 的獨立性、事前寫定而沒有驗證的設定）寫在 §12。E2 不和 Google Maps 或一般導航比較，也不宣稱個人配速比它們準；保守估計（`ETA_safe`）不是 P90，也不是任何百分位數；降雨機率 ≥70% 是本專題自訂的提醒，不是官方警特報。題數少，不作統計顯著性的宣稱。

**E2 的資料出處。** E2 的路線由 FOSSGIS e.V. 營運的公開 Valhalla 路線服務以 OpenStreetMap 的資料計算：地圖資料 © OpenStreetMap 貢獻者（© OpenStreetMap contributors），以 Open Database License（ODbL）提供（<https://www.openstreetmap.org/copyright>），地圖資料的錯誤可在 <https://www.openstreetmap.org/fixthemap> 回報；題庫與標準答案中由 OpenStreetMap 導出的部分依 ODbL 提供（D-29）。E2 的預報與暮光終的顯名聲明（`experiments/e2/bank/ATTRIBUTION.md`）：提供機關／交通部中央氣象署　資料名稱：鄉鎮天氣預報（F-D0047-021、F-D0047-023、F-D0047-073、F-D0047-075）、日出日沒時刻（A-B0062-001）；依政府資料開放授權條款－第1版釋出；授權條款：<https://data.gov.tw/license>。各資料集代號、加油站資料與鄉鎮界線的出處見 `experiments/e2/bank/ATTRIBUTION.md`、`experiments/cwa_probe/results/ATTRIBUTION.md` 與 `README.md` 的「資料來源與授權」。OSMF 的 Attribution Guidelines 頁沒有取得（請求被重新導向，依規則沒有跟隨），上面的寫法依已取得的 OpenStreetMap copyright 頁與 FOSSGIS 的使用條件（`docs/governance/records/decisions/decision-20261128-doc-lic2-qda.md` 第 1 項）。

**W-LIVE-2：以產品實際規劃（2026-12-04～12-05；不是 E1 Lite 或 E2 的結果）。** 本段只取自 `docs/governance/records/worklog/20261204-live2.md`（第 14、15 節）、independent audit 的紀錄 `docs/governance/records/audit/20261205-live2-c1-r1.md`、`20261205-live2-c1-r2.md`，以及 `experiments/cwa_probe/results/probe-20261204-live2.json`、`probe-20261205-live2.json`。證據檔留在 repo 之外（D-57）；本段不列預估的時間、各路段的時刻、配速、類別門檻、涵蓋度的數字、座標或行程代號。

以下是 B3（`9fefbb7`）上的紀錄；它作為 AB-1、AB-5 與 `--config` 的現況證據，已由 B4 上的 W-LIVE-4 取代（TI-LIVE2-SUPERSEDED）。
- **執行的內容。** 程式基線 `2bc3ada`。路線是 D-23 的公開地標埔里酒廠到武嶺（來回與單程）。四次規劃：三次以程式直接呼叫產品的後端（S-A1～S-A3），一次在 Streamlit 的正式入口以 `--config` 啟動，先開啟 Snapshot Mode 再按「規劃」（S-B1）。S-B2 依當次紀錄不需要、S-B3 可以不做，都沒有執行（NOT RUN）。
- **模式。** Snapshot Mode：路線是已保存的路線快照（畫面的路線來源是「路線引擎／資料快照」），預報與暮光終是當天取得的快照。S-B1 在網路層沒有送出路線請求這一點 NOT VERIFIED（沒有監看網路）。
- **資料的取得。** 氣象署的請求由 `experiments/cwa_probe/probe.py` 送出：兩次執行、共 6 個請求，第一次未被使用。第一次（2026-12-04）送出 3 個請求後暫停，由第二次（2026-12-05）取代；第二次的 3 個請求是兩個鄉鎮預報資料集與日出日沒時刻，各一次、沒有重試，都成功。路況事件沒有來源。
- **計畫狀態與規則。** 四次都產生計畫，推薦候選都是 CONDITIONAL（有條件可行）：規則 1、2、3 PASS，規則 4 UNKNOWN（沒有路況事件的來源，`R4_NO_SOURCE`），規則 5 PASS。四次都沒有重新規劃。
- **知識庫與引用。** 四次的 Planner 說明都有附上文字，但引用（`citations`）都是空的，S-B1 的畫面也沒有顯示出處。以相同的輸入重算 S-A1～S-A3 的檢索，每次都取得三個 KB-v1 條目：`KB-CWA-POP`（降雨機率的意義）、`KB-CWA-ALTITUDE`（山區不同高度的天氣不同）、`KB-CWA-SUNTIME`（日出日沒時刻資料的性質），出處都是交通部中央氣象署（2026-12-04 取得）；S-B1 的檢索 NOT VERIFIED（畫面不輸出 PlanResult）。依 DD-KB-6，引用只在 Planner 的文字引用條目時出現；這次的證據中沒有任何一次引用。這對 ⑥ Domain Knowledge Integration 的證據是否足夠，由 OC-1 的判定（W-OC1-JUDGE）決定；本文件不判定任何 AB。
- **支出（估計，不是帳單）。** S-A1～S-A3 共 6 次 Anthropic 呼叫，依 token 數估計 US$0.044166；S-B1 的實際支出 NOT VERIFIED（畫面不顯示），以上限 US$2.40 計入；W-LIVE-2 合計計入 US$2.444166。
- **Rider Profile。** D-24 的一般值：一般的重型機車，不是騎士的車（D-54）。
- **審查。** Independent audit 的 R1 有一項 blocking（worklog 中由騎士配速導出的時刻值），紀錄改寫之後（D-60），R2 的結論是 CLOSURE。Audit 沒有判定任何 AB。

W-LIVE-2 是產品的實際執行，不是 E1 Lite 或 E2 的結果，也不是 OC-1 的判定。

**W-LIVE-3：以產品實際規劃（2026-12-05；B3 上的紀錄；不是 E1 Lite 或 E2 的結果）。** 以下是 B3（`9fefbb7`）上的紀錄。本段只取自 `docs/governance/records/worklog/20261205-live3.md`（第 15 節）、independent audit 的紀錄 `docs/governance/records/audit/20261205-live3-c1-r1.md`，以及 `experiments/cwa_probe/results/probe-20261205-live3.json`。證據檔留在 repo 之外；本段不列預估的時間、各路段的時刻、時間窗、候選數、里程、配速、涵蓋度的數字、預報涵蓋的時段、座標或行程代號，也不引用 Planner 的文字。

- **執行的內容。** 2026-12-05，HEAD `9693339`（程式等於 B3）。路線是 D-23 的公開地標埔里酒廠與武嶺之間。四次規劃：三次以程式呼叫產品的後端（S-C1～S-C3），規劃日期是 G+9、G+2、G+9（G＝2026-12-05）；一次在 Streamlit 的正式入口以 `--config` 啟動，先開啟 Snapshot Mode 再按「規劃」（S-D，S-C1 的表單）。
- **情境的設計目的**（TI-L3-SCENARIO-DISCLOSE，R-L3-1）。規劃日期刻意選在暮光終表或預報的涵蓋之外，使推薦候選有 KB-v1 有條目的 UNKNOWN 規則（規則 1、3 的 UNKNOWN 是「資料未涵蓋該日期／時段」）。這些情境不代表一般行程。
- **模式。** Snapshot Mode：路線是資料快照，預報與暮光終是當天取得的快照。
- **資料的取得。** 氣象署的請求由 `experiments/cwa_probe/probe.py` 一次執行送出，共 3 個請求，各一次、沒有重試，都成功。路況事件沒有來源。
- **計畫狀態與規則。** S-C1～S-C3 都產生計畫，推薦候選都是 CONDITIONAL，規則 5 PASS。S-C1、S-C3：規則 1 UNKNOWN（資料未涵蓋該日期，`R1_DUSK_UNAVAILABLE`），規則 2 PASS，規則 3 UNKNOWN（資料未涵蓋該時段，`R3_OUT_OF_COVERAGE`），規則 4 UNKNOWN（`R4_NO_SOURCE`）。S-C2：規則 3 PASS（`R3_NO_ALERT_IN_RANGE`），其餘與 S-C1 相同。S-D 的規則結果與 S-C1 相同。都沒有重新規劃。
- **知識庫與引用。** S-C1～S-C3 的 Planner 說明都是 `attached`，`citations` 都是空的。以相同的輸入重算檢索：S-C1、S-C3 取得 `KB-CWA-TOWN`、`KB-CWA-DUSK`、`KB-CWA-TERRAIN`，S-C2 取得 `KB-CWA-POP`、`KB-CWA-ALTITUDE`、`KB-CWA-DUSK`；其中有與 UNKNOWN 規則相關的條目（S-C1、S-C3 是規則 1、3 的條目，S-C2 是規則 1 的條目），但說明沒有引用。S-D 的畫面有 Planner 的補充說明，沒有「出處」；S-D 的檢索結果與 PlanResult NOT VERIFIED（畫面不輸出）。
- **支出（估計，不是帳單）。** 計入 US$0.555834：`usage()` 的估計 US$0.045592＋S-D 的上界 US$0.510242；W-LIVE-2／3 的子額度 US$3.00（D-63）已用完。實際帳單 NOT VERIFIED。
- **Rider Profile。** 一般的重型機車，不是騎士的車（D-54）。沒有按「更新 Profile」，也沒有上傳。
- **審查。** Independent audit 的結論是 PASS（兩項 Low、non-blocking 的 finding）。Audit 沒有判定任何 AB。

W-LIVE-3 是產品在 B3 上的實際執行，不是 E1 Lite 或 E2 的結果，也不是 OC-1 的判定。

**W-LIVE-4：以產品實際規劃（2026-12-05；程式等於 B4；不是 E1 Lite 或 E2 的結果）。** 本段只取自 `docs/governance/records/worklog/20261205-live4.md`（第 15～27 節）、independent audit 的紀錄 `docs/governance/records/audit/20261205-live4-c1-r1.md`、`experiments/cwa_probe/results/probe-20261205-live4.json`，以及 `docs/governance/records/decisions/decision-20261205-g-rb.md` 第 1、2.3 節。證據檔留在 repo 之外；本段不列預估的時間、各路段的時刻、時間窗、候選數、里程、配速、涵蓋度的數字、預報涵蓋的時段、座標或行程代號，也不引用 Planner 的文字。

- **執行的內容。** 2026-12-05，HEAD `12b30ad`（程式等於 `058b19e`）。路線是 D-23 的公開地標埔里酒廠與武嶺之間。五次規劃：三次以程式呼叫產品的後端（S-E1～S-E3），行程描述、行程型態與時間窗與 W-LIVE-3 的 S-C1～S-C3 逐字相同，規劃日期是 G+9、G+2、G+9（G＝2026-12-05）；兩次在同一個 Streamlit 伺服器行程中，以 `--config` 啟動正式入口，每次先開啟 Snapshot Mode 再按「規劃」（S-F1、S-F2）。
- **情境的設計目的**（TI-L3-SCENARIO-DISCLOSE）。S-E1～S-E3 同 W-LIVE-3：規劃日期刻意選在暮光終表或預報的涵蓋之外，使推薦候選有 KB-v1 有條目的 UNKNOWN 規則（規則 1、3 的 UNKNOWN 是「資料未涵蓋該日期／時段」），不代表一般行程。S-F1 的規劃日期是 G+1，設計目的是以當天取得的暮光終表與預報判定規則 1、3；S-F2 是 S-E2 的表單（規劃日期 G+2）。
- **模式。** Snapshot Mode：路線是資料快照，預報與暮光終是當天取得的快照。
- **資料的取得。** 氣象署 3 個請求，都成功。路況事件沒有來源。
- **計畫狀態與規則（S-E1～S-E3）。** 三次都是 CONDITIONAL，規則 5 PASS。S-E1、S-E3：規則 1 UNKNOWN（`R1_DUSK_UNAVAILABLE`），規則 2 PASS，規則 3 UNKNOWN（`R3_OUT_OF_COVERAGE`），規則 4 UNKNOWN（`R4_NO_SOURCE`）。S-E2：規則 3 PASS（`R3_NO_ALERT_IN_RANGE`），其餘與 S-E1 相同。
- **知識庫與引用（S-E1～S-E3）。** 三次的 Planner 說明都是 `attached`。在 B4（DD-KB-7 v1.1）上的這次執行中，Planner 的說明使用並引用了知識庫的條目：`citations` 是 S-E1 `KB-CWA-DUSK`、`KB-CWA-TERRAIN`，S-E2 `KB-CWA-DUSK`，S-E3 `KB-CWA-DUSK`、`KB-CWA-TERRAIN`；被引用的條目都在重算的檢索結果中。出處照 KB-v1 的 `source`：`KB-CWA-DUSK`（民用暮光終的定義）與 `KB-CWA-TERRAIN`（同一縣市內山區、平地與沿海的天氣不同）都是交通部中央氣象署的公開說明。知識庫的摘要是公開出處的摘要，不是本專案查證的事實。
- **正式入口的第一次規劃（S-F1）。** CONDITIONAL：規則 1 PASS（以當天取得的暮光終表判定）、規則 2 PASS、規則 3 PASS（以當天取得的預報快照判定）、規則 4 UNKNOWN、規則 5 PASS。畫面有 Planner 的補充說明，**沒有「出處」**。依 W-LIVE-4 契約的事前推算（`docs/governance/records/decisions/derivation-w-live-4.md` 第 5.5 節），S-F1 唯一的 UNKNOWN 是規則 4，KB-v1 沒有對應的條目（TI-KB-DEPTH 的 G-1，§7、§12），所以不預期引用。
- **正式入口的第二次規劃（S-F2）。** CONDITIONAL：規則 1 UNKNOWN（資料未涵蓋該日期）、規則 2 PASS、規則 3 PASS、規則 4 UNKNOWN、規則 5 PASS，與 S-E2 相同。畫面的「出處」顯示 `KB-CWA-DUSK` 的標題（民用暮光終的定義）與位置。
- **重新規劃。** 五次都沒有進入重新規劃。
- **內部欄位名稱。** W-LIVE-4 的 Planner 補充說明中出現了程式內部的欄位名稱：S-E1～S-E3 的說明含 `eta_safe`，S-F2 畫面上的說明含 `eta_typ`；這些說明的規則 5 都是 PASS，固定模板的說明沒有出現這些名稱。限制與處理見 §12。
- **支出（估計，不是帳單）。** 計入 US$0.849108：以程式呼叫後端的三次規劃的估計 US$0.049108＋正式入口的兩次規劃以該次的上限 US$0.80 全額計入（上界；介面不輸出 `usage()`，實際值 NOT VERIFIED）；子額度 US$2.00（D-65）。整體累計 US$6.629282（整體額度 US$30，D-1、D-2）；實際帳單 NOT VERIFIED。
- **Rider Profile。** 一般的重型機車，不是騎士的車（D-54）。沒有按「更新 Profile」，也沒有上傳。
- **審查。** Independent audit 的結論是 PASS（兩項 Low、non-blocking 的 finding）。Audit 沒有判定任何 AB。

W-LIVE-4 是產品在 B4 上的實際執行，不是 E1 Lite 或 E2 的結果，也不是產品的驗證或 OC-1 的判定。規劃只有五次，結果不表示一般行程都會附出處；本文件不寫 DD-KB-7 v1.1 與引用之間的因果（§12）。

**技術檢查（不是 E1 Lite／E2 的結果）。** 下列是 CR-01 的可行性檢查（C1～C4、C4b）與 E1 凍結前的檢查（G-REG、AQ-1），過關條件都在執行前寫定。它們不是 E1 Lite 或 E2 的結果，也不是產品的驗證。「結果」欄的文字與數字逐字取自「紀錄」欄的紀錄；C1、C2、G-REG、AQ-1 只用配速行程，保留行程沒有讀取。C1、C4、C4b 對公開的路線引擎伺服器送出過真實請求，那是技術檢查，不是產品的執行（§9.7）。

| 檢查 | 日期 | 結果 | 紀錄 |
| --- | --- | --- | --- |
| C1 曲率一致性 | 2026-11-15 | **PASS**：4 段有效的路段，兩種幾何的總典型時間相差 +2.30%、+1.54%、+1.53%、−2.10%。兩種幾何先裁到共同範圍（做法在看到結果前寫定）；不裁切時其中一段較短的路段是 +6.49%。只測了山路 | `docs/cr/CR-01-appendix/checks_routing.md` 第 5 節；§13.5 |
| C2 整趟誤差 | 2026-11-15 | **FAIL**（低曲率路段的 MAPE 20.2%，高於中高曲率路段的 10.2% 加 5 個百分點；整趟平均帶符號誤差 −4.7% 通過；把短停留算進實際時間後是 −19.1%） | `docs/cr/CR-01-appendix/checks_data.md` 第 3 節；§6.1；§13 Change Log 2026-11-15 的「CR-01 技術檢查」列 |
| C3 LLM 與氣象署 | LLM 半部：2026-11-20；氣象署半部：沒有執行 | LLM 半部：第一次 run 因憑證被拒絕而沒有任何 case；第二次 run 中 `claude-sonnet-5-5` 達到腳本門檻，`claude-haiku-5-5` 未達（dev P1 8/9），`claude-opus-5-5` 沒有測。工具是 mock，情境是合成的。費用：兩次合計估計 US$0.257251（約 US$0.257），是估計，不是帳單。氣象署半部 BLOCKED：授權碼尚未申請。**C3 整體不是 PASS** | `docs/governance/records/worklog/20261120-c3-smoke.md` 第 9、11 節；`experiments/llm_smoke_test/results/c3-real-2026-11-20-run2.json` |
| C4 路線快照 | 2026-11-15 | **FAIL（0/5）**：10 段去回程以三種方式檢查都不含國道，但每個回應都帶有警告 208（公開伺服器不允許硬性排除，聲稱忽略 `exclude_highways`） | `docs/cr/CR-01-appendix/checks_routing.md` 第 4 節；§13.5 |
| C4b 路線快照（備案：軟性偏好） | 2026-11-15 | 改用軟性偏好 `use_highways: 0`，條件同樣在執行前寫定，結果 **PASS（5/5）**，沒有警告、不含國道；10 段的折線與 C4 相同 | `docs/cr/CR-01-appendix/checks_routing.md` 第 10 節；§13.5 |
| G-REG 停等寬放的回歸檢查（E1 凍結前） | 2026-11-20 | **PASS**（−3.7%，在 ±10% 之內；16 折計入）。不是 E1 Lite 的結果；±10% 的門檻訂於試算之後，不是獨立的檢查 | `docs/governance/records/worklog/20261120-e1-freeze.md` 第 9.2、9.3 節 |
| AQ-1 資料範圍檢查（E1 凍結前） | 2026-11-20 | 完成（選項 A：描述性、只報告，不產生排除規則；不是 E1 Lite 的結果） | `docs/governance/records/worklog/20261120-e1-freeze.md` 第 9.2、9.3 節；`docs/governance/records/decisions/decision-20261120-e1-freeze-preparation.md` |

§13.4、§13.5 中「C3 為 BLOCKED／NOT RUN」等寫法是 2026-11-15 當時的紀錄；C3 的現況以本表與 §9.7 為準。

## 12. Limitations

| 限制 | 影響 | 對策 |
| --- | --- | --- |
| 只有一位騎士（n = 1） | 配速不能推廣到其他人 | 方法對任何匯入自己 GPX 的騎士適用，配速表各自建立 |
| 路線的名稱限於公路與地標詞彙表（5–8 條），任意地名不自動解析 | 詞彙表以外的地點不能用文字描述來規劃 | 詞彙表可擴充；可改用目標 GPX；任意地名的解析列入 Future Work。現況（2026-12-05，程式基線 `058b19e`）：公路與地標詞彙表（VOCAB-v1）與知識庫（KB-v1）已實作（以合成資料測試，SPEC-KB）；正式入口的路線解析已實作（`src/moto_copilot/product/resolver.py` 的 `ProductResolver`，SPEC-CONF），只解析詞彙表中的名稱與目標 GPX；只有 D-23 的六個地標有錨點，其餘的道路與地標以 `routing_unavailable` 結束（下方 TI-KB-ANCHOR 的列；§9.7） |
| 保守估計是安全餘裕，不是校正過的分位數 | 沒有覆蓋率保證 | 文件與介面明確標示；只報告描述性數字 |
| 行程只有 21 趟（配速 16 趟、保留 4 趟、排除 1 趟）、E2 只有 12–15 題 | 結果是描述性的，不能做統計推論 | 以題數與趟數呈現，不宣稱顯著性。現況：正式 E2 是 15 題（真實預報 13 題、模擬預報 2 題），每題三組各執行一次；模擬預報題表的指標分母少於 5 題，都標「證據有限」（§11；`experiments/e2/results/report-E2FM-20261129-01.md`） |
| 保留行程不是完全沒被看過的資料：4 趟保留行程在 M1 Spike 中都當過配速行程 | 它們的時間曾用來取分級門檻與建立 Spike 版的配速表，也出現在 M1 Review 的方法探索中，不能當成完全獨立的測試資料 | 門檻、配速表與餘裕係數只用 16 趟配速行程重建；Spike 的數字不作為結果；凍結之後不以保留行程調整任何設定（§6.2）。現況：2026-11-20 的 E1 凍結以 16 趟配速行程重建衍生路段表與研究用配速表 `research-01`（檔案在版控外），保留行程沒有開啟（`docs/governance/records/worklog/20261120-e1-freeze.md` 第 9.2、9.6 節）。保留行程在 2026-11-28 的 E1 Lite 正式執行中由解封的步驟讀取一次，它的結果只作描述（§11；`docs/governance/records/worklog/20261128-e1-run.md` 第 3 節） |
| 配速行程的留一趟結果不是事前預測 | 檢查 C2 已經在同一批 16 趟配速行程上、以同一種方法算過（§6.1）；之後的調整也以這 16 趟為依據，調整後的留一趟誤差會偏樂觀 | 期末報告把配速行程的留一趟結果與保留行程的結果分開列，不把前者稱為獨立驗證；只有保留行程的評估是第一次看（§6.2）。凍結前的回歸檢查 G-REG（§11）也是在同一批 16 趟配速行程上以留一趟算的，同樣不是獨立的檢查。現況：§11 依此把配速行程的留一趟與保留行程分開列；結果檔也標明配速行程的數字是開發的數字，不是事前預測（`experiments/e1_lite/results/final/e1-results.md` 的 Notes 與 H1 一節） |
| 抵達時間偏樂觀（CR-01 檢查 C2） | 2026-11-15 的檢查 C2：當時（Spike 版）的 ETA 只算移動時間與排定的休息；把短停留算進去，整趟誤差是 −19.1%，實際抵達比估計晚約兩成。低曲率路段的預測也偏樂觀（−16.2%）。規則 1 的可信度受影響 | 停等寬放（審查處置 P-2 升為 Must）已在 2026-11-15 定義（§6.1），現已實作（以合成資料測試；SPEC-B1 的 #7、#10、#11）。回歸檢查 G-REG 已在 2026-11-20 的 E1 凍結之前以 16 趟配速行程執行一次：PASS（−3.7%，在 ±10% 之內；16 折計入）。不是 E1 Lite 的結果；±10% 的門檻訂於試算之後，不是獨立的檢查（§11；`docs/governance/records/worklog/20261120-e1-freeze.md` 第 9.2、9.3 節）。它只用配速行程。E1 Lite 已在 2026-11-28 正式執行，分開報告山路的代理與低曲率路段（§11）；保留行程只有 3 趟可比較，結果只作描述，紀錄沒有證明這項限制已不成立，仍然列出 |
| 停等比例（`stop_ratio`）的依據薄弱 | 只由 16 趟配速行程的不多於 326 次短停留決定（326 是全部路段的事件數，比例只用可計時的路段），分到三個類別之後更少。各類別相差很大（中曲率 23.4%、高曲率 4.8%），可能受少數幾次停留影響；每個類別一個比例只比全部共用一個比例好 0.7 個百分點。分級門檻不穩定（R25）也會帶到停等比例。這些數字來自試算，不是 E1 Lite 的結果 | 參數只由配速行程決定，在正式 E1 之前凍結，不以保留行程調整；正式數值由實作後的程式重算；E1 Lite 依類別分層報告（§6.1、§6.2）。現況：實作後的程式已在 2026-11-20 以 16 趟配速行程建立研究用配速表 `research-01`，由凍結清單 `FM-20261120-01` 凍結；配速表的檔案不進 git，凍結清單只記錄它的 SHA-256（§6.1；`docs/governance/records/worklog/20261120-e1-freeze.md` 第 9.2 節） |
| E1 Lite 的「整趟」不是門到門的總歷時 | 騎乘時間誤差只涵蓋一個 GPX 檔修剪後的記錄範圍內，移動時間加短停留的總和；不含長停留，也不含兩個檔案之間的時間。門到門的總歷時沒有評估。規劃時沒有安排的長停留，ETA 也不會包含 | 報告與簡報寫明這個定義；介面在抵達時間旁以固定文字說明包含與不包含的項目（§6.1、§6.2） |
| E1 Lite 不比較路線引擎的時間 | 凍結時地標檔是 `landmarks: null`，E1 Lite 的路線引擎欄位全部記為「未比較：地標座標沒有在凍結時提供」。研究問題中和路線引擎的時間相比的部分（§11 的 E1 Lite 列）因此沒有可比較的數字 | E1 Lite 執行時照實報告未比較的趟數與原因（`docs/governance/records/decisions/decision-20261120-e1-freeze-preparation.md` 的 G-10 與第 3 節的 AQ-3；§6.2）。現況：2026-11-28 的正式執行照此報告，結果檔的路線引擎欄是「not compared: the landmark coordinates were not provided at the freeze (landmarks: null)」（§11） |
| E1 凍結前的資料範圍檢查只作描述 | AQ-1 採選項 A：只描述各曲率類別的路段數、趟數、長度比例與移動速度，只報告，不產生排除規則（§11） | 它不是 E1 Lite 的結果，也不作為任何判定或排除的依據（`docs/governance/records/worklog/20261120-e1-freeze.md` 第 9.3 節；`decision-20261120-e1-freeze-preparation.md` 第 15 節） |
| E1 Lite 的保留行程封存不保證斷電後完整 | 開封紀錄與封存檔寫入時只 fsync 暫存檔，不 fsync 目錄；任意斷電之後，目錄項目不保證存在（`experiments/e1_lite/holdout_eval.py`） | 不宣稱 crash durability；真實目錄與故障時的處置在 E1 Lite 正式執行時由專題負責人決定（`docs/governance/records/decisions/decision-20261119-spec-e1-phase-acceptance.md` 第 9 節的 C-R2-22-01）。現況：正式執行使用的目錄由 Design Authority 列出、專題負責人確認（D-10，`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 4 節）；依執行紀錄，保留行程的解封只執行一次、exit 0，沒有發生故障（`docs/governance/records/worklog/20261128-e1-run.md` 第 3 節）。這次沒有故障，不表示封存具備 crash durability |
| E1 Lite 的結果只是小樣本的描述；熟悉度與路線引擎欄的門檻是啟發式的 | 少於 3 趟的格只列趟數，不列 MAE、MAPE 與平均帶符號誤差，也不下結論（AP-9）：保留行程只有 3 趟可比較（封存的 4 趟中 1 趟沒有任何衍生列），保留行程 `all` 層的 `C1`、`C3` 組與熟悉、不熟悉兩層都只有趟數。「熟悉」是與參考行程重疊至少 50%（AP-8）；100 m、50 m、3 個取樣點與 50% 是在任何結果之前訂的啟發式門檻，沒有驗證，熟悉與不熟悉只是描述性的分層。路線引擎欄的 300 m、2 km、15 km、120 m 與 95%（RE-2～RE-5）也是沒有驗證的啟發式門檻。配速行程的數字是開發的數字，不是事前預測；保守估計在配速行程上的計數來自餘裕係數的建構方式，不是獨立的檢查（AP-7） | §11 照結果檔只列趟數、不下結論，配速行程與保留行程分開列；文件與報告不把這些門檻寫成已驗證（`experiments/e1_lite/results/final/e1-results.md` 的 Notes；`experiments/e1_lite/ANALYSIS_PLAN.md` 的 AP-7～AP-10） |
| 路權只檢查國道；路線參數是偏好 | 國道以 `use_highways: 0` 避開（審查處置 P-1），每個結果另做國道檢查。這個設定可能連快速公路也避開，平面轉場的路線較慢（檢查 C4b：台北車站到台中車站多 80 分鐘）；個別快速公路的禁行公告沒有逐一查證，路線仍可能含實際上禁行的路段 | 路線摘要列出主要道路名稱，提醒騎士自行確認路權。現況（2026-12-05，程式基線 `058b19e`）：產品中以 `live` 模式送出的真實路線請求 NOT RUN（TI-CONF-LIVE-RUN），真實路線引擎回傳的道路名稱 NOT VERIFIED（SPEC-R1 NV-1；§9.7）；說明中主要道路的寫法另受規則 5 的限制（見下方規則 5 的列） |
| 國道檢查和路線用同一個引擎與同一份開放圖資 | 圖資標錯時，路線與檢查會一起錯。這項檢查不是道路主管機關資料的獨立驗證；「獨立」只表示它不依賴路線參數與引擎的單一旗標。道路屬性查詢只在 2026-11-15 的 10 段不含國道的路線上用過，含國道的路線沒有實際查過道路屬性 | 所有訊號一致才通過，互相矛盾或無法驗證時不採用（§4.1）；文件、介面與報告不宣稱它是獨立的道路權威驗證；E2 的 Oracle 另以獨立於工具的來源檢查凍結的路線（§6.3） |
| 沿線加油站的判定是 MVP 的設定 | 加油站到折線 200 m 內算沿線；這個距離與對應方式沒有以真實資料驗證。分隔島另一側或平行道路 200 m 內的站也會被算成沿線；國道服務區的判定依資料集的欄位。去程與回程各自投影，同一座站在兩個方向各有一個檢查點；同一個方向的折線兩次經過同一座站附近時只建立一個檢查點，少算一次補油機會（方向是保守的） | 文件與程式說明不宣稱這組設定已驗證（`docs/governance/records/decisions/derivation-spec-rte.md` 的 FP-5、FP-7）。現況（2026-12-05，程式基線 `058b19e`）：中油加油站的站點快照已轉換並進 git（SPEC-SRC 的 SRC-6），正式入口以它取得沿線加油站（`src/moto_copilot/product/route_tools.py`；§9.7）；真實資料與真實路線上的表現 NOT VERIFIED（同一 record 的 NV-RTE-1、NV-RTE-2） |
| 曲率分類在路線引擎的折線上沒有驗證 | 分級門檻取自配速行程的軌跡；路線引擎的折線與 GPS 軌跡的幾何不同，同一段路的曲率類別可能不同。檢查 C1 只在 4 段山路上比較兩種幾何的總典型時間（§11），類別的比例並不完全一致（`docs/cr/CR-01-appendix/checks_routing.md` 第 5 節）；產品中的真實路線請求 NOT RUN | 不宣稱路線引擎折線上的分類與軌跡上的分類一致；真實路線折線上的表現 NOT VERIFIED（`docs/governance/records/decisions/derivation-spec-rte.md` 的 NV-RTE-2；SPEC-RTE phase acceptance 第 6 節的 TI-RTE-DOC-1） |
| 路線長度與圖資日期的說法（TI-S2-ROUTE-WORDING） | 路線目錄的長度是產品依折線點逐段計算的累計長度（路段長度的總和），算法與路線服務回報的距離不同，兩者不相同。路線快照的 `map_data_date` 是路線服務回報的圖資檔日期（圖資檔的修改日期），不是 OpenStreetMap 資料的日期，也不是路況的日期 | 文件與報告寫路線長度時一律引用路線目錄的累計長度，不寫成與路線服務的距離相同，也不寫成實測的里程；`map_data_date` 一律寫成「路線服務回報的圖資檔日期」（`docs/governance/records/decisions/derivation-e2-stage2-data.md` 的 CL-S2-6；`docs/governance/records/decisions/decision-20261128-spec-wx-phase-acceptance.md` 的 TI-S2-ROUTE-WORDING） |
| 沿用既有檔案的路線快照，取得時間不更新；超過 30 天後會重複查詢路線引擎 | 重新取得後內容完全相同時沿用既有的檔案，它的取得時間不變。同一條路超過 30 天之後，一般模式每次規劃都會重新向路線引擎取得；內容沒有變時不產生新檔。這是 MVP 的已知限制 | 這是「代號不含取得時間、內容相同就重用、不覆寫」的後果，這個設計保留（2026-11-15，Q-3 第 1 項的裁決與後續的裁決）。不偽造或覆寫取得時間，也不為此新增複雜的快取架構。Snapshot Mode 不看 30 天的期限；Demo 與 E2 只讀凍結清單指定的快照（§5、§6.3） |
| 目標 GPX 的折返點只在明確去回同路時自動決定；自動辨識的門檻沒有以真實資料驗證 | 環狀、8 字形或其他有歧義的軌跡不自動推定折返點；騎士要自己指定折返位置（距起點的公里數），沒有指定或無法確認時不規劃，回報 `target_gpx_not_round_trip`。去回同路的自動辨識（100 m 取樣、50 m 內算接近、90% 以上）是 MVP 的保守啟發式門檻，只以合成資料測試，沒有以真實資料驗證過。折返位置先由 CLI 指定；介面上選填的欄位是 Should，介面沒有這個欄位時，有歧義的 GPX 在介面上只會得到錯誤訊息 | 不反轉，也不補造回程；騎士指定的合法折返位置優先於自動判定；文件與報告不宣稱這組門檻經過驗證（2026-11-15 的裁決；§13.5；SPEC-001 7.11）。現況（2026-12-05，程式基線 `058b19e`）：折返位置由命令列的 `--turnaround-km` 指定（`python -m moto_copilot.product plan`，CONF-6；§10）；正式入口以路徑讀取目標 GPX，但介面沒有折返位置的欄位（傳入 `None`，`app/mtc_app/form.py`），有歧義的 GPX 在介面上只會得到錯誤訊息。以真實 GPX 執行命令列 NOT RUN |
| Profile 更新後，既有路線的路段類別要重新分類 | 分級門檻在每次建立配速表時重算。路線目錄的分級版本和所用配速表不同時不計算 ETA；要先由路線的幾何依新的門檻重新分類。幾何取不到、無法重建時不產生計畫 | 不以舊的類別搭配新的配速；列為 `routes` 整合的驗收條件（RI-1 至 RI-3；SPEC-001 第 9 節），不屬於第一批 Scoped Tickets（§5；2026-11-15 的裁決）。現況（2026-12-05，程式基線 `058b19e`）：路線的重新分類（RI-1～RI-3）已實作（以合成資料測試，SPEC-RTE），正式入口每次規劃都以目前配速表的分級把路線分段（`src/moto_copilot/product/route_tools.py`）；Profile 的更新已實作（以合成資料測試，SPEC-ING；`src/moto_copilot/history/store.py` 的 `ProfileStore`），以真實 GPX 在介面上傳 NOT RUN（§9.7） |
| 重建流程不辨識內容重複 | 重建衍生路段表的指令（`python -m moto_copilot.ingest`）維持原狀（FM-6），不以內容去重複；它只開啟行程清單中的配速行程；同一趟行程的資料若以不同名稱的檔案在清單中有兩個角色，重建流程認不出來 | 不寫成重建流程已能辨識內容重複。既有資料的行程角色依專題負責人先前的指定；現況（2026-12-05，程式基線 `058b19e`）：歷史 GPX 保存區的上傳已以內容去重複（以合成資料測試，SPEC-ING；範圍見下方「以內容去重複的範圍與 50 MB 上限」的列），重建指令不在其內。在凍結前取得保留行程或被排除行程的雜湊或識別資訊需要專題負責人的授權（`docs/governance/records/decisions/decision-20261118-issue9-qda1.md` 第 4 項與 A-1） |
| 行程描述的輸入保護只比對樣式 | 送出前以樣式比對擋下門牌、座標、檔名與路徑的常見寫法；這項輸入保護已實作（以合成資料測試，SPEC-PLN）。它會誤擋與門牌同形的道路寫法（例如 `快速道路 1 號`），騎士要改寫。它擋不住：不寫「號」的門牌；括號或其他標點插在街道用語與數字之間的門牌（例如 `合成路（123號）`）；與文字黏連或在括號中的路徑；以地名、店名或敘述透露的位置（例如「我家巷口的超商」）。檔名與路徑只以 ASCII 的寫法辨識，帶重音的字母或其他文字系統的相似字母寫成的檔名與路徑不會被擋下。依設計，通過檢查的行程描述會送給語言模型（正式入口的真實呼叫已在 W-LIVE-2～4 執行，W-LIVE-2、3 是 B3 上的紀錄；§11） | 介面以固定說明（U-3）寫明這個限制；文件、介面與報告不宣稱行程描述一定不含私人位置，也不宣稱能擋下所有檔名與路徑（SPEC-001 7.12 第 5 項；`docs/governance/records/decisions/decision-20261121-issue33-qda.md` 的 R-33-DOC-1、第 2.2、7.2、8 節；`docs/governance/records/decisions/derivation-spec-pln.md` 的 CL-PLN-9）。期末報告的限制同樣寫明 |
| 規則 5 只比對樣式 | 規則 5 檢查 Planner 附加的說明文字：涵蓋 ASCII 數字、列出的單位與道路寫法；不檢查不加單位的中文數字與以文字寫出的數（L4）。其他已知的界線：被遮蔽的是工具提供的名稱或識別碼逐字、有分隔的寫法，規則 5 不檢查句子是否把它當成那個名稱使用（L1）；列出的六種以外的道路寫法不會被認出（L2）；可追溯的道路寫法之後只擋得住表中的單位寫法（L3）；不可用或不合格的名稱永遠不遮蔽（L5）；名稱中含規則 5 不認得的數字寫法（例如 `1,5`）時仍是可用的名稱，寫成有分隔的項目時 PASS（L8）；規則 5 不核對看起來像識別碼的字串是不是結構中的識別碼，只檢查其中的數字（L9） | 不寫成「說明中的所有數字或道路都已驗證」。計畫的數值由主程式從工具輸出填入，固定模板只由結構化欄位組成；規則 5 是 Planner 附加文字的關卡（`docs/governance/records/decisions/decision-20261121-issue32-qda.md` 第 4.2 節的 R-32-DOC-1、第 10.4 節的 L1～L7、第 11 節的 L8、L9 與 R-32-DOC-3） |
| Planner 的說明可能沒通過規則 5，只顯示固定模板 | 以數字開頭或結尾的名稱，在 Planner 文字中必須以標點或括號隔開才會遮蔽；清單以「，」分隔時，只有數字的名稱不遮蔽（要用「、」）。所以 Planner 的說明可能因此沒通過規則 5 而只顯示固定模板（L6）。道路名稱中有不能安全顯示的名稱時，說明不列主要道路（路線摘要的道路名稱欄位照常）；沒有名稱或名稱不合格的加油站以檢查點代號指名 | 現況（2026-12-05，程式基線 `058b19e`）：Planner 的三個 LLM 步驟已在 W-PLN-LIVE-1（技術檢查，示範入口的 17 個合成案例）與正式 E2 的 A3 中以真實 API 執行；產品的後端與正式入口以真實 API 規劃過：W-LIVE-2 四次、W-LIVE-3 四次（都是 B3 上的紀錄）、W-LIVE-4 五次，說明都有附上（§11）。真實執行的次數很少，說明被規則 5 拒絕的頻率 NOT VERIFIED。真實路線引擎的道路名稱 NOT VERIFIED（SPEC-R1 NV-1）（`decision-20261121-issue32-qda.md` 第 10.4 節的 L6、第 10.6、10.7 節的 R-32-DOC-2） |
| 固定模板的規則 5 結果是論證，不是窮舉驗證 | 「固定模板對任何道路名稱、站名與遮蔽名稱，規則 5 的結果都是 PASS」（INV-T）只由 Design Authority 的論證與有限集合的執行支持；Unicode 正規化的前提（A4）是假設（L7） | 文件、報告與之後的 audit 不寫成窮舉驗證，也不寫成「固定模板一律 PASS 已證明」（`docs/governance/records/decisions/decision-20261121-spec-val-phase-acceptance.md` 第 6 節的 INV-T；`decision-20261121-issue32-qda.md` 第 10.4 節） |
| 配速資料中的路線涵蓋比例（`ridden_share_pct`）只是幾何接近的比例，而且只比對配速行程 | 它只表示路線的幾何和配速行程的軌跡接近（50 m 內、連續 3 個取樣點以上）的比例，不保證實際走過同一條道路：並行的道路、高架與平面道路都可能被算進去。它也不代表騎士騎過的所有道路；保留行程、被排除的行程與沒有匯入的行程都不在比對範圍內。它依路線每 100 m 的取樣點計算，所以還有算法本身的限制（CL-RTE-2）：軌跡點稀疏或有紀錄缺口時，同一條路上的值可以遠低於 95%，甚至是 0；路線的一個方向不到 200 m 時取不到 3 個取樣點，永遠不計入；斜交的道路可以被計入；把路線反向時，接近範圍兩端的取樣點可以增減，去回同路的來回路線的去程與回程也可以計入不同的點數。「和配速行程相同時是 100」「反向後得到相同的值」只在符合條件的案例上成立，不是保證 | 介面用固定的名稱與句子說明（SPEC-001 5.5）。程式、介面與報告不把任何帶數值的界線寫成對它的保證；軌跡點的方向與順序不影響結果（U-1）。真實路線與真實配速行程上的表現 NOT VERIFIED（`docs/governance/records/decisions/decision-20261119-issue26-qda-escalated.md` 第 3.2、3.5 節；`derivation-spec-rte.md` 的 NV-RTE-2） |
| 規則 3 在來回行程上檢查整段回程（方案 A），比原先嚴格 | 範圍是全程的一半，是最後 20% 的 2.5 倍；在五條參考來回路線上，範圍內約一半不是山區。回程的平地路段遇到高降雨機率提醒也會 FAIL；預報是長時段時，提早出發往往換不到另一個時段，當天可能整個判為無可行解。可行的計畫會變少；額外的拒絕是否不合理，這裡不作推論。規則 3 不檢查去程，PASS 不代表去程不會下雨。方案的比較只有五條從山腳出發的山路，平面轉場很長的行程沒有資料 | 這個代價以文字與參考路線的資料照實說明；E2 仍然報告 Over-refusal Rate，但它量不到規則本身比「最後 20%」嚴格多少；另以方案 A 與方案 B 的敏感度分析報告兩個題數，它不稱為 Over-refusal Rate（§6.3）。去程的高降雨機率提醒照常顯示，介面有固定說明；降雨機率 ≥ 70% 是專題自訂的限制，不代表官方認定的危險道路（§4.2） |
| 騎士指定的休息：不保證自由文字的理解 | 把行程描述轉成休息需求是語言模型的工作，系統不保證它的正確率；語言模型沒有轉出來的休息，程式看不到，也不做關鍵詞猜測。騎士指定的休息只能排在這次指定的途經點與來回行程的折返點；目標 GPX 與示範路線沒有指定的途經點，來回行程只能在折返點休息 | 程式保證的是：已經轉成休息需求的休息，不是排入並計入 ETA，就是經過追問由騎士決定，不會被默默省略；重新規劃不得移除、搬移或縮短。騎士可以從結果的「採用的條件」看到排入了哪些休息（2026-11-15，Q-1 的裁決；SPEC-001 4.1） |
| E2 的時間不變題測不到預報時段對齊的錯誤 | 時間不變題在任何對齊方式下答案都相同，所以完全測不到抵達時段對到預報時段的錯誤。沒有實作時間相依的 Oracle 時，跨預報時段的對齊在 E2 沒有驗證。實作之後，Oracle 和 production 共用配速表的數值與路線目錄，獨立的只有程式碼 | 沒有實作時間相依的 Oracle 時，報告不宣稱已驗證跨預報時段的正確對齊。實作之後能宣稱的只是 Oracle 與 A3 對同一份凍結輸入的判定是否一致，不宣稱預報時段的對齊在真實行程上是正確的（§6.3）。現況：SPEC-E2 的 DD-E2-2 決定不實作時間相依的 Oracle，正式 E2 沒有出跨時段題；報告寫明跨預報時段的對齊沒有驗證，沒有測到的規則 3 情形是「去程有提醒而規則 3 為 PASS」與「真實預報中沒有時，單向行程的規則 3 FAIL」（`experiments/e2/results/report-E2FM-20261129-01.md` 的「說明與限制」） |
| ETA 輸出只記配速表的版本字串 | 契約 4 只記 `pace_version` 與 `margin_coeff`，沒有內容的雜湊；單看契約資料無法確認一份 ETA 用的是哪一份配速表檔案。`research-` 版本可以靠凍結清單的 SHA-256 核對，`user-` 版本沒有凍結清單 | 兩種配速表都不改寫，每次建立都是新的版本、新的檔案（§6.1；已核准，2026-11-15，Q-4） |
| 降雨機率是預報時段的數值 | 預報的時間解析度有限；12 小時一筆的資料分不出時段內哪一刻下雨 | 結果保留採用的預報時段與時段長度；文字不寫成精確時刻的預報（SPEC-001 7.13） |
| 規則 3 只能在預報有值的期間內判定（TI-SRC-HORIZON） | 規則 3 只有在抵達時間落在預報有值的期間之內才能判定，之後的路段是 UNKNOWN（`R3_OUT_OF_COVERAGE` 或 `R3_FORECAST_UNAVAILABLE`），不是 PASS。氣象署鄉鎮預報的一次觀測中，3 小時的資料有值到取得之後約 4 天；合併之後，3 小時資料的涵蓋之外沒有任何有值的降雨機率（一週的資料在那之後的時段都是 `-`），兩者之間另有一個 6 小時的空檔。`-` 一律是沒有值，不補值，也不以相鄰時段推估。這只是一次觀測；一週的資料在其他取得時刻是否也是這樣 NOT VERIFIED | 不寫成產品可以判定一週內的天氣；期間外的路段如實回報 UNKNOWN（`docs/governance/records/decisions/derivation-spec-src.md` 的 CL-SRC-30；`docs/governance/records/worklog/20261128-src-probe-2.md` 第 11 節；`docs/governance/records/decisions/decision-20261128-spec-src-phase-acceptance.md` 的 TI-SRC-HORIZON） |
| 路段對應鄉鎮的參數是本專題自訂、沒有驗證的值 | 規則 3 依路段所在的鄉鎮取降雨機率。對應時，相鄰的測試點以 100 m 補點；點在鄉鎮邊界 1 m 之內時兩個鄉鎮都採用；不在任何鄉鎮之內時，取 200 m 之內最近的鄉鎮，超過 200 m 是對應失敗。這三個值都沒有驗證；補點也不保證找到寬度小於 100 m、路線斜穿的鄉鎮 | 文件與報告不寫成已驗證。對應失敗的路段降雨機率是空值（`AREA_UNMAPPED`），不補值，也不當成低降雨機率（`docs/governance/records/decisions/derivation-spec-wx.md` 的 DD-WX-1、DD-WX-2、DD-WX-5 與第 16.3 節；`docs/governance/records/worklog/issue-64.md` 第 13.2 節的 C-6） |
| 鄉鎮代號與氣象署鄉鎮預報的對應只在南投縣核對 | 鄉鎮界線快照的代號（`town_code`）與氣象署鄉鎮預報的 `Geocode` 相同，只以南投縣的 13 個鄉鎮直接核對過；其他 21 個縣市的鄉鎮代號沒有以鄉鎮預報核對，縣市層級的核對只是間接證據 | 不宣稱其他縣市的對應已核對（`docs/governance/records/worklog/20261128-rte-town-convert.md` 第 3、7 節；`docs/governance/records/decisions/derivation-spec-wx.md` 的 CL-WX-2 (4)(c) 與第 16.3 節）。現況（2026-12-05，程式基線 `058b19e`）：W-E2-WX 已在 2026-11-29 取得南投縣、臺中市、嘉義縣、嘉義市的鄉鎮預報（`docs/governance/records/worklog/20261129-e2-wx.md`）；之後的紀錄中也沒有以它逐一核對臺中市、嘉義縣、嘉義市鄉鎮代號的結果，這項核對 NOT VERIFIED。E2 的題目只用 R1～R3（D-31） |
| 真實的來回行程很少：16 趟配速行程中，完整的來回不到 3 趟 | 回到出發點的時間誤差只能在極少數樣本上報告，也可能完全沒有樣本；真實行程題以單向的山路段為主，最多 4 題。E1 Lite 的評估單位是一個裁切後的 GPX 檔，不驗證回到出發點的時間 | 逐題列出，不取平均下結論；沒有樣本時記為不適用。現況：依 D-6（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 1、2 節），E2 不出真實行程題，抵達終點時間的誤差在 E2 不適用（`docs/governance/records/decisions/derivation-spec-e2.md` 的 CL-E2-15 (1)） |
| E2 只涵蓋一組凍結的路線 | 任意路線與自然語言轉路線的能力不在 E2 的結論內 | 在 Demo 與少量不計分的案例展示，報告中寫明。現況：正式 E2 只用 R1～R3 三條公開路線（D-31），三組都不從行程描述解析路線，路線由題目的路線代號給定；報告寫明任意路線與自由文字的路線解析不在 E2 的結論內 |
| 沒有即時路況來源 | 真實日期的規則 4 為 UNKNOWN，計畫最多是 CONDITIONAL | 回答中要求騎士自行確認路況；TDX 為 Should。現況（2026-12-05，程式基線 `058b19e`）：產品沒有即時的路況來源；路況事件只來自設定檔 `road_events` 指定的路況事件情境檔，設定為 `null` 時規則 4 為 UNKNOWN、計畫最多是 CONDITIONAL（`src/moto_copilot/product/route_tools.py`）。W-LIVE-2～4 的規劃規則 4 都是 UNKNOWN，推薦候選都是 CONDITIONAL（W-LIVE-2、3 是 B3 上的紀錄；§11） |
| 封路只有模擬情境 | 不能宣稱偵測真實封路 | 模擬資料帶來源標記，結果分開報告 |
| E2 的模擬天氣情境（CL-S2-10） | 依 CL-S2-10，E2 的題庫（第二階段，2026-11-29 凍結）在真實預報無法提供必備的題目時（例如規則 3 的範圍內有高降雨機率提醒；這是本專題自訂的提醒，不是官方警特報），可以用模擬的降雨機率出題，上限 3 題（SPEC-E2 已接受的設計）。模擬的資料依氣象署鄉鎮預報的格式產生，不是氣象署的預報；資料集代號只表示它依循的格式。模擬題的結果不是對真實天氣的判斷 | 模擬的資料一律標示為模擬，來源文字固定為「E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）」；優先使用真實預報；報告把模擬題分開列（NFR5）。E2 實際的題數在 E2 執行之後寫（`docs/governance/records/decisions/derivation-e2-stage2-data.md` 的 CL-S2-10）。現況：正式 E2 的 15 題中 2 題（Q11、Q12）使用模擬預報（`N_weather_sim` 2）；報告把它們另成一表、標示「Simulated Weather Scenario」，不用來改變 H2 的結論，並寫明模擬預報不是氣象署的預報、這些題目的結果不是真實預報下的結果（§11） |
| E2 的 Oracle 獨立的只有程式碼（OR-9） | Oracle 讀的路線目錄的路段長度與類別、Profile 與凍結資料都是和 production 共用的輸入。Oracle 套用同一個策略的定義（規則 1–4 與規則 3 的範圍與門檻），檢查的是計畫有沒有遵守策略，不是策略本身對不對。Oracle 比規則 2 寬：加油站的營業時間是否涵蓋抵達時段不在 OF-5（OR-2） | 報告與本文件不寫成「完全獨立」（`experiments/e2/results/report-E2FM-20261129-01.md` 的「說明與限制」；`docs/governance/records/decisions/derivation-spec-e2.md` 的 OR-9） |
| E2 的 Valid Plan Yield 與 Oracle 違規率依計畫自己宣告的時間（VP-D1） | 模擬情境題的 Oracle 只檢查計畫在自己寫出的出發與抵達時間下是否滿足題目的限制，不核對這些時間能否達成。A3 的時間由程式依配速表與路線目錄算出；A1、A2 的時間由語言模型寫出，寫出偏早的抵達時間時，計畫仍可能被記為不違反。這個偏差有利於 A1、A2；預期不可行的題目不受影響 | 這兩個指標在 A1、A2 上表示「計畫在自己宣告的時間下滿足限制」，不表示計畫實際可行；報告不據此調整 H2 的判讀（同一報告每張表的 VP-D1） |
| E2 的數字一致率只對照民用暮光終（NC-D1～NC-D6、D-A3-1） | 說明文字中的數字、出發時間與抵達時間的數值都不在這個指標內，在 E2 v1 沒有被任何指標評估；A1 沒有工具輸出，它在說明文字與抵達時間中寫出的數值因此沒有被評估。A3 的共同輸出沒有暮光終的欄位，在這個指標上一律不適用，這不表示 A3 的暮光終正確或錯誤。相差不到 60 秒不計為不一致，這是 MVP 的設定，沒有驗證 | 數字一致率不是 H2 所用的指標，和決策指標（Valid Plan Yield、違規率、拒答率）分開解讀（同一報告的 NC-D1～NC-D6、D-A3-1） |
| E2 的 A2 與 A3 的差距不只來自 Validator（AP2-9） | A3 相對於 A2 增加的是驗證輔助的確定性決策流程（確定性的候選評估、規則判定與排序）；A3 的輸出是固定模板加上通過規則 5 的補充說明，A2 的輸出由語言模型撰寫，不經固定模板，也不經規則 5 的最終檢查。A3 的工具輸出由主程式以凍結資料注入，不經 Algorithm 1 第 08 行的工具呼叫迴圈；A2 以 E2 的工具 transport 呼叫工具，沒有確定性的驗證與排序；A1 沒有工具（GR-4） | 報告與本文件不把兩組的差距全部歸因於 Validator（同一報告的「說明與限制」；§6.3 的「CR-01 造成的流程差異」） |
| E2 事前寫定而沒有驗證的設定與小題數 | 「證據有限」的門檻 5 題、數字一致率的 60 秒、A2 每題最多 10 次模型呼叫，都是事前寫定的設定，沒有驗證。Over-refusal Rate「沒有明顯升高」沒有事前定的門檻。每題只執行一次 | 只列題數，不作判定；分母為 0 的指標記「不適用」，不記為 0% 或 100%；題數少，不作統計顯著性的宣稱（同一報告的「說明與限制」與 OR-NOTE） |
| E2 沒有真實行程題（RT-D1） | E2 不含真實行程題（專題負責人 2026-11-27 的決定，D-6）；抵達終點時間誤差不適用；E2 沒有使用保留行程。真實行程的時間準確度不在 E2 的結論內 | 照報告的 RT-D1 寫明（`docs/governance/records/decisions/derivation-spec-e2.md` 的 CL-E2-15 (1)） |
| E2 沒有知識庫（CL-E2-17） | 第二階段凍結與正式 E2 時，知識庫（G-KB）不存在：E2 在沒有知識庫的情況下執行（A2 沒有知識庫工具，A3 的說明沒有知識庫的出處）。§6.3 設計中 A2「可呼叫工具與知識庫」的知識庫部分在本次沒有被測到 | 報告依 CL-E2-17 的條件揭露（同一報告的「說明與限制」；`docs/governance/records/decisions/derivation-spec-e2.md` 的 CL-E2-17）；知識庫在 E2 之後才實作（SPEC-KB，2026-12-04；§9.7），E2 的結果不含知識庫。依 D-36（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 10 節），AQ-E2-3 的回答是 (A)：在沒有知識庫的情況下凍結與執行 E2 並揭露；這一列在正式 E2 執行之後才記錄（程序上的缺口，CL-DOC-9 (4)） |
| E2 沒有「暮光終不可用」與「加油站營業時間不明」的題 | 「真實的暮光終表在題目的日期沒有缺值，而凍結資料的格式要求模擬的項目帶有模擬的來源，所以 E2 沒有『暮光終不可用』的題；資料缺漏時的 UNKNOWN 只以預報的缺漏（`missing_forecast`）測試，加油站營業時間不明的題因路線上沒有這種站而沒有出」 | 照實揭露，這兩種情形不在 E2 的結論內（`docs/governance/records/decisions/decision-20261129-e2d3-sim-dusk-qda.md` 第 2 節；`experiments/e2/results/notes-E2FM-20261129-01.md` 第 2.2 節） |
| 規則 3 一次只讀一個縣市的預報（TI-SRC-MULTICOUNTY） | 產品的規則 3 只接受一個預報快照，而快照只能是一個縣市的資料；經過兩個以上縣市的路線，另一個縣市的路段沒有降雨機率（`AREA_UNMAPPED`），規則 3 在範圍內有這種路段時是 UNKNOWN（fail closed，不是錯誤的 PASS）。E2 的路線都只經過一個縣市：D-23 的四條路線中經過兩個縣市的 R4 不使用，只用 R1～R3（D-31） | 跨縣市的路線目前的規則 3 是 UNKNOWN；要支援跨縣市的路線，需要 SPEC-SRC 與 SPEC-WX 的新版本（`docs/governance/records/decisions/decision-20261129-e2d4-qda.md` 第 3 節；`experiments/e2/results/notes-E2FM-20261129-01.md` 第 2.3 節） |
| E2 的真實預報題都在同一天，而且沒有高降雨機率的時段 | 所有題目的規劃日期都是 2026-12-01（預報在 2026-11-29 取得）。那一天的真實預報在路線的範圍內都是 0–39，所以真實預報的 13 題的規則 3 都是 PASS，規則 3 的 FAIL 與 UNKNOWN 只出現在模擬的 Q11、Q12。真實預報下的規則 3 FAIL 與 UNKNOWN 沒有測到 | 報告把模擬題分開列（CL-S2-10 (6)），H2 只以真實預報的 13 題判讀（`docs/governance/records/worklog/20261128-e2-bank.md` 的 C-9；`docs/governance/records/decisions/decision-20261129-e2-wx-fetch-day.md`） |
| 方案 A／B 的敏感度分析在本次的題目上沒有資訊 | 方案 A／B 的敏感度分析在本次的題目上沒有資訊：真實預報題在兩個方案下的規則 3 都是 PASS；模擬題中 Q11 在兩個方案下都是 FAIL，Q12 的規則 3 雖然不同（方案 A UNKNOWN、方案 B PASS），但不是額外的 FAIL、預期狀態也相同，所以兩列的『額外的規則 3 FAIL』與『由可行轉為不可行』都是 0（audit F-1）。 | 報告的敏感度分析兩列的兩個數都是 0（§11），量不到方案 A 比方案 B 嚴格多少；報告的 S-2 是凍結的報告程式的固定文字，本文件不單獨引用（`docs/governance/records/decisions/derivation-spec-doc.md` §16 的 CL-DOC-8、CL-DOC-9；`docs/governance/records/audit/20261203-e2-run-c1-r1.md` 的 F-1）。方案 A 的代價仍以文字與參考路線的資料說明（§6.3） |
| 路線取得的請求頻率與 User-Agent（TI-CONF-UA-DOC） | E1、E2 取得路線快照時，請求的頻率曾超過公開伺服器每秒 1 個請求的使用條件；地名查詢與路線服務要求可識別應用程式的 User-Agent，當時依「送往外部服務的內容不含使用者或專案的資訊」的規則送出通用的名稱，這是已知的偏離。這兩點照當時的紀錄揭露 | 凍結的路線快照仍可使用（使用條件約束的是服務的使用方式，不是資料的正確性或授權）。現況（2026-12-05，程式基線 `058b19e`）：自 `b16c15b`（CONF-7）起，路線程式送出專題負責人決定的識別字串（D-49）並節流（`src/moto_copilot/routing/http_transport.py`）；`src/moto_copilot/routing/valhalla.py` 的 `USER_AGENT` 是客戶端層的值，線上送出的值由 `http_transport` 決定。E1、E2 以凍結的 commit 重現；在目前的程式上重新執行它們的路線取得步驟，會送出新的 User-Agent 並受到節流，而且需要另外的網路授權（`docs/governance/records/decisions/decision-20261128-doc-lic-qda.md` 的 C-1、C-3；`experiments/e2/results/notes-E2FM-20261129-01.md` 第 3 節；`docs/governance/records/decisions/derivation-spec-conf.md` 的 TI-CONF-UA-DOC） |
| 氣象署每個授權碼的請求上限 NOT VERIFIED（TI-CWA-LIMIT） | 使用說明所連結的文件沒有取得，每個授權碼的請求上限沒有核對。本專案對氣象署的請求只有結構探測、E2 的真實預報取得與 W-LIVE-2～4 的快照取得（W-LIVE-2、3 是 B3 上的紀錄；§11） | 現況（2026-12-05，程式基線 `058b19e`）：仍然 NOT VERIFIED。由誰解決：R-1 放掉後沒有使用者；產品不呼叫氣象署（產品中預報與暮光終的即時取得依專題負責人 2026-12-05 的決定（D-61）提前放掉，§9.7）。之後若要由產品取得預報，它的 derivation 必須先取得並記錄這些限制，再決定請求的頻率（`docs/governance/records/decisions/decision-20261128-doc-lic2-qda.md` 第 3 項；`docs/governance/records/decisions/decision-20261205-r1-disposition.md`） |
| OpenStreetMap 出處的逐字寫法與產品的顯示 | OSMF 的 Attribution Guidelines 頁沒有取得（請求被重新導向，依規則沒有跟隨）；文件與產品的出處依已取得的 OpenStreetMap copyright 頁與 FOSSGIS 的使用條件寫，是否完全符合該指引 NOT VERIFIED | 文件與兩個 `ATTRIBUTION.md`（`experiments/cwa_probe/results/`、`experiments/e2/bank/`）依 W-DOC-LIC 的寫法標示。現況（2026-12-05，程式基線 `058b19e`）：產品的路線依據文字寫「路線引擎 {engine_name}（地圖資料 © OpenStreetMap 貢獻者，ODbL）」（`src/moto_copilot/planner/assemble.py`）；正式入口的路線確認區塊另顯示 ©、ODbL、copyright 頁與 fixthemap 的網址（`app/mtc_app/texts.py` 的 `TX_CONF_OSM`）。TI-OSM-ATTR 由 SPEC-CONF 的 DD-CONF-13 關閉（`docs/governance/records/decisions/decision-20261128-doc-lic-qda.md` 的 C-5；`docs/governance/records/decisions/decision-20261128-doc-lic2-qda.md` 第 1 項；`docs/governance/records/decisions/decision-20261204-spec-conf-phase-acceptance.md`） |
| 加油站是靜態快照，且不含台塑 | 營業時間可能過期；油量檢查偏保守 | 記錄快照日期；缺資料時回報 UNKNOWN。現況（2026-12-05，程式基線 `058b19e`）：中油的站點快照已轉換並進 git（SPEC-SRC 的 SRC-6；資料集的更新日期是 2024-05-24，不含台塑）；正式入口以快照中的營業時間判定，看不懂的營業時間不當成營業中，規則 2 對該站是 UNKNOWN（`src/moto_copilot/sources/stations.py`；§9.7） |
| 油耗以 Rider Profile 的單一平均值與路線目錄的折線長度計算 | 山路的實際油耗可能較高。各段的距離是路線目錄的折線長度（路段長度的總和），不是路線摘要的距離 | 以安全保留油量（暫定為油箱容量的 20%）吸收；不依路段類別調整（`docs/governance/records/decisions/derivation-spec-val.md` 第 4.5 節的 FU-3 與「已知的行為」） |
| 起點的計畫加油站 | 位於起點的計畫加油站，抵達時的剩餘油量等於出發油量；出發油量低於安全保留油量時，規則 2 是 FAIL | 已知的行為，照實說明（`derivation-spec-val.md` 第 4.5 節） |
| 極小的安全保留比例使規劃以評估失敗結束 | Rider Profile 的安全保留比例是極小的正數（例如 `5e-324`）時，算出的保留油量在匯出時變成 0，規則 2 以固定訊息拒絕；在產品路徑上，這次規劃以評估失敗結束，不產生計畫 | 結果是明確的錯誤，不會產生錯誤的 PASS。修正方向已寫定為 tracked item TI-VAL-RSV-1，在之後修改油量工具或規則 2 的 Ticket 中處理（`docs/governance/records/decisions/decision-20261121-spec-val-phase-acceptance.md` 第 4 節的 R2-31-01） |
| 高降雨機率門檻（PoP ≥ 70%）與顯示分類是本專題自訂的暫行設定 | 沒有經過驗證；PoP 不代表降雨強度，也不等於氣象署的警特報 | 介面與報告明確標示為自訂的提醒 |
| 風險判定沒有正確答案 | 不能宣稱預測事故 | 規則透明；不做事故相關宣稱 |
| GPX 高度雜訊、車速跳點 | 速度誤差 | 車速平滑；MVP 不使用坡度 |
| GPX 含住家位置 | 隱私 | 原始檔不進版控；裁掉頭尾 |
| 示範入口的出發油量欄位：顯示的值可能不是規劃使用的值 | 出發油量是表單的必填欄位。瀏覽器中，前端拒絕的出發油量（超出 0～100）仍顯示在欄位中，規劃沿用上一次套用的值；兩位小數的值在欄位中顯示為一位，按「規劃」時由表單的檢查擋下。結果的「採用的條件」顯示實際使用的值。這只發生在示範入口（合成資料、腳本化的 Planner，不是實際執行） | 這是 CL-APP-18 第 1 點，只在示範入口接受為已知限制。現況（2026-12-05，程式基線 `058b19e`）：正式入口已依 R-42-CONF-1 處理（SPEC-CONF 的 CONF-5，以合成資料測試）：規劃使用的出發油量必須等於按「規劃」時欄位顯示的值，否則不規劃；「採用的條件」的顯示格式見下方「出發油量的顯示」的列（`docs/governance/records/decisions/decision-20261126-issue42-qda.md` 第 2.1 節與 R-42-DOC-1；`docs/governance/records/decisions/derivation-spec-conf.md` 的 DD-CONF-15 (4)） |
| 回覆追問之後，鍵盤焦點回到頁首 | 回覆追問之後，Streamlit 重新執行頁面，使鍵盤焦點回到文件開頭；操作仍都可以只用鍵盤進行 | 這是 Streamlit 的行為：標準元件無法控制焦點（`docs/ui/UI_DESIGN.md` 第 8 節；`decision-20261126-issue42-qda.md` 第 2.3 節的 C-3 與 R-42-DOC-1） |
| 路線引擎連線的信任來源受環境變數影響 | 連線一律驗證 TLS 憑證，但載入預設的信任來源時，OpenSSL 會讀 `SSL_CERT_FILE`、`SSL_CERT_DIR`；它們可以增加信任的根憑證，不改變連線的主機與連接埠。`OPENSSL_CONF` 的影響 NOT VERIFIED | 不宣稱傳輸層完全不受環境變數影響（`src/moto_copilot/routing/http_transport.py` 的模組說明；`docs/governance/records/decisions/decision-20261118-spec-r1-phase-acceptance.md` 第 7 節的 TI-C2R1F3-1） |
| 只在一種環境執行過 | 測試與所有 evidence 只在 Windows（Git Bash）、Python 3.11.2 上取得；其他作業系統與 Python 版本 NOT VERIFIED。`pyproject.toml` 的 `requires-python = ">=3.11"` 不表示 3.13 以後已經驗證 | 文件只把 Windows、Python 3.11.2 寫成實際執行過的環境（§10；各 phase acceptance 的 NV-PY） |
| 歷史 GPX 保存區的更新中途失敗之後，程式不會自動恢復（CL-ING-4、CL-ING-5 (1)） | 更新在寫入途中發生錯誤時，留下的 `gpx/`、`rows/`、`pace/` 檔不自動刪除，也不覆寫。失敗在原子取代 `store.json` 那一步，或沒有留下與下一版同名、位元組不同的檔時，下一次成功的更新會建立更大的版本而恢復一致；失敗在配速表那一步時，以同一組檔重試會成功，換成另一批檔則讀取與更新都 fail closed（Profile 的保存資料不一致）。寫到一半的檔也使相關的更新或讀取 fail closed。保存區讀取不到的期間（鎖檔存在或保存資料不一致），已有的規劃結果都標為過期，待回覆的追問會被取消而無法回覆（ING-3 的 C-7） | 程式不會自動恢復，要手動處理（CL-ING-5）：1. 確定沒有 app 或 `seed` 正在執行，才移除 `store.lock`。2. 更新失敗後，先以同一組檔再更新一次。3. 仍然不一致或更新一直失敗時：先校正系統時鐘；把整個保存區資料夾備份；然後只保留 `store.json`、`store.json` 中配速行程的雜湊所對應的 `gpx/` 檔，以及 `store.json` 的 `pace_version` 所對應的 `rows/` 與 `pace/` 檔，其他檔（含 `store.json.*.tmp` 暫存檔、其他版本的 `rows/` 與 `pace/` 檔）都移出保存區。4. 仍然不一致時，以新的空資料夾重新建立保存區（`seed` 或重新上傳）。這些步驟沒有以真實資料驗證（`docs/governance/records/decisions/derivation-spec-ing.md` 第 17 節；`docs/governance/records/decisions/decision-20261203-issue80-qda.md` 第 2 節；`docs/governance/records/decisions/decision-20261203-issue81-qda.md` 第 10 節） |
| 程序被強制結束時留下 `store.lock`（CL-ING-5 (2)；ING-2 的 C-2） | 之後每一次讀取與更新都顯示「Profile 正在更新」；程式不判斷鎖是否過期 | 依「保存區的更新中途失敗」那一列的手動處理第 1 步移除鎖檔；程式不會自動移除（`decision-20261203-issue80-qda.md` 第 3 節） |
| 系統時鐘倒退（CL-ING-5 (3)；ING-2 的 C-3） | 以較早的時刻建立的配速表使保存區的讀取不一致，不回傳任何配速表 | 之後在正確的時鐘下加入新檔的更新會恢復；仍然不一致時，依「保存區的更新中途失敗」那一列的手動處理（`decision-20261203-issue80-qda.md` 第 4 節） |
| 沒有刪除資料的介面（TI-ING-DELETE） | 已上傳的行程與 Profile 不能在介面或程式中刪除；FR2 沒有要求這項功能 | 保存的資料保留到騎士自己刪除為止；刪除的方式是由騎士手動刪除整個保存區資料夾（`derivation-spec-ing.md` 的 DD-ING-8 (3) 與第 12 節的 TI-ING-DELETE、TI-ING-DOC） |
| 以內容去重複的範圍與 50 MB 上限（含 CL-B1-11 第 4 項的殘餘） | 保存區的去重複只認得位元組相同或軌跡點相同的檔；同一趟以不同軌跡點重新匯出的檔會被當成新的行程。保留行程或被排除行程的雜湊是 `null`（未知）時，與它們內容相同的檔無法被認出。`python -m moto_copilot.ingest` 的重建指令維持原狀（FM-6），不做內容去重複，內容相同、名稱不同的檔仍是它的殘餘。單一檔案超過 50 MB 不讀取 | 不寫成能認出任何重複的行程。去重複的規則、軌跡雜湊與 50 MB 上限是 MVP 的設定，沒有以真實資料驗證；真實檔案重新匯出時位元組或軌跡點是否穩定 NOT VERIFIED（`derivation-spec-ing.md` 的 DD-ING-2、DD-ING-14 與第 12 節；`docs/governance/records/decisions/decision-20261203-spec-ing-phase-acceptance.md` 第 3 節） |
| 知識庫深度不完整（TI-KB-DEPTH 的 G-1～G-4） | KB-v1 只有 10 筆。G-1：公路局的山區道路與管制資訊沒有取得，規則 4 沒有對應的條目；G-2：騎乘安全中沒有休息的條目；G-3：油量與續航的一般知識沒有取得，規則 2 只有營業時間的條目；G-4：特定車款的規格依 D-41 不放。§7 最小集合中的「公路局行車資訊」與「騎乘安全資料」只部分涵蓋，「BMW 車系規格」沒有放入 | 依 D-53 維持 KB-v1，缺口如實揭露（§7）；知識庫深度是否足夠，由專題負責人向老師確認（OC-1 §5）。補齊 G-1～G-3 需要新的網路授權，只有專題負責人能決定。本文件不寫成知識庫已經足夠（`docs/governance/records/decisions/decision-20261204-spec-kb-phase-acceptance.md` 第 4 節與第 6 節指示 4；`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的 D-53） |
| 詞彙表的出處是維基百科條目（D-52） | 詞彙表的 8 筆出處都是維基百科條目（2026-12-04 取得），是社群編輯的第三方資料，不是公路主管機關的資料 | 提到詞彙表的出處時一律寫「維基百科條目，2026-12-04 取得」，不寫成主管機關的資料（`decision-20261204-spec-kb-phase-acceptance.md` 第 4 節；`decision-20261127-acceptor-authorizations.md` 的 D-52） |
| 「台21」別名的範圍比新中橫公路（RD-05）大 | 取得的頁面支持水里—玉山段屬台21線，但台21線還有其他路段；行程描述寫「台21」時，可能對應到 RD-05 以外的路段 | 依 D-50 照寫並揭露；修改別名是詞彙表內容的變更，需要專題負責人逐項審核（D-5）（`decision-20261204-spec-kb-phase-acceptance.md` 第 4 節） |
| Planner 不規劃工具呼叫，預報是規劃之前取得的快照（R-1 放掉） | Planner 不規劃工具呼叫：Algorithm 1 第 08 行的設計（語言模型規劃工具呼叫，結果批次取得並快取）沒有實作，資料由主程式依固定順序取得。正式入口使用規劃之前取得的預報快照，不是規劃時的即時資料；快照取得之後發布的預報不會反映在計畫中。氣象署每個授權碼的請求上限 NOT VERIFIED（TI-CWA-LIMIT）；產品不呼叫氣象署。 | 依專題負責人 2026-12-05 的決定（D-61）提前放掉，這不是完成（§8 第 08 行、§9.7）。結果中的預報與暮光終標為當天取得的快照，預報快照的取得時間見來源證據的 EV-FORECAST；第一次規劃不安排加油（UN-7）（`docs/governance/records/decisions/decision-20261205-r1-disposition.md`） |
| 正式入口的 Snapshot Mode 只用已保存的路線快照 | Snapshot Mode（命令列一律使用）只讀設定檔 `route_snapshots` 指定的資料夾中已有的路線快照，不向路線服務取得新的路線；沒有快照的路線以路線錯誤結束 | 結果標「資料快照」；要取得新的路線，要關閉 Snapshot Mode 改用 `live` 模式（下一列），產品中的實際執行 NOT RUN（`app/mtc_app/texts.py` 的 `TX_CONF_SNAPSHOT_ONLY`；`docs/governance/records/decisions/derivation-spec-conf.md` 的 DD-CONF-9） |
| `live` 模式送出的內容與實際執行（TI-CONF-LIVE-DOC、TI-CONF-LIVE-RUN） | 以 `--config` 啟動正式入口時，Snapshot Mode 的開關預設是關閉的；關閉時按「規劃」會以 `live` 模式送出路線請求。`live` 模式把行程引用的地標與出發錨點的座標（不含名稱或代號）送到 FOSSGIS e.V. 的公開 Valhalla；這些內容離開使用者的電腦。新取得的路線快照存進設定檔指定的資料夾，不進 git，30 天內重複使用 | 出發錨點應該是公開的地標，不要用住家或其他私人地點；按「規劃」之前先確認 Snapshot Mode 的開關（§10）。目前沒有任何 work item 被授權以真實的錨點送出 `live` 請求，產品中的 `live` 執行 NOT RUN（TI-CONF-LIVE-RUN）；之後要送出的 work item 須列出地點與錨點檔的明確路徑，由專題負責人確認（`docs/governance/records/decisions/derivation-spec-conf.md` 的 CL-CONF-18） |
| 修改設定之後要重新啟動正式入口 | 正式入口以 Streamlit 的 `st.cache_resource` 在一個程序內保留同一個設定檔路徑的後端；修改設定檔或它指向的檔之後，執行中的頁面仍使用舊的設定 | 修改設定之後，在終端機按 Ctrl+C 停止，再重新啟動（§10；`app/main.py`；`docs/governance/records/decisions/derivation-spec-conf.md` 的 DD-CONF-15 (1)） |
| 出發油量的顯示（TI-CONF-FUEL-FMT） | 結果的「採用的條件」以整數顯示出發油量（`plan.fmt_pct`），規劃使用輸入的一位小數值；兩者可能差不到 1 個百分點 | 照實揭露；要改顯示格式，須另一個 work item 與 Design Authority 的範圍決定（`docs/governance/records/decisions/derivation-spec-conf.md` 的 TI-CONF-FUEL-FMT） |
| 只有六個地標有錨點（TI-KB-ANCHOR） | 路線解析需要地點的座標（錨點）。錨點檔只有 D-23 的六個公開地標，由 W-LIVE-2（B3 上的紀錄）依授權的明確路徑寫成，不進 git；詞彙表中其餘的道路與地標（RD-01～RD-08、LM-07～LM-11）沒有座標，在產品中以 `routing_unavailable` 結束 | 照實揭露；新增地標的座標查詢沒有執行，需要新的網路授權（`docs/governance/records/decisions/derivation-spec-conf.md` 的 TI-KB-ANCHOR；`docs/governance/records/decisions/decision-20261204-spec-conf-phase-acceptance.md`） |
| E2 的重現以凍結的 commit 為準（TI-KB-E2-VERIFY、TI-ING-E2-VERIFY、TI-CONF-E2-VERIFY） | E2 凍結之後，KB-2、ING、CONF 與 DOC-10 修改了 E2 指紋（EF-6）所涵蓋的程式檔，所以 HEAD（程式基線 `058b19e`）的 EF-6 指紋與凍結清單不同。DOC-10（#91，`3dd8277`）只修改五個模組的說明文字，也使指紋不同。SPEC-KB v1.1 沒有修改 D-39 的凍結檔（`docs/governance/records/audit/issue-96-c1-r1b.md` 的 KB7-AC7） | E2 的重現以凍結的 commit `73a6bfc` 為準（D-39），不寫成在 HEAD 上可以重現（§10；`docs/governance/records/decisions/derivation-spec-conf.md` 的 TI-CONF-E2-VERIFY） |
| 說明的出處只顯示標題與位置（TI-CONF-CITE-DISPLAY） | 結果頁在「出處」下顯示知識庫條目的標題與位置；出處的網址與發布者在知識庫檔中，可由 `doc_id` 對應，畫面不顯示網址或發布者。出處只在 Planner 的說明引用條目時出現；W-LIVE-2 的四次規劃與 W-LIVE-3 的四次規劃在 B3（`9fefbb7`）上都沒有引用；在 B4（DD-KB-7 v1.1）上的 W-LIVE-4 中，正式入口的第二次規劃在「出處」下顯示 `KB-CWA-DUSK` 的標題與位置，第一次規劃沒有出處（§11） | 文件不寫成畫面顯示出處的網址；引用是否足以作為 ⑥ 的證據，由 OC-1 的判定（W-OC1-JUDGE）決定（`docs/governance/records/decisions/decision-20261204-spec-conf-phase-acceptance.md` 的 TI-CONF-CITE-DISPLAY） |
| 第一次規劃不安排加油；行程描述中指定加油不產生計畫（UN-7、Q-PLN-FUEL-1、TI-PLN-BR5-1） | 第一次規劃不安排加油：油量不足時規則 2 判定 FAIL，重新規劃（Algorithm 1 第 18 行）可以在有資料的加油站檢查點加入加油停留；行程描述中指定加油時不產生計畫（`refuel_unsupported`） | 維持 UN-7 與現狀並在此揭露。第一次規劃的加油安排屬 R-1，依專題負責人 2026-12-05 的決定（D-61）提前放掉，這不是完成；取消 UN-7 需要專題負責人的指示（`docs/governance/records/decisions/derivation-oc1-remaining.md` 第 2.3 節；`docs/governance/records/decisions/decision-20261205-r1-disposition.md`） |
| `docs/spec/` 與 `docs/ticket/` 的文字沒有同步（TI-DOC-SPEC-1） | SPEC-001、SPEC-RESOLUTION-001 與 `docs/ticket/` 的文字沒有依之後的 Spec 與實作同步；SPEC-001 沒有宣告 Freeze | 不做，在此揭露；設計與現況以本文件、各 Spec 的 derivation 與 phase acceptance 為準（`docs/governance/records/decisions/derivation-oc1-remaining.md` 第 2.3 節；`docs/governance/records/decisions/decision-20261203-spec-doc-v2-phase-acceptance.md`） |
| Planner 的補充說明可能出現內部欄位名稱（W-LIVE-4 的觀察） | 由語言模型產生的「Planner 的補充說明」可能出現程式內部的欄位名稱，例如 `eta_typ`、`eta_safe`（SPEC-001 的欄位名稱）。W-LIVE-4 的實際執行中觀察到：以程式呼叫後端的三次規劃（S-E1～S-E3），說明都含 `eta_safe`；正式入口的第二次規劃（S-F2），畫面上的說明含 `eta_typ`（§11）。固定模板的說明、規則 1～5 的結果與計畫狀態不受影響；規則 5 不檢查這類識別字，含這些識別字的說明都通過規則 5 而附加 | 本專題沒有修正，在此揭露。理由：12/12 的功能截止（D-39）；EXPLAIN 的共通提示（`src/moto_copilot/planner/llm/prompts.py`）是 E2 的凍結檔；修改知識庫的附加規則（`explain_kb.py`）或介面會使程式不再等於 B4，B4 上的實際執行紀錄就不再適用於交付的程式（`docs/governance/records/decisions/decision-20261205-g-rb.md` 第 2.3 節）。`eta_safe` 是保守估計（`ETA_safe`），不是 P90，也不是任何百分位數 |
| Planner 的說明是否引用知識庫不保證 | 說明是否使用並引用知識庫的條目由語言模型決定。W-LIVE-2（4 次規劃）與 W-LIVE-3（4 次規劃）在 B3（`9fefbb7`）上都沒有引用。W-LIVE-4 在 B4（`058b19e`，DD-KB-7 v1.1）上，以程式呼叫後端的三次規劃都有引用；正式入口的第一次規劃沒有出處（唯一的 UNKNOWN 是規則 4，KB-v1 沒有對應的條目），第二次規劃顯示 `KB-CWA-DUSK`（§11）。W-LIVE-3 的情境與 W-LIVE-4 以程式呼叫後端的三次規劃（兩者逐字相同）刻意把規劃日期選在暮光終表或預報的涵蓋之外，使推薦候選有 KB-v1 有條目的 UNKNOWN 規則，不代表一般行程 | 次數很少，不能據以推論 DD-KB-7 v1.1 是引用的原因，本文件不作因果的陳述。產品保證的只有：被引用的 `doc_id` 必須在該次送出的檢索結果中，否則不附加出處（fail closed，§7） |
| MVP+ 畫面的實際投影尚未確認（AC-9） | MVP+ 是深色主題，狀態標籤、淺色的小字、Validation Matrix 與 Departure Clock 的刻度在投影機上是否看得清楚，沒有確認的紀錄：2026-12-16 的現場報告已完成，但可讀性沒有記錄下來。W-MVP-IMPL 只拍了低對比濾鏡的近似截圖，那不是投影 | 由專題負責人在投影機上確認並留下紀錄（`docs/final/live-demo-script.md` 第 2.1 節的步驟）；確認之前寫「尚未確認」，不以近似截圖代替 |
| 窄螢幕（375 px）只做過 smoke test | 只核對了沒有水平捲動、Mission Input 在 Trip Result 之上、每張圖都載入（W-MVP-IMPL 第 15 節，3/3）；手機上的操作與可讀性沒有驗收 | 報告與示範用寬螢幕；不宣稱手機版已驗收 |
| PG-2 的受限例外：Presentation Module 呼叫 `st.html` | 原本的 PG-2 只允許標準的 Streamlit 元件；MVP+ 允許 `app/mtc_app/visual.py` 一個模組呼叫 `st.html` 畫出 Departure Clock、Daylight Window、Mission Validation 與 Validation Matrix（SPEC-APP v1.1 §14.2）。自訂的 HTML 與 CSS 隨 Streamlit 的版本可能顯示不同；圖形本身沒有鍵盤操作 | 範圍限定在 `visual.py`：不載入外部資源、不含 JavaScript，只呈現既有的結果；同一份規則結果仍以文字的逐條結果列出（Validation & Replanning 分頁）。Streamlit 固定為 1.67.0 |

Future Work（本次列為 Won't 的項目）：279 趟全量與完整地形路網特徵、分位數模型與 conformal 校正、多 Agent 分工、任意地名的自動解析、歷史封路回測與每日資料收集、跨 Session 的騎士記憶、L3 即時串流與語音提醒。

### Conclusion：Contributions 與 Future Work

本小節依 §13.1 的方向寫成：期末報告的貢獻以「確定性工具＋獨立驗證＋獨立 Oracle 評估」陳述，並說明範圍變更。每一項都附依據的紀錄或結果檔；結果的數字見 §11，限制見上方的表。

**範圍變更。** Proposal「主要創新」中的 conformal 校正與多 Agent 架構，在 2026-11-14 的 Scope Reduction 之後不再成立（§13.1）；CR-01 之後的範圍見 §13.5 與 `docs/cr/CR-01-proposal-alignment.md`。以下的貢獻都在縮減後的 MVP 範圍內。

**Contributions**

1. **確定性工具與獨立驗證。** Planner（語言模型）負責理解行程描述、重新規劃與說明；工具的資料由主程式在路線解析之後依固定順序取得，Algorithm 1 第 08 行由 Planner 規劃的工具呼叫沒有實作（D-61，§9.7）；計畫的數值由主程式從工具輸出填入，候選的規則 1～4 判定與排序由確定性程式執行，規則 5 是 Planner 附加文字的最終關卡（§4.1、§4.2、§8）。依據：SPEC-PLN 與 SPEC-VAL 的 phase acceptance（`docs/governance/records/decisions/decision-20261121-spec-pln-phase-acceptance.md`、`docs/governance/records/decisions/decision-20261121-spec-val-phase-acceptance.md`），兩者的驗收範圍是合成資料、腳本化的 Planner、程式閱讀與離線測試。固定模板對規則 5 的結果是論證加有限的執行，不是窮舉驗證（後者第 6 節的 INV-T）。
2. **以騎士自己的 GPX 建立的配速表與保守估計。** 依路段類別估計移動速度，加上停等寬放與安全餘裕；保守估計 `ETA_safe` 是安全餘裕，不是百分位數，沒有涵蓋保證（§6.1）。依據：SPEC-B1 的 phase acceptance（`docs/governance/records/decisions/decision-20261118-spec-b1-phase-acceptance.md`）。E1 Lite 在 2026-11-28 正式執行一次（凍結清單 `FM-20261120-01`）。結果檔的 H1 判定是 `supported`（AP-10：只以 16 趟配速行程的留一趟、移動時間、`C2+C3` 組判定）；這是開發的數字，不是事前預測，保留行程的結果只作描述，不判定 H1。B0 是單一移動速度，不是 Google Maps 或任何導航服務，這個判定不表示個人配速比任何導航服務準確（`experiments/e1_lite/results/final/e1-results.md`；`docs/governance/records/worklog/20261128-e1-run.md`；`docs/governance/records/audit/20261128-e1-run-c1-r1.md`）。
3. **獨立 Oracle 評估（E2）。** E2 以凍結的題目與路線快照比較三組：A1 沒有工具，A2 由語言模型依工具輸出自行決策，A3 是驗證輔助的確定性決策流程；計畫由另外實作的 Oracle 評分。Oracle 獨立的只有程式碼，路線目錄、Profile、凍結資料與策略的定義都和 production 共用（OR-9，§12）。正式 E2 在 2026-12-03 執行一次（凍結清單 `E2FM-20261129-01`，15 題）；主要結果表（13 題真實預報）的判讀照報告的原句是「不支持 H2」。模擬預報的 2 題分開報告，不用來改變 H2 的結論；E2 沒有真實行程題，執行時也沒有知識庫（§12）（`experiments/e2/results/report-E2FM-20261129-01.md`；`docs/governance/records/worklog/20261203-e2-run.md`；`docs/governance/records/audit/20261203-e2-run-c1-r1.md`）。
4. **附出處的說明（SPEC-KB）。** 最小領域知識庫以完全相同的字串做關鍵字檢索，關鍵字由主程式產生；說明只在通過規則 5 而附加時帶出處，引用不在檢索結果中的條目時 fail closed（§7「知識庫與詞彙表（SPEC-KB）」）。依據：`docs/governance/records/decisions/decision-20261204-spec-kb-phase-acceptance.md`。整合的證據使用腳本化的回覆，不是語言模型的行為，也不是 E2 的結果；知識庫深度的缺口 G-1～G-4 見 §12。B4 上的 W-LIVE-4 中，Planner 的說明使用並引用了知識庫的條目（§11）；這是少數幾次的觀察，引用是否出現不保證（§12）。
5. **可接續的歷史 GPX 保存區（SPEC-ING）。** 上傳的歷史 GPX 以位元組或軌跡點的雜湊去重複，行程清單保留既有代號並接續編號，與保留行程或被排除的行程內容相同的檔略過，保留行程的檔不被開啟；Profile 的更新與讀取在不一致時 fail closed（§5「歷史 GPX 保存區（SPEC-ING）」）。依據：`docs/governance/records/decisions/decision-20261203-spec-ing-phase-acceptance.md`；驗收只用合成的 GPX，真實 GPX 上的表現不在其接受範圍內（該 record 第 3 節）。

**Limitations。** 見上方 §12 的表，這裡不重複。

**Future Work。** 本次列為 Won't 的項目見上方「Future Work」一段，照舊保留。以下是這次揭露的缺口，之後可以做，不是已規劃的承諾：

- 補齊知識庫的 G-1～G-3（公路局的山區道路與管制資訊、休息、油量與續航的一般知識）；這需要新的網路授權（D-53）。
- 讓 UNDERSTAND 與 REPLAN 也使用知識庫（DD-KB-8）。
- 認出以不同軌跡點重新匯出的同一趟行程（`derivation-spec-ing.md` 的 DD-ING-2）。
- 刪除已上傳行程的介面（TI-ING-DELETE），以及保存區中途失敗之後的自動恢復（CL-ING-5）。
- 規則 3 支援經過兩個以上縣市的路線（TI-SRC-MULTICOUNTY；`docs/governance/records/decisions/decision-20261129-e2d4-qda.md` 第 3 節）。
- 把 Planner 說明中可能出現的內部欄位名稱（例如 `eta_typ`、`eta_safe`）換成使用者的用語（W-LIVE-4 的觀察，§12；不是 Must）。

產品的實際執行：W-LIVE-2～4 以產品的後端與正式入口實際規劃（都是 Snapshot Mode；推薦候選都是 CONDITIONAL，規則 4 UNKNOWN）。B3（`9fefbb7`）上兩項：W-LIVE-2 四次、W-LIVE-3 四次，說明都沒有引用知識庫；B4 上一項：W-LIVE-4 五次，以程式呼叫後端的三次規劃的說明都有引用，正式入口的兩次規劃中一次顯示出處。紀錄見 §11 的「W-LIVE-2」「W-LIVE-3」「W-LIVE-4」；它們不是 E1 Lite 或 E2 的結果，也不是 OC-1 的判定。之後的 MVP+（`85a5c5a`，CR-02）只改了介面的呈現：寬版的兩區版面，以及把既有的計畫與規則結果畫成 Departure Clock、Daylight Window、Mission Validation 與 Validation Matrix 的 Presentation Module；它不是新的分析能力，也沒有改變上面任何一項貢獻或結果。

## 13. Change Log

| 日期 | 內容 |
| --- | --- |
| 2026-10-31 | 建立 repo 與本文件（Proposal 階段）：需求、架構、資料、方法、演算法、規劃中的程式結構 |
| 2026-10-31 | 依獨立審查同步 Proposal：配速模型改預測移動時間（對數）、P50／P90 抵達時刻、E2 改以獨立 oracle 評分（§4.1、§6）；驗證規則 2、3 與 Algorithm 1 改為 Proposal 的版本（§4.2、§8） |
| 2026-11-11 | 依證據補強同步 Proposal：§1 加入 RETAIL、多 Agent 規劃系統的差異與不宣稱降低事故率；§6、§11 的 E2 加入逐一拿掉模組的消融 |
| 2026-11-14 | **Scope Reduction**：範圍由完整研究系統縮減為 Level 2 Lite 的 Agent-first MVP。全文改寫，詳見 §13.1 |
| 2026-11-14 | **Design Review Fix**：待決事項 PD-1 至 PD-6 定案或定出處理方式；四項設計修正（候選計畫排序、E2 Oracle、油量檢查、E2 指標）；加入 UI/UX Prototype Gate。詳見 §13.2 |
| 2026-11-14 | **M0 決策**：M1 定義為 Pre-Spec Technical Spike；天氣門檻、油量與 LLM 預算的暫行值；PD-6 維持未決，內部目標 12/20；E2 Oracle 規格提前到 M2 啟動。詳見 §13.3 |
| 2026-11-14 | **M0 執行**：最小資料契約 v0.1 寫入 §5（待審查）；LLM 供應商選定 Anthropic，Smoke Test 完成本地驗證與連接程式的離線檢查，真實 API 測試因執行環境沒有憑證而未執行，費用 US$0；Pilot 改用獨立的開發測試案例；M1 Spike 正式接受。詳見 §13.4 |
| 2026-11-14 | **Smoke Test 設定調整與資料契約審查**：至少測試 Haiku 與 Sonnet，Opus 只在兩者都未達標時測試；max_tokens 改為 4096；選型加入開發情境評估（P1–P4）；加入端點檢查與逐次呼叫的費用紀錄；PD-5 期限改為 M2（11/30）。真實 API 測試仍為 NOT RUN，費用 US$0。資料契約 v0.1 審查提出 DC-1 至 DC-10，尚未裁決。GPX 盤點因沒有已匯出的檔案而未進行。詳見 §9.1、§13.4 |
| 2026-11-14 | **資料契約 v0.2（Reviewed / Frozen for M1 Spike）**：DC-1 至 DC-8 全部套用；DC-9 採隱私優先，衍生路段表分成私有版與公開版；DC-10 維持不加權中位數並以 `method` 標示；ETA 輸出新增 `plan_id`；補上檢查點、休息與 ETA 的關聯不變條件。新增 M1 Entry Criteria。Smoke Test 的憑證檢查改為依 SDK 的規則尋找 `ant auth login` 的設定檔位置；真實 API 測試仍為 NOT RUN，費用 US$0。詳見 §5、§9.3、§13.4 |
| 2026-11-14 | **M1 Entry Gate 與專案骨架**：M1 拆成 M1-A（`ingest`）與 M1-B（`routes`、`pace`、ETA）；建立最小專案骨架、資料契約 v0.2 的 Schema 驗證與模擬 fixture，契約測試 68 項通過。這些測試只驗證契約與驗證程式，不是 E1 或 E2 的結果；真實 GPX 尚未提供。詳見 §9.1、§9.3、§10 |
| 2026-11-14 | **M1-A 開始**：收到 21 趟 GPX（放在 `data/bmw/`，已被 git 忽略）；建立 `ingest` 的 Spike 版，對全部行程執行後，私有版與公開版的衍生路段表都通過契約檢查。輸出只存在版控外的 `data/private/`。各行程的 `trip_role` 是暫定值，尚未建立配速表，沒有任何 E1 或 E2 的結果 |
| 2026-11-14 | **M1-B Spike**：依規則指定三條示範路線與保留行程（每條路線日期最新的一趟為 `holdout`），建立 `routes` 與 `pace` 的 Spike 版，產生路線目錄、配速表與 ETA 輸出，全部通過契約檢查。分級門檻取配速行程曲率的三分位數。依 DC-10 以配速行程比較兩種中位數，各類別的差異都在 0.2 km/h 以內，維持不加權。保留行程的騎乘時間沒有被讀取或比較；這不是 E1 或 E2 的結果。輸出只存在版控外的 `data/private/m1b/` |
| 2026-11-14 | **M1 Review**：示範路線定為兩條，原先的第三條不採用（只依配速行程與路線幾何判斷，是平直的高速移動路段）。保留行程與示範路線的幾何對齊已確認：方向一致，涵蓋整條路線；日後 Oracle 只計算相符路段的時間，不拿整趟行程對照。分級門檻、不加權中位數與餘裕係數維持暫定。私有的路線目錄與座標不公開，原始 GPX 與 `data/private/` 確認沒有被 Git 追蹤。測試共 100 項通過，屬於技術驗證紀錄，不是 E1 或 E2 的結果 |
| 2026-11-14 | **行程排除與 E1 前置檢查**：依使用者裁決，原第三條路線的保留行程標記為排除，不進配速表，也不是 E1／E2 的評估資料；排除記錄在版控外的行程清單，資料契約的 `trip_role` 不變。配速表沒有重建。新增正式 E1 Lite 之前的資料範圍檢查（§6.2），尚未執行 |
| 2026-11-14 | **G1 Grill 第 1 輪**：九項決議寫回本文件。期限改稱「最晚抵達終點時間」，一次規劃是一條單向路線；候選排序改為先比狀態、同狀態選最晚的出發時間，並新增排序的測試規格（§8）；計畫的數值由主程式從工具輸出填入，E2 三組的條件寫明（§6.3）；出發油量以百分比輸入；介面採單頁加分頁；中途檢查點在 M2 人工加入。決議的完整紀錄在 `docs/grill/g1-grill-input.md` 第 7 節。沒有新增 Must 範圍 |
| 2026-11-14 | **G1 Grill 第 2 輪**：十四項決議寫回本文件。Algorithm 1 重寫：LLM 的組裝移出候選迴圈，候選的數值、規則判定與排序由確定性程式執行，Planner 保留意圖理解、工具呼叫規劃、重新規劃與說明；候選每 15 分鐘一個，分批評估且不得截斷（§8）。E2 的 A2 由 LLM 依工具輸出自行決策，A3 使用確定性的驗證與排序，兩者共用候選、工具、快照與 Schema（§6.3）。規則 1 在期限已被違反時為 FAIL；規則 3 的範圍改為路線最後 20% 的距離（§4.2）。表單新增最早可出發時間。Plan Schema 的欄位細節留給 Spec。沒有新增 Must 範圍 |
| 2026-11-14 | **G1 Grill 第 3 輪與 Exit Review**：九項決議寫回本文件。重新規劃最多 2 次，沒有實質變化就提前停止；規則 5 成為最終輸出的強制關卡，說明沒通過時重新產生一次，再不行改用固定模板，模板也沒通過就回報輸出驗證錯誤；候選搜尋有獨立的 COMPLETE／INCOMPLETE 狀態（§4.2、§8）。介面的狀態標籤、UNKNOWN 的呈現與無可行解的畫面記在 Grill 文件。Exit Review 六項成立，G1 的狀態是 Ready for User Sign-off。交給 Spec 的 Plan Schema 欄位清單與交給 Prototype 的畫面清單在 `docs/grill/g1-grill-input.md` 第 8、9 節。沒有新增 Must 範圍，工作量估計不變 |
| 2026-11-14 | **G1 簽核**：使用者簽核 G1，狀態為 APPROVED / FROZEN，Grill 結束。無可行解時代表候選的選法定案：先取 FAIL 規則數最少的；都只違反規則 1 時取超過期限最少的，稱「最接近時間限制的候選」；其他情形以最晚的出發時間決勝，稱「代表性失敗候選」；任何 INFEASIBLE 的候選都不是有效的建議（`docs/grill/g1-grill-input.md` 第 7 節）。接著進入 G2 UI/UX Prototype |
| 2026-11-15 | **G2 UI/UX Prototype 完成**：以 `ui-ux-pro-max` Skill 產生 Design System 後取捨；`prototype/index.html` 涵蓋 Trip Planner、Trip Result、Validation & Replanning，以十四個模擬情境呈現 FEASIBLE、CONDITIONAL、INFEASIBLE、UNKNOWN、搜尋未完成、結果過期、Snapshot Mode、輸出驗證錯誤與重新規劃；三份文件在 `docs/ui/`。互動以 Streamlit 1.67.0 的標準元件為限，五項已知差異見 `docs/ui/UI_DESIGN.md` 第 8 節。Must 範圍沒有增加；UI 的工作量風險記為 R19。審查結果是製作者的自我審查，等待 G3 |
| 2026-11-15 | **G3 UI/UX Audit 與修正**（尚未裁決，G3 不視為通過）：以 `ui-ux-pro-max` Skill 的審查準則檢查原型，在 1280 與 375 像素實際開啟量測。修正 5 項 P1（模擬資料標成真實 API、Snapshot Mode 標籤和畫面上的結果矛盾、代表候選的名稱與選法說明不一致、手機寬度下標籤逐字換行、鍵盤選取候選後焦點遺失）與 9 項低風險的 P2。G1 決議與 Must 範圍沒有變更。問題清單、修改前後比較、G2 驗證紀錄的更正與待確認事項見 `docs/ui/G3_AUDIT_REPORT.md` |
| 2026-11-15 | **G3 裁決：APPROVED / FROZEN**。N1–N3 接受現狀（條件與來源證據維持展開、手機上數值卡片直排、表格橫向捲動）；N4 高降雨機率提醒維持琥珀色；N5 正式產品的 API 來源標籤用中性的灰色，實作時處理；N6 本地衍生資料與本地設定檔的來源類型交給 Spec，不得標成 API；N7 接受嚴格的代表候選命名規則。P2-1、P2-5 接受；`prototype/g3-audit-check.js` 保留為測試資產。不再開啟 UI/UX 的重新設計。接著進入 Spec 階段：先產生 Spec 供審查，尚不建立 Tickets，也不開始 Planner、Validator、Streamlit 的正式實作 |
| 2026-11-15 | **Spec 草稿（Draft v0.1，供審查）**：`docs/spec/SPEC-001-plan-schema.md` 把 G1 第 8 節的邏輯欄位清單定成欄位名稱與型別，固定規則的原因代碼與人工確認指引，並把來源證據的型別定為五種（真實 API、資料快照、模擬、本地衍生資料、本地設定檔；依 G3 裁決 N6）。Must 範圍沒有擴張。Spec 自己做的 12 項決定與 8 個待審查的問題列在文件第 10、11 節。尚未凍結；尚未建立 Tickets；Planner、Validator 與 Streamlit 的正式實作尚未開始 |
| 2026-11-15 | **Git 基準點**：本地 commit `9b3af99`（`[Baseline] Freeze Level 2 Lite MVP before CR-01`），分支 `docs-scope-reduction-mvp`，沒有 push。它凍結 CR-01 之前的 Level 2 Lite MVP；之後 CR-01 的修改都以它為比較基準 |
| 2026-11-15 | **CR-01 批准（Proposal Alignment）**：專題負責人批准方向並裁決 D1–D5。目標由 Level 2 Lite 改為對齊 Proposal 的 MVP：自然語言行程描述、路線引擎的實際道路路線、當天來回、歷史 GPX 介面上傳與 Profile 更新；兩條示範路線降為 fixture。精簡項目部分採納：候選完整評估並移除搜尋狀態、規則 5 以固定模板優先、代表候選簡化、候選表格唯讀。規則 3 在來回行程上的範圍（D3）待裁決，期限 12/3。詳見 §13.5 與 `docs/cr/CR-01-proposal-alignment.md` |
| 2026-11-15 | **保留行程規則凍結並套用**：選取規則在任何資料分析之前凍結，只讀每個檔案的起始時間（§6.2）。清單 21 趟，可選 20 趟；保留行程 4 趟，配速行程 16 趟；1 趟維持排除，等專題負責人重新裁決。先前依示範路線指定的 2 趟保留行程作廢，改為配速行程。新的 4 趟保留行程在 M1 Spike 中都當過配速行程，這項污染寫入限制（§12）。保留清單的 SHA-256：`17c33336b06b2fb114b48ae726f1416b6d4c97076776698dddf76689c5c18c02` |
| 2026-11-15 | **CR-01 技術檢查（目前的結果）**：過關條件在執行前寫定；只用 16 趟配速行程，保留行程沒有讀取；這些不是 E1 或 E2 的結果。C1 曲率一致性：**PASS**：4 段有效的路段，兩種幾何的總典型時間相差 +2.30%、+1.54%、+1.53%、−2.10%。兩種幾何先裁到共同範圍（做法在看到結果前寫定）；不裁切時其中一段較短的路段是 +6.49%。只測了山路。C2 整趟誤差：**FAIL**（低曲率路段的 MAPE 20.2%，高於中高曲率路段的 10.2% 加 5 個百分點；整趟平均帶符號誤差 −4.7% 通過；把短停留算進實際時間後是 −19.1%）。C3 LLM 與氣象署：**BLOCKED／NOT RUN**（沒有 Anthropic 憑證，沒有發出任何呼叫，也沒有以模擬結果代替；氣象署授權碼尚未申請）。C4 路線快照：**FAIL（0/5）**：10 段去回程以三種方式檢查都不含國道，但每個回應都帶有警告 208（公開伺服器不允許硬性排除，聲稱忽略 `exclude_highways`）。依事前寫定的備案追加 C4b：改用軟性偏好 `use_highways: 0`，條件同樣在執行前寫定，結果 **PASS（5/5）**，沒有警告、不含國道；10 段的折線與 C4 相同。停等寬放是否由 Should 升為 Must，待裁決（§6.1） |
| 2026-11-15 | **資料契約 v0.3（Draft, CR-01）與本文件的 CR-01 更新**：只改契約 2（`route_id` 與 `checkpoint_id` 的格式放寬、`source_trip_id` 可空、新增 `route_source` 與 `snapshot_id`）；契約 1、3、4 不變；路線快照是契約之外的新檔案。`src/moto_copilot/contracts/` 仍依 v0.2 檢查，透過 Tickets 修改。本文件依 CR-01 第 11–16 節更新，修改的章節列在 §13.5。只修改設計文件：`routing`、Planner、Validator、資料工具、Streamlit 介面都尚未實作，E1 Lite 與 E2 都尚未執行 |
| 2026-11-15 | **CR-01 修改的獨立審查與修正**：CR-01 對設計文件的修改由兩位獨立審查者審查，結論都是修正後可以送專題負責人核准，沒有 Blocker。本文件依 lead 的處置修正。契約 v0.3 的說法更正為「契約 2 的欄位有變更，ID 格式的放寬連帶影響契約 1 與契約 4 的格式檢查」（上一列的「只改契約 2」以此為準）；契約 2 加入 `trip_type` 與檢查點的 `turnaround`（草稿）。來回行程改為一個路線快照、兩個方向；路線快照與路線摘要的欄位、路線模組的確定性規則由 SPEC-001 負責，本文件只寫摘要。另外寫明：路線的採用條件、對語言模型的隱私規則、`trip_id` 的唯一來源、E1 Lite 的「整趟」定義與分析計畫、E2 的題目格式、流程差異與凍結清單、E2 準備工作的里程碑。新增待裁決清單（P-1 至 P-11，附 lead 的建議與期限，都還沒有裁決）與「CR-01 之後與 Proposal 仍有的差異」。只修改設計文件，沒有實作，沒有執行任何實驗。審查原文與處置在 `docs/cr/CR-01-appendix/`（`review_1_post.md`、`review_2_post.md`、`lead_dispositions.md`），摘要見 §13.5 |
| 2026-11-15 | **CR-01 審查處置（Review Disposition）**：專題負責人接受 Scope Restoration，裁決 P-1 至 P-11，另提出五項修正；**SPEC-001 的凍結尚未批准**。本文件同步：路線參數定為 `use_highways: 0` 加每個方向的獨立國道檢查，並記錄可能避開快速公路的限制；停等寬放升為 Must（先修 `ingest` 的假停留、只用配速資料、不和安全餘裕重複計算；需要的契約變更列為提案）；鄉鎮界線採國土測繪中心的資料，在本機對應；保留行程在分析方法與模型設定凍結之後才由隔離的評估腳本使用；路線引擎的時間只在公開地標之間的路段比較；原排除的行程維持排除；正式 E2 最晚 12/8 開始；`ridden_share_pct` 改稱「配速資料中的路線涵蓋比例」；行程描述加上本機輸入保護與限制；目標 GPX 不推定為來回；保留預報時段與時間解析度；E2 的報告區分 A2／A3 的流程差異，自由文字的路線解析另由 Demo 驗收。待裁決清單改為裁決紀錄與尚未解決的 Spec Blockers（§13.5）。只修改設計文件，沒有實作，沒有執行任何實驗 |
| 2026-11-15 | **SPEC-RESOLUTION-001 裁決**：專題負責人裁決 SB-2、SB-8（連同 SB-7）與 SB-9，並批准 E2 最多 3 題使用模擬預報（`docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md` 第 8 節）。本文件同步。停等寬放定案（§6.1）：不到 3 秒的停等事件稱為「疑似 GPS 假停留」，算進移動時間；每個路段類別一個停等比例 `stop_ratio`；`ETA_typ` 與 `ETA_safe` 的算式、不重複計算的四條規則與餘裕係數的規則；`margin_coeff` 隨配速表一起重建；研究凍結的 `research-` 配速表和使用者的 `user-` 配速表分開；附 16 趟配速行程上的試算（預覽，不是 E1 的結果）。資料契約 v0.3（Draft）新增停等寬放的欄位（§5）：契約 1 的 `short_stop_time_s` 與兩個欄位的新定義，契約 3 的 `stop_ratio`、`margin_coeff` 與 `pace_version` 的開頭，契約 4 的 `stop_allow_s` 與新的不變條件；驗證程式仍是 v0.2。路線模組（§4.1、§5）：路線快照不可變，同一個請求 30 天內重用；國道檢查在訊號互相矛盾時不採用，而且不宣稱是獨立的道路權威驗證；起點、終點與途經點的偏移門檻 200 m；預設休息 90／15 分鐘可設定，明確要求而排不進去的休息必須回報；`ridden_share_pct` 是 50 m／300 m 的幾何接近比例；目標 GPX 的來回條件與新的錯誤代碼 `target_gpx_not_round_trip`；ID 的格式；路線快照移除高度。規則 3（§4.2）：來回行程檢查整段回程（方案 A），單向行程維持最後 20%。E1 Lite（§6.2）：兩種比較與基準 B1，「整趟」不是門到門的總歷時。E2（§6.3）：規則 3 的題目、模擬預報、必須報告 Over-refusal Rate、凍結清單記錄快照的雜湊。§12 新增與更新六項限制。只修改設計文件：沒有實作，沒有執行任何實驗，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；SPEC-001 的凍結尚未批准 |
| 2026-11-15 | **SPEC-RESOLUTION-001 聚焦審查後的修正**：兩份聚焦審查（`docs/cr/CR-01-appendix/review_1_resolution.md`、`review_2_resolution.md`）都沒有 Blocker。本文件依 lead 的處置（`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 的 F-1 至 F-27）修正。E2（§6.3）：刪除「方案 A 的代價由 Over-refusal Rate 量出」與「規則 3 題目的預期狀態可以機械算出」的說法；模擬預報的題目不進主要結果；真實行程題的時間定義改用 §6.1 的名稱。E1 Lite（§6.2）：基準 B0 寫定為不加權中位數，加一列對照；H1 以配速行程的留一趟判定；保留行程一次讀取、兩個用途；凍結之前的重建不開啟保留行程的檔案。§6.1：餘裕係數的留一趟程序寫完整；「開發關卡」改稱回歸檢查；凍結清單另記研究用配速表與衍生路段表的 SHA-256。資料契約 v0.3（Draft）（§5）：契約 4 的 `margin_coeff` 下限改為 0.05；契約 3 表頭的 `margin_coeff`、`margin_basis` 與 `pace_version` 的格式標為待核准，和已核准的三個欄位分開。路線模組（§4.1、§5）：雜湊一律用 SHA-256，目標 GPX 的代號加入行程型態；`request_key` 不用詞彙表的版本；Snapshot Mode 也比對檢查方法並先查凍結清單；國道檢查的三種結果與優先順序；偏移檢查涵蓋公路的進入端；目標 GPX 的來回路線在折返點切開；一個檢查點最多一筆休息；涵蓋比例的最短片段改以取樣點數定義。§12 新增一項限制（騎士指定的休息常常排不進去）。§13.5 的 Spec Blockers 表改為現況。O-1 至 O-6 待專題負責人裁決或確認，沒有採用。只修改設計文件：沒有修改程式與測試，沒有執行任何實驗，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；SPEC-001 的凍結尚未批准 |
| 2026-11-15 | **O-1 至 O-6 的裁決**：專題負責人裁決了聚焦審查留下的六項（`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 5 節；CR-01 第 20 節）。本文件同步。O-1（§6.3）：E2 規則 3 的題目分成時間不變題與跨時段題；時間相依的 Oracle 以凍結的輸入與獨立實作的 ETA 算式計算抵達時段，不匯入 production 的 `pace`、Validator 或 Planner；Oracle 以合成案例與人工驗算確認；沒有實作時間相依的 Oracle 時，不得宣稱已驗證跨預報時段的正確對齊。O-2（§4.1、§5、§12）：指定的途經點建立為 `waypoint` 檢查點；騎士明確要求的休息排不進去時，由主程式的兩項確定性檢查判定，不產生計畫，回報新增的第七個路線錯誤代碼 `break_not_placeable`；`adopted_conditions.unplaced_breaks` 與它的固定訊息撤回。錯誤代碼、關鍵詞清單與撤回欄位是依 O-2 的裁決，由 lead 定的做法，待專題負責人確認。O-3（§5、§6.1）：契約 3 表頭的 `margin_coeff`、`margin_basis` 與 `pace_version` 的格式已核准；`pace_version` 是既有的主鍵，沒有新增欄位；契約 4 的表頭保留實際採用的 `margin_coeff`。O-4（§6.3）：模擬預報的題目計入正式的 12–15 題，最多 3 題；定義 `N_total`、`N_weather_real` 與 `N_weather_sim`；H2 的主要指標以 `N_weather_real` 的題目計算，其他結果另外報告；分母少於 5 題的指標標記「證據有限」（5 是 lead 提案的數值）。O-5（§6.3）：新增方案 A 與方案 B 的敏感度分析，分開報告兩個題數，不稱為 Over-refusal Rate；既有的 Over-refusal Rate 與它的定義不變。O-6：四項推導細節沒有批准，維持待專題負責人確認。§12 的一項限制改寫（關鍵詞檢查只能擋下常見的寫法）。§13.5 的 Spec Blockers 表改為裁決後的狀態：SB-2 與 SB-9 是 CLOSED，其餘各項都還沒有關閉。只修改設計文件：沒有實作，沒有修改程式與測試，沒有執行任何實驗，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；SPEC-001 的凍結尚未批准 |
| 2026-11-15 | **第二輪聚焦審查後的處置**：O-1 至 O-6 的裁決同步之後的第二輪聚焦審查（`docs/cr/CR-01-appendix/review_1_resolution_r2.md`、`review_2_resolution_r2.md`）都沒有 Blocker。本文件依 lead 的處置第 6 節（`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 的 G-1 至 G-22）修正。E2（§6.3、§9.2）：時間相依的 Oracle 不讀「題目的出發時間」，改為對各組計畫自己寫的出發時間與題目的候選出發時間判定，輸入和 production 共用、獨立的只有程式碼；必備的題型改為兩種時間不變題；路段對應鄉鎮由獨立的腳本產生，路線目錄加入凍結清單；寫明規則 3 的 Oracle 和「不以 Validator 的規則評分」的關係；H2 只以主要結果表判讀；不計分的跨時段題不是正式題目；敏感度分析的兩個數附分母並分列；題目的執行順序在凍結時固定。§4.2、§12：「過度拒絕會增加」改為「可行的計畫會變少」。§5、§6.1：分級門檻的規則、契約 3 的兩條不變條件、兩種配速表都不改寫（其中兩點是 lead 依 O-3 的「一致的版本管理」寫定，待確認）。§4.1、§5、§8、§12：lead 依 O-2 定的做法（兩項確定性檢查、關鍵詞清單、錯誤代碼 `break_not_placeable`）撤回，只保留 O-2 裁決的三點，做法的修正案等專題負責人裁決；路線錯誤代碼是六個。§4.1、§5：推導細節 2、3、5 的段落加上「O-6 沒有批准」的標示。§12 新增兩項限制，改寫一項。§13.5 的 Spec Blockers 表改寫 SB-2 與 SB-8 的說明：SB-2 與 SB-9 是 CLOSED，其餘各項都還沒有關閉。只修改設計文件：沒有實作，沒有修改程式與測試，沒有執行任何實驗，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；SPEC-001 的凍結尚未批准 |
| 2026-11-15 | **Q-1 至 Q-5 的裁決**：專題負責人裁決了第二輪聚焦審查留下的五項（`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 7 節；CR-01 第 21 節）。本文件同步。Q-1（有條件批准；§4.1、§5、§8、§12）：騎士明確要求的休息由 Planner 先轉成休息需求；主程式在路線解析之前檢查，對應不到時以追問回報，追問之後仍然對應不到時不產生計畫；路線採用之後對到檢查點並計入 ETA；重新規劃不得移除、搬移或縮短；不做關鍵詞猜測，路線錯誤代碼維持六個。規則定義在 SPEC-001 4.1。Q-2（§6.3）：E2 三組的任務說明共用五條規則的自然語言定義，不提供個別題目的 Oracle 答案，也不提供不屬於該組的工具數值。Q-4（§5、§6.1、§12）：Profile 的版本做法已核准，取消待確認的標示。Q-5（§13.5）：凍結之前可以先建立第一批 Scoped Tickets，只限 `ingest`、契約 1／3／4、`pace` 與規則 3 的確定性測試；除了這一批之外，凍結之前不建立其他 Tickets。Q-3：沒有批准，七項推導細節的完整原文在 `docs/cr/CR-01-appendix/q3_derived_details.md`。§13.5 的 Spec Blockers 表改為裁決後的狀態：只有 SB-2 與 SB-9 是 CLOSED。只修改設計文件：沒有實作，沒有修改程式與測試，沒有執行任何實驗，沒有讀取保留行程，沒有進行第三輪審查；C3 仍是 BLOCKED／NOT RUN；SPEC-001 的凍結尚未批准，完整的 Spec Freeze 沒有宣告 |
| 2026-11-15 | **第一批 Scoped Tickets 與 CR-01 的 UI Gate**：依 Q-5 的裁決，在 GitHub 建立第一批五張 Scoped Tickets（#7 至 #11：契約 1／3／4、`ingest`、配速表、ETA、規則 3 的範圍判定），都是後端工作，索引在 `docs/ticket/BATCH-1-scoped-tickets.md`。專題負責人裁決 CR-01 的介面策略：HTML 原型保留為 G3 Frozen Baseline，不修改也不重審；第一張 Streamlit 的 Ticket 先做 Mock-data Skeleton，經專題負責人檢視並通過 UI Delta Review 之後，才開始正式的介面與後端整合（§9.3、§9.6）。這一輪沒有開始 Skeleton 或任何實作，沒有 commit |
| 2026-11-15 | **Q-3 七項的裁決**：專題負責人逐項裁決了 Q-3 的七項（`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 8 節；CR-01 第 23 節）。本文件同步（§4.1、§5、§6.3、§8、§12、§13.5）。第 1 項（有條件批准）：ID 的格式接受；快照代號取自正規化後的內容，雜湊不含 `snapshot_id` 與各方向的取得時間；內容完全相同就重用既有的檔案，內容不同才建立新的快照，不覆寫；經緯度正規化為小數六位；已保存的結果繼續指向原來的快照。第 2 項（修改）：目標 GPX 只有明確去回同路時自動取最遠點為折返點；有歧義時騎士可以指定折返位置（距起點的公里數），無法確認時回報 `target_gpx_not_round_trip`。第 3 項（部分批准）：休息需求多一個方向；來回行程途經點的休息方向不明時放進既有的那一次追問；先前一律排在去程的做法作廢；路線錯誤代碼維持六個。第 4 項（批准）：`via_offset_m` 與 200 m 的門檻，另加途經點順序的檢查。第 5 項（有條件批准）：`request_key` 用地標代號加座標定義的 SHA-256 指紋，取前 16 碼。第 6 項（修改）：Snapshot Mode 分成一般模式與嚴格模式；指定了凍結清單時只用清單指定的快照並核對雜湊，不存在或不符就停止，不回退。第 7 項（批准）：路線快照沒有高度欄位。標示「lead 寫定」的內容見 SPEC-001。§12 新增兩項限制。§13.5 的 Spec Blockers 表改為裁決後的狀態：SB-1、SB-2 與 SB-9 是 CLOSED，SB-7 與 SB-8 是 PENDING。只修改設計文件：沒有實作，沒有修改程式與測試，沒有執行任何實驗，沒有讀取保留行程，沒有重跑審查；C3 仍是 BLOCKED／NOT RUN；SPEC-001 的凍結尚未批准，完整的 Spec Freeze 沒有宣告 |
| 2026-11-15 | **Q-3 後續九項的裁決**：專題負責人裁決了 Q-3 七項之後留下的九個小規則（A、B1–B3、C1–C5）與兩件附帶的事（`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 9 節；CR-01 第 24 節）。本文件同步（§4.1、§5、§8、§12、§13.5）。A：目標 GPX 的 `RG-` 代號含實際採用的折返位置。B1：去回同路的 50 m／100 m／90% 是自動辨識的保守啟發式門檻，沒有以真實資料驗證過，只以合成資料測試。B2：折返位置以距起點的公里數輸入，先由 CLI 支援；介面上選填的欄位是 Should，不是第一張 Streamlit Ticket 的 Must。B3：騎士指定的合法折返位置優先於自動判定。C1：檢查點依行經的順序編號，同一個位置加油站在前；`waypoint` 不當作加油站，也不列入 FuelPlan。C2：規劃請求新增 `rest_policy`，區分整趟不安排休息與取消個別的休息需求。C3：重新規劃可以調整系統安排的加油停留，騎士指定的必須保留。C4：行程型態與休息方向在同一輪追問。C5：嚴格模式在凍結清單沒有對應的項目時停止，不回退。附帶的兩件事：超過 30 天後重複查詢路線引擎是 MVP 的已知限制；Profile 更新後既有的路線要重新分類，列為 `routes` 整合的驗收條件（RI-1 至 RI-3），不擴張第一批 Scoped Tickets。§12 更新兩項限制、新增一項。§13.5 的 Spec Blockers 表改為裁決後的狀態：SB-1、SB-2、SB-7、SB-8 與 SB-9 是 CLOSED。只修改設計文件：沒有實作，沒有修改程式與測試，沒有執行任何實驗，沒有讀取保留行程，沒有重跑審查；C3 仍是 BLOCKED／NOT RUN；SPEC-001 的凍結尚未批准，完整的 Spec Freeze 沒有宣告 |
| 2026-11-15 | **UI-0 決策對照表的確認**：專題負責人確認 UI-0（第一張 Streamlit 的 Ticket，Mock-data Skeleton）需要的 22 項固定文字與操作流程：17 項照原文，5 項修正後批准（門牌偵測收窄並寫入驗收案例、Profile 的隱私說明、去回里程差的提示、`routing_unavailable` 的訊息、休息策略的顯示）。已同步到 SPEC-001 第 5.5、7.12 節與 `docs/ui/UI_CR01_DELTA.md`。UI-0 的畫面規格視為已確認，可以依 11/24–11/27 的安排建立 Ticket；這不代表 SB-6、SB-10 或 SPEC-001 已經關閉。只修改文件，沒有開始介面的實作 |
| 2026-11-26 | **G-DOC DOC-1（Issue #43）：現況同步與實作對應**（SPEC-DOC v1，`docs/governance/records/decisions/derivation-spec-doc.md`）。依程式基線 `9cc4773` 與既有紀錄更新狀態陳述：檔首新增現況區塊，原本的三段標為 2026-11-15 的歷史紀錄；§2、§4.1、§4.2、§5、§6、§7 的狀態陳述（已實作的部分標「以合成資料測試」，未實作、BLOCKED、NOT RUN 的照實標示）；§5 的隱私說明改為「不進版控，也不送到第三方」；§5、§6.1 補上已實作的細節（`category_scheme` 的格式、加油站投影的 FP-2～FP-5、DD-R1-1、CL-R1-13、14、17、18、20、22、26、27）；§6.1、§6.2 記錄 E1 凍結前的 G-REG、AQ-1 與 E1 的凍結（`FM-20261120-01`）；§9.1 的位置依程式基線，技術選擇與 PD-5 改為 `claude-sonnet-5-5`，預算補上 C3 的估計花費（估計，不是帳單）；§9.2 的 `app` 列依 DD-APP-3；§9.3、§9.4 加上指向 §9.7 的說明；新增 §9.7 實作現況與未完成項目。需求、規則定義、算式、Algorithm 1、架構圖、§9.3／§9.4 的計畫與 §13.1～§13.5 沒有修改。沒有修改程式與測試，沒有執行任何實驗或 API 呼叫；E1 Lite 與 E2 仍是 NOT RUN |
| 2026-11-26 | **G-DOC DOC-2（Issue #44）：Architecture、Flowchart、Pseudocode 與實作的對照**（SPEC-DOC v1，`docs/governance/records/decisions/derivation-spec-doc.md`）。依程式基線 `9cc4773` 寫出設計與實作的對照，架構圖與 Algorithm 1 的程式碼區塊都沒有修改。§3：「路線解析與 Profile 管理」的狀態改為現況；新增 ①～⑧ 與架構圖元件的實作對照表；以課程架構圖 ①～⑩ 與本文件 ①～⑧ 的對照表取代原本「在期末文件補上」的一句；新增 §3.1 Flowchart（由 Algorithm 1 推得，每個節點標行號；Mermaid 的實際顯示 NOT VERIFIED）。§4.3：新增課程 Workflow 各步驟的現況。§8：新增 Algorithm 1 行號與實作的對照表（第 08 行是分階段實作、尚未實作；LLM 步驟在產品中的真實呼叫 BLOCKED）；排序與候選搜尋的測試規格前的狀態句改為現況；Proposal 流程圖一句指向 §3.1。逐列的依據在 `docs/governance/records/worklog/issue-44.md` |
| 2026-11-26 | **G-DOC DOC-3（Issue #45）：Results 與 Limitations**（SPEC-DOC v1，`docs/governance/records/decisions/derivation-spec-doc.md`，含 §14 的 CL-DOC-4）。§11：E1 Lite 列改為程式與分析計畫已凍結（`FM-20261120-01`）、正式執行 NOT RUN；E2 列改為尚未實作、NOT RUN；E3、E4 列不變；新增「技術檢查（不是 E1 Lite／E2 的結果）」表（C1、C2、C3、C4、C4b、凍結前的 G-REG 與 AQ-1），文字與數字逐字取自紀錄。§12：依紀錄更新既有列的現況（停等寬放已實作（以合成資料測試）、G-REG 的結果、`research-01` 的建立、重新分類、詞彙表、折返位置、加油站資料），限制都沒有刪除；新增輸入保護的完整限制、規則 5 的 L1～L9 與 INV-T、沿線加油站的 FP-5／FP-7、曲率分類、`ridden_share_pct` 的 CL-RTE-2、內容去重複、起點加油站與折線長度、R2-31-01、`landmarks: null`、AQ-1、保留行程封存的 fsync、示範入口的出發油量欄位與回覆追問後的焦點、傳輸層的環境變數、只在 Windows／Python 3.11.2 執行過。另依 CL-DOC-4 修改兩處：§4.2 規則 2 第 1 項在「沒有提供時 Planner 追問」之後加上現況註記（缺出發油量時由表單的檢查擋下，原句保留）；§4.3 的 Plan 列改為與 Algorithm 1 第 05、08 行一致。Future Work 一行沒有修改。沒有修改程式與測試，沒有執行任何實驗或 API 呼叫；E1 Lite 與 E2 仍是 NOT RUN。逐列的依據在 `docs/governance/records/worklog/issue-45.md` |
| 2026-11-27 | **G-DOC DOC-4（Issue #46）：README 與 How to Run**（SPEC-DOC v1，`docs/governance/records/decisions/derivation-spec-doc.md`，含 §14 的 CL-DOC-6）。`README.md` 全文改寫為專題介紹、目前狀態（摘要並指向 §9.7）、文件（保留 Proposal 的 PDF、PPTX 與影片連結）、安裝、執行、Demo（示範是合成資料與腳本化的 Planner，不是實際執行）、資料與隱私、AI 使用；刪除與現況及已接受的 Scope Reduction 不一致的說法（TI-APP-DOC-1、R-43-DOC4-1），Proposal 階段的架構圖不再嵌入。§10 改為「已驗證的步驟」（2026-11-27 在全新的 checkout 與全新的虛擬環境中照文字執行過）與「需要授權、本次沒有執行」兩個小節；只在 Windows、Python 3.11.2 執行過，其他環境 NOT VERIFIED。另依 CL-DOC-6 修改四處：§4.2 規則 5 列的定義、§4.1 的「先由 CLI 支援」與 §5 的「先由 CLI 指定」之後各加現況註記（原句保留），§9.7 第二表新增「目標 GPX 的折返位置輸入」一列（W-TGPX-TURN）。逐處的依據與執行紀錄在 `docs/governance/records/worklog/issue-46.md`。沒有修改程式與測試，沒有執行任何實驗或 API 呼叫；E1 Lite 與 E2 仍是 NOT RUN |
| 2026-11-28 | **W-DOC-FINAL DOC-5（Issue #72）：Results 與 Limitations**（SPEC-DOC v2，`docs/governance/records/decisions/derivation-spec-doc.md` 第 15 節）。§11：E1 Lite 列改為已正式執行（2026-11-28，`FM-20261120-01`、`E1-AP-v1`），新增「E1 Lite 的結果」：配速行程的留一趟（開發的數字）與保留行程（描述性）分開列，數字逐字取自 `experiments/e1_lite/results/pace_only/e1-results.md` 與 `experiments/e1_lite/results/final/e1-results.md`，少於 3 趟的格只列趟數，H1 照結果檔記為 `supported`，路線引擎欄未比較（`landmarks: null`）；E2 列維持 NOT RUN，加註第一階段的凍結紀錄，沒有 E2 的數字；技術檢查的表不變。§12：新增六列（E1 Lite 結果的使用範圍、路線長度與圖資日期的說法 TI-S2-ROUTE-WORDING、規則 3 可判定的預報期間 TI-SRC-HORIZON、路段對應鄉鎮的參數沒有驗證、鄉鎮代號只在南投縣核對、E2 的模擬天氣情境 CL-S2-10）；更新六列既有列的現況（保留行程不是完全沒被看過、配速行程的留一趟、抵達時間偏樂觀、路線引擎、保留行程封存、真實的來回行程）；沒有刪除任何列，Future Work 一行不變 |
| 2026-11-28 | **W-DOC-FINAL DOC-6（Issue #73）：現況、實作對應、How to Run 與 README**（SPEC-DOC v2，`docs/governance/records/decisions/derivation-spec-doc.md` 第 15 節）。依程式基線 `b4ed9c6` 與 Run 7 的紀錄更新狀態陳述：檔首新增 2026-11-28 的現況區塊，2026-11-26 的區塊逐字保留並標為歷史；§4.1、§4.2、§5、§6.1～§6.3、§7 的現況句改寫（`sources`、`routes.towns`、`planner.weather`、`planner.rule3_provider` 已實作（以合成資料測試）、規則 3 的產品判定不再是 BLOCKED 但只接到 E2、氣象署的結構探測、加油站快照、鄉鎮界線、E1 Lite 已正式執行、E2 第一階段凍結）；§9.1、§9.2 加入新模組與 `experiments/e2`、`e2_data`、`cwa_probe`、`pln_live`（範圍欄不改）；§9.5、§9.6 的狀態；§9.7 的兩張表以 `b4ed9c6` 重寫；§10 分成已驗證（2026-11-28 實際執行）、需要網路、需要授權三部分；`README.md` 的目前狀態、How to Run 與資料來源。專題負責人的決定以加句呈現，原文不改：D-1、D-2（§9.1 的預算）、D-4、D-10、D-11、D-16（§6.2）、D-5（§7）、D-6（§6.2、§6.3）、D-7、D-9（§6.3）、D-3、D-14（§5、§9.1）、D-12、D-13、D-15、D-17、D-18、D-20～D-26（§9.7、§10）；來源與逐句的依據在 `docs/governance/records/worklog/issue-73.md` |
| 2026-11-28 | **W-DOC-FINAL DOC-7（Issue #74）：Architecture、Flowchart、Pseudocode 與實作的對照**（SPEC-DOC v2，`docs/governance/records/decisions/derivation-spec-doc.md` 第 15 節）。依程式基線 `2141ab4`（程式與 `b4ed9c6` 相同）更新對照，§3 的兩個 Mermaid 區塊與 §8 的 Algorithm 1 程式碼區塊都沒有修改，與實作不一致的地方寫在說明中。§3：「路線解析與 Profile 管理」的現況句；①～⑧ 與架構圖元件的對照表中 `PL`、`VA`、④、`T0`～`T4`、⑥、⑦、⑧ 的實作、狀態與說明（`sources` 的 `cwa`、`forecast`、`dusk`、`stations`、`road_events`，`routes.towns`、`routes.boundary_import`，`planner.weather`、`planner.rule3_provider` 已實作（以合成資料測試），規則 3 的產品判定只接到 E2 的程式，LLM 步驟在產品中的真實呼叫由 BLOCKED 改為 NOT RUN 並記錄 W-PLN-LIVE-1 的技術檢查，E1 Lite 已正式執行，介面不顯示逐段的降雨機率）；新增「新模組在架構中的位置」（含 `experiments/e2/`、`experiments/e2_data/`）；§3.1 圖下的狀態句。§4.3：課程 Workflow 各步驟的現況。§8：Algorithm 1 對照表的前言與 Input／Output、第 01、03、08、09～15、18、23、26 行（第 08 行的工具已實作而 PLANNER_ACQUIRE 仍未實作、工具輸出由呼叫者注入；E2 的 A1、A2 已實作、A3 以主程式執行，Pilot 與正式 E2 NOT RUN）；測試規格前的狀態句。逐列的依據在 `docs/governance/records/worklog/issue-74.md` |
| 2026-12-03 | **W-DOC-FINAL DOC-8（Issue #75）：E2 的結果與限制、§9.7 的最後同步**（SPEC-DOC v2 第二部分，`docs/governance/records/decisions/derivation-spec-doc.md` 第 16 節，含 CL-DOC-8）。檔首新增 2026-12-03 的現況區塊（程式基線 `d5f157b`，`.py` 與 `b4ed9c6` 相同），2026-11-28 的區塊逐字保留並標為歷史。§6.3：現況句改為第二階段凍結（`E2FM-20261129-01`）、Pilot（執行前的通過條件成立，不是 E2 的結果）與正式 E2 已執行；依 CL-DOC-8 在敏感度分析的段落句尾之後加一句（原句不改）；Pilot 的現況子句。§9.2：`experiments/e2_data` 與 `experiments/pln_live` 兩列補上非 `src/` 的匯入（R1-73-02）。§9.7：以 `d5f157b` 重寫兩張表（E2 的真實預報、題庫、第二階段凍結、Pilot、正式 E2、出處、支出的累計 US$2.780174（估計）；移除已完成的 E2 項目，新增 TI-SRC-MULTICOUNTY、TI-RTE-THROTTLE、TI-CWA-LIMIT 等列），前言的欄名改正（R1-73-01）並寫明介面不顯示逐段的降雨機率。§11：E2 列改為已正式執行，新增「E2 的結果」：主要結果表（N＝13）、全部題目表（N＝15）、模擬預報題表（Q11、Q12）與敏感度分析表逐字取自 `experiments/e2/results/report-E2FM-20261129-01.md`，H2 照報告的原句「不支持 H2」，三個計數取自 `notes-E2FM-20261129-01.md`，S-2 附 CL-DOC-8 的說明，Pilot 不是結果，E2 的資料出處。§12：新增十四列（OR-9、VP-D1、NC-D1～NC-D6、A2／A3 的流程差異、事前寫定的設定、RT-D1、知識庫、沒有暮光終不可用與營業時間不明的題、TI-SRC-MULTICOUNTY、12/1 的真實預報、方案 A／B 的敏感度分析沒有資訊、路線請求的頻率與 User-Agent、TI-CWA-LIMIT、OpenStreetMap 的出處），更新八列既有列的現況；沒有刪除任何列。逐處的依據在 `docs/governance/records/worklog/issue-75.md` |
| 2026-12-03 | **W-DOC-FINAL DOC-9（Issue #76）：SPEC-DOC v2 SIA 的修正——各節的現況同步到 2026-12-03**（SPEC-DOC v2，`docs/governance/records/decisions/derivation-spec-doc.md` 第 16 節的 CL-DOC-10；SIA `docs/governance/records/audit/spec-SPEC-DOC-v2-c1-r1.md` 的 SIA-SDOC2-01、-02）。DOC-5～DOC-7 在 2026-11-28 寫的狀態陳述改為 `現況（2026-12-03）`：§3（`PL`、④、`T2`、⑥ 列，新模組的 `experiments/e2/`、`experiments/e2_data/`）、§3.1 圖下的說明、§4.1、§4.2、§4.3 的現況、§5（氣象署預報與路況事件情境檔兩列、表下的現況）、§7、§8（對照表的前言、第 01、18、23 行、測試規格前的現況）、§9.1（Planner 與 E2 列、氣象署探測列、LLM API 預算的已使用金額）、§9.5、§9.6 的 Issue 範圍、§10「已驗證的步驟」的再執行日期、§12 鄉鎮代號列：E2 的 Pilot 與正式執行已執行、W-E2-WX 已取得、E2 的情境檔已建立、真實 API 與網路的使用逐項列出 work item（都不是產品介面中的請求）、API 支出的累計估計 US$2.780174（估計，不是帳單）；§3 ⑥、§7 等描述 E2 範圍的地方加上 D-31（只用 R1～R3）與 D-36。另補 DOC-8 那一列沒有列的內容：`12aff6d` 依 CL-DOC-9 更正 §6.3 加的一句、§12 的敏感度列與 §11 的 Q12 說明，更新 §10 的 E2 列為已正式執行，並在 §9.7 與 §12 引用 D-36（AQ-E2-3 的回答 (A)，在正式 E2 執行之後才記錄）。保留的文字（Mermaid、Algorithm 1、需求文字、規則定義、§6.1～§6.3 的設計與驗收標準、§9.3、§9.4、§13.1～§13.5）沒有修改；逐處的依據在 `docs/governance/records/worklog/issue-76.md` |
| 2026-12-04 | **W-DOC-FINAL DOC-11（Issue #92）：SPEC-KB、SPEC-ING 的內容、限制與 Conclusion**（SPEC-DOC v3，`docs/governance/records/decisions/derivation-spec-doc-v3.md` 第 5.2、5.4、5.5、6.2 節）。依已 phase accept 的 SPEC-KB（`docs/governance/records/decisions/decision-20261204-spec-kb-phase-acceptance.md`，`fc1edc8`）與 SPEC-ING（`docs/governance/records/decisions/decision-20261203-spec-ing-phase-acceptance.md`，`7270d48`）新增：§5 的小節「歷史 GPX 保存區（SPEC-ING）」；§7 的小節「知識庫與詞彙表（SPEC-KB）」（§7 既有的文字沒有修改）；§12 表尾 8 列（CL-ING-5 的已知限制與手動處理、留下的 `store.lock`、時鐘倒退、TI-ING-DELETE、去重複的範圍與 CL-B1-11 第 4 項的殘餘、TI-KB-DEPTH 的 G-1～G-4、維基百科的出處、台21 的別名）；§12 之後的小節「Conclusion：Contributions 與 Future Work」（既有的 Future Work 一行留在原位）。依 DD-DOC3-3 不寫狀態陳述；各節的狀態與 §9.7 由 DOC-13 同步 |
| 2026-12-05 | **W-DOC-FINAL DOC-13（Issue #94）：現況同步、對照、How to Run、Results 與其餘限制**（SPEC-DOC v3，`docs/governance/records/decisions/derivation-spec-doc-v3.md` 第 5、6.4 節）。依程式基線 B3（`9fefbb7`）與 Run 7 的紀錄更新狀態陳述，現況一律標「現況（2026-12-05，程式基線 `9fefbb7`）」。檔首新增 2026-12-05 的現況區塊，2026-12-03 的區塊逐字保留並標為歷史。§2、§3、§4、§5、§6、§7、§8、§9 的狀態陳述與 ①～⑧、架構圖、Algorithm 1 第 01～26 行的對照改為 B3：正式入口以設定檔規劃（SPEC-CONF）、知識庫與詞彙表（SPEC-KB）、歷史 GPX 保存區（SPEC-ING）、命令列的折返位置（CONF-6）、`live` 模式與節流（CONF-7）。R-1 依專題負責人 2026-12-05 的決定（D-61）提前放掉：Algorithm 1 第 08 行由 Planner 規劃的工具呼叫、產品中預報與暮光終的即時取得、第一次規劃的加油安排寫成沒有實作、不是完成（§2.4、§3、§3.1、§4.1、§8、§9.7、§12；`docs/governance/records/decisions/decision-20261205-r1-disposition.md`）。§9.7 全部改寫。§10 依 2026-12-05 在 `9fefbb7` 的全新 checkout 與 `.venv` 上實際執行的結果改寫（pytest 17377 passed），新增 `--config` 的設定檔、命令列與結束代碼、`.env` 的變數名稱。§11 新增 W-LIVE-2（Snapshot Mode 的四次規劃；不是 E1 Lite 或 E2 的結果）。§12 更新既有的列並新增 R-1、Snapshot Mode、`live` 模式（TI-CONF-LIVE-DOC、TI-CONF-LIVE-RUN）、重新啟動、出發油量的顯示、錨點、E2 的重現、出處顯示、第一次規劃的加油（UN-7）與 `docs/spec/` 的同步（TI-DOC-SPEC-1）的列；Conclusion 更正 Contribution 1 中與 B3 不符的「規劃工具呼叫」（DD-DOC3-4），末尾加一句指向 §11 的 W-LIVE-2。§3 與 §3.1 的 Mermaid、Algorithm 1 的程式碼區塊、§13.1～§13.5 與本表既有的列都沒有修改（`docs/governance/records/worklog/issue-94.md`） |
| 2026-12-05 | **DOC-14（Issue #97）：以程式基線 B4 同步**（SPEC-DOC v3.1，`docs/governance/records/decisions/derivation-ti-j-doc.md` 第 5、6 節）。現況一律標「現況（2026-12-05，程式基線 `058b19e`）」（B4，G-RB）；檔首新增 B4 的現況區塊，B3 的區塊標為歷史並逐字保留。在 B3 上執行或核對過的事實（W-LIVE-2、W-LIVE-3、issue-93／issue-94 的執行）保留 `9fefbb7` 並寫明是 B3 上的紀錄。§3、§8 對照表的表頭改為 B4，函式在 `058b19e` 上以 `git grep` 重新核對。§7 新增 DD-KB-7 v1.1（SPEC-KB v1.1）。§9.7 以 B4 更新：新增 W-LIVE-3、W-LIVE-4、W-AB12-B4 的列，W-LIVE-2 標為已被取代（TI-LIVE2-SUPERSEDED），支出改為估計 US$6.629282，OC-1 的狀態句改為只指向 W-OC1-JUDGE 與 G-RB 的紀錄。§10 引用 W-AB12-B4（pytest `17382 passed`）與 W-LIVE-4 的 `--config` 執行，指令字串沒有修改。§11 新增 W-LIVE-3、W-LIVE-4 的小節，W-LIVE-2 小節的條列之前加一行註記。§12 更新 E2 的重現與出處顯示的列，新增內部欄位名稱與引用不保證兩列；Conclusion 新增一句 Contribution 4 的事實與一項 Future Work，末尾的句子改為指向 W-LIVE-2～4。§3 與 §3.1 的 Mermaid、Algorithm 1 的程式碼區塊、§11 的 E1 Lite 與 E2 小節、§13.1～§13.5 與本表既有的列都沒有修改（`docs/governance/records/worklog/issue-97.md`） |
| 2026-12-13 | **CR-02 MVP+ Wide（PR #102，merge commit `85a5c5a`）**：介面的呈現層改為寬版的兩區版面（左側 Mission Input、右側 Trip Result）與 Ridgeline 深色主題，新增 Presentation Module `app/mtc_app/visual.py`（Departure Clock、Daylight Window、Mission Validation、Validation Matrix；Validation Matrix 取代 FAIL 統計表）。SPEC-APP v1.1（`docs/governance/records/decisions/derivation-spec-app.md` 第 14 節）定下 PG-2 的受限例外：`app/` 中只有 `visual.py` 呼叫 `st.html`。B4 Freeze 的限定例外由 `docs/governance/records/decisions/derivation-mvp-plus-impl.md` 第 2.2 節定義；`src/`、`pyproject.toml` 與 B4 相同，Backend、Agent、Validation、Data Model 與實驗結果沒有修改。紀錄：`docs/governance/records/worklog/20261212-mvp-impl.md`（G-2 `17538 passed`，不是全新 checkout）；acceptor 的決定 D-73、D-76。`docs/ui/UI_CR01_DELTA.md` 第 15.8 節「產品程式還沒有修改」是提案當時的陳述，實作的事實由本列與 SPEC-APP v1.1 承載 |
| 2026-12-13 | **W-MVP-HANDOVER（TI-MVP-HANDOVER）：交付物同步到 `85a5c5a`**（`docs/governance/records/decisions/derivation-mvp-handover.md`）。檔首新增「現況（2026-12-13，程式基線 `85a5c5a`）」區塊，B4 的區塊逐字保留並標為歷史；§3 的 ⑧ 與實作對照、§3.1 圖下的說明、§4.3、§8 對照表的介面列、§9.1 與 §9.2 的 app 列、§9.5、§9.7、§10 的狀態句改為 `85a5c5a` 的現況，在 B4 上執行的事實加上 B4 的限定；§12 新增三列（AC-9 的實際投影尚未確認、375 px 只做過 smoke test、PG-2 的受限例外）；Conclusion 補一句 MVP+ 只改呈現層。Mermaid、Algorithm 1 的程式碼區塊、需求與範圍、§6、§11 的數字、§10 的指令字串、§13.1～§13.5 與本表既有的列都沒有修改（`docs/governance/records/worklog/20261213-mvp-handover.md`） |
| 2026-12-18 | **W-FINAL-DOCS（D-120）：交付現況同步**（`docs/governance/records/worklog/20261218-final-docs.md`）。檔首新增「更新（2026-12-18）」；寫入公開的 demo site（<https://moto-touring-copilot.streamlit.app/>，示範入口，模擬；D-119）、2026-12-16 現場報告已完成、21 頁的繳交版簡報（D-116、D-118）與正式入口的表單預填參數 `--default-*`（D-95、D-96），修改的位置是 §5 的保存區隱私句、§9.5、§9.7、§10 與 §12 的 AC-9 列。§2.3 Scope Matrix 的 Won't 欄「五個獨立 LLM Agent」改為「Proposal 的五個 Agent 分工架構」：Proposal 的驗證 Agent 用寫死的規則檢查計畫，不靠語言模型（`docs/proposal/source/slides.md`），原本的寫法不準確；範圍沒有改變。Mermaid、Algorithm 1 的程式碼區塊、§6、§11、指令區塊、實驗的數字與結論、本表既有的列都沒有修改 |
| 2026-12-21 | **W-GROUP-11（D-132）：組別改為第 11 組**（`docs/governance/records/worklog/20261221-group-11.md`）。繳交版簡報、專案解析、資訊圖表與期末影片另產生第 11 組的版本，放在 `docs/final/group-11/`；新影片是 https://youtu.be/F8GDL20GJps（10 分 38 秒）。除組別與影片資訊外內容與原版相同，影片旁白另刪去一句過時的說法；原檔與原影片 https://youtu.be/HSCrkiSuj-M 保留。本文件只改檔首的「更新」與 §9.5 的檔案位置和影片連結；設計、程式與實驗結果沒有修改 |

### 13.1 Scope Reduction 紀錄（2026-11-14）

**原因。** 距第 16 週報告約 5 週，完整設計估計約 33 人日，幾乎沒有餘裕。縮減後的 Must 範圍估計 18.5–23 人日，並把專題收斂到一個核心研究問題（§1）。本次只修改設計文件，沒有實作任何程式。

**本文件的實際修改。**

| 章節 | 修改 |
| --- | --- |
| 開頭、§1 | 狀態改為實作前；加入核心研究問題；說明與 Proposal 不一致時以本文件為準 |
| §2 | FR1–FR8 加上範圍與差異欄；NFR4 改為 UNKNOWN 處理；新增 NFR5；新增 Scope Matrix；Level 改為 L2 Lite |
| §3 | 新增 MVP 架構圖（Mermaid）；原圖保留供對照；新增四條設計原則 |
| §4 | 五個 Agent 改為 Planner＋工具＋Validator；驗證規則改為三值並定義計畫狀態 |
| §5 | 每個資料來源標示 MVP 範圍；新增路線目錄與路況情境檔 |
| §6 | 改為配速表與安全餘裕；新增 E1 Lite 與 E2 的設計與驗收標準 |
| §8 | Algorithm 1 改寫為 MVP 版本，列出與 Proposal 的差異 |
| §9 | 模組對應改版；新增模組依賴、里程碑、工作量估計、期末必繳項目 |
| §11、§12 | 實驗處置表；限制依 MVP 重寫；新增 Future Work |

**與 Proposal 的差異。**

| 項目 | Proposal 的承諾 | MVP | 理由 |
| --- | --- | --- | --- |
| Agent 架構 | 五個 Agent（規劃、配速、天氣、路況與補給、驗證） | 單一 Planner LLM＋確定性工具＋Validator | 配速、天氣、補給的工作本來就是確定性計算，不需要各自的 LLM；規劃與驗證分離的核心主張保留 |
| 配速 | LightGBM 分位數模型，P50／P90，conformal 校正整趟 P90 | 依路段類別的配速表，典型估計＋安全餘裕 | 分位數模型需要全量資料與完整特徵；15–30 趟不足以校正分位數 |
| 資料量與特徵 | 279 趟；DTM 坡度、OSM 道路等級、公路局幾何、歷史天氣 | 15–30 趟；由軌跡算出的簡單路段類別 | 逐趟手動匯出與地圖比對是最大的人工成本 |
| 路線 | 任意起訖與途經點 | 2–3 條固定示範路線 | 任意路線需要路網與地圖比對 |
| Google | Routes API 提供兩輪車路線與 baseline；Google Maps 儀表板 | 非必要依賴 | 兩輪車模式為 Beta，且需金鑰與帳單 |
| 路況 | TDX 即時路況 | 路況情境檔；TDX 為 Should | 封路沒有機器可讀的歷史資料；先確保缺資料時的行為正確 |
| API 失敗的處理 | 相關規則視為未通過 | 標示 UNKNOWN，計畫狀態為 CONDITIONAL（PD-1） | 沒有即時路況來源時，「視為未通過」會讓所有計畫不可行 |
| 續航檢查 | 相鄰補給點距離 ≤ 續航 ×（1 − 安全餘裕） | 從騎士的出發油量逐段計算剩餘油量（§4.2） | 原規則隱含滿油出發 |
| 天氣風險 | 抵達時段與大雨以上警特報重疊 | 氣象署預報加上自訂的高降雨機率門檻；警特報為 Should（PD-4） | 出發前的規劃看的是預報；自訂門檻不稱為官方標準 |
| E1 | 平均速度、速限、Google、MLR、LightGBM；GroupKFold 與時間外推；P90 覆蓋率 | E1 Lite：平均速度對配速表，留一趟交叉驗證 | 配合配速方法的縮減 |
| E2 | 20–30 題；只用 LLM、LLM＋知識庫、完整 Agent；另逐一拿掉配速、天氣、路況 | 12–15 題；LLM Only、LLM＋Tools、LLM＋Tools＋Validator | 三組直接對應核心研究問題；逐一拿掉模組的消融不做 |
| E3 | 以歷史封路紀錄回測風險規則 | 不做 | 沒有歷史資料 |
| E4 | 2–3 個案例與回測 | 併入 Demo，不另立實驗（PD-2） | 與 Demo 及 E1 Lite 重疊 |
| 騎士記憶 | 跨 session 記住偏好與歷史計畫 | 不做，改為靜態 Rider Profile（PD-3） | 不影響核心研究問題 |
| 介面 | 對話＋Google Maps 行程儀表板＋可下載計畫 | Streamlit 的三個畫面（§9.6） | 地圖與下載為 Should |
| L3 | 延伸，視進度 | 不做 | 時間 |

保留不變的部分：問題定位、依抵達時間查天氣與補給、規劃與驗證分離、E2 以獨立 Oracle 評分、不宣稱降低事故率、隱私處理、期末必繳項目。

**設計取捨。**

- 放棄預測方法的深度（分位數、校正），換取 Agent 可行性問題能完整做完並有對照實驗。
- 放棄任意路線，換取 Oracle 可以事先算好並凍結。
- 沒有即時路況時回報 UNKNOWN，代價是真實日期的計畫最多是 CONDITIONAL，而不是 FEASIBLE。
- Proposal「主要創新」中的 conformal 校正與多 Agent 架構不再成立；期末報告的貢獻要改以「確定性工具＋獨立驗證＋獨立 Oracle 評估」陳述，並說明範圍變更。

**待決事項（Pending Decisions）。** 已在 2026-11-14 的設計審查處理，並依 M0 決策（§13.3）更新，結果如下。

| 編號 | 問題 | 決議 | 狀態 |
| --- | --- | --- | --- |
| PD-1 | 規則為 UNKNOWN 時的計畫狀態 | 規則結果為 PASS／FAIL／UNKNOWN，計畫狀態為 FEASIBLE／CONDITIONAL／INFEASIBLE（§4.2） | 定案 |
| PD-2 | E4 案例研究是否保留 | 併入 Demo，不另立獨立實驗（§11） | 定案 |
| PD-3 | 跨 session 的騎士記憶 | 使用靜態 Rider Profile，不做跨 Session Memory（§4.1） | 定案 |
| PD-4 | 規則 3 的門檻與是否納入警特報 | 氣象署預報為 Must，警特報為 Should；PoP ≥ 70% 是專題自訂的高降雨機率提醒，不等同降雨強度或官方警特報（§4.2） | 定案；70% 與三段顯示分類是暫行值 |
| PD-5 | LLM 供應商與模型 | 真實 API 的 Smoke Test 與開發情境評估之後，依 §9.1 的選型規則選定；整體預算上限暫列 US$30，其中 Smoke Test 已核准 US$3 | 未決，最晚 M2（11/30）完成，不阻擋 M1；供應商定為 Anthropic，真實 API 測試為 NOT RUN（§13.4） |
| PD-6 | 期末繳交期限 | 待老師確認。內部以 2026-12-20 完成全部交付物；推算的 12/23 不當成正式截止日（§9.3） | 未決，待老師確認 |

同時確認為 Won't：E2 逐一拿掉模組的消融、歷史天氣作為配速特徵。

**剩餘風險。**

| 編號 | 風險 | 影響 | 因應 |
| --- | --- | --- | --- |
| R1 | 279 趟尚未盤點，不確定每條示範路線是否有足夠的實際行程可保留 | E2 的抵達終點時間誤差無法計算 | M0 先盤點；不足的路線該指標記為不適用 |
| R2 | E2 題數少，且 LLM 輸出有隨機性 | 結果不穩定 | 固定模型與設定、留存每次執行紀錄；是否重複執行在題庫定稿時決定 |
| R3 | 真實日期的規則 4 都是 UNKNOWN | Demo 中的計畫多為 CONDITIONAL | Demo 中說明原因；封路只用標示清楚的模擬情境展示 |
| R4 | 範圍與已繳交的 Proposal 不同 | 口頭提問時需要解釋 | 以本節的差異表說明；README 與簡報同步更新 |
| R5 | 氣象署預報的涵蓋期間與時間解析度有限 | 較遠日期的規則 3 為 UNKNOWN | 題庫與 Demo 的日期選在涵蓋期間內，另留資料缺失題 |
| R6 | Oracle 獨立性靠紀律維持 | 若共用程式碼，E2 會變成循環驗證 | §9.2 的匯入限制；題庫與 Oracle 在執行前凍結 |
| R7 | README、`architecture.png`、`flowchart.png` 與 Proposal 簡報仍是縮減前的內容 | 文件之間不一致 | 本次只改 DESIGN.md；README 與圖在後續變更同步 |
| R8 | 期末繳交期限未確認 | 里程碑可能要提前 | PD-6 |

### 13.2 Design Review Fix 紀錄（2026-11-14）

本輪是設計審查之後的修正，只修改本文件。沒有實作程式，沒有建立 UI Prototype 或其他文件，Must 的功能範圍沒有擴大。架構（單一 Planner LLM＋確定性工具＋獨立 Validator）、核心研究問題與核心實驗（E1 Lite、E2）都維持不變。

**四項設計修正。**

| 修正 | 內容 | 位置 |
| --- | --- | --- |
| Fix 1 候選計畫排序 | 先比計畫狀態，FEASIBLE 優先於 CONDITIONAL；狀態相同再比 SLACK；INFEASIBLE 不作為建議 | §4.2、§8 第 15–21 行 |
| Fix 2 E2 Oracle | 題目分為真實行程題與模擬情境題；Oracle 與 Planner、Validator、工具的程式碼分離；題庫、標準答案與資料快照在實驗前凍結 | §6.3、§9.2 |
| Fix 3 油量檢查 | 規則 2 改為從騎士的出發油量逐段扣除油耗，檢查抵達加油站前的剩餘油量、營業時間與補油後的續航；不預設滿油，缺資料為 UNKNOWN | §4.1、§4.2、§8 第 11 行 |
| Fix 4 E2 指標 | 新增 Valid Plan Yield、Correct Infeasibility / Refusal Rate、Over-refusal Rate 與輸出狀態分布；每項指標都定義分子與分母 | §6.3 |

**待決事項。** PD-1 至 PD-4 定案，PD-5、PD-6 定出處理方式，結果見 §13.1 的待決事項表。

**UI/UX Prototype Gate。** 開發流程改為 DESIGN → Grill with Docs → UI/UX Pro Max Prototype → Spec → Tickets → Implementation（§9.6）。Prototype 尚未建立。

**時程。** Gate 和 M1 有一項衝突，處理方式見 §9.3 的相容性檢查。M1–M5 的日期沒有延後；衝突以「M1 在 Spec 凍結前先行」的例外處理。M0 決策已有條件接受，並把 M1 定義為 Pre-Spec Technical Spike（§13.3）。

**工作量。** Must 由原始基準的 18.5–23 人日變為 19–24 人日，增加 0.5–1 人日。Grill、Spec、Tickets 的流程成本另計 1.5–2.5 人日。Should 由 4.5–6.5 變為 5–7 人日，因為加入氣象署警特報。明細見 §9.4。

**本輪新增的風險。**

| 編號 | 風險 | 影響 | 因應 |
| --- | --- | --- | --- |
| R9 | M1 在 Spec 凍結前先行 | Grill 的結論可能造成返工 | 先做最不受需求影響的 `ingest`；返工記入 Change Log |
| R10 | 11/17–11/23 同時有 M1、Grill 與 Prototype | 單週負荷偏高 | 延後 G2、G3（最晚 11/30），不延後 M1 |
| R11 | Prototype 的 0.5–1 人日包含三份 UI 文件 | 可能超出估計 | 只做三個畫面；超出時記錄實際人日 |
| R12 | 自訂的高降雨機率門檻（70%）與安全保留油量沒有驗證依據 | 判定可能過鬆或過嚴 | 明確標示為自訂的暫行設定；暫行值已由 M0 決策定出（§13.3） |
| R13 | Prototype 可能帶入 Must 以外的功能 | 範圍擴大 | Prototype 只呈現 Must 範圍（§9.6） |

**尚待確認。** 本輪列出的五項（M1 先行的例外、70% 門檻、補油與安全保留油量、LLM 預算上限、期末繳交期限）已由 M0 決策處理，結果見 §13.3。

### 13.3 M0 決策紀錄（2026-11-14）

本輪依 M0 最終決策做最小修訂，只修改本文件。沒有實作，沒有建立 Prototype 或 Tickets。Must 的功能範圍與工作量估計（19–24 人日）沒有改變。

| 決策 | 內容 | 位置 |
| --- | --- | --- |
| D1 M1 先行例外 | 有條件接受。11/17–11/23 定義為 Pre-Spec Technical Spike，只限 GPX ingestion、route catalog、基礎配速與 ETA 及相關測試；11/16 前固定最小資料契約；Planner、Validator 與正式的 Streamlit 開發仍依 Spec 與 Tickets | §9.3、§9.6 |
| D2 天氣門檻 | PoP ≥ 70% 是專題自訂的高降雨機率提醒；0–39%、40–69%、70–100% 是自訂顯示分類；PoP 不等同降雨強度或官方警特報；保留最後路段的保守驗證規則；缺資料為 UNKNOWN | §4.2 |
| D3 油量 | 出發油量必填；安全保留油量暫定為油箱容量的 20%，可調；只有計畫明確安排加滿且加油站可用時，補油後才視為滿油；計算全部由工具執行 | §4.1、§4.2、§8 |
| D4 LLM API 預算 | 上限暫列 US$30（Smoke Test＋E2），支出待核准；US$24 提醒，US$30 停止新的實驗呼叫；先做 3 題 × 3 組 Pilot 再估算完整 E2；三組維持相同模型與公平比較條件 | §6.3、§9.1 |
| D5 期限 | PD-6 維持未決；內部以 12/20 完成全部交付物；推算的 12/23 不當成正式截止日 | §9.3 |
| 里程碑 | M0–M5 依決策命名；E2 Oracle 規格提前到 M2 啟動 | §6.3、§9.3 |

**暫行值。** 以下數值是 M0 決定的暫行設定，都標示為專題自訂；之後調整要記入 Change Log：PoP 門檻 70% 與三段顯示分類、安全保留油量 20%、LLM 預算上限 US$30。

**修訂時一併處理的不一致。**

| 項目 | 原本的問題 | 處理 |
| --- | --- | --- |
| 12/21–12/22 的緩衝 | 緩衝的前提是 12/23 為截止日，和 D5 矛盾 | 移除緩衝，計畫以 12/20 為終點 |
| L8 與成本估算的時點 | L8 在 M0 就要判斷 E2 成本，但完整成本要等 Pilot | L8 改為依單價粗估；Pilot 之後重新估算 |
| 預算停止與公平比較 | 中途停止可能讓三組完成的題數不同 | 以題為單位執行，只報告三組都跑完的題目 |
| Pilot 與題庫凍結 | Pilot 若用來調整設定，會影響正式結果 | Pilot 取自已凍結的題庫，不用來調整；有修改就全部重跑 |
| 出發油量 | 上一輪允許缺出發油量時為 UNKNOWN，和「必須明確提供」不一致 | 改為必填，缺少時不進入規劃 |

**仍未解決。**

1. 開發與 Demo 期間的 LLM 呼叫不在 US$30 內，尚未編列預算。
2. Smoke Test 排在 M0（11/16 前），但支出要先經核准；未核准時 PD-5 的選型會延後。
3. M2 同時有 Spec、Tickets、資料工具、Validator 與 E2 Oracle 規格，是負荷最高的一週（§9.3）。
4. 期末繳交期限未確認；計畫沒有緩衝，期限若早於 12/20，M5 要提前（PD-6）。
5. README、`architecture.png`、`flowchart.png` 與 Proposal 簡報仍是縮減前的內容（R7）。

本節的 D1（有條件接受）、Pilot 的規則，以及「仍未解決」的第 1、2 項，已由 §13.4 更新。

### 13.4 M0 執行紀錄（2026-11-14）

**本輪決策。**

| 決策 | 內容 | 位置 |
| --- | --- | --- |
| LLM Smoke Test | 有條件核准：M0 的實際 API 支出上限 US$3，包含在整體 US$30 之內；先做本地驗證，再做少量的真實 API 測試；記錄模型、Token、估算費用與結果；不足時回報，不自行追加；M3 開發與 Demo 的費用另行估算與核准 | §9.1 |
| M1 Spike | 正式接受：11/17–11/23 先行 `ingest`、`routes`、`pace` 與相關的單元測試；Planner、Validator 與正式的 Streamlit 仍須經過 Spec 與 Tickets；M1–M5 不延後 | §9.3 |
| Data Contract | 四份最小資料契約 v0.1 寫入 §5；M1 Spike 開始前完成審查（之後已審查並更新為 v0.2） | §5 |
| E2 Pilot | 改用 3 題獨立的開發測試案例，不佔正式的 12–15 題；可用於 Smoke Test、成本估算與除錯；正式題庫與 Oracle 在正式評估前獨立凍結 | §6.3 |
| Scope Freeze | Must 維持 19–24 人日；保留 UI/UX Prototype Gate；不加入新的 Should；內部以 12/20 完成交付，正式期限待老師確認 | §2.3、§9 |

**Data Contract。** v0.2，**Reviewed / Frozen for M1 Spike**（§5）。分級門檻、`min_segments` 與 `margin_coeff` 的數值不在契約內，由 Spike 決定並以版本字串標示。

**Data Contract Review（2026-11-14）。** 對照使用端（`pace`、`sources`、Validator、E1 Lite、E2 Oracle）逐份檢查，對 v0.1 的發現如下。裁決見表後，§5 已更新為 v0.2。

| 編號 | 類型 | 發現 | 建議 |
| --- | --- | --- | --- |
| DC-1 | 缺陷 | 檢查點以浮點數 `cum_length_m` 對應路段，要求「等於」某一列的值；浮點數的相等比對不可靠 | 檢查點改用整數 `after_seg_count`（抵達前已完成的路段數，起點為 0） |
| DC-2 | 缺陷 | ETA 輸出的 `breaks` 也用浮點數 `after_cum_length_m` 定位 | 改用 `after_checkpoint_id` |
| DC-3 | 缺陷 | `moving_time_s` 沒有規定大於 0；配速是 `length_m` ÷ `moving_time_s`，等於 0 會除以零 | 規定大於 0；等於 0 的列標為 `suspect` |
| DC-4 | 缺陷 | `station_ref` 一律選填，但 `kind` 為 `fuel_station` 時沒有它就查不到營業時間 | `kind` 為 `fuel_station` 時必填 |
| DC-5 | 缺口 | 衍生路段表不含座標，但路線目錄需要路段終點座標；`routes` 實際上要讀 `ingest` 裁切後的軌跡，這個輸入不在四份契約內 | 明寫這個依賴，並註明該軌跡不進版控 |
| DC-6 | 缺口 | 行程的 `route_id` 由誰、依什麼規則指定，沒有定義 | v0.1 由人工在版控外的行程對照表指定 |
| DC-7 | 缺口 | 沒有寫不變條件 | 同一個 `trip_id` 的 `trip_role` 必須一致；一份衍生路段表只有一個 `ingest_version` 與 `category_scheme` |
| DC-8 | 結構 | 配速表的 `trip_ids`、`min_segments`、`built_at` 在每一列重複，而且 list 欄位不適合 CSV | 仿照 ETA 輸出，拆成一筆表頭與每個類別一列 |
| DC-9 | 待決定 | `start_time` 是絕對時間，公開後看得出騎士哪些日子不在家。E2 Oracle 需要實際時間，但那份資料可以只留在版控外 | 由使用者決定公開的衍生路段表保留完整時間，或只保留時段 |
| DC-10 | 待決定 | 配速取路段速度的中位數且不加權，長短路段的權重相同 | 留給 Spike 用資料比較「不加權」與「依長度加權」後決定 |

**裁決（2026-11-14，使用者）。**

| 項目 | 裁決 | 在 v0.2 的落點 |
| --- | --- | --- |
| DC-1 至 DC-8 | 全部接受，依建議修正 | 檢查點改用 `after_seg_count`；休息改用 `after_checkpoint_id`；`moving_time_s` 必須大於 0，無效路段的值為 `null`、`quality` 為 `invalid`，不進配速表；`station_ref` 在加油站時必填；路線目錄可以依賴版控外的裁切後軌跡；`route_id` 由版控外的行程對照表指定；補上不變條件；配速表拆成表頭與類別紀錄 |
| DC-9 | 隱私優先 | 衍生路段表分成私有版與公開版。私有版保留完整時間，供內部分析與 E2 Oracle 使用，不進版控；公開版不含日期與時間。公開資料不需要時段特徵，所以直接省略 |
| DC-10 | 先維持不加權的中位數 | 配速表的表頭以 `method` 標示方法。Spike 可以用配速行程比較兩種方法；正式 E1 驗證前固定，不得用 `holdout` 調整（§6.2）。這是方法選擇事項，不阻擋 Spike |
| 額外修正 | ETA 輸出新增 `plan_id` | 表頭加上 `plan_id`；路段列的主鍵改為（`plan_id`, `seg_index`）；保留 `route_id`、`departure_time`、`pace_version`、`catalog_version` 與 `unknown_reason`；檢查點、休息與 ETA 三者的關聯寫成不變條件 |

**LLM Smoke Test 紀錄。**

| 項目 | 結果 |
| --- | --- |
| 腳本 | `experiments/llm_smoke_test/smoke_test.py`。M0 驗證用，不是產品程式；工具輸出全部是模擬資料。執行環境是 repo 根目錄的 `.venv`（不進版控），已安裝 `anthropic` 2.8.0 與 `jsonschema` |
| 供應商與候選模型 | Anthropic；至少測試 `claude-haiku-5-5` 與 `claude-sonnet-5-5`，`claude-opus-5-5` 只在前兩者都沒有達標時測試。設定見 §9.1 |
| 本地驗證（Mock Tools，不呼叫 API） | 2026-11-14 通過。結果檔：`experiments/llm_smoke_test/results/local-validation-2026-11-14.json` |
| 本地驗證的內容 | 3 個 Smoke 案例（C1–C3）與 3 個開發情境（D1–D3）、3 個假工具，以腳本模擬的模型執行。正確行為在 L2–L6 與 P1–P4 的檢查全部通過；八種錯誤行為都被對應的檢查抓到，包含選錯工具、參數不符 Schema、沒有使用前一步的輸出、最終輸出不是指定格式、UNKNOWN 時自行補值、選錯出發時間、把不可行說成可行；預算保護在超過上限前停止，每次呼叫都有預估、實際 Token、費用與累計的紀錄 |
| Anthropic 連接程式 | 已撰寫，使用官方 SDK 與手動的工具呼叫迴圈。以假的 client 離線檢查通過：請求的欄位、訊息的角色交替、工具結果的回傳格式、候選模型的測試順序都正確；`ANTHROPIC_BASE_URL` 不是官方端點時會拒絕執行。這不是對真實 API 的測試 |
| 支援的驗證方式 | 腳本不強制要求 `ANTHROPIC_API_KEY`，憑證由 SDK 的官方流程解析：`ant auth login` 的設定檔（Windows 在 `%APPDATA%\Anthropic`）、環境變數 `ANTHROPIC_API_KEY`（或 repo 根目錄 `.env` 的同名項目）、`ANTHROPIC_AUTH_TOKEN`、`ANTHROPIC_PROFILE`。腳本只檢查憑證是否存在，不讀取也不輸出內容；錯誤紀錄只留錯誤類型。`ant` CLI 這條路徑依 SDK 原始碼確認，還沒有用真實的登入實測 |
| 真實 API 測試 | **NOT RUN**。執行環境沒有 Anthropic 的憑證；腳本在沒有憑證時不發出任何呼叫。目前環境的 `ANTHROPIC_BASE_URL` 是官方端點 |
| 事前成本估計 | Haiku 與 Sonnet 合計約 US$0.5；若還要測 Opus，再加約 US$1，合計約 US$1.5，在 US$3 之內。這是依 Token 用量假設算的粗估，不是實測 |
| 模型 | 無，沒有呼叫任何模型 |
| Token | 0 |
| 實際費用 | US$0；US$3 的上限沒有動用 |
| L1–L8 與 P1–P4 的判定 | 尚無。本地驗證只證明測試工具可用，不代表任何模型通過 |
| PD-5 | 維持未決 |

**M0 剩餘風險。**

| 編號 | 風險 | 影響 | 因應 |
| --- | --- | --- | --- |
| R14 | 真實 API Smoke Test 沒有 Anthropic 的憑證，狀態為 NOT RUN | PD-5 的選型還不能完成；期限是 M2（11/30），不阻擋 M1 | 憑證由使用者自行設定，不在對話中提供；候選模型與連接程式都已備妥，設定後即可在 US$3 內執行 |
| R15 | 資料契約的審查發現已裁決，契約已更新為 v0.2 並凍結 | 這項風險已解除；M1 仍受 M1-A、M1-B 的進入條件限制（§9.3） | Spike 期間的契約修改記入 Change Log |
| R16 | 示範路線只有兩條，其中一條只有兩趟重複騎乘；分級門檻、配速方法與餘裕係數都是暫定值；路段只依曲率分級，分不出快速道路與一般直路 | 樣本少，E1 Lite 與 E2 的結論只能是描述性的；直路類別混入高速行程，套到一般直路可能偏快 | 門檻與方法在正式 E1 前固定，只用配速行程；不新增道路分類功能；餘裕係數維持為待驗證的假設。（2026-11-15 註：這一列是當時的紀錄。餘裕係數現在由固定規則決定，不再是暫定值，見 §6.1） |
| R17 | 氣象署授權碼尚未申請（專案骨架已建立） | M2 需要授權碼 | M2 開始前完成 |
| R18 | Smoke Test 與開發情境合計只有 6 個案例，各跑 3 次 | 對模型穩定性與規劃能力的判斷有限 | 開發情境涵蓋多步規劃與不可行的判定；M3 的 Pilot 再以真實的 Planner 檢查一次 |
| R19 | Streamlit 介面的估計是 1–1.5 人日，但原型顯示介面有 8 個畫面狀態，Trip Result 有 9 個區塊，Validation & Replanning 最多 8 個區塊 | M3 的介面整合可能超出估計 | 不調整 Must 範圍與 19–24 人日的總量；超出時依 `docs/ui/UI_ACCEPTANCE.md` 第 6 節的順序簡化，並記錄實際人日；簡化的順序由專題負責人在 G3 決定 |

### 13.5 CR-01 紀錄（2026-11-15）

CR-01（Proposal Alignment & Scope Reassessment）在 2026-11-15 由專題負責人批准方向。完整的評估、裁決、過關條件與檢查結果在 [docs/cr/CR-01-proposal-alignment.md](docs/cr/CR-01-proposal-alignment.md)，以它的第 11–16 節為準；調查與兩份獨立審查的原文在 `docs/cr/CR-01-appendix/`。本輪只修改設計文件，沒有實作任何產品功能，沒有執行 E1 Lite 或 E2。CR-01 之前的狀態可以由基準 commit `9b3af99` 查看；§13.1–§13.4 是當時的紀錄，維持原文。

**原因。** Level 2 Lite 的 MVP 在「路線怎麼來」與「來回」兩處偏離了 Proposal：Proposal 的問題是「起點、路線或途經點 → 實際道路 → 當天來回、天黑前回到家」，Level 2 Lite 是兩條固定的單向路段。Agent 數量與分位數模型的縮減不是問題所在，維持 §13.1 的處置。

**裁決。**

| 項目 | 裁決 | 位置 |
| --- | --- | --- |
| D1 範圍 | 批准恢復 Proposal 的核心體驗：歷史 GPX 個人化配速、自然語言行程描述、實際道路路線、當天來回、Agent 規劃、Validator 驗證。兩條示範路線降為 Demo 與測試用的 fixture。歷史 GPX 的多檔介面上傳、合併去重複、Profile 更新與涵蓋度摘要是 Must，不能只做指令匯入，不得要求最少檔數。目標路線 GPX 的介面上傳維持 Should | §2、§3、§5 |
| D2 路線來源 | 有條件批准公開的 Valhalla 伺服器加路線快照。先驗證機車設定、去回程路權、國道排除與回傳道路的可行性。公開服務只用於低頻的開發與快照產生；Demo 與 E2 使用凍結的快照。不得向第三方傳送私有 GPX 或住家位置，對外請求只使用公開地標。路線服務失敗時不得讓 LLM 編造路線，必須有驗證過的快照或明確的錯誤處理 | §3、§4.1、§5、§8 |
| D3 規則 3 | **已裁決（2026-11-15）：方案 A。** 來回行程檢查折返點之後的全部回程；單向行程維持最後 20%。降雨機率 ≥ 70% 是專題自訂的限制，不代表官方認定的危險道路；規則 3 的 PASS 不代表去程沒有降雨，去程的提醒仍然顯示；E2 必須報告 Over-refusal Rate。定案之後不得依測試結果調整。先前的處置（暫不接受整段回程；P-8 要求 lead 提出最小方案，最晚 12/3 定案）由這次裁決取代，依據是五條參考來回路線的幾何比較（SPEC-RESOLUTION-001 第 3 節） | §4.2、§6.3、§9.3 |
| D4 比較對象 | 不宣稱個人配速比 Google Maps 準。E1 Lite 如實報告 baseline、個人配速與路線引擎的 ETA，不混淆比較對象 | §1、§6.2 |
| D5 私有資料盤點 | 批准，只輸出彙總數字。保留行程先依事前定義的規則凍結，再做資料分析；不得以保留行程調整模型、類別、餘裕係數或風險門檻 | §6.2 |
| 精簡：接受 | 候選表格唯讀；代表候選簡化；規則 5 以固定模板優先；刪除非必要的介面操作與重複欄位 | §4.2、§8、§9.6 |
| 精簡：附條件接受 | 移除每批 40 個候選與搜尋未完成的介面。條件：保證完整評估；評估失敗或中止時，不得輸出宣稱是最晚出發時間的建議 | §4.2、§8 |
| 保留 | PASS／FAIL／UNKNOWN；規則 5 的最終檢查；來源證據；Snapshot Mode；Planner 與 Validator 分離；E2 的獨立 Oracle。修改 E2 的 A2、A3 時要記錄整體流程的差異 | §4.2、§6.3 |

**四項技術檢查的現況（2026-11-15）。** 過關條件在執行前寫定，之後不調整。這些不是 E1 Lite 或 E2 的結果。

| 檢查 | 過關條件 | 結果 |
| --- | --- | --- |
| C1 曲率一致性 | 至少 2 段騎過的路：以同一份配速表，路線引擎幾何與 GPS 幾何算出的總典型時間，每一段相差不超過 5% | **PASS**：4 段有效的路段，兩種幾何的總典型時間相差 +2.30%、+1.54%、+1.53%、−2.10%。兩種幾何先裁到共同範圍（做法在看到結果前寫定）；不裁切時其中一段較短的路段是 +6.49%。只測了山路 |
| C2 整趟誤差 | 配速行程留一趟：低曲率路段的 MAPE 不超過中高曲率路段的 MAPE 加 5 個百分點；整趟移動時間的平均帶符號誤差在 ±10% 之內 | **FAIL**（§6.1） |
| C3 LLM 與氣象署 | 真實 API 的工具呼叫測試通過並選定模型；氣象署授權碼已申請 | **BLOCKED／NOT RUN**：沒有 Anthropic 憑證，沒有發出任何呼叫，沒有以模擬結果代替；授權碼尚未申請 |
| C4 路線快照 | 5 條以公開地標定義的參考來回路線都取得快照；去程與回程都不含國道、沒有排除被忽略的警告 | **FAIL（0/5）**：10 段去回程以三種方式檢查都不含國道，但每個回應都帶有警告 208（公開伺服器不允許硬性排除，聲稱忽略 `exclude_highways`）。依事前寫定的備案追加 C4b：改用軟性偏好 `use_highways: 0`，條件同樣在執行前寫定，結果 **PASS（5/5）**，沒有警告、不含國道；10 段的折線與 C4 相同 |

**審查處置與裁決（2026-11-15，專題負責人）。** 獨立審查完成後，專題負責人接受 Scope Restoration，並對 P-1 至 P-11 作出裁決；**SPEC-001 的凍結尚未批准**。這一輪是 CR-01 的 Review Disposition，不重做 Grill 或 UI Prototype。完整的紀錄在 CR-01 第 18 節；SPEC-001 第 11.1 節以同樣的編號列出同一批裁決。編號沿用審查後的處置紀錄（`docs/cr/CR-01-appendix/lead_dispositions.md`）；lead 先前的建議和裁決不同的地方，以裁決為準。

| 編號 | 事項 | 裁決 | 本文件的位置 |
| --- | --- | --- | --- |
| P-1 | 路線參數 | 採 `use_highways: 0`，每個方向另做獨立的國道檢查，通過才採用。不送出硬性排除；回應出現任何警告就不採用。要記錄的限制：這個設定可能連快速公路也避開，平面轉場較慢 | §4.1、§12 |
| P-2 | 停等寬放 | 升為 Must。先處理 `ingest` 的假停留；寬放只用配速資料決定；不得和既有的安全餘裕重複計算；需要改契約時明確提出 | §2.3、§6.1 |
| P-3 | `route_id`、`checkpoint_id`、`snapshot_id` 的格式 | 確切格式在 Spec 凍結前定義，不延到 Tickets 才決定。既有的 `trip_id` 與 `R01`／`R02` 不變 | §5 |
| P-4 | 路段對應鄉鎮的資料來源 | 採用國土測繪中心的鄉鎮界線，在本機把路段對應到氣象署的鄉鎮預報。跨鄉鎮、對應失敗與 PoP 預報時間窗的處理要明確定義 | §4.2、§5 |
| P-5 | 保留行程與 E2 Oracle 的先後 | 先凍結 E1／E2 的分析方法與模型設定，再由隔離的評估腳本使用保留行程。禁止依保留行程的結果調整模型或規則 | §6.2、§6.3、§9.3 |
| P-6 | E1 的路線引擎 ETA | 只在公開地標之間、時間定義相容的路段比較；不宣稱整趟的比較 | §6.2 |
| P-7 | 2026-11-14 被排除的那一趟 | 維持排除 | §6.2 |
| P-8 | 規則 3 在來回行程上的範圍（D3） | 暫不選曲率或固定高度的定義。lead 在 11/27 前提出有固定規則、可重現、符合研究目標的最小方案，再由專題負責人定案 | §4.2、§9.3 |
| P-9 | Spec 提議延後的欄位 | 保留 G1 Q14／Q25／Q29／Q30 所需的欄位與穩定的原因代碼（`reason_code`）。`time_limit_basis` 與 `overrun_s` 可以延後 | §8 |
| P-10 | E2 落後時的處理 | 正式 E2 最晚 12/8 開始。題數不足 12–15 題時，必須明示未達原訂的驗收條件，不可事後降低標準 | §6.3、§9.3 |
| P-11 | 路線確認與手機、鍵盤的驗收 | 路線確認不增加強制的點擊。保留基本的驗收：375 像素寬度沒有整頁溢出、可以用鍵盤操作 | §9.6（UI_CR01_DELTA） |

**額外修正。**

| 修正 | 內容 | 本文件的位置 |
| --- | --- | --- |
| 1 | `ridden_share_pct` 只比對配速行程；介面稱為「配速資料中的路線涵蓋比例」，不得宣稱它代表使用者騎過的所有道路 | §5、§12 |
| 2 | 不得只靠提示語宣稱 `free_text` 絕不含私人地址；補上本機的輸入保護與明確的限制 | §4.1、§12 |
| 3 | `target_gpx` 沒有明確提供折返點或來回的幾何時，不得自行推定為 `round_trip` | §4.1 |
| 4 | 天氣資料的時間解析度與預報涵蓋區間必須保留；不能把 12 小時的 PoP 解釋成精確時刻的預報 | §4.2、§12 |
| 5 | E2 的報告必須明確區分 A2／A3 的整體流程差異；自由文字的路線解析另由端到端 Demo 驗收，不納入 E2 已驗證的主張 | §6.3 |

註（2026-11-15 聚焦審查後補上）：修正 3 的「明確提供折返點」已由 SPEC-RESOLUTION-001 的修正 E 取代。修正 E 的原文是「只指定折返點不足以證明有回程」：目標 GPX 本身回到起點才算來回行程。Q-3 第 2 項的裁決（2026-11-15）：只有明確去回同路時自動決定折返點，有歧義時騎士可以指定軌跡上的折返位置；先前「不接受折返位置」的寫法作廢（§4.1）。P-1 一列的「獨立的國道檢查」是裁決的原文，意思是這項檢查不依賴路線的偏好參數，也不依賴引擎的單一旗標；它用的是同一份圖資，不是獨立的權威驗證（§4.1）。

**Spec Blockers 的狀態（Q-3 後續九項裁決之後，2026-11-15）。** 下表是專題負責人裁決 Q-3 後續九項（A、B1–B3、C1–C5）之後的狀態：SB-1、SB-7、SB-8 三列取自 `docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 9.11 節，其餘七列和先前的表相同；它取代同一份文件第 5.7、7.6、8.8 節的表與第 6.5 節的說明。SPEC-001 第 11.1 節、SPEC-RESOLUTION-001 第 5 節與 CR-01 第 24 節有同一張表（CR-01 第 18 至 21 節與第 23 節的表是各次裁決之前或當時的紀錄）。標準（處置第 8.8 節）：規格與測試都寫定，而且沒有需要專題負責人確認的事項，才標記 CLOSED。SB-1、SB-2、SB-7、SB-8 與 SB-9 五項是 CLOSED；SB-3、SB-4、SB-5、SB-6、SB-10 沒有變更。沒有標記 CLOSED 的項目仍然擋住 SPEC-001 的凍結。凍結之前不建立 Tickets，例外只有 2026-11-15 核准的第一批 Scoped Tickets（Q-5）：只限 `ingest`、契約 1／3／4、`pace` 與規則 3 的確定性測試，清單在 `docs/ticket/BATCH-1-scoped-tickets.md`；每張 Ticket 要有明確的規格依據、測試條件與排除範圍，不得決定尚未裁決的路線或 E2 問題。除了這一批之外，凍結之前不建立其他 Tickets。完整的 Spec Freeze 沒有宣告。表中的 Q3-T 是處置第 8、9 節的測試編號（SPEC-001 第 9 節的 S53–S86）；Q-4 指處置第 7 節的裁決；RI-1 至 RI-3 是 `routes` 整合的驗收條件（SPEC-001 第 9 節），不屬於第一批 Scoped Tickets。七項與後續九項的裁決與定案內容在處置第 8、9 節；`docs/cr/CR-01-appendix/q3_derived_details.md` 是裁決之前供逐項裁決用的原文。

| 編號 | 狀態 | 說明 |
| --- | --- | --- |
| SB-1 ID 格式 | **CLOSED** | 格式、雜湊的範圍與正規化、重用與不覆寫的規則、已保存結果的指向、目標 GPX 的 `route_id` 含實際採用的折返位置，都已裁決並寫定；測試是 Q3-T1 至 T6、T26 |
| SB-2 停等寬放 | **CLOSED** | 定義、算式、留一趟的程序（含分級門檻的規則）、契約 1／3／4 的欄位與不變條件、測試都已寫定；Profile 的版本做法已核准（Q-4） |
| SB-3 路段對應鄉鎮 | 未解決 | 界線資料的版本與授權條款；鄉鎮和氣象署預報地點的對照（C3） |
| SB-4 預報時段欄位 | 未解決 | 氣象署實際回應的時段長度與涵蓋區間（C3） |
| SB-5 C3 真實 API 驗證 | **BLOCKED／NOT RUN** | Anthropic 憑證與氣象署授權碼 |
| SB-6 行程描述的輸入保護 | 未解決 | UI-0 需要的部分已確認（2026-11-15）：門牌偵測的方向與驗收案例、命中時的訊息、欄位下方的說明。確切的正規表示式留給實作的 Ticket；SPEC-001 7.12 的其餘各項仍待審查 |
| SB-7 目標 GPX 的來回條件 | **CLOSED** | 來回的條件、自動辨識的門檻（保守的啟發式，沒有以真實資料驗證）、折返位置的輸入與優先順序、不反轉不補造，都已裁決並寫定；測試是 Q3-T7 至 T12、T27、T28 |
| SB-8 7.11 待定項目 | **CLOSED** | 快照的重用與嚴格模式、國道檢查、偏移與順序、`request_key`、預設休息與指定休息、`waypoint` 檢查點、加油停留的來源，都已裁決並寫定；測試是 Q3-T13 至 T25、T29 至 T34。Profile 更新後的路線重新分類列為 `routes` 整合的驗收條件（RI-1 至 RI-3） |
| SB-9 規則 3 的範圍 | **CLOSED** | 方案 A |
| SB-10 尚未逐項審查的內容 | 未解決 | UI-0 決策對照表的 22 項已確認（2026-11-15）。SPEC-001 第 10 節、第 11.2 節，以及 5.5 中不在對照表內的文字仍待審查 |

**其他待確認的事項。** 兩份審查提出、lead 沒有另外給建議的項目：

1. CR-01 第 12 節沒有提到的四項既有 Should（LightGBM、氣象署警特報、進階知識檢索、可下載的計畫檔）是否保留（§2.3）。
2. 代表性失敗候選的選法（§4.2）。裁決只說「簡化代表候選」，選法是本文件定的。
3. Trip Planner 的行程型態欄位與目標路線 GPX 的路徑欄位。這兩項是 UI 差異說明的提案（§9.6）；路線確認區塊不增加強制的點擊（P-11 已裁決）。
4. 路線目錄（契約 2）要不要另記目標 GPX 的內容雜湊（§5）。規劃結果已經以 `target_gpx_ref` 追溯。
5. 公開路線服務的正式條款頁沒有讀到原文（R23），由專題負責人用瀏覽器確認一次。
6. 路線模組的確定性規則（SB-7、SB-8）已在 2026-11-15 裁決（見下面的「SPEC-RESOLUTION-001 裁決」；摘要見 §5）。由裁決推導的七項細節已由專題負責人逐項裁決（2026-11-15，Q-3；見下面的「Q-3 七項的裁決」）。Q-3 七項之後留下的九個小規則也已裁決（見下面的「Q-3 後續九項的裁決」）；SB-7 與 SB-8 是 CLOSED（上面的表）。

**SPEC-RESOLUTION-001 裁決（2026-11-15）。** 專題負責人裁決了三個 Spec Blockers：SB-2 採每個路段類別一個停等比例的做法（M2）；SB-8 有條件批准，附修正 A–G，連同 SB-7 的目標 GPX；SB-9 採方案 A。另外批准 E2 最多 3 題使用模擬預報。裁決的原文在 [docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md](docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md) 第 8 節，各 Blocker 裁決後的狀態與審查處置在 CR-01 第 19 節與 `docs/cr/CR-01-appendix/lead_dispositions_resolution.md`；本文件同步的章節列在 Change Log 的「SPEC-RESOLUTION-001 裁決」一列。這一輪只修改設計文件：沒有實作，沒有執行 E1 Lite 或 E2，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；**SPEC-001 的凍結尚未批准**。

**SPEC-RESOLUTION-001 聚焦審查後的修正（2026-11-15）。** 同步後的文件由 review_1（實驗效度）與 review_2（資料契約、快照不可變、跨文件一致性）做聚焦審查（`docs/cr/CR-01-appendix/review_1_resolution.md`、`review_2_resolution.md`）：都沒有 Blocker，各有 6 項 Major。lead 的處置在 `docs/cr/CR-01-appendix/lead_dispositions_resolution.md`。F-1 至 F-27 是直接修正，已寫入本文件、SPEC-001、SPEC-RESOLUTION-001、UI 差異說明與 G1 的 CR-01 紀錄。O-1 至 O-6 會改變行為、欄位或實驗主張，這一輪沒有採用 lead 的建議，留給專題負責人裁決；裁決的結果見下一段。這一輪同樣只修改設計文件：沒有修改程式與測試，沒有執行 E1 Lite 或 E2，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；**SPEC-001 的凍結尚未批准**。

**O-1 至 O-6 的裁決（2026-11-15）。** 專題負責人裁決了上一段留下的六項。裁決的原文與定案的規則在 `docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 5 節（5.1–5.7），CR-01 第 20 節記錄同一份裁決；本文件同步的章節列在 Change Log 的「O-1 至 O-6 的裁決」一列。O-1 至 O-5 已定案：E2 規則 3 的 Oracle（§6.3）；途經點的 `waypoint` 檢查點，以及騎士指定的休息排不進去時由確定性的程式回報、不當成有效的計畫這兩點要求（§5）；契約 3 的表頭（§5、§6.1）；模擬預報題的題數算法（§6.3）；方案 A 與方案 B 的敏感度分析（§6.3）。O-2 的裁決只有三點；「不產生計畫」「歸在路線錯誤」「新增 `break_not_placeable`」「兩項檢查」「關鍵詞清單」「撤回 `unplaced_breaks`」都是 lead 定的做法，不是裁決，其中休息排不進去時的做法已在第二輪聚焦審查後撤回（下一段）。O-6 的四項推導細節**沒有批准**，維持待專題負責人確認（處置第 6.3 節，取代第 5.6 節的表；逐項裁決用的完整原文在 `docs/cr/CR-01-appendix/q3_derived_details.md`）。裁決之後 SB-2 與 SB-9 是 CLOSED，其餘各項都還沒有關閉（上面的表）。這一輪同樣只修改設計文件：沒有實作，沒有修改程式與測試，沒有執行 E1 Lite 或 E2，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；**SPEC-001 的凍結尚未批准**。

**第二輪聚焦審查後的處置（2026-11-15）。** O-1 至 O-6 的裁決同步之後，文件由 review_1（E2 規則 3 的 Oracle、H2 的分母、方案 A／B 的敏感度分析）與 review_2（契約 3、休息的檢查點、跨文件一致性）做第二輪聚焦審查（`docs/cr/CR-01-appendix/review_1_resolution_r2.md`、`review_2_resolution_r2.md`）：都沒有 Blocker；review_1 有 8 項 Major、7 項 Minor，review_2 有 13 項 Major、10 項 Minor。lead 的處置在 `docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 6 節。G-1 至 G-22 是直接修正，已寫入本文件、SPEC-001、SPEC-RESOLUTION-001、UI 差異說明與 CR-01 第 20 節；本文件同步的章節列在 Change Log 的「第二輪聚焦審查後的處置」一列。lead 依 O-2 定的做法（兩項確定性檢查、關鍵詞清單、錯誤代碼 `break_not_placeable`）經審查發現有缺口，**已撤回**，各文件只保留 O-2 裁決的三點；修正案在處置第 6.2 節，當時還沒有寫入各文件，等專題負責人裁決。需要專題負責人裁決或確認的事項是 Q-1 至 Q-5（處置第 6.4 節），當時都還沒有決定（裁決的結果見下一段）：O-2 做法的修正案；E2 三組的任務說明要不要列出五條規則的定義；O-6 的四項與另外幾項；SB-2 中由 lead 依「一致的版本管理」寫定的兩點；要不要在 SPEC-001 凍結之前先為規格已定的模組開 Tickets（現行規則是凍結之後）。SB-2 與 SB-9 維持 CLOSED，其餘各項都還沒有關閉（上面的表）。這一輪同樣只修改設計文件：沒有實作，沒有修改程式與測試，沒有執行 E1 Lite 或 E2，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；**SPEC-001 的凍結尚未批准**，O-6 的細節確認之前不宣告完整的 Spec Freeze。

**Q-1 至 Q-5 的裁決（2026-11-15）。** 專題負責人裁決了上一段留下的五項。裁決的原文與定案的規則在 `docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 7 節（7.1–7.6），CR-01 第 21 節記錄同一份裁決；本文件同步的章節列在 Change Log 的「Q-1 至 Q-5 的裁決」一列。沒有進行第三輪審查。Q-1（有條件批准）：騎士明確要求的休息的做法定案，規則的定義處是 SPEC-001 4.1，§4.1、§5、§8、§12 是摘要；其中「對應不到時以追問回報、追問之後由表單的檢查擋下」與「來回行程取去程的那一個」是 lead 依 Q-1 的裁決寫定的做法，不是裁決的原文。Q-2（批准）：E2 三組的任務說明共用五條規則的自然語言定義，不提供個別題目的 Oracle 答案，也不提供不屬於該組的工具數值（§6.3）。Q-4（批准）：Profile 的版本做法（§5、§6.1）。Q-5（批准）：凍結之前可以先建立第一批 Scoped Tickets，範圍與清單見上面 Blocker 表之前的說明。Q-3 **沒有批准**：O-6 的四項與新增的三項不得整批當成已同意，完整原文在 `docs/cr/CR-01-appendix/q3_derived_details.md`。裁決之後只有 SB-2 與 SB-9 是 CLOSED（上面的表）。這一輪同樣只修改設計文件：沒有實作，沒有修改程式與測試，沒有執行 E1 Lite 或 E2，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；**SPEC-001 的凍結尚未批准**，完整的 Spec Freeze 沒有宣告。

**Q-3 七項的裁決（2026-11-15）。** 專題負責人逐項裁決了上一段留下的 Q-3 七項。裁決的原文、定案的規則與測試（Q3-T1 至 T25）在 `docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 8 節，CR-01 第 23 節記錄同一份裁決；規則的定義處是 SPEC-001，本文件同步的章節列在 Change Log 的「Q-3 七項的裁決」一列。處置第 8 節取代上面各段中和它不同的地方：來回行程途經點的休息一律排在去程的做法已作廢；當時 SB-1、SB-2 與 SB-9 是 CLOSED，SB-7 與 SB-8 是 PENDING；Blocker 的現況以上面的表為準（見下一段）。沒有重跑審查。這一輪同樣只修改設計文件：沒有實作，沒有修改程式與測試，沒有執行 E1 Lite 或 E2，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；**SPEC-001 的凍結尚未批准**，完整的 Spec Freeze 沒有宣告。

**Q-3 後續九項的裁決（2026-11-15）。** 專題負責人裁決了 Q-3 七項之後留下的九個小規則（A、B1–B3、C1–C5）與兩件附帶的事（快照的取得時間；Profile 更新後的路線）。裁決的原文、定案的規則、測試（Q3-T26 至 T34）與 `routes` 整合的驗收條件（RI-1 至 RI-3）在 `docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 9 節，CR-01 第 24 節記錄同一份裁決；規則的定義處是 SPEC-001，本文件同步的章節列在 Change Log 的「Q-3 後續九項的裁決」一列。處置第 9 節取代第 8 節與上面各段中和它不同的地方。裁決之後 SB-1、SB-2、SB-7、SB-8 與 SB-9 是 CLOSED；SB-3、SB-4、SB-5、SB-6、SB-10 沒有變更（上面的表）。第一張 Streamlit Ticket（UI-0）維持暫定的安排（11/24–11/27 做 Skeleton，11/28 做 UI Delta Review）；擋住它的固定文字與操作流程整理在 `docs/cr/CR-01-appendix/ui0_decision_table.md`（由 lead 撰寫）。沒有重跑審查。這一輪同樣只修改設計文件：沒有實作，沒有修改程式與測試，沒有執行 E1 Lite 或 E2，沒有讀取保留行程；C3 仍是 BLOCKED／NOT RUN；**SPEC-001 的凍結尚未批准**，完整的 Spec Freeze 沒有宣告。

**本文件的實際修改。**

| 章節 | 修改 |
| --- | --- |
| 開頭、§1 | 目標改為對齊 Proposal 的 MVP；研究問題改為兩題 |
| §2 | FR1、FR2、FR5、FR7 與 NFR2；Scope Matrix 依 CR-01 第 12 節修訂；Level 改為 L2 |
| §3 | 架構圖與說明加入路線解析與 Profile 管理；新增第 6 條設計原則 |
| §4 | 新增路線工具；Rider Profile 加入出發錨點與預設休息；期限的顯示名稱；規則 3 在來回行程上的範圍標為待裁決；候選完整評估；規則 5 以固定模板優先；代表候選簡化 |
| §5 | 新增路線引擎、目標 GPX、詞彙表與鄉鎮界線；兩條資料流；資料契約 v0.3（Draft, CR-01）與路線快照 |
| §6 | C2 的發現與停等寬放（審查處置後為 Must）；E1 Lite 改為整趟評估與分層報告，加入保留行程的規則與已知的污染；E2 的題目綁定凍結的路線快照，加入配速消融（Should） |
| §7 | 知識庫加入公路與地標詞彙表 |
| §8 | Algorithm 1 加入路線解析與錯誤出口、移除分批、加入評估失敗的出口、規則 5 改為模板優先；測試規格第 9、10、13 項改寫，新增第 15、16 項 |
| §9 | 新模組 `routing`；模組依賴；里程碑、保護實驗時間的規則與工作量依 CR-01 第 16 節；UI 差異說明 |
| §11、§12 | E1 Lite 的問題；新增五項限制 |
| §13 | Change Log 新增 2026-11-15 的五列；本節 |

**審查後的修正（2026-11-15）。** CR-01 對設計文件的修改由兩位獨立審查者審查（`docs/cr/CR-01-appendix/review_1_post.md`、`review_2_post.md`），結論都是修正後可以送專題負責人核准，沒有 Blocker。lead 對每一項發現的處置在 `docs/cr/CR-01-appendix/lead_dispositions.md`。本文件依處置修正了不準確、不一致、過時與缺漏的文字（Change Log 的最後一列）；當時需要裁決的事項列為 P-1 至 P-11，之後由專題負責人裁決（上面的表）。這一輪同樣只修改設計文件。

**CR-01 之後與 Proposal 仍有的差異。** §13.1 的差異表是 CR-01 之前的紀錄，維持原文。其中四列已被 CR-01 取代，以現行章節為準：路線（改為路線引擎的實際道路路線與來回行程，§3、§5）、介面（加入行程描述欄、Profile 區塊與路線摘要，§9.6）、E1（改為整趟評估，路線引擎的時間另列，§6.2）、Google（不做 Google 人工查詢，§5）。其餘各列仍然有效。下表是 CR-01 之後仍然存在、§13.1 沒有列出或寫法已經不同的差異；Proposal 一欄依審查紀錄（`review_1_post.md` 的 F-08）整理。

| 項目 | Proposal | CR-01 之後的 MVP | 理由 |
| --- | --- | --- | --- |
| E1 的問題與預期成果 | 回答「個人配速比一般導航準嗎」 | 不回答這個問題。單一平均速度、個人配速與路線引擎的時間分開報告；路線引擎的時間限於可以取得的路段（§6.2） | CR-01 D4：不宣稱比 Google Maps 或一般導航準；私有軌跡不能送給第三方 |
| 決策目標 | 回程餘裕最大 | 最晚的可行出發時間；時間餘裕只用來顯示（§8） | G1 Grill 第 1 輪的決議 |
| 騎士限制 | 含最長騎乘時數（Proposal §4.1） | 沒有對應的欄位；時間限制由期限與民用暮光終表達 | 不在 CR-01 第 12 節的 Must 內 |
| 對話 | 多輪對話 | 一個行程描述欄加一輪追問（§4.3） | CR-01 第 12 節的 Must 只列追問；多輪聊天是 Won't（§2.3） |
| E2 的組別與題數 | 第二組是「LLM＋知識庫」；20–30 題；另有天氣與路況的消融 | 第二組是「LLM＋Tools」；12–15 題；天氣與路況的消融不做（§6.3） | 三組直接對應研究問題 2（§13.1）；時程 |
| 折返點與替代路線 | Proposal §3.1 的 M5 | 無可行解時可驗證的提早折返點是 Should；重新規劃不自動改路線（§2.3） | CR-01 第 12 節 |
| 地名 | 任意地名 | 公路與地標詞彙表，先 5–8 條；詞彙表以外的地名不自動解析 | CR-01 第 12 節的 B（縮小） |

**CR-01 新增的風險。** 取自 CR-01 第 16 節；R23 已依 C1、C4、C4b 的結果更新。

| 編號 | 風險 | 現況 | 因應 |
| --- | --- | --- | --- |
| R20 | 抵達時間偏樂觀 | C2 已證實：把短停留算進實際時間後，整趟誤差 −19.1% | 停等寬放已升為 Must（P-2），2026-11-15 已定義（§6.1），尚未實作；實作之前，規則 1 的可信度是已知限制 |
| R21 | 真實 LLM 測試未執行 | C3 BLOCKED | 憑證最晚 11/20 到位；超過 11/22 時 Planner 與 E2 順延，先放掉 Should；正式 E2 最晚 12/8 開始，題數不足時明示未達原訂的驗收條件（P-10） |
| R22 | 氣象署授權碼未申請 | C3 BLOCKED | 同上；沒有授權碼時規則 1、3 只能是 UNKNOWN |
| R23 | 路線引擎的可行性 | 幾何可用（C1 PASS）；公開伺服器的硬性排除不可依賴（C4 FAIL），軟性偏好可用但沒有保證（C4b PASS）；正式條款頁沒有讀到原文 | 每個結果做國道檢查：所有訊號一致才通過，互相矛盾或無法驗證時不採用。它和路線用同一個引擎與同一份開放圖資，不是道路主管機關資料的獨立驗證（§4.1、§12）。路線參數定為 `use_highways: 0`（P-1），可能避開快速公路；路線快照不可變，30 天內重用；服務不可用時以驗證過的快照（Snapshot Mode）或目標 GPX 提供路線 |
| R24 | 真實的來回行程很少 | 盤點已確認 | 真實行程題以單向的山路段為主；來回行程的時間誤差逐題列出，不取平均下結論 |
| R25 | 分級門檻不穩定，低曲率類別內部差異大 | C2 已觀察到：留一趟的 16 次出現 12 組不同的門檻 | E1 Lite 分開報告。道路等級特徵依 CR-01 第 12 節維持不做；若要用它處理低曲率類別的誤差，需要另行裁決 |
| R26 | 保留行程曾參與 M1 Spike | 已記錄 | 門檻、配速表與餘裕係數只用配速行程重建；寫入期末報告的限制（§6.2、§12） |
| R27 | 被排除的那一趟 | 維持排除（審查處置 P-7） | 不進配速表，也不當保留行程；整趟評估的範圍不含這一趟 |

R14、R16、R17 是同一類風險在 CR-01 之前的紀錄，現況以本表為準。
