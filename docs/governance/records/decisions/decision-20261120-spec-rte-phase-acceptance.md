# Decision record — SPEC-RTE v1 的 Design Authority phase acceptance

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261120-spec-rte-phase-acceptance`（v1） |
| 日期 | 2026-11-20 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第三個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261118-oc1-run3.md`（第 5 節 frontier 第 16 列；事件 106 之後；orch-default v2.2 §5「phase acceptance」、§7 P10） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`DESIGN.md`、`docs/spec`、`docs/cr`、`docs/requirement`、`docs/ui` 自 `873e37a` 起沒有變更（本 DA 以 `git diff --quiet 873e37a..HEAD` 核對，exit 0） |
| Spec | **SPEC-RTE v1**：`derivation-spec-rte.md`（HEAD 上的 SHA-256 `0e273acf27131507f7d3b59f37736bd304a937828d799abd35c1355fc50c56ed`；最後一次修改是 `d0ed355` 追加的 CL-RTE-5；`457146d..HEAD` 只有 19 行新增、0 行刪除，全是第 13 節）＝第 2 節引用的段落＋第 4 節 DD-RTE-1～3、SG-1～6、RC-1～4、FP-1～7、WP-1～4、CN-1～4、RS-1～8、CS-1～4、SP-1～3 與第 4.10 節＋第 6 節 RTE-1～RTE-4 與 E-1～E-7＋第 8 節 SRTE-AC1～SRTE-AC6＋第 13 節 CL-RTE-1～CL-RTE-5。CL 的完整依據：`decision-20261119-issue26-qda.md`（CL-RTE-1）、`decision-20261119-issue26-qda-escalated.md`（CL-RTE-2，E-DA/D2 的 escalated mapping）、`decision-20261119-issue26-qda3.md`（CL-RTE-3）、`decision-20261120-issue26-qda4.md`（CL-RTE-4）、`decision-20261120-issue25-qda.md`（CL-RTE-5）；FA `ruling-20261119-issue26-c1.md`（SHA-256 前 16 碼 `1a28c1d70f65cde3`） |
| Tickets | #24（RTE-1）、#25（RTE-2）、#26（RTE-3）、#27（RTE-4）。Issue 原文的建立雜湊在 run record 第 4 節；本 DA 沒有 Issue 原文檔、沒有呼叫 GitHub，所以**沒有重算**（SIA C13 以 pack 所附原文核對過；第 9 節 NV-ISSUE-RTE） |
| 受審狀態 | branch `oc1-run3-e1-rte`，HEAD `d6e79289b29e8f3e4084854b150b6f5c6080e100`（`git rev-parse HEAD` 核對；開始時 `git status` 乾淨） |
| 依據的條文 | 治理 §1.2、§2.1、§2.4、§2.5、§3.8、§4.4、§4.7、§5.1、§5.3；orch-default v2.2 §5、§7（P1–P10）；Bindings m3 第 2.5、2.6、3.1（R-PR）、3.3（O-6）、5、7 節；OC-1 §2.1、§3.1、§3.2、§4.1、§5 |
| **結論** | **接受（ACCEPT）SPEC-RTE v1 的 phase acceptance**，限第 5 節所列的分配範圍與第 6～9 節的限制。**AB-5 不是 PASS**（W-RTE-TOWN BLOCKED，SB-3，acceptor）；§8.2 的項目不記為已涵蓋；NV-RTE-1、NV-RTE-2 維持 NOT VERIFIED（acceptor，RB-7）。Phase acceptance 只依合成資料與程式閱讀，**不是真實資料上的驗證**。F-SIA-RTE-01、F-SIA-RTE-02 都是 non-blocking 的 tracked items，本 record **不授權任何程式變更**（第 4 節）。不改變 accepted 語義；在 OC-1 boundary 內；phase acceptance 本身不需要 acceptor；沒有 escalation。SPEC-RTE 不改動 FM-6 範圍內的任何檔案，對 E1 Lite 的凍結沒有影響（第 7 節）。不是 release authorization、不是 run completion、不是 OC-1 completion；不變更 Issues #24～#27 |

## 1. 問題

依治理 §3.8 與 orch-default §7 P10：SPEC-RTE 的四張 Ticket 都已結案、另外派工的 Spec Integration Audit 判 `Verdict: PASS` 之後，SPEC-RTE 能否作 phase acceptance——跨 Ticket invariants、整合行為、累積 evidence 與未結 follow-ups 是否足以接受；接受的範圍與限制；SIA 的兩項 Low finding 如何處置、由誰承接；哪些事項移交給之後的 gaps；對 E1 Lite 與 FM-6 程式指紋有無影響。

## 2. 裁決

**接受。** 理由：

