# Worklog — UI-0 主要操作色改為 G3 藍色（`.streamlit/config.toml` 的 `[theme] primaryColor`）

| 欄位 | 內容 |
| --- | --- |
| Work item | UI Delta Review（2026-11-20）裁決 ACCEPT WITH FIXES 的唯一 Blocking Finding：主要操作色偏離 G3 Design System |
| Lane | Lightweight（Bindings 第 4 節「已結案工作之後的單點修正」） |
| 狀態 | **變更、回歸測試與本機檢查完成，回報 `DONE`。** 完成且依 policy 未要求 independent audit。瀏覽器的 Before／After 截圖、色碼與 375 px 檢查（指示第 4 項的畫面部分）由派工者在 commit 之後補記於第 9 節；UI Delta Gate 的最終 PASS 由 acceptor 確認，本 worklog 不宣告 |
| Subject | branch `ui0-primary-color-theme`（自 `fb80af8` 建立）；變更 commit `54aa0c34001cbf759d5fa76eac21550aa9bdbb8c`（`54aa0c3`）。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-20 |

## 1. Contract reference

Outcome Contract 是 acceptor 在對話中的直接指示（Bindings 第 2.3 節 Lightweight；第 4 節「已結案工作之後的單點修正」以 acceptor 的直接指示作為其 Outcome Contract）。原文（2026-11-20，由派工者轉交）：

> 已完成 Acceptor 的 UI Delta Review 截圖審查。
> 裁決：ACCEPT WITH FIXES。核心 UI 設計與已提供的模擬情境證據可以接受，目前唯一 Blocking Finding 是主要操作色偏離 G3 Design System。
> 請執行最小範圍修正：
>
> 1. 使用 Streamlit 標準 Theme 設定，將 primaryColor 設為 #1E40AF。
> 2. 確認規劃按鈕、Radio、Tabs、焦點提示的強調色與主題一致。
> 3. 不修改 FEASIBLE／PASS、CONDITIONAL、INFEASIBLE／FAIL、UNKNOWN 的狀態色。
> 4. 重新執行核心畫面與 375 px 檢查，提供 Before／After 截圖、色碼、對比結果和回歸測試。
> 5. 追問後表單不自動回填行程型態，接受為非阻擋事項，不修改。
> 6. 保留未驗證項目的原始狀態，不因本次裁決將其改為 PASS。
> 7. 依既有治理完成必要的修正與紀錄，不修改 G3 凍結基線，不增加完整 Review Cycle。
>
> 不 Push、不 PR、不 Merge、不啟動 G-APP 正式整合。
> 修正完成後，只提交這項 Finding 的驗證證據，交由我確認 UI Delta Gate 最終 PASS。

- Finding 的證據：`docs/review/ui-delta-review-20261120/README.md` 第 1 節第 9 列與第 2 節（未追蹤；本 work item 不 stage、不 commit 該資料夾）。量測到的「規劃」按鈕背景 `rgb(197, 57, 72)`（約 `#C53948`），G3 規範 `#1E40AF`（`docs/ui/UI_DESIGN.md` §3「主要按鈕」）。
- Before 量測：`docs/review/ui-delta-review-20261120/fix-primary-color/before-s8.json`、`before-s13-s15.json`（未追蹤，由派工者產生）。

### 1.1 Lane 與依據

- Lightweight：契約清楚（一個設定值、一個回歸測試），一個 execution unit 能完成；不需要多個 execution units、dependencies 或新的設計基線（Bindings 第 4 節）。設計基線就是 G3 已凍結的 `#1E40AF`，本次只是讓實作符合它。
- 對 intent、scope、acceptance、authority 都不需要假設（治理 §3.3）：指示寫明了設定方式（Streamlit 標準 Theme）、值、不得改動的範圍與驗證要求。

### 1.2 範圍與排除

- 範圍：`.streamlit/config.toml` 新增 `[theme]`，只設 `primaryColor = "#1E40AF"`；新增一個回歸測試；本 worklog。
- 排除（依指示與派工內容）：
  - 不設 `base`、`redColor`、`greenColor` 等其他 theme key，不改既有的 `[browser]`、`[client]`、`[server]`。
  - 不修改 `app/*.py`（含狀態 badge 的顏色）、G3 凍結基線（`prototype/index.html`、`docs/ui/*`）、治理檔案。
  - 不處理指示第 5 項（見第 4 節 D-4）；不改變任何 NOT VERIFIED 項目（第 4 節 D-5）。
  - 不 push、不開 PR、不合併、不啟動 G-APP 正式整合；不停止或重啟 port 8501 上的 Streamlit server。

## 2. Executing role and binding reference

