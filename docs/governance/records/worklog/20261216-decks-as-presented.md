# Worklog：W-DECKS-AS-PRESENTED（2026-12-16）

## 1. 契約

D-114（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`）。報告後補記並 commit 報告當天在 PowerPoint 手動修改的兩份簡報。記錄者：主 session（派工者）；本項沒有派 Executor。

## 2. 與 HEAD `4aac5b3` 的差異（派工者以 python-pptx 比對）

### `docs/final/final-slides-20.pptx`（20 頁 → 19 頁）

| 項目 | 內容 | 修改者 |
| --- | --- | --- |
| 拿掉一頁 | 「從 Proposal 到 MVP：已接受的範圍縮減」（原新第 5 頁），之後各頁往前一頁 | acceptor（PowerPoint） |
| 首頁 | 拿掉 D-110 的背景照片與短橘線，文字框位置、寬度與字級換回 D-109 之前（`70ad8b0` 的第 1 頁），逐項比對相同 | 主 session（acceptor 要求「幫我把20頁的首頁換回來」，選「原本沒有照片的版本」） |
| 新第 5 頁備忘稿 | 系統架構：185 → 428 個漢字（加入 Agent／workflow 的說明） | acceptor |
| 新第 10 頁備忘稿 | 配速表、ETA 與安全餘裕：160 → 201 個漢字 | acceptor |
| 新第 14 頁備忘稿 | E1 Lite 結果：190 → 389 個漢字 | acceptor |
| 新第 15 頁備忘稿 | E2 結果：200 → 491 個漢字 | acceptor |
| 結語頁 | 拿掉「謝謝，歡迎提問」文字框；GitHub 行改為「github.com/yotsubamomo/moto-touring-copilot · README.md · DESIGN.md」 | acceptor |

其他頁的投影片與備忘稿與 HEAD 相同。

### `docs/final/final-slides.pptx`（27 頁）

| 頁 | 內容 | 修改者 |
| --- | --- | --- |
| 19 | E1 Lite 設計，備忘稿 161 → 360 個漢字 | acceptor |
| 20 | E1 Lite 結果，備忘稿 175 → 374 個漢字 | acceptor |
| 21 | E2 設計，備忘稿 184 → 475 個漢字 | acceptor |
| 22 | E2 結果，備忘稿 179 → 470 個漢字 | acceptor |

投影片沒有改，其他頁的備忘稿與 HEAD 相同。

## 3. 檢查

- 用語紅線：在兩份的備忘稿搜尋 P90、百分位、警特報、Google Maps、只留在、已驗證、驗證過、「比…準」、完全自主；每一筆都是否定語境，或是 H1 的比較對象（M1 對 B0，附「只在 C2＋C3、開發數字」）。
- 敏感內容：備忘稿中沒有 `sk-ant`、氣象署授權碼格式或座標格式的字串。
- 首頁換回：主 session 修改前把工作檔備份在 scratchpad；修改後第 2 頁起的備忘稿與修改前逐字相同。

## 4. 程序偏離（補記）

首頁換回是在報告前時間緊迫時，主 session 直接修改 acceptor 的工作檔，沒有先記錄契約、沒有派 Executor、沒有 commit。本 worklog 與 D-114 是事後補記。

## 5. 未同步的檔案

這兩份 pptx 是報告當天實際使用的版本，與 builder 不一致：

- `docs/final/build_final_slides.py` 以預設方式或 `--talk20` 重建，會產生 27 頁版 HEAD 的備忘稿與 20 頁、帶背景照片首頁的 20 頁版，覆蓋上述手動修改。
- `docs/final/final-slides-script.md`（第 19–22 頁）與 `docs/final/final-slides-20-script.md`（頁數、頁碼對照與字數）沒有更新。

下次修改簡報前，要先決定以手動版或 builder 為準，再同步。
