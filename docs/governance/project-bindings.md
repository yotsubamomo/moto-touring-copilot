# Project Bindings — moto-touring-copilot

本檔是本 repo 依 Minimal Operational Governance v2.2 §5.1 宣告的 Project Bindings：治理的適用範圍，以及權限來源、角色與模型、lane、assurance、工具與紀錄位置。

- **Bindings 版本**：**m9（acceptor 2026-11-27 針對 commit `2a66139` 接受，立即生效）**。m9 相對 m8 的變更有兩項，都依 acceptor 2026-11-27 的決定（`records/decisions/decision-20261127-acceptor-authorizations.md`）：第一，第 2.6 節 RB-4 列記錄新的支出授權（整體 US$30；程式上限為各 work item 子額度的 80%，跨次累計記於 run record）；第二，第 6 節的並行度由 1 改為 2。其他規則不變。以下保留 m8 的版本說明：**m8（acceptor 2026-11-27 針對 commit `aba12f7` 接受，立即生效）**。m8 相對 m7 的變更只有一項：acceptor 2026-11-27 指示（原文）「繼續，然後我們提早把codex 轉換成agy」，把 `primary_reviewer` 由 Codex 改為 agy 的時點由 2026-12-01 提前到 m8 生效時——O-6（Codex）於 m8 生效時刪除，自此 agy（O-7）是 preferred，不可用時進入 Claude path。其他規則不變。以下保留 m7 的版本說明：**m7（acceptor 2026-11-26 針對 commit `a008311` 接受，立即生效）**。m7 相對 m6 的變更有兩項。第一，第 3.3 節的長 pack 改以 **stdin 純文字**交付：`--input-format text < <pack 檔>`，不加 `--print`，取代原先的 `--input-format stream-json`。第二，記錄 agy 已更新為 1.5.17，並以 `binding-verification.md` 第 21–22 列重新取得 qualification。以下保留 m6 的版本說明：**m6（acceptor 2026-11-26 針對 commit `7abe848` 接受，立即生效）**。m6 相對 m5 的變更：agy（O-7）的 binding 證據改為 **session 層級**——stream-json 的 `init` 事件與 `--log-file` 的 model 紀錄；harness 的 LLM Monitor 輔助呼叫列為已知例外；固定第 3.3 節的呼叫形式；第 8.2 節 #8 的 (d) 列為已知限制。依據：`binding-verification.md` 第 19–20 列的 probe，以及 acceptor 2026-11-26 的決定（原文）「接受 session 層級證據」。以下保留 m5 的版本說明：**m5（acceptor 2026-11-26 針對 commit `f1bdb98` 接受，立即生效）**。m5 相對 m4（acceptor 2026-11-25 針對 `e3ef178` 接受，原定 2026-12-01 生效）的變更：O-7（agy）改為**接受 m5 時立即生效**，並把 `primary_reviewer` 的順序定為：**2026-11-30 前**（O-6 仍有效）Codex → agy → Claude path；**2026-12-01 起**（O-6 刪除）agy → Claude path。agy 在第 8.2 節 #8 的 qualification 通過前不在此順序中。依據：acceptor 2026-11-26 指示（原文）「codex 不可用 > agy  > claude」。以下保留 m4 的版本說明：**m4（acceptor 2026-11-25 針對 commit `e3ef178` 接受；自 2026-12-01 起生效）**。在那之前（含 2026-11-30）**m3 仍是有效版本**（2026-11-17，acceptor 針對 commit `368c858` 接受），m3 的內容見本檔在 commit `7bc8a5a` 的版本。m4 相對 m3 的變更：新增 **O-7**（agy 擔任 `primary_reviewer`，`gemini-4-neon-medium`，qualification-gated，第 3.3 節），刪除 **O-6**（Codex）；同步修改第 1、3.1、3.6、3.7、5 節與 `AGENTS.md` 的對應文字，第 8.2 節新增 #8（agy qualification probe）。依據：`records/decisions/decision-20261125-primary-reviewer-agy.md`。m3 相對 m2（`2d4c270`）新增 O-5（Primary Reviewer 的 Claude path 改為 `high`；Alternate Reviewer 改為 Fable 5.2／`high`，不採用 E-AR）與 O-6（授權 Codex 擔任 `primary_reviewer`，m4 刪除）。m1 於 2026-11-17 針對 `39e77ec` 接受。agy 在第 8.2 節 #8 的 qualification 通過前不是有效的 Primary。第 8.2 節的狀態欄是紀錄轉錄，不是規則變更。
- **來源**：由 `aiot-classwork` 的 Project Bindings b5（2026-10-14）移植。第 3 節（角色與模型）照原樣沿用；第 0、2、4、5、7、8 節依本專案改寫。兩個 repo 的 Bindings 各自獨立，之後的變更不互相連動。
- **生效條件**：acceptor 明確接受本版，方式是下列之一：(a) 把引入本版的 PR 合併進 `main`；(b) 在對話中針對含本版的 commit SHA 明確表示接受，原文與日期記入第 9 節。生效前本檔只是提案，不構成任何授權（含第 2.5 節的 standing authorization）。**m1、m2、m3 都已依 (b) 生效**，接受紀錄在第 9 節。m4 依 (b) 接受時，接受的效力自 2026-12-01 起算。
- **優先順序**（治理 §5.3；orch-default §1）：治理本文 ＞ 本檔 ＞ Accepted Work Contract ＞ Implementation Profile ＞ Orchestrator Contract ＞ Runtime 工具。Root `CLAUDE.md` 的其他規則視為本檔的一部分；與治理 MUST 衝突時以治理為準。
- **整體取向：Lightweight 優先。** 本專案是一人進行的課程期末專題。在治理允許的範圍內一律選最輕的做法：預設 Lightweight lane（第 4 節）、Lightweight 預設不做 independent audit（第 5 節）、bounded assignments 只採用 `investigator` 與 `bounded_worker` 兩種（第 3.4 節）、不宣告額外的 escalation trigger 或 diversity 要求。治理的 MUST 不因此放寬。

下文的 `PKG/` 指 [`Minimal_Governance_Reusable_Package_v2.2_2026-10-12b/Minimal_Governance_Reusable_Package_v2.2/`](Minimal_Governance_Reusable_Package_v2.2_2026-10-12b/Minimal_Governance_Reusable_Package_v2.2/)。

## 0. 適用範圍

**整個 repo 都適用治理，沒有 governance flag。** `aiot-classwork` 以 flag 區分作業（on）與課堂實作（off）；本專案不作這個區分。

- 本 repo 內的每個 work item 都適用治理本文全部的 MUST／SHOULD／MAY 與本檔，不論它動到的是程式、測試、文件、實驗腳本、原型或設定檔。
- 沒有「部分關閉」的狀態。工作的輕重由 lane（Lightweight／Formal）決定，依治理 §3.3、§3.6 與第 4 節判定。
- 與 acceptor 對話、Grill、查詢、說明、狀態回報不是 work item，由無角色 session 進行（第 3.5 節）；它不取得任何 authority。
- 縮小適用範圍是 Bindings 變更：只在 work item 之間進行，並在第 9 節留下版本、依據與授權（治理 §5.3）。

## 1. Governance adoption

採用 **Minimal Governance — Reusable Package v2.2**（package 說明見 [`PKG/README.md`](Minimal_Governance_Reusable_Package_v2.2_2026-10-12b/Minimal_Governance_Reusable_Package_v2.2/README.md)）：

| Artifact | 採用版本 | Overrides | 生效檔案 |
| --- | --- | --- | --- |
| Minimal Operational Governance（normative authority） | v2.2（Adopted／Frozen 2026-10-12） | — | [`PKG/Minimal_Operational_Governance_v2.2_Candidate.md`](Minimal_Governance_Reusable_Package_v2.2_2026-10-12b/Minimal_Governance_Reusable_Package_v2.2/Minimal_Operational_Governance_v2.2_Candidate.md)（檔名沿用 Candidate 字樣，狀態以 header 為準） |
| Reference Model Profile | `default` `v2.5`（Adopted／Frozen 2026-10-11），連同其以引用方式沿用的 `default` `v2.4` 章節 | 見第 3 節（O-1～O-5、O-7；O-6 已於 m4 刪除） | [`PKG/references/model-profiles/default-v2.5.md`](Minimal_Governance_Reusable_Package_v2.2_2026-10-12b/Minimal_Governance_Reusable_Package_v2.2/references/model-profiles/default-v2.5.md)、[`default-v2.4.md`](Minimal_Governance_Reusable_Package_v2.2_2026-10-12b/Minimal_Governance_Reusable_Package_v2.2/references/model-profiles/default-v2.4.md) |
| Implementation Profile | `impl-default` `v2`（Adopted／Frozen 2026-09-22） | none | [`PKG/references/implementation-profiles/default-v2.md`](Minimal_Governance_Reusable_Package_v2.2_2026-10-12b/Minimal_Governance_Reusable_Package_v2.2/references/implementation-profiles/default-v2.md) |
| Reference Orchestrator Contract | `orch-default` `v2.2`（Adopted／Frozen 2026-10-12） | none | [`PKG/references/orchestrator-contracts/default-v2.2.md`](Minimal_Governance_Reusable_Package_v2.2_2026-10-12b/Minimal_Governance_Reusable_Package_v2.2/references/orchestrator-contracts/default-v2.2.md) |

- **權威位置**：package 的權威來源是 package 作者工作區的 `master_governance/`（見 `PKG/README.md`），不在本 repo。`PKG/` 是位元複本，2026-11-17 自 `aiot-classwork` 的 `docs/governance/` 複製（只取該 repo 追蹤中的檔案），以 `PKG/MD5SUMS`、`PKG/SHA256SUMS` 核對全部 OK。上一層的 `.gitattributes`（`* -text`）一併複製，避免 checkout 時換行被轉換而使 hash 失效。發現與權威來源不一致時，以權威來源為準，重新放入複本並核對 hash。`PKG/` 內的檔案不在本 repo 修改。
- **只有上表的檔案是本專案生效的規範。** `PKG/` 中其他檔案——Minimal v2.1 與 orch-default v2.1 等 frozen baselines、visualization HTML、`records/` 內的採用與 review 紀錄——只供參考與追溯，不構成本專案的規則或 fallback authority。
- **版本化陳述**：impl-default v2 的 header 標 Minimal v2.0、§11 引用 Profile `default` v2；orch-default v2.2 §2 引用 Profile `default` v2.3；`default` v2.5 的 header 標 Minimal v2.1。這些是凍結當時的陳述（`PKG/README.md`「已知未處理」），本專案的實際 mapping 以第 3 節為準。
- **變更 authority**：acceptor（第 2.1 節）。Governance、本檔、profiles 與 definitions 的任何變更都依治理 §5.3 留下版本、依據與授權，記在第 9 節。

