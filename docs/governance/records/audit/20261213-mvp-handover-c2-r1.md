# Audit record：W-MVP-HANDOVER，cycle 2，R1（第二輪 V1：期末影片重拍）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | Lightweight：acceptor 的直接指示 D-76（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 195 行）＋ D-78（第 197 行，acceptor 親自回答「重拍影片」，推翻第 196 行的 D-77，Q-1 改採 (B)；分 V1／V2 兩段）＋ DA derivation `docs/governance/records/decisions/derivation-mvp-handover.md`（v1）第 2.1、4、5、6 (B)、7、9 節。高風險類別：`decision-20261117-high-risk-categories.md`（derivation 第 7.1 節判定 H-3 涉及） |
| 受審 subject | branch `video-reshoot`（本機，未 push），commit S＝`9a23a38df8677874f1f6e7a99529b4713c5656ac`。比較基準是 PR #103 的 merge commit `2620bedb6afa301379f93f02527c20a9f49afa3f`（程式與 `85a5c5a0ccb115ae8e11b3c641aa7b635250c29d` 相同）。`2620bed..S` 有 4 個 commit：`00dc8cd`（PR #103 合併紀錄，records＋handoff）、`693e5e5`（D-78，records）、`ec0da7c`（影片來源）、`9a23a38`（worklog 第 12 節）。來源是審查包 01 的 `git log`。派工時主 checkout 的 HEAD＝S，工作樹只有三個不相關的未追蹤檔（01 的 `git status --short`），所以我用 Read 讀到的追蹤中檔案就是 S 的內容 |
| Audit 種類 | R1（Lightweight independent audit；觸發：acceptor 要求（D-76、D-78「V1 重拍並經 R1」）＋H-3）。Lightweight 沒有 Spec，**不是** Spec Integration Audit |
| Round／cycle | R1／cycle 2（cycle 1 的 R1 是 `20261213-mvp-handover-c1-r1.md`，審查 `318fb4f`；本 cycle 的起點是 acceptor 的 D-78 使 Q-1 的契約改變，受審 subject 也改變） |
| 角色 | `primary_reviewer`（Claude path，`gov-primary-reviewer`）。為何不是 agy（O-7）由派工者依 Bindings §3.3 判定並記錄，本 record 不判斷 |
| 日期 | 2026-12-13 |

## Assurance

**(a) Context independence（治理 §2.3 四項 properties）**

1. **Independent context**：以 `gov-primary-reviewer` subagent、fresh context 派工。派工內容是契約與證據的路徑、subject 識別，以及派工者準備的原始輸出位置。派工內容另外附了派工者自己的兩個看法（`win-user-path` 命中是佔位字串；`live-demo-script.md` 應在 V2 處理）；派工者是無角色主 session，不是 Executor，但我仍把兩者都當作待驗證主張，並自行核對（見第 7、8 項）。worklog 第 12 節是 Executor 的敘述，我只當作待驗證的主張。
2. **Verifiable binding**：由派工者依 Bindings §3.6 核對本次 assignment 的 transcript，記在 worklog。本 record 不自述 binding。
3. **Autonomous access**：**部分成立，已揭露。**
   - 可以自行做的：用 Read、Grep、Glob 讀契約、`docs/final/video/` 的追蹤檔、`DESIGN.md`、`README.md`、`docs/final/` 的其他交付物、`app/` 原始碼，並目視 PNG。
   - 不能自行做的：Bash 被 harness 拒絕。我試了兩次（第二次是 `echo hi`），原文都是「the set-up that it runs before each command takes up nearly all that the shell on Windows accepts」。所以 git、pytest 與任何程式都沒有由我執行。
   - 替代方式：git 的原始輸出由派工者在主 checkout 原樣執行，放在 repo 外的 `handover/v1-pack/`（`MANIFEST.txt` 列 12 個文字檔；另有 `render/` 的 8 張 PNG）。我讀了產生它們的腳本 `handover/video_pack.py`：它只執行 `git rev-parse`、`git status --short`、`git log`、`git diff`（`--name-status`、`--quiet`、`-U3`、`-U0`）、`git ls-files`、`git ls-tree`、`git show <rev>:<path>`，加上讀 untracked 的 MP4 位元組；掃描只輸出命中數與行號，不輸出命中值；不碰 `data/` 或 `.env`（`git ls-files -- data/*` 只列追蹤中的檔，結果為空）。
   - 沒有驗證的：MANIFEST 的 SHA-256 我無法自行計算；`render/` 的 PNG 是派工者由 PowerPoint 從不進 git 的 `build/final-video.pptx` 匯出，來源我無法自行重現。
4. **Self-written record**：本檔由我用 Write 工具寫成。

