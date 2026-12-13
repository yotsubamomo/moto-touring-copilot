# Audit record：W-MVP-HANDOVER，cycle 2，R2（第二輪 V1：期末影片重拍的 closure review）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | 同 R1：Lightweight，acceptor 的直接指示 D-76＋D-78（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 195、197 行）＋ DA derivation `derivation-mvp-handover.md`（v1）第 2.1、4、5、6 (B)、7、9 節 |
| 受審 subject | branch `video-reshoot`（本機，未 push），commit S2＝`7c68a57ab12f196ffac126ec430714ec4f65a4f8`，父 commit `7327fc8f186ca92cdfcaf1b8fefaaf053924bc1d`。R1 審查的是 `9a23a38df8677874f1f6e7a99529b4713c5656ac`。`9a23a38..S2` 有 2 個 commit：`7327fc8`（R1 record 與 worklog 第 13 節，records-only）、`7c68a57`（Executor 的 targeted correction）。來源是審查包 r2-pack 01 的 `git log`。派工時主 checkout 的 HEAD＝S2，工作樹只有三個不相關的未追蹤檔（01 的 `git status --short`），所以我用 Read 讀到的追蹤中檔案就是 S2 的內容 |
| Audit 種類 | R2（closure review；治理 §4.4）。不是 Spec Integration Audit |
| Round／cycle | R2／cycle 2；R1 record 是 `20261213-mvp-handover-c2-r1.md` |
| 角色 | `primary_reviewer`（Claude path，`gov-primary-reviewer`）。依 Bindings §3.7 第 1 項延續我 R1 的 context，並從磁碟重讀修正後的檔案與 diff。走 Claude path 的理由由派工者記在 worklog 第 13 節（agy 版本與最後通過 probe 的版本不同） |
| 日期 | 2026-12-13 |

## Assurance

**(a) Context independence（治理 §2.3 四項 properties）**

1. **Independent context**：R2 延續同一 reviewer 的 R1 context（治理 §2.3 第 1 項、Bindings §3.7 第 1 項允許）。我沒有繼承 Executor 的 context。修正後的 `narration.md`、`video/README.md` 與 worklog 第 13～14 節都從磁碟重讀；審查包 r2-pack 是重新產生的，我重讀了其中各檔。派工內容附了派工者看過的結果與 Executor 的 concern，我都當作待驗證的主張，自行核對（見下文）。
2. **Verifiable binding**：由派工者依 Bindings §3.6 核對本次 assignment 的 transcript，記在 worklog。本 record 不自述 binding。
3. **Autonomous access**：**部分成立，已揭露，同 R1。**
   - Bash 仍然不可用（R1 時兩次被 harness 以 set-up 過長拒絕），本輪沒有再試。git、pytest 與任何程式都沒有由我執行。
   - git 的原始輸出由派工者以同一個 `video_pack.py`（R1 時已讀過全文）對 S2 與基準 `2620bed` 產生，放在 repo 外的 `handover/r2-pack/`；MANIFEST 列 12 個檔。MANIFEST 的 SHA-256 我無法自行計算。
   - 我自行用 Read、Grep 讀 `narration.md`、`video/README.md`、worklog、`DESIGN.md`、`app/mtc_demo/`（`cases.py`、`backend.py`、`fixtures.py`）與 R1 讀過的 PNG。
4. **Self-written record**：本檔由我用 Write 工具寫成。

**(b) Model diversity**：Executor 是 `claude-opus-5-5`。派工者在 worklog 第 13 節記錄的 V1 Executor transcript 是 166 則，全部 (`claude-opus-5-5`, `high`)。correction 的 binding 由派工者另行記錄。本 review 是 `claude-opus-5-5`（Claude path；R1 的 transcript 由派工者記為 97 則，全部 (`claude-opus-5-5`, `high`)）。**無 model diversity。**

**存取的揭露**

- 沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有執行任何程式，沒有讀 `docs/final/video/build/`。
- 每次搜尋都指定了明確路徑：`docs/final/video/README.md`、`DESIGN.md`、`app/mtc_demo`、`docs/governance/records`、r2-pack 與 v1-pack 內的檔案。
- 揭露：為了確認 `win-user-path` 的 3 個命中，我用 Grep 搜尋了 `docs/governance/records`。結果也列出了一些既有紀錄中的本機路徑。這些路徑在本次 diff 之外，不屬於本 R2 的範圍，我沒有進一步讀取那些檔案。
- 沒有修改任何追蹤中的檔案；沒有 git 寫入；沒有派工 subagent；沒有使用網路、API，也沒有支出。

**實際讀過的證據**