## 2. Authority sources

### 2.1 Acceptor

本 repo 擁有者（GitHub `yotsubamomo`）是唯一的人類 acceptor，沒有指定其他人類代理。Outcome Contract 的接受與授權、boundary re-authorization、第 2.6 節的 reserved boundaries，都只能由 acceptor 在對話中明確指示或在紀錄上簽署。Agent 代寫的接受紀錄不等於取得授權（治理 §5.3）。

### 2.2 上位契約

[`docs/requirement/`](../requirement/) 內老師提供的期末專題規範與講義是本專案的上位契約，對所有 Agent 唯讀：

| 檔案 | 內容 |
| --- | --- |
| `requirements_proposal.txt` | 期末專題提案作業規範：Domain AI Agent 的基本要求、①–⑧ 架構、三種技術表示（System Architecture、Flowchart、行號 Pseudocode）、AI 使用規範、Final Handover Package |
| `Part_3._課程專題說明.pdf` | 課程專題說明：工作流程、六項能力、Level 1–3 |
| `L4-1_期末計劃Proposal_寫作方法_.pdf` | Proposal 寫作方法 |
| `期未計劃-架構圖建議.png` | 老師建議的架構圖 |

Outcome Contract 不得超出上位契約。

**版控**（acceptor 2026-11-17 決定）：只有 `requirements_proposal.txt` 進版控。兩份講義 PDF 與架構圖是老師的教材，本 repo 是公開的，所以只留在本機並列入 `.gitignore`；本機的 Agents 仍可讀取。在沒有這三份檔案的環境（另一台電腦、雲端 session）工作時，需要引用它們的判斷記為未驗證，不以記憶或轉述代替。

**最終判準**（acceptor 2026-11-16 的指示，原文）：「這次 Project Review 的最終判準請收斂為老師在 requirements_proposal.txt 定義的 ①～⑧ Domain AI Agent 架構，以及課程的基本要求。」

**原始 Proposal 不是上位契約。** [`docs/proposal/`](../proposal/) 的 Proposal 是本專案在 Proposal 階段交出的文件。相對於它的 Scope Reduction 是 acceptor 已接受的決定（2026-11-16 原文）：「原始 Proposal 中的多 Agent、LightGBM、P90、Google Maps、279 趟資料與部分實驗，因期末時間限制進行 Scope Reduction，這是已知且接受的決策，不需要重新恢復。」審查與稽核不得把已接受的 Scope Reduction 記為不符合上位契約；它只是紀錄（`DESIGN.md` §13、`docs/cr/CR-01-proposal-alignment.md`）。

### 2.3 Outcome Contract

- **Lightweight**：acceptor 在對話中的直接指示就是 Outcome Contract（治理 §1.2、§3.5），條件是它不需要對 intent、scope、acceptance、authority 作任何假設（治理 §3.3）。Executor 在 worklog 的 Contract reference 原文引用該指示與日期。
- **Formal**，或直接指示不足以確定上述四項時：開始實作前先有一份 `docs/governance/records/outcome-contract.md`（多份時加後綴），內容滿足治理 §3.1 七項 properties，檔尾附**接受紀錄**：acceptor 的原始指示（引用原文）、日期、所接受的檔案 commit SHA。沒有接受紀錄的 Outcome Contract 不得啟動 Formal run，也不得開始實作。
- Agents 不自行發起 Outcome Contract（治理 §1.2）。起草只在 acceptor 指示下進行，草稿在 acceptor 接受前不是契約。

### 2.4 範圍與契約邊界

- **Must 範圍以 `DESIGN.md` §9.1 為準**（已接受的 Outcome Contract 另有界定時，以 Outcome Contract 為準）。新增 Must 項目、恢復已接受的 Scope Reduction、或加入老師沒有提出的要求，都超出 Outcome Contract scope，依治理 §1.2 由 acceptor 重新授權。
- acceptor 明確授權的 Should／Optional 範圍可以超出老師的要求，但必須維持明確標示，且不得取代、弱化或被呈現為老師要求的行為。
- 老師的要求有多種解讀、且選擇會改變交付內容或評分對象時，屬於 scope 問題：在 Outcome Contract 接受前與 acceptor 確認，寫進 Outcome Contract。執行中才發現的，先 route 至 Design Authority 作 boundary determination；DA 無法確立在 boundary 內時 fail-closed 至 acceptor（治理 §1.2、§1.5）。
- 已接受範圍內、只影響實作的語義問題，由 Design Authority 以 decision record 裁決（治理 §3.6-A），不回問 acceptor。
- Repository 裡找不到的課程資訊（例如期末繳交期限、評分比重、是否必須包含 IoT 感測器）視為未知，由 acceptor 向老師確認；Agents 不自行補出。

### 2.5 Standing authorizations

以下由 acceptor 宣告，隨本檔生效；撤銷方式是修改本節並記入第 9 節。只在有已接受的 Outcome Contract 時適用。

| ID | 涵蓋 | 排除 |
| --- | --- | --- |
| SA-1 | 依 `docs/conventions/git-commit-rules.md` 建立 topic branch，並在 topic branch 上作本機 commit。 | 在 `main` 上 commit；push 任何分支（RB-1）；force push；刪除或改寫既有歷史（RB-6）。 |

`aiot-classwork` 的 SA-1（含 push）、SA-2（開 PR）與 SA-3（自主合併）**沒有移植**：本 repo 是公開的，而本專案到目前為止的指示是 push、PR 與合併都逐次由 acceptor 授權。要開放其中任何一項，在本表加一列並記入第 9 節。

### 2.6 Reserved boundaries

治理 §5.2 採 opt-in；本專案保留下列決定與動作給 acceptor，Agent 遇到時只停止受影響路徑並依治理 §1.5 寫 stop report：

| ID | 保留的決定／動作 |
| --- | --- |
| RB-1 | Push 任何分支到 `origin`、開 Pull Request、合併任何分支進 `main`。本 repo 是公開的，push 即公開。 |
| RB-2 | 繳交期末專題或任何對外提交與發布（課程平台、YouTube、簡報上傳等）。 |
| RB-3 | 申請、輪替或填寫憑證（Anthropic API key、中央氣象署授權碼等）；第三方帳號操作。金鑰只能放在未追蹤的本機 `.env`，只由 acceptor 親自填入；Agents 不得讀出、印出、複製或匯出其值。金鑰任何時候都不得進 git、log、文件、evidence 或送往外部服務的內容。 |
| RB-4 | 任何需要付費的動作。呼叫 Anthropic API 會計費：只能在 acceptor 明確授權的額度內執行。已授權兩項：C3 的真實 API smoke test，上限 US$3（已用畢）；以及 **m9 起，開發、Demo 與 E2 的整體額度 US$30**（`records/decisions/decision-20261127-acceptor-authorizations.md` D-1、D-2）：每一個會花錢的 work item 由 DA 在 derivation 中分配子額度；一份 `SpendAuthorization` 的程式上限設為該子額度的 80%；授權涵蓋多次執行，跨次的總支出由執行的 session 記在 run record，累計達到子額度或整體 US$30 時停止。 |
| RB-5 | 修改下列檔案：`docs/requirement/` 的上位契約；治理檔案（`docs/governance/` 的 `PKG/`、本檔、`binding-verification.md`，`.claude/agents/gov-*.md`，root `CLAUDE.md` 與 `AGENTS.md`）；已凍結的基線（G1 的裁決紀錄、G3 Frozen Baseline `prototype/index.html` 與 `docs/ui/` 內標示 G3 Frozen 的文件）。`docs/governance/records/` 是工作紀錄，不在此列。 |
| RB-6 | 破壞性或不可逆的 git 操作：force push、改寫歷史、刪除非本次 run 建立的分支。 |
| RB-7 | 私有騎乘資料。(1) 讀取、列出或搜尋 `data/`（含 `data/private/`），或執行會讀取私有資料的 `experiments/` 腳本，只限 acceptor 針對該 work item 以明確路徑授權的檔案；不以泛用搜尋掃描，不從 repo root 搜尋。(2) 保留行程（holdout，4 趟）在分析方法與模型設定凍結前不得讀取；解封由 acceptor 決定。(3) 私有資料及由它導出的位置資訊不得進 git、log、文件、evidence，也不得放進送往外部 API 的內容，除非 acceptor 明確授權其範圍。 |

**不保留**（依治理 §5.2 預設，由 Outcome Contract 的授權涵蓋）：Spec review、獨立的 implementation authorization。要改成保留，在本表加一列並記入第 9 節。

## 3. Agent definitions 與 Model Mapping Profile

### 3.1 有效 mapping

採用 `default` `v2.5`，overrides 為 O-1、O-2、O-3（O-3 見第 3.4 節）、O-4（m2，見本節「Fable alias」）、O-5（m3，見本節「O-5」）、O-7（m4，agy，見第 3.3 節）。O-6（m3，Codex）於 m4 刪除。六個治理角色與 `executor` fallback 的 definition 放在 `.claude/agents/`：

