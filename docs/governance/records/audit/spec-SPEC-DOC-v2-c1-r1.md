# Spec Integration Audit Record — SPEC-DOC v2（DOC-5～DOC-8，Issues #72–#75），R1，Cycle 1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-DOC v2（v1＋§15＋§16，`docs/governance/records/decisions/derivation-spec-doc.md`：v1 §5 DD-DOC-1～5、ST-\*、WD-\*、HR-\*、§6.0、§8 SDOC-AC1～AC8 與 §8.2 已知不在涵蓋內、§9 tracked items、§14 CL-DOC-1～7；v2 §15.1～§15.7、§16.1～§16.2、CL-DOC-8、CL-DOC-9）→ GitHub Issues #72–#75 → OC-1 §3.1 **AB-12**（及分配予 SPEC-DOC 之 AB-4、AB-10、AB-13 部分） |
| Subject | 本專用 worktree，detached HEAD **`855ed9c`**（`855ed9caa67898a470b6a91492fce3346576756f`）；BASE **`b4ed9c6`**（SPEC-DOC v2 第一部分派工基線）。各 Ticket 最終 subject：#72 `63335d5`、#73 `a5a138d`、#74 `1531dab`、#75 `3da7fd7`＋`12aff6d`。最終文件於 HEAD 與 `12aff6d` 相同（`git diff --quiet 12aff6d HEAD -- DESIGN.md README.md` exit 0）：`DESIGN.md` SHA-256 `2ce722fbdc7ff59535fb547ce9a948a44c0dc5e02124217b251cf31515d86dcd`；`README.md` SHA-256 `4f59cf26ee7e407735179dcb29dc090078b08b04350c05ae5484461474ed9f09` |
| Audit 種類 | **Spec Integration Audit of SPEC-DOC v2，R1，cycle 1**（**非** Ticket audit；不無故重開已結案 Ticket findings） |
| 角色 | `primary_reviewer`（agy） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 **315**（§8.1 含 #72–#75 結案區塊） |
| 高風險類別 | **H-3**（實驗與宣稱的誠信）、**H-2**（私有騎乘資料與位置）；`decision-20261117-high-risk-categories.md` §3.2、§3.3、§5 |
| 審查日期 | 2026-12-03 |

## 1. Assurance（Minimal Governance v2.2 §2.3；Bindings §3.3、§5）

### (a) Context independence 四項 properties

| Property | 滿足方式 |
| --- | --- |
| Independent context | 本審查在以 `--new-project` 啟動之全新 agy 對話執行，未繼承任何 Executor、Design Authority 或 Orchestrator 對話歷史。所有判斷均由本審查者自行讀取契約、決策紀錄、run record、E1/E2 結果檔與最終 `DESIGN.md`／`README.md`，並執行獨立腳本與測試得出；Executor worklogs（`issue-72.md`～`issue-75.md`）僅視為待核對主張。 |
| Verifiable binding | 依 Bindings m8（run record 事件 30，m9 沿用），agy（O-7）為首選 `primary_reviewer`。本次派工（事件 315）之 session binding 證據由派工者於本審查回傳後核對並記入 run record（Bindings §3.3 (3)）；本審查者記為 **NOT VERIFIED（NV-BIND，pending dispatcher）**。 |
| Autonomous access | 於本專用 worktree 內自主讀取追蹤檔案、檢視 git 歷史／diff，並以 PATH 上的 `python` 執行目標測試、README 指令與自寫驗證／突變腳本。本 worktree 不含 `data/` 與 `.env`；全程無網路存取、無 GitHub 呼叫、未執行 `experiments/` 下任何腳本、未存取 worktree 以外之專案檔案（僅本 session 專屬 agy scratch 目錄用於暫存腳本與 pytest `--basetemp`）。 |
| Self-written record | 本檔 `docs/governance/records/audit/spec-SPEC-DOC-v2-c1-r1.md` 由本 `primary_reviewer` 直接撰寫，為本 worktree 唯一新增檔案；未修改、stage 或 commit 任何其他檔案。 |

### (b) 實際 models 與 model diversity

