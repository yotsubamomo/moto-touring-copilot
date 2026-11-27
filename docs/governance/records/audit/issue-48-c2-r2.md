# Issue #48 — cycle 2 R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`，commit `a6af290` 之 §4、§5、§6.0、§6.2、§8、§14 CL-E2-1～CL-E2-5，以及 commit `40ebf0b` 追加之 §14 CL-E2-6～CL-E2-8）→ GitHub Issue #48；`decision-20261127-e2-number-consistency-qda.md`、`decision-20261127-e2-obs-nc-qda.md` 與 `decision-20261127-issue48-qda.md`（commit `40ebf0b`，DA 裁決範圍 K-1～K-4）同屬契約 |
| Subject BASE | `4fd29ad` |
| Subject HEAD | detached HEAD `07a19f5`（本 worktree `ag48r2`） |
| 受審修正 commit | `1e3d2c8`（僅修改 `experiments/e2/bank.py`、`tests/test_e2_bank.py`、`tests/fixtures/e2/E2-KEY-v1.json`、`tests/fixtures/e2/E2-PILOT-v1.json`）；`b3a626c` 僅更新 worklog `docs/governance/records/worklog/issue-48.md`（K-4 與 cycle 2 §13）；`07a19f5` 為 Orchestrator 的 run record record-only commit |
| Audit kind | **R2 closure review, cycle 2（不是全新全面審查，也不是 Spec Integration Audit）** |
| Role | `primary_reviewer`（agy，依 Bindings m7 順序，Codex 依 run record 事件 21 至 14:01 前不可用，故改派 agy，見事件 29） |
| 日期 | 2026-11-27 |
| 高風險類別 | **H-3**（E2 題目與標準答案的格式，判定 3.3 第 2 項）、**H-2**（題庫進版控且題目文字將送給語言模型；格式不得容納座標或私有路徑，判定 3.2 第 3、4 項） |
| 派工事件 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 **29**（R1：事件 20～23；DA 裁決：事件 26；cycle 2 修正：事件 27～28） |

## 1. Assurance：independence 與 model diversity 分開陳述

| Independence property | 本次滿足方式與證據邊界 |
| --- | --- |
| Independent context | 本次為以 `--new-project` 啟動的全新 agy 對話，未繼承 Executor 或 cycle 1 R1（事件 22～23）的對話與推理；worklog §13 之主張一律視為待驗證陳述，自行從 git diff、原始碼、測試、合成 fixture 與契約文件形成獨立判斷，未派工任何 subagent |
| Verifiable binding | 依 Bindings m7 順序，Codex 依 run record 事件 21 之 live 證據至 14:01 前不可用，故派工 agy（run record 事件 29）。**本 Reviewer NOT VERIFIED，pending dispatcher**：本次派工之全程實際 model／effort、工具與存取紀錄及本 record 原樣搬移 SHA-256，依 Bindings §3.3 (3) 與派工說明於本 Reviewer return 後由 dispatcher 核對並記入 run record |
| Autonomous access | 在本 worktree 內自行讀取 R1 record、DA 裁決 record、SPEC-E2 §14、worklog、run record、`experiments/e2/bank.py`、`tests/test_e2_bank.py`、git 歷史與完整 diff，並自行執行 pytest、fixture 語義比對、匯入閉包、FM-6 指紋、私有資料閘門、H-2 sentinel 探針與 7 項獨立突變；嚴守私有資料與禁網禁令 |
| Self-written record | 本檔由本 Reviewer 自行以寫檔工具建立；為本 worktree 內唯一新增檔案，未修改、stage 或 commit 任何其他檔案 |

**Model diversity：** Executor 的實際 model 依 run record 事件 28 所載 dispatcher 觀測為 `claude-opus-5-5`／`high`（共 168 則，agentId `a35e72ce94bbb7b61`；本 Reviewer 僅引用已追蹤之 run record，未查驗其外部 transcript）。本 Primary 為 agy（Gemini 4 Neon (Medium) / `gemini-4-neon-medium`），但本次派工之實測 binding 尚待 dispatcher 於 return 後核對，故本 record 陳述：**no model diversity claim**。

## 2. R1 findings、K-1～K-4 與新 AC(9)、AC(10) 逐項關閉核對