1. **SIA 已 closure（P10 的前半）。** `audit/spec-SPEC-RTE-c1-r1.md` 是 SPEC-RTE cycle 1 的 R1 Spec Integration Audit，最後一行 `Verdict: PASS`，沒有 blocking finding；R1 PASS 即為 Reviewer closure，不需要 R2（治理 §4.4）。執行者是 R-PR 的 Claude path（Opus 5.5／`high`，`gov-primary-reviewer`）：同一派工先交 Codex，Codex 回報 usage limit、沒有寫 record、沒有 verdict（事件 104）；依 Bindings O-6 與 Profile v2.4 §6 條件 4 改派（事件 105），fresh context，派工者核對觀測集合只有 (`claude-opus-5-5`, `high`)（事件 106）。這是 Bindings 已宣告的 mapping，不是豁免或降級；record 的 (b) 欄記「無 model diversity」，依 Bindings 第 5 節不宣告 diversity 關係、不記 `diversity_lost`。Record 自述「binding 由派工者在事件 103 之後的派工事件記錄」，事件 106 即此紀錄，且所記的 SHA-256 等於本 DA 重算值（第 3 節）。本 record 引用之，不豁免、不取代它；**不**引用任何 Ticket audit record 作為 SIA closure。
2. **四張 Ticket 都依 orch-default §7 P1–P8 結案**（run record §8.1），P9 留在 phase 層，由 SIA 與 SRTE-AC2 的整合測試滿足（第 3 節）。
3. **跨 Ticket invariants 與整合行為**在 SIA 的審查與本 DA 的獨立核對中都成立，限於合成資料、離線與本 Spec 寫定的範圍（第 3 節）。
4. **SRTE-AC1～SRTE-AC6 都有 evidence 且判為 PASS**（各依其限定範圍），合起來涵蓋 `derivation-spec-rte.md` §7 分配給本 Spec、可以由 Tickets 完成的 AB 部分（第 5 節）。本 DA 在 HEAD `d6e7928` 重跑的 gates 與 SIA 的結果一致。
5. **§7 中唯一沒有 Ticket 的分配部分**——AB-5 的路段對應鄉鎮——在 derivation 中就明定為 BLOCKED 的 work item（W-RTE-TOWN，SB-3），不是 Ticket，也不是 SRTE-AC 的一部分；derivation §7 同時寫明它完成前 AB-5 不得記為 PASS。所以它不阻擋 phase acceptance，但它仍是 SPEC-RTE **未完成的分配義務**（required authority = acceptor），本 record 不把它記為已涵蓋。這與 SPEC-E1 phase acceptance 對 W-E1-FREEZE 的處理相同。
6. **未結 follow-ups 都有 owner 與 required authority，沒有任何一項是 SRTE-AC 的未完成部分**（第 6 節）。沒有影響本 Spec 完成的未決 design ambiguity：Ticket 執行中 route 給 DA 的 Q-DA-26-1、26-3、26-4、25-01 與 C-25-3 都已有 decision record（CL-RTE-1～CL-RTE-5）；#27 沒有 routing signal；SIA 沒有新的 routing signal。
7. **不需要 escalation。** Phase acceptance 的後果可由現有 evidence 裁決（E-DA/D1 不成立）。本 run 中 DA 對 SPEC-RTE 的先前決定被實質爭議的一題（Q-DA-26-1）已依 E-DA/D2 由 escalated mapping 裁決（CL-RTE-2）；FA ruling `ruling-20261119-issue26-c1.md` 是 R1-26-01 的 implementation 與 routing 處置，沒有推翻 DA 的設計決定。「SPEC-RTE 能否 phase-accept」這一題本 DA 先前沒有作過決定，也沒有 FA ruling 或 Reviewer finding 爭議它（E-DA/D2 不成立）。

## 3. P10 的核對

### 3.1 所引用的 Spec Integration Audit closure record

| 項目 | 內容 |
| --- | --- |
| **Closure record** | `docs/governance/records/audit/spec-SPEC-RTE-c1-r1.md` — Spec Integration Audit of SPEC-RTE，cycle 1，R1；`primary_reviewer`（Claude path，R-PR substitution）自寫；最後一行 `Verdict: PASS` |
| Closure record 的 SHA-256 | `162e8388b19b3069e2c79fda490aee29058925ffb4b370eb2f8e40d1c54ad1ad`（本 DA 以 `git show HEAD:<path> \| sha256sum` 與工作目錄檔案核對，兩者相同，且等於 run record 事件 106 所記；commit `d6e7928`） |
| **Subject** | BASE `e5a7559d1272bf0d12af286bed288c3d42ec5971`，HEAD **`cfb92af3370c6f961e7089d5577144dd49308172`** |
| 範圍 | 治理 §4.7 的五個範圍逐項判定（record 第 4 節；第五範圍只核對本 Spec 的分配一致，全 boundary 核對未到期）；SRTE-AC1～SRTE-AC6（第 3 節）；§7 分配逐項（第 4.2 節）；CL-RTE-1～CL-RTE-5 與各 DA record 指定給 SIA 的核對項目 |
| Flow | R1 PASS → closure。沒有 R2、Alternate 或 FA；獨立 audit instance，不是任何 Ticket audit 的 R3；Ticket 的 R1 沒有兼作 SIA（SPEC-RTE 有四張 Ticket，fast path 不適用） |
| Subject 與目前 HEAD 的關係 | `git diff --name-status cfb92af..d6e7928` 只有 `audit/spec-SPEC-RTE-c1-r1.md`（新增）與 `run/run-20261118-oc1-run3.md`（修改），都是 Bindings 第 7 節的 record-only paths（orch-default §7 P7） |

### 3.2 Ticket closure（SRTE-AC1）

| Ticket | 最後有效 Ticket audit record | 受審 subject | 實作 commits | P8 |
| --- | --- | --- | --- | --- |
| #24 RTE-1 | `audit/issue-24-c1-r1.md`（`Verdict: PASS`；事件 75） | `7a306d1` | `5c35109` | `46921c0` |
| #26 RTE-3 | cycle 2 `audit/issue-26-c2-alt.md`（`VERDICT: CLOSURE`；事件 91；cycle 2 經 FA ruling 授權；R1／R2 的 `Verdict: BLOCKING` 與 cycle 1 Alternate 的 `UNRESOLVED` 保留不覆寫） | `e6e0de2` | `516a0f4`、`e772d3f`、`9edea76`、`dba8937` | `37c72e6` |
| #25 RTE-2 | `audit/issue-25-c1-r1.md`（`Verdict: PASS`；事件 96） | `9386155` | `8cc1e7a` | `aceb679` |
| #27 RTE-4 | `audit/issue-27-c1-r1.md`（`Verdict: PASS`；事件 101） | `f2dfa81` | `33a7d15` | `0672d03` |

