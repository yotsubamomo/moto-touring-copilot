# Decision record — #22 的 Q-DA-22-2（CL-E1-22：開封紀錄與封存檔的發布方式；CL-E1-19 第 4 項「兩個檔」的範圍）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue22-qda2`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；同一 DA 續派；有效 mapping 依 Bindings 第 3.1 節為預設 mapping；binding 由派工者依第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3` 事件 49、50：#22 R1（Codex）`docs/governance/records/audit/issue-22-c1-r1.md`（`Verdict: BLOCKING`，R1-22-01）；#22 Executor return `NEEDS_DA`，worklog `docs/governance/records/worklog/issue-22.md` 第 11 節（commit `d58e3db`）的 Q-DA-22-2 |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）。裁決是 clarification（治理 §5.3 第 2 類）：CL-E1-22，同日追加到 `derivation-spec-e1.md` 第 13 節末；既有文字沒有改動 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `7d0663a`；R1 的 subject `e622df7`；#22 的程式在 `ebf86b2` 之後沒有改變（worklog 第 11.5 節）。本 DA 唯讀 |
| 依據的條文 | 治理 §2.4、§2.5、§5.3；Bindings m3 第 3.2 節 E-DA (D1)、(D2)、第 7 節；`derivation-spec-e1.md` IS-2、IS-5、IS-7、FM-8、「取代與作廢」、第 13 節 CL-E1-1、CL-E1-19；`decision-20261118-issue17-c171.md` R-22-1；`decision-20261119-issue22-qda.md`（CL-E1-19、AR-22-1～AR-22-5、R-22-10、R-22-11） |

## 0. 結論摘要

| 項目 | 內容 |
| --- | --- |
| E-DA | (D1)、(D2) 都不成立（第 2 節）。沒有 escalation |
| 裁決 | **CL-E1-22**：CL-E1-19 第 4 項的「兩個檔」只指開封紀錄 `e1-holdout-opened.json` 與封存檔 `e1-holdout-archive.json` 這兩個**最終名稱**。**採用候選 A**，並延伸到開封紀錄：兩個檔都先以 create-only 寫到同一目錄的暫存名稱（`<最終名稱>.partial`），write、flush、`fsync`、close 都成功後，以 `os.link` 不覆寫地發布到最終名稱，再移除暫存名稱。失敗時最終名稱從未存在，腳本只移除自己建立的暫存名稱。IS-2 遇到四個名稱中的任何一個都拒絕。開封紀錄的發布因此也是開啟保留行程之前的 hard link 能力檢查 |
| **#22 是否需要修改** | **要修改**：R-22-14～R-22-18。只可改 `experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py` 與 worklog `docs/governance/records/worklog/issue-22.md`；**不修改 E1-2** |
| #23 | 沒有新要求；R-23-17 不變（第 5 節） |
| Accepted 語義／boundary | 不改變；在 OC-1 boundary 內 |
| Acceptor | AR-22-1～AR-22-5 不變，本 record 沒有替 acceptor 決定其中任何一項。殘留暫存檔的處置歸入 AR-22-1、AR-22-4（第 4.4 節） |

## 1. 已核對的事實

