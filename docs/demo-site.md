# Demo site：部署到 Streamlit Community Cloud

**現況（2026-12-18）：部署設定已備妥，尚未部署，沒有網址。** 部署由專題負責人以自己的帳號進行。

要部署的只有示範入口 `app/demo.py`：資料全部是合成的，Planner 的回覆是預先寫好的腳本，不呼叫模型，不需要任何金鑰。畫面上的結果是模擬，不是實際執行，也不是實驗結果。正式入口 `app/main.py` 不部署。

## 部署用的檔案

| 檔案 | 作用 |
| --- | --- |
| `requirements.txt`（根目錄） | `-e .` 安裝本 repo 的 `moto_copilot` 與它的相依套件，所以雲端不需要 `PYTHONPATH`；`streamlit==1.67.0` 與 `pyproject.toml` 的 `ui` 相同，改版本時兩處一起改 |
| `.streamlit/config.toml`（根目錄） | 主題與伺服器設定，與本機共用。Community Cloud 從根目錄讀取它，並以自己的值覆寫其中幾項（見「限制」） |

## 部署前

- `requirements.txt` 必須已經在 GitHub 的 `main` 上（合併之後才部署）。
- 使用的 GitHub 帳號要有這個 repo 的 admin 權限。

## 部署步驟

1. 開啟 `https://share.streamlit.io`，以 GitHub 帳號登入，授權它讀取公開的 repo。
2. 按右上角的「Create app」，選「Yup, I have an app」。
3. 填入：

   | 欄位 | 內容 |
   | --- | --- |
   | Repository | `yotsubamomo/moto-touring-copilot` |
   | Branch | `main` |
   | Main file path | `app/demo.py` |
   | App URL | 可以不填（自動產生），或自訂子網域 |

4. 按「Advanced settings」：**Python version 選 3.11**（預設是 3.12；3.11 與開發環境相同）。選單沒有 3.11 時用 3.12，兩個版本都在乾淨環境測過。**Secrets 留空，不要貼上任何金鑰。** 按「Save」。
5. 按部署按鈕（Deploy），等候安裝套件；右側會顯示紀錄。

## 部署後的檢查

- [ ] 以沒有登入的瀏覽器視窗開啟網址，頁面能顯示。
- [ ] 頁面上方有「模擬」標示與「示範模式：畫面上的資料全部是合成的」的說明。
- [ ] 選「示範：可行的計畫（附上 Planner 的補充說明）」→「載入情境」→「規劃」：結果是 FEASIBLE。
- [ ] 選「示範：重新規劃兩次之後仍然不可行」→「載入情境」→「規劃」：結果是不可行，並列出原因。
- [ ] 展開「騎士 Profile 與歷史 GPX」：沒有上傳元件，顯示「示範模式不提供歷史 GPX 的上傳」。
- [ ] 以上都正常之後，才把網址寫進 README 的「Demo」段落，並改掉「快速示範（本機）」中「目前不提供公開的 demo site」那一句與本檔開頭的現況。

## 部署失敗時

- **紀錄顯示找不到 `moto_copilot`，或 `-e .` 安裝失敗**：確認部署的 branch 含根目錄的 `requirements.txt`，而且 `app/` 內沒有另一個相依檔（入口旁邊的相依檔會優先）。
- **套件安裝完成，但健康檢查失敗或頁面連不上**：可能的原因是 `.streamlit/config.toml` 的 `server.address = "localhost"`。官方文件沒有說明 Community Cloud 如何處理這一項，本專題也還沒有在雲端驗證（NOT VERIFIED）。**不要直接刪掉這一行**：它使本機的正式入口只聽自己的電腦。保留紀錄，另外開一個修正。可行的做法是為 demo site 建立單獨的入口資料夾，在裡面放只給它用的 `.streamlit/config.toml`（入口旁邊的設定優先於根目錄的設定）。

## 下架

在 `https://share.streamlit.io` 的 app 清單按該 app 的「⋮」→「Delete」，輸入確認字串後刪除。只想暫時不公開時，在 App settings 的「Sharing」改成只有指定的人可以檢視。下架後把 README 的「Demo」段落改回沒有網址的寫法。

## 公開之後的資料

- 示範入口沒有檔案上傳元件，歷史 GPX 無法上傳；目標路線 GPX 的路徑欄位不能修改，也不會開啟任何檔案。
- 訪客在「行程描述」等欄位輸入的文字會送到雲端主機處理，主機在美國。程式不把它寫成檔案，也不送給語言模型或路線服務。請不要輸入住址或其他個人資料。
- 程式唯一寫入的檔案是主機暫存資料夾中的合成路線快照。
- 由公開的 repo 部署的 app 預設是公開的，任何人都可以開啟。

## 限制

以下取自官方文件（2026-12-18 查閱）：

- 12 小時沒有流量，app 會休眠；訪客按「Yes, get this app back up!」可以喚醒。報告或評分之前先開啟一次。
- 資源有上限（文件記載的是 2024 年 2 月的數字：CPU 最多 2 核心、記憶體最多 2.7 GB），可能變動。
- 平台會覆寫部分設定：`client.showErrorDetails = false`、`runner.fastReruns = true`、`server.runOnSave = true`、`server.enableXsrfProtection = false`、`browser.gatherUsageStats = true`。所以公開網站會送出 Streamlit 的使用統計，與本機不同。
- 推送到 `main` 之後 app 會自動更新；相依檔改變時會重新安裝。

來源：[部署](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)、[相依檔](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)、[檔案位置](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization)、[限制](https://docs.streamlit.io/deploy/streamlit-community-cloud/status)、[管理與休眠](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)、[分享](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app)、[刪除](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/delete-your-app)、[安全](https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/trust-and-security)。

乾淨環境的測試結果與未驗證的項目見 [worklog](governance/records/worklog/20261218-demo-prep.md)。