- 四個 subject、SIA 的 BASE 與 HEAD、`457146d`、`873e37a` 都是 HEAD 的祖先（本 DA 以 `git merge-base --is-ancestor` 核對）。`git diff --name-only f2dfa81..HEAD -- src tests experiments` 為空：最後一張 Ticket 結案之後沒有任何非 record delta。
- 九份 Ticket audit records（#24 一份、#25 一份、#26 六份、#27 一份）的最後一個非空行本 DA 已逐一讀過，SHA-256 與 run record 所記相同；五份 DA records 與 FA ruling 的 SHA-256 也與 run record 所記相同。
- #26 的 closure 是 cycle 2 Alternate 依治理 §4.4 把剩餘行為改判為 Low／non-blocking（N-1）的分類判斷，其依賴的契約語義由 CL-RTE-4 寫定；不是 deferral。本 DA 不重新分類它。
- `e5a7559..HEAD` 的非 record delta 只有 10 個檔：`routes/__init__.py`（M，只增加匯出）、4 個新程式模組、5 個新測試檔；沒有修改任何既有測試。

**SRTE-AC1：PASS。**

### 3.3 跨 Ticket invariants 與整合行為

| # | Invariant | Evidence | 判定與限制 |
| --- | --- | --- | --- |
| I-1 | RTE-1 的路段原樣被 RTE-2 使用；RTE-4 只經 `build_catalog` 重建；RTE-3 依 RS-3 直接沿 leg 取樣 | SIA §4.1 第 1 列、probe C17 | 成立 |
| I-2 | SG-5 只有一個解析點（`parse_category_scheme`），RTE-1、RTE-2、RTE-4 共用；RI-1 的比較逐字元 | SIA §4.1 第 2 列 | 成立 |
| I-3 | `catalog_version` 依 RC-3 範圍與 `builder = "rte-1"`；RI-2 重建後版本不同；站原始座標未改變任何紀錄時版本不變屬設計（CL-RTE-5） | SIA §4.1 第 3 列、probe C19 | 成立 |
| I-4 | CL-RTE-1 的後置條件在 RTE-2～RTE-4 一致：固定原因、無值、`__cause__`／`__context__` 為 `None`；RI-1 與 RI-3 彼此不是子類 | SIA C16（46 次全無 chain、無標記）、§4.1 第 4 列 | 成立。RTE-1 依 CL-RTE-1 第 4 項不在其列（F-SIA-RTE-01，第 4 節） |
| I-5 | 類別與 `pace.classify` 一致；投影與途經點的距離與 SPEC-R1 是同一個 `nearest_on_shape`；`ridden_share_pct` 的取整符合 RS-6 | SIA SRTE-AC4、probe C17、C18 | 成立。S42 依 CL-RTE-2 的有條件讀法 |
| I-6 | Fail closed：不合格輸入報錯、不略過加油站、不給預設類別、類別不一致時沒有目錄可交給 `compute_eta`、`null` 只在 RS-2 的情形；極大門檻（R1-24-N01）在產品路徑上以模組錯誤終止 | SIA SRTE-AC3、C20 | 成立（合成輸入與程式路徑範圍） |
| I-7 | 隱私與範圍：`routes` 新程式沒有檔案 I/O、網路、log；例外訊息不含座標；§6.0「不得修改」的路徑在整個 Spec diff 中沒有變更 | SIA C8、C9、C15、C16；本 DA 重核 `git diff --stat e5a7559..HEAD` 對這些路徑為空 | 成立 |
| I-8 | 用語（E-7）：沒有 P90 或百分位、沒有優於 Google Maps 或一般導航的宣稱、門檻與 FP-4 不寫成已驗證、`ridden_share_pct` 不寫成騎過同一條路 | SIA C21；本 DA 限定在四個新模組的搜尋：`p90`、`percentil`、`google`、`validated`、`verified`、`guarantee` 只有 `coverage.py:27` 的否定句「It does not guarantee that the rider rode the same road」 | 成立 |

**整合行為。** `tests/test_integration_rte.py` 的兩個 SRTE-AC2 測試實際經過 `get_route`（Snapshot Mode 的合成快照；合成目標 GPX 位元組）→ RTE-1 → RTE-2 → RTE-3 → RTE-4 的守門與重建 → `pace.compute_eta`，`validate_route_catalog` 與 `validate_eta_output` 都是 `[]`，`breaks` 含 `waypoint` 與 `turnaround` 各一筆；沒有手寫的中間結果（SIA SRTE-AC2、§4.3）。這些結果**只證明程式在合成資料上的行為**，不描述產品在真實路線、真實配速行程或真實加油站資料上的表現（第 8 節）。

### 3.4 本 DA 在 HEAD `d6e7928` 親自執行的 gates

