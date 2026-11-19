# Decision record — SPEC-E1 v1 的 Design Authority phase acceptance，與 12/5 Gate 的狀態

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-spec-e1-phase-acceptance`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第三個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261118-oc1-run3.md`（事件 69、checkpoint CP-3 之後；orch-default v2.2 §5「phase acceptance」、§6、§7 P10） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`DESIGN.md`、`docs/spec`、`docs/cr`、`docs/requirement` 自 `873e37a` 起沒有變更（本 DA 以 `git diff --quiet 873e37a..HEAD` 核對，exit 0） |
| Spec | **SPEC-E1 v1**：`derivation-spec-e1.md`（HEAD 上的 SHA-256 `28d67ea52d8445660f193c311e02af720020d7950617380a24634eddb61acf78`；最後一次修改是 `f589913` 追加的 CL-E1-24）＝第 2 節引用的段落＋第 4 節 AP-1～AP-13、RE-1～RE-9、FM-1～FM-8、IS-1～IS-7、DD-E1-1～DD-E1-6＋第 6 節 E1-1～E1-7 與 E-1～E-7＋第 8 節 SE1-AC1～SE1-AC6＋第 13 節 CL-E1-1～CL-E1-24。CL 的完整依據在 `decision-20261118-issue17-c171.md`、`-issue18-c181.md`、`decision-20261119-issue18-qda.md`、`-issue18-qda1-escalated.md`、`-issue20-qda.md`、`-issue20-qda2-escalated.md`、`-issue19-qda.md`、`-issue19-c196.md`、`-issue21-qda.md`、`-issue22-qda.md`、`-issue22-qda2.md`、`-issue22-qda3.md`、`-issue23-qda.md`；FA `ruling-20261119-issue18-c1.md`（SHA-256 前 16 碼 `43411f8b3711b04e`）、`ruling-20261119-issue22-c1.md`（`de81f081c48958c9`）；跨 Spec 決定 `decision-20261117-oc1-first-run-derivation.md`、`decision-20261118-spec-r1-phase-acceptance.md`；高風險類別 `decision-20261117-high-risk-categories.md` |
| Tickets | #17（E1-1）、#18（E1-2）、#19（E1-3）、#20（E1-4）、#21（E1-5）、#22（E1-6）、#23（E1-7）。Issue 原文的建立雜湊在 run record 第 4 節；本 DA 沒有 Issue 原文檔、沒有呼叫 GitHub，所以**沒有重算**（第 10 節 NV-ISSUE） |
| 受審狀態 | branch `oc1-run3-e1-rte`，HEAD `0652dabb698f24e77f889179ad5811ec14ca33fb`（`git rev-parse HEAD` 核對；開始時 `git status` 乾淨） |
| 依據的條文 | 治理 §1.2、§2.1、§2.4、§2.5、§3.8、§4.7、§5.1、§5.3；orch-default v2.2 §5、§6、§7（P1–P10）、§8；Bindings m3 第 2.4、2.5、2.6、4、5、7 節；OC-1 §2.1 第 5 項、§2.3、§3.1、§3.2、§4.2、§5、§6 |
| **結論** | **接受（ACCEPT）SPEC-E1 v1 的 phase acceptance**，限第 6 節所列的分配範圍與第 7～12 節的限制。**這不是 12/5 凍結的完成，也不是 AB-11 的 PASS**：12/5 Gate 中以真實資料凍結的項目（G-4、G-7～G-11）全部 BLOCKED，G-5 待 acceptor 決定（第 7 節）；E1 Lite 的任何結果 **NOT RUN**。不改變 accepted 語義；在 OC-1 boundary 內；phase acceptance 本身不需要 acceptor；沒有 escalation。本 record 不 derive 新的 Spec 或 Ticket；不是 release authorization、不是 run completion、不是 OC-1 completion；不變更 Issues #17～#23 |

## 1. 問題

依治理 §3.8 與 orch-default §7 P10：SPEC-E1 的七張 Ticket 都已結案、另外派工的 Spec Integration Audit 判 `Verdict: PASS` 之後，SPEC-E1 能否作 phase acceptance——跨 Ticket invariants、整合行為、累積 evidence 與未結 follow-ups 是否足以接受；接受的範圍與限制；12/5 Gate（`derivation-spec-e1.md` 第 5 節 G-1～G-13）在本時點的逐項狀態與 required authority；E1 Lite 在 12/5 凍結前還缺哪些 acceptor 動作；對 G-RTE 與其他 Specs 的影響。

## 2. 裁決

**接受。** 理由：