- 角色：`executor`，由主 session（root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-af7d143a37f83ce7a.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「UI-0 primaryColor Lightweight fix」，`pickedEffortModel` 是 `claude-opus-5-5`。
- Executor 自行觀測：agentId `af7d143a37f83ce7a`，在變更 commit 之前的觀測：assistant 訊息 (`claude-opus-5-5`, `high`) 33 則，集合有 1 個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3（第 2～7 節）、`gov-executor` definition、治理本文 §3.5、§3.7、§3.8、`git-commit-rules.md`、UI Delta Review 證據 README（全文）與兩份 before JSON、`docs/ui/UI_DESIGN.md` §1～§3、`docs/ui/UI_CR01_DELTA.md`（搜尋 primary／theme，沒有相關條目）、`app/ui0_mock_app.py` 與 `app/ui0_scenarios.py` 的 badge 用法、`tests/test_ui0_skeleton.py`。
2. 依 SA-1 自 `fb80af8` 建立 topic branch `ui0-primary-color-theme`。
3. 修改 `.streamlit/config.toml`：檔首說明加一條英文註解（兩行），檔尾新增 `[theme]` 與 `primaryColor = "#1E40AF"`。既有各行沒有改動（`git diff` 只有 5 行新增）。
4. 新增 `tests/test_streamlit_theme.py`（第 4 節 D-2）。
5. 執行第 5 節的檢查。
6. 本機 commit `54aa0c3`（config 與測試）；本 worklog 另以 record-only commit 提交。
7. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有讀 `.env`；沒有執行 `experiments/` 下任何腳本；沒有網路或 API 呼叫；沒有停止或重啟 Streamlit server；搜尋都指定了 `app/`、`docs/`、`tests/`、`.streamlit/` 等明確路徑。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | 只設 `theme.primaryColor`，不設 `base`。 | 指示第 1 項與派工內容。Streamlit 1.67.0 的 primary color 是單一 theme option；按鈕、Radio、Tabs、焦點框都取自它（before JSON 的 `primaryUsage` 量測到這些元件使用同一顏色），所以一個值就涵蓋指示第 2 項的元件。 |
| D-2 | 回歸測試放在新檔 `tests/test_streamlit_theme.py`，不加進 `tests/test_ui0_skeleton.py`。 | 該檔是 UI-0 的 AppTest 與 app 原始碼的靜態檢查，所有 helper 都以 `app/` 為對象；設定檔的檢查與它無關。另外該檔在工作目錄是 CRLF（`git ls-files --eol`：`i/lf w/crlf`），不動它可避免換行雜訊。 |
| D-3 | 測試斷言 `config["theme"] == {"primaryColor": "#1E40AF"}`（整個 table 相等），並斷言 `[browser]`、`[client]`、`[server]` 的值與頂層 table 集合不變。 | 整個 table 相等即同時保證「沒有其他 theme key」，因此狀態色（`redColor`、`greenColor`、`yellowColor`、`grayColor` 等）不會被覆寫（指示第 3 項）。 |
| D-4 | 指示第 5 項（追問後表單不回填行程型態，即證據 README 第 3 節 O-1）：**acceptor 已接受為非阻擋事項，不修改。** | 指示原文第 5 項。`app/` 沒有任何改動。 |
| D-5 | 指示第 6 項：證據 README **第 4 節的 NOT VERIFIED 項目維持 NOT VERIFIED**（路線錯誤 11b～11g 的個別畫面與情境 1～5、6a、7、10、14 的截圖；作業系統原生檔案對話框的鍵盤多選 GPX（K3-B／NV-C）；日曆彈窗在其他瀏覽器、作業系統與螢幕閱讀器上的行為；實際手機裝置）。第 1 節第 5a 列中 11b～11g 的 NOT VERIFIED、第 8b 列「其他瀏覽器、作業系統與輔助技術 NOT VERIFIED」同樣不變。 | 指示原文第 6 項。本 work item 沒有修改該 README，也沒有對這些項目作任何新的驗證或標註。 |
| D-6 | 檔首註解寫在既有的 bullet 清單中，與其他設定的說明方式一致。 | 派工內容「short English comment in the file's existing style」。 |

## 5. Verification（self-verification）

