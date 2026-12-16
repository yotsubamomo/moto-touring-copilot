# W-SLIDE-COVER：第 1 頁放騎士自己的車照（2026-12-16）

## 1. 契約（派工者）

- **來源**：D-109（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的最後一列）。acceptor 指示（2026-12-16）：提供自己的重機照片，「能變成一個小圖放在首頁？」「我說的是簡報第一頁」。
- **派工者的細節**（D-19 取建議做法）：照片由 acceptor 在對話中提供並明確要求放上第 1 頁，派工者已確認不含 EXIF／GPS；縮小重新編碼（不含中繼資料）後存為 `docs/final/img/cover-bike.jpg`，由 builder 放在第 1 頁的一側作為小圖，不遮住標題、副標與組別資訊；空間不足時可微調既有元素的寬度，文字內容一律不變；其他頁、所有備忘稿不改。照片會隨簡報與 repo 公開。
- **Lane**：Lightweight，一個 execution unit。**Audit**：預設不做 independent audit。

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-109 派工）。
- Binding：本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`；effort 在 context 內無法觀測。依 Bindings 第 3.6 節，以 subagent transcript 核對 (model, effort) 由派工者進行，本節不代填。
- Bounded assignments：沒有派任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有派任何 review。
- 執行環境：Bash 工具因 set-up 過長無法執行，改用 PowerShell 工具；builder 以 `py -3` 執行，照片處理以 `py -3 -I`（路徑以參數傳入）。比較與匯出沿用 W-SLIDES-MODEL 的 `cmp.py`、`cmpx.py`、`export.ps1`、`txtdiff.py`（未修改，複製到 session scratchpad `slides-cover/`），另寫 `photo.py`（裁切、縮小、重新編碼、檢查 EXIF 與 JPEG marker）與 `shapes1.py`（第 1 頁 shape 比較、備忘稿比較、`testzip()`、圖片 descr）；都不進 repo。

## 3. 前置與基線重建

- Branch：`qa-core-20261216`（`git branch --show-current` 確認），HEAD `70ad8b0`；builder、pptx、講稿 md 在 `git status` 中沒有變更。
- PowerPoint 鎖定：派工時 acceptor 的簡報開著。開始時（14:43）`docs/final/~$final-slides.pptx` 已不存在、沒有 `POWERPNT` 程序，不需要等待；沒有關閉或結束任何 acceptor 的 PowerPoint。之後每次重建與匯出前都再確認一次。
- 以**未修改**的 builder 重建一次，與 HEAD 的 pptx（`git show HEAD:` 取出）比較（`cmp.py`）：27 頁；slide XML、notesSlide XML、chart XML 與其他 part 全部相同；唯一的差異是第 20、22 頁圖表內嵌活頁簿的 `docProps/core.xml` 時間戳（`cmpx.py`；entry times 相同），屬非內容差異。`final-slides-script.md` 重建後與 HEAD 相同（`git diff --quiet` 為 0）。
- `docs/final/image.png`（acceptor 的未追蹤檔）沒有讀取、沒有修改、沒有 stage。

## 4. 照片處理

| 項目 | 結果 |
| --- | --- |
| 來源 | session scratchpad 的 `cover-photo/bike-original.jpg`（acceptor 在對話中提供）；1126×2000、RGB；EXIF 0 bytes；帶一個 ICC profile（描述為 `sRGB`） |
| 裁切 | 4:5 直幅，左上 (40, 511)、1086×1357（高＝`1086*5//4`，與 4:5 差 0.04%）；車子完整入鏡（前輪、擋風鏡、後箱與側箱都在框內，以 Read 看過輸出圖） |
| 縮小 | Lanczos，640×800 |
| 重新編碼 | 以新建的 RGB 影像寫出（不帶來源的 info），JPEG quality 85、optimize；不寫 EXIF、ICC、comment。來源的 ICC 是 sRGB，去掉後依 sRGB 的預設解讀，顏色不受影響 |
| 輸出 | `docs/final/img/cover-bike.jpg`，253,429 bytes |
| 寫入後的檢查 | 重新讀取：`getexif()` 為空；info 只有 JFIF 欄位；JPEG marker 依序為 `FFE0`（JFIF）、`FFDB`×2、`FFC0`、`FFC4`×4、`FFDA`，沒有 APP1（EXIF／XMP）、APP2（ICC）或 COM |
| 嵌入後 | pptx 內的 `ppt/media/image5.jpg` 與 `docs/final/img/cover-bike.jpg` 的 SHA-256 相同（`8F1B01AF…63307202`），python-pptx 沒有改寫圖檔 |

## 5. 版面（第 1 頁）