| 指令／檢查 | 結果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q -rxX -p no:cacheprovider` | **4790 passed in 228.45s**，exit 0；沒有 xfailed／xpassed／skipped 的摘要行（直譯器 Python 3.11.2）。等於 SIA C2／C3 與 run record 事件 100 的 4790 |
| `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`data contracts v0.3`；derived_segments、route_catalog、pace_table、eta_output 都 OK |
| `grep -rnE "pytest\.mark\.(xfail\|skip)\|importorskip\|xfail\(\|pytest\.skip\|skipif" tests/` | 0 筆 |
| `git ls-files` 中 `data/` 開頭、`.gpx`、`.fit`、`.key`、`.env`（含變體）的路徑計數（只比對路徑字串，只印數量） | 0 |
| `git diff --stat e5a7559..HEAD` 對 `contracts`、`ingest`、`pace`、`routing`、`routes/catalog.py`、`experiments`、`DESIGN.md`、`README.md`、`docs/spec`、`docs/ui`、`docs/cr`、`docs/requirement`、`prototype`、`pyproject.toml`、`CLAUDE.md`、`AGENTS.md`、`.claude`、Bindings | 空 |
| `experiments/e1_lite/`、`ingest`、`pace`、`contracts` 是否匯入 `moto_copilot.routes` | 沒有（限定路徑的搜尋，0 筆） |
| `experiments/freeze` 是否存在 | 不存在 |

## 4. SIA findings 的處置

兩項都是 Low、non-blocking，SIA 的分類本 DA 同意，不重新分類。依治理 §1.2，non-blocking finding 產生的後續事項在 acceptor 接受並授權前只是 tracked items，不得作為新工作執行；屬 OC-1 boundary 內、由 DA 之後 derive 進某份 derived contract 的，以該 derivation record 的 boundary determination 為據。**本 phase acceptance 不授權任何程式或測試的修改**：兩項都不是 SRTE-AC 的未完成部分，也不影響任何 AB 分配部分的判定。

| Finding | 事實核對 | Disposition | Owner／required authority |
| --- | --- | --- | --- |
| **F-SIA-RTE-01**（直接呼叫 RTE-1 `segment_route` 時，若呼叫者正在處理另一個例外，`SegmentingError` 的 `__context__` 是該例外） | 本 DA 核對 `segmenting.py`：沒有任何 `try`／`except`，所有 `raise SegmentingError(...)` 都是固定字串，只帶通過契約 2 樣式的 `route_id`、方向與 `seg_index`；所以 `__context__` 只可能是呼叫者自己的例外，不是 `routes` 從路線資料產生的內容。CL-RTE-1 第 4 項明定 `AdoptedRoute` 不在其列，RTE-1 的門檻字串也不在其所列的對象內；DD-RTE-3 的「例外訊息不含座標」成立。產品路徑經 `build_catalog`／`rebuild_catalog` 時 chain 為 `None`（SIA C16） | **不是契約違反；不需修正；不授權修正。** 記為 **TI-RTE-SIA-01**，交 G-PLN：(1) 主程式以 `build_catalog`／`rebuild_catalog` 取得路線目錄，不直接把 `segment_route` 的例外連同其 chain 送進 log、LLM 的輸入或畫面（與 C-24-2 同類）；(2) G-PLN 的 derivation 若判定需要 RTE-1 也清除 chain，那是 SPEC-RTE 的 clarification 或修訂（治理 §5.3 第 2 類），由該 derivation record 寫明並另立 Ticket，不在本 record 內決定 | **DA**（G-PLN derivation）。若 G-PLN 之外要單獨進行，屬 non-blocking finding 的後續事項，需 **acceptor** 接受並授權（治理 §1.2） |
| **F-SIA-RTE-02**（`src/moto_copilot/routes/__init__.py:1` 的模組說明仍是 `"""Route catalog (Pre-Spec Technical Spike, M1-B)."""`） | 本 DA 核對第 1 行如所述；package 也匯出 `build_catalog`、`compute_ridden_share`、`rebuild_catalog` 等產品名稱。§6.0 只允許 RTE Tickets 在 `__init__.py`「只增加匯出」，Executor 未改說明是對的；不違反任何 AC 或 E-7（該句不宣稱驗證或效果，只是落後於現況） | **併入 TI-RTE-DOC-1（G-DOC）的文字同步**（建議，不是本 Spec 的 AC）。它是 `src/` 檔案的一行說明，修改時須保持 `__init__.py` 的匯出不變，並重跑完整 pytest | **DA**（G-DOC derivation）；或在 acceptor 另行授權的單點修正中處理（Bindings 第 4 節 Lightweight；治理 §1.2） |

這兩項處置都不改變 SPEC-RTE 的 AC、invariant 或 CL-RTE-1～CL-RTE-5。

## 5. 分配到的 AB 部分與累積 evidence（`derivation-spec-rte.md` §7、§8）

依 OC-1 §3.2，任何一項 AB 的 PASS 須所有分配到它的 derived Spec AC 都結案、證據都存在；SPEC-RTE 單獨不能使任何 AB 整體 PASS。

**Spec 層級 AC（derivation §8.1）：**

| Spec AC | 狀態 | Evidence 與限制 |
| --- | --- | --- |
| SRTE-AC1 | **PASS** | 第 3.2 節；SIA SRTE-AC1 |
| SRTE-AC2 | **PASS（合成範圍）** | SIA SRTE-AC2、§4.3；第 3.3 節整合行為 |
| SRTE-AC3 | **PASS（合成輸入與程式路徑範圍）** | SIA SRTE-AC3、C16、C18、C20；CL-RTE-3、CL-RTE-4 的讀法 |
| SRTE-AC4 | **PASS** | SIA SRTE-AC4、C17、C18；「與 S42 一致」依 CL-RTE-2 的有條件讀法，**不記為** `ridden_share_pct` 的反向不變或「同一條路即 ≥ 95」是一般性質 |
| SRTE-AC5 | **PASS** | SIA SRTE-AC5、C8、C9、C15、C16；第 3.4 節。F-SIA-RTE-01 不屬 CL-RTE-1 的適用範圍（第 4 節） |
| SRTE-AC6 | **PASS** | SIA SRTE-AC6、C21；第 3.3 節 I-8 |

