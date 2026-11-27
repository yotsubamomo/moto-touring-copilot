# Worklog — W-PLN-LIVE-RUN：W-PLN-LIVE-1 第一次真實 API 執行（技術檢查）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-PLN-LIVE-RUN（`docs/governance/records/decisions/decision-20261128-w-pln-live.md` 第 4 節 R0～R3；第 5 節子額度；第 11 節 CL-LIVE-1、CL-LIVE-2） |
| Lane | Lightweight（record 第 2 節） |
| 高風險類別 | **H-1**、**H-3**（record 第 4 節）→ independent audit **必要**；audit 由派工者依 Bindings 第 3.7 節派工，不是本 Executor 的步驟 |
| 狀態 | **執行完成（R1 一次，exit 0）；independent audit 未開始** |
| 授權 | acceptor 的 **D-12**（`decision-20261127-acceptor-authorizations.md` 第 5 節）：子額度 US$3.00；`.env` 中 C3 用過的金鑰，只以 `ANTHROPIC_API_KEY` 讀取；網路只到 `api.anthropic.com`；報告進 git |
| 起點 | branch `oc1-run7-e2`，HEAD `57b6d99`（run record `run-20261127-oc1-run7.md` 事件 121 的派工）。開始時 `git status --short` 是未追蹤的 `docs/review/ui-delta-review-20261120.zip` 與 SRC-3 Executor 的 `src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py`、`tests/fixtures/sources/`；都不是本 work item 的檔，沒有觸及、沒有 stage |
| Subject | 報告 `experiments/pln_live/results/live-20261128-01.json` 與本 worklog，同一個本機 commit |
| 日期 | 2026-11-28（`+08:00`） |

## 1. Contract reference

- **契約**：`decision-20261128-w-pln-live.md`（v1）全文，特別是第 2 節（描述性的技術檢查：不是 E2 的結果、不是 AB-1／AB-9、不是產品的驗證）、第 4 節（R0～R3、網路、停止條件）、第 5 節（子額度、每次程式上限 min（2.40，3.00 − 已累計））、第 11 節（CL-LIVE-1 透傳記錄器、CL-LIVE-2 預設回覆）。
- **工具**：`experiments/pln_live/live_check.py`，PREP 的 independent audit `audit/20261128-pln-live-prep-c1-r1.md`、`-c1-r2.md` 皆 PASS。本 work item 沒有修改工具或任何程式碼。
- **派工**：run record 事件 121（Orchestrator 以 `gov-executor` 派工）。

## 2. Executing role and binding reference

- 角色：`executor`，以 `gov-executor` subagent 派工，fresh context。本 session 的 system prompt 標示 model 為 `claude-opus-5-5`；effort 不能由本 Executor 自行觀測。binding 由派工者依 Bindings 第 3.6 節核對，本節不是派工者的核對。
- Bounded assignments：沒有使用。

## 3. Work performed

### 3.1 R0（Orchestrator 已計算）

W-PLN-LIVE-1 已累計的估計支出 S = US$0.00 → `--cap-usd` = min（2.40，3.00 − 0）= **2.40**。

### 3.2 執行前的檢查（不送出任何請求）

- 讀過工具的 docstring 與 argparse：`--out` 的資料夾由工具在寫報告時自行建立（`_write` 中 `path.parent.mkdir(parents=True, exist_ok=True)`），呼叫者不需要建立；`check_out` 對尚不存在的資料夾下的新檔可以通過。因此沒有手動建立 `experiments/pln_live/results/`。
- 本 shell 的環境有設定 `ANTHROPIC_BASE_URL`。以產品的 `transport._endpoint_allowed()` 只取是或否（不印出值）：`True`，即該值是官方端點或等效，不會造成 `not_configured`，網路仍只到 `api.anthropic.com`。
- 環境沒有非空的 `ANTHROPIC_API_KEY`（只取是或否）→ 工具會依其已審查的方式只從 `.env` 讀這一個變數，即 D-12 指定的金鑰。本 Executor 沒有讀、開啟、列出或搜尋 `.env`。
- `.git/index.lock` 不存在。

### 3.3 R1：執行一次，不重試

在 repo 根目錄、Git Bash 中執行（為避免前景 timeout 中斷執行，以 harness 的背景模式執行單一行程，並等待完成通知；只啟動一次）：

