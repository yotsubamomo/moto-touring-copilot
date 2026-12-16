# W-SLIDE-COVER-BG：第 1 頁的車照改為示意背景（2026-12-16）

## 1. 契約（派工者）

- **來源**：D-110（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的最後一列）。acceptor 指示（2026-12-16）：附上 GPT 的版面（照片佔右半、向左漸層融入深色底），「我的想法是可以再做些處理，讓這個當成一個意示圖的背景就好了」。
- **派工者的細節**（D-19 取建議做法）：取代 D-109 的小圖；以 Pillow 從 acceptor 提供的原圖預先合成一張 1920×1080 的整頁背景 `docs/final/img/cover-bg.jpg`（左側為 ASPHALT 純色，照片在右側並以水平漸層融入；照片略為壓暗、降低飽和，作為示意背景而不搶文字；不含中繼資料），在第 1 頁置底；D-109 的 `docs/final/img/cover-bike.jpg` 不再使用，自 repo 移除。第 1 頁文字內容一律不變，只可調整文字框位置與寬度（標題可換行）以留在左側；其他頁、所有備忘稿不改。照片會隨簡報與 repo 公開。
- **Lane**：Lightweight，一個 execution unit。**Audit**：預設不做 independent audit。

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-110 派工）。
- Binding：本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`；effort 在 context 內無法觀測。依 Bindings 第 3.6 節，以 subagent transcript 核對 (model, effort) 由派工者進行，本節不代填。
- Bounded assignments：沒有派任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有派任何 review。
- 執行環境：Bash 工具因 set-up 過長無法執行，改用 PowerShell 工具；builder 以 `py -3` 執行，照片合成以 `py -3 -I`（路徑以參數傳入）。比較與匯出沿用 W-SLIDE-COVER 的 `cmp.py`、`cmpx.py`、`export.ps1`、`txtdiff.py`（未修改，複製到 session scratchpad `slides-cover-bg/`），另寫 `compose.py`（合成背景、檢查 EXIF 與 JPEG marker、檢查左側是否為純 ASPHALT）與 `check.py`（第 1 頁文字 run、shape 清單與 z-order、media 雜湊、舊圖是否殘留、`testzip()`、備忘稿）；都不進 repo。
- **合成腳本放在 scratchpad 而不進 builder 的理由**：合成的輸入是 acceptor 的原圖（1126×2000，含更多周邊環境），原圖不在 repo、也不應進 repo；builder 只使用已合成、已去除中繼資料的 `cover-bg.jpg`，重建 pptx 不需要原圖。合成參數完整記在第 4 節，builder 的註解指向本 worklog。

## 3. 前置與基線重建

- Branch：`qa-core-20261216`（`git branch --show-current` 確認），HEAD `0dfd791`；builder、pptx、講稿 md 在開始時與 HEAD 相同（`git diff --quiet HEAD` 為 0）。
- PowerPoint 鎖定：開始時（14:51）沒有 `docs/final/~$final-slides.pptx`、沒有 `POWERPNT` 程序，不需要等待；之後每次重建與匯出前都再確認一次，每次都不存在。沒有關閉或結束任何 acceptor 的 PowerPoint。
- 以**未修改**的 builder 重建一次，與 HEAD 的 pptx（`git show HEAD:` 取出，與工作目錄的檔 SHA-256 相同）比較（`cmp.py`）：27 頁；slide XML、notesSlide XML、chart XML 與其他 part 全部相同；唯一的差異是第 20、22 頁圖表內嵌活頁簿 `docProps/core.xml` 的時間戳（`cmpx.py`；entry times 相同），屬非內容差異。`final-slides-script.md` 重建後與 HEAD 相同（`git diff --quiet` 為 0）。
- `docs/final/image.png`（acceptor 的未追蹤檔）沒有讀取、沒有修改、沒有 stage。

## 4. 背景合成（`compose.py`）

| 項目 | 參數／結果 |
| --- | --- |
| 來源 | session scratchpad 的 `cover-photo/bike-original.jpg`（acceptor 在對話中提供）；1126×2000、RGB；EXIF 0 bytes |
| 畫布 | 1920×1080，底色 ASPHALT `#1F2A30` |
| 裁切 | 原圖全寬，列 406 起、高 `round(1080/0.74)`＝1459 列（到 1865 列，在原圖內）；車子完整入鏡（前輪、擋風鏡、後箱、側箱都在，以 Read 看過） |
| 左側延伸 | 原圖左緣只有約 110 px 的草地，若直接讓漸層落在照片上會蓋到前輪。做法：把原圖左側 400 px 水平鏡射接在左邊，鏡射區做 Gaussian blur（半徑 18），並在接縫兩側各 80 px 以 smoothstep 由模糊漸變到清晰，接縫不可見。延伸區只出現在漸層的低不透明度範圍內，作為過渡用的模糊紋理 |
| 縮放 | ×0.74（Lanczos），照片帶寬 1129 px，貼在畫布 x＝791–1920；原圖本身從 x＝1087 開始；車子約在 x＝1170–1875、y＝380–830 |
| 色調 | 亮度 ×0.72、飽和度 ×0.70，再疊一層 25% 的 ASPHALT |
| 上下暗角 | 上、下各 30% 高度內，以線性遞增的 ASPHALT 疊加（邊緣最多 45%），壓低天空與植草磚的亮度 |
| 水平漸層遮罩 | smoothstep，x＝900 為 0、x＝1240 為 1（過渡帶 340 px，約畫面寬 17.7%）；x＜900 為純 ASPHALT（抽樣檢查與 ASPHALT 的最大差為 0） |
| 輸出 | 以新建的 RGB 影像寫出（不帶來源的 info），JPEG quality 85、optimize；`docs/final/img/cover-bg.jpg`，316,065 bytes，SHA-256 `FB0159A4…5BF3867F` |
| 寫入後的檢查 | 重新讀取 repo 內的檔：1920×1080、RGB，`getexif()` 為空，info 只有 JFIF 欄位；JPEG marker 依序為 `FFE0`（JFIF）、`FFDB`×2、`FFC0`、`FFC4`×4、`FFDA`，沒有 APP1（EXIF／XMP）、APP2（ICC）或 COM |
| 嵌入後 | pptx 內的 `ppt/media/image5.jpg` 與 `cover-bg.jpg` 的 SHA-256 相同，python-pptx 沒有改寫圖檔 |

