# Worklog — W-FINAL-VIDEO：期末影片（P10 的產生部分）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-FINAL-VIDEO |
| Lane | Lightweight（Bindings 第 4 節「實作、修正或文件，契約清楚，且能在一個 execution unit 內完成」） |
| 高風險類別 | 無（只新增交付物與文件；不改 `src/`、`app/`、`tests/`） |
| 狀態 | **完成且依 policy 未要求 independent audit**（上傳 YouTube 不在本 work item） |
| 起點（基線） | branch `record-final-pr98-merge`，`2efe0d7` |
| 日期 | 2026-12-06（`+08:00`） |

## 1. Contract reference

- **acceptor 的直接指示**：2026-12-06 問「影片照之前的作法錄就行了？有 PPT 簡報，然後弄個 10 分？」；看過做法（縮短講稿、插入示範畫面、用 pip 安裝 `edge-tts`、旁白文字送到 Microsoft 的線上朗讀服務）後回覆「好，照這樣做」。
- **上位依據**：期末公告的「video 10 min」；`docs/requirement/requirements_proposal.txt` 的 Final Video（YouTube 專題簡報與 Demo）；Proposal 影片的作法（`docs/proposal/source/05-ai-usage.md`：Edge 線上朗讀 `zh-TW-HsiaoChenNeural`、AI 旁白與字幕）。
- **判準**：數字與限定語以 `DESIGN.md` 為準；CLAUDE.md 的用語規則。

## 2. Executing role and binding reference

- 角色：`executor`，主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor。
- Bounded assignments：無。

## 3. Work performed

1. 估算原講稿的長度：約 4,950 字，以 Proposal 的語速（每分鐘 260–300 字）約 16.5–18.4 分鐘，超過 10 分鐘。
2. 寫 `docs/final/video/narration.md`：每頁縮短成一到四句，保留 `DESIGN.md` 的數字與限定語（ETA safe 不是 P90 或百分位數；70% 是自訂的高降雨機率提醒，不是警特報；不宣稱比 Google Maps 準；E2 不支持 H2 與 A1、A2 自行宣告時間的偏差；支出是估計）。
3. 示範畫面：在本機啟動示範入口 `app/demo.py`，以無頭 Chrome（CDP）截取 1920×1080 的畫面。情境「可行的計畫」取輸入、結果、逐條規則三張；情境「重新規劃兩次之後仍然不可行」取原因與代表候選、重新規劃紀錄兩張（`docs/final/video/demo-frames/`）。內建瀏覽器的截圖只有 800×450，所以改用無頭 Chrome。
4. `py -3 -m pip install --user edge-tts`（7.4.2，PyPI）。
5. `docs/final/video/build_video.py`：以 `edge-tts` 產生 32 段旁白（`zh-TW-HsiaoChenNeural`）與句子時間；複製 `final-slides.pptx`，在第 18 頁之後插入 5 張示範畫面並加上「模擬，合成資料」的標示；每頁加入旁白、設定旁白結束 0.8 秒後換頁；PowerPoint `CreateVideo` 匯出 1080p、30 fps 的 MP4；依句子時間寫出字幕 `final-video.srt`（每行最多 24 字）。
6. 文件：`docs/final/video/README.md`；`DESIGN.md` §9.5 的 Final Video 一列；README 文件表加一列；交接文件第 2 節第 3 項與 P10。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 只縮短旁白，不改簡報 | 簡報已通過 P11 一致性檢查；畫面上的數字與旁白一致 |
| D-2 | 示範畫面插在第 18 頁（介面）之後 | 介面說明之後直接看示範，接著才是實驗結果 |
| D-3 | 不用 ffmpeg，由 PowerPoint 匯出 MP4；字幕另附 `.srt` | 本機沒有 ffmpeg；只需要安裝 `edge-tts` |
| D-4 | MP4 與音檔不進 git（`docs/final/video/.gitignore`） | 約 88 MB，接近 GitHub 單檔上限；可由腳本重建，影片上傳 YouTube |
| D-5 | DIC3、資訊圖表的交付現況等有 YouTube 網址後再更新 | 這兩項寫的是「影片進行中」，在上傳之前仍然正確；有網址後一次更新 |

## 5. Verification

- 產生結果：32 頁；旁白合計約 9.9 分鐘，加換頁間隔總長 620.2 秒（10 分 20 秒）。
- MP4（Windows 檔案內容）：長度 00:10:20、畫面高度 1080、約 30 fps、音訊位元率 319 kbps（有聲音軌）、88.1 MB。OpenCV 讀取：18,809 幀、1920×1080。
- 抽取第 10、160、295、380、432、530、615、619.5 秒的畫面看過：簡報頁與示範頁的順序正確，示範頁有「模擬，合成資料」的標示，旁白圖示沒有出現在畫面上。
- 字幕 179 行；服務回傳的句子時間有 29 處重疊幾毫秒，已改成以下一行的開始為結束（產生腳本也一併修正）。
- **NOT VERIFIED**：旁白與畫面的同步只依每頁的時間設定確認，沒有實際聽過整支影片；上傳前需要 acceptor 看過一次。
- 沒有修改 `src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit`。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | 上傳 YouTube（附 `final-video.srt`）並提供網址 | acceptor |
| C-2 | 有網址後，更新 DIC3、資訊圖表、README 與 DESIGN.md §9.5 的交付現況，再連同本分支 push／PR（RB-1） | Executor／acceptor |
| C-3 | 示範頁的標示文字使用 PowerPoint 的預設字型（襯線體），與簡報其他頁不同；不影響內容 | Executor（若要重新產生時順便修正） |

## 7. 上傳之後的更新（同日）

- acceptor 上傳 YouTube，網址 https://youtu.be/kAsRXyvdqr4（標題、說明、章節與字幕依主 session 的建議）。以 YouTube oEmbed 讀取得到 HTTP 200 與正確的標題，表示不登入即可讀取。C-1 結案。
- C-2：DIC3 `project-analysis.md`（交付現況、規範遵從度）與 `build_dic3.py` 的資訊圖表一行改成影片已上傳；重新執行 `py -3 docs/final/dic3/build_dic3.py`（報告 4 頁、資訊圖表），資訊圖表看過，第 15 區的文字在框內。README 文件表與 DESIGN.md §9.5 的 Final Video 一列改為 YouTube 網址。交接文件第 2 節第 3 項與 P10 標為完成。push／PR 仍待 acceptor（RB-1）。

## 8. 存取

- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`。示範入口只用合成資料。
- 外部服務：PyPI（安裝 `edge-tts`）；Microsoft Edge 線上朗讀服務（送出 `narration.md` 的文字，不含私有資料）；YouTube oEmbed（只讀取影片標題）。沒有呼叫 Anthropic API，沒有支出。

**Status**：完成且依 policy 未要求 independent audit。
