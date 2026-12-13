# Audit record：W-MVP-HANDOVER，cycle 3，R1（第二輪 V2：新影片的網址與現況寫進交付文件，以及 TI-HO-1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | Lightweight：acceptor 的直接指示 D-76，加上 D-78（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 195、197 行；D-78 推翻 D-77（第 196 行）），以及 DA derivation `docs/governance/records/decisions/derivation-mvp-handover.md`（v1）第 2.1、4（A-3 (c)、A-5 (b)、A-6）、5、6 (B)、7、8（HG-7）、9 節。高風險類別依 `decision-20261117-high-risk-categories.md`（derivation 第 7.1 節判定涉及 H-3） |
| 受審 subject | branch `video-reshoot`（本機，未 push），commit S＝`c7578aeb1578b13a80161be0e7b4aba3b282e79b`。V2 的兩個 commit：`7201102370278a294948a53b44219be15d192ecb`（網址與現況、F-3、F-4）與 `c7578ae`（TI-HO-1）；父 commit 是 V2 之前的 `371152986f22c0a88b7c815048bf2885c8b9a06a`。其他基準：PR #103 的 merge commit `2620bedb6afa301379f93f02527c20a9f49afa3f`、產品基線 `85a5c5a`。來源是審查包 01 的 `git rev-parse` 與 `git log`。派工時主 checkout 的 HEAD＝S，工作樹只有三個不相關的未追蹤檔（01 的 `git status --short`），所以我用 Read 讀到的追蹤中檔案就是 S 的內容 |
| Audit 種類 | R1（Lightweight independent audit；derivation 第 6 節 (B)「上傳之後的網址修改…要在 HG-1 之前納入 audit（R2 或新的 cycle）」，派工者以新的 cycle 進行；觸發同 derivation 第 7.1 節：acceptor 要求＋H-3）。不是 Spec Integration Audit |
| Round／cycle | R1／cycle 3（cycle 1：`-c1-r1.md`；cycle 2：`-c2-r1.md`、`-c2-r2.md`） |
| 角色 | `primary_reviewer`（Claude path，`gov-primary-reviewer`，fresh context）。不走 agy 的理由由派工者記錄（前兩個 cycle 的理由見 worklog 第 13 節：agy 版本與最後通過 probe 的版本不同） |
| 日期 | 2026-12-13 |

## Assurance

**(a) Context independence（治理 §2.3 四項 properties）**

1. **Independent context**：以 `gov-primary-reviewer` subagent 派工，fresh context，沒有繼承 Executor 或先前 reviewer 的對話。派工內容只有契約、紀錄、subject 的路徑與識別，以及派工者原樣產生的審查包的位置。worklog 第 17 節（Executor 的 V2 敘述）與第 16 節（派工者的紀錄）我只當作待驗證的主張。
2. **Verifiable binding**：由派工者依 Bindings §3.6 核對本次 assignment 的 transcript，記在 worklog。本 record 不自述 binding。
3. **Autonomous access**：**部分成立，已揭露。**
   - 可以自行做的：用 Read、Grep、Glob 讀契約、交付物、`docs/final/video/` 的原始檔、`build_video.py`、`build_dic3.py`、資訊圖表 PNG（目視）與審查包。
   - 不能自行做的：Bash 被 harness 拒絕。我試了一次，原文是「the set-up that it runs before each command takes up nearly all that the shell on Windows accepts」。所以 git、pytest、任何程式與 SHA-256 計算都不是我執行的。
   - 替代方式：git 的原始輸出由派工者（無角色主 session，不是 Executor）以 `handover/v2_pack.py` 對 S 產生，放在 repo 外的 `handover/v2-pack/`（MANIFEST 列 19 個檔）。我讀了 `v2_pack.py` 全文：它只執行列出的唯讀 git 指令（`rev-parse`、`status`、`log`、`diff`、`ls-files`、`show`、`grep`），文字擷取用 `git show` 的 blob 與 zipfile／PyMuPDF，與 Executor 的腳本無關；掃描只輸出筆數與位置，不輸出命中值；不碰 `data/` 或 `.env`。
   - 沒有驗證的：MANIFEST 與各檔的 SHA-256（我無法計算）。