- r2-pack：01、02（前 30 行，含 `2620bed..S2` 的完整清單）、03、04（hunk 標頭，以及 narration 第 590～629 行）、06、08、09、10、11（各節標頭，與 v1-pack 11 對照）、MANIFEST。
- v1-pack：04 的 hunk 標頭、11 的各節標頭（對照用）。
- Repo（S2）：
  - `docs/final/video/narration.md` 第 85～116 行。
  - `docs/final/video/README.md` 第 13 行（Grep）。
  - worklog `20261213-mvp-handover.md` 第 528～616 行（第 13、14 節）。
  - `DESIGN.md` 第 1729、1881 行（Grep）。
  - `app/mtc_demo/cases.py` 第 56、131～134 行；`backend.py` 第 131～137 行；`fixtures.py` 第 193～197 行（Grep）。
- R1 時已讀、本輪沿用的：審查包 07（簡報逐頁文字，r2-pack 的 07 SHA-256 與 v1-pack 相同）；`demo-frames/d3-validation.png`（r2-pack 09 中 6 張的 hash 與 v1-pack 相同）。

## 1. R1 findings 的狀態

### F-1（Low）：**已解決**

- 修正：`narration.md` 第 115 行（S22）在「報告判定不支持 H2。」之後補上「A1、A2 的時間由 LLM 寫出，有效計畫不表示實際可行；」（r2-pack 04 第 623 行）。
- 一致性：
  - 簡報第 22 頁：審查包 07 第 511 行「A1、A2 的時間由 LLM 寫出；Oracle 只檢查『自己宣告的時間』下是否滿足限制，有效計畫不表示實際可行」。用字一致。r2-pack 07 的 SHA-256 與 v1-pack 相同，簡報沒有改。
  - `DESIGN.md` 第 1729 行（VP-D1）：「A1、A2 的時間由語言模型寫出，所以 Valid Plan Yield 與 Oracle 違規率在 A1、A2 上表示『計畫在自己宣告的時間下滿足限制』，不表示計畫實際可行」。第 1881 行同義。
  - 旁白緊接著「A1、A2 的時間由 LLM 寫出」說「有效計畫不表示實際可行」，指的就是 A1、A2，沒有擴大成對 A3 的陳述。
- 字幕：r2-pack 08 顯示字幕與旁白在正規化後完全相同，所以這句也在字幕中。

### F-2（Low）：**已解決**

- 修正：`narration.md` 第 87 行（D3）補上「規則四通過，是因為示範情境附了合成的路況資料，裡面沒有封閉或管制事件；真實日期沒有路況來源時，規則四是 UNKNOWN。」（r2-pack 04 第 600 行）。
- 和程式一致：
  - `app/mtc_demo/cases.py` 第 130～134 行：D1～D3 的情境「示範：可行的計畫（附上 Planner 的補充說明）」使用 `DemoTools(road_source=True)`；其他情境預設 `road_source=False`（第 56 行）。
  - `backend.py` 第 134 行：`road_events=fixtures.road_events_input(tools.road_source)`。
  - `fixtures.py` 第 193～197 行：有來源時回傳 `RoadEventsInput(True, (), evidence_row("EV-ROAD"))`，事件清單是空的；docstring 寫「With a source: no event on the route (rule 4 can pass); without: no source (UNKNOWN)」。
  - 所以「附了合成的路況資料」「沒有封閉或管制事件」都和程式一致。
- 和畫面一致：`d3-validation.png`（R1 目視，hash 未變）的 Mission Validation 規則 4 路況 PASS，Validation Matrix 規則 4 FAIL 0。
- 和規則定義一致：簡報第 11 頁（07 第 254～255 行）規則 4 的 PASS 條件是「路線上沒有封閉或管制事件」，UNKNOWN 是「沒有事件來源（不得預設 PASS）」。旁白的「真實日期沒有路況來源時，規則四是 UNKNOWN」和 S11、D5 一致。
- 這句明寫路況資料是「合成的」，所以強化了示範畫面的模擬標示（derivation 第 5 節第 6 項），沒有把示範寫成實際執行。

### F-3（Low，V2 追蹤）：**仍開著，處理方式成立**

- worklog 第 13 節把 F-3 列為 V2 的 checklist 項目，並寫明 `live-demo-script.md` 在 derivation 第 2.1 節是「全文可改」。這和我 R1 的建議一致。
- r2-pack 03 顯示 `live-demo-script.md`、`DESIGN.md`、`README.md`、DIC3 對 `2620bed` 都沒有差異，V1 與本 correction 都沒有動它們。
- F-3 不是 blocking，不在 R2 的關閉範圍內。在 HG-1 之前由 V2 的 audit 核對。

## 2. Correction 是否帶進新的問題

### 範圍：成立