| Identifier | Definition | Model | Effort | 依據 |
| --- | --- | --- | --- | --- |
| `design_authority` | [`gov-design-authority`](../../.claude/agents/gov-design-authority.md) | `claude-opus-5-5` | `high` | Profile 預設 |
| `executor` | [`gov-executor`](../../.claude/agents/gov-executor.md) | `claude-opus-5-5` | `high` | **O-1** |
| `executor`（fallback） | [`gov-executor-fallback`](../../.claude/agents/gov-executor-fallback.md) | `claude-opus-4-8` | `high` | O-1 的 fallback（＝Profile F-EX\* 列） |
| `primary_reviewer` | agy（O-7，第 3.3 節；qualification 通過後為有效 Primary）；Claude path：[`gov-primary-reviewer`](../../.claude/agents/gov-primary-reviewer.md) | agy：`gemini-4-neon-medium`；Claude path：`claude-opus-5-5` | agy：Medium（由 model id 指定；agy 沒有逐呼叫的 effort 紀錄，m6）；Claude path：`high` | **O-7**（m5 起立即生效）：**m8 生效起** agy 是 preferred，不可用時為 Claude path（m8 生效前：Codex（O-6，m3 第 3.3 節）是 preferred，Codex 當次不可用時依序為 agy → Claude path）。Profile v2.4 §6 條件 1–4 照用（把 Codex 讀作當時的 preferred）。agy qualification 通過前 agy 不在順序中（條件 3，resolution，不記 substitution）。Claude path 的 effort 依 **O-5** |
| `alternate_reviewer` | [`gov-alternate-reviewer`](../../.claude/agents/gov-alternate-reviewer.md) | `claude-fable-5-2` | `high` | **O-5** |
| `final_adjudicator` | [`gov-final-adjudicator`](../../.claude/agents/gov-final-adjudicator.md) | `claude-opus-5-5` | `xhigh` | Profile 預設 |
| `orchestrator` | [`gov-orchestrator`](../../.claude/agents/gov-orchestrator.md)（root role session，不以 subagent 派工） | `claude-opus-5-5` | `medium` | Profile 預設 |

**O-1 `executor` mapping override**：Profile 預設 Sonnet 5.5／`medium` 改為 `claude-opus-5-5`／`high`。依據：沿用 `aiot-classwork` Bindings 的 O-1（acceptor 2026-09-24 決定：Executor 用 Opus 5.5／`high`、fallback Opus 4.8／`high`），並使主 session 以 Opus 5.5／`high` 執行時能直接擔任 Lightweight Executor（第 3.5 節），不必另派 subagent。Fallback 只有 `claude-opus-4-8`／`high`（`gov-executor-fallback`）；Profile 不允許 Executor 用 Fable，列耗盡即依治理 §1.5 recovery。Profile 的 E-EX 不適用：其 escalated mapping 等於 O-1。要改回 Profile 預設，刪除 O-1 並記入第 9 節。

**O-2 fallback 列的 runtime override**（Profile §4.2 末句：runtime 無法派工某 model 時由 Bindings override）：Agent tool 只能以 definition frontmatter 或 `model` alias（`opus`、`sonnet`、`haiku`、`fable`）指定 model，沒有對應 Opus 4.8 的 alias。因此被派工角色的 fallback 列略過 Opus 4.8（`executor` 除外，它有 `gov-executor-fallback`）。有效 fallback 列：

| Policy | 有效 mapping | Fallback（依序） | 派工方式 |
| --- | --- | --- | --- |
| F-DA | Opus 5.5／`high` | Fable 5.2／`high` | `gov-design-authority`＋`model: fable`、`effort: high` |
| F-DA\* | Fable 5.2／`xhigh`（E-DA） | Opus 5.5／`xhigh` | `gov-design-authority`＋`effort: xhigh` |
| F-EX\*（O-1） | Opus 5.5／`high` | Opus 4.8／`high` | `gov-executor-fallback` |
| R-PR | m8 生效起：agy（O-7）（m8 生效前：Codex（O-6））。都須 qualification 通過 | m8 生效起：Opus 5.5／`high` → Fable 5.2／`high`（m8 生效前：agy（O-7，qualification 通過後）→ Opus 5.5／`high` → Fable 5.2／`high`）。Opus 5.5 為有效 Primary 時自 Fable 5.2 起。**m5 起 agy 在 2026-11-30 前位於 Codex 之後、Claude path 之前**（Profile R-PR 列不含 Codex 以外的外部 model；此為本專案的 override，O-7） | `gov-primary-reviewer`；`gov-primary-reviewer`＋`model: fable` |
| F-AR | Fable 5.2／`high`（O-5） | Opus 5.5／`high` | `gov-alternate-reviewer`＋`model: opus` |
| F-FA | Opus 5.5／`xhigh` | Fable 5.2／`xhigh` | `gov-final-adjudicator`＋`model: fable` |
| F-FA\* | Fable 5.2／`xhigh`（E-FA） | Opus 5.5／`xhigh` | `gov-final-adjudicator`（frontmatter 即此 mapping） |
| F-OR／F-OR\* | Opus 5.5／`medium`（`high`） | 依 Profile 列：Opus 4.8 → Sonnet 5.5／`high` | Root session 以完整 model id 啟動（`claude --model claude-opus-4-8 --effort <effort>` 或 `/model`、`/effort`），不受 alias 限制 |
| F-BW（`standard`，O-3） | Sonnet 5.5／`high` | Opus 5.5／`high` | `gov-bounded-worker`＋`model: opus` |
| F-BW（`mechanical`，O-3） | Haiku 5.5／`high`（qualification 通過後；之前依 `standard` 派工） | Sonnet 5.5／`high` → Opus 5.5／`high` | `gov-bounded-worker`（Sonnet）；`gov-bounded-worker`＋`model: opus` |
| F-IN（O-3） | Sonnet 5.5／`high` | Opus 5.5／`high` | `gov-investigator`＋`model: opus`、`effort: high` |
| F-IN\* | Opus 5.5／`high`（E-IN，O-3） | Sonnet 5.5／`high` | `gov-investigator`（frontmatter 即此 mapping） |

替代規則見 Profile §4.1（＝v2.4 §3 共同規則 1–5 加規則 6–7）：只能依當次錯誤或當下可用性證據替代，不得憑記憶或前次 session 跳過；每次替代記錄原 mapping、替代 mapping、證據引用（Profile §8）。Overload／rate-limit 不另宣告 bounded retry：harness 自身重試後仍回傳的 429／529 即構成當次可用性證據。Mapping 變更 authority 為 acceptor。

**Fable alias 與 O-4 Fable mapping override**（m2）：Profile 所列的 Fable 5.1，在本專案一律改為 Fable 5.2（`claude-fable-5-2`），effort 不變；上表與第 3.2 節已改寫。涵蓋 E-DA、E-AR、E-FA，以及 F-DA、R-PR、F-FA 的 fallback。
- 依據：第 8.2 節的 dry-run（2026-11-17，[`binding-verification.md`](binding-verification.md) 第 10 列）觀測到 `model: fable` 解析為 `claude-fable-5-2`，不是 Profile 所列的 `claude-fable-5-1`；Agent tool 沒有能指定 Fable 5.1 的 alias（同 O-2 的理由）。
- 授權：acceptor 2026-11-17 決定（原文）：「gov-alternate-reviewer＋model: fable ，改為Fable 5.2」。
- 派工方式不變，仍以 `model: fable` 派工，每次都以 transcript 核對實際 model 是 `claude-fable-5-2`（第 3.6 節）。alias 之後解析到其他 model 時，該次派工不是合格產出，依本節的替代規則處理，並在下一次使用 Fable 路徑前由 acceptor 決定是否修改 O-4。
- 要改回 Profile 的 Fable 5.1，刪除 O-4 並記入第 9 節。
- m3 起，E-AR 不採用（O-5）；O-4 對 Alternate Reviewer 的作用改為其有效 mapping 本身（Fable 5.2／`high`）。

**O-5 reviewer mapping override**（m3）：
- `primary_reviewer` 的 Claude path 由 Opus 5.5／`xhigh` → Fable 5.2／`xhigh` 改為 Opus 5.5／`high` → Fable 5.2／`high`。`gov-primary-reviewer` 的 frontmatter 改為 `effort: high`。
- `alternate_reviewer` 的有效 mapping 由 Opus 5.5／`xhigh` 改為 Fable 5.2（`claude-fable-5-2`）／`high`；fallback 為 Opus 5.5／`high`（`gov-alternate-reviewer`＋`model: opus`）。`gov-alternate-reviewer` 的 frontmatter 改為 `model: claude-fable-5-2`、`effort: high`。E-AR（Fable 5.2／`xhigh`）不採用，第 3.2 節同步刪除。
- 其他角色（`design_authority`、`final_adjudicator`、E-DA、E-FA 與其 fallback）不變。
- 依據：成本。acceptor 2026-11-17 指示（原文）：「在那之前調整一下 gov-alternate-reviewer 的effort , fable 5.2 我們想切換成high 就好, 不需進使用xhigh , 然後reviewer 的部份目前使用xhigh 也是有成本上的壓力樣子，gov-primary-reviewer 換成high , 其他不變.」
- 影響：Profile 的 review effort 預設是 `xhigh`；本 override 降低 review 的推理深度，換取成本。Independence 不受影響（治理 §2.3 的四項 properties 與 effort 無關）。
- 要改回，刪除 O-5、恢復 frontmatter 並記入第 9 節。改了 frontmatter 之後要在新 session 重新做 binding 驗證（第 8.2 節 #7）。

### 3.2 Capability escalation

採用 Profile §3，限於下列 identifier；trigger、範圍與規則依 Profile §3.1 E-1～E-10 與治理 §2.5。Orchestrator 或派工的 session 只機械套用 trigger，不判斷能力是否足夠。

| ID | Identifier | Escalated mapping | 本專案採用的 trigger | 派工方式 |
| --- | --- | --- | --- | --- |
| E-DA | `design_authority` | Fable 5.2／`xhigh` | (D1)、(D2)。(M1) 不採用：本檔不宣告任何類別的 DA 決定使用 Fable | `gov-design-authority`＋`model: fable`、`effort: xhigh` |
| E-AR | `alternate_reviewer` | **不採用**（m3，O-5） | 有效 mapping 已是 Fable 5.2／`high`；acceptor 不採用 `xhigh`。能力不足時不升級，依治理 §2.5 照常 route | — |
| E-FA | `final_adjudicator` | Fable 5.2／`xhigh` | (M2)、(D1)。(M1) 不採用：本檔不宣告以高風險類別觸發 Fable | `gov-final-adjudicator`＋`model: fable`（fresh context） |
| E-OR | `orchestrator` | Opus 5.5／`high` | (M1)、(D1)；於 activation 或 successor session 生效，記入 run record | Root session 以 `--effort high`（或 `/effort high`）啟動 |
| E-BW | `bounded_worker` | `mechanical` → `standard`（Sonnet 5.5／`high`，O-3） | (D1)：呼叫者核對後記錄 `mechanical` 輸出不足或錯誤；`standard` 不再升級 | `gov-bounded-worker`（frontmatter 即 `standard`） |
| E-IN | `investigator` | Opus 5.5／`high`（O-3） | (D1) 呼叫者記錄調查跨多個子系統且原因交互作用；(D2) investigator 回報 inconclusive 並附理由 | `gov-investigator`＋`model: opus` |

