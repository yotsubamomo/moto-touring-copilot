# Worklog — Issue #92（DOC-11）：`DESIGN.md` 的 SPEC-KB、SPEC-ING 內容、限制與 Conclusion（B3 之前）

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-11（GitHub Issue #92），SPEC-DOC v3 的 Ticket（`docs/governance/records/decisions/derivation-spec-doc-v3.md` §6.2，commit `03b40aa`），cycle 1 |
| Lane | Formal（OC-1 Run 7，run record 事件 411 派工） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**、**H-2**（Issue 的標示；第 0 節） |
| 狀態 | cycle 1：**DONE_WITH_CONCERNS**（第 10 節；都是記錄或交 DOC-13 的事項，沒有阻擋 DA 的問題） |
| 起點（BASE） | branch `oc1-run7-e2`，派工時 HEAD **`3ded784f4ca064483c2a9a08779e83c73873079d`**。`git status --short` 有另一位 Executor（CONF-7）未 commit 的修改：`src/moto_copilot/product/backend.py`、`resolver.py`、`tests/test_app_product_entry.py`、`test_product_backend.py`、`test_product_resolver.py`、`test_routing_transport.py`，未追蹤的 `tests/test_product_live_routing.py`，以及未追蹤的 `docs/review/ui-delta-review-20261120.zip`。本 Executor 沒有讀、沒有修改、沒有 stage 它們。`DESIGN.md` 在 BASE 與工作樹相同，SHA-256 `589e395d68918296f27171f14e3f7c35467d97271931e4d819bb4cdedb453714`（與 DOC-9 的受審 subject 相同），沒有 CR。工作期間 HEAD 前進到 `1047a5c`（派工者的 `fbb191e`、`1047a5c`，只改 `docs/governance/records/` 下的 audit、run record 與 `issue-91.md`）；`git diff --name-only 3ded784 1047a5c` 不含 `DESIGN.md`，所以本 Ticket 的 diff 以 `3ded784` 與 `1047a5c` 為基準都相同 |
| 受審 subject | 本 worklog 與 `DESIGN.md` 的同一個 commit（`git commit --only`，只含這兩個檔）。修改後的 `DESIGN.md` SHA-256 `7cc2f2c04b543783e5a4d84e0d47b343a8e2e8400d201358e66a1049b2d55634`（LF，沒有 CR）；commit hash 由派工者記入 run record |
| 日期 | 2026-12-04（本機時間 `+08:00`） |

## 0. 高風險類別（`decision-20261117-high-risk-categories.md` §4、§5；開始時依 Issue 的標示，結案前以最終 diff 重新判定）

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 沒有讀 `.env` 或憑證；除了 `gh issue view 92` 沒有任何網路請求；沒有 LLM 呼叫、沒有支出。新增的文字不含金鑰樣式（第 8.3 節） |
| H-2 私有騎乘資料與位置 | **涉及**（Issue 的標示） | §5 的保存區與隱私說明。只寫 SPEC-ING record 中的結構與規則；沒有座標、行程代號、真實檔名、私有路徑、騎乘日期時間、ETA、時刻、配速或涵蓋度的數字（第 8.3 節的 E-6 掃描）。保存區的位置只寫「呼叫者提供的資料夾」，不寫任何路徑 |
| H-3 實驗與宣稱的誠信 | **涉及**（Issue 的標示；本 Ticket 的重點） | Conclusion 的 Contributions、E1 Lite 與 E2 的判讀（照結果檔與報告的原句，第 7 節）、知識庫深度的揭露（G-1～G-4，D-53）、維基百科的出處（D-52）、腳本化證據不寫成語言模型的行為或 E2 的結果 |
| H-4 決策關卡的 fail-closed 語義 | **不涉及** | 沒有修改任何程式；文件只描述已接受的 fail-closed 規則 |

結案前以最終 diff（第 9.2 節：`DESIGN.md` 的 5 個純新增 hunk）重新判定：與開始時相同。

## 1. Contract reference

契約鏈：OC-1 → SPEC-DOC v3（`derivation-spec-doc-v3.md` 第 5～8 節，加上 v1 第 5 節與 v2 第 15.2 節中未被修改的部分）→ Issue #92。

| 層 | 檔案或位置 |
| --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` |
| Spec | `docs/governance/records/decisions/derivation-spec-doc-v3.md`：§1～§5（§5.1 DD-DOC3-1～4、§5.2 區段分配、§5.4 RS-DOC3-4、§5.5 CC-DOC3-1、CC-DOC3-2）、§6.0、§6.2、§8、§9。另讀 `derivation-spec-doc.md` §5 的 E-4 詞表與 §14 的 CL-DOC-2 |
| Ticket | GitHub Issue #92（以 `gh issue view 92` 讀取全文：§6.0 共通規則與 §6.2）。Issue 內文的 Spec 引用是 commit `03b40aa` |
| 內容的依據（§6.2） | SPEC-KB：`derivation-spec-kb.md`（§1～§18，CL-KB-1～9）、`decision-20261204-spec-kb-phase-acceptance.md`（commit `fc1edc8`；接受的 subject `8d7a150`）。SPEC-ING：`derivation-spec-ing.md`（§1～§19，CL-ING-1～11）、`decision-20261203-spec-ing-phase-acceptance.md`（commit `7270d48`；接受的 subject `ad8c104`）。另：`decision-20261127-acceptor-authorizations.md` 的 D-40、D-41、D-50～D-53；`decision-20261203-issue80-qda.md` 第 2～4 節（ING-2 的 C-1～C-3）；`decision-20261203-issue81-qda.md` 第 10 節（ING-3 的 C-7） |
| Conclusion 的依據 | `DESIGN.md` §13.1（第 1818 行在 BASE 的方向句）；`experiments/e1_lite/results/final/e1-results.md`（H1 一節）；`experiments/e2/results/report-E2FM-20261129-01.md`（主要結果表的 H2 判讀）；`decision-20261121-spec-pln-phase-acceptance.md`、`decision-20261121-spec-val-phase-acceptance.md`（第 6 節的 INV-T）、`decision-20261118-spec-b1-phase-acceptance.md`；worklog `20261128-e1-run.md`、`20261203-e2-run.md`；audit `20261128-e1-run-c1-r1.md`、`20261203-e2-run-c1-r1.md`；`decision-20261129-e2d4-qda.md` 第 3 節 |
| Bindings | m9（`docs/governance/project-bindings.md`）；Implementation Profile `impl-default` v2 |

**派工的追加限制**（事件 411 的派工內容）：只修改 §5.2 分配給 DOC-11 的位置；不寫現況陳述；可以修改的檔只有 `DESIGN.md` 與本 worklog；不碰 CONF-7 的檔；Grep／Glob 的路徑不得是 repo 根目錄；不讀 repo 外的資料夾；commit 用 `git commit --only`，不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor`），subagent，fresh context，OC-1 Run 7 的 Orchestrator 派工（事件 411）。
- Binding 的核對：Bindings 第 3.6 節的證據在 repo 外的 harness 紀錄中；派工內容禁止讀 repo 外的資料夾，所以本 Executor **沒有自行觀測**自己的 (model, effort)，由派工者依第 3.6 節核對並記入 run record。
- Bounded assignments：沒有派工。Escalation／替代：沒有。
- 工具：Bash 工具在本 session 無法執行（harness 回報 set-up 過長）；改用 PowerShell 工具執行 git、python 與 pytest，其他用 Read、Grep、Write、Edit。

