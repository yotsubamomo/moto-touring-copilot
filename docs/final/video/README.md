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

## 影片與目前介面的關係（2026-12-13）

影片是 2026-12-06 在 B4（程式基線 `058b19e`）上製作的：示範畫面是 B4 的介面，簡報頁也是那時的版本。之後的 MVP+（程式基線 `85a5c5a`，CR-02）只改了呈現層（寬版的兩區版面與 Presentation Module）；Backend、Agent、Validation、Data Model 與實驗結果都沒有變，所以影片中的架構、流程、實驗與限制仍然成立。目前的介面見介面操作說明 `../ui-guide/index.html` 與現場示範 `../live-demo-script.md`。影片與本資料夾的原始檔不重拍、不修改（D-77），YouTube：https://youtu.be/kAsRXyvdqr4 。