1. **SIA 已 closure（P10 的前半）。** `audit/spec-SPEC-E1-c1-r1.md` 是 SPEC-E1 cycle 1 的 R1 Spec Integration Audit，`primary_reviewer` Codex 自寫，最後一行 `Verdict: PASS`，沒有 blocking 或 non-blocking 的新 finding。R1 PASS 即為 Reviewer closure，不需要 R2。該 record 自述「NV-SIA-1 的 dispatcher gate 完成前不得採用」；run record 事件 69 記錄了該次派工的 binding（rollout `turn_context` 集合只有 (`gpt-6.1-sol`, `high`, `workspace-write`)、worktree 只多出該 record、原樣複製後 SHA-256 相同），本 DA 核對 record 的 SHA-256 等於事件 69 所記（第 3 節），所以 NV-SIA-1 的前提已成立。本 record 引用之，不豁免、不取代它；**不**引用任何 Ticket audit record 作為 SIA closure。
2. **七張 Ticket 都依 orch-default §7 P1–P8 結案**（run record §8.1），P9 留在 phase 層，由 SIA 與 SE1-AC2 的端到端合成測試滿足（第 4 節）。
3. **跨 Ticket invariants 與整合行為**在 SIA 的審查與本 DA 的獨立核對中都成立，限於合成資料、離線與本 Spec 已寫定的範圍（第 5 節）。
4. **SE1-AC1～SE1-AC6 都有 evidence 且判為 PASS**（各依其限定範圍），合起來涵蓋 `derivation-spec-e1.md` §7 分配給本 Spec、可以由 Tickets 完成的 AB 部分（第 6 節）。本 DA 在 HEAD `0652dab` 重跑的 gates 與 SIA 的結果一致。
5. **§7 中唯一沒有 Ticket 的分配部分**——以真實資料產生凍結清單並 commit（G-11）——在 derivation 中就明定為 BLOCKED 的 work item，不是 Ticket，也不是 SE1-AC 的一部分；derivation §7 同時寫明它完成前 AB-11 的 E1 部分不得記為 PASS。所以它不阻擋 phase acceptance，但仍是 SPEC-E1 的**未完成分配義務**（W-E1-FREEZE，required authority = acceptor），本 record 不把它記為已涵蓋（第 6、7 節）。這與 SPEC-R1 phase acceptance 對 AB-1 實際執行 NOT RUN 的處理相同。
6. **未結 follow-ups 都有 owner 與 required authority，沒有任何一項是 SE1-AC 的未完成部分**：它們或屬 §8.2 明列的不涵蓋範圍、或屬之後的 derivation（G-RTE、G-E2、G-REG、G-DOC）、或需要 acceptor 的授權（RB-7、OC-1 §4.2、RB-1、AR-22-1～AR-22-5、治理 §1.2 的新工作接受）（第 9、10 節）。沒有影響本 Spec 完成的未決 design ambiguity：Ticket 執行中提出的 Q-DA-18-1、18-2、19-1、20-1、20-2、21-1、22-1、22-2、22-3、23-1 與 C-17-1～C-23-11 中交 DA 的 concerns，都已有 decision record（CL-E1-1～CL-E1-24）。
7. **不需要 escalation。** Phase acceptance 的後果可由現有 evidence 裁決（E-DA/D1 不成立）。本 run 中 DA 對 SPEC-E1 先前決定被實質爭議的兩題（Q-DA-18-1、Q-DA-20-2）已依 E-DA/D2 由 escalated mapping 裁決（CL-E1-7、CL-E1-9／10），兩份 FA ruling 都是 implementation 與 routing 的處置；「SPEC-E1 能否 phase-accept」這一題本 DA 先前沒有作過決定，也沒有 FA ruling 或 Reviewer finding 爭議它（E-DA/D2 不成立）。

## 3. 所引用的 Spec Integration Audit closure record

| 項目 | 內容 |
| --- | --- |
| **Closure record** | `docs/governance/records/audit/spec-SPEC-E1-c1-r1.md` — Spec Integration Audit of SPEC-E1，cycle 1，R1；`primary_reviewer` Codex 自寫；最後一行 `Verdict: PASS` |
| Closure record 的 SHA-256 | `beb3ff874f4562e93336904d33096be8ffb2860348f0991090323f2e1f3e1911`（本 DA 以 `git show HEAD:<path> \| sha256sum` 與工作目錄檔案核對，兩者相同，且等於 run record 事件 69 所記；commit `0652dab`） |
| **Subject** | BASE `a3ba3724245c54823da53b9900a18d50a708c37c`，HEAD **`f05c1a9d27ae7434a2a4a15b29720df8442ba96a`**。`182754c..a3ba372` 只有 `derivation-spec-e1.md` 與 run record（record-only） |
| 範圍 | 治理 §4.7 的五個範圍逐項判定（record 第 5 節）；SE1-AC1～SE1-AC6（第 5.2 節）；§7 分配（AB-11 的程式部分、G-11、AB-10、AB-13）；E-1～E-7 與 H-1～H-3；全部 24 項 clarifications 與各 DA record 指定給 SIA 的核對項目 |
| Flow | R1 PASS → closure。沒有 R2、Alternate 或 FA；獨立 audit instance，不是任何 Ticket audit 的 R3；Ticket 的 R1 沒有兼作 SIA（run record 第 1 節） |
| Binding 與存取的派工者核對 | 事件 69：thread `01a1f336-1a13-7381-b1fd-17ba9edb2547`；rollout `turn_context` 集合只有 (`gpt-6.1-sol`, `high`, `workspace-write`)；46 次工具呼叫，路徑樣式比對 8 命中都是 `git ls-files` 的只查追蹤檔與 record 本文，沒有讀取、列出或搜尋 `data/` 或 `.env`。本 DA 只核對這些紀錄存在且與 record hash 一致，不重查外部 rollout |
| Subject 與目前 HEAD 的關係 | `git diff --name-status f05c1a9..0652dab` 只有 `audit/spec-SPEC-E1-c1-r1.md`（新增）與 `run/run-20261118-oc1-run3.md`（修改），都是 Bindings 第 7 節的 record-only paths（orch-default §7 P7）。`a3ba372..0652dab` 的非 record delta 只有 14 個新增檔（1 份計畫、6 個程式模組、7 個測試檔），沒有修改任何既有檔案 |

## 4. Ticket closure（SE1-AC1）

| Ticket | 最後有效 Ticket audit record | 受審 subject | 實作 commits | P8 |
| --- | --- | --- | --- | --- |
| #17 E1-1 | `audit/issue-17-c1-r1.md`（`Verdict: PASS`；事件 6） | `b6a66a9` | `17809df` | `b69b868` |
| #18 E1-2 | cycle 2 `audit/issue-18-c2-r1.md`（`Verdict: PASS`；事件 19；cycle 2 經 FA ruling 授權） | `534d267` | `ef73b0e`、`626e0c0`、`ade2d94` | `545642c` |
| #20 E1-4 | `audit/issue-20-c1-r2.md`（`Verdict: PASS`；事件 27） | `9e1ec85` | `9512c28`、`86cac15` | `a4ce353` |
| #19 E1-3 | `audit/issue-19-c1-r2.md`（`Verdict: PASS`；事件 37） | `dfa8db6` | `16a685d`、`06ba008`、`2d6aa2e`、`b8971e2` | `67cc24b` |
| #21 E1-5 | `audit/issue-21-c1-r1.md`（`Verdict: PASS`；事件 43） | `8ad3b24` | `06c63a2`、`1a8637a` | `498b543` |
| #22 E1-6 | cycle 2 `audit/issue-22-c2-r1.md`（`Verdict: PASS`；事件 58；cycle 2 經 FA ruling 授權） | `6034aaf` | `f81e7be`、`ebf86b2`、`5bca393`、`fd3cec9` | `2945571` |
| #23 E1-7 | `audit/issue-23-c1-alt.md`（`VERDICT: CLOSURE`；事件 66；R2 `issue-23-c1-r2.md` 的 `Verdict: BLOCKING` 保留不覆寫） | `0749a9d` | `f9985cc`、`8fd2789` | `9ba6e61` |