```
PYTHONPATH="src;app" .venv/Scripts/python.exe experiments/pln_live/live_check.py --cap-usd 2.40 --authorization-ref docs/governance/records/decisions/decision-20261128-w-pln-live.md --out experiments/pln_live/results/live-20261128-01.json
```

- **Exit code：0**
- **標準輸出（全文）**：

```
cases run: 17 of 17
outcome BreakBlocked: 1
outcome FormBlocked: 1
outcome PlanOutcome: 14
outcome PreparationFailed: 1
calls: 28 (cost unknown, counted as the worst case: 0)
estimated cost (an estimate, not a bill): US$0.205356
```

- **標準錯誤**：空。
- 報告的 `started_at` `2026-11-28T03:59:05.668670+08:00`、`finished_at` `2026-11-28T04:00:13.495972+08:00`；`interrupted = false`。

### 3.4 報告

- 路徑：`experiments/pln_live/results/live-20261128-01.json`
- **SHA-256：`9b0dd22e171097ab711e13a202e4834ad3e5f25a48ebc9d4f45ef66af4c9aba1`**
- `title` 是「W-PLN-LIVE-1 技術檢查（不是 E2 的結果，也不是產品的驗證）」；`kind = technical_check`、`is_e2_result = false`、`is_product_validation = false`；`request` 是 `https://api.anthropic.com`、`claude-sonnet-5-5`、`max_tokens` 4096、effort `medium`（LM-1）；`cap_usd` 2.4。報告沒有被修改。

### 3.5 逐案例摘要（只轉錄報告的欄位）

`outcome_counts`：`PlanOutcome` 14、`BreakBlocked` 1、`FormBlocked` 1、`PreparationFailed` 1（合計 17）。

| 案例 | outcome | result_kind | 步驟狀態 | 規則 5 | 追問與套用的回覆 | 呼叫 | 估計 US$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| feasible-attached | PlanOutcome | plan | understand ok、explain ok | attached；template／planner／final_output 皆 PASS | — | 2 | 0.010948 |
| conditional-rejected | PlanOutcome | plan | understand ok、explain ok | attached；三次皆 PASS | — | 2 | 0.011220 |
| round-trip-break-direction | PlanOutcome | plan | understand ok、replan ok、explain ok | attached；三次皆 PASS | 1 題（`other`）；作答第 0 題「回程」，來源 DM-4 (3) | 3 | 0.030690 |
| one-round-several-questions | PlanOutcome | route_error | understand ok | — | 沒有追問 | 1 | 0.007532 |
| replan-found | PlanOutcome | plan | understand ok、replan ok、explain ok | attached；三次皆 PASS | — | 3 | 0.028316 |
| replan-infeasible | PlanOutcome | plan | understand ok、replan ok、explain ok | attached；三次皆 PASS | — | 3 | 0.029156 |
| not-in-gazetteer | PlanOutcome | route_error | understand ok | — | — | 1 | 0.007040 |
| snapshot-missing | PlanOutcome | route_error | understand ok | — | — | 1 | 0.007152 |
| evaluation-failed | PlanOutcome | evaluation_failed | understand ok | — | — | 1 | 0.007152 |
| preparation-failed | PreparationFailed | — | understand ok | — | — | 1 | 0.007152 |
| planner-unavailable | PlanOutcome | plan | understand ok、explain ok | attached；三次皆 PASS | — | 2 | 0.011238 |
| refuel-unsupported | PlanOutcome | route_error | understand ok | — | — | 1 | 0.007350 |
| break-blocked | BreakBlocked | — | understand ok | — | 1 題（`other`）；`answered = true`、空的回覆（DM-4 (13) 的方向題不回答），`applied_answers` 為空 | 1 | 0.007670 |
| form-blocked | FormBlocked（`free_text_blocked`） | — | 沒有呼叫 | — | — | 0 | 0 |
| target-gpx | PlanOutcome | plan | understand ok、explain ok | attached；三次皆 PASS | — | 2 | 0.010394 |
| coverage-zero | PlanOutcome | plan | understand ok、explain ok | attached；三次皆 PASS | — | 2 | 0.010978 |
| default-margin | PlanOutcome | plan | understand ok、explain ok | attached；三次皆 PASS | — | 2 | 0.011368 |

