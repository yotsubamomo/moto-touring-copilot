# 期末影片

照 Proposal 影片的作法：以期末簡報為畫面、AI 旁白（Microsoft Edge 線上朗讀 `zh-TW-HsiaoChenNeural`），另外附字幕檔。第 18 頁之後插入 5 張示範入口 `app/demo.py` 的畫面；示範入口只用合成資料，畫面不是實驗結果。

| 檔案 | 內容 |
| --- | --- |
| `narration.md` | 旁白稿：由 `../final-slides-script.md` 縮短到約 10 分鐘，數字與限定語取自 `DESIGN.md` |
| `final-video.srt` | 字幕，時間對應產生的 MP4；上傳 YouTube 時附上 |
| `demo-frames/` | 示範入口的 1920×1080 畫面（合成資料） |
| `capture/` | 截取示範畫面的腳本（無頭 Chrome） |
| `build_video.py` | 產生旁白、加進簡報、由 PowerPoint 匯出 MP4 並寫出字幕 |
| `build/` | 產生的旁白音檔、影片用簡報與 `final-video.mp4`；不進 git |

## 重新產生

在 repo 根目錄執行（需要 PowerPoint、pywin32 與 `pip install --user edge-tts`）：

```bash
py -3 docs/final/video/build_video.py all
```

`tts` 這一步會把旁白稿的文字送到 Microsoft 的線上朗讀服務；旁白稿不含私有資料。2026-12-06 產生的版本：32 頁、10 分 20 秒、1080p、約 88 MB。