| 項目 | 結論 | 核對證據（檔案：行號／指令結果） |
| --- | --- | --- |
| **R1-48-01**／**K-4**（worklog fixture 檔數 14 → 13，不改寫既有 commit） | **RESOLVED** | `git ls-files tests/fixtures/e2` 計數確為 **13** 個檔。`git diff 4fd29ad..b3a626c -- docs/governance/records/worklog/issue-48.md` 顯示第 11、43、168、190、224 行原記「14 個檔」之 5 處皆已更正為「13 個檔」，並於 §13.2 K-4 載明不改寫既有 commit；全文掃描 `worklog/issue-48.md` 已無誤記 fixture 為 14 檔之處 |
| **R1-48-02**／**K-3**（單檔 `bundle_violations` 拒絕 `source_available = true` 且 `events = []`，AC(4)） | **RESOLVED** | `experiments/e2/bank.py:981-984, 1012-1013` 於 `_road_events_violations` 新增 `if source is True and type(events) is list and not events:` 並回報固定訊息 `{label}: an event source needs at least one simulated event (BK-5)`（不重複值）。`tests/test_e2_bank.py:729-735` 新增 `test_ac4_an_event_source_with_no_event_is_refused_by_the_bundle_check`（清空 `DB-02` 的 `events` 驗證拒絕，且 `DB-06` 仍為 `[]`）。獨立突變 **M-C2-7** 被測試抓到（rc=1） |
| **K-1**／**AC(9)**（CL-E2-7 (b)：`rule3_table` 路段必填布林 `partially_unmapped`） | **RESOLVED** | `experiments/e2/bank.py:94-95` 將 `"partially_unmapped"` 加入 `RULE3_SEGMENT_KEYS`（維持封閉鍵集合，缺鍵由 `_keys` 拒絕）；`experiments/e2/bank.py:466-476` 檢查：(1) `type(partial) is not bool` 拒絕非布林（含 `null`、整數、字串、容器）；(2) `partial is True` 且 `towns is None` 時拒絕；(3) `partial is True` 且 `town_null_reason is not None` 時拒絕；`towns` 為空清單或非清單時由既有第 454–455 行拒絕；`towns` 為非空合法鄉鎮清單且 `town_null_reason` 為 `null` 時接受 `true`。與 CL-E2-7 (b) 第 1–2 項逐條相符，未多出改變既有接受行為之額外限制。語義比對 `4fd29ad` 與 `1e3d2c8` 確認 `tests/fixtures/e2/E2-KEY-v1.json`（58 段）與 `tests/fixtures/e2/E2-PILOT-v1.json`（14 段）共 72 段**僅**新增 `"partially_unmapped": false`，無任何其他鍵值變動。`tests/test_e2_bank.py:680-725` 涵蓋 AC(9) 全部情境（含標準答案與 Pilot、`true`＋非空 `towns` 接受、`false`＋`null towns` 接受、fixture 全部 72 段檢查）。獨立突變 **M-C2-1～M-C2-4** 全部被抓到（rc=1） |
| **K-2**／**AC(10)**（CL-E2-8：Profile 兩預設休息欄位不得為 `null`，必為大於 0 整數） | **RESOLVED** | `experiments/e2/bank.py:741-746, 760-762` 移除 `p[name] is not None` 放行條件，要求 `default_break_interval_min` 與 `default_break_duration_min` 皆滿足 `_is_int(p[name]) and p[name] > 0`（`_is_int` 排除 `bool`、`float`、`str`、`None`），訊息固定不重複值。`tests/test_e2_bank.py:930-949` 依 CL-E2-8 將原 `test_bk7_profile_default_breaks_may_be_null` 改寫為 `test_ac10_profile_default_breaks_must_be_integers_above_0_not_null[14]`（兩欄 × `None, 0, -1, 1.5, 15.0, "15", True`，同時驗證單檔與 `everything`）、`test_ac10_profile_with_both_default_breaks_null_is_refused` 與邊界接受測試 `test_ac10_profile_default_breaks_of_1_are_accepted[2]`。獨立突變 **M-C2-5、M-C2-6** 均被抓到（rc=1） |

## 3. 範圍、未越界、回歸、FM-6、H-3／H-2 與匯入閉包核對