- **Executor（#72–#75）**：依 `run-20261127-oc1-run7.md` 事件 257～315 及各 Ticket audit records（`issue-72-c1-r1.md`～`issue-75-c1-r1.md`），四張 Ticket 之 Executor 均為 `gov-executor`（`claude-opus-5-5`／`high`；正式全程 binding 核對由派工者記錄於 run record，不在本審查主體內）。
- **Primary Independent Reviewer（本 session）**：agy，**Gemini 4 Neon (Medium)**（Bindings O-7；本次實際 binding 待派工者核對，見 NV-BIND）。
- **判定**：**no model diversity claim**（本次派工之 binding 證據尚待派工者核對，不主張 model diversity；context independence 不受影響）。

## 2. 審查範圍與實際執行的檢查

全程於本 worktree 執行，無對外網路請求，未啟動 `streamlit`，未執行 `tests/test_app_*.py` 與完整 pytest 套件（理由見第 6 節 NR-FULL-PYTEST）。

| # | 檢查項目與指令 | 結果與證據 |
| --- | --- | --- |
| C1 | `git rev-parse HEAD`; `git log --oneline b4ed9c6..855ed9c`; `git diff --stat b4ed9c6..855ed9c`; `git status --short`; `git diff --quiet 12aff6d HEAD -- DESIGN.md README.md` | HEAD 為 `855ed9caa67898a470b6a91492fce3346576756f`；初始 `git status --short` 為空；`DESIGN.md` 與 `README.md` 自 `12aff6d` 起無變更（exit 0）。 |
| C2 | 禁止修改路徑檢查：`git diff --name-only b4ed9c6..855ed9c -- src app tests docs/spec docs/requirement docs/proposal docs/grill docs/ui prototype` | 輸出為空，exit 0；`src/`、`app/`、`tests/`、`docs/spec/`、`docs/requirement/`、`docs/proposal/`、`docs/grill/`、`docs/ui/`、`prototype/` 全部未觸及。 |
| C3 | 私有資料與憑證閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` | 計數 **`0`**（exit 0）。 |
| C4 | 目標 pytest（`-q`，前景，`-p no:cacheprovider --basetemp=<agy scratch>/pt1`）：12 個指定測試檔（`test_contracts.py`、`test_e1_analysis_plan.py`、`test_e1_freeze.py`、`test_e2_analysis_plan.py`、`test_e2_analysis_plan_v2.py`、`test_e2_analysis_plan_v3.py`、`test_e2_groups.py`、`test_e2_runner.py`、`test_pace_table.py`、`test_pln_live.py`、`test_sources_road_events.py`、`test_streamlit_theme.py`） | **`2011 passed in 155.00s (0:02:35)`**，exit 0（傳入 `-p no:cacheprovider --basetemp=<agy scratch>` 避開 sandbox `.venv/tmp` 權限問題）。 |
| C5 | 同上 12 個測試檔加 `-rxX`（前景，`--basetemp=<agy scratch>/pt2`） | **`2011 passed in 151.27s (0:02:31)`**，exit 0；無任何 skipped／xfailed／xpassed。 |
| C6 | xfail／skip 標記掃描：`Select-String -Path <12 個測試檔> -Pattern 'pytest\.mark\.(xfail\|skip\|skipif)\|pytest\.(xfail\|skip)\('` | **0 筆命中**（exit 0）。 |
| C7 | README 指令（免網路／金鑰／私有資料）#1 契約 CLI：`$env:PYTHONPATH='src'; .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK`。 |
| C8 | README 指令（免網路／金鑰／私有資料）#2 UI 原型靜態伺服器：啟動 `python -m http.server 8765 --bind 127.0.0.1 --directory prototype`，同指令以 `Invoke-WebRequest http://127.0.0.1:8765/` 探測後停止 | exit 0；`STATUS=200 LENGTH=58429`。 |
| C9 | 獨立驗證腳本 `python <agy scratch>/verify_sia_sdoc_v2.py`（核對 DD-DOC-4 保留區塊 SHA-256、E1 74 列與 E2 30 資料列逐字比對、全文用語與隱私掃描、跨章節一致性掃描） | (1) DD-DOC-4 保留區塊全部位元相同：§3 與 §3.1 兩個 Mermaid 區塊（`955e2402796d3a8c`、`e5bca7a1294263b2`）、§8 Algorithm 1 區塊（`b2bf8bde6e28ca9a`）、`### 13.1` 至檔尾（`e8d2e24c0099436e`）、BASE 檔首歷史區塊、§6.3 原句前綴、§1、§2、Future Work 行、Change Log 既有列均 100% 位元相同；Change Log 恰增 4 列（DOC-5～DOC-8 各一列）。(2) E1 Lite 表格 **74/74 列**逐字吻合 `experiments/e1_lite/results/final/e1-results.md`（0 mismatch）。(3) E2 表格 **30/30 資料列**（含 4 張表表頭則為 34/34 列）逐字吻合 `experiments/e2/results/report-E2FM-20261129-01.md`（0 mismatch），且 `notes-E2FM-20261129-01.md` 三個計數（皆為 0）、H2「不支持 H2」、支出 `US$2.112178` 與累計 `US$2.780174` 全數吻合。(4) 隱私掃描：座標、金鑰、`trip_id`、`.gpx`/`.fit` 檔名於兩檔均為 **0 筆**（`DESIGN.md:1960` `%APPDATA%\Anthropic` 為 §13.4 保留之 SDK 說明文字，非本機路徑）。(5) **跨章節一致性掃描檢出 14 處過時 2026-11-28 陳述矛盾**（詳見 Finding **SIA-SDOC2-01**）。 |
| C10 | 全文用語分類掃描（`DESIGN.md` L1–1770 與 `README.md` 全文） | 全部 §15.2 用語詞表命中（`P90`、`百分位`、`警特報`、`Google`、`已驗證`、`驗證過`、`證明` 等；`DESIGN.md:1939`「只留在版控外」屬 §13.4 保留歷史紀錄）逐筆覆核皆為否定句、Won't／Should 範圍說明、§10 小節標題或歷史紀錄，**0 筆未分類命中**。 |
| C11 | 定向突變驗證（於記憶體暫存複本執行 4 項突變）：M1 §10 E2 改回 NOT RUN；M2 §11 E2 Oracle 違規率 `0/8`→`1/8`；M3 改動 Algorithm 1 第 01 行；M4 §11 E1 數值 `8.31`→`8.32` | **4/4 突變全數捕獲**（`M1=true`, `M2=true`, `M3=true`, `M4=true`）。 |

