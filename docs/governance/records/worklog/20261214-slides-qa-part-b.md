# Worklog：W-SLIDES-QA Part B（期末簡報第 14–27 頁的問答準備）

| 欄位 | 內容 |
| --- | --- |
| Lane | Lightweight（acceptor 的直接指示即 Outcome Contract） |
| 分支 | `final-slides-fr4-wording`（投影片版本 `ad53336`） |
| 日期 | 2026-12-14 |
| 產出 | `docs/final/final-slides-qa-part-b.md` |

## 1. Contract reference

- 契約全文在 `docs/governance/records/worklog/20261214-slides-qa.md` 第 1 節（D-90）；本檔不重抄。acceptor 原文：「再來第二個，對於每個頁面會被問到的問題，每頁簡報列出5個問題 和回應。我們要確保報告的時候不會有人白目亂問。」（2026-12-14）
- 本 Executor 負責 Part B：第 14–27 頁，每頁 5 題，共 70 題。Part A（第 1–13 頁與通用應對原則）由另一位 Executor 平行撰寫，本 Executor 沒有讀或改 `final-slides-qa-part-a.md` 與 `20261214-slides-qa.md` 第 2 節之後的內容。
- 可修改的檔案：`docs/final/final-slides-qa-part-b.md`、本 worklog。

## 2. Binding

| 項目 | 內容 |
| --- | --- |
| 角色 | Executor（Lightweight），以 subagent 派工 |
| agentType | `gov-executor` |
| 觀測 | 本 agent 自身可見的 model 是 `claude-opus-5-5`（系統提示）；effort 與 agentId 本 agent 無法自行觀測，由派工者依 Bindings 第 3.6 節以 transcript 核對後補記 |
| Bounded assignments | 未使用（沒有派 `gov-investigator` 或 `gov-bounded-worker`） |

## 3. 做了什麼

1. **讀取**：`CLAUDE.md` 與 `gov-executor` 的角色定義（派工時已在 context）；`docs/governance/project-bindings.md` 只以搜尋讀了章節標題與第 2.6 節（Reserved boundaries），治理 package 本文與 Implementation Profile 沒有另外開檔，依派工內容與角色定義行事；契約 worklog 第 1 節；`docs/governance/records/worklog/20261214-closing-slide.md`、`20261214-system-flow.md`（格式參考）；決定紀錄的 D-86～D-90 列；`docs/final/build_final_slides.py` 第 12–27 頁的投影片文字與備忘稿（只讀）；`docs/final/live-demo-script.md`、`docs/final/video/README.md`、`docs/final/final-slides-script.md` 的章節標題；`DESIGN.md` §2.3、§2.4、§6.1～§6.3（部分）、§7、§9.5、§11、§12 與 Conclusion；`README.md` 第 1–135 行與「資料與隱私」「AI 使用」；`docs/requirement/announcement-20261205-final-submission.txt` 與 `requirements_proposal.txt`（搜尋）；`docs/governance/records/` 中「20 頁」「demo site」的搜尋結果。
2. **沒有做的動作**：沒有讀、列出或搜尋 `data/`；沒有執行 `experiments/`；沒有啟動 `app/`；沒有呼叫 API；沒有讀 `.env`；沒有開 PowerPoint；沒有 `cd`。搜尋都指定了明確的路徑（`DESIGN.md`、`README.md`、`docs/` 下的檔或資料夾）。Bash 工具在本環境無法執行（啟動設定過長），改用 PowerShell 與 Read／Grep 工具。
3. **撰寫** `docs/final/final-slides-qa-part-b.md`：
   - 檔首：用途、投影片版本（`ad53336`；第 27 頁是 D-89 的「結語」）、分工（Part A 的路徑）、契約、事實來源的版本；「讀法」一節列出格式與用語提醒。
   - 第 14–27 頁各 5 題，每題「問題／建議回答／依據」三行；題目包括刁難題（樣本太小、為什麼不用 Google Maps、LLM 會不會亂改數字、IoT 在哪、隱私、實驗不支持假設、為什麼不做多 Agent、測試數是不是灌水、示範是不是真的、demo site、影片與簡報不一致）。
   - 第 27 頁的題目含原本第 27 頁的內容：執行方式、demo site、影片、跨平台、repo 公開與隱私。
   - 現場示範（第 18 頁之後）的題目都寫明示範入口是合成資料與腳本化的 Planner、不呼叫模型，不是實際執行；真實的規劃紀錄指向第 23 頁的 W-LIVE-4。
   - 檔尾列出「待確認」的 5 題。
