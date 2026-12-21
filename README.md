# Moto Touring Copilot 重機旅遊規劃顧問

**線上示範（demo site）：<https://moto-touring-copilot.streamlit.app/>**（免登入）。網站上是示範入口：資料全部是合成的，Planner 的回覆是預先寫好的腳本，不呼叫語言模型，全頁標「模擬」；畫面上的結果不是實際執行，也不是實驗結果。操作方式見下面的「[Demo](#demo)」。

物聯網應用與資料分析（AIoT-DA）期末專題。騎士用一段文字描述想去的一日行程，本專題的設計是：依騎士自己歷史 GPX 的配速估計各段的抵達時間，檢查日照、油量、天氣與路況，回答「照我的騎法，幾點出發才能在天黑前回到出發點、中途在哪裡加油、哪一段有風險」，並說明每一項建議的依據。

- **一個 Planner LLM＋確定性工具＋獨立的 Validator。** Planner 是唯一的 LLM，負責理解行程描述、追問與撰寫說明。路線、配速與 ETA、油量、天氣等數值由確定性的工具計算，計畫中的數值由主程式從工具輸出填入，不由 Planner 填寫；候選出發時間由程式依固定規則產生，不由 Planner 決定。Validator 不含 LLM，以規則 1–5 檢查計畫並決定計畫狀態，Planner 不能改寫它的結果。
- **個人配速的典型與保守估計。** 典型抵達時間 `ETA_typ` 來自騎士自己的配速表；保守抵達時間 `ETA_safe` 再加上安全餘裕。`ETA_safe` 是保守估計，不是百分位數，也沒有涵蓋率的保證。本專題不宣稱個人配速比 Google Maps 或一般導航準確。
- **天氣規則是自訂的提醒。** 規則 3 把檢查範圍內降雨機率 ≥70% 的路段視為高降雨機率路段。這是本專題自訂的提醒，不是官方的警特報，也不代表降雨強度。

**Planner 與資料取得的實際分工。** Planner（語言模型）負責理解行程描述與追問、重新規劃，以及附出處的說明；預報、暮光終、加油站與路況由主程式取得。設計中由 Planner 規劃工具呼叫的部分（Algorithm 1 第 08 行）沒有實作（依專題負責人 2026-12-05 的決定（D-61）提前放掉）。正式入口使用事先取得的預報快照，不在規劃時即時取得。

MVP 的架構（①～⑧）、Flowchart 與 Algorithm 1 見 [DESIGN.md](DESIGN.md) 的 §3、§3.1 與 §8。

## 快速示範（本機）

不想安裝時，直接開啟上面的 demo site；以下是在自己的電腦上執行同一個示範入口的步驟。示範入口只用合成資料與預先寫好的 Planner 腳本，不需要任何 API 金鑰，不呼叫任何 API，也不讀取騎乘資料；畫面上的結果不是實際執行，也不是實驗結果。需要 Python 3.11 與網路（第一次安裝套件時連到 PyPI）。

1. 取得原始碼並進入資料夾：

   ```bash
   git clone https://github.com/yotsubamomo/moto-touring-copilot.git
   cd moto-touring-copilot
   ```

2. 建立虛擬環境、安裝套件、啟動示範入口。Git Bash：

   ```bash
   python -m venv .venv
   .venv/Scripts/python.exe -m pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"
   PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py
   ```

   Windows PowerShell（啟動指令 2026-12-06 在本專題的開發環境執行過；安裝的兩行與 Git Bash 相同，以 PowerShell 執行 NOT VERIFIED）：

   ```powershell
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"
   $env:PYTHONPATH = "src"; .venv\Scripts\python.exe -m streamlit run app/demo.py
   ```

3. 以瀏覽器開啟 `http://localhost:8501`（伺服器只聽本機，不會自動開啟瀏覽器）。
4. 在「示範情境（模擬）」選一個情境，按「載入情境」，再按「規劃」；需要追問的情境，回答後按「回覆並繼續規劃」。這些操作都在頁面左側；結果在頁面右側的「Trip Result」與「Validation & Replanning」兩個分頁。
5. 在終端機按 Ctrl+C 停止。

以上步驟在 macOS 與 Linux 沒有執行過（NOT VERIFIED）；路徑改為 `.venv/bin/python`。安裝與執行的細節、正式入口與其他指令見下面的「安裝」與「執行」。

## 目前狀態：現況（2026-12-18，程式基線 `85a5c5a`）

- **Demo site**：2026-12-18 部署到 Streamlit Community Cloud，網址 <https://moto-touring-copilot.streamlit.app/>，只放示範入口 `app/demo.py`（模擬）。部署後的檢查與限制見 [docs/demo-site.md](docs/demo-site.md)。
- **現場報告**：2026-12-16 已完成，示範用正式入口。示範的結果與投影的可讀性沒有留下紀錄，不作為任何檢查的證據。
- **程式在 `85a5c5a` 之後的改動**：`app/main.py` 加上選用的表單預填參數（`--default-*`，2026-12-15～16，見下面的「正式入口的表單預填參數」）與它的測試；另外新增部署用的 `requirements.txt` 與兩份氣象署回應的結構摘要。`src/`、`app/` 的其他檔、`pyproject.toml` 與 `.streamlit/` 都沒有改。加上這些參數之後的 pytest 是 `17558 passed`（commit `3614645`，`docs/governance/records/worklog/20261216-default-fields.md`；不是全新 checkout）。

程式基線 `85a5c5a` 是 MVP+：PR #102（CR-02 MVP+ Wide）的 merge commit，2026-12-13 合併。它和之前的 B4（`058b19e`）只差介面的呈現層：`src/` 與 `pyproject.toml` 相同（`git diff --quiet 058b19e 85a5c5a -- src pyproject.toml` 的 exit code 是 0），`experiments/` 只多了 W-LIVE-4 的摘要；改的是 `.streamlit/config.toml`、`app/mtc_app/`（新增 `visual.py`，改了 `page.py`、`results.py`、`texts.py`）與它們的測試。B4 與之前的 B3（`9fefbb7`）只差知識庫的附加規則（`src/moto_copilot/planner/llm/explain_kb.py`，SPEC-KB v1.1 的 DD-KB-7 v1.1）與它的測試。