1. **R1-22-01**（audit record 第 4 節）。`holdout_eval.py` 以 `fm.write_text_once` 直接寫最終封存檔路徑（`freeze_manifest.py` 第 919–920 行 `open("xb")` 之後 `write`）。R1 只替換最底層的檔案 handle，使它寫入 128 bytes 後拋出合成的 ENOSPC：最終路徑留下 128 bytes、不是合法 JSON 的 `e1-holdout-archive.json`，CLI 卻寫「no archive was written」。R1 判定這違反 CL-E1-19 第 (3)～(4) 項與 R-22-11 (d)，**依據的正是 CL-E1-19**。R1 沒有選定發布方案，只寫明：修正若需要超出 #22，或與「不刪除、移動或改寫」衝突，required authority = DA。
2. **Executor**（worklog 第 11.2～11.4 節）以閱讀程式碼確認 finding 成立。它指出 CL-E1-19 第 4 項的兩句（「不寫出部分的封存檔」與「腳本從不刪除、移動或改寫兩個檔」）在「最終路徑寫到一半」時互相牽制，並列出候選 A、A′、B、C、D。
3. **CL-E1-19 的文字。** 第 (1) 項定義 `e1-holdout-opened.json`；第 (2) 項把 IS-2 讀作 `e1-holdout-archive.json` 與 `e1-holdout-opened.json` 都不存在；第 (4) 項的「兩個檔」緊接在這兩個名稱之後。原 record `decision-20261119-issue22-qda.md` 第 2.3 節第 1 項在括號中寫了開封紀錄以 E1-2 `write_text_once` 寫出；CL-E1-19 本身只寫「不存在才建立（UTF-8、只用 LF）」，沒有指定函式。
4. **R-22-1**（`decision-20261118-issue17-c171.md`）：封存資料中凍結清單的雜湊依規則 T；封存檔以 UTF-8、只用 LF 寫出；印出的封存檔雜湊依規則 B。它**沒有指定寫入函式**。CL-E1-1 要求所有**雜湊**核對點使用 E1-2 的同一組函式。
5. **E1-2 已結案**，不在本 record 的修改範圍內；`write_text_once` 的語義（直接以 `"xb"` 寫目標路徑）不變。
6. **檔案系統。** 同一個目錄中的 `os.link` 只在支援 hard link 的檔案系統上可用（NTFS、一般的 POSIX 檔案系統可以；FAT／exFAT 與部分網路磁碟不行）；目標名稱已存在時失敗，不覆寫。`os.rename` 在 POSIX 上會覆寫既有的目標，`os.replace` 在兩個平台上都會覆寫。真實封存目錄所在的檔案系統 **NOT VERIFIED**（屬 W-E1-RUN，acceptor）。

## 2. E-DA 判定（先做）

- **(D2) 不成立。**
  - R1-22-01 是經 route 的 Reviewer finding，也涉及 CL-E1-19，但它**沒有推翻或爭議** CL-E1-19：它把 CL-E1-19 第 (3)～(4) 項當作判準，證明實作違反它（第 1 節第 1 項）。它的 DA routing 是有條件的（「若修正需要……衝突」），也明寫不選定方案。
  - Executor 提出的是 CL-E1-19 第 4 項的**用語範圍**問題（「兩個檔」是否包含暫存名稱、發布是否算「移動」）。這是同一 DA 對自己條文的 clarification，不是證據推翻了先前的設計：CL-E1-19 的設計（只讀一次、存在即拒絕、不留部分封存檔、不刪除已存在的紀錄）在本 record 中完全維持。
  - 若之後 R2、FA 或 SIA 以證據爭議 CL-E1-22 或本 record 對第 4 項的讀法，該問題即符合 (D2)，應以 escalated mapping 裁決。
- **(D1) 不成立。** 候選 A、A′、B、C、D 的後果確實不同，但現有證據足以裁決：
  - B 刪除或截斷最終名稱，C 只改訊息、留下部分的最終檔：兩者都直接違反 CL-E1-19 第 (4) 項的其中一句，R1 也明寫 C 不可接受。D 修改已結案的 E1-2，派工禁止，而且不必要。
  - A′ 在失敗時把部分內容留在暫存名稱下，違反「不寫出部分的封存檔」的目的（那是私有資料的不完整副本，沒有用途）；成功時一份位元組有兩個名稱，又要另定下游的讀法。A 沒有這兩個缺點。
  - A 與 CL-E1-19 的每一句都相容（第 3.1 節），也是 IS-5「只寫一次」與 FM-8「不產生部分結果」最直接的實現。
  - 剩下的子問題（暫存名稱、IS-2、移除失敗時的回報、hard link 不可用）都可由 CL-E1-19 的目的機械地推出（第 3 節），不是後果實質不同而證據不足的選擇。

## 3. 裁決（CL-E1-22）

### 3.1 CL-E1-19 第 4 項的讀法

1. 「兩個檔」只指兩個**最終名稱**：`e1-holdout-opened.json` 與 `e1-holdout-archive.json`。禁止的是：這兩個名稱一旦存在，就刪除、移動、改名、截斷、覆寫或改寫它們。
2. 腳本自己建立的暫存名稱（第 3.2 節）不是「兩個檔」。在同一次執行中移除它，不違反第 4 項。
3. 以 `os.link` 把完整的暫存檔發布到**尚不存在**的最終名稱，是最終名稱的**建立**（只建立一次，目標已存在時失敗），不是移動或改寫既有的檔。
4. 「不寫出部分的封存檔」指：任何時候，最終名稱 `e1-holdout-archive.json` 下都不會出現不完整的位元組。開封紀錄同樣適用。

