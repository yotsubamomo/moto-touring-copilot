# Decision record — SPEC-E2 v1 的 Design Authority phase acceptance，與 E2 第一階段的凍結紀錄

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-spec-e2-phase-acceptance`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md`（事件 163；第 8.1 節；orch-default v2.2 §6、§7 P10） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，HEAD 上的 blob SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`docs/requirement`、`docs/spec`、`docs/cr` 自 `873e37a` 起沒有變更（`git diff --quiet 873e37a HEAD -- …`，exit 0） |
| Spec | **SPEC-E2 v1**：`derivation-spec-e2.md`（HEAD 上的 blob SHA-256 `95428563e2b5a22ece3b60b47f7ba8a32cb431f71fa6b8c85ca890c1ee37d256`；最後一次修改是 `2448c7e` 追加的 CL-E2-26）＝第 2 節引用的段落＋第 5 節的 DA 決定＋第 6 節 E2-1～E2-7＋第 7 節的分配＋第 8 節 SE2-AC1～SE2-AC7 與 §8.2＋第 14 節 CL-E2-2～CL-E2-26（含 §6.8 E2-8、CL-E2-24 (3) 的 E2-9、§6.9 E2-10）。CL 的完整依據在第 14 節所列的 decision records（`decision-20261127-e2-obs-nc-qda.md`、`-issue48-qda.md`、`-issue50-qda.md`、`-issue50-rs-qda.md`、`-issue49-qda.md`、`-e2-aq-answers-qda.md` 等）；acceptor 的回答 D-6、D-7、D-9 在 `decision-20261127-acceptor-authorizations.md` |
| Tickets | #47（E2-1）、#48（E2-2）、#49（E2-3）、#50（E2-4）、#51（E2-5）、#52（E2-6）、#53（E2-7）、#54（E2-8）、#58（E2-9）、#59（E2-10）。Issue 內文的建立雜湊在 run record 第 4 節；本 DA 沒有呼叫 GitHub，沒有重算 Issue 內文 |
| 受審狀態 | branch `oc1-run7-e2`。SPEC-E2 的整合 subject 是 `7710d4aa9612e16da0c4a09931abee4360cde39a`（SIA R2 之後的 HEAD；pytest 在它上面執行，第 3.4 節）。本 record 寫作期間 HEAD 前進到 `e08a7597b3b9e33ac6009ca1bfd9cd132d7a526a`：`6420b13`（SRC-7，#60）與 `626c407`（SRC-4，#61）修改 `src/moto_copilot/sources/cwa.py`、新增 `src/moto_copilot/sources/forecast.py`，以及 `experiments/cwa_probe/probe.py`、它們的測試與紀錄；兩張 Ticket 的 audit 都還沒有進行。`git diff --quiet 7710d4a e08a759 -- experiments/e2 app src/moto_copilot/{planner,plan,validator,routes,routing,contracts,ingest,pace}` exit 0：SPEC-E2 的檔、兩個 `prompts.py` 與設定檔都沒有變更。工作目錄另有未追蹤的 `docs/governance/records/worklog/issue-61.md` 與不屬本 run 的 `docs/review/ui-delta-review-20261120.zip`。**本 record 的雜湊一律取自 commit 中的 blob（`git show <commit>:<path>`），不取自工作目錄** |
| 依據的條文 | 治理 §1.2、§2.1、§2.4、§2.5、§3.8、§4.4、§4.7、§5.1、§5.3；orch-default v2.2 §6、§7（P1～P10）；Bindings 第 2.5、2.6、3.3、3.6、5、7 節；OC-1 AB-10、AB-11、AB-13、§4.2；`derivation-spec-e2.md` §4.4、§5.5（EM-6、EM-10）、§7、§8、CL-E2-15 (2)、CL-E2-16 (2)～(5)、CL-E2-25 (2)、(4)；`decision-20261117-high-risk-categories.md` |
| **結論** | **接受（ACCEPT）SPEC-E2 v1 的 phase acceptance**，限第 6 節的分配範圍與第 7～9 節的限制；**沒有附加條件**。引用的 SIA closure 是 `audit/spec-SPEC-E2-c1-r2.md`（agy，cycle 1 R2，`Verdict: PASS`；R1 `spec-SPEC-E2-c1-r1.md` 是 `Verdict: BLOCKING`，SIA-E2-01 在 R2 CLOSED）。SE2-AC1～SE2-AC7 Covered（合成資料的範圍）。**E2 的第一階段凍結以本 record 記錄**（第 4 節：commit、EF-6 的 76 個檔的規則 T 雜湊（其中兩個是 audit 未完成的 SPEC-SRC D-9 檔，第 4.6 節）、`E2-AP-v3`、`SETTINGS`、`MODEL`、`MAX_TOKENS`、`EFFORT`、兩個 `prompts.py`）。AB-11 的 E2 部分、AB-10、AB-13 **都不記為 PASS**。E2 沒有任何結果；Pilot、正式 E2、真實題庫與資料仍是 BLOCKED。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不是 release authorization |

## 1. 問題

依治理 §3.8、§4.7 與 orch-default §7 P10：SPEC-E2 的十張 Ticket 都已結案、SIA cycle 1 的 R2 判 `Verdict: PASS` 之後，SPEC-E2 能否作 phase acceptance；以及依 CL-E2-15 (2)、CL-E2-16 (2)、CL-E2-25 (2)，E2 的第一階段凍結（12/5 或之前）要記錄什麼、兩階段之間的修改規則是什麼。

## 2. 裁決

**接受，沒有附加條件。** 理由：