- 照片放在右側：左上 (10.33, 1.0) 吋、2.4×3.0 吋（4:5，不變形），右緣 12.73 吋（與其他頁內容的右緣一致）。外框為圓角矩形（`roundRect`，adj 6000）加 1.5 pt `ORANGE` 細框。shape 名稱 `Cover photo`；alt text（`descr`）「騎士自己的重機（加裝側箱與後箱），停在山區的植草磚地上」。
- 照片在 builder 的最後（所有頁建立之後、存檔之前）才加到第 1 頁，讓第 18 頁四張截圖的 media part 名稱（`image1`–`image4.png`）不變；新圖片是 `image5.jpg`。
- 既有元素：組別行、標題、副標三個文字框的寬度由 11.5、11.5、11.0 吋改為 9.2 吋（右緣 10.1 吋，在照片左緣 10.33 吋之前），位置、高度、文字、字級與顏色都不變；說明行、四個標籤方塊與頁尾沒有改。
- 第一輪（照片 y=1.2）目視：照片下緣與說明行文字上緣只差約 8 px（1920 寬），太擠；且三個文字框的邊界與照片重疊。修正：照片上移到 y=1.0（下緣 4.0 吋，說明行文字框從 4.25 吋開始），並縮短上述三個文字框。

## 6. 驗證

- **重建前後比較**（基線＝未修改 builder 的重建結果，`cmp.py`）：27 頁；有差異的只有第 1 頁的 slide XML、其 rels 與新增的 `image5.jpg`；另有 `[Content_Types].xml`（加入 jpg 的 content type）與 `ppt/media/image5.jpg`（新 part）；第 20、22 頁只有內嵌活頁簿的時間戳（第 3 節）；其他 slide、所有 notesSlide 相同。
- **第 1 頁 shape 比較**（`shapes1.py`，基線 → 新版）：9 → 10 個 shape；差異只有上述三個文字框的寬度與新增的 `Cover photo`（PICTURE）；所有文字相同；`txtdiff.py` 第 1 頁沒有文字 run 差異。
- **備忘稿**：27 頁的備忘稿文字全部相同；`final-slides-script.md` 與 HEAD 相同（`git diff --quiet` 為 0）。
- **`testzip()`**：None；158 個 part（基線 157，多了 `image5.jpg`）。pptx 246,648 → 500,440 bytes。最後重建的 `docs/final/final-slides.pptx` 與匯出 PNG 用的那一版 SHA-256 相同。
- **PNG 核對**：以 PowerPoint COM 唯讀、無視窗開啟（`export.ps1`：腳本先確認沒有 `POWERPNT` 程序），匯出第 1 頁 1920×1080 PNG，關閉自己開的簡報並 `Quit()`；之後確認沒有殘留 `POWERPNT` 程序與 `~$final-slides.pptx`（第一次匯出後 4 秒內程序仍在，之後的檢查為 0）。以 Read 看第二輪的圖：照片在右上，與組別行、標題、副標、說明行、四個標籤方塊與頁尾都沒有重疊；照片沒有變形、車子完整；說明行仍為單行，標題沒有換行。
- **未執行**：pytest（`docs/final` 沒有對應的測試）；投影機上的實際效果 NOT VERIFIED；PowerPoint 以外的檢視器 NOT VERIFIED。

## 7. 結果與狀態

- 沒有讀取、列出或搜尋 `data/`；沒有碰 `.env`、`../live2-data/`；沒有讀取 `docs/final/image.png`；沒有呼叫 API、沒有啟動 Streamlit、沒有 pip install。
- 修改／新增的檔：`docs/final/build_final_slides.py`、`docs/final/final-slides.pptx`、新檔 `docs/final/img/cover-bike.jpg`、本 worklog。`docs/final/final-slides-script.md` 重建後沒有變更。
- 圖檔（session scratchpad，不進 repo）：`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\slides-cover\slide01.png`。
- 尚待確認：acceptor 以 PowerPoint 實際翻閱第 1 頁。照片會隨簡報與 repo 公開（D-109 已載明）。
- **完成狀態**：完成，依 policy 未要求 independent audit。
- **Commit**：在 `qa-core-20261216` 上 path-limited commit 上述四個檔（SA-1）；不 push。

## 派工者紀錄（主 session）

- Binding：gov-executor，觀測 `{('claude-opus-5-5', 'high'): 59}`，與 Bindings 一致。
- Executor commit `c1c3014`：四個檔，path-limited；message 無 Claude 標記；未 push。
- 派工者自行讀取 `docs/final/img/cover-bike.jpg`：640×800，EXIF 0 筆，只有 JFIF 欄位。
- 派工者以 Read 看過第 1 頁 PNG：照片在右上，圓角橘框，與標題、副標、說明行、標籤方塊沒有重疊。
- Executor 回報 acceptor 在 pptx 寫入（14:45:45）之後才重新開啟簡報（14:46:37），開啟的是新版；派工者未另行驗證 acceptor 視窗中的內容。