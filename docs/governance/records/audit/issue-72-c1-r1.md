# Issue #72（DOC-5）independent audit — R1, cycle 1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-DOC v2（`docs/governance/records/decisions/derivation-spec-doc.md`：v1 §5 DD-DOC-1～DD-DOC-5、ST-\*、WD-\*、§5.3 DD-DOC-4 保留文字、§6.0 共通規則 E-1～E-8、§14 CL-DOC-1～7；v2 §15.1～§15.7，特別是 §15.2 共通規則與 §15.3 DOC-5 Ticket 表，commit `c91eb00`）→ GitHub Issue #72（body UTF-8 SHA-256 `d60e00b3ff9f5b8d40d8fad4a9037ace59faa6abaf63026b7e7ca7eaaa14772f`，對照 Run 7 事件 257） |
| Subject | 本專用 worktree，detached HEAD `a44cc50`；BASE **`b4ed9c6`**；受審 commit **`63335d5`**（`63335d5387b8a4741fd82fae5d9d7610fd06f70f`，僅修改 `DESIGN.md`：`+122 / -9`）。`c5b4e45` 僅新增 worklog `docs/governance/records/worklog/issue-72.md`；`a44cc50` 為 run record 更新（事件 258），非本審查主體。工作目錄 `DESIGN.md` 與 `git show 63335d5:DESIGN.md` 位元相同 |
| Audit kind | Ticket independent audit，R1，cycle 1（**非** Spec Integration Audit） |
| Role | `primary_reviewer`（agy） |
| 高風險類別與依據 | **H-3**（實驗與宣稱的誠信）、**H-2**（私有資料：只用公開的結果表）；`decision-20261117-high-risk-categories.md` §3.2、§3.3、§5；Minimal Operational Governance v2.2、Bindings m9（m8 起 agy 為首選，Run 7 事件 30） |
| 審查日期 | 2026-11-28 |

## 1. Independence 與 model evidence

### (a) Context independence 四項 properties（治理 §2.3、Bindings §3.3）