1. **SIA 已 closure（P10 的前半）。** SIA cycle 1 的 R1（`audit/spec-SPEC-E2-c1-r1.md`，subject `fa30069`）判 `Verdict: BLOCKING`，唯一的 blocking finding 是 SIA-E2-01（`ANALYSIS_PLAN_v2.md` 與 CL-E2-23、CL-E2-24 矛盾，漏列 E2-9）。本 DA 以 CL-E2-25（發布 `E2-AP-v3`，不改寫 v2）與 CL-E2-26（v3 的三個讀法）裁決，E2-10（#59）實作 v3 並經 R1 PASS 結案。R2（`audit/spec-SPEC-E2-c1-r2.md`，BASE `fa30069`，HEAD `d99a137`，實質修正 `598aef7`）是 scoped closure review：SIA-E2-01 **CLOSED**、SE2-AC1（含 E2-10）與 SE2-AC7 Covered、變更隔離成立、新增 finding 0，最後一行 `Verdict: PASS`（第 3.1 節）。R2 是同一個 SIA instance 的第二輪，不是任何 Ticket audit 的 R3。本 record 不豁免、不取代 SIA。
2. **十張 Ticket 都依 orch-default §7 P1～P8 結案**（run record §8.1），本 DA 與 audit records、decision records 與 git 歷史交叉核對（第 3.2 節）；P9 在 phase 層由 SIA 的整合核對滿足。
3. **跨 Ticket 的不變條件成立。** SE2-AC2～SE2-AC6 在 R1 判 Covered；`fa30069..7710d4a` 中 `src/`、`app/` 與 `experiments/e2/` 的 `.py` 沒有任何變更（第 3.3 節），所以 R1 對它們的判定在最終 subject 上仍然成立，R2 只需核對 SIA-E2-01 與新增的 v3。FM-6 的 16 個檔、`E1-AP-v1`、`FM-20261120-01` 不變（SE2-AC4，第 3.3 節由本 DA 重驗）。
4. **SE2-AC1～SE2-AC7 都有 evidence**（第 6 節），合起來涵蓋 SPEC-E2 §7 分配給本 Spec 的**程式部分**。W-E2-BANK、W-E2-FREEZE 是 BLOCKED 的 work items（§7、§8.3），所以 AB-11 的 E2 部分不記為 PASS；這是分配本身寫定的限制，不是本 record 的附加條件。
5. **沒有影響完成的未決 design ambiguity。** 每張 Ticket 的 routing signals 都有 decision record（run record §8.1 的 P6 列）；Q-E2-NC 的 E-DA/D1 escalation 已由 escalated mapping 裁決（CL-E2-2 NC-1～NC-7）；SIA-E2-01 由 CL-E2-25、CL-E2-26 裁決。R2 沒有提出新的 routing signal。
6. **未結的 tracked items 都有 owner 與 required authority**（第 8 節）。它們都是 Low 的測試或文件維護、W-E2-\* 的條件、或 D-9 的後續工作，沒有一項是 SE2-AC 的未完成部分，所以不需要附加條件。
7. **Reviewer path。** Ticket 的 audits：#47 由 Codex；其餘由 agy（Bindings m8；#48 的 Codex 嘗試沒有 record）；SIA R1、R2 由 agy。R2 的 session binding 由派工者在事件 163 核對並記錄（conversation `708c1b1f-…`，model 集合只有 `gemini-4-neon-medium`）；R2 record 本身把 binding 寫成 NOT VERIFIED（pending dispatcher），這在事件 163 補足。十張 Ticket 的 Executor 都是 `claude-opus-5-5`／`high`。本 record 不主張 model diversity（R2 record 也寫 no model diversity claim）；它不影響 independence 的判定。
8. **不需要 escalation。** 本題的後果可由現有 evidence 裁決（E-DA/D1 不成立）；本 DA 對「SPEC-E2 能否 phase-accept」沒有被 FA ruling 或 Reviewer finding 推翻或爭議的先前決定（E-DA/D2 不成立）。phase acceptance 本身不需要 acceptor。

## 3. P10 的核對

### 3.1 所引用的 Spec Integration Audit closure record

| 項目 | 內容 |
| --- | --- |
| **Closure record** | `docs/governance/records/audit/spec-SPEC-E2-c1-r2.md` — Spec Integration Audit of SPEC-E2，cycle 1，R2（scoped closure review）；`primary_reviewer`（agy）自寫；123 行；最後一行 `Verdict: PASS` |
| Closure record 的 SHA-256 | `a5d6f4635e171187f3115958f523fb044ee41fe6c3c7cb9322faddc0e6428108`（本 DA 以 `git show HEAD:<path> \| sha256sum` 重算，等於事件 163 所記的 `a5d6f463…8108`）；加入於 `7710d4a` |
| 同一 cycle 的 R1 | `docs/governance/records/audit/spec-SPEC-E2-c1-r1.md`（SHA-256 `36602c321e44975a507ad6ec1e9c93c898faa10ad3b68f74a41db08af98c2d2f`），subject `fa30069`，`Verdict: BLOCKING`（SIA-E2-01）；SE2-AC1～SE2-AC6 Covered，SE2-AC7 Not covered |
| R2 的 subject | BASE `fa30069`，HEAD `d99a1379fd930f8091bf440e0b4b92e553411372`；`d99a137..7710d4a` 只多了 `0a184d8`（`tests/test_sources_fuel_val2.py` 的允許清單，SRC-7 的 DD-SRC-9，不在 EF-6、不在 SPEC-E2 的範圍）與 run record、R2 record，所以 R2 的 subject 對 SPEC-E2 就是最終整合產物 |
| Binding | 事件 163：agy conversation `708c1b1f-2994-45b7-8fbf-50a45e1da41a`（唯一一個）；`init` model `gemini-4-neon-medium`，log 中只有它；`promptLength` 等於派工 pack；exit 0；worktree 只多出 record |

### 3.2 Ticket closure（SE2-AC1）

| Ticket | 最終 audit subject／有效的最後一輪 | P6 的 decision／P8 | 核對 |
| --- | --- | --- | --- |
| #47 E2-1 | `59c1eee`＋`2eb0caf`；R1 PASS（Codex） | 無 routing signal；worklog `b699cb9` | P1～P8 成立；R1-47-01、R1-47-02（Low）有 disposition |
| #48 E2-2 | `1e3d2c8`；cycle 2 R2 PASS（agy） | RS-48-01～04：`40ebf0b`（CL-E2-6～8、TI-E2-TOWN-FMT）；worklog `4df1612` | P1～P8 成立 |
| #49 E2-3 | `3c5cc31`；R1 PASS（agy） | C-1、C-2、C-8：`14f592c`；worklog `1ec8ff4` | P1～P8 成立 |
| #50 E2-4 | `edfbffa`；cycle 2 R2 PASS（agy） | C-3、C-4：`20f29bd`；RS-50-01：`49047c3`；worklog `e8d3b6b` | P1～P8 成立 |
| #51 E2-5 | `d017b0a`；R1 PASS（agy） | 無 routing signal；worklog `746d7ab` | P1～P8 成立；R1-51-01（Low）有 disposition |
| #52 E2-6 | `ffbb3d8`；cycle 2 R2 PASS（agy） | RS-52-01、R1-52-02：`e2c4e2f`；worklog `7d546d8` | P1～P8 成立；R1-52-01（Low）有 disposition |
| #53 E2-7 | `8bc557c`；R1 PASS（agy） | C-1、C-2、C-5：`0f7c330`；worklog `b7d65b1` | P1～P8 成立；R1-53-01（Low）有 disposition |
| #54 E2-8 | `c077f79`；R1 PASS（agy） | C-1、C-2：`4120a26`；worklog `70e2fe5` | P1～P8 成立；R1-54-01（Low）有 disposition |
| #58 E2-9 | `ee0e70c`；R1 PASS（agy） | 無 routing signal；worklog `23c4541` | P1～P8 成立 |
| #59 E2-10 | `598aef7`；R1 PASS（agy） | C-1～C-3：`2448c7e`（CL-E2-26）；worklog `b9fc641` | P1～P8 成立 |

### 3.3 本 DA 在 HEAD `7710d4a` 親自執行的檢查