## 3. 範圍與排除

- **修改（`DESIGN.md`，只有新增）**：
  1. §5 節尾新增小節「歷史 GPX 保存區（SPEC-ING）」（修改後第 681～702 行）。
  2. §7 既有段落之後新增小節「知識庫與詞彙表（SPEC-KB）」（第 974～996 行）。§7 既有的表與段落（含第 972 行標「現況（2026-12-03）」的狀態句）**一字未改**，依 §5.2 交 DOC-13。
  3. §12 表尾新增 8 列（第 1763～1770 行）。
  4. §12 表與既有 Future Work 一行之後新增小節「Conclusion：Contributions 與 Future Work」（第 1774～1797 行）。既有的 Future Work 一行（第 1772 行）留在原位，內容不刪（CC-DOC3-1 的二擇一：保留在原位）。
  5. §13 Change Log 表尾一列（第 1849 行）。
- **沒有修改**：`DESIGN.md` 的其他所有文字（第 9.1、9.2 節的雜湊與 hunk 證據）；`README.md`；程式、測試、`experiments/`；`docs/` 的其他檔（含 run record）；root `CLAUDE.md`、`AGENTS.md`、`.claude/`；GitHub Issue；CONF-7 的檔。

## 4. Work performed

1. 讀 Bindings（第 0～3.7 節）、Issue #92、SPEC-DOC v3 的 §1～§13、上表的 SPEC-KB 與 SPEC-ING records、D-40／D-41／D-50～D-53、ING-2 的 C-1～C-3 與 ING-3 的 C-7 的裁決、`DESIGN.md` 的 §5、§7、§12、§13 與 §11 的 E1 Lite／E2 判讀段落、DOC-9（`issue-76.md`）與 DOC-10（`issue-91.md`）的 worklog 作為寫法前例。
2. 以 `git grep` 在 `ad8c104` 核對 SPEC-ING 的常數與格式名稱（`MAX_FILE_BYTES = 50 * 1024 * 1024`、`REASONS`、`MIN_SEGMENTS = 30`、`moto-history-store/1`、`moto-history-rows/1`、`store.lock`、`T999`），以 `Get-FileHash` 核對兩個 KB 內容檔在工作樹的 SHA-256 等於 phase acceptance 第 2 節的值；`git diff --stat 8d7a150 HEAD -- src/moto_copilot/kb` 是空的。
3. 以 scratchpad 的 `apply_doc11.py` 做 5 處插入，每處先斷言錨點字串在檔中恰好出現一次；寫出時保持 UTF-8、LF。
4. Self-verification（第 8、9 節）：保留區塊與未分配章節的雜湊（`blocks_doc11.py`）、`git diff -U0` 的 hunk、新增行的狀態用語／E-4／E-6 掃描與全文 E-4 掃描（`scan_doc11.py`、`table_doc11.py`）、讀取文件的測試與完整 pytest、私有檔計數。
5. 本機 commit（只含 `DESIGN.md` 與本 worklog）。

## 5. AC 表（E-2）

| AC | 內容 | 證據 | 判定 |
| --- | --- | --- | --- |
| (1) | §6.2 範圍的每一項都已寫入，或寫明已有同義的文字 | 第 6 節逐項對照：§7 的 KB-v1（10 筆、SHA-256）與 VOCAB-v1（8 個來源、19 個選項）、格式、讀取、檢索、出處、EXPLAIN 的 `citations`、DD-KB-8、維基百科、台21、G-1～G-4、「實際執行見 §11」；§5 的保存區結構、去重複範圍、接續編號、50 MB、保留與被排除行程；§12 的 CL-ING-5 (1)～(3) 與手動步驟 1～4（含 C-7、程式不自動恢復）、`store.lock`、時鐘倒退、TI-ING-DELETE、CL-B1-11 第 4 項的殘餘、G-1～G-4、維基百科、台21；Conclusion 的 CC-DOC3-1、CC-DOC3-2；Change Log 一列 | 成立 |
| (2) | DD-DOC3-3：新增行沒有現況陳述；掃描「現況」「目前」「尚未」「已接上」「正式入口」「W-LIVE-2」「CONF-7」「PASS」 | 第 8.1 節：79 個新增行（63 個非空行）中八個標記的命中都是 **0**，沒有需要分類的命中 | 成立 |
| (3) | 每一句內容都能追到 SPEC-KB、SPEC-ING 的 record 或其 phase acceptance commit 上的檔（E-3） | 第 6 節的變更表逐句列出依據；每個新小節的開頭寫出 record 路徑與 commit | 成立 |
| (4) | Contributions 每一項都附 record 或結果檔的路徑；E1 Lite、E2 的判讀與結果檔、報告的原句一致；用語符合 §6.0 | 第 7 節：5 項都附路徑；E1 Lite 寫結果檔的 verdict `supported`（`e1-results.md` 第 134 行），E2 寫報告的原句「不支持 H2」（`report-E2FM-20261129-01.md` 第 53 行）；第 8.2 節的用語核對 | 成立 |
| (5) | 保留區塊位元相同（Algorithm 1、§3 與 §3.1 的 Mermaid、§13.1～§13.5、Change Log 既有的列） | 第 9.1 節：BASE 與修改後的雜湊都相同 | 成立 |
| (6) | `git diff` 的每個 hunk 都在 §5.2 分配給 DOC-11 的位置 | 第 9.2 節：5 個 hunk，都是純新增，位置分別是 §5 節尾、§7 既有段落之後、§12 表尾、§12 表與 Future Work 一行之後、Change Log 表尾 | 成立 |
| E-1 | `git grep -n -E "DESIGN\.md\|README\.md\|UI_CR01_DELTA" -- tests src app` | 有 73 個命中（38 個檔），所以改為執行完整 pytest（第 9.4 節） | 見第 9.4 節 |
| E-5 | `git diff --name-only` 只有分配的檔 | 第 9.2 節 | 成立 |
| E-6 | 私有資料與憑證 | 第 8.3 節 | 成立 |
| E-7 | H-2、H-3 的 self-verification | 第 0 節、第 7 節、第 8 節 | 成立 |
| E-8 | 沒有 LLM 呼叫、沒有支出；網路只有 `gh issue view 92` | 本 session 的指令紀錄 | 成立 |