- **MVP+ 的介面**：頁面是寬版的兩區版面。左側 Mission Input：示範情境、騎士 Profile、Trip Planner 表單、規劃的進度、追問與路線摘要；右側 Trip Result：Trip Result 與 Validation & Replanning 兩個分頁。新的 Presentation Module（`app/mtc_app/visual.py`）把既有的計畫與 Validator 結果畫成 Departure Clock、Daylight Window、Mission Validation 與 Validation Matrix（取代原本的 FAIL 統計表）。它只負責呈現，不計算新的判定，也不是新的分析能力或資料來源；`app/` 中只有它呼叫 `st.html`（SPEC-APP v1.1 的 PG-2 受限例外）。
- **MVP+ 上的測試與檢查**：pytest `17538 passed`（W-MVP-IMPL 的 gate，以及 merge 之後在 `85a5c5a` 的本機 checkout；都不是全新 checkout）。下面「安裝」「執行」中照文字執行的紀錄與 `17382 passed` 是在 B4 上執行的（W-AB12-B4，全新 checkout）；MVP+ 上的全新安裝 NOT RUN；MVP+ 上以正式入口實際規劃，沒有可作為證據的執行紀錄（2026-12-16 現場報告的示範沒有留下結果的紀錄）。AC-9（MVP+ 畫面在實際投影機上的可讀性）尚未確認，現場報告之後也沒有紀錄；375 px 的窄螢幕只做過 smoke test。

- **已實作（以合成資料測試）**：資料契約、GPX 的裁切與切段、路線快照與國道檢查、路段對應鄉鎮、配速與 ETA、油量計算、氣象署預報與民用暮光終的解析、加油站快照、路況事件的情境檔、Validator 的規則 1–5、Planner 的主程式、知識庫（KB-v1；說明的附加規則含 DD-KB-7 v1.1 的第六條）與公路地標詞彙表（VOCAB-v1）、歷史 GPX 的保存區與 Profile 的更新、正式入口的設定檔與資料接線、介面的逐段天氣表、命令列的 `plan`，以及 E2 的程式。
- **正式入口** `app/main.py` 以 `--config` 指定設定檔後可以規劃（Snapshot Mode 的實際執行見下一節的 W-LIVE-4）；沒有設定檔時按「規劃」只列出缺少的設定，不產生計畫。**示範入口** `app/demo.py` 是示範（模擬）：合成資料、腳本化的 Planner，不是實際執行，也不呼叫任何 API。
- **沒有實作的部分**：Planner（語言模型）負責理解行程描述與追問、重新規劃，以及附出處的說明；預報、暮光終、加油站與路況由主程式取得。設計中由 Planner 規劃工具呼叫的部分（Algorithm 1 第 08 行）沒有實作（依專題負責人 2026-12-05 的決定（D-61）提前放掉）。正式入口使用事先取得的預報快照，不在規劃時即時取得。
- **沒有執行的部分**：`live` 模式向路線服務送出的新路線請求已實作（以合成資料測試），但沒有任何 work item 被授權以真實的錨點送出，真實請求 NOT RUN。產品沒有真實的路況事件來源，規則 4 在正式入口是 UNKNOWN。
- **執行過的實驗與實際執行**：E1 Lite（2026-11-28）與 E2（2026-12-03）各依凍結的分析計畫正式執行一次；W-LIVE-4（2026-12-05，在 B4 上執行，程式等於 `058b19e`，畫面是 B4 的介面）在正式入口以 Snapshot Mode 實際執行一次；W-LIVE-2、W-LIVE-3（2026-12-05）是 B3 上的同類執行，作為現況的證據已由 W-LIVE-4 取代；W-AB12-B4（2026-12-05，在 B4 上執行）在程式等於 `058b19e` 的全新 checkout 中照文字執行安裝與「已驗證的步驟」。它們都不是 E1 Lite 或 E2 的結果。E2 的 Pilot、氣象署的結構探測與 Planner 的真實 API 技術檢查都不是 E1 Lite 或 E2 的結果，也不是產品的驗證。
- 逐項的現況、缺少的條件與由誰解決，見 [DESIGN.md](DESIGN.md) 的 §9.7。

## 結果摘要

完整的表格、讀法與揭露見 [DESIGN.md](DESIGN.md) 的 §11，限制見 §12。

**E1 Lite（個人配速的 ETA 誤差）。** 依凍結清單 `FM-20261120-01` 與分析計畫 `E1-AP-v1` 執行一次；結果檔是 `experiments/e1_lite/results/final/e1-results.md`。結果檔的 H1 判定是 `supported`：配速行程的留一趟（16 趟）、移動時間、`C2+C3` 組，M1（個人配速表）的 MAPE 9.97%，B0（單一移動速度）的 MAPE 14.56%。這是開發的數字，不是事前預測；保留行程的結果只作描述，不判定 H1。B0 不是 Google Maps 或任何導航服務；路線引擎的時間沒有比較（凍結時沒有提供地標座標）。

**E2（加上確定性工具與獨立驗證之後的可行性）。** 依 E2 凍結清單 `E2FM-20261129-01` 與分析計畫 `E2-AP-v3` 執行一次，15 題由三組（A1：只有 LLM；A2：LLM＋工具；A3：LLM＋工具＋Validator）都跑完；報告是 `experiments/e2/results/report-E2FM-20261129-01.md`。E2 只有模擬情境題，沒有真實行程題。主要結果表（預報沒有經過人工修改的 13 題；H2 只以這張表判讀）：

- Valid Plan Yield（有效計畫產出率）：A1 0/8、A2 8/8、A3 8/8
- Oracle 違規率：A1 8/8、A2 0/8、A3 0/8
- 報告的判讀：**不支持 H2**

A1、A2 的這兩個指標依計畫自己宣告的出發與抵達時間判定，表示「計畫在自己宣告的時間下滿足限制」，不表示計畫實際可行（報告的 VP-D1）。使用模擬預報的 2 題（Q11、Q12）另成一表，不用來改變 H2 的結論；模擬預報不是氣象署的預報。真實預報題在兩個方案下的規則 3 都是 PASS（題目日期 12/1 的預報在路線的範圍內都是 0–39）；模擬題中 Q11 在兩個方案下都是 FAIL，Q12 的規則 3 雖然不同（方案 A UNKNOWN、方案 B PASS），但不是額外的 FAIL、預期狀態也相同。所以敏感度分析的兩個數都是 0，本次沒有提供方案 A 比方案 B 嚴格多少的資訊。Pilot（3 題獨立的開發測試案例）不是 E2 的結果：它在正式執行之前執行一次，執行前的通過條件都成立。E2 的 API 支出估計 US$2.112178（token 乘價格的估計，不是帳單）。