**分配的 AB 部分（derivation §7）：**

| AB | SPEC-RTE 分配部分 | 分配部分的狀態 |
| --- | --- | --- |
| AB-1 | 「切段並產生沿線檢查點」的能力（不含端到端的執行證據） | **自本 record 起完成（合成範圍）**。端到端證據不在本分配 |
| AB-3 | `ridden_share_pct` 的計算（RS-\*） | **自本 record 起完成（合成範圍）**。固定告知句的選用與顯示（G-PLN、G-APP）、多檔上傳與涵蓋度摘要（G-ING）不在本分配 |
| AB-4 | 路段依配速表門檻分類（SG-4、SG-5）與 RI-1～RI-3 | **自本 record 起完成（合成範圍）**。主程式每次 ETA 前的守門接線屬 G-PLN（TI-RTE-PLN-1），**不記為已涵蓋** |
| AB-5 | 路段對應鄉鎮（W-RTE-TOWN） | **BLOCKED（SB-3，acceptor）。AB-5 不是 PASS**；本 record 不記為已涵蓋 |
| AB-6 | 加油站投影到路段邊界、兩方向各自投影、國道服務區站不算沿線、折返點與途經點檢查點、編號 | **自本 record 起完成（合成範圍）**。加油站快照的取得、`on_freeway` 的資料來源（NV-RTE-1）、營業時間、油量檢查、封路情境（G-SRC、G-VAL）不在本分配 |
| AB-10 | NFR1（`station_ref`、`catalog_version` 的追溯）、NFR2（不寫檔、不送請求、不寫 log、訊息無座標、只用配速行程）、NFR4（不合格報錯、無法比對為 `null`、無法重建報錯） | **程式與合成 evidence 具備**。真實資料上的追溯與隱私 **NOT VERIFIED**；NFR5 的 simulated 標記不在本分配（G-SRC，TI-RTE-SRC-1） |
| AB-13 | 本 Spec 的 pytest 全數通過、SIA closure、DA phase acceptance | **自本 record 起完成**。Release gate 與其他 Spec 的同類條件不在本分配 |

## 6. 移交給之後 gaps 的 tracked items

下列都**不是已完成的項目**，也不是 SRTE-AC 的未完成部分。依治理 §1.2，follow-up 與 non-blocking finding 的後續事項在 acceptor 接受並授權前只是 tracked items；由 DA 之後 derive 進 OC-1 boundary 內某份 derived contract 的，以該 derivation record 的 boundary determination 為據（OC-1 §4.1）。「Required authority」欄寫的是推進該項所需的權限。

| ID | 內容 | 來源 | Owner | Required authority |
| --- | --- | --- | --- | --- |
| TI-RTE-PLN-1 | 主程式每一次 `compute_eta` 前呼叫 RTE-4 的守門（CS-4）；途經點依方向交給 `build_catalog`；組成 `routing` 路線的 `name`；`ridden_share_pct` 填入 RouteSummary；`distance_m` 與 `total_length_m` 的區分 | derivation §9.2 | DA（G-PLN） | DA derivation（OC-1 §4.1） |
| C-27-3 | RI-2／CS-3 只比 `route_id`；是否要求同一份快照或折線內容的核對，屬 G-PLN 的設計（併 TI-RTE-PLN-1） | `audit/issue-27-c1-r1.md` 第 6 節；worklog #27 | DA（G-PLN） | DA derivation；不要求 #27 correction |
| C-27-4 | `compute_eta` 本身不比較 scheme，守門是唯一的保護；主程式每次 ETA 前的接線（併 TI-RTE-PLN-1） | 同上 | DA（G-PLN） | DA derivation |
| C-27-5 | `RouteCatalog` 的紀錄是可變 dict，守門之後的修改會使守門結論不再對應內容（C-25-4 的延續） | 同上 | DA（G-PLN） | DA derivation；改介面屬 SPEC-RTE 的修訂，由該 derivation 寫明 |
| TI-RTE-SIA-01 | F-SIA-RTE-01（第 4 節） | 本 record | DA（G-PLN） | DA derivation；單獨進行時 acceptor |
| C-24-2 | `SegmentedRoute` 的預設 `repr` 含座標，不得進 log、LLM 的輸入或例外畫面 | run record §8.1 #24 | DA（G-PLN 整合） | DA derivation |
| TI-RTE-PLN-2 | WP-4：對到路線起點或終點的途經點不能排休息時的處理 | derivation §9.2 | DA（G-PLN） | DA derivation |
| TI-RTE-SRC-1 | G-SRC 提供 FP-1 的欄位（含 `on_freeway`）與 `station_snapshot_version`（快照內容不同時版本字串必須不同，CL-RTE-5 第 3 項）；核對資料集（NV-RTE-1）；模擬加油站與檢查點的 simulated 標記 | derivation §9.2；CL-RTE-5 | DA（G-SRC） | DA derivation；取得資料集需 **acceptor** 的網路請求指示 |
| C-25-1 | 加油站與途經點輸入容器的型別 | run record §8.1 #25 | DA（G-SRC／G-PLN） | DA derivation |
| TI-RTE-CON-1 | `ridden_share_pct` 在 Plan Schema 的序列化（4.12 型別 `float`，值是整數）；含 C-26-3（`None` 時的計數） | derivation §9.2；run record §8.1 #26 | DA（G-CON） | DA derivation |
| TI-RTE-ING-1 | G-ING 提供 `trip_ids` 各行程的裁切後軌跡給 RTE-3，不開啟保留行程與被排除行程的檔案 | derivation §9.2 | DA（G-ING） | DA derivation；以真實軌跡執行需 **acceptor**（RB-7） |
| TI-RTE-ING-2 | 交給 RTE-3 的是清理與裁切後的全部軌跡點、不抽稀；寫明紀錄缺口使條件 D 不成立 | `decision-20261119-issue26-qda-escalated.md` | DA（G-ING） | 同上 |
| TI-RTE-E2-1 | E2 Oracle 讀凍結的路線目錄：檔案格式、`catalog_version` 與凍結清單的關係；`builder` 只能由 DA decision record 更換（CL-RTE-5 第 4 項） | derivation §9.2；CL-RTE-5 | DA（G-E2） | DA derivation；真實凍結與執行屬 **acceptor** |
| TI-RTE-DOC-1 | 文字同步（建議，不是本 Spec 的 AC）：SPEC-001 7.11 第 10 項與 4.12 寫入 RS-6；5.4 加入 FP-3、FP-2；`DESIGN.md` §5、§9.1、§12 Limitations（FP-5、FP-7、曲率分類在路線引擎折線上沒有驗證）；**併入 F-SIA-RTE-02** | derivation §9.2；本 record 第 4 節 | DA（G-DOC） | DA derivation；文字不得把合成結果寫進 `DESIGN.md` §11 Results |
| TI-RTE-DOC-2 | `DESIGN.md` §12 與 SPEC-001 7.11 第 10 項寫入 CL-RTE-2 的限制；S42 加註依 CL-RTE-2 讀 | `decision-20261119-issue26-qda-escalated.md` | DA（G-DOC） | DA derivation |
| TI-RTE-26-1 | `coverage.py:53`～`:55` 依 CL-RTE-4 第 3 項寫得更精確（可選） | `decision-20261120-issue26-qda4.md` | DA（G-DOC） | DA derivation；或 acceptor 授權的單點修正 |
| TI-RTE-TOWN-1 | W-RTE-TOWN 承接時寫明是否修改 `contracts/`（FM-6，第 7 節） | derivation §9.2 | DA（SB-3 關閉後） | 前提是 **acceptor** 的 A-2（第 8 節） |
| R1-24-N01 | 極大整數門檻的 hardening：直接呼叫 `parse_category_scheme`／`segment_route` 時拋 Python 自己的例外；產品路徑上以模組錯誤終止（SIA C20） | `audit/issue-24-c1-r1.md`；C-25-7 | DA | DA 決定是否另立 clarification；不阻擋任何 gap |
| N-1 | #26 getter 失敗後依結構判為 `invalid_point` 的 reason（Low，依 CL-RTE-4 不是契約違反） | `audit/issue-26-c2-alt.md` | DA | 只記錄 |
| NV-MUT（各票） | 四張 Ticket 的 Executor 突變原始紀錄只在 session scratchpad | 各票 worklog | Executor／Orchestrator（資訊） | SIA 與本 record 的判斷不依賴它們 |