## 6. 變更表（E-3）

行號是修改後的 `DESIGN.md`。五處都是新增，「舊內容」都是「無（新增）」。

### 6.1 §5「歷史 GPX 保存區（SPEC-ING）」（第 681～702 行）

| 內容 | 依據 |
| --- | --- |
| 開頭：描述 SPEC-ING v1 在 phase acceptance 時的設計，record 路徑、commit `7270d48`、subject `ad8c104`；對應 §5 資料處理流程第 5、6 項；實作情形指向 §9.7，限制指向 §12 | phase acceptance 的表頭與第 2 節；`derivation-spec-ing.md` §1（`DESIGN.md` §5 第 5、6 項）；DD-DOC3-3（現況改為指向） |
| 模組位置：`history/` 只匯入 `ingest`、`pace`、`contracts`，不修改也不新增 FM-6 目錄的檔；不連網、不寫 log、不讀環境變數、不匯入 Planner／Validator／LLM client | DD-ING-1；derivation §4 第 2 項；D-39 |
| 保存區結構：呼叫者提供資料夾、沒有預設路徑；`store.json` 的欄位與封閉內容；`gpx/`、`rows/`、`pace/`、`store.lock`；保留與被排除行程只存代號、角色、雜湊 | DD-ING-4、DD-ING-7、DD-ING-8 (1)(2)、DD-ING-6 |
| 去重複：兩個鍵的定義、重複的條件、同批依 `content_sha256` 排序、判定先後、與保留行程相同的檔略過、`null` 不比對、不同軌跡點的重新匯出不涵蓋 | DD-ING-2、CL-ING-1、CL-ING-2 |
| 接續編號：既有不變、所有角色最大號加 1、同批依雜湊排序、`T999` 整批拒絕、沒有接受時不變 | DD-ING-5 |
| 50 MB 與無法讀取的原因；介面只顯示檔數、不列檔名 | DD-ING-3、DD-ING-13（原因文字） |
| Profile 更新：全部配速行程重建、最低路段數 30、取消的條件、類別不足時 UNKNOWN | DD-ING-6 |
| 寫入與讀取的 fail closed；不刪除、不覆寫；孤立檔不自動清除 | DD-ING-7、CL-ING-4 |
| 保留與被排除行程不開啟、不雜湊、不 stat；`seed` 時雜湊只能由呼叫者提供；`tracks` 只接受表頭代號 | DD-ING-10、DD-ING-11；derivation §4 第 4 項 |
| 介面：多檔上傳與按鈕、不列檔名、清除元件、session state 不放位元組或檔名、CR-P6；入口的設定不在接受範圍內 | DD-ING-12、DD-ING-13；phase acceptance 第 2 節「不包括」 |
| 隱私：不送第三方、不連網、軌跡只給本機的涵蓋比例計算、送給 LLM 的內容不變、部署只限本機、Streamlit 暫存檔（沒有重新實測）；不表示產品的所有資料都留在本機 | DD-ING-8 (4)(5)(7)；DD-ING-13 的禁止宣稱；§6.0 隱私 |
| 用語：`ETA_safe` 不是百分位數；去重複、軌跡雜湊、50 MB 沒有以真實資料驗證 | DD-ING-14；phase acceptance 第 3 節末句 |

### 6.2 §7「知識庫與詞彙表（SPEC-KB）」（第 974～996 行）