## 3. Minimal Governance §4.7 五項範圍結論

| # | §4.7 範圍 | 結論與依據 |
| --- | --- | --- |
| 1 | **跨 Ticket invariants** | **不成立（BLOCKING：SIA-SDOC2-01）**。DD-DOC-4 保留區塊不變性、私有資料／憑證閘門（0 追蹤檔、0 洩漏）與 §15.2 全文用語規則（0 未分類命中）均跨四張 Ticket 維持成立；然而「最終文件全文之現況陳述彼此一致」此一跨 Ticket invariant 遭到破壞——DOC-5／DOC-6／DOC-7 於 2026-11-28 撰寫之多個非歷史章節（§3、§4.1～§4.3、§5、§8、§9.1、§9.5～§9.6、§12 L1685）在 DOC-8（2026-12-03）整合後未同步更新，仍載明「E2 Pilot 與正式執行 NOT RUN」「E2 沒有任何結果」「W-E2-WX 尚未取得／NOT RUN」「E2 情境檔尚未建立」「API 支出僅 US$0.205356」「DOC-8 仍在第二部分（正式 E2 之後）」，直接與 DOC-8 更新之檔首、§6.3、§9.7、§10、§11、§12 及 `README.md` 矛盾。 |
| 2 | **Spec-level AC coverage（含分配到之 AB 部分）** | **部分不成立（SDOC-AC2、SDOC-AC4 未滿足；SDOC-AC1、AC3、AC5、AC6、AC7、AC8 成立）**。逐條核對見第 4 節。因 SDOC-AC2 與 SDOC-AC4 存在跨章節矛盾，OC-1 §3.1 **AB-12** 尚不能因本整合版本滿足；分配予 SPEC-DOC 之 AB-4（保守估計用語）、AB-10（隱私與模擬標示文字）、AB-13（測試與私有資料閘門部分）之文件與檢查要件均成立。 |
| 3 | **整合行為（Integration behavior）** | **不成立（BLOCKING：SIA-SDOC2-01）**。SPEC-DOC v2 採分期派工（第一部分 DOC-5～DOC-7 於 2026-11-28；第二部分 DOC-8 於 2026-12-03），各 Ticket 單獨均遵守自身區段分配並通過 R1，但 §16.2 分配予 DOC-8 之區段未涵蓋 DOC-6／DOC-7 所寫之 §3、§4.1～§4.3、§5、§8、§9.1、§9.5～§9.6（且漏改 §12 L1685），致使四張 Ticket 整合後的最終 `DESIGN.md` 呈現前後章節互相否定之整合缺陷。 |
| 4 | **最終 subject coverage** | **成立（含既有 NOT VERIFIED 邊界）**。最終文件自 `12aff6d` 至 HEAD `855ed9c` 未再變更（exit 0）；派工者已於 `d5472eb`（與 HEAD 文件相同）之全新 worktree／venv 執行完整套件 `15841 passed`（run record 事件 314）；本審查者於 HEAD 執行 12 個指定測試檔 `2011 passed`（`-q` 與 `-q -rxX`）、契約 CLI、UI 原型伺服器與全檔腳本核對。 |
| 5 | **Traceability 與 boundary 符合性** | **成立**。`OC-1` → `derivation-spec-doc.md`（v1＋§15＋§16＋CL-DOC-8/9）→ Issues #72–#75 → worklogs／audit records → run record §8.1 追溯完整；未修改任何禁止路徑、未擴張 Must 範圍、未恢復 Scope Reduction、§8.2 已知不在涵蓋內之項目皆未宣稱已處理。 |

