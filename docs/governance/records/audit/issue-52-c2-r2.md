# Audit record — Issue #52（E2-6）：A1、A2 的執行與任務說明（R2 closure review，cycle 2）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`，含 §5 DA 決定 GR-1～GR-5／EA-1～EA-3／RN-\*／TI／T1～T8／DD-E2-4／DD-E2-5、§6.0、§6.6、§14 CL-E2-1～CL-E2-16（特別是 CL-E2-11、CL-E2-15、CL-E2-16），以及 **CL-E2-19、CL-E2-20**（commit `e2c4e2f`））→ GitHub Issue #52（body UTF-8 SHA-256 `db292f54a6b6b1da2583fb3227e5f81b6bb99540f6e67550be43d48ced2dcd65`，與 `run-20261127-oc1-run7.md` §4 一致）；並含 DA decision records（`decision-20261120-e1-freeze-preparation.md` §1.2 FM-6、`decision-20261117-high-risk-categories.md` §3～§5 等） |
| 受審 Subject | Worktree `ag52r2`，detached HEAD `7ffcaf35e08a76cfcd997217c44dd62832615697`（`7ffcaf3`）；correction BASE `d18360b`；受審修正 commit **`ffbb3d8`**（`ffbb3d82e0c9635b256d4b8864471e6ec7d0bf90`，僅修改 `experiments/e2/prompts.py` 與 `tests/test_e2_groups.py`）；`12402d7` 僅更新 worklog `docs/governance/records/worklog/issue-52.md`（§13 cycle 2）。前次 R1 受審 commit `cf9b48e`，R1 紀錄 `docs/governance/records/audit/issue-52-c1-r1.md`。介於 `d18360b..7ffcaf3` 之其他 Ticket（E2-8 #54）與紀錄 commit 非本次受審物 |
| Audit 種類 | **R2 closure review，cycle 2**（治理 §4；**不是**全新全面審查，亦**不是** Spec Integration Audit） |
| 角色 | Primary Independent Reviewer（`primary_reviewer`，agy） |
| 高風險類別 | **H-1**（新增付費 API 的呼叫點、端點、額度控制）、**H-2**（送給語言模型的內容與工具輸出）、**H-3**（E2 的提示與設定；`prompts.py` 於 12/5 第一階段凍結） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 87 |
| 日期 | 2026-11-28（`+08:00`） |

---

## 1. Assurance（Bindings 第 5 節）

### (a) Context Independence 四項性質

1. **獨立啟動（Fresh context）**：本審查以 `--new-project` 啟動全新 agy 對話，在獨立 git worktree `ag52r2` 內執行，與 Executor（`a8dda8baf88c91470`）及前次 R1 審查對話無任何共用對話歷史或上下文。
2. **依原始證據獨立判斷**：所有結論均由本審查者直接讀取契約（含 `e2c4e2f` 之 CL-E2-19、CL-E2-20）、`git diff d18360b..ffbb3d8`、`git show 222666a:DESIGN.md`、`experiments/e2/prompts.py`、`tests/test_e2_groups.py`，並親手執行目標測試、`-I` 隔離匯入、FM-6 指紋、私有資料閘門與 10 項獨立突變測試得出，未採信 worklog 宣稱代替查證。
3. **不修改受審物**：除自寫本 audit record（`docs/governance/records/audit/issue-52-c2-r2.md`）外，未修改、stage 或 commit 任何追蹤檔案；獨立突變測試與 pytest `--basetemp` 皆於本審查者自用的 agy scratch 目錄執行，突變暫存複本已於執行後刪除。
4. **角色與派工機制**：依 Bindings m8（`run-20261127-oc1-run7.md` 事件 30 生效），agy 為首選 `primary_reviewer`。本次派工記於 `run-20261127-oc1-run7.md` 事件 87；**本次派工之 binding 證據由派工者於本審查回報後依 Bindings §3.3 (3) 核對並記入 run record，本審查者記為 NOT VERIFIED（見第 5 節）**。

### (b) Model Diversity

- **Executor**：`claude-opus-5-5`／`high`（依據 `run-20261127-oc1-run7.md` 事件 63、75、83、87；agentId `a8dda8baf88c91470`；cycle 2 之 Executor binding 核對由派工者於本派工後記入 run record，非本審查範圍）。
- **Primary Independent Reviewer（本審查）**：agy Gemini 4 Neon (Medium)。
- **判定**：**no model diversity claim**（本次 agy session 之 binding 證據尚待派工者事後核對，於核對完成前不自行宣稱已確立 model diversity）。

---

## 2. 審查範圍與變更核對