| 檢查 | 結果 |
| --- | --- |
| `git diff --quiet 873e37a HEAD -- docs/requirement docs/spec docs/cr` | exit 0 |
| `git diff --quiet fa30069 HEAD -- experiments/e2 ':!experiments/e2/ANALYSIS_PLAN_v3.md' src/moto_copilot/planner app` | exit 0；`git diff --name-only fa30069 HEAD -- src experiments app tests` 只有 `experiments/cwa_probe/`（SRC-2 的修正與探測摘要）、`experiments/e2/ANALYSIS_PLAN_v3.md`、`tests/test_e2_analysis_plan_v3.py`、`tests/test_cwa_probe.py`、`tests/test_sources_fuel_val2.py`；`src/` 沒有變更 |
| E1 凍結：`contracts.freeze_manifest` 讀 `experiments/freeze/FM-20261120-01.json` | `manifest_violations` 為空；規則 T `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`；`verify_code_fingerprint` 對 FM-6 的 16 個檔通過；`E1-AP-v1`（`experiments/e1_lite/ANALYSIS_PLAN.md`）規則 T `1465dbee…79cf`；`git diff --quiet 774dfcc HEAD -- experiments/freeze experiments/e1_lite/ANALYSIS_PLAN.md` exit 0 |
| `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` | 0 |
| EF-6 與計畫、設定、提示的雜湊 | 以 `git ls-tree -r --name-only <commit> -- src/moto_copilot experiments/e2` 列出 `.py`，逐一 `git show <commit>:<path>` 後以規則 T（CR LF → LF，SHA-256）計算，在 `7710d4a` 與 `e08a759` 各算一次（第 4.5 節）；在 `7710d4a` 時另以工作目錄的檔案重算，除了當時實作中的 `cwa.py` 之外全部相同 |
| pytest | 見第 3.4 節 |

### 3.4 pytest