## 7. 對 E1 Lite 與 FM-6 程式指紋的影響

**沒有影響。**

- FM-6 的範圍（`contracts/` 的 `__init__.py`、`schemas.py`、`validate.py`、`freeze_manifest.py`，`ingest/`、`pace/` 下全部 `.py`，`experiments/e1_lite/` 下全部 `.py`）在 `e5a7559..HEAD` 中沒有任何變更（第 3.4 節；SIA C8）。SPEC-RTE 的新程式只在 `src/moto_copilot/routes/`，不在 FM-6 範圍內；檔名符合 FG-8 的語法（雖然 FG-8 不直接適用）；沒有變更 `ingest_version`（FG-6）。`catalog_version` 不在凍結清單內。
- `experiments/e1_lite/`、`ingest`、`pace`、`contracts` 都不匯入 `moto_copilot.routes`（第 3.4 節）；所以 `routes` 之後的修改不改變 E1 的計算，也不需要 FM-6 涵蓋它。
- `E1-AP-v1` 不改版：RS-6（TI-E1-RTE-1）只約束 `ridden_share_pct`，不定義、不約束 E1 的 AP-8（derivation §4.7、CL-RTE-2 第 8 項）；CL-E1-15 不受影響。
- 真實凍結尚未發生（`experiments/freeze` 不存在），所以也沒有需要「取代與作廢」的凍結。SPEC-E1 phase acceptance 第 8 節第 8 項的凍結時點安排維持原狀；唯一已知會觸及 FM-6 的後續工作是 W-RTE-TOWN 若決定把鄉鎮對應存進路線目錄而修改契約 2（TI-RTE-TOWN-1）。

## 8. Boundary 的事實陳述