| 內容 | 依據 |
| --- | --- |
| 開頭：描述 SPEC-KB v1 在 phase acceptance 時的設計，record 路徑、commit `fc1edc8`、subject `8d7a150`；上一段的設計句不變；實作與執行指向 §9.7、§11 | phase acceptance 表頭；§5.2（保留設計句）；DD-DOC3-3 |
| 模組：`kb/store.py`、`vocabulary.py`；不開檔、不連網、不讀環境變數、不寫 log | DD-KB-1；phase acceptance §6.1 |
| 格式：`moto-kb/1`、條目欄位、`doc_id` 與 `excerpt` 沒有數字、拒絕整份、版本是 SHA-256 | DD-KB-2、DD-KB-6 (6) |
| KB-v1：路徑、10 筆、6,606 bytes、SHA-256（全長，照 phase acceptance 第 2 節的寫法）；10 筆是氣象署與政府資料開放平臺的公開說明；`KB-CWA-WARN` 的否定句；摘要不是驗證過的事實；取得日期之後的變化 NOT VERIFIED | phase acceptance 第 2 節、第 1.3 節 SKB-AC5、第 3 節第 2、3 項；DD-KB-9 |
| VOCAB-v1：路徑、8 筆 `sources`、19 個選項、5,216 bytes、SHA-256；D-23 的三條公路與六個地標加 V-1～V-5，合計 8 條公路；前 9 項同 `E2-VOCAB-v1.json`；不含座標 | phase acceptance 第 2 節、第 5 節 AB-2、§6.1「內容」；D-50；DD-KB-4；`derivation-spec-kb.md` Q-KB-1 (A) |
| 詞彙表的出處：維基百科條目，2026-12-04 取得；社群編輯的第三方資料、不是公路主管機關的資料；公路局網站只回傳挑戰頁、不允許繞過 | RS-DOC3-4；phase acceptance 第 4 節「維基百科出處的揭露」；D-52 |
| 台21 的別名：範圍比 RD-05 大、可能對應到 RD-05 以外的路段；依 D-50 照寫；修改需 D-5 的逐項審核 | phase acceptance 第 4 節「台21 別名」 |
| 檢索：完全相同的字串計數、不做斷詞等、分數 0 不回傳、最多 3 筆、同分依檔案順序、確定性 | DD-KB-3、CL-KB-1；SKB-AC4 |
| 關鍵字由主程式產生：`query_terms` 的來源；不經 LLM；不含數值、時間、座標、行程描述 | DD-KB-5 |
| EXPLAIN 的 `citations`：規則 5 之前檢索、0～3 筆只有 `doc_id` 與 `excerpt`、經 LM-6；`cited_doc_ids` 不在檢索結果中即 fail closed；只有附加時才有 Citation；沒有知識庫時位元相同；規則 5 的關卡不變 | DD-KB-6、DD-KB-7、CL-KB-4；phase acceptance §6.1「Planner」 |
| DD-KB-8：UNDERSTAND、REPLAN 不用知識庫；第 01 行的 KB 由詞彙表承擔；第 18 行沒有 KB；Algorithm 1 沒有修改 | DD-KB-8；phase acceptance 第 4 節「DD-KB-8 的揭露」；RS-DOC3-4 |
| 整合的證據：KB-3 的測試；腳本化的回覆不是 LLM 的行為、不是 E2 的結果；路線是合成的；LLM 的實際執行不在接受範圍內，「實際執行的紀錄見 §11」；入口的接線與顯示不在接受範圍內 | CL-KB-5、CL-KB-6；phase acceptance 第 1.3 節 SKB-AC2、第 2 節「不包括」、第 3 節第 1 項與末段；§6.2「實際執行的部分只寫『見 §11』」 |
| G-1～G-4 逐項揭露；D-53 維持 KB-v1；深度由專題負責人向老師確認；不寫成已足夠 | phase acceptance 第 4 節 TI-KB-DEPTH；D-53；RS-DOC3-4 |

### 6.3 §12 表尾的 8 列（第 1763～1770 行）

| 列 | 依據 |
| --- | --- |
| 1763 保存區的更新中途失敗之後不會自動恢復；C-7；手動步驟 1～4；步驟沒有以真實資料驗證 | CL-ING-4、CL-ING-5（`derivation-spec-ing.md` §17）；`decision-20261203-issue80-qda.md` 第 2 節；`decision-20261203-issue81-qda.md` 第 10 節（C-7 的事實與第 4 點「文件」）；phase acceptance 第 4 節 TI-ING-DOC |
| 1764 程序被強制結束時留下 `store.lock` | CL-ING-5 (2)；`decision-20261203-issue80-qda.md` 第 3 節 |
| 1765 系統時鐘倒退 | CL-ING-5 (3)；同一 record 第 4 節 |
| 1766 沒有刪除資料的介面；只揭露手動刪除整個資料夾 | TI-ING-DELETE（`derivation-spec-ing.md` §12）；DD-ING-8 (3)；TI-ING-DOC（刪除資料的方式） |
| 1767 去重複的範圍與 50 MB（含 CL-B1-11 第 4 項的殘餘：`python -m moto_copilot.ingest` 的重建指令維持原狀，FM-6） | DD-ING-2、DD-ING-14；`derivation-spec-ing.md` §12 的 CL-B1-11 列與 TI-ING-DOC；phase acceptance 第 3 節（第 3 項與末句） |
| 1768 知識庫深度 G-1～G-4 | phase acceptance 第 4 節 TI-KB-DEPTH 與第 6 節指示 4；D-53 |
| 1769 詞彙表的出處是維基百科條目 | phase acceptance 第 4 節；D-52 |
| 1770 台21 別名的範圍 | phase acceptance 第 4 節 |

**「已有同義的列就不重複」的判定（§6.2）**：§12 既有的「重建流程不辨識內容重複」一列（修改後第 1718 行）與 CL-B1-11 第 4 項的殘餘部分同義（重建流程認不出以不同名稱出現的同一趟），但它沒有寫出 SPEC-ING 之後的範圍（保存區的去重複只涵蓋位元組或軌跡點相同的檔、殘餘只在 `ingest` 的重建指令），而且它的「以內容去重複尚未實作」是 DOC-13 的狀態句。所以第 1767 列只寫這兩點與 50 MB，不重寫第 1718 行的內容；兩者的整合交 DOC-13（第 10 節 C-1）。其他 7 列在 §12 都沒有同義的列（以「store.lock」「時鐘」「刪除」「維基」「台21」「G-1」「深度」掃描 BASE 的 §12：0 個命中）。

### 6.4 Conclusion（第 1774～1797 行）與 Change Log（第 1849 行）

| 內容 | 依據 |
| --- | --- |
| 位置：§12 表與既有 Future Work 一行之後的 `###` 小節；目錄不修改 | CC-DOC3-1 |
| 方向句與範圍變更：conformal 校正與多 Agent 架構不再成立；CR-01 之後的範圍指向 §13.5 與 `docs/cr/CR-01-proposal-alignment.md` | `DESIGN.md` §13.1 第 1818 行（BASE）；CC-DOC3-2 |
| Contributions 1～5 | 第 7 節 |
| Limitations 指向 §12 的表 | CC-DOC3-2 |
| Future Work：既有 Won't 一行照舊保留；之後可以做的 5 項（G-1～G-3、DD-KB-8、不同軌跡點的重新匯出、刪除介面與自動恢復、跨縣市的規則 3），寫成「不是已規劃的承諾」 | CC-DOC3-2；D-53；DD-KB-8；DD-ING-2；TI-ING-DELETE；CL-ING-5；`decision-20261129-e2d4-qda.md` 第 3 節（TI-SRC-MULTICOUNTY） |
| Change Log：2026-12-04 一列，寫出四處新增、依據的兩份 phase acceptance 與「依 DD-DOC3-3 不寫狀態陳述」 | §5.2（Change Log 表尾一列） |

## 7. Contributions 的依據與 H-3 的核對（AC(4)）