- 七個 subject 都是 HEAD 的祖先（本 DA 以 `git merge-base --is-ancestor` 核對）；`git diff --name-only 0749a9d..HEAD -- src tests experiments` 為空，七張 Ticket 結案之後沒有任何非 record delta。上列 audit records 的最後一行本 DA 已逐一讀過，SHA-256 與 run record 所記相同。
- #23 的 closure 是 Alternate Reviewer 依治理 §4.4 把 R2-23-01 改判為 Low／non-blocking 的分類判斷，不是 deferral；本 DA 不重新分類它，它的後續見第 9 節。
- 已 route 的設計問題都有 record（P6）：見第 2 節第 6 點與 run record §8.1 各票的 P6 列。

**SE1-AC1：PASS。**

## 5. 跨 Ticket invariants 與整合行為

| # | Invariant | Evidence | 判定與限制 |
| --- | --- | --- | --- |
| I-1 | 凍結 → 核對的單一路徑：E1-3 寫出的三個檔由 E1-2 `verify_freeze` 核對；E1-6、E1-7 只使用 `verify_freeze` 回傳的表頭、類別與列（CL-E1-4、R-22-4、R-23-4）；規則 T／B、嚴格 JSON、欄位語法在所有 consumer 共用（CL-E1-1、CL-E1-6、CL-E1-7） | SIA §5.1 第 1 項 | 成立（合成範圍） |
| I-2 | 研究用配速表只由 `pace` 列建立；E1-6 整次執行不呼叫四個 builder（CL-E1-20） | SIA §5.1 第 2 項；執行期替換測試 | 成立 |
| I-3 | 開封紀錄 → 保留行程 → 封存檔的順序、四個名稱的前置拒絕、最終名稱不刪除不改寫（CL-E1-19、CL-E1-22、CL-E1-23）；E1-7 只接受 `e1-holdout-archive/1` | SIA §5.1 第 3 項、§5.3 | 成立（合成範圍）。目錄 fsync 不保證（C-R2-22-01，第 9 節） |
| I-4 | 各 producer 只寫一次、不寫進封存目錄（R-23-17、R1-23-01 的修正） | SIA §5.1 第 4 項 | 成立；未來尚未含四個名稱的封存目錄無法事先辨識（C-23-10） |
| I-5 | `pace-geometry` 的幾何只由通過 CL-E1-24 逐列逐欄比對的同一次讀取產生 | SIA §5.1 第 5 項、P6 probe | 成立。比對不是 GPX 真實性或熟悉度效度的驗證 |
| I-6 | M1 與 `pace` 的配速表、留一趟殘差一致；保留清單雜湊與 `designate_holdout.py` 算法一致；FM-7 與 `FrozenEntry` 同名同值（SE1-AC4） | SIA P1、P3、P4 與 FM-7 probe | 成立 |
| I-7 | 用語：保守估計的計數不稱為 P90、百分位數或覆蓋率；路線引擎時間不代表 Google Maps 或一般導航、不是整趟比較；啟發式門檻不描述為已驗證；合成輸出標明「SYNTHETIC — not an E1 Lite result」 | SIA SE1-AC5、E-7；本 DA 以限定在 `experiments/e1_lite/*.py`、`ANALYSIS_PLAN.md`、`contracts/freeze_manifest.py` 的搜尋核對：程式中 `P90`、`percentile`、`coverage`、`Google Maps`、`validated` 的命中全部是否定句（例：`metrics.py`「not a percentile, no coverage guarantee」；`run_e1.py`「not P90, not any percentile」「does not represent Google Maps or general navigation」「not validated」） | 成立 |

**整合行為。** `tests/test_e1_run.py` 的 `test_ac1_the_synthetic_chain_from_gpx_to_the_report`（SE1-AC2）實際經過 `ingest` 重建 → E1-3 → E1-2 → `pace-geometry` → E1-6 → `engine-pairs` → `fetch-engine-times`（替身傳輸層）→ `report`，中間檔都由實際程式產生（SIA §5.2）。兩次 `report` 的公開結果位元組相同；任一凍結或中間檔被竄改時在產生輸出之前停止（SIA §5.3）。高風險類別 H-1、H-2、H-3 的最低核對由 SIA 第 6 節逐項記錄。這些結果**只證明程式在合成資料上的行為**，不是 E1 Lite 的結果，也不代表在真實資料、真實檔案系統或真實路線服務上的行為（第 10 節）。

## 6. 分配到的 AB 部分與累積 evidence（`derivation-spec-e1.md` §7、§8）

依 OC-1 §3.2，任何一項 AB 的 PASS 須所有分配到它的 derived Spec AC 都結案、證據都存在；SPEC-E1 單獨不能使任何 AB 整體 PASS。

**Spec 層級 AC（derivation §8.1）：**

| Spec AC | 狀態 | Evidence 與限制 |
| --- | --- | --- |
| SE1-AC1 | **PASS** | 第 4 節；SIA §4 |
| SE1-AC2 | **PASS（合成範圍）** | SIA §5.2；第 5 節整合行為 |
| SE1-AC3 | **PASS** | SIA §5.2、§5.1；只有 E1-6 有保留行程 GPX 的入口；E1-3 不讀 GPX；`pace-geometry` 只經 `load_manifest`／`select_pace_trips`／`check_pace_entries` |
| SE1-AC4 | **PASS** | 第 5 節 I-6；CL-E1-8 的 domain 外形狀在契約 1 validator 下合法而 E1 明確報錯，**不記為 validator 已排除此形狀** |
| SE1-AC5 | **PASS** | 第 5 節 I-7；計畫的 AP-7、AP-8 一句依 CL-E1-9、CL-E1-10、CL-E1-15 讀，計畫不需改版 |
| SE1-AC6 | **PASS（依 CL-E1-7 的 evidence 標準）** | 凍結清單的隱私以欄位語法與來源的測試為證據，不以「找不到可解讀為座標的數字」為判準；公開結果表與標準輸出的白名單測試；測試封鎖 socket。合成 GPX 是人工軌跡，不是真實行程 |

**分配的 AB 部分（derivation §7）：**