## 4. SDOC-AC1～SDOC-AC8（依 v2 判讀）逐條核對

| AC | 判定 | 證據（`file:line` 或指令結果） |
| --- | --- | --- |
| **SDOC-AC1**（DOC-5～DOC-8 依 orch-default §7 結案） | **成立** | `docs/governance/records/run/run-20261127-oc1-run7.md:841-903`（§8.1）載明 #72（事件 263）、#73（事件 269）、#74（事件 273）、#75（事件 315）之 P1～P8 均成立，對應 audit records `issue-72-c1-r1.md`～`issue-75-c1-r1.md` 均為 `Verdict: PASS`。 |
| **SDOC-AC2**（最終兩份文件現況真實性與跨章節一致） | **不成立（BLOCKING）** | `README.md` 全文與 `DESIGN.md` 檔首（`L3-9`）、§6.3（`L830, 909, 921`）、§9.7（`L1305-1371`）、§10（`L1440`）、§11（`L1446-1632`）已更新至 2026-12-03，且無未經證據標為完成／PASS 之項目；惟 `DESIGN.md` §3（`L201, 207, 220-221`）、§3.1（`L251`）、§4.1（`L306`）、§4.2（`L314`）、§4.3（`L381`）、§5（`L405`）、§8（`L1002, 1007, 1018, 1023`）、§9.1（`L1064, 1071, 1123`）、§9.5（`L1237`）、§9.6（`L1257`）、§12（`L1685`）仍殘留 2026-11-28 過時陳述並直接與 DOC-8 章節矛盾（見 **SIA-SDOC2-01**）。 |
| **SDOC-AC3**（How to Run 實測與邊界） | **成立（含 NV 說明）** | 本審查者實測免網路／金鑰／私有資料指令：契約 CLI（exit 0，四項 OK）、UI 原型伺服器（HTTP 200，`58429` bytes）、12 個目標測試檔（`2011 passed`）。全新環境安裝（需 PyPI）本審查者記為 NOT VERIFIED，引用派工者於全新 worktree／venv 執行完整套件 **`15841 passed`**（run record 事件 263、269、273、314）與 DOC-4 `issue-46.md` §8.1 紀錄；Streamlit 入口於本 agy shell 不啟動（見 NV-STREAMLIT-PYPI），引用 `issue-73.md` §8.1 與 `issue-75.md` 健康檢查紀錄；所有需金鑰、私有資料或付費之指令均置於 `README.md:94-98` 與 `DESIGN.md:1430-1442`「需要授權」小節，未標為已驗證。 |
| **SDOC-AC4**（§3／§4.3／§8 對照與最終 §9.7／§10／§11 一致） | **不成立（BLOCKING）** | §3 兩張 Mermaid 圖與 §8 Algorithm 1 程式碼區塊位元相同，結構對照本身正確；但 §3（`L201, 207, 220-221`）、§3.1（`L251`）、§4.3（`L381`）與 §8（`L1002, 1007, 1018, 1023`）中由 DOC-7 於 2026-11-28 所寫的執行狀態陳述（特別是 `L1002`「E2 的 Pilot 與正式執行 NOT RUN，E2 沒有任何結果（§9.7）」及 `L207, 220-221`）與最終 §9.7／§10／§11 直接矛盾（見 **SIA-SDOC2-01**）。 |
| **SDOC-AC5**（用語與隱私全文掃描） | **成立** | C9、C10 全文掃描 `DESIGN.md` 與 `README.md`：`ETA_safe` 不稱 P90／百分位數且寫明無覆蓋保證；≥70% 不稱官方警特報；不宣稱比 Google Maps 準；啟發式門檻不稱已驗證；隱私不宣稱只留本機／電腦上；技術檢查與 Pilot 明確區隔於 E1 Lite／E2 結果；模擬資料標示模擬；H2 僅採報告原句「不支持 H2」（0 筆「證明／否定／proved／refuted」誤用）。0 筆未分類命中。 |
| **SDOC-AC6**（私有資料與憑證） | **成立** | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數 **0**；兩份文件全文掃描座標、行程代號、騎乘日期時間、`.gpx`/`.fit` 檔名與金鑰樣式均為 **0**。 |
| **SDOC-AC7**（範圍、保留文字與 Change Log） | **成立** | `b4ed9c6..855ed9c` 中文件類僅變動 `DESIGN.md`、`README.md`（及治理／交接紀錄），禁止路徑 0 變更；DD-DOC-4 保留文字（Algorithm 1、兩張 Mermaid、§13.1～檔尾、歷史檔首區塊、§6.3 原句、§1、§2、Future Work）經 SHA-256 核對全部位元相同；§13 Change Log 恰增 4 列（`L1766-1769`，DOC-5～DOC-8 各一列）。 |
| **SDOC-AC8**（Tracked items 歸位與 §8.2 排除） | **成立** | SPEC-DOC v2 分配項目均已歸位：`TI-SRC-HORIZON`（`DESIGN.md:5, 1307, 1326, 1359, 1683`、`README.md:15, 105`）、`TI-S2-ROUTE-WORDING`（`DESIGN.md:1668`）、`R1-73-01`（`DESIGN.md:1307`）、`R1-73-02`（§9.2 兩列）、`W-DOC-LIC`/`LIC-2` 出處（`README.md:107-118`、`DESIGN.md:1350, 1631, 1702-1704`）、`CL-DOC-8`/`CL-DOC-9`（`DESIGN.md:909, 1440, 1623, 1701`、`README.md:32`）、`D-36`（`DESIGN.md:1332, 1697`）、`TI-SRC-MULTICOUNTY` 與 `D-31`（`DESIGN.md:830, 1317, 1326, 1340, 1360, 1561, 1687, 1699`）。§8.2 已知不在涵蓋內之項目（`TI-DOC-SPEC-1`、`SPEC-001` 同步、產品 UI 顯示實作 `W-APP-WX`、`TI-APP-PAGEDOC-1`、`Conclusion` Contributions、其他 OS／Python 版本、Mermaid 顯示、Final PPT／Video）均未被寫成已處理。 |