本 DA 在 repo 之外、HEAD `7710d4a` 的暫時 git worktree 中，以主 checkout 的 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` 執行兩次：

| Checkout | 結果 |
| --- | --- |
| `git worktree add --detach`（預設的 `core.autocrlf=true`：追蹤檔以 CRLF 寫出） | `1 failed, 13532 passed in 483.10s`，exit 1。失敗的是 `tests/test_e2_oracle.py::test_or1_the_rule_t_hash_ignores_crlf_and_the_rule_b_hash_does_not`：測試把 fixture 的 `\n` 換成 `\r\n` 再期待規則 T 雜湊不變，但 fixture 在這種 checkout 中已經是 CRLF（`E2-BANK-v1.json` 有 204 個 CR；index 中是 LF），換行變成 `\r\r\n`。這是測試對工作目錄換行的假設，不是程式缺陷（第 8 節 TI-E2-EOL-1） |
| `git -c core.autocrlf=false worktree add --detach`（追蹤檔以 LF 寫出，與主 checkout 相同） | **`13533 passed in 464.55s (0:07:44)`**，exit 0；沒有 failed、error、skipped 或 xfail |

LF 的結果等於派工者在 `5bdbf63` 的 `pt59`（`13533 passed`）；`5bdbf63..7710d4a` 只有 `tests/test_sources_fuel_val2.py` 的允許清單（`0a184d8`）與紀錄。這只證明合成資料的測試在最終 subject 上通過；不是真實資料、真實 API 或 E2 的證據。

`7710d4a..e08a759` 的 SRC-7、SRC-4 實作與測試不在這兩次執行內；它們的 pytest 證據屬各自的 Ticket 與 audit。

## 4. E2 第一階段的凍結紀錄（CL-E2-15 (2)、CL-E2-16 (2)、CL-E2-25 (2)）

### 4.1 Commit

**第一階段的 commit 是加入本 record 的 commit**（本 record 的 commit hash 由 run record 記錄；本 record 不能包含自己的 commit hash）。該 commit 只新增本檔；它的父 commit 是 `e08a7597b3b9e33ac6009ca1bfd9cd132d7a526a`，所以第 4.2～4.5 節的每一個雜湊在兩者上相同。第二階段（W-E2-FREEZE）以本節的值比較。

### 4.2 分析計畫

| 項目 | 值 |
| --- | --- |
| 第一階段凍結的計畫 | `plan_id` **`E2-AP-v3`**（檔中恰有一個 `plan_id:` 宣告，第 3 行） |
| 路徑 | `experiments/e2/ANALYSIS_PLAN_v3.md`（E2-10，`598aef7`） |
| 規則 T SHA-256 | **`c5d7e396c0537452ca313470d7947870a402ad2f4918cb0771b0c94cfe28e608`**（blob 沒有 CR，規則 T 等於原始位元組的 SHA-256） |
| 保留、不再是凍結對象的版本 | `E2-AP-v1` `experiments/e2/ANALYSIS_PLAN.md` `aa5f6d20152c38cb6090368359561dc6067ff90b7a1e309fee138a8109040f7a`；`E2-AP-v2` `experiments/e2/ANALYSIS_PLAN_v2.md` `14dd77ae8721bf71f8a367fdfefaa6c8c46352531f0467bc24103a46e922f302`。兩者位元不變（AP2-10），第二階段的清單的 `analysis_plans.e2` 指向 v3（CL-E2-25 (2)） |

### 4.3 設定（CL-E2-15 (2)：`MODEL`、`MAX_TOKENS`、`EFFORT`、`SETTINGS`）

| 名稱 | 定義的檔 | 值 | 該檔的規則 T SHA-256 |
| --- | --- | --- | --- |
| `MODEL` | `src/moto_copilot/planner/llm/budget.py` | `"claude-sonnet-5-5"` | `c147f4221f8fb2484322f738559937ddb055d93424c403bac6e77e6299200441` |
| `MAX_TOKENS` | `src/moto_copilot/planner/llm/budget.py` | `4096` | 同上 |
| `EFFORT` | `src/moto_copilot/planner/llm/transport.py`（`experiments/e2/transport.py` 匯入同一個常數，不另外定義；CL-E2-15 (2) 的「`transport.py` 的 `EFFORT`」就是這一個） | `"medium"` | `923fbbe87b5eac64c5b5a4cc80b9b9fb2b99b30d7693da9b079b21741f99d99f`（`experiments/e2/transport.py`：`ac41f0f77c6c35a63d5a58159fee5d24e3db0e759bae70d421254873858426e7`） |
| `SETTINGS` | `experiments/e2/manifest.py` | `{"model": "claude-sonnet-5-5", "effort": "medium", "max_tokens": 4096, "repetitions": 1, "a2_max_model_calls": 10, "group_order": ["A1", "A2", "A3"]}` | `3b652f261dd0b4331ae2fb1e8bd83f8dbf0631417932f365da591e207aec58d8` |

`a2_max_model_calls = 10` 是 MVP 的設定，沒有驗證過（`manifest.py` 的說明）。

### 4.4 提示

| 檔 | 規則 T SHA-256 |
| --- | --- |
| `experiments/e2/prompts.py` | **`d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`**（等於 #52 的 C-10 所記的 `d0224234…5c7c`） |
| `src/moto_copilot/planner/llm/prompts.py` | **`de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`** |

`tests/test_e2_runner.py` 的 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 固定這兩個雜湊。

### 4.5 EF-6 的全部雜湊（EM-6：`src/moto_copilot/` 與 `experiments/e2/` 下的全部 `.py`，規則 T）

第一階段的 commit 上共 **76 個檔**（`experiments/e2/` 12 個、`src/moto_copilot/` 64 個），依路徑排序。與 SPEC-E2 的整合 subject `7710d4a`（75 個檔，彙總 `d9fc72006ab85e5fdd59027afd8665e08f3daec7b8d92c583a34164d90365171`）相比只有兩個差異，都是 SPEC-SRC v2 的 D-9 項目、audit 尚未進行：`src/moto_copilot/sources/cwa.py`（`7710d4a` 上是 `b7a4628d036f06af052248cc4693b1393e9d822e2f7840c1dffeedeb2cc9f57f`，SRC-7 #60 的 `6420b13`）與新增的 `src/moto_copilot/sources/forecast.py`（SRC-4 #61 的 `626c407`）。它們列在下表，因為第一階段的紀錄是 commit 上的 EF-6；但它們**不因本 record 而成為已審查或已接受的內容**：第二階段比較時，它們仍須依 R-S7 對應到已以 independent audit 結案的 SRC-7、SRC-4（第 5 節），而且之後的修改照常記錄為差異。這是 `manifest.code_fingerprint` 在一個只有已追蹤檔案的 checkout 上會得到的 `code.files`。另記一個彙總值以便機械比較：把 `{路徑: 雜湊}` 以 `json.dumps(…, sort_keys=True, separators=(",", ":"))` 編成 UTF-8 後的 SHA-256 是 **`fbd546bcb157bafc3bd122a93179c6f9ed10ac0caa9005d6937da41742af4a9d`**；它只是本 record 的比較輔助，不是 EM-\* 的欄位，第二階段仍逐檔比較。

| # | 路徑 | 規則 T SHA-256 |
| --- | --- | --- |
| 1 | `experiments/e2/bank.py` | `8fd7605a9bc1d76e5eaa9ddb710762c66bf883dafcad20a3c3d30dde0ef8871f` |
| 2 | `experiments/e2/freeze_e2.py` | `408187db5b6309cf06c21612960118fadda6938e9d7c91aaa2bccd1f8a0c00ba` |
| 3 | `experiments/e2/groups.py` | `94255cd1ee301a6bed0a626260e27dd69239d4f21a948f726e0407460b60b1be` |
| 4 | `experiments/e2/manifest.py` | `3b652f261dd0b4331ae2fb1e8bd83f8dbf0631417932f365da591e207aec58d8` |
| 5 | `experiments/e2/metrics.py` | `0a9f7651ef7ec19bf4e232784746c56be7ec839ff23260584cde235b60721f5f` |
| 6 | `experiments/e2/oracle.py` | `610b08a8534886a3f5446ee595ae6a7446f445adcb3d798e51bb39bec8b09fb8` |
| 7 | `experiments/e2/prompts.py` | `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c` |
| 8 | `experiments/e2/report.py` | `393b58e1945c6d49191d4e51a364b912765b8bb044eef0e4ddf2b60b5c7db041` |
| 9 | `experiments/e2/run_e2.py` | `34afa54d93aff898fa523ff92ac8a86670f0db7ad9d594358116631d202745a5` |
| 10 | `experiments/e2/runner.py` | `e691b6aca7693ffede861f28db350e42bcca84f3a166cd944cbde6b6083b8ac5` |
| 11 | `experiments/e2/tools.py` | `b47bc98a60ab4c7a9ef5bb548142a134101334200e97b2b7438b225b15b76bab` |
| 12 | `experiments/e2/transport.py` | `ac41f0f77c6c35a63d5a58159fee5d24e3db0e759bae70d421254873858426e7` |
| 13 | `src/moto_copilot/__init__.py` | `890ee7036f173e49eec3cfca07d56afe6143dd86d72b1a083fd29b49588772ef` |
| 14 | `src/moto_copilot/contracts/__init__.py` | `bf29823149165a35f99190e442ff80007f0c94432f4bfc31ee3826ae4ff77d13` |
| 15 | `src/moto_copilot/contracts/__main__.py` | `33640569ded7122f3b7be919adddcfb63cf1d1fcc75b21433dfc226ed2bb179c` |
| 16 | `src/moto_copilot/contracts/freeze_manifest.py` | `914ede1f0ccb98cdc3b3b8c76f6e41822687cc6dc32b062f9f5a75ee41ea6014` |
| 17 | `src/moto_copilot/contracts/schemas.py` | `19064b00ae69d60c16c59c6342685894bb04924a8bf0f34e82d3ee9fcec39f76` |
| 18 | `src/moto_copilot/contracts/validate.py` | `342dcea4623cb604df9a3a4cad405c1d3399ec98c7d1a8eb4718454565ce5d91` |
| 19 | `src/moto_copilot/ingest/__init__.py` | `dcdb1b760248ea576098706c259af9b2940239ad61792a0e4dc42b8ec3dab392` |
| 20 | `src/moto_copilot/ingest/__main__.py` | `6836ca235e00743682cadc187baa2553b94311aeeb0c6298f582ee0ab9f1315f` |
| 21 | `src/moto_copilot/ingest/geometry.py` | `aec58f1fb67c6202b58ab0a9b1831f6c9ea0de54cc38bde7474d9507b766b130` |
| 22 | `src/moto_copilot/ingest/gpx.py` | `fb8b680644ce918b2a663f85abf1f0c613b1310f96dd4ca0b1bfb5db314d0012` |
| 23 | `src/moto_copilot/ingest/segments.py` | `6f2395a723ed3f0b702819cf469219224f623488f5f3559cb8a428cba924b397` |
| 24 | `src/moto_copilot/pace/__init__.py` | `3a885989dc480f25ad4247ae31bc5b63054660eb3dd4684d86b51d9534300839` |
| 25 | `src/moto_copilot/pace/table.py` | `5f9952466be7c82b8088ba33855fcf1311aab3441d85d1779a110b2ccabba4dd` |
| 26 | `src/moto_copilot/plan/__init__.py` | `188f8435d91ad1e1f885f0865b37d9db3aee2942366235622a09979b3dadc603` |
| 27 | `src/moto_copilot/plan/display.py` | `435d299d5cb2d2e105863e10afd803203fba650200bd8cac0df460d689be86cb` |
| 28 | `src/moto_copilot/plan/schema.py` | `161e6ea91ee9b7706b918583ae22dd02138d34c589fdbe93b5b52ac810445a42` |
| 29 | `src/moto_copilot/plan/tables.py` | `22cfdbf8ed2dd1f7b5e8333b02ad29557f7be74fd21e1a6d8666e50fd9c2d6c2` |
| 30 | `src/moto_copilot/plan/texts.py` | `f788b4e15f79738a6f89eabca8881509c3ac9ac6adaf2987200ea128abc0d588` |
| 31 | `src/moto_copilot/plan/validate.py` | `a8783d793c1b715eac40d66727b8bc013ff274fce9c1fa23714feaa1e8dff3f6` |
| 32 | `src/moto_copilot/planner/__init__.py` | `9713bad14cb290f95129ad978be4a36b504f880a7acbc684dd1117f6c5fbadbe` |
| 33 | `src/moto_copilot/planner/assemble.py` | `b57c504d67e922a7dd37e3a5e2daf4e51ebeeac0ae8b99bcf19f1c8839633a7e` |
| 34 | `src/moto_copilot/planner/breaks.py` | `547c272b33f91430372bad7cd5625d41ef1392fc3f1931e163cb74920fba580f` |
| 35 | `src/moto_copilot/planner/evaluate.py` | `05d3f5bdbe353e3df415a2fdda18433f47795363198a6b0c0a5431ec7a661469` |
| 36 | `src/moto_copilot/planner/form.py` | `8b55d44029a77ac3526a578e799e75e77b4d48238ca95bf8de5ffba9e9636549` |
| 37 | `src/moto_copilot/planner/guard.py` | `dea08b4bfe9e67b81abbf8b495f29a7be95feb62650c8305e5f81e4791d1847a` |
| 38 | `src/moto_copilot/planner/llm/__init__.py` | `2a77fa0b30b0e68785b85ff217b1fedabf7c6c20c52fd3ddd5264d134b42ebe2` |
| 39 | `src/moto_copilot/planner/llm/budget.py` | `c147f4221f8fb2484322f738559937ddb055d93424c403bac6e77e6299200441` |
| 40 | `src/moto_copilot/planner/llm/privacy.py` | `773cbd3e38afb755b9ddbbc48ba8c8e4849e7019d22be28817332d51d31cd9c8` |
| 41 | `src/moto_copilot/planner/llm/prompts.py` | `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3` |
| 42 | `src/moto_copilot/planner/llm/steps.py` | `3a6e261232b007de0c7c73ef163ca7b393051b3d49839e7980f03d0bfd8308fc` |
| 43 | `src/moto_copilot/planner/llm/transport.py` | `923fbbe87b5eac64c5b5a4cc80b9b9fb2b99b30d7693da9b079b21741f99d99f` |
| 44 | `src/moto_copilot/planner/profile.py` | `e555e3117e37b57cac8424312cf339718a948613e67e52cfb8ed1987c608b46e` |
| 45 | `src/moto_copilot/planner/replan.py` | `04f6d1b6f058b3a1c1c736a910f8c39baa30fd3ac86c416d9e6aa6bbc62bd187` |
| 46 | `src/moto_copilot/planner/run.py` | `097231ab0e1b6e3e17e8bfd366ee73708d2d9a4b05e62c85c7023f89c2f37509` |
| 47 | `src/moto_copilot/planner/types.py` | `f8c4211ab56bf028604cc77969cbce212ec619eba4769af96d41d08b175c3cc5` |
| 48 | `src/moto_copilot/planner/understand.py` | `066148f56776860388a85c10b764255e039422001fc2933b2f669ec6346c994a` |
| 49 | `src/moto_copilot/routes/__init__.py` | `fb3c7b5a2a93f31d7fc75fa598f5e5e30b1b94548defe1a14e4bf78d611e58c4` |
| 50 | `src/moto_copilot/routes/catalog.py` | `f253ddc7ea6b474565f1b0ce298ccaa63e36798baeb53d2a80376d388cb54c2b` |
| 51 | `src/moto_copilot/routes/checkpoints.py` | `266f3f11d99534644d6bef2fcd9d7d83b8a25a2ade57c736f0eed184c805a792` |
| 52 | `src/moto_copilot/routes/coverage.py` | `e417147a3c1b059386e6e9a99adcddf6c6b9ad23ba318dcafdb196d684a33a77` |
| 53 | `src/moto_copilot/routes/rebuild.py` | `63239d5f005be984ee9bc13bbb0353ea71b8795b411075fea7ddaebe668d6245` |
| 54 | `src/moto_copilot/routes/segmenting.py` | `2a9ee8f825e8ce4fd928091ef1f06456b3272116e4ba8cff37b586f4195273ce` |
| 55 | `src/moto_copilot/routing/__init__.py` | `fa69fa00e8ae14462edb5a08108fc6cdd8f8dca627259e47b32893fcab547c77` |
| 56 | `src/moto_copilot/routing/adoption.py` | `4340fd3e25f186ae277d2557b2cf0330803a2e906521364dcc5c10fbc454de7d` |
| 57 | `src/moto_copilot/routing/canonical.py` | `a3abdea84354debab8c8401fedd772db5fe4d0dbd42101c967cba67069cf28a8` |
| 58 | `src/moto_copilot/routing/http_transport.py` | `62d0f69db154643082442b9c6e9e22f4bb7da65f28342008ab20abb749aa91ab` |
| 59 | `src/moto_copilot/routing/request_key.py` | `a4a29a44d701996acdc6a3e30dbd69728f8a95f193bfa7ef6fa739cef96b0a36` |
| 60 | `src/moto_copilot/routing/snapshot.py` | `b29565b03361f2be1ac9334ac4603320aad40c5fe610639c31b18abe3d64a7c0` |
| 61 | `src/moto_copilot/routing/source.py` | `8b7ebde144cee022d87fb2f40dd5edf18467bea79b2c24dfb5b7a2a9c8295649` |
| 62 | `src/moto_copilot/routing/store.py` | `aa6c885933ca30f002d03d0dc9ea1c3139047b32f84139fbf8ccdbea3d2e21f2` |
| 63 | `src/moto_copilot/routing/target_gpx.py` | `5e681fec71a0762f8ccf6db4c29ccd20f9cde200782585e9f2c9fef768c72410` |
| 64 | `src/moto_copilot/routing/valhalla.py` | `90d38c3c0e13758f9d555ef9e948ac7d3a80086d640753767b3474581ea4a035` |
| 65 | `src/moto_copilot/sources/__init__.py` | `82aad4fd17465d2d0bf6d70a82ab04872d3c54c454943e9e8ee1061bf9df8923` |
| 66 | `src/moto_copilot/sources/cwa.py` | `655f82db801cfcda70e50d303f38b453f66031da64770ba309bd1687d57c902a` |
| 67 | `src/moto_copilot/sources/forecast.py` | `56f38684a400099513e9a693f70ede7c680aa50a03e0e014d4522fd5f4fc031d` |
| 68 | `src/moto_copilot/sources/fuel.py` | `822866e120c2c86c75a0df6bcd4f5bff41455306b70c95b7cb2a351a7bd3a579` |
| 69 | `src/moto_copilot/sources/road_events.py` | `e4bd9e1d86cd6dab3b20054543c7a31a1213f4c2a0340e909df080e489eebbeb` |
| 70 | `src/moto_copilot/validator/__init__.py` | `4a9b411f3859ac90ccb60dfaeb3bfe26c081939f29a59fb85321645318d1c43f` |
| 71 | `src/moto_copilot/validator/results.py` | `4717325e6715dd8794078720764087c01907857a25dea2e3a7b5a77ea097262a` |
| 72 | `src/moto_copilot/validator/rule2.py` | `a086e34eaa19ad4417cceff5c25b12794ad1d592963944bbf4818228e157cf6e` |
| 73 | `src/moto_copilot/validator/rule3.py` | `cb1b3482ac6be7befb7b7be6b1ac0b78da5776cfdd14c656b6d818ec58cb1bc9` |
| 74 | `src/moto_copilot/validator/rule5.py` | `b5f7e5ce3645c59b524a20da61810d736360eb6620a142633db87e4aad314856` |
| 75 | `src/moto_copilot/validator/rules.py` | `a4ec0089753b4d95cf6fa257108a9f1e3341165b09d8c157b2e3acff7913bcb1` |
| 76 | `src/moto_copilot/validator/status.py` | `2395d361438c481ae59e4e125905d5fc74c6ac81992171053b6930d4d7de36f5` |

### 4.6 第一階段紀錄中尚未審查的 D-9 檔

- `src/moto_copilot/sources/cwa.py`（SRC-7）與 `src/moto_copilot/sources/forecast.py`（SRC-4）在第一階段的 commit 上，但還沒有 audit。它們是 D-9 項目（G-SRC 的工具，CL-E2-16 (1)），檔案列在 SPEC-SRC v2（`derivation-spec-src.md` §12.3）。第二階段比較時，`code.files` 與 SPEC-E2 的整合 subject `7710d4a`（第 4.5 節的彙總 `d9fc7200…5171`）之間的這兩個差異，以及之後的任何修改，都要對應到已結案的 Ticket（第 5 節 R-S7）。SRC-7 的 R1 若要求修正，修正後的 `cwa.py` 照常是 D-9 的差異，不需要重發本 record。
- 在含有未追蹤 `.py` 的工作目錄上執行 `manifest.code_fingerprint` 會把它們算進去（`code_paths` 走訪檔案系統）。第 4.5 節只取已追蹤的 blob；第二階段的 W-E2-FREEZE 必須在乾淨的 checkout（`git status` 沒有 `src/moto_copilot/`、`experiments/e2/` 下的未追蹤或已修改的檔）上執行，否則停止並 route 至 DA。

## 5. 兩階段之間的規則（第一階段的 commit 之後，到第二階段 W-E2-FREEZE 的 commit 為止）

本節是 CL-E2-15 (2)、CL-E2-16 (2)～(5) 與 CL-E2-25 (2) 的落實；R-S2 的「每一項有自己的 audit」對錯誤修正是本 DA 依治理 §5.1 加上的 assurance 要求（CL-E2-15 (2) 原本只要求 DA 的 decision record）。

| ID | 規則 |
| --- | --- |
| R-S1 | **提示與設定不變，D-9 也不例外。** `experiments/e2/prompts.py`、`src/moto_copilot/planner/llm/prompts.py` 位元相同（第 4.4 節）；`MODEL`、`MAX_TOKENS`、`EFFORT`、`SETTINGS` 的值相同（第 4.3 節）。定義它們的三個檔（`budget.py`、`planner/llm/transport.py`、`experiments/e2/manifest.py`）也不修改；任何需要修改它們的錯誤，先 route 至 DA，不由 Executor 或 Orchestrator 自行判斷 |
| R-S2 | **EF-6 的其他檔只有兩種修改，每一項都有自己的 independent audit：** (a) **錯誤修正**：DA 的 decision record 寫明錯誤、修改的檔與理由，以一個 work item 實作，並以 independent audit 結案；(b) **D-9 項目**（W-VAL-R3、W-CON-WX、W-RTE-TOWN 的產品部分、G-SRC 的工具、G-KB，以及 TI-E2-T7、TI-E2-T8、TI-E2-R3 的 E2 接線）：有自己的 derivation 列出會修改的檔，Ticket 經 independent audit 結案（該 Spec 要求時另有 SIA 與 phase acceptance）。其他任何修改（重構、整理、改名、新功能）都不允許 |
| R-S3 | **FM-6 的 16 個檔不變**（CL-E2-16 (3)；E1 Lite 讀取保留行程之後不能重新凍結 E1） |
| R-S4 | **`E2-AP-v3` 不變**（第 4.2 節）。若需要新的計畫版本，只能依 AP2-10 發布新檔，並由 DA 以 decision record 寫明理由、重新記錄 `plan_id` 與雜湊；不改寫 v1～v3 |
| R-S5 | **EF-6 以外的檔**（`tests/`、`docs/`、`experiments/e2/` 下的 `.md`）不受 EF-6 約束，但 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 的兩個雜湊不得改變；第 8 節的測試維護項目可以在兩階段之間進行 |
| R-S6 | **第一階段之後的 Pilot** 只作 smoke test 與成本估算（CL-E2-15 (2)），而且需要 RB-4 的授權；Pilot 的結果不得用來修改提示或設定（R-S1） |
| R-S7 | **第二階段的比較**（CL-E2-16 (4)，W-E2-FREEZE）：以不變的 `freeze_e2.py` 寫出清單之前，把 `code.files` 與第 4.5 節逐檔比較；**每一個差異**（修改、新增、刪除的檔）都必須對應到 R-S2 (a) 的 decision record 或 (b) 的 work item（該檔在它的 derivation 中，它的 Ticket 已經以 independent audit 結案，worklog 引用 audit record 的路徑）；提示與設定與第 4.3、4.4 節相同；FM-6 不變；A3 需要的規則 3 與天氣提供者存在（否則 `run` 依 RN-6 拒絕）。任一項不成立：不 commit，route 至 DA |
| R-S8 | **D-9 項目在第二階段之前沒有完成**：W-VAL-R3、W-CON-WX、G-SRC 的工具與 A2 的 T7、A3 的規則 3／天氣提供者缺任何一項，第二階段不進行，Orchestrator 向 acceptor 回報時程（CL-E2-16 (5)、CL-E2-17）；知識庫依 CL-E2-17 的 AQ-E2-3 條件處理。Agents 不自行調整時程。第二階段約 12/9，正式 E2 在 12/10–12/12（CL-E2-15 (2)） |

## 6. 分配到的 AB 部分與累積 evidence（`derivation-spec-e2.md` §7、§8）

| AB | 本 Spec 分配到的部分 | Evidence | 狀態 |
| --- | --- | --- | --- |
| AB-11（E2 的部分） | E2 的程式（E2-2～E2-7、E2-9）、題庫與標準答案的格式、Oracle 的獨立性、E2 凍結清單的格式與核對、分析計畫（E2-1、E2-8、E2-10；凍結的是 v3） | SE2-AC1～SE2-AC5、SE2-AC7（SIA R1 第 4 節、R2）；第 3.2 節 | **程式的部分接受。AB-11 不記為 PASS**：W-E2-BANK、W-E2-FREEZE 是 BLOCKED 的 work items（§7）；E2 的正式結果不是 AB-11 的完成條件 |
| AB-10 | NFR1（E2 的結果可追溯到兩張凍結清單與留存）、NFR2（送給語言模型的內容沒有座標、軌跡、檔名、騎乘日期時間）、NFR4（缺漏時的 UNKNOWN，A3 的 TL 輸入不補值）、NFR5（模擬資料與模擬預報題的標示） | SE2-AC5、SE2-AC6；E2-2、E2-6、E2-7 的測試 | 合成資料的範圍內成立；**不記為 PASS**（真實題庫、真實執行都沒有） |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance | 第 3.4 節、第 3.1 節、本 record | 本 Spec 的部分完成；**AB-13 不記為 PASS**（其他 Specs 仍未完成） |

不分配：AB-1～AB-9、AB-12。

## 7. BLOCKED、NOT VERIFIED、NOT RUN

| 項目 | 狀態 | 缺什麼／依據 | Required authority |
| --- | --- | --- | --- |
| Pilot（W-E2-PILOT） | **NOT RUN；BLOCKED** | RB-4 的額度與執行指示；W-E2-DATA 等輸入 | acceptor |
| 正式 E2（W-E2-RUN） | **NOT RUN；BLOCKED** | OC-1 §4.2 的指示、RB-4、W-E2-FREEZE | acceptor |
| 真實的題庫與資料（W-E2-DATA、W-E2-WX、W-E2-TOWN、W-E2-BANK、W-E2-FREEZE；G2-5～G2-14、G2-15b） | **BLOCKED／未開始** | 路線端點、真實路線快照、凍結資料檔、真實預報、鄉鎮對應、研究用配速表的讀取（RB-7）、Profile 與詞彙檔的值、題庫內容；G-SRC v2 進行中 | acceptor；DA（之後的 derivation） |
| A2 的 T7、T8 與 A3 的規則 3 接線（TI-E2-T7、TI-E2-T8、TI-E2-R3；W-VAL-R3、W-CON-WX、W-RTE-TOWN、G-KB） | **未實作**；`run_e2.py` 的 `RULE3_PROVIDER` 是 `None`，`run` 對 `real` 的清單拒絕（RN-6）；`tools.py` 的 T7、T8 只是保留位置 | 產品部分的 derivation（進行中）；SPEC-E2 的新版本；G-KB 沒有 derive | DA；之後 Executor／Reviewer |
| D-6 的真實行程題 | **不存在**（D-6：E2 不出真實行程題）；`real_trip = null`；RT-D1 的揭露；E2 沒有使用保留行程；真實行程的時間準確度不在 E2 的結論內 | — | acceptor 已決定 |
| 提示的實際效果、A2 的 10 次呼叫上限、最壞情況的保留是否涵蓋工具定義（#52 的 C-5、C-6） | **NOT VERIFIED** | 真實模型的呼叫（Pilot） | acceptor |
| E2 的任何數字 | **沒有**。合成資料的端到端結果只證明程式的行為，不是 E2 的結果 | — | — |

## 8. 交接的 tracked items

| ID | 內容 | Owner | 時點與限制 |
| --- | --- | --- | --- |
| R1-47-01 | 計畫 §7 的三格狀態 | DA（AP2-10） | 計畫在第一階段凍結（R-S4）；只能以新的計畫版本處理。本 DA 建議留到 E2 之後 |
| R1-47-02 | 計畫測試的整句核對 | Executor（經授權的測試維護） | 測試不在 EF-6；兩階段之間可以進行（R-S5） |
| R1-51-01 | H2 的單邊相等測試 | Executor（測試維護） | 同上 |
| R1-52-01 | T3 民用暮光終的次分鐘捨去缺少測試案例 | Executor（測試維護） | 同上 |
| R1-53-01 | `runner.py` 的 `__all__` 沒有列 `frozen_rebuild` | Executor | `runner.py` 在 EF-6；**只併入 TI-E2-R3 的 D-9 work item**（R-S2 (b)），不單獨修改 |
| R1-54-01 | `tests/test_e2_analysis_plan_v2.py` 檔首與一個測試的 docstring 同步 | Orchestrator 派給 Executor | 測試不在 EF-6；兩階段之間可以進行 |
| W-E2-BANK 的出題規則 | CL-E2-21：不出指定地點加油或休息的題；CL-E2-22：無營業時間站點的題可以出，出了要標示並在報告中揭露計法；CL-E2-23：凍結路線目錄的名稱等於 A3 依起點、途經點、終點組成的路線名稱；CL-E2-24 (1)：題目文字中的地名都在該題的詞彙檔中 | W-E2-BANK 的 derivation（DA）與撰寫者 | 第二階段之前；違反時 W-E2-FREEZE 不 commit |
| W-E2-RUN 的計數 | 依 `run.json` 的 `detail` 寫停止的實際原因；`product_outcome`、`route_name_differs_answers`、`a3_not_in_gazetteer` 分開計數（#53、#58） | W-E2-RUN 的 worklog | 正式 E2 時 |
| TI-E2-TOWN-FMT | 鄉鎮代號的語法與 `town_record_ref` 的形狀是否相容於 W-E2-TOWN 的輸出、對應失敗的門檻 | DA | W-E2-TOWN 的 derivation 時，W-E2-BANK 之前 |
| TI-E2-T7、TI-E2-T8、TI-E2-R3 | E2 的天氣、知識庫工具與 A3 的規則 3 提供者的接線 | DA（SPEC-E2 的新版本） | W-CON-WX、G-KB、W-VAL-R3 完成後，第二階段之前（R-S2 (b)） |
| TI-E2-2STAGE | 第二階段比較的自動化（可選） | DA | 不改 E2-3 |
| #49 C-7 | 追蹤檔的位置 | W-E2-FREEZE | 第二階段 |
| #50 C-6 | 日後修改 `bank.py` 時維持 Oracle 使用的底線名稱 | 任何修改 `bank.py` 的 work item | `bank.py` 在 EF-6，修改受 R-S2 約束 |
| AQ-E2-3 的條件 | 知識庫在第二階段之前沒有完成並經審查時才問 acceptor（CL-E2-17） | Orchestrator | 第二階段之前 |
| #52 C-5、C-6 | 工具定義的保留、真實模型的試用 | acceptor（Pilot） | Pilot 時 |
| **TI-E2-EOL-1**（新） | `tests/test_e2_oracle.py::test_or1_the_rule_t_hash_ignores_crlf_and_the_rule_b_hash_does_not` 假設 `tests/fixtures/e2/E2-BANK-v1.json` 在工作目錄中是 LF：它把 `
` 換成 `
` 後期待規則 T 雜湊不變；在 `core.autocrlf=true` 的全新 checkout 中 fixture 已是 CRLF，換行變成 `