| AB | SPEC-E1 分配部分 | 累積 evidence | 分配部分的狀態 |
| --- | --- | --- | --- |
| AB-11 | E1 Lite 的程式（E1-3～E1-7）、分析計畫（E1-1）、凍結清單的格式與核對（E1-2，含 E1 與 E2 共用的容器與 FM-7）、隔離評估腳本的 E1 部分（E1-6） | SE1-AC1～SE1-AC6；`E1-AP-v1` 在 `17809df`（author date `2026-11-18T20:21:14+08:00`）加入，規則 T 的 SHA-256 本 DA 重算為 `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`，等於 CL-E1-1 | **程式、計畫與格式部分自本 record 起完成（合成範圍）** |
| AB-11 | 以真實資料產生凍結清單並在凍結日 commit（G-11） | 無。`experiments/freeze/` 不存在（本 DA 核對） | **BLOCKED（acceptor，RB-7）。AB-11 的 E1 部分不是 PASS**；E2 部分沒有分配（G-E2） |
| AB-10 | NFR1（E1 結果的每個數字可追溯到凍結清單、封存資料與快照代號）、NFR2（公開輸出只有彙總；送往路線服務的只有公開地標）、NFR4（未比較如實列原因）、NFR5（合成輸出的標示） | SIA §5.2 的 AB-10 列；CL-E1-24 | 程式與合成 evidence 具備。真實資料上的追溯、版控外位置與授權 **NOT VERIFIED** |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance | 下表；第 3 節；本 record | **分配部分自本 record 起完成。** Release gate 與其他 Spec 的同類條件不在本分配 |

**本 DA 在 HEAD `0652dab`（主 checkout，`git status` 乾淨）親自執行的 gates：**

| 指令／檢查 | 結果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q -rxX -p no:cacheprovider` | **3743 passed in 229.22s**；沒有 xfailed／xpassed／skipped（直譯器 Python 3.11.2）。等於 SIA 與 run record 事件 64 的 3743 |
| `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`data contracts v0.3`；derived_segments、route_catalog、pace_table、eta_output 都 OK |
| `grep -rnE "pytest\.mark\.(xfail\|skip)\|importorskip\|xfail\(\|pytest\.skip\|skipif" tests/` | 0 筆 |
| `git ls-files` 中 `.env`（含變體）、`*.gpx`、`*.fit`、`*.key`、`data/` 開頭的路徑計數（只比對路徑字串） | 0 |
| `experiments/freeze` 是否存在 | 不存在 |
| `git diff --quiet 182754c..HEAD` 對 `DESIGN.md`、`README.md`、`docs/spec`、`docs/ui`、`docs/requirement`、`docs/cr`、`prototype`、`app`、`pyproject.toml`、`.claude`、`CLAUDE.md`、`AGENTS.md`、Bindings、`PKG/`、`src/moto_copilot/{ingest,pace,routing,routes}` | exit 0（SPEC-B1、SPEC-R1 的程式與測試沒有被修改） |
| 七份閉合 Ticket audit records、兩份 FA rulings、SIA record 的 SHA-256 | 等於 run record 所記 |

## 7. 12/5 Gate 的逐項狀態（`derivation-spec-e1.md` 第 5 節）

「本 run」指 OC-1 第三個 Formal run，沒有 RB-7 授權。**沒有任何一項以合成資料、技術檢查（C2、試算）或 Spike 的數字記為完成。** 合成資料產生的凍結清單只存在於測試的暫存目錄（DD-E1-6、CL-E1-13），不構成任何凍結條件。

| # | 條件 | 狀態 | 依據／還缺什麼 | Required authority |
| --- | --- | --- | --- | --- |
| G-1 | E1-1～E1-7 結案；SIA closure；DA phase acceptance | **本 run 已達成**（自本 record 起） | 第 3、4 節；本 record | —（Orchestrator／Reviewer／DA 已完成） |
| G-2 | `E1-AP-v1` 寫定並以 commit 記錄日期 | **本 run 已達成** | `17809df`，2026-11-18；規則 T 雜湊見第 6 節。**限制**：acceptor 依 AQ-1 或 AQ-2 改變資料範圍時，必須在讀取保留行程之前發布新版本（AP-13），屆時 TI-E1-AP7、TI-E1-AP8 一併處理（第 9 節） | DA（若需要新版本）；觸發者是 acceptor 的 AQ-1／AQ-2 決定 |
| G-3 | 凍結清單的格式與核對程式（E1-2）、凍結用的腳本（E1-3） | **本 run 已達成（合成範圍）** | #18、#19 結案；SE1-AC2～SE1-AC6。以真實資料執行 E1-3 屬 G-9、G-11 | — |
| G-4 | 行程對照表的角色等於 CR-01 §13 的套用結果（16 `pace`／4 `holdout`／1 排除），保留行程代號的雜湊等於 `17c33336…8c02` | **BLOCKED／NOT VERIFIED** | 要讀 `data/private/` 的行程對照表；對照表是否已依 CR-01 §13 更新、`role_status` 是否仍是 provisional（C-19-3）本 DA 無法得知 | **acceptor**（RB-7(1)，以明確路徑授權；角色是否已確認） |
| G-5 | AQ-1：2026-11-14 的資料範圍檢查是否仍要執行 | **需 acceptor 決定**；執行時 BLOCKED | 不執行時 AP-1 不設排除規則；執行並據此排除時，排除規則在讀取保留行程之前定案，計畫改版（AP-13） | **acceptor**（決定；執行時 RB-7） |
| G-6 | AQ-2：被排除的 1 趟是否重新裁決 | **不擋凍結**（沒有新裁決即維持排除） | 凍結之後才改變屬 contract change（CL-E1-3） | **acceptor**（只在要改變時） |
| G-7 | 停等寬放的回歸檢查（G-REG），建議在建立研究用配速表之前 | **BLOCKED** | 不屬 SPEC-E1；G-REG 尚未 derive。是否需要新程式、以哪個 lane 執行，在 acceptor 授權後由 DA derive 時判定；本 record 不決定 | **acceptor**（RB-7）；DA（G-REG 的 derivation） |
| G-8 | 以凍結的 `ingest_version` 重建配速行程的衍生路段表（只開啟 `pace`） | **BLOCKED** | 需要讀配速行程的 GPX 與行程對照表 | **acceptor**（RB-7(1)） |
| G-9 | 以 E1-3 建立 `research-NN`（`min_segments = 30`），寫出公開版衍生路段表 | **BLOCKED**（依賴 G-8） | 程式已具備（#19）；`DESIGN.md` §6.1 的試算值（如 `margin_coeff` 0.20）不是研究用配速表的值 | **acceptor**（RB-7） |
| G-10 | 地標檔（RE-1；外形依 CL-E1-18、字串依 CL-E1-23）：名稱範圍（AQ-3）與座標的取得 | **BLOCKED** | 既有地名查詢快取在 `data/private/`（RB-7）；重新查詢是網路請求；或 acceptor 決定 `landmarks: null`（此時路線引擎欄位全部「未比較」，照實報告）。私有 C1 候選清單「寫於讀取任何騎乘資料之前」的陳述 NOT VERIFIED | **acceptor**（AQ-3；RB-7 路徑授權或網路請求指示；或 `landmarks: null`） |
| G-11 | 真實凍結清單放進 `experiments/freeze/` 並在 12/5 前 commit | **BLOCKED**（依賴 G-4、G-8～G-10） | 需要 acceptor 寫明凍結清單所列數值可以進版控（RB-7(3)）；研究用配速表檔與公開版衍生路段表本身是否進版控另由 acceptor 決定（A-6，預設不進）。凍結之前還要處理第 8 節第 7、8 項 | **acceptor**（RB-7、RB-7(3)、A-6）；commit 本身依 SA-1 |
| G-12 | 凍結 commit 對外可查 | **未達成**（沒有真實凍結 commit） | 本機 commit 即滿足 AB-11 的紀錄要求；要公開屬 RB-1 | **acceptor**（RB-1，若要公開） |
| G-13 | 解封的前提：封存資料中 E2 的部分已由 G-E2 定義（IS-6） | **未 ready** | 不是 12/5 E1 凍結本身的條件，而是之後讀取保留行程的條件。G-E2 依賴 G-PLN（C3）與 G-SRC（SB-3、SB-4） | **DA**（G-E2 derivation）；或 **acceptor** 另作決定（例如同意兩次讀取，屬 contract change，A-8） |