| 項 | 主張 | 路徑 | 核對 |
| --- | --- | --- | --- |
| 1 確定性工具與獨立驗證 | Planner 的職責、數值由主程式填入、規則 1～4 與排序由確定性程式執行、規則 5 是最終關卡；驗收範圍是合成資料、腳本化 Planner、程式閱讀與離線測試；INV-T 不是窮舉驗證 | `decision-20261121-spec-pln-phase-acceptance.md`、`decision-20261121-spec-val-phase-acceptance.md`；`DESIGN.md` §4.1、§4.2、§8 | 兩份 record 的「結論」列寫明 mock-only／合成資料的範圍；INV-T 在 SPEC-VAL phase acceptance 第 6 節。沒有寫 PASS |
| 2 配速表與保守估計 | `ETA_safe` 是安全餘裕、不是百分位數；E1 Lite 結果檔的 H1 verdict `supported`；開發的數字；保留行程只作描述；B0 不是導航服務，不表示比導航準確 | `decision-20261118-spec-b1-phase-acceptance.md`；`experiments/e1_lite/results/final/e1-results.md`；`worklog/20261128-e1-run.md`；`audit/20261128-e1-run-c1-r1.md` | `e1-results.md` 第 21、134、136 行：verdict `supported`、16 趟、moving、`C2+C3`、development numbers、holdout 不判定 H1。沒有寫 MAPE 的數字（數字留在 §11） |
| 3 獨立 Oracle 評估 | 三組、Oracle 獨立的只有程式碼（OR-9）；主要結果表（13 題真實預報）照報告的原句「不支持 H2」；模擬預報 2 題分開、不改變結論；沒有真實行程題、沒有知識庫 | `experiments/e2/results/report-E2FM-20261129-01.md`；`worklog/20261203-e2-run.md`；`audit/20261203-e2-run-c1-r1.md` | 報告第 18、53、148 行；`DESIGN.md` §12 的 OR-9、RT-D1、CL-E2-17 列 |
| 4 附出處的說明（SPEC-KB） | 完全相同的關鍵字檢索、主程式產生關鍵字、出處只隨附加的說明、fail closed；腳本化證據不是 LLM 的行為或 E2 的結果 | `decision-20261204-spec-kb-phase-acceptance.md` | 第 1.3 節 SKB-AC2、SKB-AC4；第 3 節第 1 項 |
| 5 歷史 GPX 保存區（SPEC-ING） | 雜湊去重複、接續編號、保留行程略過且不開啟、fail closed；只用合成 GPX 驗收 | `decision-20261203-spec-ing-phase-acceptance.md` | 第 1.3 節 SING-AC2、SING-AC5；第 3 節第 1 項 |

沒有寫準確度的比較、沒有寫「已驗證」、沒有寫 W-LIVE-2 的結果（CC-DOC3-2）。

## 8. 掃描

### 8.1 新增行的狀態用語（AC(2)，DD-DOC3-3）

方法：`scan_doc11.py` 讀 `git diff -U0 3ded784 -- DESIGN.md` 的新增行（79 行，非空 63 行），逐行計數。

| 標記 | 命中 |
| --- | --- |
| 現況、目前、尚未、已接上、正式入口、W-LIVE-2、CONF-7、PASS | 都是 **0** |

### 8.2 E-4 用語（v1 E-4 的詞再加 `即時`、`官方`、`維基百科`、`E1 Lite`、`E2`、`一般的重型機車`、`已接上`）

**新增行的命中（10 行，全部分類）**：

| 行 | 詞（次數） | 分類 |
| --- | --- | --- |
| 702 | `百分位`×1 | 否定句：「`ETA_safe` 不是百分位數」（DD-ING-14） |
| 980 | `驗證過`×1 | 否定句：「不是本專題驗證過的事實」（DD-KB-9） |
| 981 | `E2`×2 | 引用：「只供 E2 使用的 `experiments/e2/bank/E2-VOCAB-v1.json`」（檔名與用途） |
| 982 | `維基百科`×2 | D-52 規定的寫法：「維基百科條目，2026-12-04 取得」與改用的原因；不是官方資料（RS-DOC3-4） |
| 988 | `E2`×1 | 否定句：「不是 E2 的結果」（CL-KB-5 (9)） |
| 1769 | `維基百科`×3 | D-52 規定的寫法（§12 的出處列） |
| 1783 | `百分位`×1、`E1 Lite`×1、`Google`×1 | 否定句（不是百分位數；不是 Google Maps、不表示比導航服務準確）；E1 Lite 的已執行紀錄照結果檔（第 7 節） |
| 1784 | `E2`×6 | E2 的已執行紀錄與報告原句「不支持 H2」（第 7 節） |
| 1785 | `E2`×1 | 否定句：「不是 E2 的結果」 |
| 1849 | `維基百科`×1 | Change Log 列的描述（§12 新增列的名稱） |

`P90`、`P50`、`分位數`、`警特報`、`已驗證`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`PASS`、`完成`、`即時`、`官方`、`一般的重型機車`、`已接上` 在新增行都是 0。

**全文的命中**：修改後的 `DESIGN.md` 全文 440 行有命中（`E2` 543、`E1 Lite` 125、`PASS` 89、`完成` 63、`即時` 26、`Google` 24、`警特報` 22、`官方` 19、`已驗證` 19、`P90` 17、`分位數` 16、`驗證過` 10、`P50` 6、`維基百科` 6、`百分位` 5、`只留在` 1）。其中 10 行是上表的 DOC-11 新增行；其餘 **430 行是本 Ticket 沒有修改的既有文字**，依 CL-DOC-2 的第三類分類為「其他 Ticket 的區段或保留區塊（交 DOC-13 的 DD-DOC3-4 全文一致性檢查），未修正」。逐行的位置如下（行號是修改後的 `DESIGN.md`）：