## 5. Findings

### SIA-SDOC2-01 — High，**blocking**：跨 Ticket 整合後 `DESIGN.md` 多處殘留 2026-11-28 過時現況陳述，直接與 DOC-8（2026-12-03）章節矛盾

- **契約依據**：`derivation-spec-doc.md` §8.1 **SDOC-AC2**（最終文件現況真實性）、**SDOC-AC4**（§3／§4.3／§8 與最終 §9.7／§10／§11 一致）；OC-1 §3.1 **AB-12**；Minimal Governance v2.2 §4.7（跨 Ticket invariants 與整合行為）；`decision-20261117-high-risk-categories.md` **H-3**。
- **證據（整合層級新證據，非重開個別 Ticket findings）**：
  1. **E2 第二階段凍結、Pilot 與正式 E2 狀態矛盾**：
     - `DESIGN.md:1002`（§8 對照表前言，DOC-7）：「E2 的 Pilot 與正式執行 NOT RUN，E2 沒有任何結果（§9.7）。」——句末直指 `§9.7`，但 `DESIGN.md:1345-1346`（§9.7）已記載 Pilot 與正式 E2 於 2026-12-03 執行一次，§11（`L1561-1631`）已列出完整結果。
     - `DESIGN.md:220-221`（§3 新模組位置，DOC-7）：`experiments/e2/` 寫「Pilot 與正式 E2 NOT RUN，E2 沒有任何結果」；`experiments/e2_data/` 寫「還沒有對真實的檔執行」（矛盾於 §9.7 `L1342`「已對真實的檔執行」）。
     - `DESIGN.md:1071`（§9.1 模組表 `E2` 列，DOC-6）：「題庫、資料與第二階段凍結尚未完成；Pilot 與正式 E2 NOT RUN」（矛盾於檔首 `L7`、§6.3 `L830`、§9.7 `L1343-1346`、§10 `L1440`、§11 `L1451`）。
  2. **W-E2-WX 與 E2 路況情境檔狀態矛盾**：
     - `DESIGN.md:207`（§3 `T2` 列，DOC-7）：「E2 要用的真實預報（W-E2-WX）NOT RUN。」
     - `DESIGN.md:314`（§4.2 現況，DOC-6）：「E2 要用的真實預報（W-E2-WX）還沒有取得。」
     - `DESIGN.md:1685`（§12 鄉鎮代號列，DOC-5）：「預定：臺中市、嘉義縣、嘉義市在 E2 的真實預報取得（W-E2-WX）時核對；尚未執行」（矛盾於 §9.7 `L1341` W-E2-WX 已於 2026-11-29 執行）。
     - `DESIGN.md:405`（§5 Data 表路況事件情境檔列，DOC-6）：「E2 的情境檔在 W-E2-BANK 撰寫，尚未建立」（矛盾於 §9.7 `L1343` 與追蹤檔 `experiments/e2/bank/road-events-E2-RE-001/003/004.json`）。
  3. **API 累計支出與真實 LLM API 執行範圍矛盾**：
     - `DESIGN.md:1123`（§9.1 LLM API 預算，DOC-6）：「授權之後已使用的是 W-PLN-LIVE-1 的估計 US$0.205356」（漏列 Pilot US$0.46264 與正式 E2 US$2.112178，與檔首 `L8`、§9.7 `L1351`、§11 `L1563` 之累計 `US$2.780174` 不一致）。
     - `DESIGN.md:201`（§3 `PL`）、`L251`（§3.1）、`L306`（§4.1）、`L381`（§4.3）、`L1007, 1018, 1023`（§8 L01／L18／L23）、`L1064`（§9.1 `planner`）：均寫「以真實 API 執行過的只有一次技術檢查（W-PLN-LIVE-1）」，未反映正式 E2 A3（與 Pilot）亦已以真實 API 執行三個 LLM 步驟（與 §9.7 `L1329` 及 §12 `L1675` 不一致）。
  4. **SPEC-DOC v2 自身進度矛盾**：
     - `DESIGN.md:1237`（§9.5 期末必繳項目，DOC-6）：「正依 SPEC-DOC v2 的第一部分（W-DOC-FINAL 的 DOC-5～DOC-7，Issues #72～#74……）更新，E2 的結果、與它相關的限制與 README 的結果摘要在第二部分（DOC-8，正式 E2 之後）」；`DESIGN.md:1257`（§9.6）僅列 `#7～#74` 漏 `#75`。
