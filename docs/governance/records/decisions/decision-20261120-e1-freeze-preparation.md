# Decision record — E1 Lite 真實凍結的前置準備（E1 Lite Freeze Preparation）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261120-e1-freeze-preparation`（v1） |
| 日期 | 2026-11-20 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | 主 session 依 acceptor 2026-11-20 的指示派工（「E1 Lite Freeze Preparation」）。Run 3（`run-20261118-oc1-run3.md`）已在 `fb80af8` 結束；本工作不在任何 Formal run 內 |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`）§2.1 第 5 項（凍結清單與分析計畫在範圍內；正式執行不在）、§4.2；acceptor 2026-11-20 的指示（下文第 0 節的摘錄）是本準備工作的 Lightweight 工作契約（Bindings 第 2.3 節） |
| 受審狀態 | branch `ui0-primary-color-theme`，HEAD `c92cfac6299fbdc74e13ca5d13e450184a356063`；它疊在 `oc1-run3-e1-rte`（`fb80af86ee05de887840849c252a6745d882ede6`）之上。開始時 `git status` 只有未追蹤的 `docs/review/ui-delta-review-20261120.zip` |
| 依據的條文 | 治理 §1.2、§1.5、§2.1、§2.4、§2.5、§3.3–§3.6、§5.1–§5.3；Bindings m3 第 2.3、2.5、2.6（RB-1、RB-7）、4、5、7 節；`derivation-spec-e1.md`（SPEC-E1 v1：AP-1、AP-13、FM-1～FM-8、IS-1～IS-7、DD-E1-5、DD-E1-6、第 5 節 G-1～G-13、CL-E1-1、CL-E1-7、CL-E1-11～CL-E1-14、CL-E1-18）；`decision-20261119-spec-e1-phase-acceptance.md` §7、§8、§11；`decision-20261117-oc1-first-run-derivation.md` G-REG 列；`decision-20261117-high-risk-categories.md` §3–§5；`DESIGN.md` §6.1、§6.2；`docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md` §1.2、§1.5、§1.6 |
| **結論** | (1) `ui0-primary-color-theme` 與 SPEC-E1 phase acceptance 之後的所有 commits 都**沒有觸及** FM-6 範圍與計畫檔（第 1 節）。(2) 執行順序**更正**為 R0（16／4／1 與保留清單雜湊）→ G-8 重建 → G-REG → AQ-1 → 研究用配速表＋凍結清單（同一個指令）→ 凍結後核對 → commit：R0 必須在任何 GPX 被開啟之前（第 4 節）。(3) R0、G-REG、AQ-1 的工具**不存在**，由一個 Lightweight work item（W-PREP）以合成資料實作，契約見第 5 節；**本 record 自起即可開始**。(4) **AQ-1 的操作定義無法由 repo 文字還原**，列為一個 acceptor 問題 Q-1（第 5.4 節）。(5) E1-AP-v1 **不需要改版**，除非 acceptor 對 Q-1 選擇會產生排除規則的選項（第 3 節）。(6) 最小授權清單分成 (a)、(a′)、(b)、(c)、(d) 五項（第 6 節）。(7) W-PREP 與之後的真實凍結都是 Lightweight，涉及 H-2、H-3，各需要一次 independent audit（第 8 節）。不改變 accepted 語義；在 OC-1 boundary 內；不改變 SPEC-E1；沒有 escalation。**12/5 凍結未完成；16／4／1、G-REG、AQ-1 都是 NOT RUN；E1 Lite NOT RUN** |

## 0. 已裁決事項（acceptor 2026-11-20，原樣沿用，不重問）

acceptor 指示的摘錄（派工內容轉載的原文）：

> 下一步選擇 E1 Lite Freeze Preparation，優先處理 2026/12/5 真實凍結。Run 3 的 SPEC-E1／SPEC-RTE 與 UI Delta Gate 已完成，不重新審查、不重開已結案 Ticket。本階段不是重新設計 SPEC-E1，而是讓既有凍結工具進入真實執行準備。已裁決事項直接沿用：AQ-1：執行 2026/11/14 資料範圍檢查。AQ-2：維持原本排除的 1 趟。AQ-3：E1 使用 landmarks: null。16／4／1 維持預定分配，實際核對之前不得宣稱 PASS。R2-23-01：接受 Low，不修正。A-5：接受已知限制，不更動演算法。研究用配速表不進 Git。UI Delta Gate 已由 Acceptor 裁決 PASS，G-APP UI Gate 阻擋已解除。……所有不依賴私有資料的準備工作直接完成，不要只產生 Plan。……RB-7、G-REG 真實執行、Freeze Manifest 寫入及 Commit 均需各自符合既有授權……限制：不 Push、不 PR、不 Merge、不 Rewrite History。不讀取未經逐路徑授權的私有資料。不執行正式 E1 Lite／E2。不新增 API 費用。不重新審查 SPEC-E1／SPEC-RTE／UI Delta。不增加不必要的 Review Cycle。本次 Terminus 是前置準備完成並提出可直接裁決的授權清單；未取得授權前不得自行進行真實凍結。

A-5 指 `decision-20261120-spec-rte-phase-acceptance.md` 的 A-5（`ridden_share_pct` 沒有一般性的反向相同保證）。它不影響 E1 的凍結；E1 的 AP-8 依 CL-E1-15 自有定義，不因此改變。

## 1. 狀態核對

### 1.1 Branch、HEAD 與 commits

- `git rev-parse HEAD` ＝ `c92cfac6299fbdc74e13ca5d13e450184a356063`；branch `ui0-primary-color-theme`；`0652dab`（SPEC-E1 phase acceptance 的 HEAD）與 `fb80af8` 都是 HEAD 的祖先（`git merge-base --is-ancestor`）。
- `fb80af8..HEAD` 共 4 個 commits：`54aa0c3`（`.streamlit/config.toml`、`tests/test_streamlit_theme.py`）、`f368c7e`（worklog）、`9f5daba`（worklog）、`c92cfac`（UI Delta Gate record、worklog、`docs/review/ui-delta-review-20261120/`）。
- `0652dab..HEAD` 共 62 個 commits。非 record 的變更只有：`.streamlit/config.toml`、`docs/review/ui-delta-review-20261120/**`、`src/moto_copilot/routes/`（`__init__.py` 修改；`checkpoints.py`、`coverage.py`、`rebuild.py`、`segmenting.py` 新增）、`tests/` 的六個新檔（`test_integration_rte.py`、`test_routes_*.py` 四個、`test_streamlit_theme.py`）。

### 1.2 FM-6 程式指紋的範圍

依 FM-6（`derivation-spec-e1.md` §4.3）與 phase acceptance §8 第 8 項、§11，以及實作 `contracts/freeze_manifest.py` 的 `code_fingerprint_paths`（`CODE_DIRECTORIES`、`CODE_CONTRACT_FILES`；以 `os.walk` 走工作目錄，含子目錄，只取 `.py`）：

- `src/moto_copilot/ingest/` 下全部 `.py`；
- `src/moto_copilot/pace/` 下全部 `.py`；
- `src/moto_copilot/contracts/` 的 `__init__.py`、`schemas.py`、`validate.py`、`freeze_manifest.py`（`__main__.py` **不在**範圍內）；
- `experiments/e1_lite/` 下全部 `.py`。

在 HEAD 的工作目錄中，這個規則列出 16 個檔（`find … -name '*.py' -type f` 與 `git ls-files` 一致，沒有未追蹤的 `.py`；`__pycache__` 只有 `.pyc`）。規則 T 的 SHA-256（以 `git show HEAD:<path>` 的位元組把 CR LF 換成 LF 後計算；這是本 record 的參考值，不是凍結清單的值，凍結清單的值由 `freeze.py` 在凍結時重算）：

| 檔案 | 規則 T SHA-256 |
| --- | --- |
| `experiments/e1_lite/freeze.py` | `dc11104715f6586e9b3c78710bb6e8f68e4a8d75f9c838bddfb27be23e370a0b` |
| `experiments/e1_lite/geometry.py` | `33eb6002fbec40c7d073e1cc2b5fe3c2ea0c7ca07f4e29bdd802f130a00d3c66` |
| `experiments/e1_lite/holdout_eval.py` | `3504e167a9ade3dca57ff57666c0608803966f73d4dc276a7034f7fd6b88c75d` |
| `experiments/e1_lite/metrics.py` | `358d29f5cdbf8e230113ee1896ca9f2000f359e6cab757ebf2246903ae227bed` |
| `experiments/e1_lite/run_e1.py` | `14670f81f7176d80feb71ba60b2b8a2af741c68e0ccd34611e53b524d0cbb043` |
| `src/moto_copilot/contracts/__init__.py` | `bf29823149165a35f99190e442ff80007f0c94432f4bfc31ee3826ae4ff77d13` |
| `src/moto_copilot/contracts/freeze_manifest.py` | `914ede1f0ccb98cdc3b3b8c76f6e41822687cc6dc32b062f9f5a75ee41ea6014` |
| `src/moto_copilot/contracts/schemas.py` | `19064b00ae69d60c16c59c6342685894bb04924a8bf0f34e82d3ee9fcec39f76` |
| `src/moto_copilot/contracts/validate.py` | `342dcea4623cb604df9a3a4cad405c1d3399ec98c7d1a8eb4718454565ce5d91` |
| `src/moto_copilot/ingest/__init__.py` | `dcdb1b760248ea576098706c259af9b2940239ad61792a0e4dc42b8ec3dab392` |
| `src/moto_copilot/ingest/__main__.py` | `6836ca235e00743682cadc187baa2553b94311aeeb0c6298f582ee0ab9f1315f` |
| `src/moto_copilot/ingest/geometry.py` | `aec58f1fb67c6202b58ab0a9b1831f6c9ea0de54cc38bde7474d9507b766b130` |
| `src/moto_copilot/ingest/gpx.py` | `fb8b680644ce918b2a663f85abf1f0c613b1310f96dd4ca0b1bfb5db314d0012` |
| `src/moto_copilot/ingest/segments.py` | `6f2395a723ed3f0b702819cf469219224f623488f5f3559cb8a428cba924b397` |
| `src/moto_copilot/pace/__init__.py` | `3a885989dc480f25ad4247ae31bc5b63054660eb3dd4684d86b51d9534300839` |
| `src/moto_copilot/pace/table.py` | `5f9952466be7c82b8088ba33855fcf1311aab3441d85d1779a110b2ccabba4dd` |

**分析計畫 `experiments/e1_lite/ANALYSIS_PLAN.md` 不在 FM-6 範圍內**（FM-6 只取 `.py`）。它由另一條綁定進入凍結清單：`analysis_plans.e1`（`plan_id`、`path`、規則 T `sha256`；FM-3），路徑語法 FG-7，核對 FM-8 第 (5) 項，`plan_id` 宣告 CL-E1-12／CL-E1-14。凍結之後改它，效果與改 FM-6 的檔案相同：E1 的核對停止。它最後一次修改是 `17809df`（2026-11-18），規則 T 值本 DA 重算為 `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`，等於 CL-E1-1。

### 1.3 FM-6 範圍的變更

- `git diff --name-status 0652dab..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments/e1_lite`：**空**。
- `git diff --name-status 0749a9d..HEAD`（#23 E1-7 最後的受審 subject 起）同一組路徑：**空**。
- `git diff --quiet HEAD -- src experiments`：exit 0（工作目錄與 HEAD 相同）。
- `experiments/freeze/` 不存在。

所以 SPEC-E1 七張 Ticket 結案之後，包括 SPEC-RTE 的全部工作與 `ui0-primary-color-theme` 的四個 commits，FM-6 的 16 個檔與計畫檔都沒有被修改。`ui0-primary-color-theme` 上的已完成成果（主色修正 `54aa0c3`、UI Delta Gate PASS `c92cfac`）都在 FM-6 之外，不影響凍結；它們是 HEAD 的一部分，之後的凍結 branch 由 HEAD（或含 W-PREP 的後繼 commit）分出，不遺漏它們。

### 1.4 G-1～G-13 的現況（依 acceptor 2026-11-20 的裁決更新）

| # | 條件 | 現況 | 還缺什麼 | Required authority |
| --- | --- | --- | --- | --- |
| G-1 | E1-1～E1-7 結案、SIA closure、DA phase acceptance | **已達成**（`decision-20261119-spec-e1-phase-acceptance.md`） | — | — |
| G-2 | `E1-AP-v1` 寫定並以 commit 記錄日期 | **已達成**（`17809df`，2026-11-18，規則 T `1465dbee…a79cf`） | 只有 Q-1 選 B（產生排除規則）時才需要新版本（第 3 節） | DA（若需要新版本） |
| G-3 | 凍結清單格式與核對（E1-2）、凍結腳本（E1-3） | **已達成（合成範圍）** | — | — |
| G-4 | 行程對照表的角色＝CR-01 §13 的套用結果（16／4／1），保留清單雜湊＝`17c33336…8c02` | acceptor 已確認**維持預定分配**；**實際核對 NOT RUN**，不得記為 PASS | 工具 R0 不存在（W-PREP）；RB-7 授權 (a) | acceptor（RB-7）；Executor（W-PREP） |
| G-5 | AQ-1 資料範圍檢查 | acceptor 已決定**執行**；**NOT RUN** | 操作定義不在 repo（Q-1）；工具不存在（W-PREP）；授權 (b) | **acceptor**（Q-1、RB-7） |
| G-6 | AQ-2 被排除的 1 趟 | **已決定：維持排除**；不擋凍結 | R0 核對它在凍結所用的對照表中角色既不是 `pace` 也不是 `holdout`（第 4 節 S2 M2） | — |
| G-7 | G-REG（停等寬放的回歸檢查），在建立研究用配速表之前 | acceptor 已把它排進順序；**NOT RUN**。本 record 第 5.2 節寫定它的計算與判定 | 工具不存在（W-PREP）；授權 (b) | acceptor（RB-7）；Executor（W-PREP） |
| G-8 | 以凍結的 `ingest_version`（`ingest-b1-1`）重建配速行程的衍生路段表 | **BLOCKED**；工具存在（`python -m moto_copilot.ingest`） | 授權 (a)；R0 PASS 在先 | acceptor（RB-7） |
| G-9 | 以 E1-3 建立 `research-01` | **BLOCKED**；工具存在（`freeze.py`） | 授權 (c)；G-8、G-REG 在先 | acceptor |
| G-10 | 地標檔 | **已決定：`landmarks: null`**（`freeze.py --no-landmarks`）。不讀 `data/private/cr01/routing_c1_candidates.json`、不讀地名查詢快取、不送出網路請求。結果：路線引擎欄位全部記為「未比較：地標座標沒有在凍結時提供」（`run_e1.py` 的 `ENGINE_LANDMARKS_NULL`），照實報告 | — | — |
| G-11 | 真實凍結清單放進 `experiments/freeze/` 並 commit | **BLOCKED** | 授權 (c)、(d)。A-6 已決定：研究用配速表不進 git；公開版衍生路段表維持 A-6 的預設（不進 git） | acceptor（RB-7、RB-7(3)）；commit 依 SA-1 |
| G-12 | 凍結 commit 對外可查 | 本機 commit 即滿足 AB-11 的紀錄要求；push 不在本次範圍（RB-1） | — | acceptor（RB-1，若要公開） |
| G-13 | 解封的前提：封存資料的 E2 部分（IS-6） | **未 ready**；**不是 12/5 凍結的條件** | G-E2 derivation | DA（G-E2）或 acceptor |

phase acceptance §8 的 acceptor 動作清單，依 2026-11-20 的裁決：第 1 項（AQ-1）已決定，待 Q-1；第 2 項（AQ-2）已決定；第 3 項（地標）已決定；第 4～6 項變成第 6 節的授權 (a)～(d)；**第 7 項（R2-23-01）已決定不進行**，`run_e1.py` 不修改，FM-6 不因此變動；第 8 項見第 7 節 B-7；第 9 項（push）不在本次範圍。

## 2. 問題

在不重新設計 SPEC-E1 的前提下：(1) 核對 FM-6 範圍是否仍完整；(2) 依 acceptor 的裁決，對 E1-AP-v1 的影響；(3) 確認或更正 G-REG → AQ-1 → 16／4／1 → 配速表 → 凍結清單的順序與每一步的條件；(4) 定義 G-REG 與 AQ-1 的檢查並判定是否需要新工具、其 lane 與契約；(5) 整理逐路徑的最小 RB-7 授權清單；(6) 12/5 仍未解決的阻擋；(7) 準備工作與真實凍結的 lane 與 assurance；(8) 授權成立後最短的真實凍結步驟。

## 3. 對分析計畫 `E1-AP-v1` 的影響

**D-1：`E1-AP-v1` 不改版；凍結使用 `E1-AP-v1`。** 只有一個條件會改變這一點：acceptor 對 Q-1 選 B（或選 C 而其內容會排除資料），而且檢查實際產生排除規則。

1. **AQ-1 執行本身不需要新版本。** AP-13 只在「讀取保留行程之前必須修改」時要求新版本；AP-1 寫的是「不設任何適用範圍的排除規則」。只報告、不排除的檢查（Q-1 選 A）不改變 AP-1 的任何字，也不改變任何計算。計畫第 0 節 AQ-1 列寫的「acceptor 若要執行並據此排除資料……計畫改為新版本」正是這個條件：**只有在據此排除資料時**才改版。
2. **AQ-1 產生排除規則時（Q-1 選 B）**：排除規則必須完整寫定後才執行檢查（不得看了配速行程的結果再決定要不要排除哪一種路段而不留紀錄），並在凍結之前由 DA 以 decision record 發布 `E1-AP-v2`（AP-13；`plan_id:` 宣告恰好一次，CL-E1-12、CL-E1-14；路徑依 FG-7；TI-E1-AP7、TI-E1-AP8 一併改寫），凍結清單指向 `E1-AP-v2`。排除路段還需要決定由哪個程式在建立研究用配速表之前過濾，這很可能修改 FM-6 範圍內的程式或 SPEC-E1 的 DD-E1-5，屬 DA 之後的 derivation，不是本 record 現在能決定的。**現在無法只依公開資訊寫出這個新版本**：規則的內容在 acceptor 手上（Q-1）。
3. **AQ-3 `landmarks: null` 與計畫一致，不需要改版。** RE-1 是「只用公開地標」的限制，並說座標需要 RB-7 的路徑授權或網路請求的指示；SPEC-E1 G-10 明列「acceptor 也可以決定不提供地標檔（`landmarks: null`），此時路線引擎欄位全部記為未比較……照實報告」。計畫第 0 節 AQ-3 列寫的是名稱範圍（不納入 C1 候選）與「記在凍結清單」，`landmarks: null` 兩者都滿足：沒有納入 C1 候選，凍結清單的 `landmarks` 是 `null`（FM-3 允許）。程式已具備：`freeze.py --no-landmarks`（寫出 `landmarks: null`）、`holdout_eval.py` 與 `run_e1.py` 的 `_landmarks` 在 `null` 時只接受明確的「沒有地標檔」、`report` 以 `ENGINE_LANDMARKS_NULL` 記錄未比較的原因。RE-8 與 AP-12 要求列出未比較的趟數與原因，這正是 `null` 時的輸出。
4. **計畫第 0 節「現況：三項都待 acceptor」不需要改。** 它是寫定日的現況陳述，不是計畫的條件；三項裁決記在本 record，`landmarks: null` 另由凍結清單記錄。為了更新現況而改版，會改變 CL-E1-1 記錄的雜湊、觸發 TI-E1-AP7／AP8 的改寫，沒有任何計畫內容上的必要（AP-13「若必須修改」不成立）。最後的報告以本 record 的 ID 引用三項裁決即可（G-DOC）。
5. **誰改版。** 若之後需要 `E1-AP-v2`，依 AP-13 由 DA 以 decision record 寫明理由與內容，再由 Executor 以 Lightweight work item 轉寫（同 E1-1 的作法：只轉寫，不新增內容）。本 record 不修改計畫，也不授權任何人現在修改它。

## 4. 執行順序與檢查條件（D-2：更正）

**更正的理由。** acceptor 列出的順序把 16／4／1 的核對放在 G-REG 與 AQ-1 之後。G-REG 與 AQ-1 的輸入是配速行程的衍生列，而那些列由 `ingest` 依行程對照表的 `trip_role = pace` 選擇要開啟的 GPX（`select_pace_trips`）。對照表是否已依 CR-01 §13 更新，repo 內無法得知（SPEC-E1 G-4；`designate_holdout.py` 只寫出另一份指定檔，不修改對照表）。CR-01 §13 的套用把 Spike 時的保留行程改為配速行程，並把 4 趟 Spike 時的配速行程改為保留行程。若對照表仍是舊角色，`ingest` 會把新的保留行程當作配速行程開啟，這違反 RB-7(2)，而且無法補救。所以**角色核對必須是第一步，在任何 GPX 被開啟之前**；凍結之後再以 `freeze.py` 的輸出與凍結清單核對一次。G-8 的重建是 G-REG 與 AQ-1 的輸入，原清單沒有列出，補在 R0 之後。研究用配速表與凍結清單是 `freeze.py` 的同一個指令（DD-E1-5：先寫公開版衍生路段表，再寫 `research-01`，最後寫凍結清單），不分成兩步。

G-REG 與 AQ-1 都只讀重建產生的衍生路段表，**不開啟任何 GPX**。整個凍結路徑中只有 S2 會開啟 GPX，而且只開啟 16 趟配速行程。

| 步驟 | 輸入 | 工具 | 通過／停止條件 | 印出或保留的內容與揭露控制 | 不得發生 |
| --- | --- | --- | --- | --- | --- |
| **S0 前置** | repo 狀態 | `git`、`pytest` | W-PREP 已 commit 並 audit closure；授權 (a)～(d) 與 Q-1 的答覆原文記入 W-FREEZE worklog；`git status --porcelain -- src experiments tests` 為空；pytest 全數通過；FM-6 的檔案清單等於第 1.2 節的 16 個、`git diff --quiet c92cfac -- <FM-6 路徑> experiments/e1_lite/ANALYSIS_PLAN.md` exit 0（或差異已由 DA 記錄）；`data/private/e1_freeze` 與 `experiments/freeze` 都不存在。任一不成立就停止 | HEAD SHA、pytest 計數記入 worklog | 在 `main` 上 commit；在工作目錄有未提交修改時凍結 |
| **S1 R0：16／4／1 與保留清單雜湊（G-4、G-6）** | 行程對照表 `data/private/m1b/trip_manifest.json`；保留行程指定檔 `data/private/cr01/holdout_designation.json` | **不存在**：W-PREP 的 `prefreeze_checks.py roles`（第 5.1 節） | 第 5.1 節 D1～D3、M1～M4 全部 OK 才是 PASS（exit 0）。FAIL：停止；只有 M2 失敗而其他都 OK 時，可依授權 (a′) 建立對齊的對照表並重跑 S1；其他失敗一律停止並回報 acceptor | 只印計數（對照表項目數、pace、holdout、其他角色、`provisional` 數）、`k`、由對照表算出的保留清單雜湊、兩個輸入檔的規則 B SHA-256、各檢查代碼的 OK／FAIL、判定。不印 `trip_id`、檔名、路徑、日期 | 開啟、列出或 stat `data/bmw/` 的任何東西；執行 `designate_holdout.py`（它會讀每個可選行程 GPX 的開頭，包含保留行程） |
| **S2 G-8：重建配速行程的衍生路段表** | S1 通過的對照表；`data/bmw/` 中該對照表 `trip_role = pace` 的 16 個檔 | **存在**：`python -m moto_copilot.ingest --gpx-dir data/bmw --out data/private/e1_freeze/rebuild --manifest <S1 的對照表>`（CL-B1-3、CL-B1-11 的開檔前檢查） | exit 0；摘要行為 `pace trips: 16`、`non-pace entries not opened: 5`、`ingest ingest-b1-1`；三行 contract check 都是 `OK`；沒有 `refused:`。任一不成立就停止 | 標準輸出整個導向版控外的 `data/private/e1_freeze/logs/ingest_stdout.txt`（它的逐趟表格含 `trip_id` 與每趟的長度與計數）；agent 只以 `grep -E` 取摘要行、contract check 行、`NOTE:` 行，`refused:` 只計數不顯示內容。輸出 `derived_segments_private.json`、`ingest_report.json` 留在 `data/private/e1_freeze/rebuild/` | 省略 `--manifest`（預設會讀 `<out>/trip_manifest.json`）；使用 `--trips`；開啟保留行程或被排除行程的檔案（ingest 依 CL-B1-11 不開啟、不 stat 它們） |
| **S3 G-REG（G-7）** | S2 的 `derived_segments_private.json`；S1 的對照表 | **不存在**：`prefreeze_checks.py greg`（第 5.2 節） | PASS（exit 0）才繼續。FAIL（exit 3）或 INCONCLUSIVE（exit 4）：停止建立研究用配速表，route 至 DA；之後的處置見第 5.2 節第 5 項 | 只印標籤、趟數、計入的折數、平均帶符號誤差（小數一位）、門檻、判定、輸入檔的規則 B SHA-256 | 開啟任何 GPX；寫出任何檔案；印出逐折或逐趟的值；改用保留行程；更換模型 |
| **S4 AQ-1（G-5）** | 同 S3 | **不存在**：Q-1 選 A 時為 `prefreeze_checks.py scope`（第 5.3 節）；選 B／C 時待 DA 的後續 derivation | 選 A：完成即可（只報告，不影響凍結）。選 B／C：在 DA 的 derivation 完成前停止，不進入 S5 | 選 A：只印各類別的彙總（第 5.3 節）。少於 3 趟的格只有計數 | 開啟任何 GPX；看了結果之後才決定排除規則 |
| **S5 研究用配速表＋凍結清單（G-9、G-11）** | S2 的 `derived_segments_private.json`；S1 的對照表；`experiments/e1_lite/ANALYSIS_PLAN.md`；FM-6 的 16 個檔 | **存在**：`experiments/e1_lite/freeze.py`（E1-3），固定參數見第 9 節 | exit 0；印出 `pace trips: 16`、`holdout trips: 4` 與三個 SHA-256。`refused:` 表示沒有寫出任何檔；`refused after writing:` 或 `failed` 的處置見第 9 節第 6 步的註解 | `freeze.py` 依設計只印趟數與 SHA-256。兩張表寫到 `data/private/e1_freeze/frozen/`（版控外；A-6）；凍結清單寫到 `experiments/freeze/FM-<YYYYMMDD>-01.json` | `--landmarks`（AQ-3 已決定 null）；`--data-origin synthetic`；覆寫任何既有檔；在凍結前後修改 FM-6 檔或計畫檔 |
| **S6 凍結後核對** | S5 的凍結清單與 `frozen/` | **存在**：`freeze_manifest.read_manifest`、`verify_freeze`（E1-2），以第 9 節的短程式呼叫 | 凍結清單 `holdout.count = 4`、`holdout.list_sha256 = 17c33336…8c02`、`landmarks = null`、`data_origin = real`、`analysis_plans.e1 = {E1-AP-v1, experiments/e1_lite/ANALYSIS_PLAN.md, 1465dbee…a79cf}`、`code.files` 恰為第 1.2 節的 16 個鍵、`research_pace.min_segments = 30`、`method = median_unweighted`、`route_snapshots = []`；`verify_freeze` 通過。任一不成立：不 commit，依 SPEC-E1「取代與作廢」由 DA 決定（凍結清單已寫出，不修改、不刪除） | 只印 OK／不符的項目名稱與凍結清單的規則 T SHA-256 | 開啟任何 GPX；執行 `run_e1.py` 或 `holdout_eval.py` 的任何子命令 |
| **S7 Commit（G-11）** | 凍結清單、W-FREEZE worklog | `git` | 暫存清單只有這兩個檔；不含 `.env`、`*.gpx`、`*.fit`、`data/` 開頭的路徑；`git ls-files` 同樣不含 | commit 在 topic branch（SA-1） | push、PR、merge（RB-1）；把 `research-01.json`、`derived-public-01.json` 或任何 `data/` 檔加入 git |
| **S8 Lightweight independent audit** | 凍結 commit、W-FREEZE worklog、本 record | Bindings 第 3.3、3.7 節的 `primary_reviewer` | R1 PASS 即 closure；blocking finding 依治理 §4.4。修正若需要新的凍結清單，只能在讀取任何保留行程之前依「取代與作廢」 | audit record 自寫 | 審查者讀取 `data/`（未經授權）；以 audit 為由修改凍結清單 |

保留行程在整個流程中**從不被開啟**：S1 只讀兩個 JSON；S2 只開啟 `trip_role = pace` 的 16 個檔；S3～S6 不開啟任何 GPX。凍結之後的全部步驟（`pace-geometry`、`report`、`holdout_eval.py`、路線請求）屬 W-E1-RUN，保留給 acceptor，不在本流程內。

## 5. G-REG、AQ-1 與 R0 的定義，以及工具的契約

### 5.0 是否需要新工具、lane 與位置（D-3）

- **需要新工具。** 既有的 `data_sb2_stop_allowance.py` 是 2026-11-15 的試算：它在當時的 `ingest` 之上**模擬**假停留的修正（`segment_stops`、`check_stops_match`），經 `data_common.load_pace_points` 直接開啟 GPX，並把結果寫進 `data/private/cr01/`。`ingest` 修正之後（SPEC-B1；`ingest-b1-1`），回歸檢查應以「實作後的程式」執行（SPEC-RESOLUTION-001 §1.3、§1.6），不能再用模擬。`data_c2_loo.py` 是移動時間的技術檢查，不是 G-REG。R0 與 AQ-1 都沒有任何既有工具；`freeze.py` 依其說明明確不核對角色與真實清單雜湊（「both belong to SPEC-E1 G-4」）。**`experiments/cr01_checks/` 的任何腳本都不在凍結流程中執行。**
- **Lane：Lightweight。** 一個 execution unit（一個模組、一個測試檔）能完成；契約完全由已接受的基線錨定：R0 由 CR-01 §13、SPEC-E1 G-4、FM-5、AP-1；G-REG 由 SPEC-RESOLUTION-001 §1.2、§1.6 與 `pace.loo_folds`（CL-B1-4 第 6 項）；AQ-1 選 A 時由 acceptor 對 Q-1 的採用。沒有建立其他工作將依賴的產品行為、介面、invariant 或 gate 的新基線（治理 §3.6-A，不是 §3.6-B）；不分解成多個 execution units（不是 §3.6-C）。
- **Work item W-PREP。** 新增 `experiments/e1_prep/prefreeze_checks.py`（四個子命令：`roles`、`greg`、`scope`、`align-roles`）與 `tests/test_e1_prefreeze_checks.py`；worklog `docs/governance/records/worklog/20261120-e1-freeze-prep.md`。
- **位置不在 FM-6 範圍內**：放在 `experiments/e1_lite/` 會使它進入凍結清單的程式指紋，之後任何修正都會使 E1 的核對停止；它是凍結前的檢查，不是 E1 所核對的程式。也不放在 `experiments/cr01_checks/`：那些腳本把私有路徑寫成常數，並在匯入時讀資料。W-PREP 的所有路徑都由命令列參數給定，沒有任何指向 `data/` 的常數或預設值。

### 5.1 R0：16／4／1 與保留清單雜湊（`roles`）

**計算與判定。** 輸入兩個檔：行程對照表（以 `--trip-manifest` 給定）與保留行程指定檔（以 `--designation` 給定）。每個檔以 `"rb"` 開啟、讀一次，以 `freeze_manifest.parse_strict_json` 解析。除了這兩個檔，不開啟、不列出、不 stat 任何路徑。

- **形狀**：對照表是物件，有鍵 `trips`，其值是物件的陣列；每項的 `trip_id`、`trip_role`、`inventory_status` 是非空字串（`role_status` 可有可無）。指定檔是物件，鍵集合恰為 `rule`、`k`、`holdout`、`pace`、`excluded_pending_ruling`、`holdout_sha256`（`designate_holdout.py` 寫出的六個鍵）；三個清單是字串陣列，`k` 是整數。不合格：exit 2（refused），不作任何判定。
- **D1**：`rule` 等於 `freeze_manifest.HOLDOUT_RULE`（`CR-01 §13 (frozen 2026-11-15)`）。
- **D2**：`k = 4`；`holdout` 4 項、`pace` 16 項、`excluded_pending_ruling` 1 項；各清單沒有重複；三個集合兩兩不相交。
- **D3**：`freeze_manifest.holdout_list_sha256(holdout)` ＝ 指定檔的 `holdout_sha256` ＝ `17c33336b06b2fb114b48ae726f1416b6d4c97076776698dddf76689c5c18c02`（`designate_holdout.py` 的算法：排序後以 `,` 相接、UTF-8、SHA-256；與 FM-5 相同，SE1-AC4）。
- **M1**：對照表的 `trip_id` 沒有重複，集合等於三個清單的聯集（21 趟）。
- **M2**：對照表中 `trip_role = "pace"` 的集合等於 `pace`；`trip_role = "holdout"` 的集合等於 `holdout`；被排除那一趟的 `trip_role` 既不是 `pace` 也不是 `holdout`。依據：AP-1（被排除的 1 趟不進任何計算）與 FM-5（凍結清單的 `list_sha256` 由對照表中 `holdout` 的項目計算，必須等於 `17c33336…`；`freeze.py` 的 `_trip_roles` 正是這樣計算）。被排除那一趟若仍標為 `holdout`，凍結清單會記錄 5 趟與錯誤的雜湊；若標為 `pace`，它會被重建並進入配速表。
- **M3**：`pace` 與 `holdout` 的 20 趟 `inventory_status = "included"`；被排除那一趟不是 `"included"`（CR-01 §13 第 1 條；`designate_holdout.py` 的 `eligible`）。
- **M4**：以對照表中 `trip_role = "holdout"` 的項目重算 `holdout_list_sha256`，等於 `17c33336…`（與 `freeze.py` 相同的來源，冗餘但直接對應凍結清單的值）。
- **`role_status`**：只回報 `pace` 與 `holdout` 項目中 `role_status = "provisional"` 的趟數，不作判定。依據：acceptor 2026-11-20 已決定「16／4／1 維持預定分配」，這就是 C-19-3 所需的角色確認；R0 核對的是檔案是否與這個分配一致。
- **判定**：全部 OK 為 PASS（exit 0），任一 FAIL 為 FAIL（exit 3）。全部檢查都執行並各自回報代碼。

**輸出**（標準輸出，只有下列各行）：標籤 `R0 trip role check (SPEC-E1 G-4); metadata only; not an E1 Lite result`；`manifest entries`、`pace`、`holdout`、`other role`、`provisional role_status` 的計數；`k`；對照表算出的保留清單雜湊；兩個輸入檔的規則 B SHA-256（`freeze_manifest.rule_b_sha256`）；D1～D3、M1～M4 各一行 `OK`／`FAIL`；`verdict: PASS`／`FAIL`。錯誤訊息只寫規則，不重複任何值、`trip_id`、檔名或路徑。

### 5.2 G-REG：停等寬放的回歸檢查（`greg`）

**來源。** `DESIGN.md` §6.1 與 SPEC-RESOLUTION-001 §1.6 末段：「回歸檢查（只用配速行程，實作後執行一次）：記錄範圍內騎乘時間誤差的留一趟平均帶符號誤差在 ±10% 之內。試算是 −3.7%；這個門檻訂於試算之後，不是獨立的檢查。沒通過時可以用配速行程檢查實作是否有誤，結果照實寫入限制；不得因此改用保留行程，也不得更換模型而不留紀錄。」模型是已裁決的 M2（每個類別一個 `stop_ratio`，§1.3），留一趟程序是 §1.2（每一折重算分級門檻；算不出配速的折不計入）。這個程序在產品中已實作為 `pace.loo_folds`，它也是 `margin_coeff` 的依據（`build_pace_table`）。

**計算。**
1. 輸入：重建的私有版衍生路段表（`--derived`，`ingest` 寫出的 `derived_segments_private.json`：恰有鍵 `derived_segments` 的物件，值是非空的物件陣列）與行程對照表（`--trip-manifest`，只讀 `trip_id`、`trip_role`）。都以 `"rb"` 讀一次、`parse_strict_json` 解析。
2. 計算之前的檢查（任一不成立：exit 2，沒有任何結果輸出）：每一列 `trip_role = "pace"`；列的 `trip_id` 集合等於對照表的 `pace` 集合，且為 16 趟；契約 1 私有版、`to_public` 之後的公開版、成對驗證都沒有違反；全部列只有一個 `ingest_version`，且等於 `IngestParams().ingest_version`。這些條件與 `freeze.py` 的 `_check_rows` 相同，使 G-REG 檢查的正是之後建立研究用配速表的同一組列。
3. `public = to_public(private)`；`folds = pace.loo_folds(public, sorted(pace_ids), min_segments=30)`。`min_segments` 固定為 30（AP-4；不是參數）。
4. 對每個 `counted` 的折，`r_i` 是 `loo_folds` 的值（實際 ÷ 預測 − 1，騎乘時間＝`moving_time_s`＋`short_stop_time_s`，預測＝Σ `length_m` ÷ `speed(c)` ×（1＋`stop_ratio(c)`））。帶符號誤差 `e_i = 1 ÷ (1 + r_i) − 1`，即（預測 − 實際）÷ 實際，與試算及 AP-6 的定義相同。平均帶符號誤差 `m = 100 × fmean(e_i)`。
5. **判定**：計入的折少於 3：INCONCLUSIVE（exit 4；依 AP-9 的小樣本規則，不下結論）。否則以未捨入的 `m` 判定：`−10 ≤ m ≤ 10` 為 PASS（exit 0；「在 ±10% 之內」含端點），其餘為 FAIL（exit 3）。**FAIL 或 INCONCLUSIVE 時**：不建立研究用配速表（停在 S3），route 至 DA。DA 依 §1.6 決定是否需要以配速行程檢查實作；若需要讀取超出授權 (a)、(b) 的私有內容（例如逐趟的值），另向 acceptor 請求授權。查明沒有實作錯誤時，DA 以 decision record 記錄並把結果寫入限制（G-DOC），之後才可繼續 S4、S5；查到實作錯誤時，修正屬 FM-6 範圍內的變更，必須在凍結之前完成並依該程式的 lane 與 audit 處理。更換模型是 contract change（acceptor）。
6. **輸出**（只有下列各行）：標籤 `G-REG stop-allowance regression check (SPEC-RESOLUTION-001 §1.6) on pace trips only; not an E1 Lite result; the ±10% limit was set after the 2026-11-15 trial and is not an independent check`；`trips`、`counted folds`；`mean signed ride-time error: <±x.x>%`（小數一位、帶正負號）；`limit: ±10%`；`verdict`；輸入檔的規則 B SHA-256。不印逐折或逐趟的值、MAPE、分級門檻、配速、`margin_coeff`。不寫出任何檔案。

### 5.3 AQ-1：資料範圍檢查（`scope`；只在 Q-1 選 A 時執行）

**repo 文字能還原的部分。** `DESIGN.md` §6.2：「正式 E1 Lite 之前的資料範圍檢查（2026-11-14 使用者指示，尚未執行）：只用配速行程，檢查高速的直路路段是否屬於山路旅遊配速的適用範圍。若要排除資料，必須用一致、可重現的資料品質與適用範圍規則，並在看到任何 `holdout` 的誤差之前定案；不得依 `holdout` 的誤差挑選樣本。CR-01 改為整趟評估之後，平直路段回到評估範圍；檢查 C2 已經用配速行程分開量過低曲率路段的誤差。」相關背景：`DESIGN.md` §13 R16（「路段只依曲率分級，分不出快速道路與一般直路……直路類別混入高速行程，套到一般直路可能偏快」）、R25 與 CR-01 §8、§12（道路等級特徵維持不做；要用它處理低曲率類別的誤差需要另行裁決）。

**不能還原的部分。** 「高速的直路路段」的判定條件（類別、速度門檻或道路等級）、「屬於適用範圍」的判準、結果是否可以產生排除規則、排除的單位（路段或整趟）。repo 中沒有任何文字寫出這些內容（本 DA 以 `DESIGN.md`、`docs/`、`experiments/`、`src/` 的搜尋確認，見第 13 節）。依派工限制，本 record 不自行補出它們；改列為 acceptor 問題 Q-1（第 5.4 節）。

**選項 A 的契約（DA 提案，不是 2026-11-14 指示的原文內容；只在 acceptor 採用時執行）。** 描述性、只報告，不產生任何排除規則，不改變任何計算：
1. 輸入與計算前的檢查同第 5.2 節第 1、2 項。
2. `timed = pace.timed_rows(public, trip_ids)`；`(c1, c2) = pace.tercile_thresholds([r["curvature_deg_per_km"] for r in timed])`（與研究用配速表的 `category_scheme` 相同）；每列以 `pace.classify` 分到 C1／C2／C3。
3. 每個類別：路段數；至少有一個路段的趟數；長度占全部可計時長度的百分比（小數一位）；移動速度 `length_m ÷ moving_time_s × 3.6`（km/h）的中位數（`statistics.median`）與第一、第三四分位數（`statistics.quantiles(values, n=4, method="inclusive")` 的第 1、3 個值），小數一位。趟數少於 3 或路段數少於 2 的類別只印路段數與趟數。
4. 輸出：標籤 `AQ-1 data-range check, option A of decision-20261120-e1-freeze-preparation: descriptive, report-only, produces no exclusion rule; not an E1 Lite result`；`category_scheme`；每類別一行。不寫出任何檔案。結果由 W-FREEZE worklog 記錄（依授權 (d)），並由 G-DOC 寫入 `DESIGN.md` 的限制；AP-1 不變。

### 5.4 Q-1：給 acceptor 的問題（AQ-1 的內容）

> **Q-1**：2026-11-14 的資料範圍檢查，repo 內只寫到「只用配速行程，檢查高速的直路路段是否屬於山路旅遊配速的適用範圍；若要排除資料，規則須一致、可重現，並在看到任何 holdout 誤差之前定案」，沒有寫判定條件、判準，也沒有寫結果是否可以排除資料。請選一項：
> - **A**（DA 建議）：採用第 5.3 節的描述性、只報告版本。不產生排除規則；`E1-AP-v1` 不改版；凍結時程不受影響。
> - **B**：檢查可以產生排除規則。請提供完整的條件（何謂高速直路、數值門檻、排除的單位是路段或整趟）。DA 收到後另作 derivation；`E1-AP-v1` 要在凍結前改版為 `E1-AP-v2`，很可能還要修改 FM-6 範圍內的程式，12/5 有風險。
> - **C**：提供 2026-11-14 指示的原始定義（若在 repo 外有紀錄）。DA 依內容判定按 A 或 B 處理。

建議 A 的理由：AP-1（已寫定的「整趟評估，平直路段在範圍內」）與 CR-01 §12、R25 都指向不排除；E1 已依 AP-6 分開報告 C1；排除需要道路等級以外的另一套分類，屬 acceptor 另行裁決的事項；A 不改變任何計算與凍結內容。這只是建議，不是本 record 的裁決。

### 5.5 `align-roles`（只在授權 (a′) 成立時執行）

S1 只有 M2 失敗、其他檢查都 OK 時使用。輸入同 `roles`，另加 `--out <新檔>`。以 `"xb"`（不存在才建立）寫出一個新的對照表：與輸入的物件結構、項目順序、每項的全部欄位相同，只把 `trip_role` 改為：`pace` 清單中的趟 → `"pace"`，`holdout` 清單中的趟 → `"holdout"`，被排除的那一趟 → `"excluded"`；其他欄位（含 `source_file`、`route_id`、`inventory_status`、`role_status`）不變。UTF-8、只用 LF，`json.dumps(..., ensure_ascii=False, indent=2)` 加結尾換行。D1～D3 或 M1 不成立、`--out` 已存在或其目錄不存在時拒絕，不寫出任何東西。只印計數與新檔的規則 B SHA-256。寫出後必須以新檔重跑 S1 並 PASS；之後 S2～S5 與凍結之後的全部步驟（W-E1-RUN）都使用這個新檔。`"excluded"` 這個值不進契約 1（被排除的行程不產生列），`ingest`、`freeze.py`、`holdout_eval.py` 都只依 `pace`／`holdout` 判斷，其他字串不被開啟（已閱讀原始碼確認）。

### 5.6 W-PREP 的完整契約（Executor，Lightweight）

| 項目 | 內容 |
| --- | --- |
| Contract reference | acceptor 2026-11-20 的指示（第 0 節，第 5 項「所有不依賴私有資料的準備工作直接完成」）＋本 record 第 5 節 |
| 範圍 | 新增 `experiments/e1_prep/prefreeze_checks.py`（`roles`、`greg`、`scope`、`align-roles`，依第 5.1～5.3、5.5 節）、`tests/test_e1_prefreeze_checks.py`、worklog。CLI 以 `PYTHONPATH=src` 執行。只匯入標準函式庫、`moto_copilot.contracts`（`freeze_manifest` 的 `parse_strict_json`、`holdout_list_sha256`、`rule_b_sha256`、`HOLDOUT_RULE`；`validate_derived_segments`、`validate_public_private_pair`）、`moto_copilot.ingest.segments`（`IngestParams`、`to_public`）、`moto_copilot.pace.table`（`timed_rows`、`tercile_thresholds`、`classify`、`category_scheme`、`loo_folds`）。真實值（`17c33336…`、16／4／1、`k = 4`、`min_segments = 30`、±10、計入折數下限 3）是模組常數，CLI 沒有改變它們的選項；核心函式以關鍵字參數接受預期值，只供測試使用合成值。argparse 的錯誤訊息不重複輸入的值（同 `freeze.py` 的 `_SafeArgumentParser` 作法）。exit code：0 PASS／完成、2 拒絕、3 FAIL、4 INCONCLUSIVE |
| AC | (1) `roles`：一組合成的一致輸入 PASS；D1、D2（`k`、各清單趟數、重複、交集）、D3（指定檔雜湊不符；與預期值不符）、M1（缺一趟、多一趟、重複）、M2（被排除那一趟是 `pace`；是 `holdout`；一趟 `pace` 標為 `holdout`；一趟 `holdout` 標為 `pace`）、M3 各至少一例 FAIL，且只有該代碼 FAIL。(2) `roles` 只開啟兩個給定的路徑：以替換 `open`／`io.open`、`os.listdir`、`os.scandir`、`os.stat`／`os.lstat`、`Path.iterdir` 的計數器證明，沒有其他路徑被開啟、列出或 stat。(3) CLI 的常數等於本 record 記載的值（字串比較）；以合成資料執行 CLI 時因 D3 而 FAIL。測試不得嘗試產生與真實保留清單雜湊相符的代號（SPEC-E1 E-3）。(4) `greg`：在合成的契約 1 列上，`m` 等於以獨立寫法（不呼叫 `loo_folds`）算出的 100 ×（預測 − 實際）÷ 實際 的平均，容許 1e-9；以替身 `loo_folds` 回傳指定的 `r` 時，`m` 恰為 10 與 −10 是 PASS、略大於 10 是 FAIL、計入 2 折是 INCONCLUSIVE、3 折有判定；非 `pace` 列、趟集合不符、兩個 `ingest_version`、與 `IngestParams()` 不同、契約 1 違反、重複鍵或非有限數時 exit 2 且沒有任何結果行。(5) `greg`、`scope`、`roles` 不寫出任何檔案（測試目錄內容不變，替換寫入模式的 `open` 計數為 0）；測試封鎖 socket。(6) 標準輸出白名單：每個子命令只有第 5.1～5.3、5.5 節列出的各行；不含 `[Tt][0-9]{3}` 形的代號、路徑字元以外的檔名、日期或時刻；含標籤中的「not an E1 Lite result」。(7) `scope`：`category_scheme` 等於同一組列以 `build_pace_table` 得到的值；各類別的計數、長度比例、中位數與四分位數等於獨立計算；趟數少於 3 的類別只有計數。(8) `align-roles`：新檔與輸入只差在 `trip_role`，值依第 5.5 節；以新檔執行 `roles` PASS；拒絕的各情形不寫出任何東西；`--out` 已存在時既有位元組不變。(9) AST 檢查：模組不匯入 `read_gpx`、`moto_copilot.ingest.gpx`、`moto_copilot.routing`、`experiments.e1_lite`、`experiments.cr01_checks`、`socket`、`urllib`、`http`，不呼叫 `os.listdir`、`glob`。(10) **合成的程序預演**：在測試的暫存目錄中，以合成 GPX、合成對照表與合成指定檔，依第 9 節的順序執行 `ingest` 的 `main`（帶 `--manifest`）→ `roles`（核心函式，合成預期值）→ `greg` → `scope` → `freeze.freeze(..., data_origin="synthetic", landmarks_path=None, landmarks_basis=None)`（輸出在暫存目錄）→ `read_manifest` 與 `verify_freeze` 通過；被指定為保留與排除的合成 GPX 從未被開啟（計數器）。(11) `git diff --name-only c92cfac..HEAD` 不含 FM-6 的任何檔案、`ANALYSIS_PLAN.md`、`DESIGN.md`、既有測試 |
| 排除 | 以真實資料執行任何子命令；修改 FM-6 範圍內的任何檔案、計畫檔、`DESIGN.md`、`README.md`、既有測試；新增 Q-1 選 B 的排除邏輯；任何網路請求 |
| 證據 | SPEC-E1 第 6.0 節的 E-1～E-7 照樣適用（pytest 完整輸出且全數通過、AC 對照表、合成資料的產生方式、沒有網路、既有測試不改、高風險類別的 self-verification、用語） |
| 高風險類別 | **H-2**（新增會開啟 `data/` 下檔案、並決定輸出內容與寫入位置的程式，判定 3.2 第 1 項）、**H-3**（保留行程隔離的核對、PASS／FAIL 陳述，判定 3.3 第 1、3 項）。H-1、H-4 不涉及（沒有網路、憑證或產品決策關卡）。Lightweight 涉及即須 independent audit（第 8 節） |
| 完成 | Self-verification＋一次 independent audit closure（R1 PASS；有 blocking 時依治理 §4.4）。之後才可以進入 W-FREEZE |

## 6. 最小 RB-7 授權清單（D-4）

**路徑的來源。** 全部取自 repo 內的文字與原始碼常數，本 DA 沒有讀取、列出或搜尋 `data/`：`experiments/cr01_checks/data_common.py` 與 `designate_holdout.py` 的 `MANIFEST = data/private/m1b/trip_manifest.json`、`DESIGNATION = data/private/cr01/holdout_designation.json`、`GPX_DIR = data/bmw`；`ingest/__main__.py` 的 `--gpx-dir data/bmw` 範例。這些檔案目前是否存在、內容是否就是上述程式所寫出的版本，**NOT VERIFIED**；acceptor 授權時若知道另有較新的行程對照表，請直接寫出它的路徑取代 `data/private/m1b/trip_manifest.json`。GPX 的確切檔名只能由對照表得知，所以以規則授權。

**版控外的輸出位置**（全部在 `.gitignore` 的 `data/private/` 之下，本 work item 新建，開始時必須不存在）：`data/private/e1_freeze/rebuild/`（`derived_segments_private.json`、`ingest_report.json`）、`data/private/e1_freeze/frozen/`（`derived-public-01.json`、`research-01.json`）、`data/private/e1_freeze/logs/`（`ingest_stdout.txt`）、（只在 (a′) 時）`data/private/e1_freeze/trip_manifest_e1.json`。版控內只有 `experiments/freeze/FM-<YYYYMMDD>-01.json` 與 W-FREEZE worklog。

各項請 acceptor 分別回覆「授權 (x)」或修改其範圍；任何一項都不因其他項成立而成立。

### (a) RB-7(1) 讀取與重建（S1 R0、S2 G-8）

| # | 確切路徑 | 用途 | 讀取者與方式 | 欄位 | 隱私防護 |
| --- | --- | --- | --- | --- | --- |
| a-1 | `data/private/m1b/trip_manifest.json` | 角色核對；選出要開啟的配速行程；凍結清單的 FM-5 雜湊 | `prefreeze_checks.py roles`／`greg`／`scope`（`"rb"` 讀一次）；`python -m moto_copilot.ingest`（`load_manifest`）；`freeze.py`（`_trip_roles`） | `roles`：`trip_id`、`trip_role`、`inventory_status`、`role_status`；`ingest`：`trip_id`、`source_file`、`trip_role`、`route_id`、`role_status`；`greg`／`scope`／`freeze.py`：`trip_id`、`trip_role` | 唯讀；agent 不以 `cat`、`Read`、`grep` 或任何其他方式開啟；程式只印計數與雜湊 |
| a-2 | `data/private/cr01/holdout_designation.json` | CR-01 §13 套用結果與保留清單雜湊的核對 | 只由 `roles`（與 (a′) 的 `align-roles`）`"rb"` 讀一次 | `rule`、`k`、`holdout`、`pace`、`excluded_pending_ruling`、`holdout_sha256` | 同上；不重跑 `designate_holdout.py` |
| a-3 | `data/bmw/`（目錄本身） | `ingest` 開檔前的名稱核對（CL-B1-11） | 只由 `ingest` 的 `check_pace_entries`：`os.listdir` 取名稱；只對 `pace` 項目呼叫 `GetShortPathNameW` 與 `os.lstat` | 名稱 | agent 不列出這個目錄；非 `pace` 項目所指的檔案不被 stat |
| a-4 | `data/bmw/<source_file>`，限 a-1（或 (a′) 的新檔）中 `trip_role = "pace"` 的 16 項，且只在 S1 PASS 之後 | 重建配速行程的衍生路段表（G-8） | 只由 `ingest` 的 `read_gpx` 唯讀開啟，每檔一次 | 軌跡點 | 4 趟保留行程與 1 趟被排除行程的 GPX **不開啟、不 stat、不雜湊**；輸出只寫到 `data/private/e1_freeze/rebuild/`；標準輸出全部導向 `data/private/e1_freeze/logs/ingest_stdout.txt`，agent 只以 `grep -E '^(ingest |contract check \(|NOTE: )'` 顯示摘要行，`^refused:` 只計數 |
| a-5 | `data/private/e1_freeze/` 與其下 `rebuild/`、`frozen/`、`logs/` | 本 work item 的版控外輸出與其讀回 | 建立（`mkdir`，開始時不存在）；S3～S6 的程式讀回本 work item 自己寫出的檔；agent 只讀 a-4 所述的 log 行 | — | 不在 `data/` 的其他位置寫入；不修改 a-1、a-2 |

**明確排除**：保留行程與被排除行程的 GPX；`data/private/cr01/routing_c1_candidates.json`、任何地名查詢快取（AQ-3 已決定 `null`）；`data/` 下其他任何檔案或目錄；agent 對 `data/` 的任何列出、搜尋、glob 或 `git status --ignored`；執行 `experiments/cr01_checks/` 的任何腳本、`holdout_eval.py`、`run_e1.py`。

### (a′) 條件式：建立對齊的行程對照表

只在 S1 的結果是「只有 M2 FAIL、D1～D3、M1、M3 都 OK」時適用：以 `prefreeze_checks.py align-roles --trip-manifest data/private/m1b/trip_manifest.json --designation data/private/cr01/holdout_designation.json --out data/private/e1_freeze/trip_manifest_e1.json` 建立新檔（不存在才建立，不修改原檔），重跑 S1 並 PASS 之後，S2～S5 與之後的 W-E1-RUN 都以這個新檔作為行程對照表。不授權時，S1 FAIL 就停止，由 acceptor 自行修正對照表或另作指示。

### (b) G-REG 與 AQ-1 的真實執行（S3、S4）

以 `prefreeze_checks.py greg`（與 Q-1 選 A 時的 `scope`）讀取 `data/private/e1_freeze/rebuild/derived_segments_private.json` 與 a-1（或 (a′) 的新檔）的 `trip_id`、`trip_role`；不開啟任何 GPX；不寫出任何檔案。授權同時涵蓋：第 5.2、5.3 節列出的彙總輸出行進入執行者的 session context（送往 Anthropic 的模型）與 W-FREEZE worklog。G-REG 不是 PASS 時停在 S3（第 5.2 節第 5 項），任何超出本項的讀取另請授權。

### (c) 研究用配速表與凍結清單的建立（S5、S6）

`mkdir experiments/freeze`；以第 9 節第 6 步的固定參數執行 `freeze.py`（`--data-origin real --no-landmarks --research-number 1 --plan-id E1-AP-v1`），寫出 `data/private/e1_freeze/frozen/derived-public-01.json`、`research-01.json`（版控外；研究用配速表不進 git，公開版衍生路段表依 A-6 的預設也不進 git）與 `experiments/freeze/FM-<YYYYMMDD>-01.json`（工作目錄）；S6 以 `read_manifest`、`verify_freeze` 讀回這三個檔核對。

### (d) RB-7(3)：凍結清單的數值進版控，與 commit（S7）

授權下列內容進入 git 與審查者的 context（含 Codex 為 `primary_reviewer` 時送往 OpenAI 的追蹤中檔案）：凍結清單的全部欄位（`research_pace` 的 `pace_version`、`file`、`sha256`、`category_scheme`（兩個分級門檻）、`margin_coeff`、`margin_basis`、`min_segments`、`method`、`ingest_version`、`n_trips`；`derived_segments` 的 `file`、`sha256`、`version`、`n_rows`、`ingest_version`；`holdout` 的 `count`、`list_sha256`、`rule`；`analysis_plans`；`code`；`landmarks: null`；`route_snapshots: []`；`created_at`），以及 W-FREEZE worklog 中 S1～S6 的彙總輸出（計數、雜湊、G-REG 的平均帶符號誤差與判定、AQ-1 選 A 的各類別彙總）。凍結清單依 FM-4 與 CL-E1-7 不含 `trip_id`、座標、檔名或私有路徑。commit 依 SA-1 在 topic branch 作本機 commit；**不含 push、PR、merge**（RB-1）。

## 7. 12/5 仍未解決的阻擋（不含已裁決事項與已接受的 Low）

| # | 阻擋 | 解除方式 | Owner／authority |
| --- | --- | --- | --- |
| B-1 | R0、G-REG、AQ-1 的工具不存在 | W-PREP 實作與其 independent audit closure | Executor；`primary_reviewer` |
| B-2 | AQ-1 的操作定義不在 repo | Q-1 的答覆 | **acceptor** |
| B-3 | 沒有 RB-7 與執行授權 | 授權 (a)、(b)、(c)、(d)（(a′) 視需要） | **acceptor** |
| B-4 | 行程對照表的角色是否已依 CR-01 §13 更新未知 | S1 R0；M2 FAIL 時依 (a′) 或 acceptor 的修正 | Executor；acceptor |
| B-5 | G-REG 的結果未知 | S3；不是 PASS 時依第 5.2 節第 5 項 | DA；acceptor（超出授權的讀取、模型變更） |
| B-6 | 凍結 commit 的 Lightweight independent audit（H-2、H-3） | S8；R1 PASS 即 closure。它不擋 commit 的日期，但 blocking finding 若需要新的凍結清單，必須在讀取保留行程之前依「取代與作廢」 | `primary_reviewer`；DA（取代與作廢） |
| B-7 | 凍結的時點與紀律：凍結時工作目錄必須乾淨；`manifest_id` 的日期等於執行日（`+08:00`），要在 2026-12-05 當天或之前；凍結之後，FM-6 的 16 個檔、計畫檔、凍結清單、`frozen/` 的兩張表與所用的行程對照表在讀取保留行程之前都不得改變。已知之後可能觸及 FM-6 的工作：G-APP（UI Gate 已解除，可能修改 `contracts/`）、G-E2、W-RTE-TOWN（TI-RTE-TOWN-1）。它們在凍結之後修改 FM-6 檔案時，只能在讀取保留行程之前由 DA 以 decision record 重新凍結（「取代與作廢」） | 安排執行日；之後的 derivation 寫明是否觸及 FM-6（TI-FRZ-1，第 11 節） | acceptor（時點）；DA（之後的 derivation） |

不是阻擋：G-6（已決定）、G-10（已決定 `null`）、R2-23-01（不修正）、A-5（知悉）、A-6（研究用配速表不進 git）、G-12（本機 commit 已足夠）、G-13（解封的前提，不是凍結的條件）。

## 8. Lane 與 assurance（D-5）

| Work item | Lane | 依據 | 高風險類別 | Independent audit |
| --- | --- | --- | --- | --- |
| **W-PREP**（本 record 起即可開始） | **Lightweight** | Bindings 第 4 節第 1 列；治理 §3.6-A（第 5.0 節） | H-2、H-3 | **必要，一次**（Bindings 第 5 節觸發條件「涉及 DA 確認的高風險類別」；`decision-20261117-high-risk-categories.md` §5）。R1 的最低核對範圍依該 record §5 的 H-2、H-3 列 |
| **W-FREEZE**（授權 (a)～(d) 與 Q-1 成立後） | **Lightweight**；以 acceptor 的授權原文為 Contract reference，worklog `docs/governance/records/worklog/<YYYYMMDD>-e1-freeze.md` | 以既有工具在真實資料上執行一次，步驟與條件全部由本 record 第 4、9 節寫定；一個 execution unit；不建立新的設計基線。SPEC-E1 的 Formal run 已結束，W-E1-FREEZE 在 derivation 中就定為 BLOCKED 的 work item、不是 Ticket；phase acceptance §8 把它的 lane 交給本判定 | H-2（執行讀取 `data/` 的程式、產生由私有資料導出並進 git 的紀錄，判定 3.2 第 1、4 項）、H-3（保留行程的隔離、凍結清單、PASS／FAIL 陳述，判定 3.3 第 1、3 項）。H-1 不涉及（`landmarks: null`，沒有任何網路請求或憑證）；H-4 不涉及 | **必要，一次**（S8）。審查者沒有 `data/` 的授權；需要私有資料才能核對的項目記為 NOT VERIFIED（Bindings 第 3.7 節第 3 項），不擴大 RB-7 |

**不是把 Formal 拆成 Lightweight**（治理 §3.3）：兩個 work items 之間只有一條線性的依賴（W-FREEZE 使用 W-PREP 的工具），它由 acceptor 的授權順序管理，不需要 Orchestrator 的 dependency 管理或多 session 的 run-to-completion；兩者都沒有需要設計的語義。兩次 audit 是治理與 DA 的高風險類別 record 對 H-2、H-3 的最低要求，不能合併：W-PREP 的 audit 必須在工具第一次接觸真實資料之前完成，因為 R0 的錯誤可能導致保留行程被開啟，那是無法補救的。本 record 不增加其他 review cycle：R2 只在 R1 有 blocking finding 時進行，不另設 Spec Integration Audit（沒有 Spec）。

## 9. 最短的真實凍結程序（授權成立之後）

在 repo 根目錄、Git Bash。佔位符只有執行時才知道的值：`<YYYYMMDD>`（執行當天 `+08:00` 的日期）與 `<TRIP_MANIFEST>`（S1 PASS 的對照表：`data/private/m1b/trip_manifest.json`，或 (a′) 時的 `data/private/e1_freeze/trip_manifest_e1.json`）。每一步失敗就停止，不跳步、不重試，把 exit code 與允許顯示的行記入 worklog。

```bash
# 0. 前置（S0）
git switch -c e1-freeze-<YYYYMMDD>            # 由含 W-PREP 的 HEAD 分出（SA-1）
git status --porcelain -- src experiments tests   # 必須為空
.venv/Scripts/python.exe -m pytest -q             # 全數通過
find src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite -name '*.py' -type f | sort   # 12 個，等於第 1.2 節
git diff --quiet c92cfac -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts/__init__.py src/moto_copilot/contracts/schemas.py src/moto_copilot/contracts/validate.py src/moto_copilot/contracts/freeze_manifest.py experiments/e1_lite && echo fm6-unchanged
test ! -e data/private/e1_freeze && test ! -e experiments/freeze && echo fresh

# 1. 版控外目錄
mkdir -p data/private && mkdir data/private/e1_freeze data/private/e1_freeze/rebuild data/private/e1_freeze/frozen data/private/e1_freeze/logs

# 2. R0（S1）：PASS 才繼續
PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_prep/prefreeze_checks.py roles \
  --trip-manifest data/private/m1b/trip_manifest.json --designation data/private/cr01/holdout_designation.json
#   只有 M2 FAIL 且 (a′) 已授權時：
#   PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_prep/prefreeze_checks.py align-roles \
#     --trip-manifest data/private/m1b/trip_manifest.json --designation data/private/cr01/holdout_designation.json \
#     --out data/private/e1_freeze/trip_manifest_e1.json
#   然後以 --trip-manifest data/private/e1_freeze/trip_manifest_e1.json 重跑 roles，必須 PASS

# 3. G-8 重建（S2）：只開啟 16 趟 pace
PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.ingest --gpx-dir data/bmw \
  --out data/private/e1_freeze/rebuild --manifest <TRIP_MANIFEST> \
  > data/private/e1_freeze/logs/ingest_stdout.txt 2>&1; echo "exit=$?"
grep -E '^(ingest |contract check \(|NOTE: )' data/private/e1_freeze/logs/ingest_stdout.txt
grep -c '^refused:' data/private/e1_freeze/logs/ingest_stdout.txt
#   通過：exit=0；"pace trips: 16"；"non-pace entries not opened: 5"；三行 contract check 都是 OK；refused 計數 0

# 4. G-REG（S3）：PASS 才繼續
PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_prep/prefreeze_checks.py greg \
  --derived data/private/e1_freeze/rebuild/derived_segments_private.json --trip-manifest <TRIP_MANIFEST>

# 5. AQ-1（S4；Q-1 選 A 時）
PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_prep/prefreeze_checks.py scope \
  --derived data/private/e1_freeze/rebuild/derived_segments_private.json --trip-manifest <TRIP_MANIFEST>

# 6. 研究用配速表＋凍結清單（S5）
mkdir experiments/freeze
PYTHONPATH=src .venv/Scripts/python.exe experiments/e1_lite/freeze.py \
  --derived data/private/e1_freeze/rebuild/derived_segments_private.json --trip-manifest <TRIP_MANIFEST> \
  --out-dir data/private/e1_freeze/frozen --research-number 1 \
  --plan experiments/e1_lite/ANALYSIS_PLAN.md --plan-id E1-AP-v1 \
  --manifest-id FM-<YYYYMMDD>-01 --manifest-out experiments/freeze/FM-<YYYYMMDD>-01.json \
  --no-landmarks --data-origin real
#   通過：exit 0；"pace trips: 16"；"holdout trips: 4"；三個 sha256。
#   "refused:"（沒有 after writing）：沒有寫出任何檔，查明原因後可重跑（跨午夜時以新日期）。
#   "refused after writing:" 或 "failed"：停止，route DA（已寫出的檔不修改、不刪除）。

# 7. 凍結後核對（S6）
PYTHONPATH=src .venv/Scripts/python.exe - <<'EOF'
from pathlib import Path
from moto_copilot.contracts import freeze_manifest as fm
p = Path("experiments/freeze/FM-<YYYYMMDD>-01.json")
loaded = fm.read_manifest(p); m = loaded.manifest
fm.verify_freeze(m, Path("data/private/e1_freeze/frozen"), Path("."))
checks = {
    "holdout.count": m["holdout"]["count"] == 4,
    "holdout.list_sha256": m["holdout"]["list_sha256"] == "17c33336b06b2fb114b48ae726f1416b6d4c97076776698dddf76689c5c18c02",
    "landmarks": m["landmarks"] is None,
    "data_origin": m["data_origin"] == "real",
    "analysis_plans.e1": m["analysis_plans"]["e1"] == {"plan_id": "E1-AP-v1", "path": "experiments/e1_lite/ANALYSIS_PLAN.md",
                                                     "sha256": "1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf"},
    "code.files": len(m["code"]["files"]) == 16,
    "min_segments": m["research_pace"]["min_segments"] == 30,
    "method": m["research_pace"]["method"] == "median_unweighted",
    "route_snapshots": m["route_snapshots"] == [],
}
print({k: ("OK" if v else "MISMATCH") for k, v in checks.items()}); print("manifest rule-T sha256:", loaded.sha256)
EOF
#   code.files 的 16 個雜湊另與第 1.2 節的表逐一比對（FM-6 自 c92cfac 未變時應全部相同）

# 8. Commit（S7）
git add experiments/freeze/FM-<YYYYMMDD>-01.json docs/governance/records/worklog/<YYYYMMDD>-e1-freeze.md
git diff --cached --name-only        # 只有這兩個檔；不得有 .env、*.gpx、*.fit、data/
git ls-files | grep -E '(^|/)\.env|\.gpx$|\.fit$|^data/' ; echo "tracked-private-count=$?"   # grep 沒有命中（exit 1）才可以 commit
git commit                             # 訊息依 docs/conventions/git-commit-rules.md，不加 attribution

# 9. Lightweight independent audit（S8）：派 primary_reviewer 審查凍結 commit 與 worklog
```

**不得做**：push、PR、merge；執行 `run_e1.py`、`holdout_eval.py`、`experiments/cr01_checks/` 的任何腳本；以 `--trips` 或省略 `--manifest` 執行 `ingest`；`--landmarks`；在凍結之後修改 FM-6 檔、計畫檔或凍結清單；讀取保留行程。

## 10. 是否改變 accepted 語義、boundary、SPEC-E1、escalation

**是否改變 accepted 語義：否。**
- 不修改 SPEC-E1 的任何 AP、RE、FM、IS、DD、CL、AC 或 gate；不修改計畫。G-REG 的寫定（第 5.2 節）是 SPEC-RESOLUTION-001 §1.6 已接受的回歸檢查在已實作程式上的操作化：模型（M2）、程序（§1.2）、指標與門檻（±10%）都是原文；本 record 只寫定「含端點」、以 `pace.loo_folds` 實作、計入折數少於 3 時不下結論（沿用 AP-9）。R0（第 5.1 節）是 G-4、FM-5、AP-1、CR-01 §13 的直接適用。順序的更正（第 4 節）是規劃，屬 DA。治理 §5.3 第 2 類。
- AQ-1 的內容沒有被本 record 決定：選項 A 是提案，只在 acceptor 採用後執行；選項 B 若被選擇，排除資料是 acceptor 的資料範圍決定，計畫改版由 DA 依 AP-13 處理。
- 沒有新增 Must、沒有恢復 Scope Reduction（不與 Google Maps 比較、不做 P90 或任何百分位數的 ETA 模型、不做迴歸或 LightGBM）、沒有把正式執行增列為條件。`ETA_safe` 與保守估計不稱為百分位數；折返判斷與其他啟發式門檻不描述為已驗證。
- 沒有豁免任何 audit：W-PREP 與 W-FREEZE 各一次 independent audit（第 8 節）。

**Boundary：在 OC-1 boundary 內。** OC-1 §2.1 第 5 項包含凍結清單、分析計畫與實驗程式；§4.2 保留的正式執行與解封不在本 record 授權或規劃的步驟內；第 6 節所有讀取私有資料、寫入凍結清單與 commit 的動作都等 acceptor 授權。

**需要 SPEC-E1 變更：否**（Q-1 選 B 時另作 derivation，屆時再判定）。**Escalation：沒有。** E-DA/D1 不成立：本 record 的每個決定都可由既有來源裁決；AQ-1 的內容缺口是 acceptor 的語義與資料範圍，依治理 §2.5 route 至 acceptor，不以 escalation 代替。E-DA/D2 不成立：本 DA 先前的決定沒有被 FA ruling 或 Reviewer finding 推翻或爭議。

## 11. 受影響的 work items、tracked items 與 evidence

- **W-E1-DATA**（G-4、G-8）：S1、S2；授權 (a)、(a′)。
- **W-E1-SCOPE**（G-5）：Q-1；S4；授權 (b)。
- **W-E1-LM**（G-10）：**關閉**（`landmarks: null`，acceptor 2026-11-20）。
- **W-E1-FREEZE**（G-9、G-11）：W-FREEZE；授權 (c)、(d)。完成之前 AB-11 的 E1 部分不是 PASS。
- **G-REG**：本 record 第 5.2 節寫定其內容；工具在 W-PREP；執行在 W-FREEZE S3。
- **W-PREP**（新，Lightweight）：第 5.6 節；本 record 起即可派工。
- **R2-23-01、O-ALT-1**：acceptor 決定不進行；`run_e1.py` 不變。
- **TI-E1-AP7、TI-E1-AP8**：不觸發（不改版）；Q-1 選 B 時隨 `E1-AP-v2` 處理。
- **TI-FRZ-1**（新，owner DA）：G-APP、G-E2、W-RTE-TOWN 的 derivation 要寫明是否修改 FM-6 範圍或計畫檔；在真實凍結之後修改時，只能在讀取保留行程之前依「取代與作廢」重新凍結。
- **G-DOC**（之後）：`landmarks: null` 使路線引擎欄位全部未比較；公開版衍生路段表不進 git，`DESIGN.md` §6.2「可以由公開資料重現」的部分只能以版控外的檔案重現；G-REG 與 AQ-1 的結果寫入限制。這些是文件同步，不是本 record 的 AC。
- **W-E1-RUN**：必須使用 S1 PASS 的同一份行程對照表與 S5 的凍結清單；仍保留給 acceptor（OC-1 §4.2、RB-7(2)），前提 G-13。

## 12. NOT RUN、NOT VERIFIED

| ID | 事項 | 狀態 |
| --- | --- | --- |
| NV-FRZ-1 | 16／4／1 的實際角色、對照表的 `role_status`、被排除那一趟的角色、真實保留清單雜湊 | **NOT RUN**（S1） |
| NV-FRZ-2 | `data/private/m1b/trip_manifest.json`、`data/private/cr01/holdout_designation.json`、`data/bmw/` 是否存在、是否為上述程式寫出的版本 | **NOT VERIFIED**（只由原始碼常數推得） |
| NV-FRZ-3 | G-REG 的結果 | **NOT RUN** |
| NV-FRZ-4 | AQ-1 | **NOT RUN**；內容待 Q-1 |
| NV-FRZ-5 | 研究用配速表、凍結清單、凍結 commit | **NOT RUN**；`experiments/freeze/` 不存在 |
| NV-FRZ-6 | `ingest` 在真實 GPX 上的執行、規模與時間；真實檔案系統上的 CL-B1-11 檢查 | **NOT VERIFIED** |
| NV-E1-RES | E1 Lite 的任何數字 | **NOT RUN** |

## 13. 執行紀錄

讀過：Bindings m3 全文；治理 §1.2、§2.1、§2.4、§2.5、§3.3–§3.6、§5.1–§5.3；`derivation-spec-e1.md` 全文（含第 13 節 CL-E1-1～CL-E1-24 的摘要列）；`decision-20261119-spec-e1-phase-acceptance.md` 全文；`decision-20261117-high-risk-categories.md` §3.2–§5；`decision-20261120-spec-rte-phase-acceptance.md` 的 A-5 與第 7 節相關行；`decision-20261120-ui-delta-gate.md` 的檔首與 G-APP 相關行；`decision-20261119-issue18-qda1-escalated.md` 的 FG-1～FG-9；`decision-20261117-oc1-first-run-derivation.md` 的 G-REG 列；OC-1 的 §2.1 第 5 項、AB-11、§4.2；`DESIGN.md` §6.1 後半與 §6.2 全文、§13 R16、R25 與 2026-11-14 的 Change Log 列；SPEC-RESOLUTION-001 §0～§1.6；CR-01 §8、第 8 節後的風險表；`experiments/e1_lite/ANALYSIS_PLAN.md` 全文；原始碼（只讀，沒有執行）：`experiments/cr01_checks/designate_holdout.py`、`data_common.py`、`data_sb2_stop_allowance.py` 全文，`data_c2_loo.py` 檔首；`experiments/e1_lite/freeze.py`（檔首、`_trip_roles`、`_check_rows`、`_check_output_location`、`_check_not_existing`、`freeze`、CLI）、`run_e1.py` 與 `holdout_eval.py` 的地標與 `trip_role` 相關行；`src/moto_copilot/ingest/__main__.py` 全文、`segments.py` 的 `IngestParams` 相關行；`src/moto_copilot/pace/table.py` 的 `timed_rows`、`tercile_thresholds`、`classify`、`_category_pace`、`loo_folds`、`margin_from_residuals`、`build_pace_table`；`src/moto_copilot/contracts/freeze_manifest.py` 檔首、常數、`code_fingerprint_paths`、`LoadedManifest`、`read_manifest`、`verify_freeze` 的簽名；`.gitignore`。

搜尋（只在明確路徑）：`DESIGN.md`、`docs/spec/`、`docs/cr/`、`docs/governance/records/`、`docs/handoff/`、`docs/grill/`、`experiments/`、`src/`、`README.md` 中「回歸檢查」「資料範圍檢查」「2026-11-14」「高速直路」「直路路段」「平直路段」「資料範圍」「適用範圍」；確認 AQ-1 沒有操作定義。

執行：`git status --short`、`git branch --show-current`、`git rev-parse HEAD`、`git log`、`git merge-base --is-ancestor`（`0652dab`、`fb80af8`）、`git diff --name-status`（`fb80af8..HEAD`、`0652dab..HEAD`、`0749a9d..HEAD`，FM-6 路徑與非 record 路徑）、`git diff --quiet HEAD -- src experiments`、`git show --name-only`（四個 commits）、`git ls-files`（FM-6 目錄）、`git status --porcelain --ignored` 限 FM-6 目錄與 `experiments/freeze`、`find`（FM-6 目錄的 `.py`）、第 1.2 節的規則 T 雜湊（`git show HEAD:<path>`）與計畫檔的規則 T 雜湊；`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`：**4791 passed in 127.82s**（HEAD `c92cfac`）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env`、任何 GPX 或保留行程；沒有執行 `experiments/` 下的任何腳本；沒有網路請求、沒有 API 支出；沒有修改程式、測試、計畫、`DESIGN.md`、`docs/spec/` 或其他 record；沒有派工任何 subagent。本 record 依派工指示由本 DA 在 topic branch 作本機 commit（SA-1），只 stage 本檔；沒有 push。

Decision: E1 Lite freeze preparation — FM-6 範圍與計畫檔自 SPEC-E1 phase acceptance 起未變（含 `ui0-primary-color-theme` 的四個 commits）；執行順序更正為 R0 → G-8 → G-REG → AQ-1 → `freeze.py`（配速表＋凍結清單）→ 凍結後核對 → commit；R0、G-REG、AQ-1 的工具由 Lightweight W-PREP 以合成資料實作（第 5 節，可立即開始）；AQ-1 的操作定義不在 repo，列為 acceptor 問題 Q-1（建議 A：只報告）；`E1-AP-v1` 不改版（除非 Q-1 選 B）；`landmarks: null` 與計畫一致；授權 (a)、(a′)、(b)、(c)、(d) 分開請求；W-PREP 與 W-FREEZE 都是 Lightweight、涉及 H-2／H-3、各一次 independent audit。不改變 accepted 語義；在 OC-1 boundary 內；不改變 SPEC-E1；沒有 escalation。12/5 凍結未完成；E1 Lite NOT RUN。

## 14. Clarifications（2026-11-20）

由 Design Authority 依 W-PREP R1 audit（`docs/governance/records/audit/20261120-e1-freeze-prep-c1-r1.md`）的 routing signals Q-DA-PREP-01、Q-DA-PREP-02 與 worklog 的 C-2、C-3 寫定；完整的裁決與依據在 `docs/governance/records/decisions/decision-20261120-e1-freeze-prep-qda.md`。治理 §5.3 第 2 類，不改變 accepted 語義，不擴大 RB-7。上文的既有文字沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PREP-1 | §5.6 AC(1)、§5.1 | 「只有該代碼 FAIL」讀作：每個變體的測試斷言的 FAIL 集合，恰為 §5.1 的定義對該輸入必然產生的集合（含該代碼）。可能單獨 FAIL 的代碼另須至少一例只有它 FAIL。M4 是冗餘檢查：D3 與 M2 都 OK 時它必然 OK，不可能單獨 FAIL；它的 AC(1) 由耦合集合（{M2, M4}、{D3, M4} 等）中的測試滿足 |
| CL-PREP-2 | §5.5、§6 (a′)、§9 第 2 步的註解 | (a′)／`align-roles` 的呼叫前提是：D1、D2、D3、M1、M3 都 OK，而且 FAIL 集合恰為 {M2} 或 {M2, M4}。原文的「只有 M2 FAIL」依此讀。其他組合停止並回報 acceptor。工具的拒絕集合（D1～D3、M1）不變。新檔必須重跑 `roles` 並 `verdict: PASS` 才可進入 S2。給 acceptor 的 (a′) 文字以 `decision-20261120-e1-freeze-prep-qda.md` 第 2 節為準 |
| CL-PREP-3 | §5.6 AC(10) | 箭頭順序依第 9 節：`roles` → `ingest` 的 `main`（帶 `--manifest`）→ `greg` → `scope` → `freeze.freeze(...)` → `read_manifest`／`verify_freeze`。原箭頭把 `ingest` 寫在 `roles` 之前，是筆誤 |
| CL-PREP-4 | §5.5、§5.6 AC(6) | `align-roles` 不印標籤；AC(6) 的標籤要求只適用於 `roles`、`greg`、`scope` |

## 15. Acceptor 對 Q-1 的裁決（2026-11-20）

**決定者：acceptor（專題負責人）。** 本節是 Design Authority 依 acceptor 的要求（「請將本裁決記入 DA／Freeze Preparation Record」）轉錄的紀錄，由 coordinator 轉達原文。轉錄者不取得任何 authority，裁決的內容全部屬於 acceptor。上文的既有文字（含第 14 節）沒有改動。

裁決原文（2026-11-20）：

> Acceptor Decision — Q-1 / AQ-1
>
> 選擇方案 A：Descriptive Scope Check。
>
> AQ-1 僅報告各路段類別的描述統計及資料涵蓋狀況，不新增排除規則、不更改 16／4／1 的既定分配、不修改 ANALYSIS_PLAN.md（E1-AP-v1）。
>
> 既定排除的 1 趟維持不變，landmarks: null 維持原裁決。
>
> 請將本裁決記入 DA／Freeze Preparation Record。
>
> 本次裁決不包含 RB-7 (a)～(d) 或條件式 (a′) 的執行授權，真實凍結仍維持 BLOCKED，直到另行授權。

**效果。**
- **B-2 解除。** AQ-1 的內容依第 5.3 節的選項 A 定案：描述性，只報告，不產生任何排除規則。G-5 的現況改為「已決定：執行選項 A；NOT RUN」。
- **S4 執行 `scope`**（第 5.3 節，`experiments/e1_prep/prefreeze_checks.py scope`）。第 9 節的程序只有一處改變：第 5 步不再以「Q-1 選 A 時」為條件，成為必做的步驟。其他步驟、參數、通過與停止條件都不變。
- **`E1-AP-v1` 不改版，不需要 `E1-AP-v2`**（第 3 節 D-1 的唯一例外條件不成立）；TI-E1-AP7、TI-E1-AP8 不觸發。凍結清單指向 `E1-AP-v1`（`analysis_plans.e1.sha256` ＝ `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`）。
- **FM-6 範圍內的任何檔案都不需要修改。** 第 1.2 節的 16 個檔與計畫檔維持原狀。
- 16／4／1 的既定分配、AQ-2（被排除的 1 趟維持排除）與 AQ-3（`landmarks: null`）都維持原裁決；第 5.1 節的 R0 與第 6 節的授權範圍不因本裁決改變。
- AQ-1 的結果只作描述，依授權 (d) 記入 W-FREEZE worklog，並由 G-DOC 寫入限制。它不是 E1 Lite 的結果，也不作為任何判定或排除的依據。

**仍未解決的阻擋**（第 7 節）。B-1（工具）由 W-PREP 處理：實作在 `e13513f`，audit R1 `Verdict: PASS`，結案紀錄在 `de3c42a`。其餘：
- **B-3**：授權 (a)、(a′)、(b)、(c)、(d) **全部仍未成立**；(a′) 的請求文字以 `decision-20261120-e1-freeze-prep-qda.md` 第 2 節為準。
- **B-4**：行程對照表的角色是否已依 CR-01 §13 更新，仍未知（S1）。
- **B-5**：G-REG 的結果仍未知（S3）。
- **B-6**：凍結 commit 的 Lightweight independent audit（S8）。
- **B-7**：凍結的時點與紀律（執行日 ≤ 2026-12-05；凍結之後 FM-6 檔、計畫檔、凍結清單、`frozen/` 的兩張表與所用的行程對照表都不得改變）。

**授權狀態。** 本裁決**不授予**任何 RB-7 讀取權限，也不授予 (a)～(d) 或 (a′) 的任何執行權限。R0、G-8、G-REG、AQ-1 與凍結都不得以本裁決為依據執行。**真實凍結仍是 BLOCKED**，直到 acceptor 另行授權。R0、G-REG、AQ-1、研究用配速表、凍結清單都是 NOT RUN；E1 Lite 也是 NOT RUN。
