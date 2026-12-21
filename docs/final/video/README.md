# 期末影片

> 繳交的影片是 2026-12-21 的第 11 組版本：https://youtu.be/F8GDL20GJps ，檔案在 [`../group-11/`](../group-11/)。本檔說明的是原影片，保留供查閱與重建。

照 Proposal 影片的作法：以期末簡報為畫面、AI 旁白（Microsoft Edge 線上朗讀 `zh-TW-HsiaoChenNeural`），另外附字幕檔。簡報第 18 頁「介面：寬版的兩區版面」之後插入 6 張示範入口 `app/demo.py` 的畫面（D1～D6：輸入、規劃結果、Validation、不可行、代表性失敗候選、重新規劃紀錄）。示範入口只用合成資料與腳本化的 Planner，畫面標「模擬」，不是實際執行，也不是實驗結果。

## 目前的版本（2026-12-13，MVP+ 重拍）

| 項目 | 內容 |
| --- | --- |
| 依據 | acceptor 的決定 D-78（推翻 D-77 的 (A)，改採重拍，由 acceptor 審看並上傳）；`derivation-mvp-handover.md` 第 6 節 (B) |
| 程式基線 | MVP+ `85a5c5a`（`src/`、`app/`、`tests/` 等與 `85a5c5a` 相同）；示範畫面在這個程式上擷取 |
| 簡報 | PR #103 的 `final-slides.pptx`（27 頁，MVP+ 版本） |
| 組成 | 27 頁簡報 ＋ 6 張示範畫面 ＝ 33 段旁白；示範畫面插在第 18 頁之後 |
| 長度與大小 | 10 分 39 秒（MP4 的 `mvhd` 是 638.80 秒；建置紀錄的旁白合計 638.2 秒）、1080p、30 fps、約 102.6 MB（102,567,440 bytes）；字幕 180 行 |
| YouTube | https://youtu.be/HSCrkiSuj-M（已由 acceptor 上傳）。舊網址 https://youtu.be/kAsRXyvdqr4 是 B4 版本（2026-12-06；程式基線 `058b19e`，B4 的介面與當時的簡報） |

舊影片在 YouTube 上是否下架由 acceptor 決定。README、`DESIGN.md` §9.5、DIC3 與資訊圖表、現場示範操作稿中的影片網址與說明已改為新網址（W-MVP-HANDOVER 第二輪的 V2）。

| 檔案 | 內容 |
| --- | --- |
| `narration.md` | 旁白稿：由 `../final-slides-script.md` 縮短到約 10 分半，數字與限定語取自 `DESIGN.md` 與簡報 |
| `final-video.srt` | 字幕，時間對應產生的 MP4；上傳 YouTube 時附上 |
| `demo-frames/` | 示範入口的 1920×1080 畫面（合成資料；PNG 只有像素，沒有文字 chunk） |
| `capture/` | 擷取示範畫面的腳本（無頭 Chrome）與兩個情境的步驟檔 |
| `build_video.py` | 產生旁白、加進簡報、由 PowerPoint 匯出 MP4 並寫出字幕 |
| `build/` | 產生的旁白音檔、影片用簡報、擷取的中間檔與 `final-video.mp4`；不進 git |

## 重新產生

在 repo 根目錄執行（需要 PowerPoint、pywin32、python-pptx 與 `pip install --user edge-tts`，都裝在 `py -3`）：

```bash
py -3 docs/final/video/build_video.py all
```

- `tts` 這一步會把旁白稿的文字送到 Microsoft 的線上朗讀服務；旁白稿不含私有資料。
- 簡報的頁數與示範畫面的位置由 `final-slides.pptx` 讀出：插在標題含「介面：寬版的兩區版面」的那一頁之後；`narration.md` 的段落必須剛好是 S1～S27 加上 D1～D6，不符合時腳本停止。
- **重建影片要用與 `final-slides.pptx` 相同的 commit。** 影片的畫面就是那個 commit 的簡報；在別的 commit 上重跑，會得到不同的簡報與旁白的組合（TI-HO-2）。2026-12-06 的 B4 版本要用 `85a5c5a`（或更早的 `a433e78`）的 checkout 重建。

示範畫面要重新擷取時，先從 repo 根目錄啟動示範入口（只用 `app/demo.py`，不開正式入口）：

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py
py -3 docs/final/video/capture/capture_demo.py docs/final/video/build/capture docs/final/video/capture/feasible.json
py -3 docs/final/video/capture/capture_demo.py docs/final/video/build/capture docs/final/video/capture/infeasible.json
```

再把 `build/capture/` 中的 `d1`～`d6` 六張 PNG 複製到 `demo-frames/`。擷取紀錄 `capture-*.json` 記下 viewport（1280×720，縮放 1.5）、commit 與程式是否等於 `85a5c5a`，不記本機路徑。