本次 R2 closure review 依治理 §4 與派工範圍核對四項：(1) `RS-52-01`（CL-E2-19）與 `R1-52-02`（CL-E2-20）是否於 `ffbb3d8` 依裁決精確解決；(2) AC(1) 與 AC(11) 測試是否更新且有效；(3) 無回歸、無超範圍修改；(4) `R1-52-01` 維持延後（不在本次範圍）。

| 核對項目 | 指令與證據 | 結果 |
| --- | --- | --- |
| HEAD 與 commit 歷史 | `git rev-parse HEAD` → `7ffcaf35e08a76cfcd997217c44dd62832615697`；`git log --oneline -n 15` 確認 `e2c4e2f`（DA 裁決）、`d18360b`（BASE）、`ffbb3d8`（修正）、`12402d7`（worklog） | PASS |
| 修正 commit 檔案清單（E-8） | `git show --name-only ffbb3d8` 恰為 2 檔：`experiments/e2/prompts.py`、`tests/test_e2_groups.py` | PASS |
| Worklog commit 檔案清單 | `git show --name-only 12402d7` 恰為 1 檔：`docs/governance/records/worklog/issue-52.md` | PASS |
| BASE 至 HEAD 整體異動（無超範圍） | `git diff --name-only d18360b..7ffcaf3` 僅含：`experiments/e2/prompts.py`、`tests/test_e2_groups.py`、`docs/governance/records/worklog/issue-52.md`，以及並行 Ticket E2-8（#54）與 run record 之紀錄檔（`issue-54-c1-r1.md`、`issue-54.md`、`run-20261127-oc1-run7.md`）。`src/`、`app/`、`experiments/e1_lite/`、`experiments/freeze/`、`tools.py`、`groups.py`、`transport.py` 及其他已接受之 E2 檔案均無變更 | PASS |
| `prompts.py` SHA-256 核對 | `python -c "import hashlib, pathlib; print(hashlib.sha256(pathlib.Path('experiments/e2/prompts.py').read_bytes()).hexdigest())"` → `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`（與 worklog §13.5 及 run record 事件 87 一致） | PASS |
| 私有資料閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` → `0` | PASS |
| Worktree 乾淨狀態（寫入本紀錄前） | `git status --short` → 無輸出 | PASS |

---

## 3. Closure 逐項核對（RS-52-01、R1-52-02、AC(1)、AC(11)、R1-52-01）

| 項目 | 契約依據 | 原始碼／指令核對證據 | 判定 |
| --- | --- | --- | --- |
| **RS-52-01**（TI 段落邊界） | CL-E2-19（commit `e2c4e2f`）、GR-2、GR-3、E2-6 AC(1) | 完整閱讀 `git diff d18360b..ffbb3d8` 與 `experiments/e2/prompts.py` L61-116，並以獨立腳本比對 `git show 222666a:DESIGN.md` §4.2（L284-338）：<br>• 僅移除恰好 2 則 `（2026-11-26 的現況註記：…）`（`REMOVED_NOTES: 2`）。<br>• `TI_SEGMENTS` 恰為 8 段（`TI_SEGMENTS_COUNT: 8`），`TI_SEGMENTS[0]` 與 `222666a:DESIGN.md` 第 288 行（「符號：」段，前後 L287／L289 為空行）逐字完全一致（`LINE_288_EXACT: True`）。<br>• `TI_SEGMENTS[1..7]` 與 `d18360b` 之 7 段完全一致（`SEG_1_TO_7_UNCHANGED: True`）。<br>• 8 段皆為清理後 §4.2 原文之精確子字串，且出現位置嚴格遞增（`pos`: 208, 509, 1309, 2197, 2221, 2765, 2825, 2961；`STRICTLY_INCREASING_ORDER: True`）。<br>• `TI == "\n\n".join((TASK_SENTENCE,) + TI_SEGMENTS)`（`TI_COMPOSITION_EXACT: True`）。<br>• CL-E2-19 (2) 明列之 11 項不納入段落（「現況（2026-11-26）」、「期限：」、「**計畫狀態（PD-1 定案）。**」、「候選計畫的排序」、「MVP 沒有即時路況來源」、「7. 以上計算全部由油量工具執行」、「不代表官方認定的危險道路」、「方案 A 比原先的範圍嚴格」、「**預報的時段與鄉鎮」、「範圍內的路段取不到預報」、「氣象署警特報屬 Should」）皆存在於 `222666a` §4.2 且全數不存在於 `prompts.TI`（`EXCLUDED_ALL_OK: True`） | **Resolved** |
| **R1-52-02**（`A2_SYSTEM` 列舉資料種類） | CL-E2-20（commit `e2c4e2f`）、CL-E2-16 (2)/(3)、E2-6 AC(11) | 比對 `d18360b` 與 `ffbb3d8` 之 `experiments/e2/prompts.py`（L211-220）：<br>• 原句「這一組可以呼叫這次請求所提供的工具，取得路線、時間、日照、加油站、油量與路況的資料與計算結果。」已逐字替換為「這一組可以呼叫這次請求所提供的工具，取得規劃所需的資料與計算結果。」。<br>• 以程式驗證 `old_A2_SYSTEM.replace(old_sent, new_sent) == new_A2_SYSTEM` 為 `True`（`A2_EXACT_REPLACE: True`）；`A1_SYSTEM`、`EA1_OUTPUT_SCHEMA`、`SYSTEM_SEPARATOR`、`TASK_SENTENCE` 均完全不變（皆 `True`） | **Resolved** |
| **AC(1)** 測試更新與有效性 | E2-6 AC(1) 依 CL-E2-19 | `tests/test_e2_groups.py` L304-412：<br>• `EXPECTED_TI` 加入「符號：」段（L306）。<br>• `test_ac1_each_ti_passage_is_word_for_word_design_md_4_2_at_222666a_without_the_status_notes`（L380-411）更新為檢查 8 段、原文順序、`TI_SEGMENTS[0]` 全文與位置、規則表／規則 2 第 1～6 項索引，以及 11 個排除段落不在 `TI` 中。<br>• 獨立突變 `M01`～`M06` 全數 KILLED（見第 4.4 節） | **Resolved** |
| **AC(11)** 測試更新與有效性 | E2-6 AC(11) 依 CL-E2-16、CL-E2-20 | `tests/test_e2_groups.py` L457-498：<br>• 新增 `A2_TOOL_SENTENCE`（L473）與 `test_ac11_cl_e2_20_a2_system_does_not_list_the_kinds_of_data_the_tools_give`（L477-487），驗證新句恰出現一次、舊列舉句不存在、含「工具」與「取得」之句子不列舉資料種類，以及 `A2_SYSTEM` 第一段其餘文字不變。<br>• 既有 3 個 AC(11) 測試維持通過；獨立突變 `M07`～`M10` 全數 KILLED（見第 4.4 節） | **Resolved** |
| **R1-52-01**（T3 次分鐘捨去測試缺口） | R1 紀錄 §7、派工指示 | 維持延後（不在 cycle 2 修正範圍；`tools.py` 未修改） | **Deferred（out of scope）** |

---

## 4. 獨立執行之檢查與結果

### 4.1 目標測試（前景執行）

依派工工具使用說明（完整 pytest 於 agy shell 會停住，且 `.venv/tmp` 建目錄遇 `PermissionError`），僅於前景執行目標測試並傳入 `-p no:cacheprovider --basetemp=<agy scratch dir>`：

1. `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pytest_r2_1 tests/test_e2_groups.py`
   - 結果：**`133 passed in 5.41s`**（exit 0；比 cycle 1 增加 1 個測試，對應新增之 `test_ac11_cl_e2_20_a2_system_does_not_list_the_kinds_of_data_the_tools_give`）。
2. `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>/pytest_r2_2 tests/test_e2_groups.py`
   - 結果：**`133 passed in 3.21s`**（exit 0；無任何 xfail、xpass、skip）。
3. 靜態掃描 `tests/test_e2_groups.py` 之 `xfail`、`pytest.mark.skip`、`pytest.skip`：
   - 結果：`XFAIL_SKIP_HITS: []`（0 筆）。
4. **完整測試套件（full suite）**：依派工說明未於本 session 執行（NOT RUN by Reviewer，見第 5 節），由派工者於 run record 另行補充。

### 4.2 全新 `-I` 隔離匯入（H-1、AC(9)）

執行指令：
`python -I -c "import sys; sys.path[:0]=['src','experiments/e2']; import prompts, transport, tools, groups; bad=[m for m in sys.modules if any(m==x or m.startswith(x+'.') for x in ('anthropic','httpx','requests','urllib3','http.client','aiohttp'))]; print('BAD_IMPORTS:', bad); print('PROMPTS_TI_LEN:', len(prompts.TI_SEGMENTS))"`

- 結果：`BAD_IMPORTS: []`、`PROMPTS_TI_LEN: 8`（exit 0；無任何 `anthropic` 或 HTTP client 匯入）。

### 4.3 FM-6 凍結不變核對

以 worktree 內 `python` 呼叫 `moto_copilot.contracts.freeze_manifest` 比對 `experiments/freeze/FM-20261120-01.json`：

- `FM6_CODE_MATCH: True`（`count: 16`）
- `FM6_E1_PLAN_MATCH: True`
- `FM6_MANIFEST_VIOLATIONS: []`

### 4.4 獨立突變測試（於 agy scratch 暫存複本執行）

於本審查者 scratch 目錄（`scratch/mut_r2`）建立 `experiments/e2/`、`tests/test_e2_groups.py`、`tests/test_planner_pln5.py`、`tests/fixtures/e2/` 暫存複本（worktree 零改動），以 `pytest -q -x -p no:cacheprovider -k "ac1_ or ac11_"` 驗證基線（`8 passed, 125 deselected in 1.37s`）後，針對 `experiments/e2/prompts.py` 植入 10 項目標突變：

| 突變 ID | 植入缺陷 | 結果與捕捉測試 |
| --- | --- | --- |
| `M01_drop_symbols_seg` | 移除 `TI_SEGMENTS[0]`（「符號：」段） | **KILLED** (`rc=1`, `test_ac1_ti_equals_the_fixed_expected_text`) |
| `M02_swap_symbols_after_rules` | 將「符號：」段移至規則表之後 | **KILLED** (`rc=1`, `test_ac1_ti_equals_the_fixed_expected_text`) |
| `M03_alter_symbols_wording` | 刪除「符號：」段內之「（定義見 §6.1）」 | **KILLED** (`rc=1`, `test_ac1_ti_equals_the_fixed_expected_text`) |
| `M04_add_excluded_deadline` | 插入 CL-E2-19 排除之「期限：」段 | **KILLED** (`rc=1`, `test_ac1_ti_equals_the_fixed_expected_text`) |
| `M05_add_excluded_rule2_item7` | 於規則 2 尾端加入排除之第 7 項 | **KILLED** (`rc=1`, `test_ac1_ti_equals_the_fixed_expected_text`) |
| `M06_add_excluded_rule3_bullet` | 於規則 3 尾端加入排除之「預報的時段與鄉鎮」條列 | **KILLED** (`rc=1`, `test_ac1_ti_equals_the_fixed_expected_text`) |
| `M07_revert_a2_sentence` | 將 `A2_SYSTEM` 還原為舊列舉句 | **KILLED** (`rc=1`, `test_ac11_cl_e2_20_a2_system_does_not_list_the_kinds_of_data_the_tools_give`) |
| `M08_a2_list_weather` | 將 `A2_SYSTEM` 改為「取得規劃與天氣所需的資料與計算結果。」 | **KILLED** (`rc=1`, `test_ac11_cl_e2_20_a2_system_does_not_list_the_kinds_of_data_the_tools_give`) |
| `M09_a2_alter_other_sentence` | 改動 `A2_SYSTEM` 第一段另一句（「只使用」→「優先使用」） | **KILLED** (`rc=1`, `test_ac11_cl_e2_20_a2_system_does_not_list_the_kinds_of_data_the_tools_give`) |
| `M10_a2_add_tool_name` | 於 `A2_SYSTEM` 加入工具名稱 `get_civil_dusk` | **KILLED** (`rc=1`, `test_ac11_no_t1_to_t6_tool_name_appears_in_prompts_py`) |

**10 / 10 突變全數被捕捉（KILLED）**；暫存複本已於結束後刪除。

---

## 5. Findings 與 NOT VERIFIED

### Blocking Findings
- **無（0 件）。**

### Non-blocking Findings（本次 R2 新增）
- **無（0 件）。**（註：R1 之 Low non-blocking `R1-52-01` 依原定 disposition 維持延後，不在 cycle 2 範圍。）

### NOT VERIFIED

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 agy R2 派工（事件 87）之 binding 證據 | 依 Bindings §3.3 (3) 與派工說明，由派工者於本審查回報後核對 session log 並記入 run record；本審查者不自述 binding | Orchestrator（dispatcher） |
| 完整 repository pytest 套件於 `7ffcaf3`／`ffbb3d8` 之執行 | 依派工工具說明（Run 6 事件 35／Run 7 事件 23：完整套件於 agy shell 會停住），本審查者僅於前景執行目標測試 `tests/test_e2_groups.py`（133 passed）；完整套件結果由派工者於獨立 worktree 補充並記入 run record | Orchestrator（dispatcher） |
| 沿用自 R1 之真實 API／Pilot 項目（最壞情況預估對工具定義額外 token 之涵蓋 C-5；真實模型下提示與工具行為 C-6） | 本 Ticket 禁止真實 API 呼叫與網路連線；Pilot（`W-E2-PILOT`）屬 §6.6 排除項目且 BLOCKED（RB-4） | acceptor |

---

Verdict: PASS