**12/5 E1 凍結的事實狀態：未完成。** G-1～G-3 已達成；G-6 不擋；G-4、G-7～G-11 BLOCKED；G-5 待 acceptor 決定；G-12 沒有可查的凍結 commit；G-13 不屬 12/5。凍結之後的全部步驟（正式的配速行程留一趟、解封與 `holdout_eval.py` 的一次執行、路線引擎的真實請求、最後的報告、`DESIGN.md` §11 的結果）保留給 acceptor（W-E1-RUN；OC-1 §4.2、RB-7(2)），E1 Lite 的任何數字 **NOT RUN**。

## 8. E1 Lite 在 12/5 凍結前還缺什麼（acceptor 動作清單）

下列都是 derivation 第 9 節 A-2～A-6 與既有 tracked items 的具體化，不是新的要求。本 record 不代行其中任何一項。

| # | Acceptor 動作 | 對應 | 為什麼在凍結前 |
| --- | --- | --- | --- |
| 1 | 決定 2026-11-14 的資料範圍檢查是否仍要執行（AQ-1）；要執行時一併授權讀取所需的配速行程 | G-5、A-2 | 排除規則必須在讀取保留行程之前定案；若改變資料範圍，計畫要在凍結前改版（AP-13） |
| 2 | 只在要改變時，裁決被排除的 1 趟（AQ-2） | G-6、A-3 | 凍結之後才改變是 contract change |
| 3 | 地標：是否納入私有 C1 候選地標（AQ-3）；座標從哪裡來（授權讀既有快取的明確路徑，或指示一次地名查詢的網路請求）；或決定 `landmarks: null` | G-10、A-4 | 地標檔的 SHA-256 記入凍結清單；凍結後不能補 |
| 4 | 以明確路徑授權讀取行程對照表與配速行程的 GPX，並確認對照表的角色（16／4／1；`role_status`） | G-4、G-8、A-5 | 研究用配速表與凍結清單都由它們產生 |
| 5 | 授權停等寬放的回歸檢查（G-REG），建議在建立研究用配速表之前 | G-7、A-5 | `DESIGN.md` §6.1 的順序；沒通過時以配速行程檢查實作，不得改用保留行程 |
| 6 | 授權以 E1-3 建立研究用配速表與凍結清單並 commit，寫明凍結清單所列數值可以進版控（RB-7(3)）；決定研究用配速表檔與公開版衍生路段表是否進版控（A-6，預設不進） | G-9、G-11、A-5、A-6 | 12/5 的凍結項目 |
| 7 | 決定是否接受並授權 #23 R2-23-01 的建議改進（明寫 `fetch-engine-times` 失敗訊息中否定句的範圍、補從空快照目錄起跑的回歸測試） | 治理 §1.2（non-blocking finding 的後續事項在 acceptor 接受前只是 tracked item）；Alternate §3.3 | `run_e1.py` 在 FM-6 程式指紋的範圍內：凍結之後任何修改都使 E1 的 FM-8 核對停止；不進行也不阻擋凍結 |
| 8 | 知悉凍結的時點與其他 Specs 的關係：凍結之後修改 FM-6 範圍內的任何檔案（`ingest/`、`pace/` 全部 `.py`，`contracts/` 的 `__init__.py`、`schemas.py`、`validate.py`、`freeze_manifest.py`，`experiments/e1_lite/` 全部 `.py`）都會使 E1 的核對停止 | 第 11 節；derivation §11 | 安排凍結的時點：在已知會修改這些檔案的工作之後，或接受凍結後需在讀取保留行程之前依「取代與作廢」重新凍結 |
| 9 | （若要公開）push 凍結 commit | G-12、RB-1 | 本機 commit 已滿足 AB-11 的紀錄要求 |

凍結之後、不屬 12/5 的 acceptor 事項：A-7（正式 E1 Lite、解封、第一次真實路線請求，含 SPEC-R1 NV-1）、A-8（若 G-E2 無法在解封前定義封存資料的 E2 部分，是否同意第二次讀取）、AR-22-1～AR-22-5、W-E1-RUN 的目錄安排（C-23-3、C-23-6、C-23-9、C-23-10；專用、空、版控外的封存目錄）。

