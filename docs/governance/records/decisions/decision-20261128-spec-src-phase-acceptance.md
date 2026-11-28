# Decision record — SPEC-SRC（v1＋v2）的 Design Authority phase acceptance

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-spec-src-phase-acceptance`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md`（事件 241；第 8.1 節；orch-default v2.2 §6、§7 P10） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，blob SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| Spec | **SPEC-SRC v1＋v2**：`derivation-spec-src.md`（第 1～10 節 v1；第 11、13 節 CL-SRC-1～CL-SRC-30；第 12 節 v2；第 14 節 SSRC-AC5～AC14 與 SIA 的 D1～D8）。v1 的 Spec 層級 AC 在第 7 節（SSRC-AC1～AC4） |
| Tickets | v1：#55（SRC-1）、#56（SRC-2）、#57（SRC-3）；v2：#60（SRC-7）、#61（SRC-4）、#62（SRC-5）、#63（SRC-6）、#69（SRC-8）、#70（SRC-9）。Issue 內文的建立雜湊在 run record 第 4 節；本 DA 沒有呼叫 GitHub |
| Lightweight 的 work items | W-SRC-PROBE、W-SRC-STATIONS、W-SRC-APIDOC、W-SRC-PROBE-2（含 TI-P2-1）、W-SRC-STATIONS-CONVERT |
| 受審狀態 | SIA 的 subject `784c792dcc168cb63b14e2acaa97f46930a6858b`；本 record 寫作時 HEAD `d8c55af`。`git diff --quiet 784c792 HEAD -- src/moto_copilot/sources experiments/cwa_probe` 與 SPEC-SRC 的測試檔：exit 0（subject 之後 SPEC-SRC 的程式與測試沒有變更） |
| **結論** | **接受（ACCEPT）SPEC-SRC v1＋v2 的 phase acceptance**，限第 4 節的分配範圍與第 5～7 節的限制；**沒有附加條件**。引用的 SIA closure 是 `audit/spec-SPEC-SRC-c1-r1.md`（agy，cycle 1 R1，`Verdict: PASS`；blocking 0、non-blocking 1 已處理）。SSRC-AC1～AC14 Covered（合成資料與已追蹤紀錄的範圍）。AB-5、AB-10、AB-13 **不記為 PASS**。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不是 release authorization |

## 1. 問題

SPEC-SRC 的九張 Ticket 都已結案、五個 Lightweight 項目都已完成、Spec Integration Audit 判 `Verdict: PASS` 之後，SPEC-SRC 能否作 phase acceptance；接受的範圍與限制；哪些項目仍是 NOT VERIFIED；對 E2 第二階段的影響。

## 2. 裁決

**接受，沒有附加條件。** 理由：

1. **SIA 已 closure。** `audit/spec-SPEC-SRC-c1-r1.md` 以 v1＋v2 為一個範圍（第 14 節的指示），治理 §4.7 的五個範圍與 D1～D8 逐項 PASS，SSRC-AC1～AC14 Covered，第 7 節與第 14.3 節的項目沒有記為涵蓋；最後一行 `Verdict: PASS`。唯一的 finding SIA-SRC-01（Low，run record 第 5 節的表沒有同步）已由 Orchestrator 在事件 240 修正（`fa75208`）。R1 PASS 即 Reviewer closure，不需要 R2。
2. **九張 Ticket 都依 orch-default §7 P1～P8 結案**（run record §8.1），含 SRC-2 的 cycle 2、SRC-6 的 targeted correction（CL-SRC-22～24）與 SRC-9 的 targeted correction（CL-SRC-28）；每個 routing signal 都有 CL（CL-SRC-13～CL-SRC-29）。
3. **跨 Ticket 的不變條件成立**（第 3.3 節本 DA 的核對）：FM-6、`E1-AP-v1`、`FM-20261120-01` 不變；兩個 `prompts.py` 與設定檔自第一階段的 commit `7519dff` 起不變（R-S1）；`7519dff..784c792` 中 `src/moto_copilot/sources/` 的差異只有 `cwa.py`、`dusk.py`、`forecast.py`、`stations.py` 與站點快照，都對應到已結案的 SRC Ticket 或 W-SRC-STATIONS-CONVERT（R-S2）；私有資料的追蹤數 0。
4. **未決的 design ambiguity：沒有。** SIA 沒有提出 routing signal。
5. **未結的 tracked items 都有 owner**（第 6 節），沒有一項是 SSRC-AC 的未完成部分。
6. **Reviewer path。** Ticket 的 R1 與 Lightweight 的 audits 由 agy；SIA 由 agy（事件 240 的 binding：conversation `fb781104-…`，model 只有 `gemini-4-neon-medium`）。Executor 都是 `claude-opus-5-5`／`high`。本 record 不主張 model diversity。
7. **不需要 escalation**；phase acceptance 不需要 acceptor。