調整過程：第一稿（ramp 800–1170、亮度 0.80、飽和 0.75、ASPHALT 15%，鏡射區與照片硬接）接縫明顯、照片太亮；第二稿加入接縫柔化並壓暗（0.74／0.70／22%），植草磚仍搶眼；第三稿加上下暗角（0.72／0.70／25%、暗角 45%），作為第一輪版面；第二輪把漸層起點由 820 移到 900（終點 1200→1240），讓頁尾整行落在純色區。

## 5. 版面（第 1 頁）

- 背景：`cover-bg.jpg` 以整頁圖片放在 (0, 0)、13.333×7.5 吋，shape 名稱 `Cover background`，alt text（`descr`）「背景：騎士自己的重機（示意）」。圖片在 builder 最後（所有頁建立之後、存檔之前）才加入，讓第 18 頁四張截圖的 media part 名稱（`image1`–`image4.png`）不變，新圖仍是 `image5.jpg`；加入後把元素移到 `spTree` 的第一個 shape 位置（z-order 最底層）。投影片本身的 ASPHALT 純色背景不變。
- D-109 的小圖、圓角與橘框、`COVER_X／COVER_Y／COVER_W` 常數已從 builder 移除。
- 文字框（全部 x＝0.9 吋；文字、字級、粗細、顏色都不變，只改位置與寬度）：

| 元素 | 舊（D-109） | 新 |
| --- | --- | --- |
| 組別行（16 pt） | y 1.5，寬 9.2 | y 1.15，寬 5.6 |
| 標題 `Title`（54 pt） | y 2.05，寬 9.2、高 1.2（單行） | y 1.65，寬 5.6、高 1.95；在「Moto Touring／Copilot」之間自動換行 |
| 副標（30 pt） | y 3.25，寬 9.2 | y 3.6，寬 5.6 |
| 說明行（18 pt） | y 4.25，寬 10.5（單行） | y 4.6，寬 5.3；在「加油，」之後換行（第一輪 5.6 吋時斷在「規／劃」之間，第二輪改 5.3） |
| 四個標籤方塊（15 pt） | y 5.55，寬 2.3、間距 2.55 | y 5.65，寬 1.3、高 0.58、間距 1.42，一列；文字內距 0.04 吋 |
| 頁尾 GitHub 行（12 pt） | y 6.6，寬 11.5 | y 6.6，寬 6.6 |

- 新增一條短橘線 `Cover rule`（ORANGE 矩形，0.92, 4.38 吋，0.8×0.05 吋），分隔副標與說明行（派工內容的可選項）。
- 最右的元素是頁尾文字（實際文字右緣約 x＝1020 px）與第四個標籤方塊（右緣 6.46 吋＝930 px）；漸層在 x＝900 起、強度在 1020 px 處約 0.27，且該處有下方暗角，頁尾所在位置在 PNG 中為深色。