4. 撰寫中修正的事實（自己核對時發現）：
   - Q22-3 初稿把 A1 寫成「8 題可行題都給了計畫」，與主要結果表不符（A1 的 CONDITIONAL 8 是 13 題中的提出數，可行題 8 題中有 2 題過度拒答）；改成「13 題中提出 8 個計畫、8 個都違規；可行的 8 題沒有有效計畫，其中 2 題拒答」。
   - Q26-1 初稿寫「push 與合併只由負責人進行」；D-87 是 acceptor 指示後由主 session 代為 push 與合併，所以改成「push、開 PR、合併與付費動作都保留給負責人決定」（Bindings 第 2.6 節 RB-1、RB-4）。
   - Q21-2 初稿把「題目在規則定案之後才寫」套到全部題目；來源只對規則 3 的題目這樣寫，改為限定在規則 3 的題目。
   - Q23-1 初稿寫 W-LIVE-4「沒有假設」；W-LIVE-4 有事前推算（`derivation-w-live-4.md` 第 5.5 節，經 `DESIGN.md` §11 引用），改成「沒有事前寫定的研究假設」。

## 4. Self-verification

| 檢查 | 方法 | 結果 |
| --- | --- | --- |
| 題數與格式 | session scratchpad 的 `qa-b/check.py`：以 `**Q<頁>-<n>｜…**` 抓題目，檢查下一行以「- 建議回答：」、再下一行以「- 依據：」開頭且非空，並檢查每頁編號 1–5 | **70 題**；第 14–27 頁各 5 題；格式問題 0；每題都有建議回答與依據 |
| 回答長度 | 同一腳本，計建議回答的非空白字元（去掉反引號；英數字逐字計入） | 最短 72、最長 128、平均約 103；超過 120 的 6 題在 122–128 之間（多為英文詞，如 `checkout`、`independent audit`），沒有超過 130 的 |
| 用語掃描 | 同一腳本掃描全檔的 P90、百分位、警特報、Google Maps、已驗證、只留在、比任何導航、準確 | 見下表，命中全部是否定句或提問句；「已驗證」「比任何導航」「準確」0 命中 |
| 抽查 | 每頁至少 1 題，實驗頁（第 19–23 頁）每頁 2 題，回到依據核對數字與限定語 | 見下方「抽查」表，全部相符 |
| 待確認 | 腳本列出建議回答含「待確認」的題目 | Q15-1、Q16-4、Q17-1、Q24-5、Q27-2，與檔尾的清單一致 |
| 金鑰與本機路徑 | PowerShell `Select-String` 以派工列出的樣式（Anthropic 金鑰的前綴、D 槽的絕對路徑、C 槽使用者目錄的反斜線與斜線兩種寫法）掃描兩個產出檔；本列不寫出樣式本身，以免自我命中 | 0 命中（見第 6 節的執行紀錄） |
| pytest | — | NOT RUN：本 work item 沒有改 `src/`、`app/`、`tests/` |

**用語掃描的命中**（行號是 `final-slides-qa-part-b.md` 的行號）：