**W-LIVE-4（正式入口的實際執行，在 B4 上執行，程式基線 `058b19e`；不是 E1 Lite 或 E2 的結果）。** 2026-12-05 依專題負責人的授權執行一次（HEAD `12b30ad`，程式等於 `058b19e`），紀錄是 `docs/governance/records/worklog/20261205-live4.md` 的第 15～27 節，獨立審查是 `docs/governance/records/audit/20261205-live4-c1-r1.md`。行程是公開地標埔里酒廠與武嶺之間的路線。

- 模式：Snapshot Mode。路線是資料快照，預報與暮光終是當天取得的快照；畫面標示「資料快照」。氣象署 3 個請求都成功（結構摘要是 `experiments/cwa_probe/results/probe-20261205-live4.json`）。
- 情境：以程式呼叫產品後端的三次規劃，行程描述、行程型態與時間窗與 W-LIVE-3 的三次逐字相同，規劃日期是 G+9、G+2、G+9（G＝2026-12-05）。這些日期刻意選在暮光終表或預報的涵蓋之外，使推薦候選有知識庫有條目的 UNKNOWN 規則；這不代表一般行程。正式入口在同一個伺服器行程中另規劃兩次，規劃日期是 G+1 與 G+2。
- Rider Profile：一般的重型機車，不是騎士的車（D-54）。
- 結果：五次都產生計畫，推薦候選都是 CONDITIONAL（有條件可行）；規則 2、5 都是 PASS，規則 4 都是 UNKNOWN（沒有路況事件的來源）。以程式呼叫的三次，規則 1 都是 UNKNOWN（資料未涵蓋該日期），規則 3 兩次 UNKNOWN（資料未涵蓋該時段）、一次 PASS；正式入口的第一次規劃（G+1）規則 1、3 PASS，第二次（G+2）規則 1 UNKNOWN、規則 3 PASS。
- 說明的出處：在 B4（DD-KB-7 v1.1）上的這次執行中，以程式呼叫後端的三次規劃，Planner 的說明都使用並引用了知識庫的條目（三次都有 `KB-CWA-DUSK`，其中兩次另有 `KB-CWA-TERRAIN`）；正式入口的第二次規劃在畫面的「出處」下顯示 `KB-CWA-DUSK`，第一次規劃沒有出處。少數幾次的結果不表示一般行程都會附出處；說明可能含內部欄位名稱，見 `DESIGN.md` §12。
- 支出：計入 US$0.849108。程式呼叫的部分是估計 US$0.049108；Streamlit 的兩次以該次的上限 US$0.80 全額計入，實際支出 NOT VERIFIED。整體累計 US$6.629282。這些都是估計或計入值，不是帳單。
- 由騎士配速導出的時間、各路段的時刻、配速與畫面擷取不進 git。

**W-LIVE-2、W-LIVE-3（B3 上的紀錄；不是 E1 Lite 或 E2 的結果）。** 以下是 B3（`9fefbb7`）上的紀錄；作為現況的證據，已由 B4 上的 W-LIVE-4 取代。W-LIVE-2（2026-12-05，commit `2bc3ada`；紀錄 `docs/governance/records/worklog/20261204-live2.md` 的第 15 節，獨立審查 `docs/governance/records/audit/20261205-live2-c1-r1.md` 與 `docs/governance/records/audit/20261205-live2-c1-r2.md`）在 Snapshot Mode 下規劃四次（埔里酒廠 → 武嶺的來回，規劃的是執行的隔天；氣象署兩次執行、共 6 個請求，第一次未被使用）：推薦候選都是 CONDITIONAL，規則 1、2、3、5 是 PASS，規則 4 是 UNKNOWN；四次都附上 Planner 的說明文字，但 `citations` 都是空的；支出計入 US$2.444166（Streamlit 那一次以上限 US$2.40 計入）。W-LIVE-3（2026-12-05，HEAD `9693339`，程式等於 B3；紀錄 `docs/governance/records/worklog/20261205-live3.md` 的第 15 節，獨立審查 `docs/governance/records/audit/20261205-live3-c1-r1.md`）在 Snapshot Mode 下規劃四次，以程式呼叫後端的三次與 W-LIVE-4 的對應三次逐字相同。W-LIVE-3 的推薦候選都是 CONDITIONAL，說明都沒有引用知識庫，正式入口的畫面沒有「出處」；支出計入 US$0.555834。這些支出都是估計或計入值，不是帳單；由騎士配速導出的時間與畫面擷取不進 git（D-57）。

## 文件