## 6. 驗證

- **重建前後比較**（基線＝未修改 builder 的重建結果，`cmp.py`）：27 頁；有差異的只有第 1 頁的 slide XML 與其 media（`image5.jpg` 內容換成背景圖）；第 1 頁 rels 相同（目標仍是 `image5.jpg`）；`[Content_Types].xml` 相同（基線已有 jpg）；第 20、22 頁只有內嵌活頁簿的時間戳（第 3 節）；其他 slide、所有 notesSlide 相同。
- **第 1 頁文字**（`check.py`、`txtdiff.py`）：9 個文字 run 的（文字、字級、粗細、顏色）與基線完全相同；`txtdiff.py` 沒有輸出差異。shape：圖片在最底層且覆蓋整頁，其後依序為組別行、標題、副標、橘線、說明行、四個標籤方塊、頁尾。
- **舊圖**：pptx 的 media 中沒有任何 part 與 `cover-bike.jpg` 的 SHA-256 相同；`git rm docs/final/img/cover-bike.jpg`。`docs/` 中 `cover-bike` 只剩 D-109 的決策列與上一份 worklog（歷史紀錄，未改）。
- **備忘稿**：27 頁的備忘稿文字全部相同；`final-slides-script.md` 與 HEAD 相同（`git diff --quiet` 為 0）。
- **`testzip()`**：None；158 個 part（與基線相同）。pptx 500,441（基線重建）→ 552,485 bytes。最後的 `docs/final/final-slides.pptx`（SHA-256 `7755A9D5…67C714B8`）與匯出 PNG 用的那一份（scratchpad `r2.pptx`）相同。
- **PNG 核對**：以 PowerPoint COM 唯讀、無視窗開啟 scratchpad 內的複本（`export.ps1`：腳本先確認沒有 `POWERPNT` 程序），匯出第 1 頁 1920×1080 PNG，關閉自己開的簡報並 `Quit()`；每次匯出後 4 秒確認沒有殘留 `POWERPNT` 程序，也沒有 `~$final-slides.pptx`。以 Read 看了兩輪：
  - 第一輪：版面成立；說明行在「規／劃」之間斷行；頁尾尾端稍微進入漸層起點。
  - 第二輪（最終）：所有文字都在左側的乾淨深色區，可讀；標題分兩行且明顯最大；說明行在「加油，」之後換行；四個標籤一列、沒有截字；頁尾單行；沒有重疊或裁切。照片在右側，壓暗後是背景感，車子（前輪、擋風鏡、後箱、側箱）完整可辨認，漸層過渡沒有可見接縫。
- **未執行**：pytest（`docs/final` 沒有對應的測試）；投影機上的實際效果 NOT VERIFIED；PowerPoint 以外的檢視器 NOT VERIFIED。

## 7. 結果與狀態

- 沒有讀取、列出或搜尋 `data/`；沒有碰 `.env`、`../live2-data/`；沒有讀取 `docs/final/image.png`；沒有呼叫 API、沒有啟動 Streamlit、沒有 pip install。
- 修改／新增／移除的檔：`docs/final/build_final_slides.py`、`docs/final/final-slides.pptx`、新檔 `docs/final/img/cover-bg.jpg`、移除 `docs/final/img/cover-bike.jpg`、本 worklog。`docs/final/final-slides-script.md` 重建後沒有變更。
- 圖檔（session scratchpad，不進 repo）：`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\slides-cover-bg\slide01.png`。
- 尚待確認：acceptor 以 PowerPoint 實際翻閱第 1 頁。照片會隨簡報與 repo 公開（D-110 已載明）。
- **完成狀態**：完成，依 policy 未要求 independent audit。
- **Commit**：在 `qa-core-20261216` 上 path-limited commit 上述五個路徑（SA-1）；不 push。

## 派工者紀錄（主 session）

- Binding：gov-executor，觀測 `{('claude-opus-5-5', 'high'): 69}`，與 Bindings 一致。
- Executor commit `5fb47d6`：五個路徑（含移除的 `cover-bike.jpg`），path-limited；message 無 Claude 標記；未 push。
- 派工者自行讀取 `docs/final/img/cover-bg.jpg`：1920×1080，EXIF 0 筆，只有 JFIF 欄位。
- 派工者以 Read 看過第 1 頁 PNG：文字都在左側深色區，照片在右側壓暗並向左融入，車子完整可辨，沒有重疊或裁切。