| 章節 | 行數 | 行號 | 詞（次數） |
| --- | --- | --- | --- |
| 檔首 | 14 | 3, 5, 7, 8, 9, 13, 15, 17, 18, 19, 23, 27, 31, 32 | `完成`×6、`E1 Lite`×5、`E2`×30、`PASS`×6、`即時`×2 |
| 1. Problem | 1 | 71 | `E1 Lite`×2、`E2`×1、`Google`×1 |
| 2. Requirements | 18 | 82, 83, 84, 85, 86, 87, 88, 104, 111, 113, 116, 118, 120, 121, 122, 124, 133, 134 | `分位數`×3、`P50`×2、`P90`×3、`警特報`×3、`即時`×5、`PASS`×1、`Google`×6、`完成`×2、`E1 Lite`×2、`E2`×2 |
| 3. Architecture | 15 | 149, 177, 201, 202, 203, 205, 206, 207, 208, 209, 211, 220, 221, 245, 251 | `PASS`×3、`E2`×39、`即時`×2、`E1 Lite`×2、`百分位`×1、`驗證過`×1 |
| 4. Components | 23 | 297, 304, 306, 308, 314, 316, 320, 325, 326, 332, 338, 345, 348, 359, 360, 361, 362, 363, 366, 381, 383, 384, 385 | `驗證過`×3、`PASS`×10、`即時`×3、`E2`×17、`P90`×1、`分位數`×1、`已驗證`×1、`警特報`×2、`官方`×3、`E1 Lite`×1 |
| 5. Data | 28 | 394, 395, 396, 397, 400, 401, 403, 405, 406, 407, 411, 442, 466, 467, 469, 471, 475, 476, 482, 541, 559, 567, 573, 581, 587, 589, 595, 653 | `E1 Lite`×7、`E2`×34、`官方`×2、`PASS`×3、`即時`×3、`警特報`×2、`Google`×3、`完成`×1、`驗證過`×1、`P90`×1 |
| 6. AI / Analytics | 53 | 708, 716, 723, 748, 753, 755, 766, 767, 770, 793, 796, 798, 802, 807, 813, 815, 819, 821, 829, 834, 838, 840, 844, 849, 853, 861, 865, 871, 873, 884, 886, 895, 896, 897, 899, 901, 906, 908, 909, 911, 930, 932, 938, 942, 943, 944, 945, 947, 948, 953, 956, 957, 958 | `E1 Lite`×29、`分位數`×3、`E2`×67、`P90`×3、`PASS`×10、`P50`×1、`Google`×2、`完成`×10、`已驗證`×4 |
| 7. Domain Knowledge（既有段落） | 1 | 972 | `警特報`×1、`E2`×7 |
| 8. Algorithm | 15 | 1015, 1017, 1018, 1040, 1046, 1048, 1052, 1053, 1055, 1060, 1061, 1064, 1069, 1093, 1095 | `P90`×2、`PASS`×2、`已驗證`×1、`E2`×14、`即時`×1、`P50`×1、`分位數`×1 |
| 9. Implementation Mapping | 87 | 1101, 1106, 1109, 1110, 1116, 1117, 1121, 1122, 1123, 1130, 1132, 1138, 1142, 1143, 1145, 1154, 1158, 1163, 1164, 1169, 1170, 1187, 1188, 1192, 1198, 1200, 1202, 1203, 1205, 1207, 1208, 1209, 1212, 1213, 1217, 1221, 1222, 1236, 1248, 1251, 1263, 1269, 1273, 1277, 1283, 1303, 1307, 1315, 1317, 1325, 1329, 1330, 1334, 1345, 1351, 1353, 1360, 1362, 1363, 1365, 1367, 1368, 1369, 1372, 1375, 1376, 1378, 1383, 1384, 1385, 1386, 1387, 1388, 1389, 1390, 1391, 1392, 1393, 1394, 1395, 1396, 1397, 1398, 1400, 1404, 1407, 1417 | `完成`×24、`E2`×122、`即時`×4、`E1 Lite`×16、`官方`×3、`PASS`×25、`警特報`×3、`已驗證`×1、`P90`×1 |
| 10. How to Run | 4 | 1421, 1423, 1483, 1486 | `已驗證`×2、`E1 Lite`×1、`E2`×4 |
| 11. Results | 22 | 1492, 1496, 1497, 1498, 1501, 1577, 1579, 1605, 1607, 1609, 1630, 1632, 1669, 1673, 1675, 1677, 1679, 1683, 1685, 1687, 1688, 1689 | `E1 Lite`×10、`E2`×30、`PASS`×8、`Google`×3、`P90`×2、`百分位`×2、`完成`×4、`官方`×1、`警特報`×1 |
| 12. Limitations（既有的列與 Future Work 一行） | 42 | 1699, 1700, 1701, 1703, 1704, 1705, 1706, 1707, 1708, 1709, 1711, 1712, 1715, 1716, 1720, 1721, 1722, 1724, 1726, 1729, 1730, 1731, 1732, 1733, 1734, 1736, 1737, 1738, 1739, 1740, 1741, 1742, 1743, 1744, 1745, 1746, 1747, 1748, 1749, 1754, 1755, 1772 | `分位數`×2、`E2`×60、`E1 Lite`×15、`PASS`×12、`已驗證`×5、`驗證過`×1、`官方`×2、`即時`×3、`警特報`×2 |
| 13. Change Log（既有的列與 §13.1～§13.5） | 107 | 1803, 1804, 1806, 1807, 1808, 1811, 1812, 1813, 1814, 1815, 1816, 1817, 1820, 1827, 1828, 1829, 1830, 1831, 1832, 1833, 1834, 1835, 1838, 1840, 1842, 1843, 1844, 1845, 1846, 1847, 1848, 1864, 1874, 1877, 1878, 1879, 1881, 1882, 1883, 1885, 1887, 1890, 1894, 1896, 1903, 1906, 1907, 1908, 1910, 1916, 1917, 1921, 1927, 1934, 1936, 1944, 1965, 1967, 1968, 1969, 1978, 1979, 1987, 2001, 2002, 2003, 2007, 2011, 2019, 2027, 2039, 2040, 2041, 2053, 2055, 2056, 2062, 2064, 2071, 2072, 2073, 2076, 2077, 2079, 2083, 2086, 2088, 2096, 2101, 2112, 2116, 2133, 2140, 2142, 2144, 2146, 2148, 2150, 2152, 2163, 2167, 2172, 2176, 2180, 2189, 2191, 2193 | `P50`×2、`P90`×4、`E2`×106、`完成`×16、`分位數`×6、`E1 Lite`×34、`PASS`×9、`已驗證`×5、`驗證過`×3、`Google`×8、`即時`×3、`警特報`×8、`官方`×8、`只留在`×1 |