**規劃提示（不是裁決）。** 第 1～6 項完成後，凍結的執行（G-8～G-11）是一個以 SPEC-E1 寫定的程式在真實資料上執行的 work item；它的 lane、執行者與證據要求，由 DA 在 acceptor 授權成立時依 Bindings 第 4、5 節判定（涉及 H-2、H-3，Bindings 第 5 節的 Lightweight audit 觸發條件可能成立）。本 record 不預先作這個判定。

## 9. 仍 open 的 follow-ups／tracked items

下列都**不是已完成的項目**，也不是 SE1-AC 的未完成部分。依治理 §1.2，follow-up 與 non-blocking finding 產生的後續事項在 acceptor 接受並授權前只是 tracked items，不得作為新工作執行；屬 OC-1 boundary 內、由 DA 之後 derive 進某份 derived contract 的，以該 derivation record 的 boundary determination 為據。

| ID | 內容 | 來源 | Owner／required authority |
| --- | --- | --- | --- |
| W-E1-DATA、W-E1-SCOPE、W-E1-LM、W-E1-FREEZE | G-4／G-8、G-5、G-10、G-9／G-11 | derivation §8.3 | **acceptor**（第 7、8 節）。W-E1-FREEZE 是 SPEC-E1 尚未完成的分配義務 |
| W-E1-RUN | 凍結之後的正式 E1 Lite；AR-22-1～AR-22-5；C-23-3、C-23-6、C-23-9、C-23-10；CL-E1-21 第 1 項的版控外確認 | derivation §8.3；`decision-20261119-issue22-qda.md` §2.4 | **acceptor**（OC-1 §4.2、RB-7(2)）；前提 G-13 |
| R2-23-01 | `fetch-engine-times` 失敗訊息的否定句範圍與空快照目錄的回歸測試（Low，non-blocking） | `audit/issue-23-c1-alt.md` §3.3；worklog #23 §11.3 | 內容 owner #23 Executor；**是否進行由 acceptor 接受並授權**（治理 §1.2），須在真實凍結之前（第 8 節第 7 項）；routing 由 Orchestrator |
| O-ALT-1 | `requests_sent` 的階段文字在 0 次請求時也出現（Low） | Alternate §5；worklog #23 §11.3 | 只記錄；若進行 R2-23-01 可以一併考慮 |
| C-R2-22-01 | 只 fsync 暫存檔，不 fsync 目錄；不保證任意斷電後的目錄項目 | #22 cycle 2 R1 §7；FA §3.6 | 操作限制。**DA** 在 G-DOC 決定 `DESIGN.md` Limitations 的寫法（不得宣稱 crash durability）；真實目錄與故障處置屬 **acceptor**（W-E1-RUN） |
| C-23-11 | 對上層目錄以 `lexists` 查四個固定名稱 | worklog #23 §11.2 | Executor（說明）；acceptor（W-E1-RUN 的目錄安排） |
| TI-E1-AP7 | 計畫之後若發布新版本，AP-7 與第 5 節同句依 CL-E1-9 改寫（含 C-23-8） | `decision-20261119-issue20-qda2-escalated.md` | **DA**；讀取保留行程之後不得再改 AP-7 的標示 |
| TI-E1-AP8 | 計畫之後若發布新版本，AP-8 寫明取整方式（CL-E1-15） | `decision-20261119-issue21-qda.md` | **DA** |
| TI-E1-RTE-1 | `ridden_share_pct` 的取整與 SPEC-001 5.5 的 0／大於 0 分支句子、S42 的一致性 | `decision-20261119-issue21-qda.md` §1.5 | **G-RTE derivation 的 DA**（第 11 節） |
| TI-C14-5（使用端） | 由凍結清單建立 `FrozenEntry` 並交給 `routing` 嚴格模式 | derivation FM-7、§11 | **DA**，承接者 G-E2／G-APP |
| C-18-4、C-18-5 | FG-6 約束未來的 `ingest_version` 字串（`ingest-[a-z][1-9]-[1-9][0-9]?`），FG-8 約束 FM-6 目錄下新 `.py` 的名稱（`[a-z_]+([0-9][a-z_]*)?`） | `decision-20261119-issue18-qda1-escalated.md` §3.3 補充 4 | **DA**；誤拒時改用語法內的值或 route DA，Executor 不得放寬（第 11 節） |
| C-18-3、C-19-3、C-19-4、#20 NV-R2-2、C-21-8 | 真實資料上的核對、角色確認、`margin_basis` 落在哪個分支、真實熟悉度與幾何 | 各票 worklog 與 audit | **acceptor**（RB-7） |
| C-19-5 | `PYTHONPATH=src` 的 E1 執行指令補進 `DESIGN.md` §10 與 `README.md` | worklog #19 | **DA**，G-DOC |
| RV-E1-1～RV-E1-3 | `DESIGN.md` §6.2「其餘項目尚未寫定」、§9.1 模組表（`contracts/freeze_manifest.py`、`experiments/freeze/`）、§10 的 E1 指令 | derivation §11 | **DA**，G-DOC。derivation 寫定的時機條件「SPEC-E1 phase acceptance 之後」**自本 record 起成立**；文件同步之前，狀態報告以程式與紀錄為準 |
| G-REG | 停等寬放的回歸檢查 | first-run §6；derivation G-7 | **acceptor**（RB-7）；DA 在授權後 derive |
| NV-3 類（各票） | Executor 的突變紀錄只在 session scratchpad，不在 repo | 各票 worklog；SIA NV-SIA-4 | Executor／Orchestrator（資訊）；SIA 與本 record 的判斷不依賴它們 |

## 10. NOT VERIFIED、NOT RUN