- **Required fix**：由 **Design Authority** 核准 SIA 修正範圍（延伸至 `DESIGN.md` §3（Mermaid 外）、§3.1（Mermaid 外）、§4.1～§4.3、§5、§8（Algorithm 1 外）、§9.1、§9.5～§9.6、§12 `L1685` 與 §13 Change Log），由 Executor 作 targeted correction，將上述殘留之 2026-11-28 現況陳述全部同步為 2026-12-03（`d5f157b`）事實（嚴格維持所有 DD-DOC-4 保留區塊位元相同），再送 SIA R2 複查。

### SIA-SDOC2-02 — Low，**non-blocking**：次要紀錄與摘要未完全對齊

- **證據**：
  1. `DESIGN.md:1769`（§13 Change Log DOC-8 列）：未補記 `12aff6d` 依 CL-DOC-9 所作之更正、§10 E2 列更新與 D-36 引用（承接既有 R1-75-01）。
  2. `DESIGN.md:211`（§3 `⑥`）與 `DESIGN.md:949`（§7）：僅寫 D-23 接受 E2 四條公開路線，未補充 D-31（E2 實際只用 R1～R3）與 D-36（E2 於無知識庫下執行）。
  3. `DESIGN.md:1375, 1379, 1405`（§10「已驗證的步驟」）：僅提 2026-11-28（`issue-73.md`）執行，未如 `README.md:60` 一併提及 2026-12-03 於 `d5f157b` 再次執行（`issue-75.md`）。