E-EX 不適用（O-1）；E-AD 不適用（`advisor` 未採用，第 3.4 節）。Escalation record 依 Profile §8 寫在派工者的 worklog 或 run record；review／adjudication 角色提出 D trigger 時寫在自己的 record，並且不作 verdict 或 ruling（治理 §2.5 規則 3）。

### 3.3 agy

**O-7 agy 擔任 `primary_reviewer`**（m4；m5 起接受時立即生效，順序見下）。acceptor 2026-11-25 決定（`records/decisions/decision-20261125-primary-reviewer-agy.md`）：「12 月起才換」、model「gemini-4-neon-medium」、資料外送「授權，範圍同 O-6」。起因（原文）：「codex 在12月後會變成chat/codex共用 我要調整專案的primary reviewer ，預計換成使用agy」。

O-7 是對 Profile 的 override：Profile v2.4 §5、§6 只為 Codex 規定 preferred resolution 與 binding 宣告；本專案把同一套規則改由 agy 承擔。qualification 通過且當次可用時，R1、R2 與 Spec Integration Audit **MUST** 由 agy 執行；只在 Profile v2.4 §6 條件 1–4（把其中的 Codex 讀作 agy）時進入 R-PR 的 Claude path（第 3.1 節）。agy 只用於 `primary_reviewer`，不擔任其他角色，不在任何 fallback 列，也不做實作。

**順序（m5）**：acceptor 2026-11-26 指示（原文）「codex 不可用 > agy  > claude」。(a) **2026-11-30 前**，O-6 仍有效，Codex 依 m3 第 3.3 節（本檔在 commit `7bc8a5a` 的版本）的機制與證據規則是 preferred；Codex 當次不可用（以當次 live 證據判定）時，改派 agy；agy 也當次不可用或 qualification 未通過時，進入 Claude path（Opus 5.5／`high` → Fable 5.2／`high`）。(b) **m8 生效起**（原定 2026-12-01，依acceptor 2026-11-27 指示（原文）「繼續，然後我們提早把codex 轉換成agy」提前），O-6 刪除，agy 是 preferred，不可用時進入 Claude path；(a) 自此不再適用。每一次改派都在 run record 或 worklog 記錄原 mapping、替代 mapping 與當次證據（第 (4) 項）。

**O-6（Codex）的刪除**：**m8 生效起**（原定 2026-12-01）O-6 失效，Codex 不再是本專案的任何 mapping。在那之前已開始的 Codex 派工依 m3 完成；之後不再派 Codex。m3 期間的 Codex audit records 與 `binding-verification.md` 第 17–18 列保留作紀錄。

**(1) 呼叫機制、model 與 effort、binding 證據**
- 機制：agy CLI（2026-11-25 觀測為 `agy` 1.5.16；2026-11-26 自動更新為 1.5.17，以 `binding-verification.md` 第 21–22 列重新取得 qualification，`C:/Users/yotsu/AppData/Local/agy/bin/agy`）的非互動模式，工作目錄是為該次 audit 建立的專用 git worktree（`git -c core.autocrlf=false worktree add --detach <暫存路徑> <受審 commit SHA>`），audit 結束後移除。**m6 固定的呼叫形式**（`binding-verification.md` 第 19–20 列）：`agy --model gemini-4-neon-medium --output-format stream-json --log-file <worktree 外的紀錄路徑> --new-project --print-timeout <上限> --print="<提示>"`。提示必須以 `--print=` 的形式附在旗標上。不使用 `--dangerously-skip-permissions`、`--sandbox`、`--mode`；預設權限已可在 worktree 內寫檔與執行指令。不得使用 `--continue`、`--conversation`、`--resume`、`--remote-agent`、`--remote-control`。Bounded pack 太長、不能放進命令列時（m7），改以 stdin 純文字交付：`agy --model gemini-4-neon-medium --output-format stream-json --input-format text --log-file <worktree 外> --new-project --print-timeout <上限> < <pack 檔>`。**此時不得同時加 `--print`**，否則 stdin 會被忽略而不報錯。pack 檔放在 worktree 以外的派工者暫存位置，派工者核對 log 的 `promptLength` 等於 pack 檔的大小（`binding-verification.md` 第 22 列）。
- Model：固定 `gemini-4-neon-medium`。要換 model 屬 mapping 變更，authority 為 acceptor。
- Effort：由 model id 指定為 Medium。agy 的輸出與紀錄都沒有逐呼叫的 effort 欄位，所以 effort 不另作核對；這低於 Claude path 的 `high`，是 acceptor 的選擇。
- Binding 證據（m6，session 層級）：派工者核對該次呼叫的三項。三項都成立才是合格產出，任一不符即依第 3.1 節 R-PR 處理。
  1. stream-json 的 `init` 事件 `model` 等於 `gemini-4-neon-medium`，而且整份輸出只有一個 `conversation_id`。
  2. `--log-file` 有 `Print mode: starting (… model="gemini-4-neon-medium" …)` 與 `Propagating selected model override to backend: label="Gemini 4 Neon (Medium)"`，沒有指向其他 model 的 override 或 model 切換。
  3. **已知例外**：harness 的 LLM Monitor（log 中的 `llm_monitor.go`、`sir_flash_lite`、`MODEL_TIER_FLASH_LITE`）評估 trajectory 的呼叫不算 reviewer 的推理，每次都記錄其次數；若出現 LLM Monitor 以外、非 `gemini-4-neon-medium` 的 model 呼叫，即不合格。
  
  這是 acceptor 接受的限制：agy 不提供逐回合的 model 紀錄，所以本證據只能證明 session 所選的 model，不能逐回合證明每一次推理都用了該 model。
- 同一份紀錄也是存取紀錄：派工者核對 agy 執行過的指令與讀寫的路徑，確認沒有讀取 `data/`、`.env` 或 worktree 以外的 repo 檔案。發現違反時，該次 audit 不合格，並依高風險類別 decision record 第 5 節「已實際外洩」的處理停止並 route 至 acceptor。

**四項 independence properties（治理 §2.3）的滿足方式**
1. Independent context：每次都是新的 conversation（不帶 `--continue`／`--conversation`），並以 `--new-project` 避免沿用先前 project 的記憶；probe 須確認不會帶入其他 session 的內容（含 agy 的 knowledge／memory 類功能）。Bounded pack 只放 Outcome Contract、Spec／Ticket、worklog、受審 subject 的路徑與識別，不放 Executor 的結論。agy 的 R2 也是 fresh context，MUST 重讀 R1 record 與修正後的證據。
2. Verifiable binding：上面的紀錄核對。
3. Autonomous access：agy 在 worktree 內自行讀檔、讀 git 歷史、執行測試。Worktree 只含追蹤中的檔案，沒有 `data/`、`.env` 與其他未追蹤檔案；RB-7 對 agy 同樣適用，bounded pack 明文禁止讀取 worktree 以外的路徑。
4. Self-written record：agy 在 worktree 內把 record 寫到第 7 節的 audit 路徑。派工者 (a) 確認 worktree 的 `git status` 只有這一個新增檔案（git 忽略的 `.venv` 除外），有其他修改則該次 audit 不合格；(b) 把該檔原樣複製到主 checkout，核對兩者 SHA-256 相同後原樣 commit，不改寫、不刪減。紀錄內 agy 寫入該檔的事件即為作者證據。

**(2) 當次可用性的 live 證據**：該次 agy 呼叫的錯誤原文（含 quota、登入或 model 不可用）。不得憑先前的不可用狀態預先排除 agy。

**(3) Audit record 引用證據的方式**：派工者把 agy 的 conversation id（若有）、紀錄路徑、觀測到的 model／effort 與回合數，以及 record 的 SHA-256，寫進 worklog（Lightweight）或 run record（Formal）的 binding 欄位；audit record 的 (b) 欄引用該處。Bounded pack 要求 agy 在 record 開頭寫明 Work Contract、受審 subject、audit 種類、round／cycle 與角色 `primary_reviewer`，格式同 `gov-primary-reviewer` definition 的「紀錄」一節，最後一行是 verdict。

**(4) Substitution 的記錄位置**：由 Codex 改派 agy、或進入 Claude path 時（條件 4），在 run record（Formal）或 worklog（Lightweight）記錄原 mapping、替代 mapping 與證據（Profile §8）。條件 1–3 是 resolution，不記 substitution。

**Qualification**（m6）：依上面的 session 層級證據規則，`binding-verification.md` 第 19–20 列的 probe 判為**通過**；第 8.2 節 #8 的 (d)（跨 session 的內容）為已知限制，以每次 `--new-project`、新 conversation 與 bounded pack 的 fresh-context 要求緩解，不另作驗證。若 agy 的版本、呼叫形式或紀錄格式改變，須重做 probe。重做 probe 並記入 `binding-verification.md` 之前，agy 未完成 binding qualification（條件 3），不在上面的順序中：2026-11-30 前 Codex 不可用時直接進入 Claude path，2026-12-01 起 `primary_reviewer` 解析為 Opus 5.5／`high`。

**資料外送與費用**：agy 會把它讀到的內容送到 Google。acceptor 的授權涵蓋把追蹤中的 repo 內容與 bounded pack 送往 Google 做審查；私有資料與憑證不得送出（RB-3、RB-7）。agy 的用量計入 acceptor 的 Google 方案，不動用 RB-4 的 Anthropic API 額度。

### 3.4 Bounded assignments 與其他 subagents

採用 Profile §2.2 的兩個 bounded assignments（治理 §2.6）。它們**不是治理角色，沒有任何 authority**；輸出是呼叫者待核對的輸入，不構成 finding、verdict、ruling、decision、derivation、接受、授權或 audit record。`advisor` 不採用。