| # | 方法 | 結果 |
| --- | --- | --- |
| V-1 | `.venv/Scripts/python.exe -m pytest -q tests/test_streamlit_theme.py` | `1 passed` |
| V-2 | 測試的負向核對：以同一斷言對下列變體作 `tomllib` 解析（scratch 腳本，不在 repo）：原檔、顏色改為 `#C53948`、多加 `redColor`、刪除 `[theme]`。 | 原檔 accepted；其他三者都 rejected。測試能抓到錯色、額外的狀態色 key 與缺少主題 |
| V-3 | Streamlit 自己的設定解析：在 repo 根目錄以 `streamlit.config.get_config_options(force_reparse=True)` 讀出設定值。 | `theme.primaryColor = '#1E40AF'`；`theme.base`、`theme.redColor`、`greenColor`、`yellowColor`、`grayColor`、`violetColor`、`blueColor` 都是 `None`（預設，未覆寫）；`server.headless True`、`server.address 'localhost'`、`client.toolbarMode 'viewer'`、`browser.gatherUsageStats False` 與修改前相同 |
| V-4 | 對比（WCAG 相對亮度公式，由色碼計算）。 | 白字 on `#1E40AF` = **8.72:1**（與 `UI_DESIGN.md` §3 相同）；修改前的白字 on `#C53948` = 5.18:1（與證據 README 第 2 節相同） |
| V-5 | 狀態色的來源核對（讀程式，不修改）：`app/ui0_scenarios.py` 的 `PLAN_BADGE`、`RULE_BADGE` 以 `st.badge(color=...)` 的具名顏色 `green`／`yellow`／`red`／`gray` 表示 FEASIBLE／PASS、CONDITIONAL、INFEASIBLE／FAIL、UNKNOWN；`app/` 中沒有任何 badge 或文字使用 `primary` 色（`grep -n "primary" app/*.py` 只有 `st.button(..., type="primary")`）。 | 狀態 badge 不取用 primary color；本次變更不影響它們（瀏覽器中的實際 computed 色碼由派工者在第 9 節以 after 量測確認） |
| V-6 | 全套 `.venv/Scripts/python.exe -m pytest -q`（含 UI-0 的 AppTest；AppTest 從 repo 根目錄執行，會載入新的 theme 設定）。 | `4791 passed in 115.77s`（修改前的基準為 `4790 passed`，多的 1 個是新測試） |
| V-7 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | `derived_segments`、`route_catalog`、`pace_table`、`eta_output` 都是 `OK` |
| V-8 | `git ls-files` 中符合 `data/`、`.gpx`、`.env` 的路徑數；commit 前的暫存清單同樣核對。 | 追蹤中 0 個；暫存清單只有 `.streamlit/config.toml`、`tests/test_streamlit_theme.py`，0 個私有或機密路徑 |
| V-9 | 換行：`git ls-files --eol`。 | `.streamlit/config.toml`、`tests/test_streamlit_theme.py` 都是 `i/lf w/lf`；本 worklog 在其 commit 前同樣核對（第 8 節） |
| V-10 | 瀏覽器中的 Before／After 截圖、computed 色碼、375 px 檢查（指示第 2、4 項的畫面部分）。 | **NOT RUN（本 Executor 沒有瀏覽器）**；由派工者在 commit 之後擷取，補記於第 9 節 |

限制：V-3 的設定解析也會合併使用者家目錄的 Streamlit 全域設定（若存在）；讀出的值與 repo 設定一致，表示沒有被覆寫。V-5 是讀程式的推論，畫面上的實際色碼以第 9 節的量測為準。

## 6. Artifacts

| 產物 | 變更 | 識別 |
| --- | --- | --- |
| `.streamlit/config.toml` | 修改：新增 `[theme] primaryColor = "#1E40AF"` 與兩行註解 | commit `54aa0c3` |
| `tests/test_streamlit_theme.py` | 新增：1 個回歸測試 | commit `54aa0c3` |
| `docs/governance/records/worklog/20261120-ui0-primary-color.md` | 新增：本 worklog | record-only commit（`54aa0c3` 之後） |

## 7. Audit status

完成且依 policy 未要求 independent audit（Bindings 第 5 節「Lightweight audit 預設」；第 5 節的觸發條件都不成立：acceptor 沒有要求，且明示「不增加完整 Review Cycle」；變更不涉及 H-1～H-3；沒有 Design Authority 裁決要求）。

## 8. Remaining work

- **派工者**：在主 checkout 重新載入 Streamlit（不由本 Executor 停止或重啟 server），擷取核心畫面與 375 px 的 After 截圖、computed 色碼（按鈕、Radio、Tabs、焦點框、狀態 badge）與對比，補記於第 9 節（record-only）。
- **acceptor**：確認 UI Delta Gate 的最終 PASS。本 worklog 不宣告 Gate PASS。
- push、PR、合併與 G-APP 正式整合：保留給 acceptor（RB-1），本次不進行。
- 換行核對（本 worklog）：commit 前以 `git ls-files --eol` 確認為 LF，結果在 Executor 的回報中。

## 9. 瀏覽器驗證證據（派工者補記）