- r2-pack 02 的 `2620bed..S2` 清單，和 R1 時的 `2620bed..9a23a38` 相比，只多了 `docs/governance/records/audit/20261213-mvp-handover-c2-r1.md`（records）。其他路徑相同，而 `narration.md`、`final-video.srt` 與 worklog 本來就在清單中。
- r2-pack 04 的 hunk 標頭與行數和 v1-pack 04 完全相同（`README.md` `@@ -1,26 +1,47 @@`、`build_video.py` 四個 hunk、`capture/` 各檔、`narration.md` 四個 hunk）。narration 的兩處修改都是同一行內的文字替換（第 87、115 行），所以行數不變。
- 09 的 6 張 PNG hash 與 R1 相同，示範畫面沒有改。
- `7327fc8..S2` 的 name-only 清單我沒有 shell 可以直接取得。以上的比對，加上 01 的 commit 訊息，支持派工者所說的「只有 `narration.md`、`final-video.srt` 與 worklog」。
- 03：對 `2620bed`，程式路徑、凍結文件、`DESIGN.md`、`README.md`、簡報、示範稿、DIC3、UI Guide、論文、devlog、handover-evidence 都是 exit 0；對 `85a5c5a` 的程式路徑也是 exit 0。

### 用語規則與 derivation 第 5 節：成立

- r2-pack 11 與 v1-pack 11 的各節標頭相比，只有 `narration.md :: 合成` 由 4 筆變 5 筆、`final-video.srt :: 合成` 由 3 筆變 4 筆，也就是 D3 新加的「合成的路況資料」。其他詞（P90、百分位、警特報、Google、驗證過、投影、實際執行、實驗結果、模擬、B4、基線、測試數）的筆數都沒有變。
- 我逐字讀了兩句新句：
  - 沒有把 `ETA_safe` 稱為百分位數。
  - 沒有提到 ≥70% 規則、Google Maps、折返、隱私或 AC-9。
  - 沒有「已驗證」之類的宣稱；D3 的句子反而標明路況資料是合成的。
  - 沒有把示範畫面寫成實際執行或實驗結果。
  - 第 5 節第 1～7 條都沒有違反。

### 長度、段數與字幕：成立

- r2-pack 10：MP4 的 `mvhd` 是 638.80 秒＝10 分 38.8 秒，≥ 600 秒（A-6 (b)；`requirements_proposal.txt` 第 181 行「超過 10 分鐘」）。
- r2-pack 08：33 段（S1～S18、D1～D6、S19～S27）；字幕 180 行；正規化後 2741 字，與旁白完全相同；最後一句結束於 00:10:37,350，在 MP4 長度之內。
- 派工者寫的「2741 字、180 行、最後一行結束於 00:10:37,350、638.80 秒」與審查包相符。

### 隱私與憑證：成立