4. **Self-written record**：本檔由我用 Write 工具寫成。

**(b) Model diversity**：Executor 是 `claude-opus-5-5`（worklog 第 17.1 節自述；effort 在該 context 記為 NOT VERIFIED，實際 binding 由派工者依 transcript 記錄）。本 review 是 `claude-opus-5-5`（Claude path）。**無 model diversity。** 實際 binding 以派工者在 worklog 的核對紀錄為準。

**存取的揭露**

- 沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有執行任何程式或伺服器，沒有讀 `docs/final/video/build/`（MP4 的長度與大小引用 c2-r2 時的派工者原始輸出 `handover/r2-pack/10-key-path-scan.txt`）。
- 每次搜尋都指定了明確的檔案或資料夾：`DESIGN.md`、`README.md`、`docs/final/dic3`、`docs/final/video`（`capture/`、`final-video.srt`、`build_video.py`）、`docs/governance/records`（具名檔案）、審查包。
- 揭露：有一次以 `docs/final` 為路徑搜尋「影片｜youtu.be｜B4 畫面」，加了排除 `devlog/`、`video/build/` 等的 glob，但從結果看排除沒有完全生效（`dic3/`、`handover-evidence/` 仍出現）。結果中沒有任何 `devlog/` 或 `video/build/` 的檔案，我也沒有開啟這兩個資料夾中的檔案。
- 沒有修改任何追蹤中的檔案；沒有 git 寫入；沒有派工 subagent；沒有使用網路、API，也沒有支出。

**實際讀過的證據**

- 契約與規則：Bindings 全文；治理 §2.3、§4.1～§4.7；Implementation Profile §6、§7；D-71～D-78 的列；`derivation-mvp-handover.md` 全文；`gov-primary-reviewer` definition。
- 先前的 audit：`-c1-r1.md`（第 1～60 行、第 236～315 行，含 F-1＝TI-HO-1）；`-c2-r1.md`（F-3 的段落）；`-c2-r2.md` 全文（F-3、F-4）。
- Worklog `20261213-mvp-handover.md` 第 400～775 行（第 12～17 節）。
- 審查包 v2-pack：01、02、03、04、05（hunk 標頭與刪除行）、06、07、08（四份 textdiff 全文；docx 與 pptx 的 S 文字以 Grep 讀）、09、10、11、12、MANIFEST；產生腳本 `v2_pack.py`。
- 審查包 r2-pack：`10-key-path-scan.txt` 的 MP4 長度、大小與 sha256 行。
- Repo（S）：`docs/final/live-demo-script.md` 全文；`docs/final/video/README.md` 全文；`final-video.srt`（`-->` 行數與最後兩行）；`build_video.py` 第 177 行；`capture/feasible.json`、`infeasible.json` 的情境名稱；`build_dic3.py` 第 7、63、110、115、394 行；`DESIGN.md` 第 1313～1330 行、第 2014 行與 Grep 結果；`README.md` 的 Grep 結果。
- PNG（目視）：`docs/final/dic3/infographic-a4.png`。

## 範圍逐項結論

### 1. 範圍：成立

- **檔案清單**（02 的 `git diff --name-status 3711529 c7578ae`）：12 個路徑，都是 M：`DESIGN.md`、`README.md`、`docs/final/dic3/` 的 7 個檔（`build_dic3.py`、`project-analysis.md`、`.docx`、`.pdf`、`infographic-a4.pptx`、`.pdf`、`.png`）、`docs/final/live-demo-script.md`、`docs/final/video/README.md`、worklog。
  - 對照 derivation 第 2.1 節：`DESIGN.md` 的修改只有 §9.5 Final Video 列一個 hunk（04 第 6～11 行；第 2.1 節 DESIGN 列第 2 點允許 §9.5 的現況句）；`README.md` 只有文件表的期末影片列（04 第 19～24 行；第 2.1 節 README 列允許「期末影片列的說明」）；DIC3 列允許 `project-analysis.md`、`build_dic3.py` 與由它產生的二進位檔；`live-demo-script.md` 是「全文可改」；`video/README.md` 在第 6 節 (B) 的範圍內；worklog 是 records。
  - 對照 derivation 第 6 節 (B)：新網址需要更新的 README、`DESIGN.md` §9.5、DIC3、資訊圖表都在其中。