| Identifier | Definition | Model | Effort | 用途 | 允許的呼叫者 |
| --- | --- | --- | --- | --- | --- |
| `investigator` | [`gov-investigator`](../../.claude/agents/gov-investigator.md) | `claude-sonnet-5-5` | `high`（O-3） | 唯讀調查：跨檔案追查、root-cause 假設、證據蒐集 | Executor；Orchestrator（只限控制面，例如狀態擷取） |
| `bounded_worker`（`standard`） | [`gov-bounded-worker`](../../.claude/agents/gov-bounded-worker.md) | `claude-sonnet-5-5` | `high`（O-3） | 有界、呼叫者可核對的工作：搜尋、擷取、格式轉換、依明確樣式的機械修改、log／diff 摘要 | Executor；Orchestrator（只限控制面，例如紀錄整理） |
| `bounded_worker`（`mechanical`） | `gov-bounded-worker`＋`model: haiku` | `claude-haiku-5-5`（O-3；qualification-gated，見下） | `high`（O-3） | 同上，可由呼叫者機械核對者 | 同上 |

- **Task class**：呼叫者派工時指定 `standard` 或 `mechanical` 並記錄；無法明確歸為 `mechanical` 者一律 `standard`。
- **Haiku 是 qualification-gated**（Profile §2.2；`aiot-classwork` 已於 2026-10-14 通過，**本專案須在第 8.2 節的 dry-run 重新觀測**）：第 8.2 節的 qualification probe 觀測到實際 model 為 `claude-haiku-5-5`、effort 為 `high`，並記入 `binding-verification.md` 之後，`mechanical` 才以 Haiku 派工；在那之前 `mechanical` 依 `standard` 派工（Sonnet 5.5／`high`，resolution，不記 substitution）。
- **O-3 effort／model override**（沿用 `aiot-classwork` Bindings；acceptor 2026-10-14 決議）：`investigator` 與 `bounded_worker`（`standard`）由 Profile 的 Sonnet 5.5／`medium` 改為 Sonnet 5.5／`high`；`bounded_worker`（`mechanical`）由 Haiku 5.5／`low` 改為 Haiku 5.5／`high`。Fallback 依同一 effort（第 3.1 節 F-BW、F-IN）。E-IN 的 escalated mapping 由 Profile 的 Opus 5.5／`medium` 改為 Opus 5.5／`high`。
- **呼叫者限制**：Design Authority、Reviewers 與 Final Adjudicator 的 definition 沒有 Agent tool，不呼叫 bounded assignments，審查與裁決的證據一律自己取得。Orchestrator 不得藉 bounded assignment 取得治理 §2.4 禁止它作的判斷（治理 §2.6 第 6 項）。
- **呼叫者的責任**（治理 §2.6）：自行核對輸出後才使用；需要 authority 的決定由呼叫者以自己的角色作出並寫入自己的紀錄。Executor 使用 bounded assignment 屬 self-verification，不算 independent audit。呼叫者在 worklog 或 run record 記下所用的 bounded assignment、task class、binding 證據（第 3.6 節）與輸出的採用方式；它的動作不另成 work item。
- **範圍**：bounded assignment 不得擴大委派範圍、派工任何 subagent，或以任何角色的名義作成紀錄；`investigator` 唯讀，不修改任何檔案。
- 在 governance on 的 work item 中，治理角色只派工第 3.1 節與本節的 `gov-*` definitions；不派 `Explore`、`Plan`、`general-purpose`、fork 型或其他未在本檔宣告的 subagent。

### 3.5 Session 的角色（治理 §2.2、§2.7）

- **無角色 session**：主 session 預設不擔任任何治理角色。它可以與 acceptor 對話、Grill、查詢、說明，也可以作為派工介面派 `gov-*`（派工仍須符合第 3.6、3.7 節），但不取得任何 authority，派工也不構成任何角色的 activation basis。它寫的內容不是治理紀錄；依 acceptor 明確指示轉錄決定時，紀錄標明決定者。
- **Lightweight direct-execution Executor**：主 session 明確進入 Executor 角色前，須同時具備：(1) activation basis——acceptor 已接受的 Outcome Contract（第 2.3 節）且 lane 為 Lightweight；(2) 該 session transcript 的 model／effort 為 `claude-opus-5-5`／`high`（第 3.6 節）；(3) 讀過 `.claude/agents/gov-executor.md`；(4) 該 work item 的 worklog。進入點記入 worklog。Model／effort 不符時，主 session 不得擔任 Executor，改派 `gov-executor` subagent，自己只負責派工與 routing。
- **Orchestrator**：acceptor 在主 session 指定（designation），session 以 `claude-opus-5-5`、effort `medium`（E-OR 成立時 `high`）執行，先讀 `.claude/agents/gov-orchestrator.md`，以 run record 為 work identity。`gov-orchestrator` 不以 subagent 派工。
- 一次只擔任一個角色；work item 或 run 結束時角色隨之結束（治理 §2.7 第 6、7 項）。同一執行 context 不得轉名成 Reviewer。

### 3.6 Binding verification

- 每個 definition 的 frontmatter 綁定完整 model id 與 effort，不使用 `inherit`。不設定會覆寫角色綁定的全域 subagent model（例如 `CLAUDE_CODE_SUBAGENT_MODEL`）。
- Escalated 或 fallback mapping 以同一 definition 加 Agent tool 的 per-dispatch `model`／`effort` 參數派工（Profile §6 (b)），`gov-executor-fallback` 除外。`model` 參數是 alias，每次都以 transcript 核對實際 model。
- **證據來源**（orch-default v2.2 §11；可逐筆觀察）：
  - 被派工的 assignment：`~/.claude/projects/<專案 slug>/<session-id>/subagents/` 內，`agent-<agentId>.meta.json` 的 `agentType` 是 definition 名稱，`agent-<agentId>.jsonl` 每一則 assistant 訊息的 `message.model` 與 `effort` 是實際 model 與 effort。
  - Root role session（Orchestrator、direct-execution Executor）：`~/.claude/projects/<專案 slug>/<session-id>.jsonl` 每一則 assistant 訊息的 `message.model` 與 `effort`。
- **全程核對**（治理 §2.2 V22-10；orch-default v2.2 §3）：核對對象是 assignment 的全部 assistant 訊息，不只第一則。觀測到的 (model, effort) 集合必須只有一個元素，且等於該次派工的有效 mapping（含已記錄的 escalation 或替代）。出現第二個元素即是改變點；自改變點起的工作不是合格產出，依治理 §2.2 修復或替代。時點：
  - 採用被派工 assignment 的 return 之前。
  - Root role session 的工作被用作 commit、gate、routing、rollover 交接或 completion 的依據之前，核對自上次核對以來的該段 transcript；direct-execution Executor 至少在結案前核對一次。
  - 無法取得涵蓋該段工作的證據時 fail closed：該段工作不作上述依據。
- 核對結果以「agentId（或 session-id）＋觀測到的 (model, effort) 與則數」寫進 worklog、audit record 或 run record 的 binding 欄位。
- agy（O-7）的證據來源與核對方式見第 3.3 節。

核對指令（`<session-dir>` 換成 `~/.claude/projects/<專案 slug>/<session-id>`）：

```bash
python - "<session-dir>" <<'EOF'
import json, pathlib, sys
from collections import Counter
root = pathlib.Path(sys.argv[1])
def scan(path):
    seen = Counter()
    for line in path.open(encoding="utf-8"):
        d = json.loads(line)
        m = d.get("message")
        if d.get("type") == "assistant" and isinstance(m, dict) and m.get("model"):
            seen[(m["model"], d.get("effort"))] += 1
    return dict(seen)
session = root.with_suffix(".jsonl")
if session.exists():
    print("root-session", root.name, scan(session))
for meta in sorted(root.joinpath("subagents").glob("agent-*.meta.json")):
    agent_type = json.loads(meta.read_text(encoding="utf-8")).get("agentType")
    print(meta.name.replace(".meta.json", ""), agent_type,
          scan(meta.with_name(meta.name.replace(".meta.json", ".jsonl"))))
EOF
```

### 3.7 Independent dispatch 機制（治理 §2.3）

正式 audit 與裁決由 Orchestrator 或主 session 透過 Claude Code 的 Agent tool 派工，`subagent_type` 指定 `gov-primary-reviewer`、`gov-alternate-reviewer` 或 `gov-final-adjudicator`。agy 為有效 `primary_reviewer` 時，改用第 3.3 節的機制，四項 properties 依該節滿足。以下是 Agent tool 派工時四項 properties 的滿足方式：

1. **Independent context**：非 fork 的 subagent 從空白 context 開始，不繼承派工者的對話。派工內容只放 bounded pack：Outcome Contract、Spec／Ticket、worklog、受審 subject（branch 與 commit SHA）的**路徑與識別**，不放 Executor 的結論或摘要。審查與裁決一律不得使用 fork 型 subagent。R2 可延續同一 reviewer 的 R1 context（以 SendMessage 續派同一個 agent），但 MUST 重讀修正後的檔案與 diff；以 escalated mapping 重派的 review 或 adjudication 一律是新的 fresh 派工。
2. **Verifiable binding**：依第 3.6 節核對。
3. **Autonomous access**：reviewer 與 adjudicator 有 Read、Grep、Glob、Bash，可自行讀取 repo、git 歷史並執行測試；bounded pack 只是入口。RB-7 對 reviewer 與 adjudicator 同樣適用：`data/` 只能讀 acceptor 以明確路徑授權、並列在派工內容的檔案；需要其他私有資料才能核對的項目，在 record 寫明並回報 required authority = acceptor，不得記為已驗證，派工者也不得為此放寬 RB-7。
4. **Self-written record**：reviewer／adjudicator 以自己的 Write 工具把 record 寫到第 7 節的位置；派工者只能原樣 commit，不得改寫、刪減或決定是否記錄。Subagent transcript 內的 Write 呼叫即為作者證據。

Claude Code 的自動記憶（memory）不是權威紀錄：不得以它代替 re-ground，也不把 review、裁決或 Executor 的結論寫進自動記憶，以免被之後的 context 繼承。