- r2-pack 10：`2620bed..S2` 的新增行中，`anthropic-key`、`generic-key-assign`、`cwa-key`、`repo-abs-path`、`username`、`latlon-pair` 都是 0；`win-user-path` 3 筆。MP4 位元組的 `win-user-path`、`repo-abs-path`、`username` 都是 0。
- 我自行定位這 3 筆，用 Grep 搜尋 `docs/governance/records`，樣式同 `video_pack.py` 第 120 行：
  1. worklog 第 496 行，`X:\Users\`（R1 時已確認）。
  2. worklog 第 597 行（第 14.4 節），`X:\Users\`。
  3. **R1 record `20261213-mvp-handover-c2-r1.md` 第 171 行**，是我寫的「`X:\Users\`」引述。
  - 三筆都是掃描樣式的描述，不是實際路徑。派工者說三筆「都是 worklog 裡的樣式描述」，實際上第 3 筆在 R1 record 中，不在 worklog，但性質相同，結論不變。
  - 本次 diff 涉及的其他檔案（`narration.md`、srt）沒有命中；`username` 0 筆。
- r2-pack 06：追蹤中沒有 `.env`、GPX、FIT、`data/`、`video/build/`、`*.zip`、`.claude/launch.json`。
- 旁白的兩句新句沒有私有資料或座標。

## 3. Executor 的 concern：`video/README.md` 的長度、大小與字幕行數已過時

- 事實：`docs/final/video/README.md` 第 13 行仍寫「10 分 22 秒（MP4 的 `mvhd` 是 621.92 秒；建置紀錄的旁白合計 621.3 秒）、1080p、30 fps、約 99.4 MB（99,362,959 bytes）；字幕 175 行」。
- 重建後的實際值：r2-pack 10 是 638.80 秒、102,567,440 bytes；r2-pack 08 是 180 行。所以 S2 上這一行的長度、大小、行數三個數字都不正確。
- worklog 第 12.7 節的示範時段與長度也是 V1 的值，但 worklog 是工作紀錄，第 14.5 節已寫出新值，不需要修改。

**判定**：記為新的 finding **F-4（Low，non-blocking；V2 的必要修改）**，不構成 R2 的 blocking finding。理由：

1. **不是誠信問題**。舊值與新值都 ≥ 10 分鐘，影片確實超過課程要求。README 沒有因此宣稱任何沒做的事；錯的是描述性的數字，不是「已執行」「通過」的宣稱。
2. **在 V2 的範圍內，而且 V2 有必要的 audit**。`video/README.md` 在 derivation 第 6 節 (B) 與 D-78 的 V2 範圍內，V2 本來就要改這個檔（新網址、D-77 的註明）。D-78 與 derivation 第 6 節 (B)、第 9 節規定 V2 的修改要在 HG-1 之前納入 audit。分支只在本機，push 與合併保留給 acceptor（RB-1），所以這三個數字在合併之前一定還會再被審查。
3. **不影響 acceptor 審看 MP4**。acceptor 看的是 MP4 本身；worklog 第 14.4、14.5 節已寫出正確的長度與示範時段。

**但有條件**：如果 V2 沒有發生（例如 acceptor 決定不上傳新影片，或改變 V2 的範圍），README 的這一行仍然必須在 HG-1 之前改正，否則合併進 `main` 的 README 會寫錯影片的長度、大小與字幕行數。

## Findings

| ID | 來源 | Severity | Blocking | 狀態／摘要 |
| --- | --- | --- | --- | --- |
| F-1 | R1 | Low | 否 | **已解決**：S22 補上的限定語與簡報第 22 頁、`DESIGN.md` 第 1729、1881 行一致 |
| F-2 | R1 | Low | 否 | **已解決**：D3 補上的規則四說明與 `cases.py`、`fixtures.py`、`d3-validation.png`、簡報第 11 頁一致 |
| F-3 | R1 | Low | 否 | 仍開著，已列入 V2 的 checklist（worklog 第 13 節）；在 HG-1 之前由 V2 的 audit 核對 |
| F-4 | R2（correction 直接造成） | Low | 否 | `docs/final/video/README.md` 第 13 行仍寫 V1 的「10 分 22 秒、約 99.4 MB、字幕 175 行」；實際是 638.80 秒（10 分 39 秒）、102,567,440 bytes、180 行 |

**F-4（Low，non-blocking）**
- 證據：
  - `docs/final/video/README.md` 第 13 行。
  - r2-pack 10 第 9、13 行（102567440 bytes；638.80 s）。
  - r2-pack 08 第 3、5 行（180 行；最後一句 00:10:37,350）。
  - worklog 第 605 行（Executor 自己提出的 concern）。
- 依據：derivation 第 4.1 節 A-6 (b)（可機械核對的條件附上輸出）；第 6 節 (B)（`video/README.md` 在 V2 範圍）；第 8 節 HG-1、HG-6（audit 之後的變更只限 records）。
- 判定理由：見第 3 節。這是 correction 直接造成的描述性數字過時，不是誠信宣稱，也不影響影片 ≥ 10 分鐘的事實；而且這個檔在 V2 的範圍內，HG-1 之前必有 audit。
- 建議：V2 的 checklist 為 `video/README.md` 第 13 行加一列，改為 `mvhd` 638.80 秒（10 分 39 秒）、約 102.6 MB（102,567,440 bytes）、字幕 180 行，並寫明建置紀錄的旁白合計（worklog 第 586 行為 638.2 秒）。若之後 MP4 再次重建，以最後一次的值為準。
- Disposition：owner 是 V2 的派工者與 Executor；V2 的 audit（R2）核對。若 V2 沒有發生，仍須在 HG-1 之前以契約內的修改改正，並經 audit 後再合併。

## 沒有核對的項目（NOT VERIFIED）

- MP4 的實際播放，包括新加兩句的語音是否自然、和畫面是否同步：我沒有播放 MP4。由 acceptor 審看。
- `git diff --name-only 7327fc8 7c68a57` 本身：沒有 shell，以 02、04 的對照與 09 的 hash 代替（第 2 節）。
- r2-pack MANIFEST 的 SHA-256：我無法自行計算。
- worklog 第 14.2 節引用的 `build/capture/feasible-validation.txt` 中規則 4 的理由文字：它在 `build/`，我沒有讀；改以程式（`fixtures.py`）與畫面核對。

## 結論

- R1 唯一需要追蹤的修正，F-1 與 F-2，都已真正解決：補上的限定語與簡報、`DESIGN.md`、程式、畫面一致。
- correction 只動了旁白並重建字幕與 MP4，沒有帶進新的 blocking 問題：範圍、用語規則、derivation 第 5 節、長度（638.80 秒 ≥ 600 秒）、字幕一致、隱私與憑證都成立。
- correction 讓 `video/README.md` 的長度、大小與字幕行數過時，記為 F-4（Low，non-blocking）。它必須在 V2 一併改正，並在 HG-1 之前由 V2 的 audit 核對。
- F-3 依計畫留給 V2。沒有未解的 blocking finding，也不需要其他 authority。

VERDICT: CLOSURE