## 3. P10 的核對

### 3.1 所引用的 Spec Integration Audit closure record

| 項目 | 內容 |
| --- | --- |
| Closure record | `docs/governance/records/audit/spec-SPEC-SRC-c1-r1.md`（commit `fd9cb82`）；153 行；最後一行 `Verdict: PASS` |
| SHA-256 | `69c3d5c4b7f5371d98c9aba7d476e5c6e5aa8eda1fb35807cc617e07f82efd23`（本 DA 以 `git show HEAD:<path> \| sha256sum` 重算，等於事件 240 所記） |
| Subject | `784c792`，BASE `7519dff` |
| Binding | 事件 240（派工者核對） |
| SIA 的 NOT VERIFIED | (1) SIA 派工的 binding——事件 240 已補足；(2) D5 中 repo 外原始檔的重算——本 DA 補足雜湊的部分（第 3.3 節）；(3) D7 的完整套件——派工者的 `ptsrc`（`784c792`，`15725 passed`，事件 241）；(4) 第 14.3 節的項目——照原樣保留（第 5 節） |

### 3.2 Ticket 與 Lightweight 項目的 closure

| 項目 | 結果 |
| --- | --- |
| #55 SRC-1、#56 SRC-2、#57 SRC-3、#60 SRC-7、#61 SRC-4、#62 SRC-5、#63 SRC-6、#69 SRC-8、#70 SRC-9 | run record §8.1 的 P1～P8 都成立（含 correction cycle 與 R2） |
| W-SRC-PROBE | audit PASS（事件 159） |
| W-SRC-PROBE-2（含 TI-P2-1） | audit PASS（事件 196、221） |
| W-SRC-STATIONS-CONVERT | audit PASS（事件 213） |
| W-SRC-STATIONS、W-SRC-APIDOC | 依它們的契約不需要 audit（只有下載與紀錄） |

### 3.3 本 DA 在 HEAD `d8c55af` 親自執行的檢查