- 28 次呼叫的回覆狀態全部是 `ok`：沒有 `invalid_output`、`refusal`、`truncated`、`unexpected_stop`、`api_error`、`budget`、`model_mismatch`、`not_configured`，也沒有 `error`（程式錯誤）。
- 有規則 5 紀錄的 9 個案例，`planner_text_status` 都是 `attached`，三次嘗試都是 PASS。
- 這些是這一次執行中回覆的狀態，不代表語言模型在其他輸入或其他時間的行為。

### 3.6 與示範入口腳本化結果的差異（描述，不是判定）

以 `tests/test_app_backend.py` 第 506～526 行 `ITEMS` 中示範入口（腳本化 transport）的預期對照，下列案例的結果不同。報告依設計不含提示與回覆文字，所以**原因 NOT VERIFIED**：

| 案例 | 示範入口（腳本化） | 本次（真實 API） | 說明 |
| --- | --- | --- | --- |
| conditional-rejected | planner_text_status `rejected` | `attached` | 腳本的說明文字是刻意設計成被規則 5 拒絕的；真實模型的說明通過規則 5，差異可預期 |
| planner-unavailable | `PlannerUnavailable`（腳本化的 `refusal`） | `PlanOutcome` plan | 腳本刻意拒絕；真實模型沒有拒絕，差異可預期 |
| replan-infeasible | `infeasible`（兩次 replan 後 `max_replans`） | plan（一次 replan） | 取決於模型選擇的 replan 動作；描述性 |
| one-round-several-questions | 追問（起點、行程型態、休息地點）→ plan | 沒有追問，`route_error` | 腳本的 UNDERSTAND 把 `origin`、`trip_type` 留為 null 以觸發追問；真實模型的 UNDERSTAND 沒有產生追問，之後路線解析失敗。可能是模型填入了文字中沒有明確寫出的欄位，未證實 |
| refuel-unsupported | `RefuelUnsupported` | `PlanOutcome` route_error | 腳本的 UNDERSTAND 抽出 `refuel_requests`；真實模型的結果走到路線解析失敗。原因未證實 |

後兩項可能與產品提示（`planner/llm/prompts.py`）的 UNDERSTAND 行為有關，也可能與示範的合成輸入有關；本 Executor 沒有修改任何提示，列為 Design Authority 的 concern（第 6 節）。

### 3.7 R2：估計費用

- 報告 `usage`：`calls` 28、`input_tokens` 76338、`output_tokens` 5268、`unknown_cost_calls` 0、**`estimated_usd` 0.205356**、`stopped` false、`in_flight` 0；`usage_note`「估計，不是帳單」。
- 本次的估計支出 **US$0.205356**（估計，不是帳單；實際帳單由 acceptor 在 Console 確認）。由 Orchestrator 加到 run record 的累計；本 Executor 沒有修改 run record。

### 3.8 金鑰樣式掃描

**寫法說明**：本 worklog 不再逐字寫出金鑰樣式本身，以免掃描比對到說明文字。下文的「金鑰樣式」指字串 `sk-ant` 之後緊接一個 ASCII 連字號（hyphen）；掃描指令是對這個字串的 `grep -c`。第 9 節記錄這項改寫的原因。

以 `grep -c` 掃描金鑰樣式的結果（事件 121 的 commit `ebd83df` 之時）：

- 報告 `experiments/pln_live/results/live-20261128-01.json`：0 筆。
- R1 的標準輸出與標準錯誤紀錄（scratchpad 中的兩個檔）：各 0 筆。
- 本 worklog（`ebd83df` 中的版本）：**3 筆**，在第 115、117、135 行。三筆都是金鑰樣式自己的名稱，以文字寫在掃描的說明中（反引號內）；金鑰樣式之後緊接任何金鑰字元（`[A-Za-z0-9_]`）的比對是 0 筆。沒有金鑰外洩；錯的是當時本節寫的「全部 0 筆」。Orchestrator 另自行核對，兩個檔都沒有金鑰樣式之後接 8 個以上金鑰字元的字串（事件 122）。
- 修正後的本 worklog 的掃描結果見第 9 節。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 不手動建立 `experiments/pln_live/results/` | 工具的 `_write` 自行建立資料夾；派工要求只有在契約或工具說明要求時才建立 |
| D-2 | 以背景模式執行單一行程並等待完成 | 前景模式的 timeout 會中斷執行（`interrupted`），違反「一次、不重試」的意圖；只啟動一次 |
| D-3 | 執行前只以是或否檢查 `ANTHROPIC_BASE_URL` 與環境中是否已有 `ANTHROPIC_API_KEY` | 確認網路只到官方端點，且使用的是 D-12 指定的 `.env` 金鑰；沒有印出任何值 |