以下一律只算 self-verification，不得記為正式 audit：Executor session 內的 fork 型 subagent 或 code-review 類 skill、未綁定 `gov-*` definition 的一般 agent、由 Executor 轉述的 review 結論。

## 4. Lane policy

| 工作 | 預設 lane |
| --- | --- |
| 實作、修正或文件，契約清楚，且能在一個 execution unit 內完成 | **Lightweight** |
| 需要分解成多個 execution units、管理其 dependencies，或需要跨多個 Executor／Reviewer session 協調完成（治理 §3.6-C）。MVP 的模組實作（`DESIGN.md` §9.1 的 Must 模組與 §9.2 的關鍵路徑）屬於這一類 | **Formal**（Spec＋Tickets＋Orchestrator） |
| 需要為產品行為、介面、資料契約、invariant 或 gate 建立其他工作將依賴的新設計基線（治理 §3.6-B） | **Formal** |
| 已結案工作之後的單點修正 | Lightweight，作為新的 work item；以 acceptor 的直接指示作為其 Outcome Contract |
| 通知、進度同步、文件維護等行政作業慣例 | Lightweight（治理 §3.6-B 的條件） |

- Lane 依預期的**整體**結果判定，不依本次增量；不得把需要 Formal 的工作拆成多個 Lightweight 指示來執行（治理 §3.3）。
- 模糊或有爭議的分類由 Design Authority 判定，並留 decision record。
- 預設分類不取代治理 §3.3 的 eligibility：Lightweight 工作中第一個需要對 intent、scope、acceptance、authority 作假設之處，就是 routing condition。
- Lightweight 不產生 Spec／Tickets，也不啟動 Orchestrator run（治理 §3.5；orch-default §1）；需要其他 authority 時，由 direct-execution session 依第 3.7 節派工。

## 5. Assurance policy

- **Formal**：每個 Ticket 的 independent audit 與每份 Spec 的 Spec Integration Audit 都必須執行（治理 §4.1、§4.7）。
- **單 Ticket fast path**（治理 §4.7）：**採用**。Spec 只有一張 Ticket 時，該 Ticket 的 R1 可同時滿足 Spec Integration Audit，條件是派工時就指定該 R1 兼作 Spec Integration Audit，且 record 逐項記載治理 §4.7 的五個範圍並明寫「本 record 同時是 Spec Integration Audit」。核對方式：Orchestrator 依 orch-default §6 逐項核對 record 是否載明五個範圍、subject 是否為最終整合 subject，缺任一項即另派。不得事後重新標示既有 R1 record。
- **Lightweight audit 預設**：不要求 independent audit。worklog 如實標示「完成且依 policy 未要求 independent audit」，不得寫成 audit PASS。
- **Lightweight audit 觸發條件**：acceptor 要求；變更涉及 Design Authority 確認的高風險類別；Design Authority 裁決要求。
- **高風險類別**：治理 §5.1 規定由 Design Authority 決定，以 decision record 承載（`docs/governance/records/decisions/`）。初始候選如下，第一次正式 audit 或 Formal activation 前由 Design Authority 確認或修改。本檔不以任何高風險類別作為 capability escalation trigger。
  - **H-1 憑證與機密**：API key 是否可能進入 git、log、文件、evidence 或前端可見的內容。
  - **H-2 私有騎乘資料**：GPX 與由它導出的位置資訊（含住家附近的座標）是否可能進入 git、log、文件、evidence、測試 fixture，或送往外部 API 的內容。
  - **H-3 實驗與宣稱的誠信**：保留行程的隔離；E1 Lite／E2 的結果是否為真實執行所得；未執行的檢查是否如實標為 NOT RUN 或 BLOCKED；產品與文件的用語是否超出證據（root `CLAUDE.md` 的用語規則）。
- **Integration／release gates**：release 指合併進 `main`（公開的預設分支）。合併由 acceptor 進行（RB-1）。合併前須具備：
  - Formal：全部 Ticket 依 orch-default §7 結案、每份 Spec 的 Spec Integration Audit 已 closure、Design Authority phase acceptance 已完成。
  - `.venv/Scripts/python.exe -m pytest -q` 全數通過，輸出記在 worklog 或 run record。
  - `README.md` 的安裝與執行步驟有變動時，已實際跑過，結果與證據記在 worklog。
  - 沒有追蹤中的機密或私有資料：`git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/`；diff 內沒有金鑰字串。
- **Model diversity**（治理 §2.2 V22-11；Profile §5）：m3 起，Executor 是 `claude-opus-5-5`（O-1），Primary Reviewer 是 agy 的 `gemini-4-neon-medium`（m4 起，O-7，qualification 通過後；m3 期間為 Codex）或 `claude-opus-5-5`，Alternate Reviewer 是 `claude-fable-5-2`（O-5）。實際組合依當次 mapping 而定，但本檔仍不宣告任何 diversity 關係（D1–D4 皆記「未宣告」），所以不記 `diversity_lost`。Audit record 分兩欄記載：(a) context independence 四項 properties 的滿足方式；(b) Executor、Primary、Alternate 的實際 model（引用第 3.6 節證據），相同時記「無 model diversity」，不得主張 diversity。Diversity 不影響 independence 的判定；本專案沒有要求恢復 diversity 才能 audit 的類別。

## 6. Skills and runtime

- **Implementation HOW**：`impl-default` `v2`，overrides none。
- **Control-plane HOW**（只在 Formal）：`orch-default` `v2.2`，overrides none。並行度 2（m9 起；`records/decisions/decision-20261127-acceptor-authorizations.md` D-8）：只有互不相依（沒有 dependency）、不修改同一批檔案的兩個 work item 可以同時執行；每張 Ticket 仍各自走完 audit 與 completion predicates。m8 之前為 1。
- **Harness**：Claude Code（desktop app 或 CLI），Windows。派工用 Agent tool，角色 definition 在 `.claude/agents/gov-*.md`。新增或修改 definition 後要重開 session 才會載入，binding 驗證也必須在新 session 進行（Profile §6）。Session 要從本 repo 的根目錄啟動，definitions 才會載入。
- **工作 skills**：`/to-spec`、`/to-tickets`、Grill、`gh` CLI（見 `docs/agents/issue-tracker.md`）與其他已安裝的 skills 只提供 HOW，不因被呼叫而取得設計、接受或核准權（治理 §3.4）。
- **測試**：`.venv/Scripts/python.exe -m pytest -q`（設定在 `pyproject.toml`；環境建立方式見 `DESIGN.md` §10）。
- **Git**：依 `docs/conventions/git-commit-rules.md`；commit message 與 PR 描述不加 Claude 標記。
- **Recovery**：依 orch-default §8 與治理 §1.5，從第 7 節的紀錄 re-ground；對話 context 與自動記憶只是 cache。

## 7. Work records

```text
docs/
├── requirement/            # 上位契約（老師原文），唯讀
├── spec/                   # Spec（derived contract）
├── ticket/                 # Ticket 索引；Ticket 本體在 GitHub Issues
├── acceptance/             # 驗收對照（產出時才建立）
└── governance/
    ├── project-bindings.md
    ├── binding-verification.md
    ├── Minimal_Governance_Reusable_Package_v2.2_2026-10-12b/   # PKG，位元複本
    └── records/
        ├── outcome-contract.md  # Outcome Contract 與 acceptor 接受紀錄
        ├── decisions/           # DA 的 derivation／decision records、FA 的 rulings
        ├── worklog/             # 每個 work item 一份
        ├── audit/               # Reviewer 自寫的 audit records
        └── run/                 # Orchestrator run records
```

| 紀錄 | 位置與命名 |
| --- | --- |
| Outcome Contract | `docs/governance/records/outcome-contract.md`；多份時加後綴。Lightweight 的直接指示原文記在 worklog |
| Spec | `docs/spec/`（沿用既有位置） |
| Ticket | GitHub Issues（`yotsubamomo/moto-touring-copilot`）；Issue 內引用所屬 Spec 與 worklog 路徑。`docs/ticket/` 只放索引 |
| Derivation record | `docs/governance/records/decisions/derivation-<spec>.md`（Spec 與其 Tickets 的 derivation 都記在這裡） |
| Decision record | `docs/governance/records/decisions/decision-<YYYYMMDD>-<slug>.md` |
| FA ruling | `docs/governance/records/decisions/ruling-<YYYYMMDD>-<slug>.md` |
| Worklog | Formal：`docs/governance/records/worklog/issue-<n>.md`；Lightweight：`docs/governance/records/worklog/<YYYYMMDD>-<slug>.md`。續接 session 更新同一份 |
| Audit record | Ticket：`docs/governance/records/audit/issue-<n>-c<cycle>-<r1\|r2\|alt>.md`；Spec Integration Audit：`docs/governance/records/audit/spec-<spec>-c<cycle>-<r1\|r2\|alt>.md`；Lightweight：`docs/governance/records/audit/<YYYYMMDD>-<slug>-c<cycle>-<r1\|r2\|alt>.md`（與其 worklog 同名） |
| Run record | `docs/governance/records/run/run-<YYYYMMDD>-<slug>.md` |
| Escalation／substitution record | 派工者的 worklog（Lightweight）或 run record（Formal）；review／adjudication 角色提出的 escalation 記在自己的 audit record 或 ruling（Profile §8） |

- 資料夾在真的產出該類紀錄時才建立。
- `docs/governance/records/**` 是 **record-only paths**：只改這些路徑的 delta 不影響受審 subject 的 identity（orch-default §7 P7）。
- 紀錄只放文件；實作、資料與測試留在既有位置。紀錄不得含憑證或私有資料（RB-3、RB-7）。

## 8. 採用時的處理

### 8.1 採用前的既有產出（治理 §5.3）

本專案在 m1 之前不適用治理。下列產出是在治理之外、由 acceptor 逐項裁決的流程中完成的，保持原樣，不重新審查、不改寫：