| Property | 滿足方式與可核對界限 |
| --- | --- |
| Independent context | 本次為以 `--new-project` 啟動的全新 agy 對話，未繼承 Executor 的對話、推理或結論。自行讀取契約、worklog、受審 `DESIGN.md` 與 diff、四份公開 E1 Lite 結果檔、相關 decision records 與 worklogs，並以獨立腳本重新驗證；Executor worklog 中的所有陳述皆視為待核對主張，不直接採信。 |
| Verifiable binding | 依 Bindings m8（Run 7 事件 30 生效，m9 沿用），agy（O-7）為首選 `primary_reviewer`。本次派工記於 `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 **258**（commit `a44cc50`）。依 Bindings §3.3 (3)，本次派工的 binding 證據（實際 model、log、存取與本 record 原樣複製之 SHA-256）由 dispatcher 於本審查回報後核對並記入 run record；本審查者無法自證，記為 **NOT VERIFIED（NV-BIND）**。 |
| Autonomous access | 於本 worktree 內自主讀取追蹤檔案、檢視 git 歷史／diff，並以 PATH 上的 `python` 執行指定測試與獨立核對腳本。本 worktree 不含 `data/` 與 `.env`；本審查者未存取、列出或搜尋任何 worktree 外的檔案（僅 pytest `--basetemp`、獨立核對腳本與突變測試暫存檔使用本 agy 對話的 scratch 目錄），亦未進行任何網路或 GitHub 呼叫，未執行 `experiments/` 下任何腳本。 |
| Self-written record | 本檔 `docs/governance/records/audit/issue-72-c1-r1.md` 由本 `primary_reviewer` 直接撰寫，為本 worktree 唯一新增之檔案；未修改、stage 或 commit 任何其他檔案。 |

### (b) 實際 models 與 model diversity

- **Executor**：依 Run 7 事件 257、258 及 `worklog/issue-72.md` §2 記載，Executor 為 `gov-executor`（agentId `a7cf3ec13b5d05659`），有效 mapping 為 `claude-opus-5-5`／`high`（worklog 自我觀測 111 則，單一元素）。dispatcher 對 Executor 的正式全程 binding 核對將於本次派工後另記於 run record，不在本受審範圍內，本審查者記為未驗證（NV-BIND）。
- **Primary**：agy，**Gemini 4 Neon (Medium)**（Bindings O-7）；本次實際全程 binding 證據待 dispatcher 核對（NV-BIND）。
- **Model diversity**：因雙方正式 binding 核對皆尚未完成並落入可見證據，**no model diversity claim（目前不主張 model diversity）**。

## 2. 範圍與實際執行的 checks

本審查唯讀檢視了：`.claude/agents/gov-primary-reviewer.md`、`docs/governance/project-bindings.md`、`docs/governance/records/decisions/derivation-spec-doc.md`（§14～§15）、`decision-20261117-high-risk-categories.md`、`decision-20261128-spec-e2-phase-acceptance.md`、`decision-20261128-spec-src-phase-acceptance.md`、`decision-20261128-spec-wx-phase-acceptance.md`、`derivation-e2-stage2-data.md`（§11）、`derivation-spec-src.md`（§12～§14，含 CL-SRC-30）、`derivation-spec-wx.md`（§1～§6、§16）、`docs/governance/records/run/run-20261127-oc1-run7.md`（事件 212～258）、`docs/governance/records/worklog/issue-72.md`、`20261128-e1-run.md`、`20261128-rte-town-convert.md`、`20261128-src-probe-2.md`（§11）、`issue-64.md`（§10、§13）、`docs/governance/records/audit/20261128-e1-run-c1-r1.md`、`experiments/e1_lite/results/{final,pace_only}/e1-results.{md,json}`，以及 `DESIGN.md`（BASE `b4ed9c6` 與受審 `63335d5`）。

| Check／實際指令 | 結果與 evidence |
| --- | --- |
| `git log --oneline -n 10`; `git diff --stat b4ed9c6 63335d5`; `git diff --stat b4ed9c6 a44cc50`; `git diff 63335d5 -- DESIGN.md`; `git status --short` | `63335d5` 僅修改 `DESIGN.md`（`122 insertions(+), 9 deletions(-)`）；`c5b4e45` 僅加 `worklog/issue-72.md`；`a44cc50` 僅加 run record 一行。工作目錄 `DESIGN.md` 與 `63335d5` 位元相同（SHA-256 `04aab6fd569224dc2d965e79d9cde1036ca7e8589fa828c1aeabad704718bd51`，CR 數為 0）；初始 `git status --short` 為空。 |
| `git diff -U0 b4ed9c6 63335d5 -- DESIGN.md \| Select-String -Pattern "^@@"` | 10 個 hunk 全數落於 §11（舊檔 L1394～L1402）、§12（舊檔 L1425～L1454）與 §13 Change Log 表尾新增一列（舊檔 L1515 之後 → 新檔 L1628）。 |
| `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | 輸出為空，計數 **0**（私有資料 gate 通過）。 |
| `git grep -n -E "DESIGN\.md\|README\.md" -- tests src app` | `src/` 與 `app/` 僅為模組註解引用；`tests/` 中讀取 `DESIGN.md` 內容者皆以固定 commit 讀取（`test_e2_analysis_plan_v2.py`、`_v3.py`、`test_e2_groups.py`），無測試讀取現行工作目錄的 §11／§12。 |
| `python -m pytest -q -p no:cacheprovider --basetemp=<agy scratch>/pt1 tests/test_contracts.py tests/test_e1_analysis_plan.py tests/test_e2_analysis_plan.py tests/test_e2_analysis_plan_v2.py tests/test_e2_analysis_plan_v3.py tests/test_e2_groups.py tests/test_pace_table.py tests/test_sources_road_events.py tests/test_streamlit_theme.py` | **exit 0**：`1642 passed in 12.10s`。依派工指示傳入 `-p no:cacheprovider --basetemp=<agy scratch>` 避開 sandbox `.venv/tmp` 權限問題；未執行 `tests/test_app_*.py` 與完整套件（見第 6 節）。 |
| 同上指令加 `-rxX`（`--basetemp=<agy scratch>/pt2`） | **exit 0**：`1642 passed in 9.34s`，無 skipped／xfailed／xpassed。 |
| `git grep -n -E "xfail\|skip\|skipif" -- <上述 9 個測試檔>` | 僅命中 `tests/test_contracts.py:1157` 一行 docstring 說明文字；**0 個** pytest `xfail` 或 `skip` 標記。 |
| 獨立腳本 `python <agy scratch>/audit_verify_72.py` | (1) DD-DOC-4 保留區塊 SHA-256 全數相符：`## 11.` 前全文（`b7c7748e…068f`，含 §3 Mermaid `baa9c213…44b`、§3.1 Mermaid `6bf381c7…8b2`、§8 Algorithm 1 `4d0f167c…74a`）、技術檢查區塊（`b7ed017f…c6e`）、Future Work 行（`0e2050d2…6d9`）、`### 13.1` 至檔尾（`e8d2e24c…e49`）、Change Log 既有 45 非空行全部位元相同；(2) §12 表格：舊表 46 資料列全數保留（40 列位元相同、6 列僅更新狀態子句）、新增 6 列、刪除 0 列（新表 52 資料列）；(3) AC(1)：74 筆 E1 表格列逐字吻合 `final/e1-results.md`（其中 55 筆 `pace_loo` 列亦逐字吻合 `pace_only/e1-results.md`），且逐格與 `final/e1-results.json` 一致（0 誤差，AP-9 違規 0）；§11 內文全部數字皆逐字對應結果檔或屬識別碼／章節／日期；(4) AC(2)／AC(3)：0 違規；(5) §11／§12 引用之全部 31 個檔案路徑皆存在；(6) H-2 掃描 122 新增／修改行：座標樣式 0、本機路徑 0、`data/private` 0、`data/bmw` 0、`sk-ant-` 0、`.gpx`/`.fit` 0、`trip_id` 0、ISO 日期時間 0，日期僅 `2026-11-15`、`2026-11-20`、`2026-11-28`（非騎乘日期）。 |
| 定向突變測試（於 `<agy scratch>/DESIGN_mut{1,2,3}.md` 暫存複本執行同一檢查函式） | 3/3 突變全數抓到：(a) 改動 L1413 儲存格 `8.31` → `8.32` → `ac1_table` 與 `ac1_json` 雙重報錯；(b) L1481 改為正面宣稱「保守估計是 P90 百分位數」→ `ac2_wording` 報錯；(c) L1399 E2 列加入「有效計畫產出率 85%」→ `ac3_e2` 報錯。 |