- **變更範圍與未越界：**
  - `git diff --name-only 4fd29ad..1e3d2c8` 恰為 4 檔：`experiments/e2/bank.py`、`tests/fixtures/e2/E2-KEY-v1.json`、`tests/fixtures/e2/E2-PILOT-v1.json`、`tests/test_e2_bank.py`。
  - `git diff --name-only 4fd29ad..07a19f5` 僅另含 `docs/governance/records/worklog/issue-48.md`（`b3a626c`）與 `docs/governance/records/run/run-20261127-oc1-run7.md`（`07a19f5`）。
  - DA 排除項目確認未動：完整閱讀 `git diff 4fd29ad..1e3d2c8 -- experiments/e2/bank.py` 確認 `_exact` 的 `Fraction(value)` 未改、`_confirmation_violations`（CL-E2-6，屬 E2-4／E2-3）未改；R1 判 within contract 的 C-4、C-5、C-7、C-9 未被變動亦未重啟。
  - 保護路徑未修改：`git diff --exit-code 4fd29ad..07a19f5 -- src app experiments/e1_lite experiments/freeze experiments/e2/ANALYSIS_PLAN.md tests/test_e2_analysis_plan.py pyproject.toml .gitignore DESIGN.md README.md CLAUDE.md AGENTS.md .claude` 回傳 exit 0。
  - 換行格式：`git ls-files --eol` 確認 4 個修正檔皆為 `i/lf w/lf`。
  - 檔案雜湊（`HEAD`）：`experiments/e2/bank.py` `8fd7605a9bc1d76e5eaa9ddb710762c66bf883dafcad20a3c3d30dde0ef8871f`、`tests/test_e2_bank.py` `a12a14b72ade44d3410b10a99734913462d9e8f3f1b78f55293c44824fd4a663`、`docs/governance/records/worklog/issue-48.md` `d4c9fd457b0fe2da8679f8960e959ff8ba5a0bf51346dbcf5bc8f5d999292917`，與 worklog §13.6 及 run record 事件 28 相符。