| ID | 事項 | 狀態 | Required authority |
| --- | --- | --- | --- |
| NV-E1-RES | E1 Lite 的任何數字（配速行程的留一趟、保留行程、H1 的判定、路線引擎欄位） | **NOT RUN** | **acceptor**（OC-1 §4.2；W-E1-RUN） |
| NV-SIA-2 | 真實 16／4／1 的角色、真實清單雜湊、AQ-1～AQ-3 的決定、私有 C1 清單的事前性、真實研究用配速表／衍生路段表／地標檔／凍結清單／commit | **NOT VERIFIED**（本 run 沒有 RB-7 授權，沒有取得資料） | **acceptor**（RB-7） |
| NV-SIA-3 | 真實 GPX 上的 CL-E1-24 比對、規模與效能、真實檔案系統的 hard link／fsync／crash 行為、目錄是否在版控外；GPX 在 `pace-geometry` 與 E1-6 之間不變 | **NOT VERIFIED** | **acceptor**（W-E1-RUN） |
| NV-RTE-REAL | 路線引擎時間的真實請求與回應（SPEC-R1 NV-1） | **NOT RUN**（本 run 不連網） | **acceptor** |
| NV-SIA-4 | 七票 Executor 與既有 Reviewers 的外部突變執行器與 raw logs、外部 rollout | 未在 repo 重現 | Executor／各 Reviewer（原 evidence）；Orchestrator（保存） |
| NV-ISSUE | GitHub 上 Issues #17～#23 的現況與原文位元組的雜湊 | **NOT VERIFIED by this DA**（本 DA 沒有原文檔、沒有呼叫 GitHub）；建立雜湊在 run record 第 4 節 | **Orchestrator** |
| NV-PY | E1 的 evidence 只在 Python 3.11.2（Windows）上取得 | Python 3.13 以後與其他平台 **NOT RUN** | 同 SPEC-R1 phase acceptance 第 7 節 NV-PY 的處置（Orchestrator 追蹤，DA 在 G-DOC 決定文件寫法） |
| NV-SIA-6 | E2 的封存擴充、Oracle、Runner、`FrozenEntry` 使用端、產品的 `ridden_share_pct`、整個 OC-1 boundary 與 release | 不在本 Spec | 相應的 DA derivation；真實資料與執行仍屬 acceptor |

## 11. 不屬本 Spec、不得記為已涵蓋的範圍（derivation §8.2）與對 G-RTE、其他 Specs 的影響

**§8.2 逐項保留，不在本接受內**：第 5 節 G-4～G-13 的每一項；凍結之後的全部執行；E1 Lite 的任何數字；E2 的任何部分（題庫、Oracle、Runner、三組設定、凍結清單的 E2 段落、封存資料的 E2 部分）；TI-C14-5 的使用端；`ridden_share_pct` 的產品實作；`DESIGN.md`、`README.md` 的文件同步。以合成資料得到的端到端結果只證明程式的行為，不是 E1 Lite 的結果。

**對 G-RTE（本 run 的下一個 derivation）：**
- **TI-E1-RTE-1**：SPEC-RTE（或同等的 Spec）必須明確寫定 `ridden_share_pct` 的取整，並使它與 SPEC-001 5.5 的 0／大於 0 分支句子、S42 一致。CL-E1-15 只適用 E1 的 AP-8，**不定義、不約束** `ridden_share_pct`；沿用捨去小數是可選的方案之一，但不得只以「E1 已採捨去」為依據。若屆時涉及 SPEC-001 已由 acceptor 裁決的語義，由 G-RTE 的 derivation 判斷是否需要 acceptor。E1 不需要等它。
- **FM-6 程式指紋**：G-RTE 若修改 `contracts/__init__.py`、`schemas.py`、`validate.py`（例如契約 2 的路線目錄驗證），或 `ingest/`、`pace/` 下的任何 `.py`，在真實凍結之前不影響 E1；在真實凍結之後會使 E1 的 FM-8 核對停止，只能在讀取任何保留行程之前依「取代與作廢」由 DA 以 decision record 重新凍結（讀取保留行程之後屬 AR-22-3，acceptor）。G-RTE 的 derivation 應寫明它是否觸及這些檔案，供凍結時點的安排（第 8 節第 8 項）。
- **欄位語法**：G-RTE 或其他 Spec 若在 `ingest/`、`pace/`、`experiments/e1_lite/` 新增 `.py`，名稱須符合 FG-8；若變更 `ingest_version`，新字串須符合 FG-6；否則真實凍結時 E1-2 會拒絕（C-18-4、C-18-5）。
- G-RTE 不得修改 SPEC-E1 的程式或測試；修改 `ingest`、`pace`、`contracts` 時，須在其 self-verification 中保持 SPEC-E1 的測試（含 `tests/test_e1_run.py` 的端到端合成測試）全數通過。

**對其他 Specs 與 derivations：**
- **SPEC-B1、SPEC-R1、SPEC-UI0**：不受影響。E1 只呼叫其既有函式；它們的程式與測試自 BASE 起沒有修改，本 pytest 包含它們的全部測試並通過。本 record 不為它們的後續 delta 背書。
- **G-E2**：必須以 FM-1～FM-7 為凍結清單的容器（新的 `format` 版本，並寫明 E1 的核對程式如何處理它）、以 IS-6 為封存資料的擴充點，並在解封之前定義封存資料的 E2 部分（G-13）；E2 的 Oracle 可以使用 `contracts/freeze_manifest.py`；承接 TI-C14-5 的使用端。
- **G-REG**：仍是獨立的 BLOCKED 項目（acceptor，RB-7）。
- **G-DOC**：RV-E1-1～RV-E1-3、C-19-5、C-R2-22-01 的 Limitations 寫法、NV-PY 的版本陳述；不得把合成結果寫進 `DESIGN.md` §11 Results。
- **OC-1 的分配核對**：本 Spec 使 AB-11 的 E1 部分有了分配與 evidence（真實凍結除外）；AB-11 的 E2 部分（G-E2）仍未分配。SIA-R1-G01～G13（`decision-20261118-spec-r1-phase-acceptance.md` §10）中除 G11 的 E1 部分外沒有變化。SPEC-E1 不是 OC-1 最後一份未結 Spec；之後同一 OC-1 最後一份未結 Spec 的 SIA **MUST** 重新作全部 derived Specs 的分配涵蓋核對（該 record §10.1 第 3 點）。

## 12. 是否改變 accepted 語義、boundary、authority、escalation

