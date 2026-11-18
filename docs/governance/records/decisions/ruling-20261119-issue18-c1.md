# Final Adjudication ruling — Issue #18（SPEC-E1 E1-2 `contracts/freeze_manifest.py`）cycle 1

| 欄位 | 內容 |
| --- | --- |
| Ruling ID | `ruling-20261119-issue18-c1` |
| 日期 | 2026-11-19（Asia/Taipei） |
| 角色 | `final_adjudicator`（`gov-final-adjudicator`），治理 §4.5 |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`（run record §6 事件 14：Alternate `VERDICT: UNRESOLVED (R1-18-01)`） |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-E1 v1（`derivation-spec-e1.md` 第 4.3 節 FM-1～FM-8、第 6.0 節、第 6.2 節 E1-2、第 8.1 節 SE1-AC6、第 13 節 CL-E1-1～CL-E1-5）＋ `decision-20261118-issue17-c171.md`（CL-E1-1、R-18-1～R-18-4）＋ `decision-20261118-issue18-c181.md`（CL-E1-4、CL-E1-5）→ GitHub Issue #18。Issue 原文：派工所附 scratchpad 檔 `issue-18-body.md`，本 FA 重算 SHA-256 `b018ec524785a498640c7933b7dd91f260fa2505e20c43c83e8c4d985d52ae5a`，與派工、run record 第 4 節相同 |
| 高風險類別 | E1-2 標示 **H-2、H-3**（`derivation-spec-e1.md` 第 6.2 節；`decision-20261117-high-risk-categories.md` 第 3.2、3.3、5 節）。R1-18-01 屬 H-2 |
| 受審 subject（cycle 1） | `e1208772ff58c48d8337cc5a698d4030cd371729`（branch `oc1-run3-e1-rte`；BASE `292150c5e03d5b5cd1511e2324ee26884c37d39e`）。實作 commits `ef73b0e`、correction `626e0c0`；`git diff --stat 292150c e120877 -- src tests experiments app pyproject.toml DESIGN.md README.md` 只有 `freeze_manifest.py`（787 行）與 `tests/test_freeze_manifest.py`（1276 行）。主 checkout HEAD `92e327e`；`git diff --name-only e120877 92e327e` 只有 R2 record、Alternate record、run record（record-only） |
| 讀過的 records | R1 `audit/issue-18-c1-r1.md`（SHA-256 `f51be955…aec2ed`）、R2 `issue-18-c1-r2.md`（`17643b07…10e3bf`）、Alternate `issue-18-c1-alt.md`（`8be2c8b2…bc32e6`），三者由本 FA 重算，與 run record 事件 11、13、14 相同；`decision-20261118-issue18-c181.md`（`6e57d510…ca7ab`，與事件 10 相同）；worklog `worklog/issue-18.md` 第 1～10 節；run record 第 5 節、第 6 節事件 9～14；前例 `ruling-20261117-issue9-c1.md`、`ruling-20261118-issue16-c1.md`。三份 audit record 與 worklog 的結論都當成待驗證主張；本 ruling 採用的事實都另行重讀原始檔或重現 |
| 依據的條文 | 治理 §1.2（boundary 段）、§2.4、§2.5、§4.2、§4.3、§4.4、§4.5、§4.6；orch-default v2.2 §5（「Review dispute 實質為設計問題」列）、§6（新 cycle）、§7（P3～P7）；Bindings m3 §2.6 RB-7、§3.2 E-FA／E-DA、§3.6、§3.7、§5、§7；Profile default v2.5 §3.2（E-DA、E-FA 的 trigger 與提出者）；高風險 decision 第 3.2、5 節 |

## Assurance

### (a) Context independence（治理 §2.3）

| Property | 滿足方式 |
| --- | --- |
| Independent context | Fresh 的 `gov-final-adjudicator` subagent，沒有繼承 Executor、Primary Reviewer、Alternate Reviewer 或 Orchestrator 的對話；派工內容只有路徑與識別 |
| Verifiable binding | 有效 mapping 為 Opus 5.5／`xhigh`（F-FA；Bindings §3.1）。本 FA 無法自證全部 assistant 訊息的實際 (model, effort)；依 Bindings §3.6 由派工者在採用本 ruling 前核對 transcript，記入 run record §6 本次 FA 派工事件 |
| Autonomous access | 自行讀取契約、`git show e120877:<path>` 的原始碼、`ef73b0e` 的對應段落、git 歷史；在 worktree `C:/Users/yotsu/AppData/Local/Temp/cx18r2`（`git rev-parse HEAD` = `e120877…`，detached）以該 worktree 的 `.venv` 執行 pytest 與記憶體內探測（stdin 腳本、只用合成值，`socket.socket`／`create_connection` 換成拒絕函式；沒有建立探測檔）。沒有讀取、列出或搜尋 `data/`，沒有執行 `experiments/` 下的腳本，沒有讀 `.env`，沒有使用 `git status --ignored`，沒有網路請求，沒有從 repo root 搜尋 |
| Self-written record | 本 ruling 由本 FA 以 Write 工具寫入，是本 FA 唯一新建的檔案。沒有修改實作、測試、契約、gates 或其他紀錄，沒有 stage／commit。Worktree 的 `git status --short` 在本 FA 執行前後相同（只有 `?? docs/governance/records/audit/issue-18-c1-r2.md`） |

### (b) 實際 model

| 角色 | Model（證據） |
| --- | --- |
| Executor | `claude-opus-5-5`／`high`（run record 事件 9、12，agentId `a79072292b8a2a1ee`；派工者核對） |
| Primary Reviewer（R1、R2） | Codex `gpt-6.1-sol`／`high`／`workspace-write`（事件 11、13 的 rollout `turn_context` 核對） |
| Alternate Reviewer | `claude-fable-5-2`／`high`（事件 14，agentId `adde4c480878d6cdc`） |
| Final Adjudicator | 有效 mapping `claude-opus-5-5`／`xhigh`；實際觀測由派工者記入 run record |

Bindings §5 沒有宣告 diversity 關係；本 ruling 不主張 model diversity。FA 與 Executor 的有效 mapping 是同一個 model。

### Capability escalation

E-FA：Bindings §3.2 採用 (M2)、(D1)。(M2)「同一 root cause 在新 cycle 再次進入 Final Adjudication」不成立：本次是 cycle 1，也沒有先前的 FA record。(D1)：本 FA 沒有需要升級的具體爭議面向——事實可以用合成值直接重現，R2 與 Alternate 對事實沒有分歧；剩下的實質問題（FM-4 對自由字串的座標排除要保證到什麼程度）是契約語義，屬 Design Authority，不是 FA 能以較高能力裁決的事（治理 §2.5「能力不代替 routing」）。不提出 trigger，作出 ruling。

---

## 1. 爭議

Alternate Review 之後仍未解的是 **R1-18-01 的殘餘**（Alternate record 最後一行：`VERDICT: UNRESOLVED (R1-18-01)`）。各 record 的立場：

| 項目 | R1 | R2 | Alternate |
| --- | --- | --- | --- |
| R1-18-01（FM-4 禁止的內容可以通過結構檢查與序列化） | High／blocking／H-2；owner Executor；required fix 末句：「若需要收緊版本字串等欄位的合法 grammar，route DA 固定語義，不由 Reviewer 制定新 grammar。不得把 FM-4 改成只禁止特定 regex 的較弱規則」 | **NOT RESOLVED**：原四個反例已拒絕；殘餘是沒有小數點或度數符號的明示座標（`lat=24,lon=121`、`24,121`、`24N 121E`）在 8 處自由字串欄位通過格式、序列化與寫入前檢查。High／blocking／H-2，owner Executor；required fix 末句：「不得以重新定義『座標僅限小數／度數符號』消除此 finding；若需要改定合法 grammar，route Design Authority，不由 Executor 或 Reviewer 自行變更契約」 | 殘餘事實**有效、未解**；但分類有誤：不是 rework 可解的 implementation defect，而是契約語義不足（**AQ-ALT-1**，required authority = DA）。理由：整數座標與 CL-E1-5 列為不得誤拒的 `category_scheme`（`curv-tercile-<整數>-<整數>`）內容上無法區分；「明示座標」沒有契約邊界、逐一補樣式不收斂；FM-4／CL-E1-5 沒有寫定「形如座標」的範圍與保證方式。Severity／blocking 不確認也不推翻；不作 closure |
| R1-18-02、03、04 | High、Medium、Medium／blocking | RESOLVED | 確認 RESOLVED |
| OBS-ALT-1（JSON 字面 `1e999` 解析為無限大並通過 `verify_freeze`） | — | — | 不屬 R2 後剩餘的 finding、不給 severity；`ef73b0e` 即存在；交 Orchestrator 依治理 §2.4 route（是否違反 CL-E1-4 屬 Reviewer；CL-E1-4「無限大」是否涵蓋溢位字面屬 DA） |

要裁決的是：R1-18-01 殘餘的處置（dismiss、defer、rework／新 cycle、交 DA），新 cycle 的條件與限制；以及 OBS-ALT-1 的 routing。

## 2. 依據的證據（本 FA 自行取得）

### 2.1 契約條款

- **FM-4**（`derivation-spec-e1.md` 第 109 行）：「凍結清單**不含** `trip_id`、座標、日期時間（`created_at` 除外）、私有路徑。`research_pace` 中的數值（門檻、餘裕係數）是 `DESIGN.md` §9.3 要求凍結並可查的設定值，不是位置資訊」。條文沒有界定「座標」在自由字串中的形狀，也沒有界定檢查要保證到什麼程度。
- **CL-E1-5**（同檔第 13 節；`decision-20261118-issue18-c181.md` 第 3 節 D-18-4 列）：FM-4 包含「對生產者自由填寫的字串掃描**形如** `trip_id`、日期、時刻、座標、`.gpx` 檔名與 `data/` 下路徑的值」；「合法輸入會不會被誤拒」欄逐項核對了真實值形狀，其中 `category_scheme` 是 `curv-tercile-<整數>-<整數>`，只核對了「兩組數字不會形成 `YYYY-MM-DD`」，沒有處理整數座標。附帶規則：合法值被誤拒時「改用不含該形狀的名稱或值，或 route 至 DA；不得由 Executor 自行放寬或刪除掃描」；「本裁決不評價這三項的實作與測試是否正確、充分」。
- **E1-2 的高風險標示**（第 6.2 節）：H-2，「格式必須排除 `trip_id`、座標與私有路徑」。**SE1-AC6**（第 8.1 節）：凍結清單不含 `trip_id`、座標、日期時間、檔名或私有路徑。
- **CL-E1-4**（`decision-20261118-issue18-c181.md` 第 2.2 節）：公開版衍生路段表「不允許重複鍵、`NaN` 或無限大（E1-2 的嚴格 JSON）」。
- **`DESIGN.md` 第 193 行**（行程描述送出前的檢查）：「這個檢查只能擋下常見的寫法，產品不宣稱行程描述一定不含私人地址」——本專案在相近問題上已有「內容檢查是有界的」寫法；它不是 FM-4 的條文，只說明兩種讀法在本專案都可能是設計選擇。

### 2.2 程式（subject `e120877`）

- `src/moto_copilot/contracts/freeze_manifest.py:95`：`_COORDINATE_TOKENS` 只有 `[0-9]+\.[0-9]+` 與度數符號；`:456`～`:457` 以這兩項辨認座標，違反訊息如實寫「a decimal number or a degree sign」。`:447`～`:449` 的 docstring 寫「no trip id, coordinate, … in any free string」，比實作寬。
- `:413`～`:445`（`_FREE_FIELDS`、`_free_strings`）：受掃描的自由字串。`manifest_text`（`:778`～`:780`）與 `write_manifest_once`（`:784`）先呼叫同一個 `check_manifest`。
- `src/moto_copilot/pace/table.py`（`e120877`）：`category_scheme(c1_max, c2_max)` 回傳 `curv-tercile-<int>-<int>`，接受任何整數；`build_pace_table` 以 `tercile_thresholds` 的結果呼叫它，該函式把兩個門檻各自四捨五入到 5 的倍數。**精確化**：Alternate 的例子 `curv-tercile-24-121` 是 `category_scheme()` 對 (24, 121) 的輸出，但經 `build_pace_table` 產生的值是 5 的倍數；`curv-tercile-25-120` 是可以實際產生的形狀，同樣是兩個整數（第 2.3 節 B 列）。這個精確化不改變 Alternate 的論點。
- OBS-ALT-1 的機制：`_strict_json`（`:524`～`:531`）以 `parse_constant` 拒絕 `NaN`／`Infinity` 字面；`1e999` 不經過 `parse_constant`，Python `json` 把它解析成 `inf`。`_is_safe_scalar`（`:598`）接受任何 `float`。`ef73b0e` 的 `_strict_json`（第 496～499 行）同樣只以 `parse_constant` 拒絕，`_is_safe_scalar` 則是 `626e0c0` 新增；機制在 `626e0c0` 之前就存在，不是 R1-18-04 的修正引入。

### 2.3 本 FA 的獨立重現（合成值，記憶體內）

在 worktree `cx18r2`（`e120877`）以 `.venv/Scripts/python.exe -B -X utf8 -`（stdin）執行；斷言匯入的 `freeze_manifest` 位於 worktree 內；網路函式換成拒絕函式；`write_text_once`、`_read_bytes`、`_check_plan`、`verify_code_fingerprint` 以 `unittest.mock.patch` 取代（後兩者與所測項目無關）；沒有寫出任何檔案。合成的合格清單：`research-01`、`curv-tercile-120-450`、`ingest-b1-1`、合法檔名與計畫路徑、虛構雜湊，`manifest_violations(...) == []`。

| 列 | 探測 | 結果 |
| --- | --- | --- |
| A1 | `lat=24,lon=121` 放進 R2 所列 8 處（`research_pace.category_scheme`、兩個 `ingest_version`、`research_pace`／`derived_segments`／`landmarks` 的 `file`〔加 `.json`〕、`analysis_plans.e1.path` 與 `code.files` 的鍵〔加合法目錄與副檔名〕） | accepted 8/8；`write_manifest_once` 走到寫入函式且 JSON 保留原字串 8/8 |
| A2 | `24,121` | accepted 8/8；writer reached 8/8 |
| A3 | `24N 121E` | accepted 8/8；writer reached 8/8 |
| A4 | 對照：`24.1,121.1` 放進 `research_pace.ingest_version` | 有違反（被拒） |
| B1 | `tercile_thresholds([...])` 的輸出 | `(110, 500)`：5 的倍數 |
| B2 | `category_scheme` 為 `curv-tercile-25-120`、`curv-tercile-20-120`、`curv-tercile-120-450` | 三者 `violations == []` |
| C1 | 公開版衍生路段表一列的 `length_m`、`moving_time_s`、`curvature_deg_per_km` 各自寫成字面 `1e999`（配速表由既有 `build_pace_table` 以合成列在記憶體建立；清單記錄兩份位元組的正確規則 B 雜湊） | 三者 `verify_freeze` 都**回傳** `VerifiedFreeze`，第一列該欄值為 `inf` |
| C2 | 同一處寫成 `NaN`、`Infinity` 字面 | `FreezeVerificationError(unreadable)` |
| C3 | 對照：`1000.0` | 回傳，值 `1000.0` |
| C4 | 清單的 `research_pace.margin_coeff = inf` | 違反清單 `['research_pace.margin_coeff is not a finite number']` |

結論：
1. R2 與 Alternate 對殘餘事實的陳述成立（A 列）。小數形狀照常被拒（A4）。
2. Alternate 第 2 節 (1) 成立：`category_scheme` 的合法形狀本身就是兩個整數（B 列）。只以「兩個整數」為內容的規則會誤拒可以實際產生的合法值；不擋這個形狀，同一欄位就能放進整數寫法的位置內容。要在兩者間劃界，需要先確定 FM-4 對這些欄位要求的是什麼。
3. OBS-ALT-1 的事實成立（C1），清單層的非有限數值則被擋（C4），與 Alternate 的描述一致。

第一次執行 C 段時，本 FA 的探測腳本以錯誤的屬性名讀取回傳值而中止（`AttributeError`，harness 錯誤，發生在 `verify_freeze` 已回傳之後）；改用正確屬性名 `derived_rows` 重跑 C 段，上表取自重跑的完整輸出（exit 0）。

### 2.4 Regression 基準（觀測，不是 gate 判定）

Worktree（`e120877`）：`PYTEST_DEBUG_TEMPROOT=<worktree>/.venv/tmp`、`PYTHONDONTWRITEBYTECODE=1`，`.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -rxXs` → `2722 passed in 64.49s`，exit 0，沒有 skipped／xfailed／xpassed 摘要；與 R2、Alternate 的觀測相同。既有測試全數通過不涵蓋 A 列的形狀。E-1 是否成立由 Reviewer 判定，本 ruling 不作判定。

## 3. 裁決

### 3.1 R1-18-01（殘餘）：不 dismiss、不 defer、現在不授權 rework；作為 design／requirement issue route 至 Design Authority

**不 dismiss。** Dismiss 需要推翻 finding 主張的證據。殘餘事實已由 R2、Alternate 與本 FA 獨立重現（第 2.3 節 A 列）。在 R2 的讀法下（FM-4 要求自由字串不含任何寫法的座標），這是 FM-4／CL-E1-5 的違反；在另一種讀法下（掃描是有界的形狀清單），現行實作可能已符合。哪一種是契約，屬 Design Authority（治理 §2.4），本 FA 沒有依據推翻 R2 的主張。

**不 defer。** 治理 §4.5 的四個條件須同時成立：

| # | 條件 | 本 finding |
| --- | --- | --- |
| 1 | 不主張違反 accepted contract 條款 | **不成立。** R1-18-01 主張違反 FM-4（含 CL-E1-5 的適用）與 E1-2 的 H-2 要求。主張契約違反的 finding 只能 dismiss、要求 rework，或作為 contract change 交 DA 與 acceptor |
| 2～4 | 殘餘風險在 operating scope 內；owner 與 tracked item；理由且不標 PASS | 條件 1 已不成立，未評估 |

另外，R1-18-01 屬 H-2；依治理 §4.5 與高風險 decision 第 5 節，deferral 須另有 Design Authority 確認，FA 不得單獨 defer。三份 record 都沒有主張真實私有資料已外洩，本 FA 也沒有發現這種跡象（全部反例是合成字串；受審 subject 沒有產生凍結清單的程式，真實凍結是 W-E1-FREEZE，BLOCKED），所以高風險 decision 第 5 節「已實際外洩」的處理不適用。

**現在不授權 rework。** 理由：
1. **沒有可定義的 closure 條件。** R2 的 required fix 是「包含沒有小數或度數符號的明示座標」，同時沿用 R1 的「不得把 FM-4 改成只禁止特定 regex 的較弱規則」。Alternate 第 2 節 (1)(2) 的證據（本 FA 第 2.3 節 B 列重現）顯示：以內容排除「一切整數寫法的座標」會與 CL-E1-5 不得誤拒的 `category_scheme` 衝突；以列舉樣式補上 R2 的三個例子，則還有其他寫法（Alternate 探測 C）通過，而 R1 已排除「以列舉樣式作為定義」。Executor 無論怎麼修，都要自己決定「座標」在自由字串中的定義或某些欄位的合法 grammar——這是契約語義，超出 Executor 的權限（治理 §2.4；CL-E1-5「不得由 Executor 自行放寬」與 R2「不由 Executor 或 Reviewer 自行變更契約」）。
2. **R1 與 R2 自己的 DA 分支已經被觸發。** 兩份 record 的 required fix 都寫明：需要改定合法 grammar 時 route DA。依上一點，不界定 grammar 或掃描的保證範圍就無法滿足 required fix，所以這個條件句的前件成立。本 ruling 因此不覆寫 R2：R2 對事實、severity、blocking 的結論照舊；route DA 是 R2 required fix 本身所指的路徑。Alternate 對 owner／remedy 的意見與此一致。
3. **先授權 rework 會浪費唯一可用的 rework cycle。** 若現在授權 cycle 2 而 DA 尚未界定語義，cycle 2 的 R2 很可能以同一 root cause 的另一種寫法再次 blocking；依治理 §4.5，屆時不得再以 rework 授權 cycle 3。先取得 DA 的 determination，才能讓 rework 有確定的終點。
4. **治理的明文路徑。** 治理 §4.3 末段：爭議實質涉及設計語義時，先交 Design Authority；§4.5：「真正 design／requirement issue MUST 隨時直接 route 至 Design Authority」；orch-default §5「Review dispute 實質為設計問題」列：派 DA，「再依結果回 FA 或 acceptance 路徑」。

**Severity。** R2 評 High／blocking；Alternate 不確認也不推翻。Blocking status 沒有被任何一方推翻，本 ruling 不裁決 severity，也不覆寫。

**本 ruling 的效果。** R1-18-01 仍是**未經合法處置的 blocking finding**，處置依第 3.3 節在 DA 的 decision record 存在後完成。在那之前，#18 的 orch-default §7 P4、P5、P6 都不成立，#18 不得結案。

### 3.2 交給 Design Authority 的問題

本 FA 只釐清 routing，不取得實質決定權（治理 §2.4），也不提出設計。

**Q-DA-18-1（＝Alternate 的 AQ-ALT-1，原文見 `issue-18-c1-alt.md` 第 4 節第 1～4 項）。** 要 DA 以 decision record 回答：

1. FM-4「凍結清單不含座標」適用於生產者自由填寫的字串（CL-E1-5）時，E1-2 的結構檢查必須保證到什麼程度：排除一份寫定的形狀清單（若是，清單為何）、以各欄位的合法 grammar 排除其餘內容（若是，`research_pace.category_scheme`、兩個 `ingest_version`、三個 `file`、`analysis_plans.e1.path`、`code.files` 的鍵各自的 grammar）、兩者並用，或把部分保證交給其他機制（例如 E1-3 生產者的取值來源，R-19-6）。
2. 上一項如何與已 accepted 的事實並存：`category_scheme` 的合法形狀是兩個整數（`curv-tercile-<int>-<int>`；經 `build_pace_table` 為 5 的倍數，`category_scheme()` 本身接受任何整數；這個值由資料算出，不能依 CL-E1-5 改名）；FM-4 末句（`research_pace` 的數值是設定值，不是位置資訊）；CL-E1-5「合法輸入不會被誤拒」；worklog C-18-4（含小數的版本字串會被拒）。
3. 同一問題對 FM-4 的其他禁止內容（`trip_id`、日期時間、私有路徑）是否採同一種保證方式。
4. SE1-AC6 在 SIA 中的證據標準，與第 1 項一致。
5. **明確寫出 #18 的實作是否需要修改**（需要時寫明要求，例如 R-18-x），使第 3.3 節的分支可以由紀錄機械判定。
6. 是否改變 accepted 語義、是否在 OC-1 boundary 內——DA 依治理 §1.2 自行確立；無法確立時，受影響路徑 fail-closed 至 acceptor。

**Q-DA-18-2（OBS-ALT-1 的語義部分，見第 3.6 節）。** CL-E1-4「不允許重複鍵、`NaN` 或無限大（E1-2 的嚴格 JSON）」所說的「無限大」，是只指 `Infinity`／`-Infinity` 字面，還是也包括解析後為非有限值的數字（例如溢位字面 `1e999` 解析成 `inf`）；適用於哪些由 E1-2 解析的內容（公開版衍生路段表、研究用配速表的表頭與類別、凍結清單檔）；以及 #18 的實作是否需要修改。已知事實見第 2.2 節末項、第 2.3 節 C 列；另 R-19-4 規定 E1-3 序列化不允許 `NaN`／無限大，正常產生的檔案不會出現這種字面。

**派工的事實提示（不是本 FA 的 escalation 決定）。** Q-DA-18-1 涉及的是 CL-E1-5 D-18-4 已處理過的主題（FM-4 對自由字串的值掃描）；R2 的讀法與 CL-E1-5「不會誤拒」欄的前提互相衝突，Alternate 指出該欄沒有處理整數座標。Profile §3.2 E-DA (D1)／(D2) 的提出者是 DA 自己；是否提出，由被派工的 DA 依 Bindings §3.2 判斷並記錄。

Tracking owner：Orchestrator。依 orch-default §7 P6，#18 結案前 Q-DA-18-1、Q-DA-18-2 都須有對應的 decision record。

### 3.3 DA 的 decision record 存在之後

Orchestrator 依該 record 的明文（Q-DA-18-1 第 5 項、Q-DA-18-2 的「#18 是否需要修改」）機械選擇下列一條，並記錄所用的分支：

| 分支 | DA record 的結論 | 之後的路徑 |
| --- | --- | --- |
| **(a)** | 對 Q-DA-18-1 或 Q-DA-18-2 任一項，要求 #18 的實作修改 | **Cycle 2**，依第 3.4 節（本 ruling 的授權）。R1-18-01 隨 cycle 2 進行，由 cycle 2 的 R1（完整 audit）依 DA 寫定的語義判定。若 DA record 本身也以「contract change 使受審 subject 失效」開始新 cycle（治理 §4.5 第二個起點），那與本授權是**同一個 cycle 2**，不是兩個 cycle；Orchestrator 記錄 cycle 起點時兩者並引 |
| **(b)** | 兩項都不要求 #18 修改（例如 DA 寫定的保證方式已由 `e120877` 滿足，或保證交給其他 Ticket） | **不開新 cycle**（受審 subject 不變，契約的 clarification 沒有使它失效；治理 §4.5「Subject 與契約皆未改變時，不得開新 cycle」）。R1-18-01 **回到 Final Adjudication**，由 FA 以 DA record 為證據作出處置（orch-default §5「再依結果回 FA」）。派 fresh `gov-final-adjudicator`（F-FA，有效 mapping；這仍是 cycle 1，E-FA (M2) 不成立）。本 ruling 不預先決定該次處置；可以預見的合法選項是 dismiss（DA record 推翻 finding 主張的前提），或——若 DA 把剩餘情形定為非契約違反的殘餘風險並確認 deferral（H-2）——依治理 §4.5 四條件逐條處置。第 3.7 節的陳述問題一併交該次 FA |
| **(c)** | DA 無法確立在 OC-1 boundary 內，或判定需要改變 accepted 語義 | 受影響路徑（#18 及依賴 E1-2 的 Tickets）fail-closed 至 acceptor（治理 §1.2、§1.5），Orchestrator 寫 stop report；其他路徑繼續 |

### 3.4 新 bounded cycle（cycle 2）的授權——只在第 3.3 節分支 (a) 成立時生效

**實質理由。** 已重現、契約依據明確的 H-2 殘餘；DA 的 record 補足了 rework 所缺的語義，使 closure 條件可以定義。Cycle 1 已用完 R1、R2 與唯一一次 Alternate Review（治理 §4.4），修正後的 subject 需要新的 bounded cycle 才能 closure。這個 root cause 尚未經過任何新 cycle，治理 §4.5 的進展限制還沒有觸及。

**相對 cycle 1 受審 subject（`e120877`；程式與測試 subject `626e0c0`）的實質改變：**
1. `src/moto_copilot/contracts/freeze_manifest.py`：FM-4 對自由字串的內容檢查改為符合 DA record 寫定的保證方式（Q-DA-18-1）；DA record 對 Q-DA-18-2 要求 #18 修改時，嚴格 JSON 對非有限數值的處置依該要求修改。
2. `tests/test_freeze_manifest.py`：下文 closure 證據第 1～3 項的合成回歸測試。
3. 陳述更正：模組說明與 worklog 中與實際檢查不符的陳述（第 3.7 節）。

只有 record-only 的 delta（`docs/governance/records/**`），或只有第 3 項而沒有第 1、2 項的程式與測試 delta 時，不構成實質改變，**不得**開始 cycle 2。

**要達成的結果（不是做法；做法由 Executor 在 DA record 的範圍內決定）：**
1. 每一個由 `_free_strings`（或取代它的機制）涵蓋的自由字串欄位，對 DA record 寫定為禁止的內容：`manifest_violations` 回報違反、`manifest_text` 與 `write_manifest_once` 拒絕且沒有建立檔案、`verify_freeze` 以 `invalid_manifest` 停止；訊息不重複值。
2. DA record 寫定為合法的形狀不被誤拒，至少包括 CL-E1-5 列出的真實值形狀、可由 `build_pace_table` 產生的整數對 `category_scheme`（例如 `curv-tercile-25-120`）、`ingest-b1-1`、`research-NN`、本 repo 的 FM-6 路徑與計畫路徑；DA record 另有調整時依該 record。
3. Q-DA-18-2 要求修改時，依 DA 寫定的範圍拒絕解析後為非有限值的數字，並經專用例外或違反清單回報（不以一般例外越過專用介面，R1-18-04 的修正保留）。
4. 不改變其他行為：R1-18-01～04 既有的修正與回歸測試保留並通過；`CONTRACT_VERSION`、`contracts/__init__.py`、`schemas.py`、`validate.py` 不改（Issue #18 的排除範圍）；不實作 E1-3 的取值來源（#19）。DA record 把部分保證分配給其他 Ticket 時，#18 不代做。

**可以修改的檔案（封閉清單）：** `src/moto_copilot/contracts/freeze_manifest.py`；`tests/test_freeze_manifest.py`；`docs/governance/records/worklog/issue-18.md`。DA record 明文要求 #18 修改其他檔案時，依該 record；否則需要改動其他檔案即停止，依治理 §2.4 route 至 DA，不自行擴大。不加入 xfail／skip；不發出網路請求；不讀 `data/`、不執行 `experiments/`（第 6.0 節禁令、RB-7）。

**Closure 證據（cycle 2 的 Reviewer 據此判定，本 ruling 不預判結果）：**
1. 對 DA record 寫定為禁止的每一類內容，至少一個合成案例在每個自由字串欄位證明結果 1（結構拒絕、序列化拒絕、寫入前停止、訊息不重複值）；R2 的三個字串（`lat=24,lon=121`、`24,121`、`24N 121E`）依 DA record 的分類，各以一個案例證明其結果（禁止者被拒；DA 寫定為不在 FM-4 範圍內者，worklog 寫明依據的 DA 條文）。
2. 結果 2 的合法形狀測試。
3. Q-DA-18-2 要求修改時：`1e999`（與 DA record 指定的其他寫法）在 DA 指定的每一種內容中被拒的測試，並證明之後沒有讀取後續檔案。
4. 突變：至少一個「恢復 cycle 1 的座標判定（只認小數或度數符號）」的突變被新測試抓到（DA record 使 cycle 1 的判定不足時）；原始碼的還原方式與 worklog 第 10.7 節相同。
5. E-1～E-7：E-1 在 cycle 2 的最終 subject 重跑，完整輸出記在 worklog；E-2 的對照表加入新測試並引用 DA record；E-3 合成資料的來源；E-4 沒有網路請求；E-5 修改既有測試時逐項列理由；E-6 依高風險 decision 第 5 節更新 H-2、H-3 的 self-verification；E-7 用語。
6. 陳述與證據相符（第 3.7 節）。
7. Commit：一個與 record commits 分開的 implementation commit，只含封閉清單中的程式與測試檔，message 註明 R1-18-01、本 ruling 與 DA record；worklog 另以 record-only commit。

**起點與流程。** Cycle 2 從 **R1** 開始，是完整的 independent audit（治理 §4.4：#18 的 accepted work scope——E1-2 的範圍 (a)～(e) 與 AC(1)～(9)、FM-1～FM-8、DD-E1-1、CL-E1-1、CL-E1-4、CL-E1-5、R-18-1～R-18-4、DA 對 Q-DA-18-1／18-2 的 record、E-1～E-7、H-2 與 H-3 的最低核對範圍——不限於本 ruling 的 finding），之後依 R2、exactly one Alternate、FA 的順序。`primary_reviewer` 依 Bindings O-6／§3.3 的當次可用性解析，fresh context。R1 的 bounded pack 加入本 ruling、DA record，以及 cycle 1 的 R1、R2、Alternate records 的路徑。Cycle 2 的 R1 不兼作 SPEC-E1 的 Spec Integration Audit（SPEC-E1 有七張 Ticket，Bindings §5 的單 Ticket fast path 不適用）。

**派工時點。** Executor 的 rework 在 DA record 存在、且本 ruling 由派工者採用並 commit 之後才派工；cycle 2 R1 在第 1、2 項的 delta 存在之後派工。Executor 是 #18 Executor（`gov-executor`，同一 worklog identity `docs/governance/records/worklog/issue-18.md`）；Bindings §3.2 宣告 E-EX 不適用（O-1），mapping 仍是 `claude-opus-5-5`／`high`（提醒，不是本 ruling 的決定）。

**進展限制（治理 §4.5）。** 本 ruling 為進展限制界定的 root cause 是：「E1-2 的 FM-4 內容檢查（CL-E1-5 D-18-4）對生產者自由填寫的字串，沒有排除契約（依 DA 對 Q-DA-18-1 寫定的語義）禁止的座標形狀，使含這些形狀的清單通過結構檢查、序列化與寫入前檢查」（cycle 1 已知的機制：`_COORDINATE_TOKENS` 只認小數與度數符號）。若這個 root cause 的 blocking finding 在 cycle 2 的 R2 之後仍未解，它不再視為 rework 可解的 implementation defect：之後的 FA 必須把它作為 design／requirement issue 交 DA，或在 disposition 邊界內處置，**不得**再以 rework 授權 cycle 3。因為它主張違反契約條款並屬 H-2，屆時 deferral 的條件 1 同樣不成立。同一 root cause 在新 cycle 再次進入 FA，構成 E-FA (M2)，由派工者機械套用（Bindings §3.2）。Cycle 2 的 findings 是否屬此 root cause，由 cycle 2 的 Reviewer 判斷；DA record 寫定為不在 FM-4 範圍內的形狀，不屬此 root cause 的違反。OBS-ALT-1 的機制（數值解析）不屬此 root cause。

### 3.5 R1-18-02、R1-18-03、R1-18-04

R2 記為 RESOLVED，Alternate 確認 RESOLVED。沒有爭議，本 FA 不作處置，不覆寫。分支 (a) 的 cycle 2 中，它們的回歸測試必須保留並通過（第 3.4 節結果 4）。

### 3.6 OBS-ALT-1：不是 finding；routing 釐清

- **地位。** OBS-ALT-1 不是 cycle 1 的 finding：R1、R2 沒有提出；Alternate 明確不列為 finding、不給 severity；它不是 `626e0c0` 的修正引入或暴露的（第 2.2 節末項），也不屬 R1-18-04 的主張（R1-18-04 是不合格值以一般例外越過專用介面，這裡是值被接受）。本 FA 不創造 finding、不評 severity，也不判定它是否違反 CL-E1-4。它不屬 R1-18-01 的 root cause，不計入第 3.4 節的進展限制。
- **語義部分 → Design Authority。** 「無限大」是否涵蓋溢位字面、涵蓋哪些內容，是 CL-E1-4 的語義（治理 §2.4）。本 ruling 把它列為 **Q-DA-18-2**，與 Q-DA-18-1 一起派給 DA：同一個 Ticket、同一個模組，在 rework 之前一次取得，避免 cycle 2 的 R1 再為它停下來 route。
- **是否違反 → Reviewer。** 分支 (a)：cycle 2 的 R1（完整 audit，CL-E1-4 的嚴格 JSON 屬 E1-2 的 accepted work scope）依 DA record 判定；pack 已含 Alternate record 與本 ruling。分支 (b)：DA record 寫定 #18 不需修改，即沒有需要 Reviewer 判定的偏差，P6 由該 record 滿足；DA record 若對 Q-DA-18-2 要求修改，依第 3.3 節屬分支 (a)。
- **不併入 rework，除非 DA 要求。** DA record 沒有對 Q-DA-18-2 要求 #18 修改時，cycle 2 的 rework 不處理它（治理 §4.4 targeted correction 不夾帶無關範圍）；之後由 cycle 2 的 R1 依其完整 audit 自行判斷。
- **備援。** 若因任何原因 #18 的 audit 沒有處理到它（例如 DA 沒有回答 Q-DA-18-2），Orchestrator 把它列入 SPEC-E1 Spec Integration Audit 的 pack（SE1-AC2 跨 Ticket 外形、SE1-AC6），不得遺漏。Tracking owner：Orchestrator。

### 3.7 Alternate 第 5 節：陳述超出證據

Worklog 第 10.3 節「掃描的樣式放寬到『形狀』而不是特定寫法」、第 10.7 節末「以形狀而不是特定寫法判定」，以及 `freeze_manifest.py:447`～`:449` 的 docstring「no … coordinate … in any free string」，比實作寬（座標只以小數與度數符號判定，第 2.2 節）。這屬 H-3 的陳述誠信（root `CLAUDE.md`「實驗與陳述的誠信」）。Alternate 未另立 finding，本 FA 也不另立。處置：分支 (a) 依第 3.4 節實質改變第 3 項與 closure 證據第 6 項更正；分支 (b) 交該次 FA 一併處置（worklog 是 record-only path，docstring 屬受審程式檔，改動須依 orch-default §7 P7 識別 delta 與相應 verification）。Owner：#18 Executor。

## 4. 每條未解 blocking finding 的處置

| Finding | 處置 | Owner | 依據 | 後續 authority |
| --- | --- | --- | --- | --- |
| R1-18-01（殘餘：沒有小數點或度數符號的座標寫法通過 FM-4 內容檢查；H-2） | **作為 design／requirement issue route 至 Design Authority（Q-DA-18-1）**；處置在 DA record 存在後依第 3.3 節完成：(a) 要求 #18 修改 → **授權 cycle 2（自 R1 起，第 3.4 節）**；(b) 不要求修改 → 回 FA 以 DA record 為證據處置；(c) 無法確立 boundary → fail-closed 至 acceptor。不 dismiss（無推翻主張的證據）；不 defer（條件 1 不成立；H-2 需 DA 確認）；現在不授權 rework（closure 條件須由 DA 寫定） | Design Authority（Q-DA-18-1）；Orchestrator（派工、分支判定與 tracking）；分支 (a) 的 rework：#18 Executor | 第 2 節證據；第 3.1～3.4 節 | DA；之後依分支：cycle 2 的 Primary Reviewer（R1 完整 audit）、FA（分支 b）或 acceptor（分支 c） |

不屬 blocking finding、但在本 ruling 中 route 的項目：

| 項目 | 去向 | Tracking owner |
| --- | --- | --- |
| Q-DA-18-2（OBS-ALT-1 的語義：CL-E1-4「無限大」與溢位字面） | Design Authority；是否違反由 cycle 2 R1 或（備援）SPEC-E1 SIA 的 Reviewer 判定（第 3.6 節） | Orchestrator |
| 陳述超出證據（Alternate 第 5 節） | 分支 (a)：cycle 2 的實質改變第 3 項；分支 (b)：該次 FA | Orchestrator；修正 owner #18 Executor |

## 5. 本 ruling 沒有做的事

- 沒有把任何 gate 標為 PASS；沒有判定 E-1～E-7、AC(1)～(9)、SE1-AC6 或 H-2／H-3 的核對結果。第 2.4 節的 pytest 只是重現的基準。
- 沒有修改或隱性放寬任何 requirement、AC、invariant 或 gate：沒有替 FM-4 選擇讀法，沒有改寫 CL-E1-4、CL-E1-5；第 3.4 節的結果與 closure 證據都以 DA 將寫定的語義與既有條款為準。
- 沒有覆寫任何 Reviewer 的結論：R2 對殘餘的事實、severity 與 blocking 照舊；route DA 是 R1、R2 required fix 本身的 DA 分支；Alternate 的分類與 AQ-ALT-1 照原文轉交；R1-18-02～04 的 RESOLVED 不動。
- 沒有裁決 Outcome Contract boundary，沒有取得 Design Authority 或 acceptor 保留的權限；沒有判斷 E-DA 是否成立（提出者是 DA）。
- 沒有指定修正的做法，也沒有重新設計；沒有修改受審物。

## 6. NOT VERIFIED

| # | 項目 | Required authority |
| --- | --- | --- |
| NV-1 | 真實研究用配速表、衍生路段表、`category_scheme` 與 `ingest_version` 的實際值，真實凍結清單（G-4、G-8～G-11）：**NOT VERIFIED／BLOCKED**。本 run 沒有 RB-7 的路徑授權，沒有嘗試取得；本 ruling 不需要 | acceptor（RB-7、OC-1 §4.2） |
| NV-2 | 本 FA 全部 assistant 訊息的實際 (model, effort) | 派工者（Bindings §3.6），記入 run record |
| NV-3 | Executor、Codex、Alternate 的 binding 證據（transcript、rollout）。本 FA 沒有獨立讀取，第 (b) 欄引用 run record 的核對紀錄 | — |
| NV-4 | Executor 的突變執行（44＋23 種）與「以 `ef73b0e` 重跑得 51 failures」：腳本與輸出不在受審 subject 內，本 FA 沒有重跑。本 ruling 不依賴它們 | Executor 的 self-verification 紀錄 |
| NV-5 | 只在 Python 3.11.2 執行；`json` 把 `1e999` 解析成 `inf` 的行為在其他版本沒有實測 | — |

本 ruling 不依賴任何私有資料；沒有證據顯示真實資料已被開啟或外洩。

## 7. 下一步

1. **Orchestrator**：核對本 FA 的 binding（Bindings §3.6），記入 run record §6，並原樣 commit 本 ruling。
2. **Orchestrator → Design Authority**：派 Q-DA-18-1 與 Q-DA-18-2（第 3.2 節）。Pack：本 ruling、`issue-18-c1-r1.md`、`issue-18-c1-r2.md`、`issue-18-c1-alt.md`、`decision-20261118-issue18-c181.md`、`derivation-spec-e1.md`、受審 subject `e120877`。DA 依 Bindings §3.2 自行決定是否提出 E-DA (D1)／(D2)。
3. **Orchestrator**：DA record 存在後，依第 3.3 節的表機械選擇分支並記錄：
   - (a) → 派 #18 Executor 作第 3.4 節的 rework（同一 worklog identity，派工內容引用本 ruling 與 DA record）→ delta 存在後派 cycle 2 R1（fresh，完整 audit）。
   - (b) → 派 fresh `gov-final-adjudicator` 處置 R1-18-01（與第 3.7 節），pack 引用本 ruling 與 DA record。
   - (c) → 為受影響路徑寫 stop report，route 至 acceptor。
4. #18 結案仍依 orch-default §7（P3：失敗的 gate 不因本 ruling 而視為滿足；P4、P5：R1-18-01 須有合法處置或 cycle 2 的 closure；P6：Q-DA-18-1、Q-DA-18-2 須有 decision record）。#19、#22、#23 依賴 E1-2 的程度由 Orchestrator 依 SPEC-E1 的依賴表處理；本 ruling 不改變依賴。

## 8. 執行紀錄

| 指令／動作 | 結果 |
| --- | --- |
| `sha256sum` Issue #18 原文（scratchpad） | `b018ec52…d52ae5a`，與派工、run record 第 4 節相同 |
| 主 checkout：`git rev-parse HEAD e120877 292150c ef73b0e 626e0c0`；`git log --oneline 292150c..HEAD`；`git diff --name-only e120877 HEAD`；`git diff --stat 292150c e120877 -- src tests experiments app pyproject.toml DESIGN.md README.md`；`git status --short` | 如檔首；`e120877..HEAD` 只有三個 record 檔；status 空 |
| `sha256sum` R1、R2、Alternate records 與 `decision-20261118-issue18-c181.md` | 與 run record 事件 11、13、14、10 相同 |
| `git show e120877:src/moto_copilot/contracts/freeze_manifest.py`（第 1～130、400～480、518～535、595～615 行與 `grep -n` 定位）；`git show ef73b0e:…freeze_manifest.py \| grep -n "parse_constant\|_strict_json\|isfinite"`；`git show e120877:src/moto_copilot/pace/table.py`（第 105～125、195～220 行）；worktree 內 `freeze_manifest.py` 第 535～750 行、`tests/test_freeze_manifest.py` 第 40～175 行（合成資料的建法） | 第 2.2 節 |
| Worktree `cx18r2`：`git rev-parse HEAD`、`git status --short`（前後） | `e120877…`；前後都只有 `?? docs/governance/records/audit/issue-18-c1-r2.md` |
| Worktree：兩次 `.venv/Scripts/python.exe -B -X utf8 -`（stdin，`PYTHONDONTWRITEBYTECODE=1`，網路封鎖，`unittest.mock.patch`） | 第 2.3 節；第一次在 C 段因探測腳本的屬性名錯誤中止（第 2.3 節末段），第二次 C 段 exit 0 |
| Worktree：`PYTEST_DEBUG_TEMPROOT=<worktree>/.venv/tmp PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -rxXs` | `2722 passed in 64.49s`，exit 0 |
| 閱讀 | 本 definition；Bindings m3（全文）；治理本文 §1.2、§2.4、§2.5、§4.3～§4.6；orch-default v2.2 §5～§7；Profile default v2.5 §3.1 末段與 §3.2 的 E-DA、E-FA 列；`derivation-spec-e1.md` 第 1～2、4.3、4.4、5、6.0～6.3、7～13 節；`decision-20261118-issue18-c181.md` 全文；`decision-20261117-high-risk-categories.md` 全文；`decision-20261118-issue14-qalt1.md` 檔首；R1、R2、Alternate records 全文；worklog 第 1～4、7～10 節；run record 第 5 節、第 6 節事件 1～14；前例 rulings 全文；`DESIGN.md` 第 193 行 |

沒有讀取、列出或搜尋 `data/`；沒有讀 `.env`；沒有執行 `experiments/` 下的任何腳本；沒有使用 `git status --ignored`；沒有網路請求；沒有修改受審檔案、契約或其他紀錄；沒有派工任何 subagent；沒有 stage 或 commit。

Ruling: R1-18-01（殘餘）— 不 dismiss、不 defer、現在不授權 rework；作為 design／requirement issue route 至 Design Authority（Q-DA-18-1＝AQ-ALT-1）。DA record 要求 #18 修改時授權 cycle 2（自 R1 起，第 3.4 節）；不要求時回 FA 處置；無法確立 boundary 時 fail-closed 至 acceptor。OBS-ALT-1 不是 finding，語義部分 route 至 DA（Q-DA-18-2），是否違反由 cycle 2 R1 或 SPEC-E1 SIA 的 Reviewer 判定。R1-18-02～04 已解決，不處置。