### 3.2 發布的方式（兩個檔都適用）

1. **暫存名稱**固定為 `<最終名稱>.partial`：`e1-holdout-opened.json.partial`、`e1-holdout-archive.json.partial`，在同一個封存目錄中（同一個檔案系統，hard link 才可能成立）。D-22-2 的位置規則對它們同樣適用。
2. **寫入**：以 create-only（`"xb"`）建立暫存名稱；寫入完整位元組之後 `flush`、`os.fsync`、close，**全部成功**才進入發布。暫存名稱已存在時失敗，不覆寫。
3. **發布**：`os.link(暫存名稱, 最終名稱)`。最終名稱已存在或 link 不支援時失敗，不覆寫既有的檔，也不改用 `os.rename`、`os.replace`、`shutil.move`、複製或其他會覆寫或非一步完成的方式。
4. **移除暫存名稱**：發布成功後，以 `os.unlink`（或 `os.remove`）移除暫存名稱；位元組留在最終名稱下。腳本只對自己在本次執行中建立的暫存名稱呼叫移除；對最終名稱從不呼叫任何刪除、改名、截斷或以寫入模式開啟的操作。
5. **發布之後的核對**：從最終名稱讀回位元組，以 E1-2 `rule_b_sha256`（或 `rule_b_file_sha256`）計算雜湊，必須等於寫入的位元組的雜湊；印出的封存檔 SHA-256 就是這個值（R-22-1）。不相等時屬於「開啟了保留行程」的失敗（第 3.3 節第 3 項），最終名稱不動。

### 3.3 失敗時的處理與回報

訊息依 CL-E1-19 第 3 項，不含任何值、路徑或 `trip_id`；以下所說的「名稱」只用固定的描述，不印檔名。

1. **開封紀錄的發布失敗**（建立、寫入、flush、fsync、close、link 任何一步）：階段是「只開啟了配速行程」，**不開啟任何保留行程**。接著嘗試移除暫存名稱：
   - 移除成功：CLI 寫明沒有保留行程被開啟、沒有寫出開封紀錄。
   - 移除失敗：CLI 另寫明「開封紀錄的暫存檔可能留在封存目錄」。
   - link 已成功、只有移除暫存名稱失敗時：開封紀錄完整存在。腳本**不開啟保留行程**，以「只開啟了配速行程」拒絕，CLI 寫明開封紀錄已存在、它的暫存名稱沒有移除。理由：在不能確認封存目錄行為正常時，不以解封冒險。
2. **因此，開封紀錄的發布就是 hard link 能力的事前檢查。** 封存目錄不支援 hard link 時，失敗發生在任何保留行程被開啟之前，保留行程仍未解封。不另建立探測用的檔案。
3. **封存檔的發布失敗**（建立、寫入、flush、fsync、close、link，或發布後的雜湊核對）：階段是「開啟了保留行程」，開封紀錄保留、不動。
   - 若最終名稱從未由本次執行建立，嘗試移除暫存名稱。移除成功時 CLI 寫明「沒有寫出封存檔；開封紀錄留在封存目錄」；移除失敗時另寫明「封存檔的部分暫存檔可能留在封存目錄」。
   - 若 link 因最終名稱已存在而失敗（它不是本次執行建立的），CLI 寫明「封存檔名稱已存在、不是本次執行寫出的，沒有改動」。
   - 若雜湊核對失敗（最終名稱已由本次執行建立），CLI 寫明「封存檔已寫出但核對不符，沒有改動」。
4. **封存檔發布成功、只有移除暫存名稱失敗**：最終封存檔完整、核對相符，執行**成功**。結束碼 0，標準輸出不變（只有兩個趟數與封存檔的 SHA-256）；標準錯誤另寫一行固定的警告：封存檔的暫存名稱沒有移除（不印名稱或路徑）。這時暫存名稱與最終名稱是同一份完整位元組的兩個 hard link，不是部分的封存檔。
5. 任何情形都**不自動重試**，不刪除、不改寫兩個最終名稱（CL-E1-19 第 4 項不變）。