補充：`只留在` 的唯一命中是第 2019 行（§13.4 的 DC-9 紀錄：「那份資料可以只留在版控外」），是保留區塊中的歷史紀錄，不是隱私宣稱。未分類的命中：**0**。

### 8.3 E-6 私有資料與憑證

| 項目 | 結果 |
| --- | --- |
| `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l`（以 PowerShell 的 `Measure-Object` 計數） | **0**（BASE 與 commit 前都是 0） |
| 座標樣式（兩個帶四位以上小數的數字並列），新增行 | 0 |
| 時刻樣式 `\b[0-2]?\d:[0-5]\d\b`，新增行 | 0 |
| `C:/Users`、`data/private`、`live2-data`、`sk-ant-`，新增行 | 0 |
| `CWA-`，新增行 | 1：第 980 行的 `KB-CWA-WARN`，是 KB-v1 的公開條目代號（`doc_id`），不是氣象署的授權碼 |
| ETA、時刻、配速或類別門檻、涵蓋度摘要的數字、行程代號、真實檔名、騎乘日期時間 | 沒有寫入。新增行中的數字只有：record 的節號與 ID、檔案大小與雜湊、10 筆／8 筆／19 個／8 條等計數、50 MB、1 MiB、最低路段數 30、`T999`、小數 6 位與 3 位、日期 2026-12-04（取得日期）、2026-11-14／11-28／12-03（Scope Reduction、E1 Lite 與 E2 的執行日期）、16 趟、15 題、13 題、2 題 |

## 9. Verification（self-verification；不是 independent audit）

### 9.1 保留的文字（AC(5)）

`blocks_doc11.py` 對 BASE（`git show 3ded784:DESIGN.md`）與修改後的檔計算 SHA-256：

| 區塊 | BASE（起始行、行數） | 修改後（起始行、行數） | SHA-256（兩者相同） |
| --- | --- | --- | --- |
| §3 的 Mermaid 架構圖 | 140、31 | 140、31 | `baa9c213fd1923ed241324d99c1d77214a270d7eeb7cb55775800ee4e521944b` |
| §3.1 的 Mermaid flowchart | 253、34 | 253、34 | `6bf381c75126d8c72513af12d81de782ed592e2772d9f171dfc66ed302eba8b2` |
| §8 的 Algorithm 1 | 953、34 | 999、34 | `4d0f167cbdcf91fdbd91d12d1bbd7e0f280d1479286eeeabce11f76b11d1674a` |
| §13.1～§13.5（到檔尾） | 1772、347 | 1851、347 | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` |
| Change Log 既有的列（標題到 DOC-9 列） | 1720、51 | 1798、51 | `97d97e931fb94bc3992a24a894080ad553c02034533b1c9fe5a61ed7b2ac442c` |
| 檔首到 §4 結尾（未分配給 DOC-11） | 1、389 | 1、389 | `0aad11d24500ea172ef2c7ad78f2a00e9efe6a22c8c9119404b650584ac90de4` |
| §6 全節 | 681、256 | 704、256 | `80657fb294032639fe99ac33ac35c808149e0817cd01878a86629237dfa3fddf` |
| §8～§11 全節 | 951、696 | 997、696 | `ebe803ef58a219f0b801b12678ac3d7a73dffaa67c0f7e1ca494f8f5ffa9966c` |

### 9.2 範圍（AC(6)、E-5）

- `git diff --stat 3ded784 -- DESIGN.md`：`1 file changed, 79 insertions(+)`，沒有刪除。
- `git diff -U0` 的 hunk（BASE 行號 → 修改後行號）：`-680,0 +681,23`（§5 節尾，`## 6.` 之前）；`-950,0 +974,23`（§7 既有段落之後，`## 8.` 之前）；`-1716,0 +1763,8`（§12 表的最後一列之後）；`-1719,0 +1774,24`（Future Work 一行之後、`## 13.` 之前）；`-1770,0 +1849`（Change Log 的 DOC-9 列之後）。五個都是純新增，都在 §5.2 分配給 DOC-11 的位置。
- commit 的檔：只有 `DESIGN.md` 與本 worklog（`git commit --only`；第 9.5 節）。

### 9.3 內容的核對

- KB 內容檔：`kb-v1.json` 與 `vocabulary-v1.json` 在工作樹的 SHA-256 等於 phase acceptance 第 2 節的值；`git diff --stat 8d7a150 HEAD -- src/moto_copilot/kb` 是空的。
- SPEC-ING 的常數與格式名稱：在 `ad8c104` 以 `git grep` 核對（第 4 節第 2 項）。`ad8c104..HEAD` 中 `src/moto_copilot/history/` 有兩個 commit（`4b81778` CL-ING-12 的 W-ING-SEED-FIX、`3dd8277` DOC-10 的 docstring）；本文件只描述 phase acceptance 時的設計，沒有寫 `seed` 的 `role_status` 規則（見第 10 節 C-4）。

### 9.4 測試（E-1）