- **不該變動的路徑**（03）：`src`、`app`、`tests`、`pyproject.toml`、`.streamlit`、`experiments`、`docs/ui`、`docs/spec`、`docs/cr`、`docs/requirement`、`prototype`、`.claude`、`CLAUDE.md`、`AGENTS.md`、簡報三檔（`final-slides.pptx`、`build_final_slides.py`、`final-slides-script.md`）、`docs/final/ui-guide`、`docs/final/paper`、`docs/final/devlog`、`docs/final/handover-evidence`，以及影片原始檔（`narration.md`、`final-video.srt`、`demo-frames`、`build_video.py`、`capture`）對 `3711529` 都是 exit 0；程式路徑對 `85a5c5a` 也是 exit 0。
- **HG-4 的預先核對**（02 的 `85a5c5a..S`）：每個路徑都在第 2.1 節 ∪ 第 6 節 (B) ∪ records ∪ `docs/handoff/` 之內。V2 之前的路徑已由 cycle 1、2 審查。
- **Records**（05）：worklog 只有一個 hunk `@@ -660,3 +660,115 @@`，沒有刪除行，也就是只新增第 17 節，沒有改動先前各節。
- **每個修改都對應 checklist 的一列**：
  - V2-1 → `README.md` 第 95 行。
  - V2-2 → `DESIGN.md` 第 1327 行。
  - V2-3「不修改」→ 我以 Grep 核對：`DESIGN.md` 其他講到影片的只有第 1248、1304 行（計畫表）、第 2004 行（DOC-4 的既有 Change Log 列）與第 1317 行（§9.5 首段，沒有影片的現況句），沒有 D-77、「不重拍」、舊網址。理由成立。
  - V2-4 → `project-analysis.md` 第 26 行。
  - V2-5 → `build_dic3.py` 的 docstring 與第 15 區。
  - V2-6 → 五個二進位檔。
  - V2-7 → `live-demo-script.md` 第 18、87、114 行。
  - V2-8 → `video/README.md` 第 13、14、16 行。
  - V2-9 → worklog。
  - 第 17.7 節的表 → `build_dic3.py` 第 1 區與 docstring、`project-analysis.md` PI（第 51 行）與二進位檔。
  - 04 中沒有 checklist 以外的 hunk。

### 2. 網址與事實：成立（一項 Low 見 F-1）

- **新網址 `https://youtu.be/HSCrkiSuj-M` 的位置**（12，以及我自己的 Grep）：
  - `README.md:95`（影片列）。
  - `DESIGN.md:1327`（§9.5）。
  - `docs/final/dic3/project-analysis.md:26`；`build_dic3.py:384`（第 15 區）。
  - DIC3 的產出：docx（08 docx 文字第 22 行）、報告 PDF（08 textdiff 第 13 行）、資訊圖表 pptx（08 pptx 文字第 232 行）、資訊圖表 PDF（08 textdiff 第 18 行）、PNG（目視：第 15 區第 5 點）。
  - `docs/final/video/README.md:14`。
  - `docs/final/live-demo-script.md:18、114`。
- **舊網址 `kAsRXyvdqr4` 剩下的位置**（12）：
  - `docs/final/video/README.md:14`，標成「B4 版本（2026-12-06；程式基線 `058b19e`…）」。這是說明沿革的位置，與 worklog 第 16 節的安排一致。
  - `docs/final/handover-evidence/scan-baseline-raw.txt` 第 60、115、139、150 行。這是 cycle 1 的掃描輸出，屬當時的證據，03 證明本輪沒有改動它。
  - 兩者都有合理理由。其他交付文件沒有舊網址、「10 分 20」「10 分 22」或 D-77 的註明（12；`DESIGN.md` 與 `README.md` 的 Grep）。`video/README.md:9` 的 D-77 只出現在「D-78（推翻 D-77 的 (A)…）」的依據說明中。