## 3. AC(1)–AC(5) 與 H-3／H-2 最低核對

### 3.1 DOC-5 AC(1)–AC(5)

- **AC(1) §11 數字逐字取自結果檔（成立）**：
  - 74 筆 E1 Lite 表格列（`DESIGN.md:1413-1437, 1443-1457, 1463-1477, 1487-1505`）由本審查者獨立腳本驗證，100% 逐字等於 `experiments/e1_lite/results/final/e1-results.md`（且 55 筆 `pace_loo` 列亦 100% 逐字等於 `pace_only/e1-results.md`，兩檔 `## Pace trips` 整節位元相同），並逐格對照 `final/e1-results.json` 數值完全一致。
  - §11 內文全部數值（`L1403` `FM-20261120-01`／SHA-256／`min_segments` 30／16 趟；`L1409` 16／16／0／186／0.087；`L1439` 50%／8／8／0／107／0.093；`L1459` 8／8／0／79／0.077；`L1479` 16／9.97%／14.56%；`L1481` 0.20／16／14／3／1；`L1483` 4／1／3／3／0／8／0.057／2／1／0／3）均逐字見於結果檔對應行與 JSON；其餘數字僅為章節號、日期、commit SHA 與規則識別碼。
  - 少於 3 趟的格全數依 AP-9 僅列趟數（`(counts only, AP-9)`），無 MAE／MAPE／平均帶符號誤差。
- **AC(2) §15.2 用語規則全部成立（成立）**：
  - `ETA_safe`／保守估計非 P90 或百分位數、無覆蓋率保證：`DESIGN.md:1481` 明載「保守估計不是 P90，不是任何百分位數，也沒有覆蓋率的保證」，並說明配速行程計數來自建構方式、非獨立檢查。
  - 降雨機率 ≥70% 非官方警特報：`DESIGN.md:1566` 明載「這是本專題自訂的提醒，不是官方警特報」。
  - 不宣稱個人配速比 Google Maps 或一般導航準確，路線引擎時間不代表 Google Maps：`DESIGN.md:1479, 1507` 明確否定。
  - 啟發式門檻（熟悉度、路線引擎欄、路段對應鄉鎮參數）不稱已驗證：`DESIGN.md:1439, 1539, 1560` 均明載「沒有驗證」「不把這些門檻寫成已驗證」。
  - 隱私不宣稱檔案只留在使用者電腦：§11／§12 新增文字 0 命中。
  - 技術檢查／Spike／合成結果不寫成 E1 Lite 或 E2 結果：`DESIGN.md:1394` 明確區分，技術檢查區塊（`L1509-1522`）位元不變。
  - 路線引擎欄僅涵蓋公開地標間路段、非整趟比較：`DESIGN.md:1507` 明確說明並照結果檔記為 `not compared`（`landmarks: null`）。
  - H1 判定照結果檔與 `E1-AP-v1`：`DESIGN.md:1479` 記為 `supported`（16 趟、moving、`C2+C3`，M1 9.97% vs B0 14.56%），明載為開發數字、非事前預測，保留行程只作描述。