## 5. Verification

| 檢查 | 結果 |
| --- | --- |
| exit code | 0 |
| `cases_run` | 17 of 17；`interrupted = false` |
| 報告標題與旗標 | 技術檢查；`is_e2_result = false`、`is_product_validation = false` |
| 帳本 | `in_flight` 0、`stopped` false、`unknown_cost_calls` 0；估計 US$0.205356 ≤ 上限 2.40 |
| 金鑰樣式掃描（第 3.8 節） | 報告、stdout、stderr 各 0 筆；`ebd83df` 中的 worklog 3 筆，全部是樣式名稱的文字，樣式之後接金鑰字元 0 筆；修正後的 worklog 見第 9 節 |
| 工具與程式碼 | 沒有修改；`git status` 只新增報告與本 worklog |

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | `one-round-several-questions`：真實模型的 UNDERSTAND 沒有產生追問（腳本化預期會追問起點、行程型態與休息地點），結果是 `route_error`。若原因是 UNDERSTAND 填入了文字中沒有的欄位，可能需要在 12/5 第一階段凍結之前檢查 UNDERSTAND 提示。原因 NOT VERIFIED（報告不含回覆文字） | **Design Authority**（提示，12/5 之前） |
| C-2 | `refuel-unsupported`：真實模型的結果是 `route_error`，不是 `RefuelUnsupported`；可能是加油地點的抽取或路線欄位的填寫與腳本不同。原因 NOT VERIFIED | **Design Authority**（提示，12/5 之前） |
| C-3 | 報告依設計不含回覆文字，C-1、C-2 的原因無法由本報告判定；若 DA 需要原因，需要另一個 work item 與授權 | Design Authority |
| C-4 | `replan-infeasible`、`planner-unavailable`、`conditional-rejected` 與腳本化結果不同，屬可預期的描述性差異，不是缺陷判定 | Reviewer 知悉 |

## 7. Remaining work

- Independent audit（H-1、H-3；派工者依 Bindings 第 3.7 節）。
- Orchestrator 把 US$0.205356 加到 run record 的 W-PLN-LIVE-1 累計（R2）。
- DA 判定 C-1、C-2 是否需要修改提示的 work item（12/5 之前）。

## 8. 存取

沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有執行 `live_check.py` 以外的 `experiments/` 腳本；`live_check.py` 只執行一次；除了該程式送往 `api.anthropic.com` 的請求之外沒有網路；沒有 GitHub 寫入、沒有 push。

## 9. 程序錯誤與紀錄修正（run record 事件 122）

- **錯誤**：派工要求 commit 之前掃描金鑰樣式，有任何比對就停止、不 commit。本 Executor 把掃描與 `git add`／`git commit` 放在同一個指令中執行，commit 沒有以掃描的結果為條件，所以在本 worklog 有 3 筆比對時仍然 commit（`ebd83df`），而且本 worklog 當時寫的「全部 0 筆」不正確。3 筆都是樣式名稱的文字，沒有金鑰外洩（第 3.8 節）。這是本 Executor 的程序錯誤，已在回報中說明。
- **修正**：依 Orchestrator 事件 122（HEAD `3bea652`）的指示，以一個只改本 worklog 的紀錄修正 commit：第 3.8 節與第 5 節改寫為實際的結果；本 worklog 不再逐字寫出金鑰樣式（改以文字描述：`sk-ant` 之後緊接一個 ASCII 連字號）；新增本節。報告維持 `ebd83df` 的內容，沒有修改；沒有網路，沒有再次執行 `live_check.py`。
- **修正後的掃描（commit 之前執行，掃描通過才 commit）**：對修正後的本 worklog 以 `grep -c` 掃描金鑰樣式：**0 筆**。

**Status**：完成（R1 一次，exit 0，估計 US$0.205356）；independent audit 未開始。