**是否改變 accepted 語義：否。**
- 本 record 只依既有 evidence 判定 SPEC-E1 的 phase acceptance 與 12/5 Gate 的現況；沒有修改 OC-1 的 intent、scope、constraints 或 acceptance semantics，沒有修改 SPEC-E1 的 AC、invariant、gate 或 CL-E1-1～CL-E1-24。
- 第 7 節的狀態沿用 derivation 第 5 節的條件與 required authority，只更新事實狀態；第 8 節是 derivation 第 9 節 A-2～A-6 與既有 tracked items 的具體化。第 11 節對 G-RTE 的影響是既有條文（FM-6、FG-6、FG-8、TI-E1-RTE-1、derivation §11）的直接適用，不是新要求。
- 沒有新增 Must、沒有引入 Should、沒有恢復已接受的 Scope Reduction（不與 Google Maps 比較、不做 P90 或任何百分位數模型、不做迴歸或 LightGBM），沒有修改 OC-1 的 acceptance boundary，沒有把正式執行增列為條件。
- 沒有豁免任何 audit 或 gate；沒有 defer 任何 blocking finding；沒有改變高風險類別（E1-1～E1-7 的 H-1／H-2／H-3 標示維持）或 assurance 要求。

**Boundary：在 OC-1 boundary 內**（`derivation-spec-e1.md` 第 3 節；OC-1 §2.1 第 1、5 項、§4.1）。SIA 範圍五判定 traceability 與 boundary 符合，沒有 boundary finding。

**需要 acceptor：** phase acceptance 本身不需要（治理 §2.1、§3.8 屬 DA）。之後的路徑需要的 acceptor 動作列在第 7、8 節與第 9、10 節的 required authority 欄；本 record 不代行其中任何一項，包括解封、真實凍結、真實執行、私有資料的讀取、R2-23-01 改進的接受、push。

**Escalation：沒有**（第 2 節第 7 點）。

## 13. 狀態（分開陳述，治理 §3.8）

- **SPEC-E1 phase acceptance**：**接受**（本 record）。orch-default §7 P10 的兩個條件（SIA closure、DA phase acceptance record 引用之）自本 record 起都存在。
- **SPEC-E1 的 Spec completion**：Spec 層級的 completion predicates 由 Orchestrator 依 record 核對；本 record 不代為宣告 run 的狀態更新。W-E1-FREEZE（G-11）仍是 SPEC-E1 未完成的分配義務（BLOCKED，acceptor）。
- **12/5 E1 凍結**：**未完成**（第 7 節）。
- **AB-11 的 E1 部分**：**不是 PASS**（BLOCKED，G-11）。
- **E1 Lite**：**NOT RUN**。
- **Run completion**（`run-20261118-oc1-run3`）：本 record 不宣告；G-RTE 尚未開始。
- **OC-1 completion**：**未完成**，最終 closure 不成立。
- **Release authorization**：沒有。合併進 `main` 由 acceptor 進行（RB-1）。
- **Issues #17～#23**：本 record 不變更。

## 14. 受影響的 work items 與 evidence

- run record §5 frontier 第 10 列（SPEC-E1 SIA → DA phase acceptance）：本 record 是其 phase acceptance。
- run record §5 frontier 第 11 列（G-RTE derivation）：承接 TI-E1-RTE-1 與第 11 節的 FM-6、FG-6、FG-8 影響。
- 之後 derive 的 G-E2、G-REG、G-DOC：第 11 節。
- **Completion report（交 acceptor）**：第 8 節的動作清單；第 10 節的 NOT RUN／NOT VERIFIED；第 9 節中 required authority 含 acceptor 的各項。

## 15. 執行紀錄

本 DA 讀了 Bindings m3 全文；`.claude/agents/gov-design-authority.md`；治理 §1.2、§3.8、§4.7、§5.3；orch-default v2.2 中 phase acceptance、§6 SIA dispatch 與 P10 的段落；OC-1 全文；first-run derivation 中 AB-11、G-E1、G-E2、G-REG、G-RTE 的列；`derivation-spec-e1.md` 全文；SIA record 全文；run record 全文（第 1～8 節，事件 1～69）；SPEC-R1 phase acceptance 全文（格式與判定方式）；`decision-20261119-issue22-qda.md` 的 AR-22-1～AR-22-5 與相關行、`decision-20261119-issue21-qda.md` 的 TI-E1-RTE-1／TI-E1-AP8 相關行、`decision-20261119-issue20-qda2-escalated.md` 的 TI-E1-AP7 相關行、`decision-20261119-issue18-qda1-escalated.md` 的 C-18-4／C-18-5 相關行；`audit/issue-23-c1-alt.md` 的 §3.3 disposition 與 R2-23-01 相關行；`worklog/issue-23.md` 第 11.2～11.4 節；`DESIGN.md` 中「回歸檢查」與「12/5」的相關行；七份閉合 Ticket audit records 的最後一行。

執行了：`git rev-parse HEAD`、`git status --short`、`git diff --name-status`（`f05c1a9..HEAD`、`182754c..a3ba372`、`a3ba372..HEAD` 的非 record 部分）、`git diff --quiet`（第 6 節所列路徑）、`git merge-base --is-ancestor`（七個 subject、BASE、SIA HEAD）、第 6 節的 pytest、contracts CLI、xfail／skip 搜尋、`git ls-files` 路徑字串檢查、`experiments/freeze` 是否存在；SIA record、七份 Ticket audit records、兩份 FA rulings、`derivation-spec-e1.md` 的 SHA-256；計畫檔的加入 commit 與規則 T 雜湊；限定在 `experiments/e1_lite/`、`src/moto_copilot/contracts/freeze_manifest.py` 的用語搜尋。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env` 或任何憑證，沒有執行 `experiments/` 下的任何腳本，沒有讀保留行程，沒有呼叫 GitHub，沒有網路請求；沒有修改程式、測試、worklog、Issue、`DESIGN.md`、`docs/spec/` 或其他 record；沒有派工任何 subagent。本 record 依派工指示由本 DA 在 topic branch 作本機 commit（SA-1），只 stage 本檔。

Decision: SPEC-E1 v1 phase acceptance — ACCEPT（引用 SIA closure `audit/spec-SPEC-E1-c1-r1.md`，subject `f05c1a9`，`Verdict: PASS`）。12/5 E1 凍結未完成：G-1～G-3 已達成，G-6 不擋，G-4、G-7～G-11 BLOCKED（acceptor，RB-7），G-5 待 acceptor 決定，G-12 沒有凍結 commit，G-13 屬解封前提；AB-11 的 E1 部分不是 PASS；E1 Lite NOT RUN。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不是 release authorization。