### 3.4 IS-2

CL-E1-19 第 2 項延伸為：封存目錄中 `e1-holdout-opened.json`、`e1-holdout-archive.json`、`e1-holdout-opened.json.partial`、`e1-holdout-archive.json.partial` **四個名稱都不存在**（以 `lexists` 判定）。任一存在，就在開啟任何 GPX 之前拒絕，既有位元組不變；訊息只寫是哪一類名稱存在（固定的描述），不寫值。腳本**不清除**這些殘留，殘留的處置見第 4.4 節。

### 3.5 R-22-1 在不經 E1-2 writer 時的要求

1. 寫出的文字就是現行 `_json_text`／`_archive_text` 的結果：`sort_keys=True`、緊湊分隔、`allow_nan=False`、`ensure_ascii=False`、以一個 LF 結尾；寫出前確認文字中沒有 CR（與 `write_text_once` 相同的拒絕），以 UTF-8 編碼。開封紀錄同樣適用。
2. 「只寫一次」：每個最終名稱在每次執行中最多建立一次，只經 `os.link` 建立，目標存在即失敗；暫存名稱只以 `"xb"` 建立。
3. 雜湊只用 E1-2 的函式（CL-E1-1）：`manifest_sha256` 仍取自 `read_manifest`（規則 T）；封存檔印出的 SHA-256 依第 3.2 節第 5 項，以 E1-2 的規則 B 函式計算。
4. 不修改 E1-2；`write_text_once` 在本模組中不再用於這兩個檔（它在 E1-3 與其他用途中的語義不變）。`decision-20261119-issue22-qda.md` 第 2.3 節第 1 項括號中的「E1-2 `write_text_once`」由本列取代；該項的其他內容（時點、鍵集合、內容限制、寫入失敗時不開啟保留行程）不變。

## 4. 對 #22 的要求

### 4.1 行為

- **R-22-14（發布）。** 依第 3.2、3.3、3.5 節，以一個私有的發布函式（名稱屬 HOW）寫出開封紀錄與封存檔；三種失敗階段與各情形的 CLI 陳述依第 3.3 節。模組說明、`HoldoutRefused` 的說明與 D-22-11、R-22-10 的對應描述同步更新。
- **R-22-15（IS-2）。** 依第 3.4 節檢查四個名稱。

### 4.2 測試

故障都必須經過**真正的寫入路徑**：替換最底層的檔案 handle 或 `os` 函式，**在部分位元組已寫入之後**才拋錯（與 R1 的探測同一層級）；不得只在呼叫發布函式之前拋錯。每一個「開啟了保留行程」的案例，都要接著以同一組參數再執行 API 與 CLI，證明在開啟任何 GPX 之前拒絕（GPX 開啟次數為 0），且開封紀錄的位元組不變。

- **R-22-16（故障的案例）。**
  - (a) 封存檔的暫存檔寫入 128 bytes 後拋 ENOSPC：最終封存檔不存在；暫存名稱已移除；開封紀錄存在且不變；階段是「開啟了保留行程」；CLI 寫明沒有寫出封存檔。
  - (b) `flush`、`fsync`、`close` 各一例失敗：結果同 (a)。
  - (c) `os.link` 失敗，兩例：「不支援」類的 OSError，與最終名稱在檢查之後出現（FileExistsError）。後者的既有檔位元組不變，CLI 寫明它不是本次執行寫出的。
  - (d) 封存檔寫入失敗之後，移除暫存名稱也失敗：CLI 寫明部分暫存檔可能留下；再執行因暫存名稱或開封紀錄存在而拒絕。
  - (e) 封存檔 link 成功、移除暫存名稱失敗：結束碼 0，標準輸出與成功時相同，標準錯誤只有第 3.3 節第 4 項的警告；最終封存檔可以嚴格解析，雜湊等於印出的值。
  - (f) 開封紀錄的發布失敗，三例：部分位元組寫入後失敗、link 不支援、link 成功但移除暫存名稱失敗。三例都沒有開啟任何保留行程 GPX（audit hook 或計數器），階段是「只開啟了配速行程」。前兩例沒有最終的開封紀錄。
  - (g) 發布後雜湊不符（以替身使讀回的位元組不同）：最終名稱不動，CLI 依第 3.3 節第 3 項。
