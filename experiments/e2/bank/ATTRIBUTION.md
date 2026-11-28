# 資料出處與授權（Attribution）

本目錄放 E2 的題庫、標準答案、Pilot 的題目與答案、Rider Profile 與詞彙檔（SPEC-E2 BK-1）。其中部分內容由下列外部資料導出，依各資料的授權標示如下。

## OpenStreetMap

- 地圖資料 © OpenStreetMap 貢獻者（© OpenStreetMap contributors），以 Open Database License（ODbL）提供：<https://www.openstreetmap.org/copyright>
- E2 的路線由 FOSSGIS e.V. 營運的公開 Valhalla 路線服務，以 OpenStreetMap 的資料計算。地圖資料的錯誤可在 <https://www.openstreetmap.org/fixthemap> 回報。
- **本目錄的檔中，由 OpenStreetMap 導出的部分（道路名稱、路線的里程、各路段的累計距離，以及依道路名稱所作的國道核對結果）依 ODbL 提供。**
- 路線快照與路線目錄等原始資料不在本 repo 中，也不公開。

## 中央氣象署

- 提供機關／交通部中央氣象署　資料名稱：鄉鎮天氣預報（F-D0047-021、F-D0047-023、F-D0047-089、F-D0047-091）、日出日沒時刻（A-B0062-001）
- 依政府資料開放授權條款－第1版釋出
- 授權條款：<https://data.gov.tw/license>

上面三項是本專案對中央氣象署資料的顯名聲明。本目錄的檔中由中央氣象署資料導出的內容，來自下列資料集（同一格式）：

- 提供機關／交通部中央氣象署　資料名稱：鄉鎮天氣預報（F-D0047-021、F-D0047-023、F-D0047-073、F-D0047-075）、日出日沒時刻（A-B0062-001）
- 依政府資料開放授權條款－第1版釋出
- 授權條款：<https://data.gov.tw/license>

E2 的題目只用經過南投縣（F-D0047-021、F-D0047-023）與臺中市（F-D0047-073、F-D0047-075）的路線；預報在 2026-11-29 取得。

## 台灣中油加油站資料

加油站資料來源：台灣中油股份有限公司「台灣中油公司加油站服務資訊」（政府資料開放平臺 data.gov.tw dataset 6065，https://data.gov.tw/dataset/6065），依政府資料開放授權條款－第1版使用；資料集更新日期 2024-05-24，2026-11-28 取得。

站點快照：`src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`（`station_snapshot_version` `cpc-6065-20261128-2564aa6a46`）。

## 內政部國土測繪中心的鄉鎮界線

- 資料：內政部國土測繪中心 鄉鎮市區界線(TWD97經緯度)（data.gov.tw 資料集 7441，版本 1140318），2026-11-28 取得。
- 授權條款：政府資料開放授權條款－第1版（<https://data.gov.tw/license>）。資料集的 metadata 只有授權代碼 1，這個條款是依平臺的預設推定的。
- 界線的快照不在本 repo 中。

## 本目錄的檔案與導出的內容

| 檔案 | 狀態 | 由上列資料導出的內容 |
| --- | --- | --- |
| `E2-BANK-v1.json` | 已寫出 | OpenStreetMap：`route_text` 中的道路名稱與里程 |
| `E2-KEY-v1.json` | 已寫出 | OpenStreetMap：`rule3_table` 各路段的累計距離、`freeway_check`；國土測繪中心：`rule3_table` 的鄉鎮代號與 `town_record_ref`；中央氣象署：真實預報題的 `rule3_table` 降雨機率，以及規則 1 的預期（暮光終）；台灣中油：規則 2 的預期（沿線的站點與營業時間）。`oracle_confirmation` 是合成的確認案例，不含上列資料 |
| `E2-PILOT-v1.json` | 已寫出 | 同 `E2-BANK-v1.json` 與 `E2-KEY-v1.json` |
| `road-events-E2-RE-001.json`、`road-events-E2-RE-003.json`、`road-events-E2-RE-004.json` | 已寫出 | 不含上列資料：只有模擬的路況事件與路線代號 |
| `E2-PROFILE-v1.json` | 已寫出 | 不含上列資料：一般重型機車的設定值 |
| `E2-VOCAB-v1.json` | 已寫出 | 不含上列資料：地標與道路名稱取自本專案寫定的公開路線與地標 |

模擬的資料不是上列任何來源的資料：兩題的模擬預報（依中央氣象署鄉鎮預報的格式產生，不是中央氣象署的預報；它們在 `E2-KEY-v1.json` 中的降雨機率也是模擬的）與模擬的路況事件都在題目與資料中標示為模擬。