| 文件 | 說明 |
| --- | --- |
| [DESIGN.md](DESIGN.md) | 系統設計：需求、架構、元件、資料、方法、演算法、實作對應與現況（§9.7）、執行方式（§10）、結果與限制 |
| [Proposal（PDF）](docs/proposal/proposal.pdf) | 完整提案：Abstract、Introduction、Related Work、Deep Research、Proposed Scheme |
| [Proposal 簡報（PPTX）](docs/proposal/proposal-slides.pptx) | 16 頁，逐字稿在備忘稿 |
| [Proposal 簡報影片（YouTube）](https://youtu.be/9ZBrHomaZoI) | 9 分 59 秒，AI 語音旁白，字幕內嵌 |
| [期末簡報：繳交版（PPTX）](docs/final/group-11/final-slides-submission-g11.pptx) | **期末繳交的版本**（第 11 組）：封面加 20 頁內容，共 21 頁，其中第 18–20 頁說明 SDD（Spec-Driven Development）的開發方式；講稿在 [final-slides-submission-script.md](docs/final/final-slides-submission-script.md) 與備忘稿。2026-12-21 組別改為第 11 組，其餘內容與[原檔](docs/final/final-slides-submission.pptx)相同 |
| [期末簡報：完整版（PPTX）](docs/final/final-slides.pptx) | 27 頁，內容最完整，供查閱；講稿在 [final-slides-script.md](docs/final/final-slides-script.md) 與備忘稿 |
| [期末簡報：現場報告版（PPTX）](docs/final/final-slides-20.pptx) | 19 頁（檔名的 20 是製作時的頁數），2026-12-16 現場報告實際使用的版本 |
| [期末影片（YouTube）](https://youtu.be/F8GDL20GJps) | 簡報加示範入口畫面的 AI 旁白影片（10 分 38 秒）；旁白稿、字幕與產生腳本在 [docs/final/group-11/](docs/final/group-11/)，MP4 不放在 repo。2026-12-21 組別改為第 11 組，旁白另刪去一句過時的說法，其餘與[原影片](https://youtu.be/HSCrkiSuj-M)（10 分 39 秒，保留；檔案在 [docs/final/video/](docs/final/video/)）相同。原影片 2026-12-13 在 MVP+（`85a5c5a`）上重拍（D-78）：以當時的 27 頁完整版簡報為畫面，第 18 頁之後插入 6 張示範畫面。示範畫面是 MVP+ 的介面，來自示範入口（模擬，合成資料與腳本化的 Planner，不是實際執行）。2026-12-06 在 B4 上製作的前一版，說明見 [docs/final/video/README.md](docs/final/video/README.md) |
| [現場報告的示範操作稿](docs/final/live-demo-script.md) | MVP+ 寬版介面的示範入口操作（約 2 分 30 秒）、台詞、備案；2026-12-13 在瀏覽器中走查並計時。2026-12-16 的現場報告改用正式入口示範，沒有照這份稿的執行紀錄 |
| [介面操作說明](docs/final/ui-guide/index.html) | 示範入口每個畫面與 17 個示範情境的擷圖（2026-12-13 以 `85a5c5a` 的寬版介面重新擷取），附編號與回饋表，給組員審閱介面用（HTML，用瀏覽器開啟） |
| [Demo site](docs/demo-site.md) | <https://moto-touring-copilot.streamlit.app/>（示範入口，模擬）；說明檔記錄部署方式、部署後的檢查與限制 |
| [會議論文初稿（PDF）](docs/final/paper/moto-touring-copilot-paper.pdf) | IEEEtran 格式，6 頁；[LaTeX 原始檔](docs/final/paper/)，編譯方式見該資料夾的 README |
| 專案解析與資訊圖表（DIC3） | 第 11 組的繳交版：專案解析（[PDF](docs/final/group-11/project-analysis-g11.pdf)、[Word](docs/final/group-11/project-analysis-g11.docx)、[Markdown](docs/final/group-11/project-analysis-g11.md)）與 A4 資訊圖表（[PDF](docs/final/group-11/infographic-a4-g11.pdf)、[PNG](docs/final/group-11/infographic-a4-g11.png)、[PPTX](docs/final/group-11/infographic-a4-g11.pptx)）。2026-12-21 更新組別與影片資訊，其餘內容與[原檔](docs/final/dic3/)相同 |
| [對話開發 log](docs/final/devlog/) | 去識別化的匯出腳本與掃描報告；匯出的對話只交給老師，不放在 repo |

Proposal 描述的是 Scope Reduction 之前的設計；MVP 以 DESIGN.md 為準，差異記錄在 DESIGN.md 的 §13.1 與 §13.5。

## 安裝（Installation）

以下步驟只在 Windows、Git Bash、Python 3.11.2 上執行過。其他作業系統與 Python 版本 NOT VERIFIED（demo site 的雲端主機以 `requirements.txt` 安裝、Python 3.11，只檢查過示範入口，見 [docs/demo-site.md](docs/demo-site.md)）；`pyproject.toml` 的 `requires-python = ">=3.11"` 只是宣告，3.13 以後的版本沒有執行過。

在 repo 根目錄、Git Bash 下建立虛擬環境並安裝套件（需要連到 PyPI；不需要任何 API 金鑰）：

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"
```

這三項是 `pyproject.toml` 的依賴與 `dev`、`ui` 兩個 extras（Streamlit 固定為 1.67.0）。這兩行 2026-12-05 在 B4 上執行：程式基線 `058b19e` 的全新 checkout 與全新的 `.venv` 中照文字執行過（受測 commit `8ad5f8d`，程式等於 `058b19e`；`docs/governance/records/worklog/20261205-ab12-b4.md`），安裝的套件版本記在該 worklog，與 B3（`9fefbb7`）上的紀錄 `docs/governance/records/worklog/issue-93.md` 相同。`pyproject.toml` 的第三個 extra `llm`（`anthropic>=2.8`）不在這裡安裝：只有 Planner 的真實呼叫需要它，見下面「需要授權、本次沒有執行」。

## 執行（How to Run）

### 已驗證的步驟

以下指令都在 repo 根目錄、Git Bash 下執行，都不需要金鑰，也不讀取私有的騎乘資料；2026-12-05 在 B4 上執行：程式基線 `058b19e` 的全新 checkout 與全新的 `.venv` 中照文字執行過（受測 commit `8ad5f8d`，程式等於 `058b19e`；`docs/governance/records/worklog/20261205-ab12-b4.md`）。現況的程式基線 `85a5c5a` 上沒有在全新 checkout 照文字執行（NOT RUN）。B3（`9fefbb7`）上的同一組執行是歷史紀錄（`docs/governance/records/worklog/issue-93.md`）。

測試（只用合成資料，不需要金鑰、不讀任何 GPX、不連網）：

```bash
.venv/Scripts/python.exe -m pytest -q
```

資料契約的檢查（合成的 fixture；四個項目都顯示 `OK`）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json
```

示範入口（只用合成資料與腳本化的 Planner，全頁標「模擬」，不呼叫任何 API，結果不是實際執行；見下面的 Demo）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py
```

正式入口，不帶設定檔（按「規劃」只列出這個環境缺少的設定，不產生計畫；2026-12-05 在 B4 上的檢查中，頁面列出 Planner 的使用授權、公路與地標詞彙表、Rider Profile 設定檔、個人配速表、路線的解析、暮光終、加油站與路況的資料來源，以及規則 3 的判定）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py
```

UI-0 Skeleton（UI Delta Review 用的 Mock-data Skeleton，只有模擬資料，沒有接到規劃的程式）：

```bash
.venv/Scripts/python.exe -m streamlit run app/ui0_mock_app.py
```

Streamlit 啟動後，以瀏覽器開啟終端機顯示的網址（預設是 `http://localhost:8501`），在終端機按 Ctrl+C 停止。`.streamlit/config.toml` 使伺服器只聽 `localhost`、不送使用統計，也不自動開啟瀏覽器。

UI 原型（G3 凍結的靜態 HTML，沒有連到程式）：用瀏覽器直接開啟 `prototype/index.html`，或啟動本機的靜態伺服器後開啟 `http://127.0.0.1:8765/`：

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory prototype
```

命令列 `plan` 的用法說明，以及缺少參數時的錯誤（顯示「參數錯誤：參數不完整或無法辨識。請以 --help 查看用法。」，exit code 2）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan --help
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan
```

歷史 GPX 保存區的建立指令 `seed` 的用法說明（只有 `--help`；真正執行見下面「需要授權、本次沒有執行」）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.history seed --help
```

### 正式入口的設定檔（`--config`）

已在 W-LIVE-4 實際執行（在 B4 上執行，畫面是 B4 的介面；commit `12b30ad`，程式等於 `058b19e`；`docs/governance/records/worklog/20261205-live4.md` 第 21 節；Snapshot Mode）。`058b19e` 與 `12b30ad` 之間，`src`、`app`、`tests`、`pyproject.toml`、`.streamlit` 沒有差異（`git diff --quiet`，exit 0；`docs/governance/records/worklog/issue-97.md` 的核對）。B3 上的紀錄：W-LIVE-2 曾以同一個形式執行（commit `2bc3ada`；`docs/governance/records/worklog/20261204-live2.md`），作為現況的證據已由 W-LIVE-4 取代。這一步需要私有的設定與資料檔，不在上面的全新環境中執行。

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py -- --config <設定檔路徑>
```

**設定檔**（`moto-app-config/1`，`src/moto_copilot/product/config.py`；SPEC-CONF 的 DD-CONF-2）是 UTF-8 的嚴格 JSON，鍵的集合是固定的：

```text
{"format": "moto-app-config/1", "rider_profile": P, "anchors": P, "vocabulary": P,
 "knowledge": P 或 null, "profile_store": P, "route_snapshots": P, "town_areas": P,
 "forecast": P, "dusk": P, "road_events": P 或 null,
 "planner": {"cap_usd": 數, "reference": 字串} 或 null}
```

`P` 是絕對路徑，或相對於設定檔所在資料夾的路徑；`~`、環境變數與萬用字元都不展開。任何一項不符就拒絕整份設定檔。產品沒有預設的設定檔路徑；路徑與設定值不顯示在畫面上。

| 鍵 | 內容 |
| --- | --- |
| `rider_profile` | Rider Profile 檔（`moto-rider-profile/1`）：油箱容量、油耗、預留油量、加油時間、預設的休息間隔與時間，以及出發錨點（`start_anchor`，只有代號與名稱，或 null）。W-LIVE-2（B3 上的紀錄）用的是 D-24 的一般值（一般的重型機車，不是騎士的車）；W-LIVE-4 用的也是一般的重型機車，不是騎士的車（D-54） |
| `anchors` | 錨點檔（`moto-anchors/1`）：地點代號對應的座標。它可以含出發錨點的座標，所以只放在呼叫者提供的路徑，不進 git |
| `vocabulary`、`knowledge` | 公路與地標詞彙表 `src/moto_copilot/kb/content/vocabulary-v1.json`、知識庫 `src/moto_copilot/kb/content/kb-v1.json`（`knowledge` 可以是 null，這時頁面會列出缺少「說明用的知識庫」） |
| `profile_store` | 歷史 GPX 保存區的資料夾（見下面「資料與隱私」） |
| `route_snapshots` | 路線快照的資料夾 |
| `town_areas` | 鄉鎮檔（`moto-town-areas/1`；重新產生的方式見「資料來源與授權」） |
| `forecast`、`dusk` | 預報快照（`moto-forecast-snapshot/1`，規則 3 需要鄉鎮層級的預報）與暮光終表（`moto-dusk-table/1`） |
| `road_events` | 路況事件的情境檔，或 null。情境檔是模擬的，不是真實的公告；null 時規則 4 是 UNKNOWN |
| `planner` | Planner 的支出上限（`cap_usd`，美元）與支出授權紀錄的路徑（`reference`，`docs/governance/records/` 之下）。null 時沒有 Planner，頁面會列出缺少的設定、不產生計畫 |

使用時要注意：

- **預報快照要事先取得。** 正式入口使用事先取得的預報快照，不在規劃時即時取得；產品本身不呼叫氣象署。快照由氣象署的結構探測（`experiments/cwa_probe/probe.py`，需要氣象署授權碼與專題負責人的授權）取得原始回應，再以 `sources/forecast.py`（`parse_forecast`、`merge`、`write_snapshot`）與 `sources/dusk.py`（`parse_dusk_table`、`write_table`）轉成上表的格式。規則 3 只在預報涵蓋的時段內判定；快照取得之後發布的預報不會反映在計畫中。
- **改設定要重新啟動。** 設定在伺服器啟動時以 Streamlit 的 `st.cache_resource` 載入一次（`app/main.py`）；改了設定檔之後，要停止並重新啟動伺服器。
- **Snapshot Mode 的開關。** 以 `--config` 啟動時，表單的 Snapshot Mode 開關可以切換，而且預設是關閉的。按「規劃」之前要先把它開啟：開關關閉時，產品會以 `live` 模式向 FOSSGIS e.V. 的公開 Valhalla 路線服務送出新的路線請求（見「資料與隱私」）。目前沒有任何 work item 被授權這樣做（NOT RUN）。
- **只有錨點檔中有座標的地點才能規劃。** 沒有錨點的地點，路線解析的結果是 `routing_unavailable`；產品不在規劃時查詢地名服務。W-LIVE-2（B3 上的紀錄）的錨點檔只有 D-23 的六個公開地標，詞彙表中的公路與其他地標都沒有錨點。
- **正式入口的表單預填參數。** 啟動時可以在 `--` 之後另加選用的 `--default-*` 參數，預先填好表單（2026-12-15～16 新增，D-95、D-96；以 `tests/test_app_product_entry.py` 的測試驗證）。它們只在頁面第一次載入、該欄位還沒有值時填入，不會覆寫已經輸入的內容；格式不對的值會被忽略，該欄位和沒有給參數時一樣；預填不會自動規劃，仍要按「規劃」。目標路線 GPX 的路徑不能預填。沒有給參數時，行為和以前相同。

  | 參數 | 填入的欄位 | 值的格式 |
  | --- | --- | --- |
  | `--default-text` | 行程描述 | 文字（含空白時用引號） |
  | `--default-date` | 日期 | `YYYY-MM-DD` |
  | `--default-earliest` | 最早可出發時間 | `HH:MM` |
  | `--default-deadline` | 期限 | `HH:MM` |
  | `--default-fuel` | 出發油量（%） | 0 到 100，最多一位小數 |
  | `--default-trip-type` | 行程型態 | `來回` 或 `單向` |
  | `--default-snapshot` | Snapshot Mode 開關 | `on` 或 `off`；設定固定開關時不生效 |

  例如接在上面的啟動指令後面：`--default-text "從埔里酒廠出發，騎到武嶺，再原路回到埔里酒廠。" --default-date 2026-12-26 --default-earliest 08:00 --default-deadline 17:00 --default-fuel 100 --default-trip-type 來回 --default-snapshot on`。
- **目標路線 GPX 的路徑欄位。** 表單可以輸入伺服器所在電腦上的一個目標路線 GPX 路徑；產品只開啟那一個路徑，檔案不得超過 50 MB，讀不到時在欄位下方顯示錯誤、不規劃。畫面、說明與紀錄中的路徑只能是合成的或空白（CL-CONF-12）。

### 命令列 `plan`

```text
python -m moto_copilot.product plan [-h] --config CONFIG --gpx GPX
                                    --trip-type {round_trip,one_way}
                                    --date DATE --earliest EARLIEST
                                    --deadline DEADLINE --fuel FUEL
                                    [--turnaround-km TURNAROUND_KM]
                                    [--text TEXT] [--json JSON]
```

`--config` 是上一節的設定檔，`--gpx` 是目標路線 GPX，`--date` 是 `YYYY-MM-DD`，`--earliest`、`--deadline` 是 `HH:MM`，`--fuel` 是出發油量（%），`--turnaround-km` 是來回行程的折返位置（距起點的軌跡里程，大於 0、小於軌跡總長），`--json` 是 PlanResult 的輸出檔。命令列一律使用 Snapshot Mode（`src/moto_copilot/product/__main__.py`）。

| exit code | 意義 | 依據 |
| --- | --- | --- |
| 0 | 產生 PlanResult（`--help` 也是 0） | 依程式與測試：`tests/test_product_cli.py` 的 `test_ac1_a_legal_turnaround_position_cuts_the_loop_there`；`--help` 本次實際執行（`test_help_exits_0_and_names_no_path`） |
| 2 | 參數或設定錯誤、`RefuelUnsupported`、`BreakBlocked`，或 `--json` 無法寫入 | 本次實際執行了缺少參數的情形（上面「已驗證的步驟」）；其他依程式與測試：`test_exit_2_for_arguments_dates_times_fuel_and_trip_type`、`test_exit_2_for_a_configuration_that_is_not_ready`、`test_outcomes_without_a_plan_result_show_only_their_kind`、`test_ac3_an_unwritable_json_path_is_reported_without_the_path` |
| 3 | 需要追問：只印出追問的問題；問題中引用的行程描述以「（這裡引用的行程描述不在命令列顯示）」代替 | 依程式與測試：`test_ac2_a_clarification_prints_only_the_questions_and_exit_3` |
| 4 | `PlannerUnavailable`、`PreparationFailed` 或程式錯誤 | 依程式與測試：`test_outcomes_without_a_plan_result_show_only_their_kind`、`test_exit_4_for_an_exception_with_nothing_of_it_shown` |

四個值的對應另見 `test_the_exit_codes_are_dd_conf_16s`。真正規劃一次需要私有的設定與資料檔，Planner 會呼叫付費的 API，所以除了上面兩行，命令列沒有在本 README 的步驟中執行。

### 需要授權、本次沒有執行

以下都是 NOT RUN（本 README 的驗證沒有執行），需要的授權寫在各項。

- **正式入口或命令列的真實規劃**：需要 `pyproject.toml` 的 `llm` extra（`anthropic>=2.8`）、`.env` 的 `ANTHROPIC_API_KEY`、設定檔中的支出上限與支出授權紀錄（會計費），以及私有的設定與資料檔的使用授權。W-LIVE-4 的執行（B3 上的紀錄是 W-LIVE-2、W-LIVE-3）見上面的結果摘要。
- **`seed`（建立歷史 GPX 保存區）**：真正執行會讀私有的 GPX，需要專題負責人對明確路徑的授權。用法：

  ```text
  python -m moto_copilot.history seed --trip-manifest M --gpx-dir D --store S [--reserved-hashes R]
  ```

  `S` 必須是已存在、空的、不進版控的資料夾；只印計數。exit code：0 已建立；2 拒絕（什麼都沒寫）；1 保存區無法寫入。行程對照表（manifest）中任何一項的 `role_status` 不是字串、或去掉前後空白並不分大小寫後等於 `provisional` 時，`seed` 拒絕；行程的角色是否已確認由使用者以對照表的雜湊自行核對，`seed` 不判斷（`docs/governance/records/decisions/decision-20261204-ing-seed-qda.md` 的 CL-ING-12）。
- **正式入口的「更新 Profile」**（上傳歷史 GPX）：會讀騎士的 GPX，需要私有資料的使用授權。
- **`live` 模式的路線請求**：會把座標送往路線服務；沒有任何 work item 被授權以真實的錨點送出（NOT RUN）。
- **氣象署的結構探測**（`experiments/cwa_probe/probe.py --key-env-name CWA_API_KEY`）：需要氣象署授權碼與專題負責人的授權。W-LIVE-2～4 依授權執行過（W-LIVE-2、3 是 B3 上的紀錄，W-LIVE-4 是 B4 上的紀錄），見上面的結果摘要。
- **以真實 GPX 重建配速資料（`ingest`）、E1 Lite、Planner 的真實 API 技術檢查、E2**：形式與所需的授權見 [DESIGN.md](DESIGN.md) 的 §10。E2 的重現以凍結的 commit 為準，不是在目前的程式上重跑（DESIGN.md 的 §10、§12）。

### 憑證（`.env`）

本 README 的「已驗證的步驟」都不需要金鑰。需要金鑰的只有上一節的項目，金鑰只放在 repo 根目錄未追蹤的 `.env`，由專題負責人親自填入，不進版控：

- `ANTHROPIC_API_KEY`：Planner 的 API 金鑰，產品由 `src/moto_copilot/product/keys.py` 的 `load_api_key` 讀取（環境變數優先於 `.env`）。
- `CWA_API_KEY`：氣象署的授權碼，只有結構探測（`experiments/cwa_probe/probe.py --key-env-name CWA_API_KEY`）使用；產品不讀取氣象署的授權碼（D-43）。

不要把金鑰寫進命令列、設定檔或任何追蹤中的檔案。

## Demo

**Demo site（公開網站）：<https://moto-touring-copilot.streamlit.app/>。** 2026-12-18 部署於 Streamlit Community Cloud，免登入，內容是示範入口 `app/demo.py`；部署方式、部署後的檢查與限制見 [docs/demo-site.md](docs/demo-site.md)。12 小時沒有流量時網站會休眠，按頁面上的「Yes, get this app back up!」喚醒，稍候再操作。請不要在欄位中輸入住址或其他個人資料：輸入的文字會送到雲端主機處理（見「資料與隱私」）。正式入口沒有部署。

操作步驟（demo site 與本機相同）：

1. 開啟 demo site，或以上面的指令在本機啟動示範入口。
2. 在「示範情境（模擬）」選一個情境，按「載入情境」，再按「規劃」。需要追問的情境，回答後按「回覆並繼續規劃」。
3. 頁面是寬版的兩區版面（MVP+，`85a5c5a`）：以上的操作都在左側的 Mission Input，規劃的進度、追問與路線摘要也在左側；結果在右側的 Trip Result 區。「Trip Result」分頁是計畫狀態、Departure Clock、時間的指標、Daylight Window、路線與說明、採用的條件、加油安排、天氣與來源證據；「Validation & Replanning」分頁是 Mission Validation、Validation Matrix、逐條規則結果、全部候選與重新規劃紀錄。這些圖只呈現 Validator 已經算出的結果，不另外做判定。
4. 各畫面的擷圖與 17 個示範情境的結果見[介面操作說明](docs/final/ui-guide/index.html)；示範入口的操作順序與台詞見[示範操作稿](docs/final/live-demo-script.md)。

示範入口的畫面全部是合成的資料，Planner 的回覆是預先寫好的腳本，全頁標「模擬」。結果只顯示程式如何處理這些輸入：它不是實際執行，不是語言模型的實際表現，也不是實驗結果。示範入口不呼叫路線服務、語言模型或任何 API，也不讀取上傳的檔案；情境中的目標路線 GPX 也是合成的，路徑欄位不能修改。示範入口的 Snapshot Mode 固定開啟；示範情境沒有逐段的降雨機率。

## 資料來源與授權

| 資料 | 用途 | 出處與授權 | 在 repo 中 |
| --- | --- | --- | --- |
| 中油加油站資料 | 加油站的位置、營業中與營業時間（規則 2） | 台灣中油股份有限公司「台灣中油公司加油站服務資訊」（政府資料開放平臺 data.gov.tw dataset 6065，`https://data.gov.tw/dataset/6065`），依政府資料開放授權條款－第1版使用；資料集更新日期 2024-05-24，2026-11-28 取得 | 站點快照 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`（出處與授權寫在它的 `source` 與 `attribution` 欄位）。資料集只記授權代碼，代碼與條款的對應是推定；內容可能已過時；台塑的加油站不在其中 |
| 鄉鎮市區界線 | 路段對應鄉鎮，用來查鄉鎮的預報（規則 3） | 內政部國土測繪中心 鄉鎮市區界線(TWD97經緯度)（data.gov.tw 資料集 7441，版本 1140318），授權記為政府資料開放授權條款－第1版（`https://data.gov.tw/license`）；資料集只記授權代碼 1，代碼與條款的對應是推定 | 不在 repo 中：轉換後的鄉鎮檔放在 repo 之外，不進 git。重新產生：取得資料集 7441（版本 1140318）的檔案，以 `src/moto_copilot/routes/boundary_import.py` 的 `convert_boundaries` 轉換 |
| 中央氣象署開放資料（鄉鎮天氣預報、日出日沒時刻） | 抵達時段的降雨機率（規則 3）、民用暮光終（規則 1） | 提供機關／交通部中央氣象署　資料名稱：鄉鎮天氣預報、日出日沒時刻（A-B0062-001）；依政府資料開放授權條款－第1版釋出；授權條款：`https://data.gov.tw/license`。各檔使用的資料集代號見 `experiments/cwa_probe/results/ATTRIBUTION.md` 與 `experiments/e2/bank/ATTRIBUTION.md`。需要授權碼；每個授權碼的請求上限 NOT VERIFIED（使用說明所連結的文件沒有取得） | 結構探測（含 W-LIVE-2 的兩次、W-LIVE-3 與 W-LIVE-4 各一次；W-LIVE-2、3 是 B3 上的紀錄）與 E2 真實預報取得的摘要在 `experiments/cwa_probe/results/`；E2 的題庫與標準答案中由預報導出的值在 `experiments/e2/bank/`；原始回應與預報快照不進 git |
| 知識庫 KB-v1 | Planner 說明的出處（10 個條目） | 發布者是交通部中央氣象署（9 個條目）與政府資料開放平臺（資料提供：台灣中油股份有限公司；1 個條目）；2026-12-04 取得，每個條目的出處網址寫在條目的 `source` 欄位 | `src/moto_copilot/kb/content/kb-v1.json`。畫面在「出處」下顯示條目的標題與位置，不顯示出處網址或發布者；網址可以由條目的 `doc_id` 在這個檔中找到 |
| 公路與地標詞彙表 VOCAB-v1 | 理解行程描述中的公路與地標（19 個選項） | 8 個出處都是維基百科條目，2026-12-04 取得；不是官方資料。台21 的別名比詞彙表中那一段（RD-05）的範圍寬 | `src/moto_copilot/kb/content/vocabulary-v1.json`（只有代號、名稱、別名與公路進入端的名稱，沒有座標） |
| OpenStreetMap 的資料（經路線服務與地名查詢） | 由公開地標產生實際道路路線；E2 的路線、道路名稱與里程 | 地圖資料 © OpenStreetMap 貢獻者（© OpenStreetMap contributors），以 Open Database License（ODbL）提供：<https://www.openstreetmap.org/copyright>。路線由 FOSSGIS e.V. 營運的公開 Valhalla 路線服務計算，地名由 Nominatim 查詢；地圖資料的錯誤可在 <https://www.openstreetmap.org/fixthemap> 回報。`experiments/e2/bank/` 中由 OpenStreetMap 導出的部分（道路名稱、路線的里程、各路段的累計距離與依道路名稱所作的國道核對結果）依 ODbL 提供。OSMF 的 Attribution Guidelines 頁沒有取得，上面的寫法依已取得的 copyright 頁與 FOSSGIS 的使用條件。介面在路線來自路線服務時，於路線確認區塊的最後顯示同樣的出處與兩個連結 | 路線快照、路線目錄與地標的座標放在 repo 之外，不公開。路線快照由 `src/moto_copilot/routing/` 的路線服務 client 取得，需要網路與專題負責人的授權 |

降雨機率是預報時段的機率，不是抵達那一刻的預報，也不是官方的警特報。模擬的資料（例如路況事件的情境檔、E2 的模擬天氣情境）一律標示為模擬，不是真實的公告或氣象署的預報。

知識庫的深度有已知的缺口：沒有公路局的山區道路與管制資訊（規則 4 沒有對應的條目）、騎乘安全中沒有休息的條目、油量與續航只有營業時間、車款規格依 D-41 不納入；深度是否足夠由專題負責人向老師確認（D-53）。細節見 [DESIGN.md](DESIGN.md) 的 §7 與 §12。

**路線服務的請求頻率與 User-Agent。** 自 `b16c15b` 起，送往路線服務的請求在同一個主機的兩次請求之間至少間隔 1 秒、依序送出，User-Agent 是可以識別本專題的固定字串（D-49；`src/moto_copilot/routing/http_transport.py` 的 `WIRE_USER_AGENT`）；`src/moto_copilot/routing/valhalla.py` 的 `USER_AGENT` 是 client 層的值，實際送出的值由 `http_transport` 決定。在這之前的偏離照實揭露：E2 的資料準備取得路線快照時，請求的頻率曾超過公開伺服器每秒 1 個請求的使用條件；E1、E2 對地名查詢與路線服務送出的 User-Agent 是不含個人或專案資訊的通用名稱，不是可識別應用程式的名稱。E1、E2 以凍結的 commit 重現；在目前的程式上重跑取得步驟會送出新的 User-Agent、會被節流，也需要另外的網路授權。細節見 DESIGN.md 的 §12。

## 資料與隱私

- 騎士的原始 GPX 含住家附近的位置。原始 GPX 與由它導出的私有資料不進版控（見 `.gitignore`）。
- **歷史 GPX 保存區。** 正式入口上傳的歷史 GPX 與由它建立的配速表，存在設定檔的 `profile_store` 所指的資料夾；產品沒有預設的位置。這個資料夾要放在不進版控的地方（W-LIVE-2 使用的是 `.gitignore` 排除的私有資料夾，D-47；這是 B3 上的紀錄）。單一檔案的上限是 50 MB；重複的上傳只在位元組相同或軌跡點相同時才被認出。介面沒有刪除已上傳行程或 Profile 的功能：要刪除資料，停止伺服器之後刪除整個保存區資料夾。
- **保存區不一致時的手動處理**（畫面顯示「Profile 的保存資料不一致……請依 README 的說明處理」時）。程式不會自動恢復；以下步驟沒有以真實資料驗證過（`docs/governance/records/decisions/derivation-spec-ing.md` 的 CL-ING-5）：
  1. 確定沒有 app 或 `seed` 正在執行，才移除保存區中的 `store.lock`。
  2. 更新失敗之後，先以同一組檔再更新一次。
  3. 仍然不一致或更新一直失敗時：先校正系統時鐘；把整個保存區資料夾備份；然後只保留 `store.json`、`store.json` 中 `pace` 行程的雜湊所對應的 `gpx/` 檔，以及 `store.json` 的 `pace_version` 所對應的 `rows/` 與 `pace/` 檔，其他檔（含 `store.json.*.tmp` 暫存檔、其他版本的 `rows/` 與 `pace/` 檔）都移出保存區。
  4. 仍然不一致時，以新的空資料夾重新建立保存區（`seed` 或重新上傳）。

  保存區不一致的期間，畫面不顯示涵蓋度摘要，保存的配速表也不會用於規劃；已有的規劃結果標示為過期（同一份 record 的 CL-ING-10）。
- **送往第三方的內容。** 依設計（NFR2），私有 GPX 與住家位置不送到第三方。實際送出的是：
  - Planner（Anthropic 的 API）：騎士輸入的行程文字、結構化的條件、檢索到的知識庫條目，以及不含座標與軌跡點的工具輸出。
  - 氣象署：只有結構探測送出請求（資料集代號與日期等查詢條件）；產品本身不呼叫氣象署。
  - 路線服務：`live` 模式把被引用的地標與出發錨點的座標（不含名稱或代號）送往 FOSSGIS e.V. 的公開 Valhalla 服務，所以出發錨點應該是公開地標，不是住家。新的路線快照寫入設定的快照資料夾、不進 git，30 天內同樣的請求重用快照。沒有任何 work item 被授權以真實的錨點送出 `live` 請求（NOT RUN）；Snapshot Mode 只讀已保存的路線快照，不送出請求。
- **公開的 demo site。** 訪客在欄位中輸入的文字會送到 Streamlit Community Cloud 的主機（在美國）處理；程式不把它寫成檔案，也不送給語言模型或路線服務。網站只放示範入口，沒有上傳 GPX 的元件，也不含任何騎士的資料；平台會收集 Streamlit 的使用統計。細節見 [docs/demo-site.md](docs/demo-site.md)。
- 行程描述送出前，以樣式比對擋下門牌與座標的常見寫法。它擋不住所有的寫法，也會誤擋與門牌同形的道路寫法；限制見 [DESIGN.md](DESIGN.md) 的 §12。
- E1 Lite 進 git 的只有公開的彙總結果表（不含行程代號、座標或檔名）。E2 進 git 的結果檔只有計數與比率。E2 的路線只用公開地標之間的路線；E2 的執行使用由配速行程導出的研究用配速表（不進 git），由它算出的值進 git 的只有標準答案中每題的四個秒數（專題負責人的決定 D-30）。W-LIVE-2～4 的執行結果進 git 的只有 worklog、審查紀錄與氣象署的結構摘要（W-LIVE-2、3 是 B3 上的紀錄，W-LIVE-4 是 B4 上的紀錄）；設定檔、錨點檔、快照、PlanResult 與畫面擷取都在 repo 之外。

## AI 使用

- Proposal 階段依課程規範使用 AI 工具輔助研究、撰寫與製作，使用方式與驗證說明見 Proposal 的附錄 A（原稿：[docs/proposal/source/05-ai-usage.md](docs/proposal/source/05-ai-usage.md)）。
- 實作與文件由 AI coding agents 依 Minimal Operational Governance v2.2 進行，規則見 [docs/governance/project-bindings.md](docs/governance/project-bindings.md)，每一項工作的紀錄與獨立審查的紀錄在 `docs/governance/records/`。
- 產品的 Planner 使用 Claude（PD-5 選定 `claude-sonnet-5-5`）。它的三個 LLM 步驟以真實 API 執行過一次技術檢查（示範入口的 17 個合成案例），E2 的三組也以同一個模型執行；正式入口的 Planner 在 W-LIVE-2～4 以真實 API 執行過（W-LIVE-2、3 是 B3 上的紀錄，W-LIVE-4 是 B4 上的紀錄；見結果摘要；說明可能含內部欄位名稱，見 `DESIGN.md` §12）。

## 選題與 Proposal 原稿

Proposal 的 Markdown 原稿在 [docs/proposal/source/](docs/proposal/source/)。選題過程與範圍決策的紀錄在課程 repo：[yotsubamomo/aiot-classwork](https://github.com/yotsubamomo/aiot-classwork) 的 `final_project/`。