- **數字和建置結果一致**：
  - 長度 10 分 39 秒：r2-pack 10 第 13 行「mvhd duration: 638.80 s = 10 min 38.8 s」，四捨五入為 10 分 39 秒。`video/README.md:13` 的「建置紀錄的旁白合計 638.2 秒」與 worklog 第 14.3 節 #2 相同。
  - 大小：r2-pack 10 第 9 行 102567440 bytes，與 `video/README.md:13`「約 102.6 MB（102,567,440 bytes）」相同（以 10⁶ 計，與前一版「99.4 MB」的算法一致）。
  - 字幕 180 行：我以 Grep 數 `final-video.srt` 的 `-->` 是 180；最後一行 `00:10:33,862 --> 00:10:37,350`（第 718 行），在 638.80 秒之內。
  - 1080p、30 fps：`build_video.py` 第 177 行 `pres.CreateVideo(MP4, True, 5, 1080, 30, 90)`。
  - 27 頁簡報、第 18 頁之後 6 張示範畫面：`demo-frames/` 有 d1～d6 六張（02 的 `2620bed..S`）；「與上一列相同的版本」：02 的 `2620bed..S` 清單沒有 `final-slides.pptx`，所以 S 上的簡報就是 PR #103 的版本，也就是 `video/README.md:11` 寫的影片所用的簡報。
  - 影片原始檔在 R2 之後沒有變動：03 對 `3711529` 的 `narration.md`、srt、`demo-frames`、`build_video.py`、`capture` 都是 exit 0。
- **沒有寫成舊影片已下架**：`video/README.md:16`「舊影片在 YouTube 上是否下架由 acceptor 決定」；其他檔案沒有「下架」的陳述。
- **沒有證據不足的影片內容宣稱**：
  - 交付文件描述的是建置出的影片的組成（簡報＋示範畫面、AI 旁白、長度），都可以由 commit 中的原始檔與建置紀錄核對；沒有寫「YouTube 上的影片與 MP4 位元相同」。
  - YouTube 上的影片就是那個 MP4，依據是 acceptor 親自審看後上傳並交回網址（worklog 第 16 節；RB-2）。派工者的 oEmbed 只核對到標題，這一點我也無法核對（見 NOT VERIFIED）。
  - DIC3 第 26 行新句的示範入口標示少了「腳本化的 Planner」，見 F-1。

### 3. F-3、F-4 與 A-5 (b)：成立

- **F-3（c2-r1／c2-r2，Low）：已解決。**
  - `live-demo-script.md` 第 18 行：改為新網址、2026-12-13 在 MVP+ 上重拍、同一位置插入 6 張示範畫面。「同樣的兩個情境」與 `capture/feasible.json` 第 2 行「示範：可行的計畫（附上 Planner 的補充說明）」、`infeasible.json` 第 2 行「示範：重新規劃兩次之後仍然不可行」相符，也與稿中第 3 節步驟 1、3 的情境相同。
  - 第 87 行：新影片是 12/13 在 MVP+ 上重拍、介面與現場相同；12/06 的前一版是 B4；「MVP+ 只改了呈現層」沿用原句。
  - 第 114 行：新網址；「現場的備案以上表的截圖為準」。
  - `DESIGN.md` §9.5、README 影片列、DIC3：都已改寫（第 2 項），D-77 的「不重拍」註明已移除。
- **F-4（c2-r2，Low）：已解決。** `video/README.md:13` 改為 638.80 秒、638.2 秒、約 102.6 MB（102,567,440 bytes）、180 行，與上面的核對相同；第 14 行由「待上傳」改為新網址。
- **A-5 (b)**：
  - 備案截圖仍指向 `docs/final/ui-guide/img/`（第 104～112 行的表沒有改；04 的 hunk 只在第 18、87、114 行）；第 114 行明寫影片不是備案的依據，備案以 UI Guide 的截圖為準。沒有改回指向 `video/demo-frames/`。
  - 時間合計沒有變：第 5 行「約 2 分 30 秒」、第 19 行「2 分 30 秒」「7 分 30 秒」、第 20 行「約 2 分鐘」、第 3 節表的秒數（15、40、25、15、50、5）與第 64 行「合計約 2 分 30 秒」都在 04 的 hunk 之外。