- **AC(3) §11 無任何 E2 數字或結論（成立）**：
  - `DESIGN.md:1394, 1399` 維持 E2 為「**尚未執行，NOT RUN**」，明載「本節沒有任何 E2 的數字或結論」，僅引用第一階段凍結紀錄與識別碼（`D-7`、`D-9`、`CL-E2-16`、`E2-AP-v3`、第 4 節、§6.3、§9.7）。
- **AC(4) §12 新列各有依據且與引用紀錄一致（成立）**：
  - `L1539`（E1 Lite 小樣本與啟發式門檻）：對應 `final/e1-results.md` Notes 與 `ANALYSIS_PLAN.md` AP-7～AP-10，數值與描述逐項一致。
  - `L1544`（`TI-S2-ROUTE-WORDING`）：對應 `derivation-e2-stage2-data.md` CL-S2-6 與 `decision-20261128-spec-wx-phase-acceptance.md`，正確區分路線目錄累計長度與路線服務距離，並將 `map_data_date` 寫為「路線服務回報的圖資檔日期」，非 OSM 或路況日期。
  - `L1559`（`TI-SRC-HORIZON`）：對應 `derivation-spec-src.md` CL-SRC-30、`20261128-src-probe-2.md` §11 與 `decision-20261128-spec-src-phase-acceptance.md`，如實寫明一次觀測約取得後 4 天、之後 UNKNOWN（`R3_OUT_OF_COVERAGE`／`R3_FORECAST_UNAVAILABLE`）、6 小時空檔、`-` 不補值、其他時刻 NOT VERIFIED，且明載「不寫成產品可以判定一週內的天氣」。
  - `L1560`（SPEC-WX 對應參數）：對應 `derivation-spec-wx.md` DD-WX-1／2／5、§16.3 與 `issue-64.md` §13.2 C-6，100 m 補點、1 m 邊界、200 m 最近鄉鎮皆標明自訂且未驗證，對應失敗為 `AREA_UNMAPPED` 空值不補值。
  - `L1561`（鄉鎮代號只在南投縣核對）：對應 `20261128-rte-town-convert.md` §3／§7 與 `derivation-spec-wx.md` CL-WX-2 (4)(c)／§16.3，13 個鄉鎮直接核對、其餘 21 縣市未核對，臺中市／嘉義縣／嘉義市預定於 W-E2-WX 核對（尚未執行）。
  - `L1566`（模擬天氣情境 `CL-S2-10`）：對應 `derivation-e2-stage2-data.md` CL-S2-10，包含上限 3 題（已接受設計）、依氣象署格式產生而非氣象署預報、固定來源文字「E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）」、報告分開列、實際題數於 E2 執行後寫。
  - 既有 6 列狀態更新（`L1531, 1532, 1533, 1536, 1538, 1562`）皆保留原限制與原文核心，僅更新或附加現況與紀錄路徑。
- **AC(5) `git diff` 範圍與 DD-DOC-4 保留區塊（成立）**：
  - `git diff b4ed9c6 63335d5` 僅含 `DESIGN.md` 的 §11、§12 與 Change Log 表尾一列（`L1628`）；DD-DOC-4 保留區塊（§3 Mermaid、§3.1 Mermaid、§8 Algorithm 1、§13.1～§13.5、技術檢查表、Future Work）經 SHA-256 核對全部位元相同。