- **R-22-17（成功與 IS-2 的案例）。**
  - (a) 成功的執行之後，封存目錄恰有兩個最終名稱，沒有任何 `.partial` 名稱。在回報 `st_nlink` 的平台上，兩個最終名稱的 hard link 數都是 1。印出的雜湊等於最終封存檔以規則 B 計算的值，兩個檔都只用 LF。
  - (b) 四個名稱中任何一個單獨存在時，API 與 CLI 都在開啟任何 GPX 之前拒絕，既有位元組不變（四個參數化案例）。
  - (c) 取代 R-22-10 (d) 中「模組原始碼沒有刪除、移動、改名的呼叫」的證明，改為以 AST 與執行期 spy 證明下列各點：
    - 刪除類呼叫（`unlink`、`remove`）的參數只會是以 `.partial` 結尾的名稱；
    - 模組沒有 `os.rename`、`os.replace`、`shutil.move`、`truncate`；
    - 最終名稱只經 `os.link` 建立，從不以寫入、附加或讀寫模式開啟。
- **R-22-18（紀錄與突變）。** Worklog：
  - Q-DA-22-2 標為已裁決（CL-E1-22），R1-22-01 的修正對照 R-22-14～R-22-17。
  - E-2 的表加入新測試。
  - E-6 的突變至少加入下列各項，每一種都要被測試抓到：直接寫最終名稱；以 `os.replace` 或 `os.rename` 發布；失敗時不移除暫存名稱；IS-2 不檢查 `.partial`；暫存檔殘留時訊息仍說沒有殘留；開封紀錄不經暫存檔；省略 `fsync`；發布後不核對雜湊。
  - E-1 重跑全套 pytest，記錄完整輸出。

### 4.3 可以修改的檔案

只有 `experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py`、`docs/governance/records/worklog/issue-22.md`。不修改 `src/moto_copilot/contracts/freeze_manifest.py`（E1-2）或其他檔案。

### 4.4 殘留的名稱（acceptor-reserved，本 record 不作決定）

真實執行之後，封存目錄中若留有任何 `.partial` 名稱，或留有開封紀錄而沒有封存檔，腳本與 agents 都不清除。

- 「只開啟了配速行程」之後的殘留：保留行程仍未解封。清除殘留、再次執行，都屬 AR-22-1。
- 「開啟了保留行程」之後的殘留：清除開封紀錄、改用另一個封存目錄、第二次讀取，都屬 AR-22-2、AR-22-4。
- 封存檔的部分暫存檔含私有資料（行程代號與軌跡點），留在版控外的封存目錄（CL-E1-21 第 1 項）。如何處置屬 acceptor（RB-7）。

AR-22-1～AR-22-5 的內容不變。

## 5. 對 #23 的影響

**沒有新要求。**
- R-23-17 不變：`report` 只把 `format = e1-holdout-archive/1` 的檔案當作封存檔；不讀、不需要、不修改開封紀錄與任何 `.partial` 名稱；E1-7 不寫入、不刪除、不移動封存目錄中的檔案。
- 部分的暫存檔不是合法的嚴格 JSON，傳給 `report` 也會被 R-23-5 的嚴格解析與格式檢查擋下。第 3.3 節第 4 項留下的完整暫存名稱與封存檔位元組相同，不會造成不同的結果。
- E1-7 AC(1) 的端到端合成整合經過 E1-6，成功時封存目錄只有兩個最終名稱。

## 6. SIA、accepted 語義、boundary