| 產出 | 狀態 |
| --- | --- |
| `DESIGN.md`（Agent-first MVP，Level 2 Lite） | acceptor 核准的 Scope Reduction 與 CR-01 方向已寫入 |
| G1（`docs/grill/g1-grill-input.md`） | APPROVED／FROZEN 2026-11-14 |
| G3（`prototype/index.html`、`docs/ui/`） | APPROVED／FROZEN 2026-11-15 |
| CR-01（`docs/cr/`） | 方向 APPROVED 2026-11-15；Review Disposition P-1～P-11 已裁決 |
| `docs/spec/SPEC-001-plan-schema.md`、`SPEC-RESOLUTION-001-sb2-sb8-sb9.md` | SPEC-001 未 Freeze；Spec Blockers 已關閉 SB-1、2、7、8、9，未關閉 SB-3、4、5、6、10 |
| GitHub Issues #7–#11（BATCH-1）、#12（UI-0） | OPEN，未開始；索引在 `docs/ticket/` |
| `src/`、`tests/`（Spike，100 個測試通過，只針對資料契約 v0.2） | Pre-Spec Spike |
| 技術檢查 C1 PASS、C2 FAIL、C3 BLOCKED／NOT RUN、C4 FAIL、C4b PASS | 紀錄在 `docs/cr/CR-01-appendix/` |

這些產出在治理下的地位：

- 它們是**輸入**，不是在治理下成立的 accepted contract。既有的 acceptor 裁決仍是 acceptor 的決定，寫 Outcome Contract 時引用，不重新詢問。
- m1 生效後開始的每個 work item 適用治理。Formal 實作開始前，須依治理 §3.4 具備：已接受的 Outcome Contract；Design Authority 的 derivation record，其中寫明引用哪些既有 Spec 段落與 Issues、它們是否 implementation-ready、boundary determination。既有的 Spec 與 Issues 可以被引用（治理 §3.4「reference to applicable effective Spec」），不必重寫；Design Authority 判定不足之處才修訂。
- 未關閉的 Spec Blockers 所涵蓋的範圍，在關閉前不是 implementation-ready，不得納入 Formal run 的 Tickets。

### 8.2 第一次正式 audit 或 Orchestrator activation 前

治理 §5.1：bindings 與 definitions 須在 Orchestrator activation 前、以及 Lightweight work item 第一次正式 audit 前就緒且可驗證。

| # | 項目 | 狀態 |
| --- | --- | --- |
| 1 | m1（本檔、`PKG/`、`gov-*` definitions、root `CLAUDE.md`）經 acceptor 接受並生效 | 完成（2026-11-17，commit `39e77ec`） |
| 2 | 從本 repo 根目錄開新的 Claude Code session，確認九個 `gov-*` definitions 已載入 | 完成（2026-11-17，session `6ccb50de-5234-4a2d-8637-7a94bc585260`：九個 definitions 都在該 session 的可用 agent 清單，dry-run 觀測到的 `agentType` 涵蓋全部九個） |
| 3 | Binding dry-run：對九個 `gov-*` definition 各派一次不做事的任務；另以 per-dispatch 參數各派一次，核對 alias 的實際 model：`model: fable`、`gov-investigator`＋`model: opus`（E-IN）、`gov-bounded-worker`＋`model: haiku`（Haiku qualification probe）。以第 3.6 節指令核對，結果記在 [`binding-verification.md`](binding-verification.md) | 完成（2026-11-17）：12 列中 11 列符合 m1；第 10 列觀測為 `claude-fable-5-2`，acceptor 決定改為 Fable 5.2（O-4，m2；m2 於 2026-11-17 針對 commit `2d4c270` 接受並生效）。Haiku qualification probe 通過 |
| 4 | 高風險類別由 Design Authority 確認（第 5 節 H-1～H-3） | 完成（2026-11-17）：[`decision-20261117-high-risk-categories.md`](records/decisions/decision-20261117-high-risk-categories.md)。確認 H-1～H-3 並修訂範圍，新增 H-4（決策關卡的 fail-closed 語義）；高風險類別以該 record 為準。派工 binding 核對（第 3.6 節）：agentId `a6a2489068e2dda6c`，`agentType` `gov-design-authority`，觀測 `claude-opus-5-5`／`high`（25 則），符合。本欄由無角色 session 依 acceptor 2026-11-17 指示（原文「轉錄並 commit」）轉錄 |
| 5 | Outcome Contract 有 acceptor 接受紀錄（第 2.3 節） | 完成（2026-11-17）：[`outcome-contract.md`](records/outcome-contract.md)（OC-1，Moto Touring Copilot MVP）。acceptor 針對 commit `873e37a` 回覆原文「接受 873e37a」；接受紀錄在該檔第 10 節。本欄由無角色 session 轉錄 |
| 6 | Design Authority 的 derivation record（第 8.1 節） | 完成（2026-11-17，commit `8c3c588`）：[`decision-20261117-oc1-first-run-derivation.md`](records/decisions/decision-20261117-oc1-first-run-derivation.md)，以及 [`derivation-spec-b1.md`](records/decisions/derivation-spec-b1.md)、[`derivation-spec-ui0.md`](records/decisions/derivation-spec-ui0.md)、[`derivation-spec-r1.md`](records/decisions/derivation-spec-r1.md)。第一個 Formal run 納入 SPEC-B1（#7–#11）、SPEC-UI0（#12）與 SPEC-R1（R1-1～R1-4，Issues 待建立）。派工 binding 核對（第 3.6 節）：agentId `a441e247b6aeb263c`，`agentType` `gov-design-authority`，觀測 `claude-opus-5-5`／`high`（86 則），符合。本欄由無角色 session 依 acceptor 2026-11-17 指示（原文「轉錄 #6」）轉錄 |
| 7 | m3 的 binding 重新驗證（在 m3 commit 之後開的新 session 進行）：`gov-primary-reviewer`（預期 `claude-opus-5-5`／`high`）、`gov-primary-reviewer`＋`model: fable`（`claude-fable-5-2`／`high`）、`gov-alternate-reviewer`（`claude-fable-5-2`／`high`）、`gov-alternate-reviewer`＋`model: opus`（`claude-opus-5-5`／`high`）；加上 Codex qualification probe（第 3.3 節：觀測預設 model `<M>`，再以 `--model <M> --effort high` 確認 rollout 的 (model, effort, sandbox)，以及 self-written record 的流程）。結果記在 [`binding-verification.md`](binding-verification.md) | 完成（2026-11-17）：第 13–18 列都符合（[`binding-verification.md`](binding-verification.md)）。Claude 的四列（第 13–16 列，commit `aed2049`）符合，O-5 的 reviewer definitions 與其 per-dispatch 變體可用於正式派工。Codex 第一輪因登入 token 被拒而 BLOCKED；acceptor 重新登入後重跑第 17–18 列：預設 model `<M>` 觀測為 `gpt-6.1-sol`（第一輪失敗的 turn 記載的 `gpt-6-sol` 不採用），以 `--model gpt-6.1-sol --effort high --write` 呼叫時 rollout 的 `turn_context` 只有 (`gpt-6.1-sol`, `high`, `workspace-write`)，worktree 只多出 probe 檔，沒有讀取 worktree 以外的路徑。Codex qualification 通過，依第 3.3 節成為 `primary_reviewer` 的有效 mapping，之後每次呼叫以 `--model gpt-6.1-sol` 固定。本欄由無角色 session 依 acceptor 2026-11-17 指示（原文「Commit and transcribe」）轉錄 |
| 8 | agy qualification probe（m5 接受後、第一次以 agy 正式派工前）：在專用 worktree 以第 3.3 節的預定形式執行 agy，提示只要求在 worktree 根目錄建立一個 probe 檔。核對：(a) stream-json 與 `--log-file` 能逐回合顯示實際 model（與可觀測的 effort），且等於 `gemini-4-neon-medium`；(b) 執行過的指令與讀寫路徑可從紀錄還原，沒有 worktree 以外的存取；(c) worktree 的 `git status` 只有 probe 檔；(d) 新 conversation 沒有帶入其他 session 的內容；(e) 寫檔所需的最小權限設定。結果記在 `binding-verification.md`，固定第 3.3 節的呼叫旗標 | 完成（2026-11-26，第 19–20 列）：m5 的規則下 (a) 不符而未通過；m6 改採 session 層級證據後判為通過，(d) 為已知限制 |

## 9. 變更紀錄