- **Disposition 與 Owner**：不單獨阻擋結案；建議於修正 **SIA-SDOC2-01** 時一併順手對齊。Owner：**Design Authority／Orchestrator（轉交 SIA 修正 Executor）**。

## 6. NOT VERIFIED／NOT RUN 項目

| ID | 項目 | 狀態與原因 | Required authority |
| --- | --- | --- | --- |
| NV-BIND | 本次 SIA 派工（Run 7 事件 315）之 session binding 證據與各 Ticket Executor 全程 binding 證據 | 依 Bindings §3.3 (3) 與派工說明，本次派工之 binding 由派工者於回傳後核對並記入 run record；Executor binding 不在本審查主體內。 | Orchestrator（dispatcher） |
| NR-FULL-PYTEST | 完整 `python -m pytest -q` 套件與 `tests/test_app_*.py` | **NOT RUN by this reviewer**。依派工與既有紀錄（Run 6 事件 35；Run 7 事件 23、41、212），完整套件與 Streamlit 測試會於 agy sandbox shell 停滯。本審查者已執行 12 個指定測試檔（`2011 passed`）；完整套件證據引用派工者於全新 worktree／venv 執行之 **`15841 passed`**（run record 事件 263、269、273、314）。 | Orchestrator |
| NV-STREAMLIT-PYPI | README 全新環境 `pip install`（需連 PyPI）與 `streamlit run app/demo.py`／`app/main.py` 互動啟動 | 本審查者受無網路禁令且 agy shell 啟動 `streamlit` 會停滯，未親自執行；引用 DOC-4（`issue-46.md` §8.1）、DOC-6（`issue-73.md` §8.1）與 DOC-8（`issue-75.md`）之健康檢查與派工者全新 venv 紀錄。 | Orchestrator |
| NV-EXT-URL | `README.md` 與 `DESIGN.md` 內外部 URL（YouTube、GitHub、OSM copyright／fixthemap、data.gov.tw）之即時可用性 | 依 CL-DOC-7 與無網路禁令，不發出任何網路請求（既有 `NV-DOC-EXT`）。 | Design Authority／acceptor |
| NV-PRIV-BILLING | 私有騎乘資料（`data/`）與 Anthropic Console 實際帳單金額 | 本 worktree 無 `data/` 與 `.env`，依 RB-7／RB-3 禁止存取；支出均標明為估計而非帳單。 | acceptor |

Verdict: BLOCKING
