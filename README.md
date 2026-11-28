# Moto Touring Copilot 重機旅遊規劃顧問

物聯網應用與資料分析（AIoT-DA）期末專題。騎士用一段文字描述想去的一日行程，本專題的設計是：依騎士自己歷史 GPX 的配速估計各段的抵達時間，檢查日照、油量、天氣與路況，回答「照我的騎法，幾點出發才能在天黑前回到出發點、中途在哪裡加油、哪一段有風險」，並說明每一項建議的依據。

- **一個 Planner LLM＋確定性工具＋獨立的 Validator。** Planner 是唯一的 LLM，負責理解行程描述、追問與撰寫說明。路線、配速與 ETA、油量、天氣等數值由確定性的工具計算，計畫中的數值由主程式從工具輸出填入，不由 Planner 填寫；候選出發時間由程式依固定規則產生，不由 Planner 決定。Validator 不含 LLM，以規則 1–5 檢查計畫並決定計畫狀態，Planner 不能改寫它的結果。
- **個人配速的典型與保守估計。** 典型抵達時間 `ETA_typ` 來自騎士自己的配速表；保守抵達時間 `ETA_safe` 再加上安全餘裕。`ETA_safe` 是保守估計，不是百分位數，也沒有涵蓋率的保證。本專題不宣稱個人配速比 Google Maps 或一般導航準確。
- **天氣規則是自訂的提醒。** 規則 3 把檢查範圍內降雨機率 ≥70% 的路段視為高降雨機率路段。這是本專題自訂的提醒，不是官方的警特報，也不代表降雨強度。

MVP 的架構（①～⑧）、Flowchart 與 Algorithm 1 見 [DESIGN.md](DESIGN.md) 的 §3、§3.1 與 §8。

## 目前狀態（截至 2026-11-28，程式基線 `b4ed9c6`）

- **已實作（以合成資料測試）**：資料契約、GPX 的裁切與切段、路線快照與國道檢查、路段對應鄉鎮、配速與 ETA、油量計算、氣象署預報與民用暮光終的解析、加油站快照、路況事件的情境檔、Validator 的規則 1–5（規則 3 的產品判定由預報與路段對應鄉鎮得到）、結果的 Schema 與固定文字、Planner 的主程式，以及 E2 的程式（題庫格式、Oracle、三組的執行、指標）。Planner 的 LLM 步驟在產品中只以腳本化的 transport 測試；規則 3 的產品判定目前只接到 E2 的程式。
- **示範入口** `app/demo.py` 是示範（模擬）：合成資料、腳本化的 Planner，不是實際執行，也不呼叫任何 API。
- **正式入口** `app/main.py` 在 v1 按「規劃」只會列出缺少的元件，**不能規劃**；預報、加油站快照與規則 3 都還沒有接到這個入口。
- **執行過的實驗與技術檢查**：E1 Lite 已依凍結的分析計畫正式執行一次，結果見 [DESIGN.md](DESIGN.md) 的 §11。氣象署的結構探測、Planner 的真實 API 技術檢查（17 個合成案例）都是技術檢查，不是 E1 Lite 或 E2 的結果，也不是產品的驗證。
- **NOT RUN 與尚未實作**：E2 的 Pilot 與正式執行 NOT RUN，E2 沒有任何結果；E2 的程式、提示與設定已凍結（第一階段），題庫與資料還在準備。產品中預報的即時取得、介面的天氣顯示、知識庫、歷史 GPX 的上傳與 Profile 更新、正式入口的設定都尚未實作。
- 逐項的現況、缺少的條件與由誰解決，見 [DESIGN.md](DESIGN.md) 的 §9.7。

## 文件