**(b) Model diversity**：Executor 是 `claude-opus-5-5`（worklog 第 12.1 節自述；effort 與 agentId 在該 context 記為 NOT VERIFIED，由派工者依 transcript 記錄）。本 review 是 `claude-opus-5-5`（Claude path）。**無 model diversity。** 實際 binding 以派工者在 worklog 的核對紀錄為準。

**存取的揭露**

- 沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`。沒有執行 `experiments/` 的腳本、任何程式或伺服器。沒有開啟或擷取 `app/main.py`。
- 每次搜尋都指定了明確的檔案或資料夾：`DESIGN.md`、`README.md`、`app/`、`app/mtc_demo/cases.py`、`docs/final`（排除 `**/build/**`）、`docs/final/live-demo-script.md`、`docs/final/dic3/project-analysis.md`、`docs/final/final-slides-script.md`、`docs/final/handover-evidence/slides-text-after.txt`、`docs/requirement`（`*.txt`）、治理本文與 Implementation Profile、審查包內的檔案。
- 沒有讀 `docs/final/video/build/` 中的任何檔（擷取紀錄、文字 dump、MP4 都沒有開啟；MP4 的長度與掃描只採用審查包 10）。
- 沒有修改任何追蹤中的檔案；沒有 git 寫入；沒有派工 subagent；沒有使用網路、API，也沒有支出。

**實際讀過的檔案與原始輸出**

- 契約與規則：Bindings 第 1～3.7、4、5、6、7 節（第 268～347 行起）；`gov-primary-reviewer` definition；治理本文 §2.3、§4.1～§4.7；Implementation Profile §6、§7；derivation-mvp-handover 全文；授權紀錄 D-76、D-77、D-78 三列；root `CLAUDE.md` 的用語與私有資料規則；`announcement-20261205-final-submission.txt` 第 23 行與 `requirements_proposal.txt` 第 181 行（Grep）。
- Worklog：`20261213-mvp-handover.md` 第 361～528 行（第 11、12 節）。
- 審查包：`video_pack.py` 全文；01、02、03、04（全文）、05（hunk 標頭與刪除行）、06、07（27 頁全文）、07b、08、09、10、11（全文）、MANIFEST。
- Repo 檔案（S）：`docs/final/video/narration.md`、`build_video.py` 全文；`video/README.md`、`capture/` 三個檔（以 04 的 diff 讀全部修改）；`DESIGN.md` 第 1～20、1600～1619 行與 Grep（8.31、17.75、9.97、14.56、E2 各比例、6.629282、影片列）；`README.md`、DIC3 `project-analysis.md`、`live-demo-script.md` 的影片相關行（Grep）；`final-slides-script.md` 第 51 行（Grep）；`handover-evidence/slides-text-after.txt`（Grep）；`app/mtc_app/texts.py`（Grep：示範橫幅、`模擬` 標籤、替代方案註記）；`app/mtc_demo/cases.py` 第 115～164 行。
- PNG（目視）：`docs/final/video/demo-frames/` 的 6 張；審查包 `render/video-slide-18.png`～`video-slide-25.png` 共 8 張。
- 參考：`20261213-mvp-handover-c1-r1.md` 第 1～60 行（格式）。

## 範圍逐項結論（派工的 R1 最低範圍第 1～8 項）

### 1. 範圍：成立

- `git diff --name-status 2620bed S`（02）共 21 個路徑：`docs/final/video/` 的 18 個（`README.md`、`build_video.py`、`capture/capture_demo.py`、`capture/feasible.json`、`capture/infeasible.json`、刪除 `capture/feasible-validation.json`、`demo-frames/` 新增 5／修改 1／刪除 4、`final-video.srt`、`narration.md`），以及 records 的 2 個（授權紀錄、worklog）與 `docs/handoff/HANDOFF-2026-12-06.md`。
  - 影片的 18 個都在 D-78 列出的範圍（`narration.md`、`final-video.srt`、`demo-frames/`、`capture/`、`build_video.py`、`README.md`）。derivation 第 6 節 (B) 寫的是 `capture/capture_demo.py`，第 2.1 節影片列寫的是 `capture/`；兩個步驟檔是 `capture_demo.py` 的輸入，D-78（acceptor）明列 `capture/`，所以在範圍內。
  - Records 與 handoff 在第 2.1 節的 `docs/governance/records/` 列與 `docs/handoff/` 列。05 顯示 records 只有新增（D-78 一列、worklog 第 11～12 節），handoff 只改了一列分支說明。
- 03：對 `2620bed` 的 `git diff --quiet` 在 `src`、`app`、`tests`、`pyproject.toml`、`.streamlit`、`experiments`、`docs/ui`、`docs/spec`、`docs/cr`、`docs/requirement`、`prototype`、`docs/proposal`、`docs/grill`、`docs/ticket`、`docs/review`、`docs/agents`、`docs/conventions`、Bindings、`.claude`、`CLAUDE.md`、`AGENTS.md`、`DESIGN.md`、`README.md`、`final-slides.pptx`、`build_final_slides.py`、`final-slides-script.md`、`live-demo-script.md`、`docs/final/dic3`、`ui-guide`、`paper`、`devlog`、`handover-evidence` 全部 exit 0。對 `85a5c5a` 的程式路徑也是 exit 0。
- 所以 V1 沒有改 README、`DESIGN.md`、DIC3、資訊圖表、簡報或示範稿，符合 D-78 的 V1／V2 分段。

### 2. 旁白對簡報：成立（三項 Low，F-1、F-2，及第 3 項的 F-3）

**頁序**：07b 的簡報順序就是 `slide1.xml`～`slide27.xml`，所以 07 的檔案順序等於播放順序。08 的旁白段落順序是 S1～S18、D1～D6、S19～S27，共 33 段。

**逐頁對照**（07 的頁面文字 ↔ `narration.md`）：

| 頁 | 簡報內容（07） | 旁白 | 判定 |
| --- | --- | --- | --- |
| 1 | 第 12 組、Moto Touring Copilot、GPX 配速／天氣日照／加油路況／獨立驗證 | S1 同 | 相符 |
| 2 | 六部分大綱；第 5 部分含「介面與示範」 | S2 同，並說實作中有示範畫面 | 相符 |
| 3 | 騎士的問題、群體平均、資料分散、不做事故預測 | S3 同 | 相符 |
| 4 | TravelPlanner 0.6%；LLM 理解與說明、數字由工具計算、獨立驗證 | S4 同 | 相符 |
| 5 | RQ1→E1 Lite、RQ2→E2；不宣稱比 Google Maps 準 | S5 同 | 相符 |
| 6 | FR1～FR7 Must、FR8 Won't | S6 同 | 相符 |
| 7 | 範圍縮減表；保留規劃與驗證分離、獨立 Oracle | S7 同（「分位數模型改成配速表加安全餘裕」是 Proposal→MVP 的敘述，不是把 ETA_safe 稱為分位數） | 相符 |
| 8 | ①～⑧；⑧ 是 Trip Result 區兩分頁、Presentation Module 只呈現；PLANNER_ACQUIRE 放掉（D-61） | S8 同 | 相符 |
| 9 | 唯一 LLM Planner、七個工具、不含 LLM 的 Validator | S9 同 | 相符 |
| 10 | 追問、無 LLM 路線解析、每 15 分鐘候選、REPLAN 最多 2 次只調休息與加油、不可行報告 | S10 同 | 相符 |
| 11 | 規則 1～5；≥70% 自訂、未驗證、不是警特報；規則 4 UNKNOWN→最多 CONDITIONAL | S11 同 | 相符 |
| 12 | 八類資料；GPX 不進版控；送 LLM 不含座標；live 路線請求離開電腦 | S12 同（「每一筆都標示真實或模擬」：講稿第 51 行指路況情境檔每筆標示，產品的來源證據逐筆標「來源類型」，舊旁白也是同一句；不構成新宣稱） | 相符 |
| 13 | GPX 六步；以合成 GPX 測試、真實 GPX 經介面上傳 NOT RUN | S13「只以合成的 GPX 驗收」 | 相符 |
| 14 | 配速表兩個數字；ETA_safe 不是 P90、不是任何百分位數 | S14 同 | 相符 |
| 15 | KB-v1 10 筆、8＋11；fail closed；不寫成知識庫已足夠 | S15 同 | 相符 |
| 16 | Algorithm 1：LLM 在 01、08、18、23 行；03–04、09–15 無 LLM | S16 同 | 相符 |
| 17 | 17,538 passed（MVP+，不是全新 checkout）；B4 全新 checkout 17,382 passed；合成資料 | S17 同；與 `DESIGN.md` 第 6～7 行一致 | 相符 |
| 18 | 寬版兩區：左 Mission Input、右 Trip Result 兩分頁；Presentation Module 只呈現 | S18 同，並引入示範 | 相符 |
| 19 | E1 Lite 設計：16 趟留一趟、M1 vs B0、H1 事前寫定 | S19 同 | 相符 |
| 20 | H1 supported、C2＋C3 9.97% vs 14.56%；開發數字、B0 不是 Google Maps | S20 加上整體 8.31%／17.75% 與 C1 >20%（`DESIGN.md` 第 1608～1613 行：M1 8.31、B0 17.75、C1 M1 20.28／B0 25.87、C2+C3 9.97／14.56） | 相符 |
| 21 | A1／A2／A3、獨立 Oracle、H2 事前寫定 | S21 同 | 相符 |
| 22 | 正確拒答 3/5、5/5、5/5；不支持 H2；A1、A2 時間由 LLM 寫出、有效計畫不表示實際可行；不作顯著性宣稱 | S22：8 題可行、A1 0/8、A2／A3 8/8、拒答 3／5／5、不支持 H2、不作顯著性宣稱（`DESIGN.md` 第 1712～1715 行）。限定語「A1、A2 的時間由 LLM 寫出」沒有唸出（F-1） | 相符（F-1） |
| 23 | W-LIVE-4：B4 上五次、5/5 CONDITIONAL、不是 E1 Lite 或 E2 | S23 同，明寫「前一個基線 B4」 | 相符 |
| 24 | 限制 1～9；介面（MVP+）投影可讀性尚未確認（AC-9）、375 px 只做 smoke test | S24 同 | 相符 |
| 25 | 五項貢獻與 Future Work | S25 同 | 相符 |
| 26 | 治理流程、凍結、US$6.629282 估計不是帳單 | S26「約 6.63 美元，估計不是帳單」；`DESIGN.md` 第 1816 行 | 相符 |
| 27 | How to Run；示範入口不需要金鑰 | S27 同 | 相符 |

**示範段 D1～D6 對畫面**（目視 `demo-frames/` 與 `render/`）：

| 段 | 畫面（PNG） | 旁白 | 判定 |
| --- | --- | --- | --- |
| D1 | `d1-mission-input.png`：頁首有「資料快照」「模擬」標籤、示範模式橫幅、情境「示範：可行的計畫（附上 Planner 的補充說明）」、行程描述「從示範出發點出發，經示範山莊到示範山頂來回」、右側「尚未規劃」 | 頁首標「模擬」、資料合成、腳本化 Planner、不呼叫 API、不是實際執行也不是實驗結果；「最晚五點」與 `cases.py` 第 117 行 `latest_arrival=time(17, 0)` 一致 | 相符 |
| D2 | `d2-feasible-result.png`：FEASIBLE、Departure Clock「候選 06:00–16:45・每 15 分鐘・共 44 個（可行 44 個）」、最晚 16:45、典型 16:51、保守 16:51、餘裕 8 分 | 同 | 相符 |
| D3 | `d3-validation.png`：Mission Validation 規則 1～5 PASS（16:45）、Validation Matrix 規則 1～4 FAIL 0（共 44 個候選） | 同 | 相符（F-2） |
| D4 | `d4-infeasible-matrix.png`：情境「示範：重新規劃兩次之後仍然不可行」、原因摘要「44 個出發時間都不可行；規則 1 不通過 1 個；規則 2 不通過 44 個」、矩陣規則 2 FAIL 44 | 「出發油量只有 21%」與 `cases.py` 第 157～158 行（`replan-infeasible`、`fuel=21.0`，第 43 行 `start_fuel_pct`）一致；規則 2 整排 FAIL 相符 | 相符 |
| D5 | `d5-failed-candidate.png`：代表性失敗候選 16:30、INFEASIBLE、「這不是有效的建議」、替代方案與「替代方案未經驗證，不會自動執行。」、Mission Validation 規則 2 FAIL、規則 4 UNKNOWN | 同。旁白的 2.3／2.4 公升在這張畫面的可見範圍之外（在下方的逐條規則中）；數值與 C1 已審的 UI Guide V-10 圖說（`ui-guide/index.html` 第 238 行）及示範稿第 141 行一致 | 相符 |
| D6 | `d6-replanning-log.png`：重新規劃紀錄 0／1／2 輪都是 44 個候選、INFEASIBLE；第 1 輪「在示範山莊休息 5 分鐘」、第 2 輪改 10 分鐘；「已重新規劃 2 次，不再重新規劃」 | 「只調整休息，兩次之後仍然不可行，就停止並輸出不可行報告」；與 `cases.py` 第 160～161 行的兩個 replan 一致 | 相符 |

**插入位置**：示範插在第 18 頁「介面：寬版的兩區版面」之後、第 19 頁 E1 Lite 之前。`render/video-slide-18.png` 是簡報第 18 頁，`video-slide-19.png`～`24.png` 是 D1～D6，`video-slide-25.png` 回到簡報第 19 頁（頁碼 19）。位置合理：介面頁說明版面 → 示範 → 實驗。

**N-1～N-6**（以實際旁白判斷）：

| ID | 旁白段落 | 判定 |
| --- | --- | --- |
| N-1 研究動機 | S3（問題）、S4（公開證據 TravelPlanner 0.6%）、S5（RQ1、RQ2） | 成立 |
| N-2 系統架構 | S8（①～⑧，⑧ 為兩分頁、Presentation Module 只呈現）、S9、S18（兩區版面，圖只呈現 Validator 結果） | 成立 |
| N-3 AIoT 技術 | S12（騎士 GPX、Valhalla、氣象署預報與日出日沒、加油站、路況情境）、S9（LLM Planner、七個工具、不含 LLM 的 Validator）、S13～S14（配速分析）、S6（FR8 騎乘中提醒不做）。沒有暗示即時感測或騎乘中定位。騎乘記錄裝置的名稱（BMW Motorrad Connected）只在第 12 頁畫面上，旁白沒有唸出，不影響判定 | 成立 |
| N-4 Agent 決策流程 | S10（追問→路線解析→候選評估→Validator→重新規劃→不可行報告）、S16（Algorithm 1）、D1～D6（規劃、Validation、不可行、重新規劃） | 成立 |
| N-5 實驗結果 | S19～S22（E1 Lite、E2 的數字與主要限定語）、S23（W-LIVE-4 標明不是 E1／E2） | 成立（F-1） |
| N-6 研究限制 | S24（含 AC-9 投影尚未確認、375 px smoke test）、S25（Future Work） | 成立 |

### 3. H-3 與 derivation 第 5 節：成立（F-1、F-2 為 Low）

**「已執行」「通過」的陳述與證據**：

| 陳述（位置） | 證據 | 判定 |
| --- | --- | --- |
| MVP+ 17538 passed，不是全新環境（S17、字幕第 359 行） | `DESIGN.md` 第 6 行 | 成立 |
| B4 全新環境 17382 passed（S17、字幕第 367～371 行） | `DESIGN.md` 第 7、15 行 | 成立 |
| E1 Lite 8.31／17.75、9.97／14.56、H1 supported、C1 >20%（S20） | `DESIGN.md` 第 1608～1613、1674 行 | 成立 |
| E2 8 題可行、A1 0/8、A2／A3 8/8、拒答 3/5、5/5、5/5、不支持 H2（S22） | `DESIGN.md` 第 1712～1715、1723～1725 行 | 成立 |
| B4 上以產品實際規劃五次、都是 CONDITIONAL（S23） | 簡報第 23 頁（03：簡報對 `2620bed` 無變動，C1 已審）；`DESIGN.md` 第 15 行 | 成立 |
| 支出約 6.63 美元、估計不是帳單（S26） | `DESIGN.md` 第 1816 行 US$6.629282 | 成立 |
| 影片 10 分 22 秒、`mvhd` 621.92 秒、1080p、30 fps、99,362,959 bytes、字幕 175 行（`video/README.md` 第 20 行） | 10（621.92 s、99362959 bytes）；08（175 行）；`build_video.py` 第 177 行 `CreateVideo(MP4, True, 5, 1080, 30, 90)` | 成立 |
| 27 頁＋6 張＝33 段（`video/README.md` 第 19 行） | 07b（27 頁）、08（33 段） | 成立 |
| 程式基線 `85a5c5a`，`src/`、`app/`、`tests/` 等相同（`video/README.md` 第 17 行） | 03（對 `85a5c5a` 的程式路徑 exit 0） | 成立 |
| 示範畫面在等於 `85a5c5a` 的程式上擷取（`video/README.md` 第 17 行） | 擷取紀錄在 `build/`，我沒有讀，**NOT VERIFIED**（直接證據）。間接：`2620bed` 與 S 的程式都等於 `85a5c5a`（03），擷取時的 HEAD `693e5e5` 在兩者之間；畫面是 MVP+ 的 Wide 版面（第 4 項） | 間接成立 |
| 新網址待上傳（`video/README.md` 第 21 行） | 照實寫出，沒有宣稱已上傳 | 成立 |

**用語規則**（11 的掃描加上我逐段閱讀 `narration.md`、`video/README.md`、`build_video.py` 標籤；字幕與旁白文字相同，見第 5 項）：

| 規則 | 結果 | 判定 |
| --- | --- | --- |
| `ETA_safe` 不稱 P90 或百分位數 | 只有 S14「不是 P90，也不是任何百分位數」 | 成立 |
| ≥70% 不稱官方警特報 | 只有 S11「不是氣象署的警特報」，並寫「沒有驗證過」 | 成立 |
| 不宣稱比 Google Maps 準 | 只有 S5「不宣稱」、S20「B0 也不是 Google Maps」 | 成立 |
| 折返啟發式不寫成已驗證 | 「折返」0 筆；「已驗證」0 筆 | 成立 |
| 隱私不宣稱檔案只留在使用者電腦 | 「只留在」0 筆；S12 寫 live 路線請求會離開電腦 | 成立 |
| 示範畫面標模擬、合成，不寫成實際執行或實驗結果 | D1 明寫；6 個畫面標籤都含「（模擬，合成資料）」（`build_video.py` 第 41～46 行；`render/` 第 19～24 張目視）；畫面上另有示範模式橫幅（D1～D4）與 D5 的「示範模式的 Planner 依情境的腳本回覆」 | 成立（F-2） |
| AC-9 投影不宣稱已完成 | 只有 S24「可讀性尚未確認」 | 成立 |
| 技術檢查、W-LIVE-4 不寫成 E1／E2 | S23 明寫「不是 E1 Lite 或 E2 的結果」 | 成立 |

### 4. 畫面：成立

- **只有示範入口**：6 張都看得到示範入口的特徵：D1 頁首的「模擬」標籤（`texts.py` 第 84 行 `LABEL_SIMULATED`）與示範模式橫幅（`texts.py` 第 169 行 `TX_APP_DEMO_BANNER`，D1～D4 可見）；情境選單「示範情境（模擬）」；D5 有示範模式的腳本說明；D6 的路名是「示範公路一號」等合成名稱。沒有正式入口的畫面。`capture_demo.py` 的說明寫「The formal entry `app/main.py` is never opened」，程式中只有 `DEMO_URL`（預設 `localhost:8501`），沒有啟動 `app/main.py` 的程式碼。
- **MVP+ Wide 兩區版面**：左側 Mission Input（示範情境、Profile、Trip Planner），右側 Trip Result 區的 Trip Result、Validation & Replanning 兩分頁；Departure Clock、Daylight Window、Mission Validation、Validation Matrix 都出現。與簡報第 18 頁（C1 已審）的截圖是同一版面。
- **標籤沒有遮住關鍵內容**：`render/` 第 19～24 張的藍色標籤在左上（`build_video.py` 第 143 行：位置 (18, 12)、寬為頁寬的 62%、高 34 pt）。D1～D4 標籤下方是空白頂部；D5、D6 只蓋住已被捲出畫面一半的列（「騎士 Profile 與歷史 GPX」列、圖例列、「全部候選」列），不是旁白提到的內容。
- **PNG chunk**：09，6 張都是 1920×1080，chunk 只有 `IHDR`、`IDAT`、`IEND`，沒有 `tEXt`、`iTXt`、`zTXt`、`eXIf`。`capture_demo.py` 的 `strip_png` 以 Pillow 只寫像素。

### 5. A-6 (b)：成立

- 影片長度：10 的 `mvhd` 621.92 秒＝10 分 21.9 秒，≥ 600 秒；課程規範是「超過 10 分鐘」（`requirements_proposal.txt` 第 181 行）、公告「video 10 min」（第 23 行）。餘裕約 22 秒（見 F-1、F-2 的建議：若重新錄製，不要把長度刪到 10 分鐘以下）。
- 段數：33 段＝27 頁＋6 張示範（08、07b）。
- 字幕與旁白：08 去掉空白與標點後兩者完全相同（各 2663 字），最後一句結束於 00:10:20,460，在 MP4 長度之內。核對方法見 `video_pack.py` 第 88～103 行。

### 6. 重現性：成立

- `build_video.py`：
  - `DEMO_AFTER = 18` 與 `range(1, 28)` 已移除。`deck_plan()` 以 python-pptx 讀 `final-slides.pptx` 的頁數，並找出唯一含 `DEMO_ANCHOR`（「介面：寬版的兩區版面」）的頁，不是唯一時 assert 失敗。
  - `order()` 以實際頁數組出段落，並 assert 與 `narration.md` 的段落集合完全相同。
  - `do_deck()` 再以 COM 核對頁數與 python-pptx 相同，插入後也核對頁數等於段落數。
  - 這些修改合理，可以防止簡報與旁白錯配（TI-HO-2 的問題）。
- `video/README.md` 第 37 行寫明「重建影片要用與 `final-slides.pptx` 相同的 commit」（TI-HO-2）；第 21 行寫「新的網址待 acceptor 上傳後更新（V2）」，舊網址標為 B4 版本。
- 同一行「2026-12-06 的 B4 版本要用 `85a5c5a`（或更早的 `a433e78`）的 checkout 重建」：02 的 `85a5c5a..S` 顯示簡報與影片來源在 `85a5c5a` 之後才修改，所以 `85a5c5a` 上是舊版。`a433e78..85a5c5a` 之間這些檔沒有變動一事，我沒有 shell，**NOT VERIFIED**；這只影響舊影片的重建說明，不影響新影片。
- 擷取步驟寫在 `video/README.md` 第 39～47 行，只啟動 `app/demo.py`。

### 7. 隱私與憑證：成立

- 10：`2620bed..S` 新增的文字行中，`anthropic-key`、`generic-key-assign`、`cwa-key`、`repo-abs-path`、`username`、`latlon-pair` 都是 0；`win-user-path` 1 筆。
  - 我自行核對這 1 筆：worklog 第 496 行（第 12.5 節 [5]，屬於新增行）有「`X:\Users\`」，它是掃描用的樣式描述，不是實際路徑。`video_pack.py` 第 120 行的樣式只會比對「磁碟代號＋`:\Users\`」，而 10 回報的總數是 1，所以命中就是這一處。其他新增行中沒有使用者名稱（`username` 0 筆）。
  - `capture_demo.py` 第 25 行的 Chrome 路徑是 `C:\Program Files\...`，不含使用者。擷取紀錄依 `capture_demo.py` 第 152～155 行只記 spec 的檔名、viewport、縮放、埠號、HEAD 與 diff 的 exit code，不記本機路徑。
- MP4 位元組：`win-user-path`、`repo-abs-path`、`username` 都是 0。
- 06：`git ls-files` 對 `.env`、`*.gpx`、`*.fit`、`data/*`、`docs/final/devlog/sessions/*`、`docs/final/video/build/*`、`*.zip`、`.claude/launch.json` 都沒有結果。
- 私有座標：示範資料是合成的（`app/mtc_demo/cases.py`）；`latlon-pair` 0 筆；畫面上只有示範地名。旁白送 Microsoft 線上朗讀服務（D-78 允許）；我逐段讀過旁白，沒有私有資料、座標或金鑰。

### 8. `live-demo-script.md` 的影片句：不是 V1 的 finding，是 V2 的追蹤事項（見 F-3）

- 現況（S）：示範稿第 18 行「影片（2026-12-06，B4）在同一個位置插入的是 B4 的介面畫面」、第 87 行「影片是 12/06 在 B4 上做的」、第 114 行「影片 https://youtu.be/kAsRXyvdqr4 的畫面是 B4 的介面」。
- 在 S 上它們仍然正確：已發布的影片就是那個網址的 B4 版本，新影片還沒有上傳（RB-2）。新網址上傳之後，第 87 行與第 114 行才會變得過時。
- 範圍：D-78 把 V1 限定在 `docs/final/video/`，V1 不改示範稿是正確的。derivation 第 2.1 節把 `live-demo-script.md` 列為「全文可改」，HG-4 的允許清單也包含第 2.1 節，所以 V2 修改它不需要新的 DA boundary determination。但第 2.1 節要求「每一處修改都要對應 Handover Checklist 的一列」，所以 V2 要在 checklist 為它加一列。
- 同類情形：S 上的 `DESIGN.md` 第 1327 行（§9.5）仍寫「影片不重拍、不重新上傳（D-77）」；`README.md` 第 95 行與 DIC3 `project-analysis.md` 第 26 行寫 B4 影片與舊網址。D-78 已明定「D-77 為 (A) 加的註明在 V2 一併改寫」，所以這也不是 V1 的 finding。
- 我同意派工者的看法。

## Findings

| ID | Severity | Blocking | 摘要 |
| --- | --- | --- | --- |
| F-1 | Low | 否 | S22 沒有唸出 E2 的限定語「A1、A2 的時間由 LLM 寫出，有效計畫不表示實際可行」 |
| F-2 | Low | 否 | D2／D3 拿掉了舊旁白「規則 4 PASS 是因為示範的合成路況資料」的說明 |
| F-3 | Low | 否 | V2 的追蹤事項：S 上 `DESIGN.md` §9.5、README、DIC3、`live-demo-script.md` 的影片句沿用 D-77 或 B4 影片，要在 V2 一併改寫 |

**F-1（Low，non-blocking）**
- 證據：
  - `narration.md` 第 113～115 行（S22）。
  - 04 第 622～623 行：舊旁白有「A1、A2 的時間由模型自己宣告，這個偏差對它們有利」。
  - 07 第 511 行：簡報第 22 頁仍有「A1、A2 的時間由 LLM 寫出；Oracle 只檢查『自己宣告的時間』下是否滿足限制，有效計畫不表示實際可行」。
- 依據：derivation 第 4.2 節 N-5「E1 Lite、E2 的結果與限定語」；H-3（用語不超出證據）。
- 判定理由：
  - 數字與「不支持 H2」都正確。
  - 這個限定語在 S22 播放期間一直顯示在畫面上，旁白也沒有作出相反的宣稱，所以不構成超出證據的陳述。
  - 但旁白說「A2 與 A3 都是 8 題全部有效」時，觀眾只聽旁白可能把「有效」理解為實際可行。
- 建議（non-blocking）：若 acceptor 審看 MP4 後決定重新產生，可以在 S22 補回一句「A1、A2 的時間由模型自己寫出，有效計畫不表示實際可行」；補回後要確認長度仍 ≥ 10 分鐘。
- Disposition：記錄，不延長本 cycle。是否處理由 acceptor 在審看 MP4 時決定（owner：acceptor；實作由 Executor）。

**F-2（Low，non-blocking）**
- 證據：
  - 04 第 599 行：舊 D3 有「這是示範的合成資料，所以規則四顯示通過；真實日期沒有路況來源時，規則四會是 UNKNOWN」。
  - 新 D3（`narration.md` 第 87 行）只說五條規則都通過。
  - `app/mtc_demo/cases.py` 第 134 行：這個情境是 `DemoTools(road_source=True)`。
- 依據：derivation 第 5 節第 6 項；第 4.1 節 A-3 (c)（示範入口要標明模擬與合成資料）。
- 判定理由：
  - D1 已明說示範是合成資料、腳本化、不是實際執行也不是實驗結果；6 個畫面都有「（模擬，合成資料）」標籤。
  - S11 也說了沒有路況來源時規則 4 是 UNKNOWN、計畫最多 CONDITIONAL；D5 也示範了 UNKNOWN。
  - 所以沒有違反第 5 節，但 FEASIBLE 加規則 4 PASS 的畫面少了一句直接的提醒。
- 建議（non-blocking）：同 F-1，若重新產生，可在 D2 或 D3 補一句「示範情境有合成的路況資料，所以規則四通過；真實日期沒有路況來源時是 UNKNOWN」。
- Disposition：同 F-1。

**F-3（Low，non-blocking；V2 追蹤事項）**
- 證據：
  - `docs/final/live-demo-script.md` 第 18、87、114 行。
  - `DESIGN.md` 第 1327 行「影片不重拍、不重新上傳（D-77）」。
  - `README.md` 第 95 行；`docs/final/dic3/project-analysis.md` 第 26 行。
  - `docs/final/video/README.md` 第 23 行列的 V2 檔案沒有 `live-demo-script.md`。
- 依據：D-78（V2 更新網址並改寫 D-77 的註明，在 HG-1 之前納入 audit）；derivation 第 2.1 節（`live-demo-script.md` 全文可改；每處修改對應 checklist 一列）、第 6 節 (B)、第 8 節 HG-1、HG-4。
- 判定理由：
  - D-78 明定這些檔在 V2 修改，V1 不得改。
  - 在新影片上傳之前，示範稿、README、DIC3 指向的已發布影片確實是 B4 版本。
  - `DESIGN.md` §9.5 的「不重拍（D-77）」在決定上已被 D-78 推翻，但 acceptor 已把它排在 V2 改寫。
  - 所以這不是 V1 的缺陷。記為 finding 是為了讓 V2 的範圍與 R2 不漏掉 `live-demo-script.md`。
- 建議：V2 的 checklist 列入 `live-demo-script.md`（第 18、87、114 行），以及 `DESIGN.md` §9.5、README、DIC3、資訊圖表、`video/README.md` 的網址與 D-77 註明。
  - 若 acceptor 最後決定不上傳新影片，這些句子的處理方式會改變，屬 acceptor 的決定。
  - 修改示範稿在 derivation 第 2.1 節之內，不需要 DA 裁決。
- Disposition：owner 是 V2 的派工者與 Executor，在 HG-1 之前由 V2 的 audit（R2）核對。

## 沒有核對的項目（NOT VERIFIED）

- MP4 的實際播放：畫面、聲音、AI 語音的讀法、標籤在影片中是否看得清楚。我沒有播放 MP4，`render/` 是 `build/final-video.pptx` 的匯出圖，不是影片畫面。acceptor 審看 MP4 時確認（worklog 第 12.7 節）。
- 擷取紀錄 `build/capture/capture-*.json` 的內容（`code_equals_85a5c5a_exit`、HEAD、viewport）：它在 `build/`，派工內容沒有把它列為可讀，我沒有讀。間接證據見第 3 項。
- `a433e78..85a5c5a` 之間簡報與影片來源沒有變動（第 6 項）：需要 git，我沒有 shell。
- 審查包 MANIFEST 的 SHA-256，以及 `render/` 是否由 `build_video.py` 在 S 上產生：我無法自行計算或重現。
- pytest：程式路徑對 `85a5c5a` 無差異（03），本 R1 不要求；由 release gate（HG-2）執行。

## 結論

- V1 的修改都在 D-78 與 derivation 第 6 節 (B) 的範圍內，沒有改程式、簡報、README、`DESIGN.md` 或 DIC3。
- 旁白 S1～S27 逐頁對得上 S 上的 27 頁簡報；D1～D6 對得上 6 張 MVP+ Wide 示範畫面與標籤，插在第 18 頁之後；N-1～N-6 都成立。
- 數字與限定語和 `DESIGN.md` 一致，用語規則與第 5 節逐條成立。
- 影片 621.92 秒 ≥ 10 分鐘；33 段＝27＋6；字幕與旁白相同。
- `build_video.py` 從簡報推出頁數與示範位置，影片 README 寫明 TI-HO-2，也照實寫出新網址尚待上傳。
- 沒有金鑰、本機路徑、使用者名稱或私有座標。
- 三項 Low findings 都不 blocking：F-1、F-2 由 acceptor 審看 MP4 時決定是否處理；F-3 交 V2 追蹤。
- 不需要其他 authority：沒有契約語義不足或 boundary 疑義需要交 Design Authority。

VERDICT: CLOSURE