- **AB-5 不是 PASS。** W-RTE-TOWN（路段對應鄉鎮）是 BLOCKED 的 work item，依賴 SB-3（未關閉）與 C3（SB-5，NOT RUN）。Required authority = **acceptor**：氣象署授權碼（RB-3）、C3 的執行指示（RB-4，US$3 已授權的範圍）、界線資料的取得指示（網路請求）；之後由 DA 依 C3 結果關閉 SB-3 並 derive（derivation §5、§9.1 A-2）。
- **§8.2 的項目都不在本接受內、不記為已涵蓋**：路段對應鄉鎮；加油站資料集的欄位、取得與 `on_freeway` 的來源；營業時間、`station_status`、油量計算、FuelPlan、規則 2；模擬加油站的 simulated 標記；封路情境；RouteSummary 與 PlanResult 的組裝（含 `distance_m`、`leg_length_diff_pct`、`turnaround_checkpoint_id` 的填寫）與涵蓋比例句子的選用；路線請求的解析與途經點位置的來源；主程式在每一次 ETA 前呼叫 RI 守門的接線；路線目錄的檔案格式、保存與凍結；配速行程裁切後軌跡的取得；真實路線與真實行程上的表現；`DESIGN.md`、`docs/spec/` 的文字同步。
- **NV-RTE-1、NV-RTE-2 維持 NOT VERIFIED。** NV-RTE-1（加油站資料集是否有經緯度與可判定 `on_freeway` 的欄位、`station_ref` 取哪個欄位）需要 acceptor 的網路請求指示，之後由 G-SRC 的 DA 核對；NV-RTE-2（真實路線折線與真實配速行程上 FP-3 的 200 m、曲率分類、`ridden_share_pct` 的表現與效能）需要 **acceptor** 的 RB-7 授權與第一次真實路線請求的指示（SPEC-R1 NV-1）。200 m、100 m、50 m、3 點與 FP-4 的對應方式都是 MVP 的設定，沒有以真實資料驗證。
- **A-5 只供 acceptor 知悉**（`decision-20261119-issue26-qda-escalated.md` 第 9 節）：依 CL-RTE-2，`ridden_share_pct` 沒有「反向後數值相同」的一般保證，軌跡點稀疏或有紀錄缺口時同一條路也可能得到低的數值；兩者都是 7.11 第 10 項算法的特性。acceptor 若要改變，選項 S（取樣與方向無關）或 I（比對軌跡點連線）都要修改 acceptor 已裁決的 7.11 第 10 項，屬 acceptor 的決定（治理 §5.3）；DA 不代選，也不認為任何一項是完成 OC-1 所必需的。轉達由 Orchestrator 在 run 的回報中進行。`ridden_share_pct` 只用來告知，不改變任何規則結果，也不代表騎士騎過同一條路或騎過的全部道路。
- **Phase acceptance 不是真實資料上的驗證。** 本 record 的每一項判定都只依合成資料、程式閱讀與離線測試；沒有讀取任何私有資料，沒有真實路線請求，沒有真實加油站資料。任何數字都不是 E1 Lite 或 E2 的結果。
- **全 boundary 的涵蓋核對未到期。** SPEC-RTE 不是 OC-1 最後一份未結 Spec（G-PLN、G-APP、G-SRC、G-ING、G-CON、G-E2、G-DOC 等仍未 derive，W-RTE-TOWN BLOCKED）。依治理 §4.7 與 `decision-20261118-spec-r1-phase-acceptance.md` §10.1 第 3 點，全部 derived Specs 的分配涵蓋核對由同一 OC-1 最後一份未結 Spec 的 SIA 進行；本 record 不作這項核對，也不宣稱 OC-1 的 acceptance boundary 已被涵蓋。SPEC-RTE 加入後，AB-6 的路線目錄部分、AB-3 的涵蓋比例部分、AB-4 的 RI 部分有了分配與 evidence；AB-5 的鄉鎮對應部分仍是 BLOCKED。

## 9. NOT VERIFIED、NOT RUN

| ID | 事項 | 狀態 | Required authority |
| --- | --- | --- | --- |
| NV-RTE-1 | 加油站資料集的欄位 | **NOT VERIFIED** | **acceptor**（網路請求的指示）；G-SRC 的 DA |
| NV-RTE-2 | 真實路線與真實配速行程上的表現與效能 | **NOT VERIFIED** | **acceptor**（RB-7；第一次真實路線請求的指示） |
| NV-RTE-SYN | `T901`～`T903`、`T999` 等合成行程代號是否與真實代號重疊 | 未核對（需讀私有清單）；它們只對應合成軌跡，不影響 E-3 | **acceptor**（若需要，RB-7） |
| NV-ISSUE-RTE | GitHub 上 Issues #24～#27 的現況與原文位元組的雜湊 | **NOT VERIFIED by this DA**（沒有原文檔、沒有呼叫 GitHub）；建立雜湊在 run record 第 4 節，SIA C13 以 pack 所附原文核對 | **Orchestrator** |
| NV-PY | evidence 只在 Python 3.11.2（Windows）上取得 | 其他版本與平台 **NOT RUN** | 同 SPEC-R1／SPEC-E1 phase acceptance 的處置（Orchestrator 追蹤，DA 在 G-DOC 決定文件寫法） |

## 10. 是否改變 accepted 語義、boundary、authority、escalation

**是否改變 accepted 語義：否。**
- 本 record 只依既有 evidence 判定 SPEC-RTE 的 phase acceptance；沒有修改 OC-1 的 intent、scope、constraints 或 acceptance semantics，沒有修改 SPEC-RTE 的 AC、invariant、gate 或 CL-RTE-1～CL-RTE-5。
- 第 4 節對兩項 SIA finding 的處置不改變任何契約條款；TI-RTE-SIA-01 第 (2) 點只指明若之後要改變 RTE-1 的行為，必須經 G-PLN 的 derivation record，不在此決定。
- 沒有新增 Must、沒有引入 Should、沒有恢復已接受的 Scope Reduction（不使用 Google Maps、不做 P90 或任何百分位數、不做迴歸或 LightGBM），沒有修改 OC-1 的 acceptance boundary。
- 沒有豁免任何 audit 或 gate；沒有 defer 任何 blocking finding；沒有改變高風險類別（RTE-1～RTE-4 的 H-2／H-3／H-4 標示維持）或 assurance 要求。

**Boundary：在 OC-1 boundary 內**（`derivation-spec-rte.md` 第 3 節；OC-1 §2.1 第 1、3 項、§4.1）。SIA 第五範圍判定 traceability 與 boundary 符合，沒有 boundary finding。