### 4. TI-HO-1（c1-r1 F-1）：成立

- 資訊圖表第 1 區：`build_dic3.py` 的 `L("入口", …)` 改為「正式入口（需設定與金鑰）；示範入口（模擬，合成資料與腳本化的 Planner）」（04 第 47～48 行）。
- `project-analysis.md` PI：「…分正式入口與示範入口（模擬，合成資料與腳本化的 Planner），兩者共用…」（04 第 78～79 行）。
- 用字一致：與 `README.md:95`、`DESIGN.md:1327` 的「示範入口（模擬，合成資料與腳本化的 Planner…）」相同。c1-r1 的 disposition 要求「補上（模擬）」，實際補得更完整。
- 產生的檔案有反映：
  - docx 文字第 42 行、報告 PDF（08 textdiff 第 22～23 行）。
  - 資訊圖表 pptx（08 textdiff 第 6 行）、PDF（08 textdiff 第 10～11 行）。
  - PNG 目視：第 1 區「入口」兩行都在框內，與第 2 區之間沒有重疊。
- 同一份報告的第 26 行（V2 新寫的句子）沒有用同一套標示，見 F-1。

### 5. H-3 與 derivation 第 5 節：成立（一項 Low 見 F-1）

- **新增或修改的句子逐條檢查**（04 中全部的 + 行，以及 08 的二進位文字差異）：
  - `ETA_safe`、P90、百分位數：新句沒有提到。
  - 降雨機率 ≥70%、警特報：沒有提到。
  - Google Maps、配速準確度：沒有提到。
  - 折返判斷：沒有提到。
  - 隱私「只留在使用者的電腦上」：沒有。
- **第 5 節第 3、4、7 條**：
  - AC-9：DIC3 第 26 行「MVP+ 畫面在實際投影機上的可讀性（AC-9）」列在「仍待完成或確認的」之下；第 15 區「投影 AC-9 尚未確認」。沒有宣稱完成。
  - P15：「報告用筆電的演練」列在待完成；示範稿第 10 行「NOT RUN」沒有改。
  - 論文：「會議論文初稿」「論文的作者欄與正文修改後的重新編譯」待完成；第 15 區「論文初稿…完成」是既有字串，指初稿，不是定稿。
  - demo site：DIC3 第 26 行仍寫「公開的 demo site 沒有架設」；`DESIGN.md` 第 1329 行不變。
- **示範入口標成模擬、合成資料**：
  - README、DESIGN：「模擬，合成資料與腳本化的 Planner，不是實際執行」。
  - DIC3 PI 與第 1 區：同上（第 4 項）。
  - DIC3 第 26 行：「來自標示『模擬』、只用合成資料的示範入口」，少了腳本化的 Planner（F-1）。
  - 示範稿第 18、87、114 行：沒有提到示範入口本身，只說介面是 MVP+；稿首第 6、13 行的標示不變。
  - 第 15 區「本機示範」是既有字串。
- **第 5 節第 6 條**：沒有把示範畫面寫成實際執行或實驗結果；README、DESIGN 明寫「不是實際執行」。
- **DIC3 的實驗數字沒有改變**：08 的四份文字差異只有兩處（docx／報告 PDF 的第 26 行段落與 PI；資訊圖表的第 1 區與第 15 區）。其他段落與文字框，包含 E1 Lite（8.31／17.75、20.28／25.87、9.97／14.56）、E2（0/8、8/8、3/5、5/5）、17,538／17,382，在 PNG 目視與 pptx 文字中都和修改前相同。PDF 的 metadata 只有建立時間改變。

### 6. 重現性：成立