| 檢查 | 結果 |
| --- | --- |
| `git diff --quiet 784c792 HEAD -- src/moto_copilot/sources experiments/cwa_probe tests/test_sources_*.py tests/test_cwa_probe.py`（逐檔列出） | exit 0 |
| `git diff --quiet 7519dff HEAD -- experiments/e2/prompts.py src/moto_copilot/planner/llm/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py experiments/e2/manifest.py` | exit 0（R-S1） |
| `git diff --name-only 7519dff 784c792 -- src/moto_copilot/sources` | `cwa.py`、`dusk.py`、`forecast.py`、`snapshots/stations-cpc-20261128.json`、`stations.py`（R-S2：SRC-5～SRC-9 與 W-SRC-STATIONS-CONVERT） |
| `git diff --quiet 774dfcc HEAD -- experiments/freeze experiments/e1_lite/ANALYSIS_PLAN.md` | exit 0 |
| 站點快照 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json` 的 blob SHA-256 | `b9282ad847502f85a1b19a68596f9e678aa85b7c1a996243df6bd12e515e65d1`（等於 W-SRC-STATIONS-CONVERT 的紀錄） |
| **D5 的補足**：repo 外公開原始檔的 SHA-256（只算雜湊，沒有讀出內容） | `../src-stations-raw/stations-6065.json` `f5fc0551…7e9d`、`../cwa-probe-raw/apidoc/apidoc-v1.yaml` `7147380d…3487`、`../cwa-probe-raw/run3/01-F-D0047-021.json` `7f17a3d2…6ae3`、`02-F-D0047-023.json` `03a91aea…20a6`、`03-A-B0062-001.json` `b0ae13a2…89bf`——都等於對應的 worklog 與摘要 `probe-20261128-3.json` 所記的值。所以紀錄中的解析結果與計數屬於同一批位元組；計數本身沒有由本 DA 重算（NOT VERIFIED 的部分縮小為「計數的重算」） |
| `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` | 0 |

pytest：本 DA 沒有另外執行；依派工者的 `ptsrc`（HEAD `784c792`，`15725 passed`）與 `784c792..d8c55af` 沒有 SPEC-SRC 的程式變更（上表第一列）。

## 4. 分配到的 AB 部分與狀態

| AB | 本 Spec 的部分 | 狀態 |
| --- | --- | --- |
| AB-5 | 預報與暮光終的取得與解析（SRC-1、SRC-4、SRC-5、SRC-7～SRC-9）；「至少一次以真實授權碼取得的預報回應紀錄（不含授權碼）」：W-SRC-PROBE、W-SRC-PROBE-2 | 本 Spec 的部分完成；**AB-5 不記為 PASS**（規則 3 的產品判定屬 SPEC-WX，產品中真實預報的端到端使用屬 W-E2-WX 與介面） |
| AB-6 | 加油站的資料（SRC-6、W-SRC-STATIONS-CONVERT）；路況事件的模擬情境（SRC-3） | 本 Spec 的部分完成；AB-6 的其他部分（沿線檢查點、逐段油量）屬其他 Spec |
| AB-10 | NFR1（來源與快照的出處）、NFR4（缺漏是 UNKNOWN）、NFR5（模擬的標示） | 合成資料與已追蹤紀錄的範圍內成立；**不記為 PASS** |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance | 本 Spec 的部分完成；**AB-13 不記為 PASS** |

## 5. NOT VERIFIED、BLOCKED（照原樣帶到之後）

- **第 14.3 節的全部項目**：E2 的真實預報（W-E2-WX，尚未執行）與凍結資料（W-E2-DATA）；可判定規則 3 的預報期間只有一次的觀測（CL-SRC-30、TI-SRC-HORIZON）；南投縣以外 42 個鄉鎮代號的回應結構；CL-SRC-28 的真實情形；`LocationName` 的篩選效果；`timeFrom`／`timeTo` 中 `:` 不編碼；`營業中` 的 `3` 的意義；服務區旗標 0 的原因；授權代碼 1 對應條款的推定；AB-5 的 PASS；Live Mode 的即時取得（W-PLN-ACQ）與介面的接線（W-APP-WX）；TDX、警特報。
- **D5 的計數重算**：雜湊已由本 DA 核對相同（第 3.3 節），計數照 worklog 與 audit 的紀錄，沒有重算。
- 任何資料值的正確性（暮光終的時刻、降雨機率的準確度）：不在本 Spec，也沒有被宣稱。

## 6. 交接的 tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| TI-SRC-HORIZON | 規則 3 只能在預報有值的期間內判定；`DESIGN.md` 的 Limitations 與介面說明（CL-SRC-30 (5)） | DA → W-DOC-FINAL | 文件定稿時 |
| TI-69-2 | 鄉鎮資料集（南投縣以外）的回應結構 | W-E2-WX（`parse_forecast` 拒絕時停止並 route 至 DA） | W-E2-WX |
| TI-70-2 | W-E2-WX 記錄每個回應的取得時刻（CL-SRC-28 (4)） | W-E2-WX | W-E2-WX |
| TI-61-2 | 模擬預報的標示與 `EV-FORECAST` | W-E2-DATA（E2D-2）、WX-5 | W-E2-DATA |
| TI-57-1、TI-57-2 | 路況情境檔（空的 `events`、`event_id` 的寫法） | W-E2-BANK | W-E2-BANK |
| TI-57-3、TI-PLN-TL3-1 | 呼叫者讀檔後傳入位元組 | W-PLN-ACQ／W-APP-WX | 之後 |
| #63 的紀錄 | `營業中` 的 `3` 與 license 代碼 1 的意義（NOT VERIFIED） | DA（若之後要對外陳述） | W-DOC-FINAL |
| SIA-SRC-01 | run record 第 5 節的表同步 | Orchestrator | 已在事件 240 處理 |
| TI-E2-EOL-1 | `tests/test_e2_oracle.py` 的換行假設（不屬本 Spec，記錄供參考） | Orchestrator → Executor | 測試維護 |

## 7. 對 E2 第二階段的影響

- **可以使用**：`sources.forecast`（含 46 個代號、較短的第一個時段）、`sources.dusk`、`sources.stations`、`sources.road_events`、`sources.cwa` 與站點快照 `stations-cpc-20261128.json`，作為 W-E2-WX、W-E2-DATA（E2D-2）、WX-5 的輸入；它們的版本就是第二階段比較時 R-S7 對應的已結案 Ticket。
- **第二階段之前不得再修改**這些檔，除非依 R-S2 (a) 的錯誤修正（DA 的 decision record＋independent audit）；任何修改也使本 record 的接受只涵蓋修改之前的版本，修改的 Ticket 自己再經 audit。
- **W-E2-WX 的條件**：CL-SRC-19 (2)、(3) 的寫法（`ElementName` 篩選、不給 `LocationName`）、CL-SRC-26～28、CL-SRC-30（題目的期間）；縣市是南投縣、臺中市、嘉義縣、嘉義市（`derivation-e2-stage2-data.md` CL-S2-7）。
- **暮光終表**：`../cwa-probe-raw/run3/03-A-B0062-001.json`（SHA-256 `b0ae13a2…89bf`）是 W-E2-DATA 的輸入，本 record 已核對它的雜湊與紀錄相同。

## 8. 是否改變 accepted 語義、boundary、authority、escalation

不改變 accepted 語義；在 OC-1 boundary 內；phase acceptance 屬 DA，本 record 沒有取得或代行任何 acceptor 的授權；**沒有 escalation**（E-DA/D1、D2 都不成立）。

## 9. 狀態（分開陳述）

| 對象 | 狀態 |
| --- | --- |
| SPEC-SRC v1＋v2 | **phase-accepted**（本 record） |
| AB-5、AB-6、AB-10、AB-13 | 不記為 PASS（第 4 節） |
| 第 14.3 節的項目 | NOT VERIFIED／BLOCKED（第 5 節） |
| OC-1 | 未完成 |

## 10. 執行紀錄

本 DA 只讀了已追蹤的檔、git 歷史，並以 `sha256sum` 計算 repo 外五個公開原始檔的雜湊（沒有讀出內容）；沒有讀取、列出或搜尋 `data/`、`.env`，沒有讀 GPX 或保留行程；沒有網路、GitHub、API 或 LLM 呼叫；沒有執行 `experiments/` 下的腳本。本 record 只新增本檔，以 `git commit --only` 提交；沒有修改 run record。

Decision: SPEC-SRC v1＋v2 phase acceptance — ACCEPT（無附加條件；引用 SIA closure `audit/spec-SPEC-SRC-c1-r1.md`，agy，`Verdict: PASS`，SHA-256 `69c3d5c4…ef23`）。九張 Ticket 與五個 Lightweight 項目都已結案；D5 的原始檔雜湊由本 DA 核對相同，計數的重算仍 NOT VERIFIED；第 14.3 節的項目照原樣保留；AB-5、AB-6、AB-10、AB-13 不記為 PASS；對第二階段：這些模組與快照可以作為輸入，之後只允許 R-S2 (a) 的錯誤修正；沒有 escalation。