| 詞 | 行 | 內容與判斷 |
| --- | --- | --- |
| P90、百分位、警特報、Google Maps | 16 | 「讀法」的用語提醒：「不稱 P90 或任何百分位數」「不是官方警特報」「不說個人配速比 Google Maps 準」，都是否定 |
| P90 | 20 | Q14-1 的提問「`ETA_safe` 就是 P90 吧？」，是評審的問法，不是本檔的宣稱 |
| P90、百分位 | 21 | Q14-1 的回答「不是 P90、不是任何百分位數」，否定 |
| Google Maps | 134、135 | Q19-2 的提問與回答：「Google Maps 作為依賴、以及『宣稱比 Google Maps 準』都列為 Won't」，否定 |
| Google Maps | 152、153 | Q20-1 的提問「所以個人配速比 Google Maps 準？」與回答「不能這樣說……不是 Google Maps 或任何導航服務」，否定 |
| 只留在 | 323 | Q27-5 的回答「我們不宣稱檔案只留在使用者的電腦上」，否定，與第 12 頁同句 |

其他用語：折返判斷的啟發式規則沒有出現；Scope Reduction 都寫成已接受的範圍縮減（Q24-2、Q25-1、Q25-3），沒有寫成不符合老師的架構；E1 Lite、E2、W-LIVE-4、技術檢查（C2、C3）與示範入口分開寫，W-LIVE-4 與 C3 都寫明不是實驗結果；API 支出三處（Q22-5、Q23-5、Q26-4）都寫「估計，不是帳單」，W-LIVE-4 的上界另寫明。

**抽查**（依據的行號是讀取時的 `DESIGN.md`、`README.md` 與 `docs/final/live-demo-script.md`）：

| 題號 | 核對的內容 | 來源 | 結果 |
| --- | --- | --- | --- |
| Q14-2 | 餘裕係數的規則；0.20、`loo_rule`；16 趟中 14 趟在內，來自建構方式 | `DESIGN.md` §6.1（第 774 行）、§11 AP-7（第 1676 行） | 相符 |
| Q15-1 | KB-v1 10 筆；G-1～G-3 的缺口；不寫成足夠；由負責人向老師確認 | `DESIGN.md` §7（第 1009、1019–1025 行） | 相符；確認結果在 repo 中找不到，標待確認 |
| Q16-3 | 最多 2 次、只調休息與加油、騎士指定的休息不得移除；G1 Grill 2026-11-14 | `DESIGN.md` §8（第 1052、1071 行）、§13（第 1979 行） | 相符 |
| Q17-2 | 17,538（本機 checkout，非全新）、17,382（B4 全新 checkout）、`src/` 相同、MVP+ 全新安裝 NOT RUN | `README.md` 第 48、51 行 | 相符 |
| Q18-2 | 走查約 0.4 秒；示範不呼叫 API | `live-demo-script.md` 檔首與第 7 節（第 124 行） | 相符 |
| Q19-2 | B0 是單一移動速度；Google Maps 為 Won't；路線引擎欄未比較（`landmarks: null`） | `DESIGN.md` §2.3（第 147 行）、§6.2（第 850 行）、§11（第 1702 行） | 相符 |
| Q19-4 | 4 趟保留行程在 M1 Spike 當過配速行程；可比較 3 趟、1 趟沒有衍生列 | `DESIGN.md` §6.2（第 865 行）、§11（第 1678 行） | 相符 |
| Q20-2 | C1 移動時間 M1 20.28%、B0 25.87%；M1 平均帶符號誤差 −16.02% | `DESIGN.md` §11（第 1610–1611 行） | 相符 |
| Q20-4、Q20-5 | 保留行程 M1 13.76%／B0 23.77%、騎乘 M1 24.43%、保守估計 1/3；MAE 6.20／12.63、4.28／8.23 分鐘 | `DESIGN.md` §11（第 1608–1613、1676、1682–1683、1690 行） | 相符 |
| Q21-3 | Oracle 獨立的只有程式碼；共用路線目錄、Profile、凍結資料與規則定義 | `DESIGN.md` §12 OR-9（第 1880 行） | 相符 |
| Q21-4 | D-6 不出真實行程題；模擬預報 2 題，依氣象署格式、不是氣象署預報、另成一表 | `DESIGN.md` §6.3（第 913 行）、§12（第 1879、1885 行） | 相符 |
| Q22-3 | A1：CONDITIONAL 8、拒答 5；有效 0/8；違規 8/8；過度拒答 2/8；正確拒答 3/5 | `DESIGN.md` §11 主要結果表（第 1712–1716 行） | 初稿不符，已修正（第 3 節第 4 項），修正後相符 |
| Q22-5 | US$2.112178、88 次呼叫、估計不是帳單、子額度 US$15.00 | `DESIGN.md` §11（第 1706 行） | 相符 |
| Q23-3 | 日期刻意選在涵蓋之外、不代表一般行程 | `DESIGN.md` §11（第 1807 行）、§12（第 1925 行） | 相符 |
| Q23-5 | 0.849108＝估計 0.049108＋正式入口兩次以上限 0.80 全額計入；實際 NOT VERIFIED | `DESIGN.md` §11（第 1816 行） | 相符 |
| Q24-2 | 279 趟全量為 Won't；清單 21 趟（16／4／1） | `DESIGN.md` §2.3（第 138 行）、§6.2（第 861 行） | 相符 |
| Q25-5 | IoT 列：L3 的 MQTT、即時定位、語音提醒為 Won't | `DESIGN.md` §2.3（第 148 行）、§2.4（第 160 行） | 相符 |
| Q26-4 | 整體累計 US$6.629282、額度 US$30、不是帳單 | `DESIGN.md` §11（第 1816 行）；第 26 頁 | 相符 |
| Q27-3 | 影片 12/13 在 MVP+ 重拍；12/14 改了第 6、10、27 頁，影片不重製 | `docs/final/video/README.md`；兩份 worklog 第 5 節；D-88 第 (4) 點 | 相符 |
| Q27-4 | 只在 Windows、Git Bash、Python 3.11.2 執行過；macOS／Linux NOT VERIFIED | `README.md` 第 44、106 行 | 相符 |