- `build_dic3.py` 第 7、63 行：報告的 docx 由 `project-analysis.md` 逐行產生；第 110 行由 Word 匯出 PDF；第 394 行由 PowerPoint 匯出資訊圖表 PDF。
- 08 是派工者以 `git show` 取 blob、以 zipfile／PyMuPDF 擷取的文字，與 Executor 的 `diff_dic3_text.py` 無關。比對結果：
  - docx 第 22 行＝S 上 `project-analysis.md` 第 26 行（去掉反引號）；docx 第 42 行＝PI 行。
  - pptx 第 16 行＝`build_dic3.py` 第 1 區的字串；第 232 行＝第 384 行的字串。
  - 文字差異的範圍正好等於 md／py 的修改範圍，沒有多出或缺少的段落。
- 頁數：報告 PDF `pages=5`（修改前後都是 5；08 textdiff 第 4～5 行）；資訊圖表 PDF `pages=1`。
- 不要求位元組相同（derivation 第 7.2 節第 5 項）。

### 7. HG-7 與隱私：成立

- **HG-7**（07）：README 12 個 fenced code block、`DESIGN.md` 15 個，在 `2620bed` 與 S 上逐字相同（`identical=True`）。另外 04 顯示 V2 對這兩個檔只改了表格列，沒有碰到指令。
- **新增文字行**（11，`3711529..S`、排除二進位檔）：`anthropic-key`、`generic-key-assign`、`cwa-key`、`win-user-path`、`repo-abs-path`、`username`、`email`、`latlon-pair` 都是 0。
- **二進位檔擷取出的文字**：我以 Grep 對 08 的全部檔案搜尋 Windows 路徑（`X:\`、`Users\`、`AppData`）、e-mail、OS 使用者名稱與 `sk-ant`：0 筆。
- **Metadata**（09、08、10）：
  - docx 與 pptx 的 `core.xml` 中 `creator`、`lastModifiedBy` 都是空字串；`app.xml` 的 `Company`、`Manager` 是空的，`Application` 是範本的「Microsoft Macintosh Word／PowerPoint」，不是使用者的資訊。
  - 兩份 PDF 的 metadata：`author` 是空字串，只有標題、Office 的 creator／producer 與時間。
  - PNG 的 chunk 是 IDAT、IEND、IHDR、gAMA、pHYs、sRGB，沒有 tEXt、iTXt、zTXt、eXIf。
- **追蹤中的私有檔**（06）：`.env`、`*.gpx`、`*.fit`、`data/*`、`devlog/sessions/*`、`video/build/*`、`*.zip`、`.claude/launch.json` 都沒有被追蹤。
- 新句沒有座標或私有地點；示範稿的「示範出發點」等是合成情境的名稱。

### 資訊圖表的版面（目視）

- 第 1 區：「入口」的兩行在框內，沒有溢出，與下方第 5 區、右方第 2 區之間沒有重疊。
- 第 15 區：五點都在框內；第 5 點的影片句連同網址換成三行，最後一行「傳；本機示範；投影 AC-9 尚未確認」在框的底線之上，沒有被裁切，與第 14 區之間沒有重疊。
- 其他區與 cycle 1 時目視的內容一致（實驗數字見第 5 項）。

### 觀察（不是 finding）

- `DESIGN.md` §13 的 W-MVP-HANDOVER 列（第 2014 行）沒有提到影片重拍。V2-3 的理由（該列寫的「§9.5 改為 `85a5c5a` 的現況」對 V2 仍成立，第 2.1 節只允許一列記本工作）可以接受；這一列沒有因 V2 而變得不正確。影片重拍的事實由 §9.5、`video/README.md` 與 D-78 承載。

## Findings

| ID | Severity | Blocking | 摘要 |
| --- | --- | --- | --- |
| F-1 | Low | 否 | DIC3 `project-analysis.md` 第 26 行（V2 新寫）提到示範入口時寫「標示『模擬』、只用合成資料」，沒有「腳本化的 Planner」，與同一份報告的 PI 行及 README、DESIGN 的標示不一致 |

**F-1（Low，non-blocking）**

- 證據：
  - `docs/final/dic3/project-analysis.md` 第 26 行：「…示範畫面是 MVP+ 的介面，來自標示「模擬」、只用合成資料的示範入口）」（04 第 70 行；12 第 5 行）。
  - 產生的檔案相同：docx 文字第 22 行；報告 PDF（08 textdiff 第 14～15 行）。
  - 對照：同一份報告的 PI（第 51 行）是「示範入口（模擬，合成資料與腳本化的 Planner）」；`README.md:95`、`DESIGN.md:1327` 是「示範入口（模擬，合成資料與腳本化的 Planner，不是實際執行）」。
- 依據：derivation 第 4.1 節 A-3 (c)「示範入口在每一處出現時，都標明『模擬』、合成資料、腳本化的 Planner」；TI-HO-1 的用字一致。
- 風險：低。這句已寫「模擬」與「只用合成資料」，沒有把示範寫成實際執行或實驗結果；同一份報告的 PI 有完整的標示。缺的只是三項中的一項。
- 建議：之後若再修改 DIC3，把第 26 行的括號改成和 PI 相同的寫法，例如「來自示範入口（模擬，合成資料與腳本化的 Planner）」，再以 `build_dic3.py` 重新產生。報告與資訊圖表的頁數、版面要再確認一次。
- Disposition：不延長本 cycle。owner 是 Executor（由派工者決定是否在合併前處理）；若在 S 之後修改，依 HG-6 那是非 records 的變更，要另經審查。

## NOT RUN／NOT VERIFIED

- **NOT RUN（本 review）**：任何 git、pytest 或程式（Bash 被拒）；`build_dic3.py` 的重跑（以 08 的文字比對代替，derivation 第 7.2 節第 5 項允許）。
- **NOT VERIFIED（本 review）**：
  - 審查包 v2-pack 的 MANIFEST 與各檔的 SHA-256：我無法計算。派工內容寫 MANIFEST 本身的 sha256 是 `e76efb6d…d3ef`，我也無法核對。
  - YouTube 上 `https://youtu.be/HSCrkiSuj-M` 的內容是否就是 sha256 `c40ce624…4594` 的 MP4，以及 YouTube 顯示的長度（10:38 或 10:39）：需要網路與播放，不在本 review 可以取得的證據內。交付文件沒有宣稱兩者位元相同；連結的依據是 acceptor 親自上傳（RB-2）。若 acceptor 方便，可以在 YouTube 上確認長度顯示 ≥ 10:00。
  - MP4 的長度與大小：MP4 不在 git 中；我引用的是 c2-r2 時派工者的原始輸出（r2-pack 10），以及 03 證明影片原始檔在那之後沒有變動。
- **交付物中照實標示、不屬本 cycle 完成條件的事項**：AC-9 的實際投影、P15 的演練、論文作者欄與 Overleaf 重新編譯、devlog 重新匯出、舊影片是否下架。
- **Release gate**：HG-2（M 上的 pytest）、HG-5、HG-6 由派工者在合併前執行，不在 R1 的範圍內。

## 結論

- 範圍：V2 的 12 個路徑都在 derivation 第 2.1 節與第 6 節 (B) 之內，每個修改都對應 worklog 第 17.2、17.7 節的一列；程式、簡報、論文、ui-guide、影片原始檔、handover-evidence 都沒有變動。
- 網址與事實：新網址出現在所有要求的位置與產生的檔案中；舊網址只留在有理由的兩處；長度、大小、字幕行數與建置結果一致；沒有「舊影片已下架」或沒有證據的內容宣稱。
- F-3、F-4 已解決；A-5 (b) 的備案截圖與時間合計不變。
- TI-HO-1 已處理，產生的檔案有反映；資訊圖表第 1、15 區沒有溢出或重疊。
- H-3、derivation 第 5 節、DIC3 的實驗數字、重現性（報告 5 頁）、HG-7 與隱私都成立。
- 只有一項 Low（F-1），不 blocking。不需要其他 authority：沒有契約語義不足或 boundary 疑義需要交 Design Authority。

VERDICT: CLOSURE
