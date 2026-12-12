# Audit record：W-MVP-IMPL，cycle 1，Alternate Review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | Lightweight：acceptor 授權 D-70～D-73（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 10 節）＋ `docs/governance/records/decisions/derivation-mvp-plus-impl.md`（第 2、2.2、3.3、4.1、5、6、7 節，含第 12 節 Amendment 1、第 13 節 Amendment 2）＋ `docs/governance/records/decisions/derivation-spec-app.md` 第 14 節（SPEC-APP v1.1，含 §14.11、§14.12）＋ `docs/cr/CR-02-mvp-plus.md` AC-1～AC-13 ＋ `docs/ui/UI_CR01_DELTA.md` 第 15 節 |
| 受審 subject | branch `cr02-mvp-plus-impl`（本機，未 push）。本 review 讀到的樹是 HEAD `ac9eaed56368b2dbb88ae346504dc3cd85d961b7`；其程式等於 C `d211fa2dda6c92681eed58a30e3dfc1412df1666`（R1、R2 稱為「程式 subject S」）。基線 `3fe3d523e39fc0ca40d54b57a21eb107ba689e18`；A `3d1af2b`、DA `5c58394`、DA `31102cb`、A-fix `b4f2a6a`、B `96b73e9`。SHA 與 parent 鏈取自證據 `01` 第 4–13 行、`02` 第 4–17 行（每個 commit 只有一個 parent） |
| Audit 種類 | Alternate Independent Review（治理 §4.4；本 cycle 唯一的一次）。範圍：R2 之後仍為 blocking 的 finding。不重跑完整 R1，不開新的 round |
| Round／cycle | Alternate／cycle 1 |
| 角色 | `alternate_reviewer`（`gov-alternate-reviewer`） |
| 前兩輪 record | R1：`docs/governance/records/audit/20261212-mvp-impl-c1-r1.md`，verdict BLOCKING (F-1)。R2：`docs/governance/records/audit/20261212-mvp-impl-c1-r2.md`，verdict BLOCKING (F-1)，範圍縮小為三個 app 檔的逐檔內容核對。兩份的 sha256 由派工內容提供（`bd947b15…1808`、`50e0b9f5…a9eb`），我沒有自行計算 |
| 證據 | 派工者（主 session，不擔任治理角色，也不是 Executor）執行的 git 與 pytest 原始輸出，在 repo 外的 `%TEMP%\claude\…\scratchpad\r1-evidence\`。`MANIFEST.txt` 的 sha256 依派工內容是 `53c4d166…37e2`，我沒有自行計算。R2 之後新增的是 `30a`、`32`～`39` |
| 日期 | 2026-12-13 |

下文的「`NN`」指證據資料夾中以該編號開頭的檔案。

## Assurance

**(a) Context independence（治理 §2.3 四項 properties）**

1. **Independent context。** 本 review 以 `gov-alternate-reviewer` 派工，fresh context。我沒有繼承 Executor 或 Primary Reviewer 的對話。R1、R2 record、worklog 與 Executor 的敘述都只當作待驗證主張；契約、目前的檔案與每一份證據都是我自己讀的。
2. **Verifiable binding。** 由派工者依 Bindings 第 3.6 節核對本次 assignment 的 transcript 並記入 worklog。本 record 不自述 binding。
3. **Autonomous access。** 成立，但有一項限制，照實記錄：
   - Read、Grep、Glob、Write 可用。受審的產物（目前的 `app/`、`tests/`、契約與紀錄）我都能自行讀取。
   - Bash 被 harness 拒絕。我試了一次 `git rev-parse HEAD`，回報是「the set-up that it runs before each command takes up nearly all that the shell on Windows accepts」。所以 git 歷史與 pytest 我無法自行取得。
   - git 與 pytest 的事實來自派工者的原始輸出。執行者不是 Executor：Executor 是 `gov-executor` subagent（worklog 第 2 節，agentId `a970508d4feddee6e`），派工者是主 session（worklog 第 18 節）。指令是 R2 的 reviewer 在 F-1 指定的兩條，加上派工者補的全量 diff；每個檔的檔首有 argv 與 exit code，內容是完整輸出，不是摘要。這不屬於治理 §2.3 第 3 項禁止的「受限於 Executor 挑選或摘要的輸入」。
   - 我對這批輸出做了三種獨立的核對，結果全部一致（細節見 F-1）：(i) 每個 diff 的 post-image 對照磁碟上目前的檔案（行號與內容）；(ii) 六份分別執行的輸出之間的 blob 識別碼鏈；(iii) hunk 的行數計算對照目前檔案的長度。
   - 專案的前例：`docs/governance/binding-verification.md` 第 24 列的結論（「git 相關的核對照舊由派工者在主 checkout 執行」）與 `docs/governance/records/audit/20261205-ab12-b4-c1-r1.md`（reviewer 無法執行 git，依派工者的主 checkout 證據記載）。worklog 第 18 節把這個前例寫成「Bindings 第 3.3 節」；Bindings 第 3.3 節本身只規定派工者核對 agy 的 worktree 狀態與 binding，前例的實際出處是上面兩處。
   - 我的判定：這個方式對本 finding 足夠，assurance 沒有實質爭議，不需要依治理 §4.1 route 至 Design Authority。殘餘風險是證據檔在產生之後被改動；我只能靠上述三種核對檢查，無法重算 manifest。
4. **Self-written record。** 本檔由我用 Write 工具寫成。我沒有修改任何其他檔案。

**(b) 實際 model**

- Executor：`claude-opus-5-5`／`high`（worklog 第 9、17 節，651 則）。
- Primary Reviewer（R1）：`claude-opus-5-5`／`high`，Claude path（worklog 第 18 節，169 則）。R2 延續同一位 reviewer；它的 binding 在我讀 worklog 時還沒有記錄（worklog 結束在第 626 行），由派工者補記，我沒有驗證。
- 本 review：依我的執行環境是 `claude-fable-5-2`（Bindings O-5 的有效 mapping）；實際的 (model, effort) 由派工者依 transcript 核對並記錄。
- Executor 與 Primary 相同：**無 model diversity**。本 review 的 model 與兩者不同；Bindings 第 5 節沒有宣告任何 diversity 關係，所以本 record 不主張 diversity，只記載事實。

**存取的揭露。** 我沒有讀取、列出或搜尋 `data/`，沒有讀 `.env` 或任何憑證檔。每次 Grep、Glob 都指定了明確路徑（`docs/governance/` 內的檔案或子目錄、`app/mtc_app/` 的單一檔案、證據資料夾）。我沒有讀 `.git/`。沒有執行任何程式，沒有啟動 app，沒有 git 寫入操作。

## 剩餘 blocking finding 的判定

### F-1（R1 提出；R2 縮小為三個 app 檔的逐檔內容核對）

**判定：finding 有效，分類可接受，現在已解決。**

**有效性與分類。**
- derivation 第 6.2 節第 3 項明文要求「每個檔的修改符合第 2.2 節的『允許的修改』」。R2 當時的證據只有檔名（`08`、`14`、`18`）與 C 層的 diff（`21`），三處內容確實沒有 diff。依治理 §4.1，未完成的 audit 不得視為通過，所以 R2 維持 blocking 是正確的。
- F-1 是 acceptance evidence 的覆蓋缺口，不是實作缺陷（R1 自己也這樣寫）。它不是 design／requirement 問題：契約對這三個檔允許什麼寫得夠清楚，不需要 Design Authority 補語義。
- 以 blocking finding 承載這個缺口，效果等於治理 §4.1 的要求（缺口補齊前不得 closure），我不認為分類有誤。

**證據涵蓋了三個檔從基線到 S 的全部修改。**

| 檔案 | 基線 blob | 各層的 diff | S 的 blob | 全量 diff（`34`） |
| --- | --- | --- | --- | --- |
| `app/mtc_app/texts.py` | `dd5548e` | A：`dd5548e..804ed82`（`32` 第 5 行；`35` 第 70 行）。C：`804ed82..4af2837`（`21` 第 85 行） | `4af2837` | `dd5548e..4af2837`（第 176 行），三個 hunk（第 179、188、197 行） |
| `app/mtc_app/results.py` | `3cdcbf9` | B：`3cdcbf9..8f9a12b`（`33` 第 35 行；`36` 第 35 行） | `8f9a12b` | `3cdcbf9..8f9a12b`（第 102 行），七個 hunk（第 105–167 行） |
| `app/mtc_app/page.py` | `984df9e` | B：`984df9e..e94c78e`（`33` 第 5 行；`36` 第 5 行）。C：`e94c78e..6a672a5`（`21` 第 5 行） | `6a672a5` | `984df9e..6a672a5`（第 5 行），五個 hunk（第 8、19、29、37、46 行） |

- blob 鏈首尾相接：B 的 pre-image 等於基線的 blob，所以 A、兩個 DA commit 與 A-fix 都沒有動 `page.py`、`results.py`；A 的 post-image 等於 C 的 pre-image，所以 B 沒有動 `texts.py`；`results.py` 在 S 的 blob 等於 B 的 post-image，所以 C 沒有動它。這與 `14`、`17`、`18`、`19` 的檔名清單一致。
- `34` 中三個檔的 hunk 恰好是 `32`、`33`、`21` 的聯集，沒有多出的 hunk。
- `32` 與 `35` 的 `texts.py` 段、`33` 與 `36` 的 `page.py`／`results.py` 段，hunk 標頭與內容相同。

**逐檔對照第 2.2 節。**

1. **`texts.py` 的 A 層（「只新增 TX-VIS-\* 常數；不刪除、不改其他任何常數」）：符合。**
   - `32` 只有一個 hunk：`@@ -463,3 +463,48 @@`，接在檔尾。3 行 context、45 行「+」，**沒有任何「-」行**（`32` 第 8–56 行）。`35` 全檔的「-」行只在 `.streamlit/config.toml` 與 `tests/test_streamlit_theme.py`（第 12、13、23、1807–1809、1826、1832、1837 行），`texts.py` 段沒有。
   - 新增的 24 個名稱全部是 `TX_VIS_*`：`CLOCK`、`CLOCK_CAPTION`、`COUNT`、`CLOCK_LIMIT`、`DAY`、`LIMIT`、`PRECISION`、`DAY_DEPART`、`DAY_ARRIVALS`、`DAY_MARGIN`、`DAY_REPRESENTATIVE`、`DAY_FAIL`、`MISSION`、`MATRIX`、`LEGEND`、`FAIL_COUNT`、`UNKNOWN_COUNT`、`ALT_CLOCK`、`ALT_WHO`、`ALT_LIMIT`、`ALT_DAY`、`ALT_DAY_REPRESENTATIVE`、`ALT_DAY_FAIL`、`ALT_END`。其餘新增行是空行與註解。沒有新增匯入（`MappingProxyType` 是既有的，目前第 20 行）。
   - 對照磁碟：目前 `app/mtc_app/texts.py` 第 466–510 行與 `32` 的 45 行「+」逐行相同，檔案在第 510 行結束（465＋45）。`LABEL_FAIL_RULE`、`LABEL_FAIL_COUNT`、`TX_FAIL_COUNTS_CAPTION` 仍在第 395–397 行。
   - C 層（`21` 第 88–105 行）只改 `TX_APP_IDLE`、`TX_APP_NO_PLAN` 兩行，「-」行的舊值等於 SPEC-APP §14.6 表中 v1 欄的文字，「+」行等於 v1.1 欄；目前在第 92、114 行。
2. **`results.py` 的 B 層（「RS-4、`infeasible` 的 FAIL 統計改為呼叫 `visual`、Validation 的總覽；只以 `from . import visual` 匯入；不加 `try`／`except`，不使用 `st.html`、`components`、`unsafe_allow_*`」）：符合。** 七個 hunk 逐一對應到 SPEC-APP v1.1 的條文：

   | `33` 的行 | 修改 | 對應 |
   | --- | --- | --- |
   | 第 42 行 | `from . import visual` | 第 2.2 節 |
   | 第 50–56 行 | `st.columns(4)` 改為左欄 `render_departure_clock`、右欄 2×2 的同四張卡片；四個 `.metric` 與來回行程的 caption 是 context，沒有改 | §14.3 第 1、2 點 |
   | 第 64 行 | `TX_ETA_NOTE`／`TX_DEFAULT_MARGIN` 之後、路線摘要之前加 `render_daylight_window` | §14.3 第 3 點 |
   | 第 72–73 行 | `render_validation_plan` 在 `render_rules` 之前加 `render_mission_validation`、`render_validation_matrix` | §14.4 第 1 點 |
   | 第 81–82 行 | `infeasible` 的 Trip Result：原因摘要之後、TX-APP-INF-POINTER 之前加 `render_departure_clock`、`render_daylight_window` | §14.4 第 3 點 |
   | 第 90–96 行 | 在 `if representative is not None` 內，FAIL 統計的說明與表格（4 行「-」）改為 `render_validation_matrix`（加 2 行註解） | §14.4 第 2 點（D12） |
   | 第 104 行 | 在 `if representative is not None` 內、`render_rules` 之前加 `render_mission_validation` | §14.4 第 2 點 |

   - 「+」行中沒有 `try`、`except`、`st.html`、`components`、`unsafe_allow`。我另以 Grep（不分大小寫）搜尋目前的 `results.py`：`try`、`except`、`html`、`components`、`unsafe_allow` 都沒有命中，命中的只有上列九行 `visual`（第 77、352、366、681、682、699、700、710、722 行）。行號與 `33` 各 hunk 的 post-image 位置逐一相符。
   - **讀法的說明（不是 finding）**：第 2.2 節該列的用語（「RS-4 的卡片區塊」等三處）比實際的接線少寫了兩個位置：§14.3 第 3 點的 Daylight Window，以及 §14.4 第 3 點 `infeasible` Trip Result 的兩個元件。我判定這兩處在契約之內，理由有三：(i) §14.3、§14.4 明文要求這些呼叫，而第 2.2 節指定 `results.py` 是 B 層唯一的接線檔；(ii) 第 4.1 節把 B 定義為「Centered MVP+ 的中間驗收基線」，AC 要在頁面上成立；(iii) Design Authority 在 Amendment 1 第 12.1 節讀過 B 的 `results.py` 之後寫明，`infeasible` Trip Result 的這兩個呼叫是「依 accepted Spec 實作」「不是實作錯誤」。契約本身已經回答了這個問題，不需要再 route。
3. **`page.py` 的 B 層（「`from . import visual` 與標題前的 `visual.render_brand_band()`」）：符合，另有一處 docstring 的改寫（F-3）。**
   - `33` 第 22 行：`from . import visual`。第 30 行：`visual.render_brand_band()` 緊接在 `st.title(T.TX_APP_TITLE)` 之前（§14.9）。
   - `33` 第 12–14 行：模組 docstring 的一行改成兩行，說明本模組不畫 HTML、圖形來自 `mtc_app.visual`。只有文字，沒有程式行為。這是第 2.2 節字面列舉以外的修改，R1 已記為 F-3（Low）。
   - 沒有其他 hunk。B 層沒有加 `try`／`except`；目前 `page.py` 第 216、244、310、346 行的 `try` 都不在任何 hunk 內，是既有的。
   - 對照磁碟：docstring 在目前的第 41–43 行，匯入在第 65 行。`render_brand_band()` 的呼叫已被 C 層取代（`21` 第 32 行的「-」），所以目前的檔案沒有它，這是預期的。C 層的內容 R2 已核對，我讀 `21` 第 4–83 行的結果與 R2 的敘述相同。

**結論。** derivation 第 6.2 節第 3 項要求的逐檔內容核對已經完成，三個檔都沒有清單以外的程式修改。F-1 的子項 2–7 已由 R2 關閉，我沒有重做；我順帶讀到的 `01`、`02`、`03`、`14`、`17`～`20`、`24`、`30`、`31` 與 R2 的敘述一致。**F-1 已解決，沒有未解的 blocking finding。**

- **Severity**：原為 High／blocking。現在：resolved。
- **Required correction**：無。不需要修改程式。

## 既有 non-blocking findings 的現況（不延長本 cycle）

- **F-2**（`.streamlit/config.toml` 的註解，Low）：不在本 review 的範圍，沒有重新核對。維持 R2 的 disposition。
- **F-3**（`page.py`、`results.py` 的 docstring 與註解，Low）：R2 把 B 部分留到 F-1 的 diff 一併確認。確認結果：`page.py` 是 docstring 的一行改兩行（`33` 第 12–14 行），`results.py` 是兩行註解（第 94–95 行）與四處行尾註解（第 51、56、72、81 行），都只是文字。**維持 Low、non-blocking，接受**，不需要併入 F-1。
- **F-4**、**F-5**：不在本 review 的範圍，維持 R2 的 disposition 與 owner。
- **F-6**（`experiments/` 的比對基準，Low）：`37` 是 `git diff --quiet 3bccc55 ac9eaed -- experiments`，exit 0；`38` 列出 `3bccc55` 到 `ac9eaed` 在 `src app tests pyproject.toml .streamlit experiments` 之下的差異，共 13 個檔，等於 `03` 的清單，沒有 `experiments/` 或 `src/` 的檔案。derivation 第 6.2 節第 3 項的「`experiments/` 與 `3bccc55` 相同」已有證據。**觀察已解決。** Gate G-5 對 M 的檢查照舊由派工者在 release gate 執行。

## 新的觀察（Low，non-blocking；不延長本 cycle）

### ALT-O1：worklog 還沒有記錄 R2 之後的證據與 binding

- **證據**：worklog 第 18 節（第 602–626 行）記錄的 `MANIFEST.txt` sha256 是 `1944f379…15ad`，是加入 `30a`、`32`～`39` 之前的值。目前的 manifest（依派工內容為 `53c4d166…37e2`）、R2 的 binding、R2 record 的 sha256 都還不在 worklog。另外 `32` 的檔名是 `32-afix-layer-texts-A.txt`，但內容是 A 層的 diff（argv 是 `git diff 3fe3d52 3d1af2b`），檔名容易誤讀。
- **依據**：Bindings 第 3.6 節（核對結果寫進 worklog 的 binding 欄位）；治理 §4.6。
- **Disposition**：owner 是派工者。在 worklog 第 18 節補記目前的 manifest sha256、R2 與本 review 的 binding、三份 audit record 的 sha256。這是紀錄的完整性，不影響 F-1 的判定。

## Routing signal（不是 finding，不影響 verdict）：G-6 的 S

- **Ambiguity**：derivation 第 7 節定義 M＝S 加上只改 `docs/governance/records/` 的 commits；G-6 要求 `git diff --name-only S M` ⊆ `docs/governance/records/`。R1、R2 把 S 標為 `d211fa2`。`ac9eaed` 相對 `d211fa2` 新增了 `docs/cr/CR-02-mvp-plus-impl/` 的 43 個證據檔與 worklog（`20` 第 4–47 行）；依 Bindings 第 7 節，record-only 路徑只有 `docs/governance/records/**`。所以 S 取 `d211fa2` 時，G-6 在字面上不成立。
- **我是否同意它在本 verdict 之外**：同意。它問的是 release gate 的條件怎麼套用，不是受審實作是否違反契約。依治理 §4.2，契約不足是 routing signal，不是對 implementation 的 blocking finding；依 §4.4，audit closure 也不豁免其他完成條件。
- **供裁決者參考的事實（我不作裁決）**：derivation 第 6.1 節寫的是「最終 subject S（含 C 集合的最後一個 commit）」；第 2.2 節把 `docs/cr/CR-02-mvp-plus-impl/` 列為本 work item 的證據，第 6.2 節第 9 項要求 R1 審查它。R1 第 9 項審查的、R2 與本 review 讀到的樹都是 `ac9eaed`，而 `ac9eaed` 的程式等於 `d211fa2`（`20`、`38`）。
- **Required authority = Design Authority**：裁定 G-6 的 S 是 `d211fa2` 還是 `ac9eaed`。

## NOT RUN／NOT VERIFIED

- **NOT RUN（由我執行）**：
  - 任何 git 指令或 pytest。Bash 被 harness 拒絕，試過一次。本 record 中的 git 與 pytest 事實都來自派工者的原始輸出。
  - 啟動 `app/demo.py` 或任何程式。
  - `MANIFEST.txt`、各證據檔、R1 與 R2 record 的 sha256 計算。
- **NOT VERIFIED**：
  - 各 diff 的 pre-image（基線一側）。我沒有辦法自行讀取 git 物件；依據是上述三種一致性核對，以及 C 層「-」行與 SPEC-APP §14.6 v1 文字相符。
  - R2 的 binding 與本 review 的 binding。由派工者記錄。
  - F-1 子項 2–7（R2 已關閉）、F-2、F-4、F-5、R1 的其餘範圍。依治理 §4.4，本 review 不重做。
  - C 集合撤回後的完整 pytest 與 Centered 畫面。現有的獨立證據是樹相等（R2 子項 5）；撤回後的 pytest（worklog 第 15.3 節的 17523 passed）是 Executor 的紀錄，屬於 gate G-7。
  - 正式的 G-2（在 M 上的完整 pytest）。`30` 是在 `ac9eaed` 上的結果（17538 passed，exit 0），M 確定之後仍要依 derivation 第 7 節記錄。
- **不在本 work item 內**：實際投影（D11）；正式入口在 MVP+ 基線上的實際規劃（derivation 第 2.3 節）。

VERDICT: CLOSURE
