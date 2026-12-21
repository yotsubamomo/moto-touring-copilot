# Demo site（Streamlit Community Cloud）

**現況：2026-12-18 已部署，網址 <https://moto-touring-copilot.streamlit.app/>。** 由 GitHub repo `yotsubamomo/moto-touring-copilot` 的 `main`（PR #112 合併之後）部署，Python 3.11，Secrets 留空，免登入就能開啟。

部署的只有示範入口 `app/demo.py`：資料全部是合成的，Planner 的回覆是預先寫好的腳本，不呼叫模型，不需要任何金鑰。畫面上的結果是模擬，不是實際執行，也不是實驗結果。正式入口 `app/main.py` 不部署。

## 部署後的檢查（2026-12-18，已完成）

- [x] 免登入連線：頁面回應 HTTP 200，健康檢查 200。
- [x] 頁面有「模擬」標示與合成資料的說明。
- [x] 可行的示範情境：載入並規劃後是 FEASIBLE。
- [x] 不可行的示範情境：載入並規劃後是 INFEASIBLE，並列出原因。
- [x] 沒有檔案上傳元件。
- [x] `.streamlit/config.toml` 的 `server.address = "localhost"` 沒有造成問題（部署前是 NOT VERIFIED）。

網址另外寫在四處：`README.md`、`DESIGN.md`、DIC3（`docs/final/dic3/`）與繳交版簡報的最後一頁。DIC3 與簡報的繳交版自 2026-12-21 起是 `docs/final/group-11/` 的第 11 組版本，網址相同。

只檢查了上面兩個示範情境，沒有在網站上逐一執行全部 17 個。紀錄是 [`decision-20261127-acceptor-authorizations.md`](governance/records/decisions/decision-20261127-acceptor-authorizations.md) 的 D-119。

## 部署用的檔案

| 檔案 | 作用 |
| --- | --- |
| `requirements.txt`（根目錄） | `-e .` 安裝本 repo 的 `moto_copilot` 與它的相依套件，所以雲端不需要 `PYTHONPATH`；`streamlit==1.67.0` 與 `pyproject.toml` 的 `ui` 相同，改版本時兩處一起改 |
| `.streamlit/config.toml`（根目錄） | 主題與伺服器設定，與本機共用。Community Cloud 從根目錄讀取它，並以自己的值覆寫其中幾項（見「限制」） |

## 重新部署

平常不需要重新部署：推送到 `main` 之後 app 會自動更新。下架之後要再上線，或換帳號部署時，才用以下步驟。

### 部署前

- `requirements.txt` 必須已經在 GitHub 的 `main` 上。
- 使用的 GitHub 帳號要有這個 repo 的 admin 權限。

### 部署步驟

1. 開啟 `https://share.streamlit.io`，以 GitHub 帳號登入，授權它讀取公開的 repo。
2. 按右上角的「Create app」，選「Yup, I have an app」。
3. 填入：

   | 欄位 | 內容 |
   | --- | --- |
   | Repository | `yotsubamomo/moto-touring-copilot` |
   | Branch | `main` |
   | Main file path | `app/demo.py` |
   | App URL | 可以自訂子網域；目前的是 `moto-touring-copilot` |

4. 按「Advanced settings」：**Python version 要手動選 3.11**（2026-12-18 部署時，畫面的預設是 3.14，沒有測過；3.11 與開發環境相同）。選單沒有 3.11 時用 3.12，兩個版本都在乾淨環境測過。**Secrets 留空，不要貼上任何金鑰。** 按「Save」。
5. 按部署按鈕（Deploy），等候安裝套件；右側會顯示紀錄。
6. 重做一次上面「部署後的檢查」：以沒有登入的瀏覽器視窗開啟；可行的情境選「示範：可行的計畫（附上 Planner 的補充說明）」，不可行的情境選「示範：重新規劃兩次之後仍然不可行」，各按「載入情境」再按「規劃」。網址有改變時，同步改上面列出的四處文件。

### 部署失敗時

- **紀錄顯示找不到 `moto_copilot`，或 `-e .` 安裝失敗**：確認部署的 branch 含根目錄的 `requirements.txt`，而且 `app/` 內沒有另一個相依檔（入口旁邊的相依檔會優先）。
- **套件安裝完成，但健康檢查失敗或頁面連不上**：先看紀錄。`.streamlit/config.toml` 的 `server.address = "localhost"` 在 2026-12-18 的部署中沒有造成問題；官方文件沒有說明平台如何處理這一項，平台日後改變時才需要懷疑它。**不要直接刪掉這一行**：它使本機的正式入口只聽自己的電腦。需要修正時，可行的做法是為 demo site 建立單獨的入口資料夾，在裡面放只給它用的 `.streamlit/config.toml`（入口旁邊的設定優先於根目錄的設定）。

## 下架

在 `https://share.streamlit.io` 的 app 清單按該 app 的「⋮」→「Delete」，輸入確認字串後刪除。只想暫時不公開時，在 App settings 的「Sharing」改成只有指定的人可以檢視。下架後，把「部署後的檢查」列出的四處文件改回沒有網址的寫法。

## 公開之後的資料

- 示範入口沒有檔案上傳元件，歷史 GPX 無法上傳；目標路線 GPX 的路徑欄位不能修改，也不會開啟任何檔案。
- 訪客在「行程描述」等欄位輸入的文字會送到雲端主機處理，主機在美國。程式不把它寫成檔案，也不送給語言模型或路線服務。請不要輸入住址或其他個人資料。
- 程式唯一寫入的檔案是主機暫存資料夾中的合成路線快照。
- 由公開的 repo 部署的 app 預設是公開的，任何人都可以開啟。

## 限制

以下取自官方文件（2026-12-18 查閱）：

- 12 小時沒有流量，app 會休眠；訪客按「Yes, get this app back up!」可以喚醒。評分或示範之前先開啟一次。
- 資源有上限（文件記載的是 2024 年 2 月的數字：CPU 最多 2 核心、記憶體最多 2.7 GB），可能變動。
- 平台會覆寫部分設定：`client.showErrorDetails = false`、`runner.fastReruns = true`、`server.runOnSave = true`、`server.enableXsrfProtection = false`、`browser.gatherUsageStats = true`。所以公開網站會送出 Streamlit 的使用統計，與本機不同。
- 推送到 `main` 之後 app 會自動更新；相依檔改變時會重新安裝。

來源：[部署](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)、[相依檔](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)、[檔案位置](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization)、[限制](https://docs.streamlit.io/deploy/streamlit-community-cloud/status)、[管理與休眠](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)、[分享](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app)、[刪除](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/delete-your-app)、[安全](https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/trust-and-security)。

部署前在乾淨環境的測試結果見 [worklog](governance/records/worklog/20261218-demo-prep.md)；該檔的「尚未部署」與 NOT VERIFIED 是部署之前的紀錄。