| 文件 | 說明 |
| --- | --- |
| [DESIGN.md](DESIGN.md) | 系統設計：需求、架構、元件、資料、方法、演算法、實作對應與現況（§9.7）、執行方式（§10）、結果與限制 |
| [Proposal（PDF）](docs/proposal/proposal.pdf) | 完整提案：Abstract、Introduction、Related Work、Deep Research、Proposed Scheme |
| [Proposal 簡報（PPTX）](docs/proposal/proposal-slides.pptx) | 16 頁，逐字稿在備忘稿 |
| [Proposal 簡報影片（YouTube）](https://youtu.be/9ZBrHomaZoI) | 9 分 59 秒，AI 語音旁白，字幕內嵌 |

Proposal 描述的是 Scope Reduction 之前的設計；MVP 以 DESIGN.md 為準，差異記錄在 DESIGN.md 的 §13.1 與 §13.5。

## 安裝（Installation）

只在 Windows、Git Bash、Python 3.11.2 上執行過。其他作業系統與 Python 版本 NOT VERIFIED；`pyproject.toml` 的 `requires-python = ">=3.11"` 只是宣告，3.13 以後的版本沒有執行過。

在 repo 根目錄、Git Bash 下建立虛擬環境並安裝套件（需要連到 PyPI；不需要任何 API 金鑰）：

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"
```

這三項是 `pyproject.toml` 的依賴與 `dev`、`ui` 兩個 extras（Streamlit 固定為 1.67.0）。這兩行在 2026-11-27 於全新的 checkout 與全新的虛擬環境中照文字執行過；之後 `pyproject.toml` 沒有變更（DESIGN.md 的 §10）。

## 執行（How to Run）

以下指令都在 repo 根目錄、Git Bash 下執行，都不需要金鑰，也不讀取私有的騎乘資料；2026-11-28 都照文字執行過（DESIGN.md 的 §10）。

測試（只用合成資料，不連網）：

```bash
.venv/Scripts/python.exe -m pytest -q
```

資料契約的檢查（合成的 fixture；四個項目都顯示 `OK`）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json
```

示範入口（見下一節 Demo）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py
```

正式入口（v1 不能規劃：按「規劃」只會列出缺少的元件）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py
```

兩個入口啟動後，以瀏覽器開啟終端機顯示的網址（預設是 `http://localhost:8501`），在終端機按 Ctrl+C 停止。`.streamlit/config.toml` 使伺服器只聽 `localhost`、不送使用統計，也不自動開啟瀏覽器。

UI 原型（G3 凍結的靜態 HTML，沒有連到程式）：用瀏覽器直接開啟 `prototype/index.html`，或啟動本機的靜態伺服器後開啟 `http://127.0.0.1:8765/`：

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory prototype
```

需要私有騎乘資料、金鑰、付費 API 或對外網路的指令（以真實 GPX 重建配速資料、E1 Lite、氣象署的結構探測、Planner 的真實 API 技術檢查、E2、C3 的真實 API 測試）都不列在這裡；它們的形式、狀態與所需的授權見 [DESIGN.md](DESIGN.md) 的 §10。

## Demo

1. 以上面的指令啟動示範入口。
2. 在「示範情境（模擬）」選一個情境，按「載入情境」，再按「規劃」。需要追問的情境，回答後按「回覆並繼續規劃」。

示範入口的畫面全部是合成的資料，Planner 的回覆是預先寫好的腳本，全頁標「模擬」。結果只顯示程式如何處理這些輸入：它不是實際執行，不是語言模型的實際表現，也不是實驗結果。示範入口不呼叫路線服務、語言模型或任何 API，也不讀取上傳的檔案；情境中的目標路線 GPX 也是合成的。正式入口在 v1 還不讀取目標 GPX；目標 GPX 的折返位置輸入（命令列或介面）尚未實作。

## 資料來源與授權

| 資料 | 用途 | 出處與授權 | 在 repo 中 |
| --- | --- | --- | --- |
| 中油加油站資料 | 加油站的位置、營業中與營業時間（規則 2） | 台灣中油股份有限公司「台灣中油公司加油站服務資訊」（政府資料開放平臺 data.gov.tw dataset 6065，`https://data.gov.tw/dataset/6065`），依政府資料開放授權條款－第1版使用；資料集更新日期 2024-05-24，2026-11-28 取得 | 站點快照 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`（出處與授權寫在它的 `source` 與 `attribution` 欄位）。資料集只記授權代碼，代碼與條款的對應是推定；內容可能已過時；台塑的加油站不在其中 |
| 鄉鎮市區界線 | 路段對應鄉鎮，用來查鄉鎮的預報（規則 3） | 內政部國土測繪中心 鄉鎮市區界線(TWD97經緯度)（data.gov.tw 資料集 7441，版本 1140318），授權記為政府資料開放授權條款－第1版（`https://data.gov.tw/license`）；資料集只記授權代碼 1，代碼與條款的對應是推定 | 不在 repo 中：轉換後的鄉鎮檔放在 repo 之外，是否進 git 還沒有決定 |
| 中央氣象署開放資料（鄉鎮天氣預報、日出日沒時刻） | 抵達時段的降雨機率（規則 3）、民用暮光終（規則 1） | 中央氣象署開放資料平臺（opendata.cwa.gov.tw），需要授權碼。授權條款與出處的寫法在紀錄中還沒有寫定（NOT VERIFIED） | 只有結構探測的摘要 `experiments/cwa_probe/results/`；原始回應不進 git |
| 路線服務與地名查詢 | 由公開地標產生實際道路路線（OpenStreetMap 的資料） | 公開的 Valhalla 伺服器與 Nominatim；只在技術檢查與 E2 的資料準備中以公開地標送出少量請求。授權與出處的寫法在紀錄中還沒有寫定（NOT VERIFIED） | 路線快照與地標的座標放在 repo 之外 |

降雨機率是預報時段的機率，不是抵達那一刻的預報，也不是官方的警特報。模擬的資料（例如封路情境、模擬天氣情境）一律標示為模擬，不是真實的公告或氣象署的預報。

## 資料與隱私

- 騎士的原始 GPX 含住家附近的位置。原始 GPX 與由它導出的私有資料不進版控（見 `.gitignore`）。
- 依設計（NFR2），私有 GPX 與住家位置不送到第三方（路線服務、地名查詢與語言模型都算第三方）；對路線服務與地名查詢的請求只使用公開地標；送給語言模型的只有騎士輸入的行程文字、結構化的條件，以及不含座標與軌跡點的工具輸出。
- 行程描述送出前，以樣式比對擋下門牌與座標的常見寫法。它擋不住所有的寫法，也會誤擋與門牌同形的道路寫法；限制見 [DESIGN.md](DESIGN.md) 的 §12。
- E1 Lite 進 git 的只有公開的彙總結果表（不含行程代號、座標或檔名）。
- 本 README 的步驟都不需要 API 金鑰。需要金鑰的指令只在 DESIGN.md 的 §10；金鑰只放在未追蹤的 `.env`，由專題負責人填入。

## AI 使用

- Proposal 階段依課程規範使用 AI 工具輔助研究、撰寫與製作，使用方式與驗證說明見 Proposal 的附錄 A（原稿：[docs/proposal/source/05-ai-usage.md](docs/proposal/source/05-ai-usage.md)）。
- 實作與文件由 AI coding agents 依 Minimal Operational Governance v2.2 進行，規則見 [docs/governance/project-bindings.md](docs/governance/project-bindings.md)，每一項工作的紀錄與獨立審查的紀錄在 `docs/governance/records/`。
- 產品的 Planner 使用 Claude（PD-5 選定 `claude-sonnet-5-5`）。它的三個 LLM 步驟以真實 API 執行過一次技術檢查（示範入口的 17 個合成案例）；正式入口還沒有接上真實的呼叫。

## 選題與 Proposal 原稿

Proposal 的 Markdown 原稿在 [docs/proposal/source/](docs/proposal/source/)。選題過程與範圍決策的紀錄在課程 repo：[yotsubamomo/aiot-classwork](https://github.com/yotsubamomo/aiot-classwork) 的 `final_project/`。