- **FM-6 與 E1 凍結：** `code_fingerprint` 16 檔與 `FM-20261120-01.json` 完全一致，`manifest_violations` 為 `[]`，`E1-AP-v1` 規則 T 雜湊相符，`FM-20261120-01.json` 規則 T 雜湊維持 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`。
- **H-2 與 H-3 維持成立：**
  - 新增欄位 `partially_unmapped` 為布林，無法容納座標或路徑；fixture 僅於 72 段新增 `false`，未引入新座標、地名或路徑。
  - 新增之違反訊息（`bank.py:470, 473, 475-476, 762, 1013`）皆為固定文字與欄位路徑，不重複輸入值；H-2 sentinel 探針於 `default_break_interval_min` 與 `partially_unmapped` 植入 `SENTINEL_0.1234_0.5678`，0 則訊息重複該值。
  - 私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數 **0**。
  - H-3：無 E2 結果宣稱、無保留行程路徑、格式仍不取代 OR-4／OR-5 判定。
- **匯入閉包不變：** AST 匯入集合仍恰為 10 個模組（標準函式庫與 `moto_copilot.contracts`）；隔離 `python -I` 載入後 `sys.modules` 僅含 `moto_copilot` 與 `moto_copilot.contracts.*`，無產品模組、無 `anthropic`。

## 4. Findings

**無新發現之 blocking 或 non-blocking finding（0 blocking，0 non-blocking）。** R1-48-01（K-4）與 R1-48-02（K-3）皆已解決並關閉；K-1（AC(9)）與 K-2（AC(10)）完整符合 CL-E2-7 (b) 與 CL-E2-8，無回歸。

## 5. 自行執行的檢查、指令與結果

- **環境備註（pytest 暫存目錄）：** 依派工 tool-use notes（agy Windows sandbox 對 `.venv/tmp` 呼叫 `os.mkdir` 會遭遇 `PermissionError`），未覆寫 `PYTEST_DEBUG_TEMPROOT`，改以 `-p no:cacheprovider --basetemp=<agy scratch 目錄>` 執行目標測試檔，使全部 647 項測試於本 worktree 內完整通過且未在 worktree 留下暫存檔。依同一 notes，**未執行完整 pytest 套件**（記於 §6）。

| 檢查項目 | 指令／方式 | 實際結果 |
| --- | --- | --- |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pt1 tests/test_e2_bank.py` | **`647 passed in 8.90s`**，exit 0（614 → 647，淨增 33） |
| 目標測試（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>/pt2 tests/test_e2_bank.py` | **`647 passed in 7.98s`**，exit 0；無 failed／error／skipped／xfailed／xpassed |
| xfail／skip 掃描 | Python regex 掃描 `tests/test_e2_bank.py` 的 `skip\|xfail` | `bank_skip_xfail_hits: []` |
| 差異與保護路徑 | `git log --oneline 4fd29ad..07a19f5`、`git diff --name-only 4fd29ad..1e3d2c8`、`git diff 4fd29ad..1e3d2c8 -- experiments/e2/bank.py`、`git diff --exit-code 4fd29ad..07a19f5 -- <保護路徑>` | 僅 4 檔變更於 `1e3d2c8`；保護路徑 `PROTECTED_EXIT=0`；全為 `i/lf w/lf` |
| Fixture 語義比對 | Python 比較 `4fd29ad` 與 `1e3d2c8` 之 `E2-KEY-v1.json`、`E2-PILOT-v1.json` | 僅 58 + 14 = **72** 個 segment 新增 `"partially_unmapped": false`，其餘完全一致 |
| 私有資料閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` | **`0`** |
| AST 與隔離匯入閉包 | Python `ast.parse` ＋ `python -I` 載入 `experiments/e2/bank.py` | AST 恰 10 模組；`sys.modules` 僅 `['moto_copilot', 'moto_copilot.contracts', 'moto_copilot.contracts.freeze_manifest', 'moto_copilot.contracts.schemas', 'moto_copilot.contracts.validate']` |
| FM-6 與 E1 凍結 | `code_fingerprint`、`manifest_violations`、`rule_t_file_sha256` | `fm6_match: True`（16 檔）、`manifest_violations: []`、`e1_plan_match: True`、`fm_sha256: 5fe7160c…829c` |
| H-2 sentinel 探針 | 於記憶體中將 `SENTINEL_0.1234_0.5678` 填入 `default_break_interval_min` 與 `partially_unmapped` 呼叫驗證函式 | `sentinel_echo_probe: PASS (0 echoes)` |
| 獨立突變測試（M-C2-1～M-C2-7） | 於 agy scratch 暫存目錄複製 `bank.py` 與 `test_e2_bank.py`，逐一停用 7 項新增檢查並執行 `pytest -c pyproject.toml -q -x`（worktree 未改動） | **7／7 全部被抓到（rc=1）**：M-C2-1（移除 `partially_unmapped` 鍵）、M-C2-2（停用布林檢查）、M-C2-3（放行 `true`＋`towns: null`）、M-C2-4（放行 `true`＋`town_null_reason` 非 `null`）、M-C2-5（預設休息恢復允許 `null`）、M-C2-6（預設休息允許 `0`）、M-C2-7（停用 `source_available=true` 且 `events=[]` 檢查） |

## 6. NOT VERIFIED／NOT RUN 項目與 required authority

| 項目 | 狀態、原因與 required authority |
| --- | --- |
| 本次 Reviewer（agy）之 binding、全程實際 model／effort、存取紀錄及 record 原樣搬移 | **NOT VERIFIED by Reviewer，pending dispatcher**。證據位於本 worktree 之外，依 Bindings §3.3 (3) 與派工說明由 **dispatcher（Orchestrator）** 於 return 後核對並記入 run record |
| 完整 pytest 套件（E-1、E-5 全套回歸） | **NOT RUN by Reviewer**。依派工 tool-use notes（Run 6 事件 35 觀測完整套件於 agy shell 會停住），本次僅執行目標測試 `tests/test_e2_bank.py`（兩輪各 `647 passed`）；完整套件結果由 **dispatcher（Orchestrator）** 於全新 worktree 另行執行並附於 run record |
| GitHub Issue #48 線上狀態 | **NOT VERIFIED**（派工禁止網路；內文雜湊已於 R1 離線驗證）。如需線上核對由 **Orchestrator** 處理 |
| 私有騎乘資料、保留行程、正式題庫內容與正式 E2 凍結／執行 | **NOT VERIFIED／NOT RUN**（不屬 #48，且無私有資料或支出授權）；required authority ＝ **acceptor（RB-4、RB-7、OC-1 §4.2）** |

Verdict: PASS