| 版本 | 日期 | 變更 | 依據 | 授權 |
| --- | --- | --- | --- | --- |
| m1 | 2026-11-17 | 初版：整個 repo 採用 Minimal Governance — Reusable Package v2.2，沒有 governance flag。由 `aiot-classwork` Bindings b5 移植：第 1 節 package 與版本相同；第 3 節角色、模型、overrides（O-1、O-2、O-3）、escalation 與 dispatch 機制相同，只改了檔案路徑、Haiku qualification 改為在本專案重新觀測、reviewer 的 autonomous access 排除 `data/`。依本專案改寫：第 0 節適用範圍；第 2.2 節上位契約與最終判準；第 2.4 節範圍邊界；第 2.5 節只保留本機 commit 的 SA-1，未移植 push、SA-2、SA-3；第 2.6 節 RB-1 擴及 push 與 PR、RB-3 只允許本機 `.env`、RB-4 記載 API 額度、RB-5 改為上位契約＋治理檔案＋已凍結基線、新增 RB-7 私有騎乘資料；第 5 節高風險類別候選 H-1～H-3、release gates 改為 pytest 與私有資料檢查，移除 Vercel 與 GitHub Pages 的內容；第 7 節紀錄位置改為 `docs/governance/records/`；第 8 節採用前產出的處理。 | acceptor 2026-11-17 指示（原文）：「我們要把治理原則從這邊搬到新專案去，然後原本這邊是只用在homework ，在final project 的話就是不設限。」 | **已接受並生效（2026-11-17）。** acceptor 在對話中針對 commit `39e77ec` 回覆原文「接受 39e77ec」；該 commit 含本檔 m1、`PKG/`、九個 `gov-*` definitions、root `CLAUDE.md` 與 `AGENTS.md`。本列與檔首、第 8.2 節 #1 的狀態更新是在接受之後由無角色 session 依 acceptor 指示轉錄的，沒有改動任何規則內容。接受前的內容確認：起草時所作的選擇（未移植 push、SA-2、SA-3；RB-7；H-1～H-3 候選；Fable alias 以 dry-run 觀測為準；Codex 未宣告）於 2026-11-17 向 acceptor 逐項列出，acceptor 回覆原文「照草稿」；第 2.2 節的版控決定（講義 PDF 與架構圖不進版控）同日另行決定，已含在 `39e77ec`。m1 不適用生效前已完成的產出（第 8.1 節）；生效時沒有進行中的 work item。 |
| m2 | 2026-11-17 | 新增 O-4：Profile 所列的 Fable 5.1 改為 Fable 5.2（`claude-fable-5-2`），effort 不變；改寫第 3.1 節 fallback 表的 F-DA、F-DA\*、R-PR、F-AR\*、F-FA、F-FA\* 列、「Fable alias」段，以及第 3.2 節的 E-DA、E-AR、E-FA 列；第 1、3.1 節的 overrides 清單加入 O-4；檔首改為 m2。其他規則不變。同時轉錄第 8.2 節 #2、#3 的狀態（紀錄，不是規則變更）。 | 第 8.2 節 #3 的 binding dry-run（2026-11-17，`binding-verification.md` 第 10 列）觀測到 `model: fable` 解析為 `claude-fable-5-2`；第 3.1 節「Fable alias」規定此時由 acceptor 決定。 | acceptor 2026-11-17 在對話中的決定（原文）：「gov-alternate-reviewer＋model: fable ，改為Fable 5.2」。本列由無角色 session 依該指示轉錄。**已接受並生效（2026-11-17）。** acceptor 在對話中針對 commit `2d4c270` 回覆原文「接受 2d4c270」；該 commit 含本檔 m2 與 `binding-verification.md` 的 dry-run 結果。本列與檔首、第 8.2 節 #3 的狀態更新是在接受之後由無角色 session 依 acceptor 指示轉錄的，沒有改動任何規則內容。 |
| m3 | 2026-11-17 | 新增 O-5：`primary_reviewer` 的 Claude path 改為 Opus 5.5／`high` → Fable 5.2／`high`；`alternate_reviewer` 改為 Fable 5.2／`high`，fallback Opus 5.5／`high`；刪除 F-AR\* 列，E-AR 改為不採用；O-4 段補充 E-AR 的變化。新增 O-6：授權 Codex 擔任 `primary_reviewer`，第 3.3 節依 Profile v2.4 §5 寫明四項宣告與 qualification；第 3.6、3.7 節加入指向第 3.3 節的說明。第 1、3.1 節的 overrides 清單、第 3.1 節角色表的兩個 reviewer 列、第 5 節 model diversity 段同步修改。第 8.2 節新增 #7（m3 的 binding 重新驗證與 Codex qualification probe）。修改 `.claude/agents/gov-primary-reviewer.md`（`effort: high`）、`.claude/agents/gov-alternate-reviewer.md`（`model: claude-fable-5-2`、`effort: high`、刪除 E-AR 段），以及 `AGENTS.md` 中 Codex 角色的說明。其他規則不變。 | acceptor 2026-11-17 指示（原文）：「在那之前調整一下 gov-alternate-reviewer 的effort , fable 5.2 我們想切換成high 就好, 不需進使用xhigh , 然後reviewer 的部份目前使用xhigh 也是有成本上的壓力樣子，gov-primary-reviewer 換成high , 其他不變.  然後這邊的codex 的review 授權可以使用.」 | 本列由無角色 session 依該指示起草。**已接受並生效（2026-11-17）。** acceptor 在對話中針對 commit `368c858` 回覆原文「接受 368c858」；該 commit 含本檔 m3、兩個 reviewer definition、`AGENTS.md` 與 `binding-verification.md` 的待驗證列。接受前已向 acceptor 列出下列起草時的解讀，並說明 Alternate 改為 Fable 5.2 的單次成本可能不降反升；acceptor 以 m3 的內容接受。本列與檔首的狀態更新是在接受之後由無角色 session 轉錄的，沒有改動任何規則內容。起草時的解讀：Alternate 的有效 mapping 改為 Fable 5.2／`high`（不只是 E-AR 的 effort）；R-PR 的 Fable fallback 一併改為 `high`；Codex 授權依 Profile 的 Codex-preferred 規則，qualification 通過後成為 Primary 的有效 mapping。 |
| m4 | 2026-11-25（自 2026-12-01 生效） | 新增 O-7：agy（`gemini-4-neon-medium`）擔任 `primary_reviewer` 的 preferred mapping，qualification-gated；第 3.3 節改寫為 agy 的四項宣告、independence 的滿足方式、資料外送與費用。刪除 O-6（Codex）。第 1、3.1（overrides 清單、角色表的 `primary_reviewer` 列、R-PR 列）、3.6、3.7、5 節同步修改；第 8.2 節新增 #8；`AGENTS.md` 的 Codex 角色說明改為只適用到 2026-11-30。其他規則不變。 | acceptor 2026-11-25 的決定（`records/decisions/decision-20261125-primary-reviewer-agy.md`）：Codex 自 12 月起改為 chat／codex 共用額度。 | acceptor 2026-11-25 在對話中針對 commit `e3ef178` 回覆原文「接受 e3ef178」（生效條件 (b)）；效力自 2026-12-01 起算。本列由主 session 轉錄 |
| m5 | 2026-11-26（接受時立即生效） | O-7 改為接受時立即生效；`primary_reviewer` 的順序：2026-11-30 前 Codex → agy → Claude path，2026-12-01 起 agy → Claude path；agy 在 qualification 通過前不在順序中。第 3.1 節角色表的 `primary_reviewer` 列與 R-PR 列、第 3.3 節（順序段、substitution、qualification）、第 8.2 節 #8 同步修改。O-6 的刪除日期（2026-12-01）不變。其他規則不變。 | acceptor 2026-11-26 指示（原文）：「codex 不可用 > agy  > claude」 | acceptor 2026-11-26 在對話中針對 commit `f1bdb98` 回覆原文「接受並授權合併」（生效條件 (b)），同時授權把 `bindings-m4-agy` 合併進 `oc1-run5-app`。本列由主 session 轉錄 |
| m6 | 2026-11-26（接受時立即生效） | agy（O-7）的 binding 證據改為 session 層級（`init` 事件的 model、`--log-file` 的 model 與 override 行、單一 conversation），LLM Monitor 的輔助呼叫列為已知例外；固定呼叫形式（`--print=`、不加權限旗標、長 pack 走 stdin）；effort 不另作核對；第 8.2 節 #8 判為完成，(d) 列為已知限制。第 3.1 節角色表的 effort 欄、第 3.3 節的機制、effort、binding 證據、qualification 同步修改。其他規則不變。 | `binding-verification.md` 第 19–20 列；acceptor 2026-11-26 決定（原文）「接受 session 層級證據」 | acceptor 2026-11-26 在對話中針對 commit `7abe848` 回覆原文「接受 7abe848」（生效條件 (b)）。本列由主 session 轉錄 |
| m7 | 2026-11-26（接受時立即生效） | 第 3.3 節：長 pack 由 stdin 純文字交付（`--input-format text`，不加 `--print`，核對 `promptLength`），取代 `--input-format stream-json`；記錄 agy 1.5.17 與重新取得的 qualification。其他規則不變。 | 調查 subagent 的回報（官方 Headless mode 文件）與 `binding-verification.md` 第 21–22 列；起因是事件 44 中 stream-json 的交付失敗 | acceptor 2026-11-26 在對話中針對 commit `a008311` 回覆原文「接受 a008311」（生效條件 (b)）。本列由主 session 轉錄 |
| m8 | 2026-11-27（接受時立即生效） | `primary_reviewer` 改為 agy 的時點由 2026-12-01 提前到 m8 生效時：O-6（Codex）於 m8 生效時刪除；自此順序為 agy → Claude path（Opus 5.5／`high` → Fable 5.2／`high`）。檔首、第 3.1 節角色表的 `primary_reviewer` 列與 R-PR 列、第 3.3 節的順序段與 O-6 刪除段同步修改。agy 的呼叫形式、binding 證據、qualification（`binding-verification.md` 第 23 列，agy 1.5.18）與其他規則不變。m8 生效前已開始的 Codex 派工依 m3 完成 | acceptor 2026-11-27 指示（原文）「繼續，然後我們提早把codex 轉換成agy」。起因：Codex 以當次 live 證據兩次遇 usage limit（Run 6 事件 32、Run 7 事件 21） | acceptor 2026-11-27 在對話中針對 commit `aba12f7` 回覆原文「接受 aba12f7」（生效條件 (b)）。本列由主 session 轉錄 |
| m9 | 2026-11-27（接受時立即生效） | 第 2.6 節 RB-4 列：記錄開發、Demo 與 E2 的整體額度 US$30 與其執行方式（子額度由 DA 分配、程式上限 80%、跨次累計記於 run record）。第 6 節：並行度由 1 改為 2（只限互不相依、不改同一批檔案的 work items）。檔首同步修改。其他規則不變 | acceptor 2026-11-27 的選項回答（`records/decisions/decision-20261127-acceptor-authorizations.md` D-1、D-2、D-8）；起因：acceptor 原文「先決定授權」 | acceptor 2026-11-27 在對話中針對 commit `2a66139` 回覆原文「接受 2a66139」（生效條件 (b)）。本列由主 session 轉錄 |
| （例外紀錄，不是版本） | 2026-12-05 | **不改變任何規則，Bindings 版本仍為 m9。** 第 3.3 節 qualification 的一次性例外：Run 7 中 agy 在 1.5.19、1.5.22、1.5.23 與第 24 列之前的 1.5.24 完成的 audit（版本改變後未重做 probe），接受為合格的 audit。條件與核對：`binding-verification.md` 的版本盤點（保留的 61 份 log 的 session 層級證據都符合）與第 24 列（1.5.24 的 re-probe 符合）。之後照第 3.3 節「版本改變須重做 probe」執行，派工前比對 `agy --version` | W-OC1-JUDGE 的 C-J1（`records/decisions/decision-20261205-oc1-judgement.md` 第 2 節；run record 事件 440、441） | acceptor 2026-12-05 對 Q-J0 的選項回答「一次性例外 (Recommended)」（`records/decisions/decision-20261127-acceptor-authorizations.md` D-62）；該選項的內容包含「在 Bindings 第 9 節留下紀錄」。本列由主 session 轉錄 |