- **SIA**：SE1-AC3 的「只寫一次封存檔」依 CL-E1-22 判定：最終名稱下不出現部分位元組，四個名稱的 IS-2 檢查成立。SIA 不得把真實封存目錄的 hard link 支援記為已驗證（**NOT VERIFIED**，W-E1-RUN，acceptor）。
- **是否改變 accepted 語義：否。** CL-E1-22 只寫定 CL-E1-19 第 4 項的用語範圍與兩個檔的寫入方式，使「只讀一次」「不寫出部分的封存檔」「不刪除、不改寫已存在的紀錄」三者同時成立；`DESIGN.md` §6.2、IS-5、IS-7、FM-8 都不變。屬治理 §5.3 第 2 類。沒有新增 Must，沒有修改 OC-1 Acceptance Boundary，沒有修改已結案的 E1-2。
- **在 OC-1 boundary 內**：OC-1 §2.1 第 5 項的 E1 Lite 程式；不涉及私有資料、網路或付費。
- **需要 acceptor 的事項**：沒有新增。AR-22-1～AR-22-5 不變，第 4.4 節只把殘留名稱的處置歸入其中。本 record 沒有授權任何真實執行、清除或再讀。
- **Escalation：沒有**（第 2 節）。

## 7. 受影響的 work items

| 項目 | 內容 | Owner |
| --- | --- | --- |
| #22 | R-22-14～R-22-18（targeted correction，可以現在派工；只改第 4.3 節的三個檔）；之後 R2 closure review | Orchestrator；#22 Executor；Primary reviewer |
| #23 | 沒有新要求（第 5 節） | — |
| #18（E1-2） | 不修改 | — |
| W-E1-RUN | 真實封存目錄的 hard link 支援 NOT VERIFIED；殘留名稱的處置（第 4.4 節） | acceptor |
| SPEC-E1 SIA | pack 加入本 record；第 6 節 | Orchestrator；SIA reviewer |

既有 evidence：R-22-11 (d) 中「封存檔寫入失敗」的案例，與 R-22-10 (d) 中「沒有刪除、移動、改名的呼叫」的證明，分別由 R-22-16 與 R-22-17 (c) 取代。其他 AC 與 R-22-1～R-22-13 的證據不受影響。

## 8. 檔案與執行紀錄

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261119-issue22-qda2.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在第 13 節末追加「Clarifications（2026-11-19，續八）」：CL-E1-22；既有文字沒有改動 |

讀過：
- `docs/governance/records/audit/issue-22-c1-r1.md` 檔首、第 4 節、第 8 節；
- worklog `issue-22.md` 第 11 節；run record 事件 49、50；
- `experiments/e1_lite/holdout_eval.py` 中開封紀錄、封存檔寫入與階段的行；
- `src/moto_copilot/contracts/freeze_manifest.py` 的 `write_text_once`；
- 本 DA 的 `decision-20261119-issue22-qda.md` 與 CL-E1-19。

執行：`git log --oneline -6`（HEAD `7d0663a`）；以上檔案的 `grep`／`sed`／`awk` 閱讀，路徑都在 `docs/`、`experiments/`、`src/` 下。

沒有讀取、列出或搜尋 `data/`，沒有使用 `git status --ignored`，沒有執行 `experiments/` 下任何腳本或 R1 的探測，沒有執行 pytest，沒有讀 `.env`，沒有網路請求，沒有碰 GitHub。沒有修改實作、測試、worklog、audit／run record、`DESIGN.md` 或 `docs/spec/`，沒有派工任何 subagent。本機 commit 只含上表兩個檔案（SA-1）。

Decision: Q-DA-22-2——E-DA 不成立（R1-22-01 以 CL-E1-19 為判準而沒有爭議它；用語範圍由本 DA 澄清）；CL-E1-22：CL-E1-19 第 4 項的「兩個檔」只指兩個最終名稱。開封紀錄與封存檔都先以 create-only 寫到 `<最終名稱>.partial`，flush、fsync、close 成功後以 `os.link` 不覆寫地發布，再移除暫存名稱，並以 E1-2 的規則 B 函式核對發布後的位元組。失敗時最終名稱從未存在，只移除本次的暫存名稱；開封紀錄的發布兼作開啟保留行程之前的 hard link 檢查。IS-2 遇到四個名稱中任何一個都拒絕，腳本不清除殘留。#22 要修改（R-22-14～R-22-18，只改 `holdout_eval.py`、`tests/test_e1_holdout_eval.py`、worklog；不改 E1-2）；#23 沒有新要求。不改變 accepted 語義；在 OC-1 boundary 內；AR-22-1～AR-22-5 不變、保留給 acceptor；沒有 escalation。