### 3.2 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-2（私有騎乘資料與位置）**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0；§11 引用之數字全部來自 D-11／D-16 已授權進 git 的公開彙總結果檔；122 行新增／修改行經獨立正規表達式掃描不含座標、行程代號、GPX／FIT 檔名、私有路徑、騎乘日期時間或金鑰樣式。
- **H-3（實驗與宣稱的誠信）**：E1 Lite「已正式執行」與所有數字對應 `20261128-e1-run.md`、`20261128-e1-run-c1-r1.md` 及公開結果檔；E2「NOT RUN」對應 Run 7 紀錄與第一階段凍結紀錄；無開啟保留行程的程式路徑（純文件變更）；技術檢查區塊未變、未混寫為實驗結果；全部 §3.3 第 4 項／§15.2 用語規則成立並經定向突變驗證。

## 4. 對 Executor Concerns C-4、C-5 的判定

- **C-4（`familiar`／`unfamiliar` 兩層僅列 `all`、`C1`、`C2+C3` 三組，`C2`、`C3` 分開列於文中指向結果檔）**：**Within contract（非 blocking）**。§15.3 要求呈現「主要表格」，`all` 層已列出全部 5 組，`familiar`／`unfamiliar` 兩層列出對應 §6.2 研究問題核心的整趟、低曲率與山路代理三組，並清楚標示分開的 `C2`／`C3` 見結果檔，無依數值方向挑選列之情事，不需補列。
- **C-5（E2 列句子較 §15.3 字面多出 CL-E2-16 允許錯誤修正與 D-9 項目之限定）**：**Within contract（非 blocking）**。語意與 §15.3 完全一致，且如實反映 `decision-20261128-spec-e2-phase-acceptance.md` §5 與 `CL-E2-16`，避免誤導讀者以為第一階段凍結後 `experiments/e2/` 完全不可變更，符合 §15.2「現況與預期分開寫」精神。
- C-1／C-2（並行 DOC-6 編輯）與 C-3（`TI-SRC-HORIZON` 介面文字，交 DA）依派工不在本審查主體內。

## 5. Findings

**Blocking findings：0。**

### R1-72-01 — Low，non-blocking：Worklog 對 §12 表格列數的計數包含表頭與分隔線

- **證據**：`docs/governance/records/worklog/issue-72.md:75` 與 `:253` 記載「§12 舊表 48 列都還在……新表 54 列」「舊表 48 列全部保留（42 列位元相同，6 列以第一欄比對各恰有 1 列……）」。本審查者獨立腳本實際統計 `DESIGN.md` §12 表格（`L1525-1578`）：資料列為舊表 **46 列**（40 列位元相同＋6 列僅更新狀態子句）→ 新表 **52 列**（新增 6 列、刪除 0 列）；worklog 所記 48／42／54 係將表頭與分隔線（`L1525-1526`）併入「列」與「位元相同」計數。
- **契約影響**：不影響受審 `DESIGN.md`（`63335d5`）的正確性、範圍或 H-2／H-3 誠信，屬 worklog 統計口徑之輕微不精確。
- **Required fix**：無（不延長 cycle，不要求為此修改已提交之 worklog）。
- **Disposition 與 Owner**：Accept-as-is（記錄供知悉）；Owner：**Executor／Orchestrator**（於 P8 結案時知悉即可）。

## 6. NOT VERIFIED／NOT RUN 項目

| ID | 項目 | 狀態與原因 | Required authority |
| --- | --- | --- | --- |
| NV-BIND | 本次 agy 派工（Run 7 事件 258）與 Executor（事件 257）之全程 binding 證據 | 依 Bindings §3.3 (3) 與派工指示，由 dispatcher 於本審查回報後核對並記入 run record；本審查者無法自證，亦不核對 Executor binding。 | Orchestrator（dispatcher） |
| NR-FULL-PYTEST | 完整測試套件 `python -m pytest -q` 與 `tests/test_app_*.py` | **NOT RUN by this reviewer**。依派工與先前記錄（Run 6 事件 35、Run 7 事件 23、212），完整套件與 Streamlit 測試會在 agy sandbox shell 停住；完整套件證據由 dispatcher 另行於 run record 提供（且 SPEC-DOC v2 §15.2 明定純文件變更不要求完整 pytest）。 | Orchestrator |
| NV-PRIV | 私有騎乘資料與 E1 Lite 原始私有輸出（`data/`） | 本 worktree 不含 `data/` 與 `.env` 且受 RB-7 禁止存取；本審查僅核對已由 D-11／D-16 授權進 git 之公開彙總結果表與 `DESIGN.md` 的一致性。 | acceptor（RB-7） |

Verdict: PASS