**需要 acceptor：** phase acceptance 本身不需要（治理 §2.1、§3.8 屬 DA）。之後的路徑需要的 acceptor 動作是：W-RTE-TOWN 的前提（A-2）、NV-RTE-1／NV-RTE-2（A-3）、A-5 的知悉、真實資料的任何讀取（RB-7）、push（RB-1）。本 record 不代行其中任何一項。

**Escalation：沒有**（第 2 節第 7 點）。

## 11. 狀態（分開陳述，治理 §3.8）

- **SPEC-RTE phase acceptance**：**接受**（本 record）。orch-default §7 P10 的兩個條件（SIA closure、DA phase acceptance record 引用之）自本 record 起都存在。
- **SPEC-RTE 的 Spec completion**：Spec 層級的 completion predicates 由 Orchestrator 依 record 核對；本 record 不代為宣告 run 的狀態更新。W-RTE-TOWN 仍是 SPEC-RTE 未完成的分配義務（BLOCKED，acceptor）。
- **AB-5**：**不是 PASS**。
- **E1 Lite**：**NOT RUN**；12/5 凍結的狀態不因本 record 改變（`decision-20261119-spec-e1-phase-acceptance.md` 第 7 節）。
- **Run completion**（`run-20261118-oc1-run3`）：本 record 不宣告。
- **OC-1 completion**：**未完成**，最終 closure 不成立。
- **Release authorization**：沒有。合併進 `main` 由 acceptor 進行（RB-1）。
- **Issues #24～#27**：本 record 不變更。

## 12. 受影響的 work items 與 evidence

- run record §5 frontier 第 16 列（SPEC-RTE SIA → DA phase acceptance）：本 record 是其 phase acceptance。
- run record §5 的 W-RTE-TOWN 列：維持 BLOCKED。
- 之後 derive 的 G-PLN、G-SRC、G-ING、G-CON、G-E2、G-DOC 與 SB-3 關閉後的 derivation：承接第 6 節的 tracked items。
- **Completion report（交 acceptor）**：第 8 節的 AB-5、NV-RTE-1、NV-RTE-2、A-5；第 6 節中 required authority 含 acceptor 的各項。

## 13. 執行紀錄

本 DA 讀了 Bindings m3（全文的相關節：檔首、第 2.5、2.6、3.1 R-PR、3.3 O-6、5 節）；治理 §1.2、§3.8、§4.7、§5.3；orch-default v2.2 §7 P10 的列；`derivation-spec-rte.md` 全文；SIA record 全文；run record 第 1～7 節、第 6 節事件 72～106、第 8.1 節 #24～#27；SPEC-E1 phase acceptance 全文（格式與判定方式）；`decision-20261119-issue26-qda-escalated.md` 的 A-5、TI-RTE-ING-2、TI-RTE-DOC-2 相關行；`decision-20261120-issue26-qda4.md` 的 TI-RTE-26-1 相關行；`audit/issue-27-c1-r1.md` 第 6 節與 `worklog/issue-27.md` 中 C-27-3～C-27-5 相關行；`decision-20261117-high-risk-categories.md` 的 H-4 相關行；`src/moto_copilot/routes/__init__.py` 第 1～15 行；`segmenting.py` 的 `raise` 與 `try`／`except` 位置；四份 worklog 的行數與 pytest、`diff --stat` 出現次數；九份 Ticket audit records、五份 DA records、FA ruling、SIA record 的最後一個非空行。

執行了：`git rev-parse HEAD`、`git status --porcelain`、`git merge-base --is-ancestor`（四個 subject、`cfb92af`、`e5a7559`、`457146d`、`873e37a`）、`git diff --name-status`（`cfb92af..HEAD`、`e5a7559..HEAD` 的非 record 部分）、`git diff --name-only f2dfa81..HEAD -- src tests experiments`、`git diff --stat`（第 3.4 節所列路徑）、`git diff --quiet 873e37a..HEAD`（`DESIGN.md`、`docs/spec`、`docs/cr`、`docs/requirement`、`docs/ui`）、`git diff --numstat 457146d..HEAD`（derivation）、第 3.4 節的 pytest、contracts CLI、xfail／skip 搜尋、`git ls-files` 路徑字串計數、`experiments/freeze` 是否存在、限定在 `experiments/e1_lite/` 與 `src/moto_copilot/{ingest,pace,contracts}` 的 `routes` 匯入搜尋、限定在四個新模組的用語搜尋；上列 records 的 SHA-256。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env`、任何 GPX、保留行程或憑證，沒有執行 `experiments/` 下的任何腳本，沒有呼叫 GitHub，沒有網路或 API 請求；沒有修改程式、測試、worklog、Issue、`DESIGN.md`、`docs/spec/` 或其他 record；沒有派工任何 subagent。本 record 依派工指示由本 DA 在 topic branch 作本機 commit（SA-1），只 stage 本檔，不 push。

Decision: SPEC-RTE v1 phase acceptance — ACCEPT（引用 SIA closure `audit/spec-SPEC-RTE-c1-r1.md`，subject `cfb92af`，`Verdict: PASS`，SHA-256 `162e8388…ad1ad`）。SRTE-AC1～SRTE-AC6 PASS（合成範圍）；AB-5 不是 PASS（W-RTE-TOWN BLOCKED，SB-3，acceptor）；§8.2 不記為已涵蓋；NV-RTE-1、NV-RTE-2 NOT VERIFIED（acceptor）；A-5 供 acceptor 知悉；F-SIA-RTE-01 → TI-RTE-SIA-01（DA，G-PLN），F-SIA-RTE-02 → TI-RTE-DOC-1（DA，G-DOC），都不授權程式變更；FM-6 與 E1 Lite 無影響；全 boundary 核對未到期。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不是 release authorization。