**「待確認」的題目**：

| 題號 | 內容 | 為什麼是待確認 |
| --- | --- | --- |
| Q15-1 | 知識庫深度是否符合課程要求 | `DESIGN.md` §7、§12 只寫「由專題負責人向老師確認」，repo 中沒有確認的結果 |
| Q16-4 | 正式入口實際規劃一次所需的時間 | 現有紀錄只有示範入口的走查時間（合成資料、腳本化的 Planner） |
| Q17-1 | 17,538 個測試的組成 | 沒有文件統計測試的組成或參數化的比例 |
| Q24-5 | 報告前 AC-9 的投影確認結果 | 文件的紀錄是尚未確認；確認會在報告前進行 |
| Q27-2 | 本機示範是否符合公告的「demo site」 | 公告只寫「github with demo site」；repo 記錄的是「公開的 demo site 沒有架設」，是否符合由老師認定 |

## 5. 沒做的

- 回答沒有實際念讀計時（NOT RUN）；30 秒是以字數估計。
- 沒有與 Part A 對照跨頁重複的題目：Part A 由另一位 Executor 平行撰寫，本 Executor 沒有讀它。第 14–27 頁之內，相近的題目已改成與各頁內容相關的問法（例如「示範是不是真的」在第 18 頁問結果的真假，第 27 頁問怎麼自己執行；「Google Maps」在第 19 頁問 baseline 的選擇，第 20 頁問結果的解讀）。是否與 Part A 重複，由派工者整合時確認。
- 投影片、講稿、`DESIGN.md`、`README.md`、`app/`、`src/`、`tests/` 都沒有改（契約第 8 點）。
- Independent audit：完成且依 policy 未要求 independent audit（Lightweight；是否另派 audit 由派工者依 Bindings 決定）。

## 6. Commit

- 本機 commit（分支 `final-slides-fr4-wording`），只暫存 `docs/final/final-slides-qa-part-b.md` 與本 worklog；SHA 見回報與 `git log`。未 push。
- 金鑰與本機路徑的掃描在 commit 前對兩個檔執行，結果 0 命中。