`，測試失敗（第 3.4 節）。產品與 E2 的程式沒有缺陷（規則 T 本身正確）；修正方式是測試先把讀到的位元組正規化成 LF（或 `.gitattributes` 指定該 fixture `eol=lf`） | Orchestrator 派給 Executor（測試維護；TI-APP-EOL-1 的同類） | 測試不在 EF-6，兩階段之間可以進行；在那之前，完整 pytest 以 LF 的 checkout（例如 `git -c core.autocrlf=false worktree add`）執行 |

## 9. 對 E1 Lite 與 FM-6 的影響

沒有。FM-6 的 16 個檔、`E1-AP-v1`、`FM-20261120-01` 與 `774dfcc` 位元相同（第 3.3 節）；SPEC-E2 的 Tickets 沒有修改 `src/`（SIA R1 的 SE2-AC4）。E2 的凍結清單是另一種格式（`moto-e2-freeze-manifest/1`），以 EM-3 綁定 E1 的清單，不修改它。

## 10. 是否改變 accepted 語義、boundary、authority、escalation

- **Accepted 語義：沒有改變。** 第 4 節是 CL-E2-15 (2)、CL-E2-25 (2) 要求的紀錄；第 5 節落實 CL-E2-15 (2)、CL-E2-16 (2)～(5)，其中 R-S2 對錯誤修正要求 independent audit、R-S1 把三個設定檔也列為不修改、第 4.6 節要求乾淨的 checkout，都比原條文嚴格，屬本 DA 依治理 §5.1 決定的 assurance 要求，不放寬任何 acceptor 的決定（D-7、D-9）。
- **Boundary：在 OC-1 內。** 不新增 Must，不恢復 Scope Reduction，不改日期（第二階段約 12/9、正式 E2 12/10–12/12 是 acceptor 的 D-7 與 CL-E2-15 (2)）。
- **Authority：** phase acceptance 屬 DA；本 record 沒有取得或代行任何 acceptor 的授權（RB-1、RB-3、RB-4、RB-7）。
- **Escalation：沒有**（第 2 節第 8 項）。

## 11. 狀態（分開陳述，治理 §3.8）

| 對象 | 狀態 |
| --- | --- |
| SPEC-E2 v1 | **phase-accepted**（本 record） |
| E2 第一階段的凍結 | **以本 record 記錄**（第 4 節）；自本 record 的 commit 起適用第 5 節 |
| E2 第二階段的凍結（W-E2-FREEZE） | 未進行；BLOCKED（第 7 節） |
| E2 的 Pilot、正式執行與任何數字 | NOT RUN |
| AB-11（E2 的部分）、AB-10、AB-13 | 不記為 PASS（第 6 節） |
| OC-1 | 未完成；本 record 不作任何 OC-1 層級的宣稱 |

## 12. 受影響的 work items 與 evidence

- **Work items**：W-E2-FREEZE（第 4 節是它的比較基準，第 5 節 R-S7）；W-VAL-R3、W-CON-WX、W-RTE-TOWN、G-SRC（SRC-4～SRC-7 與 Lightweight 項目）、G-KB 與 TI-E2-T7／T8／R3（R-S2 (b) 的條件）；第 8 節的測試維護項目；W-E2-BANK、W-E2-RUN（第 8 節的規則）。
- **Evidence**：`audit/spec-SPEC-E2-c1-r1.md`、`audit/spec-SPEC-E2-c1-r2.md`；第 3.2 節的十張 Ticket 的 audit records 與 worklogs；run record §8.1 與事件 162、163；本 record 第 3.3、3.4、4 節的雜湊與 pytest。

## 13. 執行紀錄

- 本 DA 只讀了已追蹤的檔案與 git 歷史；沒有讀取、列出或搜尋 `data/`、`.env`，沒有讀 GPX 或保留行程；沒有網路、GitHub、API 或 LLM 呼叫；沒有執行 `experiments/` 下的任何腳本（雜湊以 `git show` 與標準函式庫計算，E1 的核對使用 `src/moto_copilot/contracts/freeze_manifest.py`）。
- pytest 在 repo 之外的暫時 git worktree 執行（第 3.4 節：先以預設的 `core.autocrlf=true` 建立 `../pa-e2-7710d4a`，再以 `git -c core.autocrlf=false worktree add --detach ../pa-e2-7710d4a-lf 7710d4a` 重建），結束後以 `git worktree remove` 移除；沒有修改任何追蹤檔案。
- 本 record 只新增 `docs/governance/records/decisions/decision-20261128-spec-e2-phase-acceptance.md`，以 `git commit --only` 提交；沒有修改 run record。

Decision: SPEC-E2 v1 phase acceptance — ACCEPT（無附加條件；引用 SIA closure `audit/spec-SPEC-E2-c1-r2.md`，cycle 1 R2，agy，`Verdict: PASS`，SHA-256 `a5d6f463…8108`）。E2 第一階段凍結的紀錄（SPEC-E2 的整合 subject `7710d4a`）：`E2-AP-v3` 規則 T `c5d7e396…e608`；`experiments/e2/prompts.py` `d0224234…5c7c`、`planner/llm/prompts.py` `de316c50…c1b3`；`SETTINGS`、`MODEL` `claude-sonnet-5-5`、`MAX_TOKENS` 4096、`EFFORT` `medium`；EF-6 76 個檔（彙總 `fbd546bc…4a9d`；其中 `sources/cwa.py`、`sources/forecast.py` 是 audit 未完成的 D-9 檔），父 commit `e08a759`。兩階段之間只允許有 independent audit 的錯誤修正與 D-9 項目；提示與設定不變。Pilot、正式 E2、真實題庫與資料、T7／T8／規則 3 的接線仍是 BLOCKED 或未實作；AB-11、AB-10、AB-13 不記為 PASS；沒有 escalation。

## 追加（2026-11-28）：R-S9 送給模型的內容

由 Design Authority 依 WX-3（#66）的 C-2 追加（`derivation-spec-wx.md` 的 CL-WX-9）。本節只追加一條規則，第 1～13 節與第 4 節的雜湊不變。

| ID | 規則 |
| --- | --- |
| R-S9 | **送給模型的內容不變。** R-S1 的位元組核對之外，第二階段（W-E2-FREEZE，在 R-S7 的比較步驟中）另核對：以第一階段的 commit 與第二階段的候選 commit 各自的 `git archive` 匯出（`src/` 與 `experiments/e2/`），在 `python -I` 下匯入，比較 (a) `moto_copilot.planner.llm.prompts` 的三個 system prompt 字串與三個 `*_OUTPUT_SCHEMA` 的 canonical JSON、(b) E2 送給 A1、A2 的 system 文字與任務說明（`experiments/e2/prompts.py` 中組成它們的常數），每一項的 SHA-256 都必須相同；工具定義（經 API 的 `tools` 參數）只允許 D-9 項目所加的 T7、T8，T1～T6 的定義必須相同。本機的 `*_INPUT_SCHEMA` 不在比較之內（它們不送給模型，可以隨 D-9 的表而變，例如 WX-3 加入的 `R3_AREA_UNMAPPED`）。任一項不同：不 commit，route 至 DA。修改 `plan/schema.py`、`plan/tables.py`、`planner/types.py` 或 `planner/llm/` 匯入的其他模組的 D-9 Ticket，它的 R1 也以同一做法核對 (a) |