來源：派工者（無角色 main session）於內建瀏覽器量測（Chromium，`getComputedStyle`）。證據頁與原始量測：`docs/review/ui-delta-review-20261120/fix-primary-color/README.md`、`before-s8.json`、`before-s13-s15.json`、`after-s8.json`、`after-s13-s15.json` 與 `before-*`／`after-*` 截圖（未追蹤，沒有 commit）。本節由 Executor 依派工者指示轉錄成摘要；徽章色碼的前後一致與下列對比值，Executor 另以這四個 JSON 重新比對與計算，結果相同。

- **Server**：`localhost:8501` 在含 `54aa0c3` 設定的工作樹上重新啟動後量測。Before 取自修正前同一個 server 的同一套操作。
- **強調色**（指示第 1、2 項）：

  | 元件 | Before | After |
  | --- | --- | --- |
  | 「規劃」按鈕（靜止） | `rgb(197, 57, 72)` ≈ `#C53948` | `rgb(30, 64, 175)` = `#1E40AF` |
  | 「規劃」按鈕（停留或按下） | 未量 | `rgb(18, 40, 109)` ≈ `#12286D` |
  | Radio 選取的圓點 | 紅 | `#1E40AF` |
  | Tabs 選取中的標籤與底線 | 紅 | `rgb(30, 64, 175)` |
  | 焦點提示（日期欄位被選取的段落與欄框） | 段落底色紅 | 白字 on `#1E40AF`，欄框 `#1E40AF` |

  s8、s13、s15 的整頁掃描都找不到舊的 `rgb(197, 57, 72)`（`after-*.json` 的 `oldPrimaryRemaining` 皆為空）。
- **狀態色不變**（指示第 3 項）：s8、s13、s15 修正前後的徽章色碼逐字相同。
  - FEASIBLE／PASS：`rgb(12, 90, 68)` on `rgb(241, 251, 246)`
  - CONDITIONAL：`rgb(149, 107, 15)` on `rgb(255, 250, 229)`
  - INFEASIBLE／FAIL：`rgb(158, 48, 59)` on `rgb(255, 241, 242)`
  - UNKNOWN：`rgb(104, 98, 85)` on `rgb(245, 244, 242)`
- **對比**（WCAG 相對亮度公式）：白字 on `#1E40AF` = 8.72:1；停留或按下時白字 on `#12286D` = 13.55:1；修正前白字 on `#C53948` = 5.18:1。
- **375 px**（指示第 4 項）：375×812 下 s8 的規劃（含 Validation 分頁與展開的全部候選表），`documentElement`、`body`、`stMain` 的 `scrollWidth` 都是 375；未被裁切的超寬元素 0 個。全部候選表仍只在自己的容器內橫向捲動。
- **回歸測試**：派工者重跑 `tests/test_streamlit_theme.py` 與 `tests/test_ui0_skeleton.py`：`59 passed`。
- **指示第 5、6 項**：第 5 項（追問後不回填行程型態）未修改；第 6 項的 NOT VERIFIED 項目維持 NOT VERIFIED。
- **Gate**：UI Delta Gate 的最終 PASS 保留給 acceptor，本節不宣告。

## 10. 結案

- **acceptor 的最終裁決**（2026-11-20）：**UI DELTA GATE — PASS／ACCEPTED**。唯一的 Blocking Finding（主要操作色偏離 G3）已修正；UI-0 Mock-data Skeleton 正式 ACCEPT。這是 acceptor 的裁決，不是 audit PASS；本 work item 依 Bindings §5 仍是「完成且依 policy 未要求 independent audit」。
- **決定紀錄**：`docs/governance/records/decisions/decision-20261120-ui-delta-gate.md`（由無角色主 session 依 acceptor 指示轉錄；裁決原文在其第 2 節，證據與雜湊在第 3 節）。
- **維持不變**：原有的 Low 與 NOT VERIFIED 項目都維持原狀，本裁決沒有把它們改成 PASS，也沒有擴張驗收結論（決定紀錄第 4 節；證據 README 第 4 節）。
- **Work item 狀態**：完成。剩餘工作（第 8 節）中派工者的瀏覽器量測已補記於第 9 節，acceptor 的 Gate 確認已由上述裁決完成。
- **Git**：沒有 push、沒有開 PR、沒有合併（RB-1）；本裁決也沒有授權這些動作。
- **G-APP**：UI Gate 的阻擋已解除，但 **尚未啟動**；何時依 OC-1 與現行 Bindings 進行 derivation 與 Formal implementation，等待 acceptor 指示。正式 UI 須接入真實後端並完成自己的驗收，Mock-data Skeleton 的 PASS 不等於正式整合 PASS。