- E-1 的 `git grep -n -E "DESIGN\.md|README\.md|UI_CR01_DELTA" -- tests src app`：73 個命中、38 個檔，所以執行完整 pytest。讀取 `DESIGN.md` 的測試（`test_e2_analysis_plan_v2.py`、`_v3.py`、`test_e2_groups.py`）都以 `git show <commit>:DESIGN.md` 讀固定 commit 的版本，不讀工作樹。
- 目標測試：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_e2_analysis_plan.py tests/test_e2_analysis_plan_v2.py tests/test_e2_analysis_plan_v3.py tests/test_e2_groups.py tests/test_e1_analysis_plan.py` → `834 passed in 62.23s (0:01:02)`。
- 完整 pytest：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，在主 checkout 的工作樹執行（工作樹含 CONF-7 未 commit 的修改，見表頭）。最後一行：`17371 passed in 1083.31s (0:18:03)`（exit 0；沒有失敗，所以沒有需要記錄的 CONF-7 相關失敗）。這個結果包含 CONF-7 未 commit 的測試，不代表 CONF-7 的驗收。

### 9.5 Commit

先 `git add` 本 worklog，再 `git commit --only -F <UTF-8 訊息檔> -- DESIGN.md docs/governance/records/worklog/issue-92.md`。訊息第一行 `[Modify] – Bring the accepted SPEC-KB and SPEC-ING content into DESIGN.md (#92)`（en-dash），沒有 Claude 標記；不 push。`docs/review/ui-delta-review-20261120.zip` 與 CONF-7 的檔沒有 stage。

## 10. Concerns 與交接

| ID | 內容 | 處置 |
| --- | --- | --- |
| C-1 | **DOC-11 的新段落與既有的狀態句矛盾**（DD-DOC3-4，交 DOC-13）。下列既有文字寫知識庫、詞彙表或保存區「尚未實作」，與 SPEC-KB、SPEC-ING 已 phase accept 的設計不一致；依 §5.2 它們屬 DOC-13，本 Ticket 沒有修改：第 385 行（§4.3 ⑥ 的「知識庫尚未實作，出處一律是空清單」）、397（§5 表的詞彙表列）、411（§5 的現況段落）、423、424（§5 資料處理流程第 5、6 項的括號）、972（§7 的現況句）、1105（§9.1 的 `ingest` 列）、1698（§12「路線的名稱限於詞彙表」列）、1717（§12「Profile 更新後」列）、1718（§12「重建流程不辨識內容重複」列，另見第 6.3 節的同義判定）、1743（§12「E2 沒有知識庫」列的「知識庫尚未實作（§9.7）」）。行號是修改後的 `DESIGN.md` | 交 DOC-13（DD-DOC3-4 的全文一致性檢查）；不阻擋本 Ticket |
| C-2 | CC-DOC3-2 的 Future Work 範例中有「即時取得」。它取決於 R-1 的處置（W-PLN-ACQ／SPEC-ACQ），DD-DOC3-3 不允許 DOC-11 寫 R-1 的狀態，所以本 Ticket 沒有列入。跨縣市的規則 3（TI-SRC-MULTICOUNTY）不依賴 R-1 的紀錄，已列入並附 record 路徑 | DOC-13 依 B3 的紀錄決定是否在 Future Work 加入；不阻擋 |
| C-3 | E-4 的全文掃描中 430 行既有文字依 CL-DOC-2 的第三類記為「未修正」 | DOC-13 的 DD-DOC3-4 承擔；最終 subject 的全文判定屬 SIA（SDOC3-AC8） |
| C-4 | `src/moto_copilot/history/` 在 SPEC-ING 的 subject `ad8c104` 之後有 `4b81778`（CL-ING-12）與 `3dd8277`（DOC-10）。本文件只寫 phase acceptance 時的設計，沒有寫 `seed` 的 `role_status` 規則（DD-ING-11 的原文已被 CL-ING-12 更正，而 CL-ING-12 不在 SPEC-ING 的 phase acceptance 之內）。`seed` 的用法屬 DOC-12、DOC-13（HR-14） | 記錄；不阻擋 |
| C-5 | Binding：本 Executor 沒有自行觀測 (model, effort)（第 2 節） | 派工者依 Bindings 第 3.6 節核對 |

## 11. NOT RUN／BLOCKED／NOT VERIFIED

- 沒有啟動 Streamlit、沒有執行任何 CLI；本 Ticket 不需要。
- Markdown 在 GitHub 上的實際顯示：NOT VERIFIED（SPEC-DOC v3 §8.2）。
- 知識庫深度是否足夠：屬專題負責人向老師確認（D-53），本 Ticket 不判定。
- 本 Executor 沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有讀 repo 外的資料夾；沒有執行 `experiments/` 的腳本；每一次 Grep 都指定 `docs/`、`DESIGN.md`、`experiments/` 下的檔或資料夾，沒有從 repo 根目錄搜尋。

## 12. 回報摘要

- 狀態：DONE_WITH_CONCERNS（C-1～C-5 都是交接或記錄，沒有需要 DA 裁決的阻擋事項）。
- BASE `3ded784`；subject 是本 worklog 所在的 commit。
- 修改的 `DESIGN.md` 區段：§5 新增小節、§7 新增小節、§12 表尾 8 列、§12 之後的 Conclusion 小節、Change Log 一列。

## 13. P8 Closure

- R1：`docs/governance/records/audit/issue-92-c1-r1.md`（commit `dcab3dd`，SHA-256 `ca84fc876d78837df14f985fa30c54dcfa7df1449998af30cc51ab8cc59c4e3d`；本 Executor 以 `Get-FileHash` 核對工作樹的檔，值相同）。Verdict **PASS**，blocking findings 0、non-blocking findings 0。Reviewer 判定第 10 節的 C-1～C-4、C-6（C-6 見 Executor 的回報）符合 SPEC-DOC v3 §5.2、DD-DOC3-3、DD-DOC3-4。
- 第 9.4 節「目標測試 `834 passed`」的說明（依 R1 的資訊事項，不是 finding）：`tests/` 中沒有任何測試讀取工作樹的 `DESIGN.md`，只有三處以 `git show <commit>:DESIGN.md` 讀固定的歷史版本。所以 `834 passed` 是那五個測試檔的測試數，表示本 Ticket 的修改沒有影響它們，**不是**對新增文字的測試。新增文字的核對是第 8、9.1～9.3 節的掃描與雜湊。
- 派工者的核對：
  - 事件 414：記錄本 Executor 的 binding 是 `gov-executor`、`claude-opus-5-5`（第 10 節 C-5 由此關閉）。
  - 事件 415：補驗 NV-2。五個 hunk 都是純新增，分別在 §5、§7、§12 表尾、Conclusion、Change Log 表尾；刪除行 0；§3、§6、§8 整節與基線相同。
  - 派工者在乾淨 worktree 執行的完整測試（fs92）的結果，由 run record §8.1 記錄。
- 第 10 節 C-6 的補充：本 worklog 表頭只寫到 HEAD 前進到 `1047a5c`。之後 CONF-7 的 `6171bda`、`c8345df` 也在本 Ticket 的 commit 之前落地，所以 `13a5522` 的 parent 是 `c8345df`。這兩個 commit 都沒有修改 `DESIGN.md`（`git diff --name-only 3ded784 c8345df` 不含它），所以 diff 的基準不受影響。
- Executor 端：R1 之後沒有修改 `DESIGN.md`，也沒有其他後續修改。本節是 cycle 1 在 Executor 端的最後一次更新。
