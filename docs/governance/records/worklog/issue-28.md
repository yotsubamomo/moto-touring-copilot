# Worklog — Issue #28（SPEC-CON CON-1）固定表、固定文字與顯示格式（`src/moto_copilot/plan/tables.py`、`texts.py`、`display.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #28（SPEC-CON CON-1），OC-1 第四個 Formal run `run-20261120-oc1-run4` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(7) 都有測試證據（第 7 節 E-2），full pytest `5039 passed`。Concerns 都不阻擋（第 8 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run4-pln`；Ticket BASE `5edf511`（派工內容所述的 HEAD；run BASE 是 `7b8d2d5`）；實作 commit `9061fc0`。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-20 |

## 1. Contract reference

- **Ticket**：Issue #28 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue4-con-1-body.md`）以 `sha256sum` 重算為 `abe8a999098fa9a5aadc1aa72dfb513a4b8ee5e6e626206e8595c9d9d32189ba`，等於派工內容與 run record 第 4 節的值；內文的第 6.0、6.1 節與 `derivation-spec-con.md` 的同名節相同（Issue 引用 commit `284e33b`）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-CON v1（`docs/governance/records/decisions/derivation-spec-con.md`，commit `284e33b`）全文，特別是第 4.1 節 RV-\*、第 4.2 節 DD-CON-1～3、第 4.3 節 TB-1～TB-7、第 4.4 節 TX-\*、第 4.5 節 DF-1～DF-7、第 6.0 節（禁令、FM-6、E-1～E-7）、第 6.1 節（範圍、AC(1)～(7)、排除、高風險類別 H-3、H-4）、第 7、8 節。
- **引用的上位文字**：SPEC-001 §5.1、§5.2、§5.3、§5.5、§6（逐字的來源）；`derivation-spec-val.md` 第 4.3 節 TX-REASON-\*；`ui0_decision_table.md` U-5；DESIGN §4.2（期限的兩個名稱）。
- **共用部分**：`derivation-spec-pln.md` 第 3 節（boundary）、第 4.10 節（FM-6：不修改 16 個檔，不在 `ingest/`、`pace/`、`experiments/e1_lite/` 新增 `.py`）、第 12 節。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節；Implementation Profile default-v2 §3～§5、§9；治理本文 §3.5、§3.7、§3.8。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261120-oc1-run4`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1；definition frontmatter `model: claude-opus-5-5`、`effort: high`）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a5055afc15f0c91a7.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: CON-1 (#28)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- Executor 自行觀測：agentId `a5055afc15f0c91a7`，實作 commit 之前的觀測：assistant 訊息 (`claude-opus-5-5`, `high`) 82 則，集合有 1 個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. 範圍與排除

- **範圍（Ticket 6.1）**：新增 `src/moto_copilot/plan/__init__.py`、`tables.py`（TB-1～TB-7）、`texts.py`（第 4.4 節全部，含 SPEC-VAL 4.3 的 TX-REASON-\*）、`display.py`（DF-1～DF-7）；DD-CON-1～3。新測試檔 `tests/test_plan_con1.py`；本 worklog。
- **排除（Ticket 6.1，未做）**：Schema 與交叉檢查（CON-2：`schema.py`、`validate.py`）；規則的判定與 `reason` 的填值（SPEC-VAL）；文字的選用與組成（SPEC-PLN、G-APP）；WeatherSegment、`R3_AREA_UNMAPPED`、`EV-AREA`（W-CON-WX）；規則 3 的 `reason` 模板（W-VAL-R3）。
- **沒有修改**任何既有檔案；第 6.0 節「不得修改」的路徑與 FM-6 的 16 個檔都沒有變更（E-5）。

## 4. Work performed

1. 讀第 1 節列出的契約與治理文件；以 `sha256sum` 核對 Issue 內文。
2. 讀既有的程式慣例：`contracts/schemas.py` 的常數與樣式寫法（`$(?!\n)`）、`validator/` 與 `tests/test_rule3.py` 的匯入限制檢查。
3. 實作 `plan/tables.py`、`texts.py`、`display.py`、`__init__.py`（第 5 節的決定）。
4. 寫 `tests/test_plan_con1.py`（90 個測試）：逐字比對以讀取原文件並依章節標題與表格列抽出（不依行號）；AST 與 fresh interpreter 的匯入檢查；DF 的正常與失敗案例；E-7 用語掃描。
5. 暫時性的 mutation checks（28 項，全部被測試抓到；第 7 節）。每一項都以原始位元組還原，還原後以 `sha256sum -c` 核對四個 `plan/*.py` 都與 mutation 前相同。
6. Full pytest（`5039 passed`）；commit `9061fc0`（只在本機，沒有 push）；本 worklog。

## 5. Decisions and assumptions

都在 accepted contract 內的 HOW；沒有改變 requirement、AC、invariant 或 gate。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | CON-1 的三個模組只匯入標準函式庫（`re`、`math`、`datetime`、`decimal`、`fractions`、`types`、`typing`）與 `plan` 自己；沒有匯入 `contracts.schemas`（不需要）。TB-6 的鍵與 `contracts.schemas.TRIP_TYPES`、`CATEGORIES` 相同，由測試核對 | DD-CON-1 允許而不要求 |
| D-2 | 表一律唯讀：`MappingProxyType`、`frozenset`、`NamedTuple`（`ReasonCode(rule_id, result, reason_classes)`）。執行時改表會拋出例外 | H-4：原因代碼與指引的語義不能在執行時被改動 |
| D-3 | `rule_id` 是 `int`（SPEC-001 4.6）。`guidance` 拒絕 `bool`（Python 中 `True == 1`，否則 `guidance(True, …)` 會拿到規則 1 的指引）與非 `int`／非 `str`：`TypeError`；表外的組合：`ValueError` | TB-3「查不到是錯誤」；fail closed |
| D-4 | `GUIDANCE` 含 `(3, "NO_SOURCE")`：5.3 的規則 3 列寫了 `NO_SOURCE`，AC(3) 寫「5.3 的每一個 (規則, 原因分類)」。TB-2 不含 `R3_AREA_UNMAPPED`，所以目前沒有任何原因代碼會用到這一組（測試記錄了 11 組中這一組不可達）。見 C-1 | AC(3) 的字面 |
| D-5 | `EVIDENCE_ID_PATTERN = r"^EV-[A-Z0-9-]+$(?!\n)"`：在 TB-5 的樣式後加 `(?!\n)`，使 Python 的 `$` 不接受結尾換行，與 SC-1 及 `contracts/schemas.py` 的寫法一致（JSON Schema 的 ECMA 語義本來就不接受）。測試確認 `EV-ETA\n` 被拒 | TB-5；SC-1 的同類寫法 |
| D-6 | 5.5 的佔位符 `{`x`}` 在常數中寫成 `{x}`（`str.format` 的欄位名稱）。路線錯誤的 `actions` 存成表格原文的一個字串（放進 `list` 的方式屬 SPEC-PLN AS-8）；`target_gpx_not_round_trip` 的兩則以 AS-8 的 case 名稱 `end_not_at_start`、`turnaround_unconfirmed` 為鍵 | 4.4(a)；AS-8 |
| D-7 | 5.5「騎士明確要求的休息」表有 6 列（4 則模板＋2 列選項）；4.4(a) 寫「五則」。全部實作：4 則模板與 4 個固定選項字串（「折返點」「不安排這段休息」「去程」「回程」）；途經點的名稱是執行時的值，不是常數。見 C-2 | 「第 4.4 節全部」「5.5 的每一則文字」 |
| D-8 | TX-REASON：`R1_ETA_UNKNOWN` 與 `R2_ETA_UNKNOWN` 共用一則；`R2_FUEL_OK` 沒有計畫加油站的變體依原文的說明導出（去掉「，計畫加油站…」改以「。」結尾）；`{missing}` 的三個值、ETA 未知細節的片段與分隔字元「；」都是常數；組成屬 SPEC-VAL／SPEC-PLN | SPEC-VAL 4.3 |
| D-9 | TX-CPLABEL 是規則，不只是文字：實作為 `checkpoint_label(name, kind, checkpoint_id)`，另有常數 `TX_CPLABEL_FUEL_STATION_SUFFIX = "（{checkpoint_id}）"`。`name` 不是 `None` 時原樣回傳（不檢查是否為空字串；Schema 屬 CON-2）；種類不在 TB-6 是 `ValueError` | 4.4(b) TX-CPLABEL |
| D-10 | `CONFLICT_FIELD_LABELS`：TX-CONFLICT 的五個標籤依序對到 SPEC-001 4.1 ConflictNotice `field` enum 去掉 `target_gpx_ref` 後的順序（`trip_type`、`plan_date`、`earliest_departure`、`latest_arrival`、`start_fuel_pct`）；「期限」即 `latest_arrival`（4.1 第 103 行） | 4.4(b) TX-CONFLICT；SPEC-001 4.1 |
| D-11 | DF 的數值輸入只接受 `int`、`float`（不含 `bool`）；其他型別 `TypeError`，NaN／±inf `ValueError`。DF-2 以 `Fraction` 取精確的 ⌊seconds ÷ 60⌋（避免浮點商被捨入成整數）；DF-3～DF-6 以 `Decimal(str(value))` 與 `ROUND_HALF_UP`；超出 `Decimal` 精度的值轉成 `ValueError` | DF-2～DF-6；「非有限的數、`bool` 與不是數的值都是錯誤」 |
| D-12 | DF-1：字串必須符合 SC-1（只接受 `+08:00`），再以 `datetime.fromisoformat` 確認是真實的日期時間；`datetime` 可以是任何時區，換成 `+08:00`；沒有時區是 `ValueError`。秒以下以 `strftime("%H:%M")` 捨去 | DF-1 |
| D-13 | DF-7：接受 `date` 與符合 SC-1 日期樣式且是真實日期的字串；`datetime` 是 `TypeError`（哪一天取決於時區，DF-7 沒有寫）。見 C-3 | fail closed，不補語義 |
| D-14 | SC-1 的兩個樣式寫在 `display.py`（`DATETIME_PATTERN`、`DATE_PATTERN`），因為 DF-1、DF-7 需要；CON-2 是否重用由 CON-2 決定 | DF-1 引用 SC-1 |
| D-15 | DF-3～DF-6 對負數沒有規定：不拒絕，依 `Decimal` 的 half up（遠離 0）；`-0.4` 會得到 `"-0"`。見 C-4 | 規格沒有寫，不自行補上 |
| D-16 | 錯誤訊息只寫函式、表或規則名稱，不含輸入值；`raise … from None` 不保留含值的原例外 | DD-CON-2 |
| D-17 | AC(1)、AC(4) 的方式（worklog 寫明）：**測試讀取原文件抽出比對**——SPEC-001 §5.1、§5.2、§5.3、§5.5、§6，`derivation-spec-con.md` 4.4(b)，`derivation-spec-val.md` 4.3，`ui0_decision_table.md` U-5——依章節標題與表格列（ID 或順序）定位，不依行號；欄位名稱另在測試中逐一寫出。任一側的文字變動都會讓測試失敗 | AC(1)「讀取 … 的文字抽出比對」 |
| D-18 | AC(6) 的靜態檢查掃描 `plan/` 下的**每一個** `.py`（glob），所以 CON-2 新增的檔案也由同一個測試涵蓋（CON-2 AC(9)「同 CON-1 AC(6)」）；允許標準函式庫、`jsonschema`、`moto_copilot.contracts.schemas` 與 `moto_copilot.plan`；`from moto_copilot.contracts import validate` 也會被抓到。另以 fresh interpreter 確認匯入時沒有載入禁止的 package | DD-CON-1、DD-CON-2 |
| D-19 | AC(7) 的掃描範圍從 `texts.py` 擴及 `tables.py`、`display.py`、`__init__.py`，掃描字串常數（含 docstring）與註解；5.5 原文本身沒有任何禁用詞，所以目前沒有使用「5.5 原文中的否定句」例外 | AC(7)、E-7 |

## 6. Artifacts

| 檔案 | 內容 |
| --- | --- |
| `src/moto_copilot/plan/__init__.py`（新增） | 公開名稱；模組說明寫明 DD-CON-1、DD-CON-2 的限制與 CON-2 尚未建立 |
| `src/moto_copilot/plan/tables.py`（新增） | TB-1 `REASON_CLASSES`；TB-2 `ReasonCode`、`REASON_CODES`（21 個）、`reason_code_entry`；TB-3 `GUIDANCE`（11 組）、`MANUAL_CHECK_SUFFIX`、`guidance`；TB-4 `SOURCE_TYPES`、`SOURCE_TIME_FIELDS`、`VERSION_REQUIRED_SOURCE_TYPES`；TB-5 `EVIDENCE_IDS`、`EVIDENCE_ID_PATTERN`；TB-6 `DEADLINE_LABELS`、`TRIP_TYPE_LABELS`、`CATEGORY_NAMES`、`CHECKPOINT_KIND_LABELS`；TB-7 `PLAN_SCHEMA_VERSION`、`CANDIDATE_STEP_MIN`、`MAX_REPLANS` |
| `src/moto_copilot/plan/texts.py`（新增） | (a) 5.5 的 14 則說明、路線錯誤 7 則、休息的 4 則模板與 4 個選項；(b) 4.4(b) 的全部 TX；TX-REASON-\*；`checkpoint_label` |
| `src/moto_copilot/plan/display.py`（新增） | `fmt_time`、`fmt_minutes`、`fmt_pct`、`fmt_pct1`、`fmt_km`、`fmt_liters`、`fmt_date`；`DATETIME_PATTERN`、`DATE_PATTERN` |
| `tests/test_plan_con1.py`（新增） | 90 個測試 |

Commit：`9061fc0`（`[Modify] – Add the plan package with the CON-1 fixed tables, texts and display formats`）。新檔在 index 與工作目錄都是 LF（`git ls-files --eol`：`i/lf w/lf`）。

## 7. Verification

### E-1 pytest（subject `9061fc0`，工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

指令：`.venv/Scripts/python.exe -m pytest -q`。沒有新增 xfail 或 skip。完整輸出：

```text
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 97%]
........................................................................ [ 98%]
.......................................................................  [100%]
5039 passed in 200.43s (0:03:20)
```

CON-1 的測試檔單獨執行：`90 passed`。

### E-2 AC 對測試（全部 PASS，於 `9061fc0`；`tests/test_plan_con1.py`）

| AC | 內容 | 測試 | 結果 |
| --- | --- | --- | --- |
| (1) | TB-1 與 5.1 逐字、同順序 | `test_tb1_reason_classes_equal_spec_5_1_in_order` | PASS |
| (1) | TB-3 與 5.3 逐字（11 組）；`MANUAL_CHECK_SUFFIX` 與 5.3 末句逐字，且不在任何指引內 | `test_tb3_guidance_table_equals_spec_5_3`、`test_manual_check_suffix_equals_spec_5_3` | PASS |
| (1) | 5.5 的每一則：說明 14 則（同順序，含選用條件的列）、路線錯誤 7 則的 `message` 與 `actions`、休息 4 則模板與 2 列選項 | `test_5_5_fixed_notes_equal_spec_in_table_order`、`test_5_5_route_errors_equal_spec_message_and_actions`、`test_5_5_rider_break_texts_and_options_equal_spec` | PASS |
| (2) | TB-2 ＝ 5.2 的 22 列去掉 `R3_AREA_UNMAPPED`，21 個代碼，規則、結果、允許的分類與順序都等於 5.2 | `test_tb2_is_spec_5_2_without_r3_area_unmapped` | PASS |
| (2) | 以 `R3_AREA_UNMAPPED` 與其他表外代碼查表是錯誤（`ValueError`；直接索引 `KeyError`）；非字串也是錯誤 | `test_looking_up_a_code_outside_tb2_is_an_error`（6 例）、`test_looking_up_a_non_string_code_is_an_error`（3 例）、`test_reason_code_entry_returns_the_tb2_row` | PASS |
| (2) H-4 | 只有 UNKNOWN 有分類、分類都在 TB-1、規則 5 只有 PASS／FAIL、規則 1～4 各有三種結果、代碼前綴與規則一致；每個 UNKNOWN 代碼的每個分類都有指引；表不能在執行時修改 | `test_tb2_rows_are_consistent_with_results_and_rules`、`test_every_unknown_code_has_guidance_for_each_allowed_class`、`test_the_tables_cannot_be_changed_at_run_time` | PASS |
| (3) | `guidance` 對 5.3 的每一組回傳原文；規則 0～6 × 9 個分類值中其他 52 組都是 `ValueError`；`bool`、字串、浮點的 `rule_id` 與 `None` 是 `TypeError` | `test_guidance_returns_the_spec_text_for_every_pair_in_5_3`、`test_guidance_for_any_other_pair_is_an_error`、`test_guidance_rejects_wrong_types`（5 例） | PASS |
| (4) | 4.4(b) 的 15 則單一文字逐字且欄位名稱相同；表中每一列都有對應的檢查 | `test_4_4b_single_texts_are_verbatim_with_their_field_names`（15 例）、`test_4_4b_table_has_no_row_without_a_check` | PASS |
| (4) | TX-OPT-\*、TX-CONFLICT 的標籤（鍵＝ConflictNotice enum）、TX-STEP-\*、TX-CHG-\*（鍵＝ArrangementChange `kind` enum；沒有分隔字元）、TX-CPLABEL（規則與行為）、TX-ALT-R1～R4、TX-EXPL-\*（S1～S5 與「規則 {n}」「、」） | `test_tx_q_trip_options_and_conflict_labels`、`test_tx_step_values`、`test_tx_chg_pieces`、`test_tx_cplabel_rule`、`test_tx_alt_texts`、`test_tx_expl_pieces` | PASS |
| (4) | TX-REASON-\*：與 SPEC-VAL 4.3 逐字，欄位名稱與表相同；涵蓋規則 1、2、4、5 的全部代碼、沒有規則 3；`R2_FUEL_OK` 無加油站的變體、`{missing}` 三值、ETA 細節的片段與「；」 | `test_tx_reason_templates_equal_spec_val_4_3`、`test_tx_reason_variants_and_parts` | PASS |
| (4) | 每一則文字以自己的欄位名稱 `format` 後沒有殘留的大括號；沒有反引號與前後空白；`texts` 沒有未經上列檢查的公開常數 | `test_every_text_formats_with_exactly_its_field_names`、`test_texts_have_no_backticks_or_surrounding_spaces`、`test_texts_module_has_no_text_constant_that_is_not_checked_above` | PASS |
| (5) DF-1 | `10:15:59+08:00` → `10:15`；`UTC 02:15` → `10:15`；沒有時區是錯誤；另有秒以下捨去、其他時區換算、跨日、非 `+08:00` 的字串、`Z`、全形數字、結尾換行、不存在的日期時間、錯誤型別 | `test_df1_examples_from_the_ticket`、`test_df1_more_cases` | PASS |
| (5) DF-2 | `fmt_minutes(119)` → `1`；邊界 0／59／60／3599；`math.nextafter(120.0, 0)` → `1`（精確的 floor）；負數是錯誤 | `test_df2_minutes` | PASS |
| (5) DF-3、DF-4 | `fmt_pct(2.5)` → `3`、`fmt_pct(2.45)` → `2`；`fmt_pct1(2.45)` → `2.5`；`0.5` → `1`、`1.5` → `2`（不是銀行家捨入）；`fmt_pct1(3)` → `3.0` | `test_df3_df4_percentages` | PASS |
| (5) DF-5、DF-6 | `fmt_km(12345)` → `12.3`、`fmt_km(12350)` → `12.4`；`50` → `0.1`；公升 `2.25` → `2.3`、`2.35` → `2.4` | `test_df5_df6_kilometres_and_litres` | PASS |
| (5) DF-7 | `date` 與字串 → `YYYY-MM-DD`；`2026-02-30`、非樣式、結尾換行是 `ValueError`；`datetime`、`int`、`None` 是 `TypeError` | `test_df7_dates`、`test_sc1_patterns_used_by_df1_and_df7` | PASS |
| (5) | NaN、inf、−inf 是 `ValueError`；`True`、`False`、字串、`None`、清單、複數是 `TypeError`（五個數值格式各一組） | `test_non_finite_bool_and_non_numbers_are_errors`（5 例） | PASS |
| (5) DD-CON-2 | 錯誤訊息不含輸入值（9 例，含特定字串的輸入）；沒有保留含值的原例外 | `test_error_messages_do_not_echo_the_value` | PASS |
| (6) | AST：`plan/` 的每一個 `.py` 只匯入 DD-CON-1 允許的模組；沒有 `open`、`print`、檔案寫入的方法、`logging`；檢查器本身能抓到相對匯入、`from moto_copilot.contracts import validate`、`logging.getLogger`、`open`、`.write`、`.write_text`；沒有子 package | `test_the_static_checker_catches_what_it_must`、`test_plan_modules_exist`、`test_plan_imports_only_what_dd_con_1_allows`（4 例）、`test_plan_opens_and_writes_no_file_and_logs_nothing`（4 例）、`test_plan_has_no_subpackages_outside_the_static_check` | PASS |
| (6) | Fresh interpreter：`import moto_copilot.plan` 沒有載入 `planner`、`validator`、`sources`、`routing`、`routes`、`pace`、`ingest`、`experiments`、`anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`、`streamlit` | `test_importing_plan_loads_no_forbidden_module` | PASS |
| (7) | 禁用詞 `P90`、`百分位`、`分位數`、`警特報`、`Google`、`驗證過`、`已驗證` 掃描 `texts.py`（另擴及 `tables.py`、`display.py`、`__init__.py`）的字串常數與註解：沒有出現；掃描器本身能抓到並只允許 5.5 原文中的否定句；5.5 原文沒有任何禁用詞 | `test_plan_wording_follows_e7`（4 例）、`test_the_wording_scanner_catches_and_allows_correctly`、`test_spec_5_5_has_no_forbidden_word_so_no_exception_is_in_use` | PASS |
| TB-4～TB-7 | `SOURCE_TYPES` 與 §6 表的五種型別與必填時間欄位相同、`local_config` 要 `version`；`EVIDENCE_IDS` ＝ §6 建議表去掉 `EV-AREA`，樣式接受與拒絕的案例；TB-6 的四組標籤（期限名稱在 SPEC-001、類別名稱在 U-5、鍵等於契約常數）；TB-7 的三個值；公開名稱 | `test_tb4_source_types_equal_spec_6`、`test_tb5_evidence_ids_equal_spec_6_without_ev_area`、`test_tb6_labels`、`test_tb7_settings`、`test_package_exports` | PASS |

SPEC-001 的 S 編號：CON-1 是固定表與文字，S1～S10、S16 的 Schema 與交叉檢查屬 CON-2；本 Ticket 的測試支援 S4、S5（RuleResult 的代碼、分類與指引所依據的表）。

### E-3 合成資料

測試只用合成的值：時間（`2026-11-20T10:15:59+08:00` 等）、數字、合成的檢查點代號（`R01-CP03`）與名稱（「合成站 A」）、合成的種類字串。沒有座標、軌跡、行程代號的對應、真實加油站或私人位置。`git diff 5edf511..9061fc0` 中搜尋座標對的樣式 `[0-9]{2}\.[0-9]{3,}, *[0-9]{2,3}\.[0-9]{3,}`：沒有。測試讀取的檔案只有 `docs/spec/SPEC-001-plan-schema.md`、兩份 derivation record、`ui0_decision_table.md` 與 `src/moto_copilot/plan/*.py`。

### E-4 沒有網路請求，沒有 LLM 呼叫

`plan/` 沒有網路程式；測試唯一的子程序是本機的 `python -c "import moto_copilot.plan"`。diff 中 `httpx`、`anthropic` 只出現在 AST 檢查器的測試字串（被解析、不執行）與禁止清單中。沒有建立 Anthropic client。

### E-5 既有檔案與「不得修改」的路徑

```text
$ git diff --stat 5edf511..9061fc0
 src/moto_copilot/plan/__init__.py |  79 ++++
 src/moto_copilot/plan/display.py  | 108 +++++
 src/moto_copilot/plan/tables.py   | 158 +++++++
 src/moto_copilot/plan/texts.py    | 320 ++++++++++++++
 tests/test_plan_con1.py           | 894 ++++++++++++++++++++++++++++++++++++++
 5 files changed, 1559 insertions(+)

$ git diff --name-only 5edf511..9061fc0 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite
（空）
```

另以 `git diff --name-only 5edf511..9061fc0 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes src/moto_copilot/validator experiments app DESIGN.md README.md docs/spec docs/ui prototype pyproject.toml tests/conftest.py ANALYSIS_PLAN.md` 核對：空。`git diff --name-status`：五個檔都是 `A`（新增），沒有修改任何既有檔案或測試。`git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/`。

### E-6 高風險類別的 self-verification（高風險 record §5 的清單；不是 audit）

**H-3（介面與說明的固定文字）**

- 每一則使用者可見的文字都以測試和原文件逐字比對（E-2 的 AC(1)、AC(4)）；`texts` 沒有未經比對的公開常數。
- 用語：沒有任何文字把保守估計稱為 P90 或百分位數，沒有把降雨機率提醒寫成官方警特報，沒有和 Google Maps 或一般導航比較，沒有把門檻或折返判斷寫成已驗證；國道檢查的文字是 5.5 原文「這不是道路主管機關的驗證」；`TX_COVERAGE_*` 保留「不保證你實際走過同一條道路」。沒有隱私說明的文字。禁用詞掃描（AC(7)）涵蓋全部 `plan/*.py`。
- 狀態陳述：本 worklog 只陳述實際執行的測試結果；沒有 E1 Lite、E2 或真實 API 的結果；合成資料的結果沒有寫成產品表現。

**H-4（原因代碼表決定 UNKNOWN 與 FAIL 的語義與指引）**

- TB-2 與 5.2 由測試逐列比對（規則、結果、允許的分類、順序）；`R3_AREA_UNMAPPED` 與其他表外代碼查表一律是錯誤，不回傳預設值。
- 每個 UNKNOWN 代碼的每個允許分類都有指引；PASS／FAIL 沒有分類；規則 5 只有 PASS／FAIL。`guidance` 對表外組合與 `bool` 是錯誤（不會讓 `True` 取得規則 1 的指引）。
- 表在執行時不能被修改（`MappingProxyType`、`frozenset`）。
- DF 的失敗路徑（沒有時區、NaN、inf、`bool`、負的分鐘數、不存在的日期）都是錯誤，沒有任何函式以預設值補上（SCON-AC3 的同類）。

H-1、H-2 不是 Ticket 標示的類別；本次變更不涉及憑證、付費呼叫、私有資料或檔案存取（`plan/` 不開檔），判定依高風險 record 3.1、3.2 的判定項目，沒有一項符合。

### Mutation checks（暫時性；self-verification，不是 audit）

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate.py`、`mutate2.py` 執行：每一項只改一處、執行 `pytest tests/test_plan_con1.py`、以原始位元組還原；全部結束後 `sha256sum -c` 確認四個 `plan/*.py` 與 mutation 前相同（`OK`）。28 項全部 **KILLED**：

| # | Mutation | 抓到的測試 |
| --- | --- | --- |
| M1 | TB-2 加入 `R3_AREA_UNMAPPED` | `test_tb2_is_spec_5_2_without_r3_area_unmapped` |
| M2 | `R1_DUSK_UNAVAILABLE` 少了 `NO_SOURCE` | 同上 |
| M3 | `R4_NO_SOURCE` 改為 PASS | 同上 |
| M4 | 規則 4 指引少一個字 | `test_tb3_guidance_table_equals_spec_5_3` |
| M5 | 指引多出 `(5, NO_SOURCE)` | 同上 |
| M6 | `guidance` 接受 `bool` | `test_guidance_rejects_wrong_types[True-NO_SOURCE]` |
| M7 | TB-1 顯示文字改一個詞 | `test_tb1_reason_classes_equal_spec_5_1_in_order` |
| M8 | 5.5 路權提醒少兩個字 | `test_5_5_fixed_notes_equal_spec_in_table_order` |
| M9 | TX-Q-ENTRY 的欄位名稱改名 | `test_4_4b_single_texts_are_verbatim_with_their_field_names[TX-Q-ENTRY]` |
| M10 | TX-REASON `R4_NO_SOURCE` 改一個詞 | `test_tx_reason_templates_equal_spec_val_4_3` |
| M11 | 5.5 文字加入「P90 已驗證」 | `test_5_5_fixed_notes_equal_spec_in_table_order`、`test_plan_wording_follows_e7[texts.py]` |
| M12 | DF-3 改為銀行家捨入 | `test_df3_df4_percentages` |
| M13 | DF-1 接受沒有時區的時間 | `test_df1_examples_from_the_ticket` |
| M14 | DF-1 把秒四捨五入 | 同上 |
| M15 | DF-2 以 `round` 代替 floor | `test_df2_minutes` |
| M16 | DF-2 接受負數 | 同上 |
| M17 | 數值格式接受 `bool` | `test_non_finite_bool_and_non_numbers_are_errors[fmt_minutes]` |
| M18 | 數值格式接受 NaN | 同上 |
| M19 | DF-5 以浮點除法代替 `Decimal(str())` | `test_df5_df6_kilometres_and_litres` |
| M20 | `display.py` 匯入 `logging` | `test_plan_imports_only_what_dd_con_1_allows[display.py]` |
| M21 | `tables.py` 參照 `open` | `test_plan_opens_and_writes_no_file_and_logs_nothing[tables.py]` |
| M22 | `texts.py` 匯入 `..contracts.validate` | `test_plan_imports_only_what_dd_con_1_allows[texts.py]` |
| M23 | 錯誤訊息回顯輸入值 | `test_error_messages_do_not_echo_the_value` |
| M24 | DF-7 接受 `datetime` | `test_df7_dates` |
| M25 | TX-CPLABEL 漏掉加油站的代號 | `test_tx_cplabel_rule` |
| M11b | 同 M11，不停在第一個失敗 | 兩個測試都失敗（逐字比對與用語掃描各自獨立） |
| M26 | 只在 `texts.py` 的註解加入「Google」 | `test_plan_wording_follows_e7[texts.py]` |
| M27 | 只在 `display.py` 的 docstring 加入「已驗證」 | `test_plan_wording_follows_e7[display.py]` |

### E-7 用語

程式、文字常數、例外訊息與本 worklog 都沒有把保守估計稱為 P90 或任何百分位數，沒有把降雨機率 ≥70% 的提醒寫成官方警特報，沒有宣稱個人配速比 Google Maps 或一般導航準，沒有把折返判斷或任何門檻寫成已驗證，沒有宣稱檔案只留在使用者的電腦上，沒有把國道檢查寫成道路主管機關的驗證。禁用詞只出現在測試的掃描清單與掃描器自己的測試輸入中（作為被拒絕的樣本），以及本 worklog 引述 AC(7) 的清單時。

## 8. Concerns（都不阻擋）

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | `GUIDANCE` 含 `(3, "NO_SOURCE")`（5.3 原表的列，AC(3) 的字面），但它只對應草案代碼 `R3_AREA_UNMAPPED`，在 W-CON-WX 關閉前不可達。是否要在 v1 移除，屬 Spec 的決定；目前的寫法不讓任何 RuleResult 得到它（TB-2 沒有允許這個分類的規則 3 代碼；CON-2 的 V-4 依 TB-2 檢查） | Design Authority（W-CON-WX 承接時一併判定） |
| C-2 | 4.4(a) 寫「騎士明確要求的休息五則」，5.5 原表是 4 則模板＋2 列固定選項；本實作收錄全部。若 DA 的「五則」有特定的計算方式，請確認沒有遺漏或多收 | Design Authority |
| C-3 | DF-7 拒絕 `datetime`（D-13）。若 SPEC-PLN／SPEC-VAL 需要從有時區的時間取日期（例如 `plan_date` 以外的來源），需要 DA 寫定換算的時區 | Design Authority（SPEC-PLN／SPEC-VAL 的 Ticket 遇到時） |
| C-4 | DF-3～DF-6 對負數沒有規定，目前依 `Decimal` 的 half up（遠離 0），`-0.4` 得到 `"-0"`。現有的使用處（比例、里程、油量）都不是負數；若需要拒絕或正規化，屬 DF 的修訂 | Design Authority |
| C-5 | 逐字測試讀取 SPEC-001 §5 與兩份 derivation record 的表格。G-DOC 若修改這些表格的文字（不只是其他段落），常數與測試要同步改；改其他段落或行號不影響測試 | Orchestrator（G-DOC 排程時告知） |

## 9. Audit status

Formal：每張 Ticket 的 independent audit 必要（Bindings 第 5 節；高風險類別 H-3、H-4，R1 依高風險 record §5 的最低核對範圍）。**尚未進行**；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 與 mutation checks 不是 audit。

## 10. Remaining work

- Independent audit（R1）與其後的 disposition：Orchestrator。
- Ticket closure：Orchestrator 依 orch-default §7。
- CON-2（#29）依賴本 Ticket；`plan/__init__.py` 由 CON-2 增加匯出（CON-2 範圍）。
- 沒有未完成的必要實作或驗證。沒有 push、沒有 PR（RB-1）。

## 11. Targeted correction：R1-28-01（cycle 1，2026-11-20）

本節之前的各節維持 R1 前的原文，不改寫。

### 11.1 Finding 與派工

- Audit record：`docs/governance/records/audit/issue-28-c1-r1.md`（commit `301cd50`），第 2 節 **R1-28-01**（Medium，blocking）；第 5、6 節已讀。
- 內容：`tables.py` 的 `GUIDANCE`、`REASON_CODES` 是 `MappingProxyType(dict)`，經 `plan/__init__.py` 公開；缺鍵時原生的 `KeyError` 帶有整個鍵（reviewer 以合成 sentinel `plan.REASON_CODES["SYNTHETIC_SENTINEL_7731"]`、`plan.GUIDANCE[9, "SYNTHETIC_SENTINEL_7731"]` 重現），違反 DD-CON-2（錯誤訊息不回顯值）。
- 派工：Orchestrator 指派本 Executor 做 targeted correction（治理 §4.3），只修 R1-28-01；只改 `src/moto_copilot/plan/*.py` 與 `tests/test_plan_con1.py`；同一份派工的其他規則不變。第 6 節對 C-1～C-5 的處置不需要本 Executor 動作。
- 角色與 binding：同第 2 節（`gov-executor`，agentId `a5055afc15f0c91a7`，以 SendMessage 續派同一個 agent）。自我觀測（correction commit 之後）：assistant 訊息 (`claude-opus-5-5`, `high`) 128 則，集合仍只有 1 個元素；**不是派工者的核對**。沒有派工任何 subagent。

### 11.2 修改

| 檔案 | 修改 |
| --- | --- |
| `src/moto_copilot/plan/tables.py` | 新增 `FixedTableKeyError(KeyError)` 與 `FixedTable(collections.abc.Mapping)`：內部以 `MappingProxyType(dict(data))` 保存一份私有複本；`__getitem__` 以 `dict.get(key, sentinel)` 查表，缺鍵時拋出 `FixedTableKeyError("the key is not in <表名>")`——訊息、`args` 只含表名，且不在 `except KeyError` 之內拋出，所以沒有 `__context__`／`__cause__` 帶著原鍵；`get`、`__contains__`、`__iter__`、`__len__` 直接委派給內部的表（順序、`get` 的 default、`in` 不變）；沒有 `__setitem__`／`__delitem__`（改表仍是 `TypeError`），`__slots__` 使它不能加屬性；`__repr__` 只寫表名。TB-1～TB-6 的 8 個表由 `MappingProxyType({...})` 改為 `FixedTable("<TB-n 名稱>", {...})`，內容與順序不變 |
| `src/moto_copilot/plan/texts.py` | 7 個公開表（`TX_REST_POLICY`、`ROUTE_ERROR_TEXTS`、`ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP`、`CONFLICT_FIELD_LABELS`、`TX_CHG`、`TX_ALT`、`TX_REASON`）同樣改為 `FixedTable`；不再匯入 `MappingProxyType` |
| `src/moto_copilot/plan/__init__.py` | 匯出 `FixedTable`、`FixedTableKeyError` |
| `tests/test_plan_con1.py` | 新增 9 個測試（第 11.3 節）；既有測試沒有修改 |

其他公開的序列（`EVIDENCE_IDS`、`SOURCE_TIME_FIELDS`、`ROUTE_ERROR_CODES` 等 tuple、`VERSION_REQUIRED_SOURCE_TYPES` 等 frozenset、`ReasonCode`／`RouteErrorText` 的 NamedTuple）已檢查：tuple 的 `index` 與越界索引的原生訊息（`tuple.index(x): x not in tuple`、`tuple index out of range`）不含值，由測試確認；frozenset 沒有會回顯值的查詢方法。這些不需要修改。

例外的種類：缺鍵仍是 `KeyError`（也是 `LookupError`）的子類別，所以既有的 `pytest.raises(KeyError)`（`test_looking_up_a_code_outside_tb2_is_an_error`）不變而通過。AC 的行為（內容、順序、唯讀、表外是錯誤）不變。

### 11.3 測試（`tests/test_plan_con1.py`）

| 測試 | 內容 |
| --- | --- |
| `test_the_public_mappings_are_all_fixed_tables` | 掃描 `plan`、`plan.tables`、`plan.texts` 的公開常數：公開的 mapping 恰好是那 15 個表，每一個都是 `FixedTable`，沒有 `dict` 或 `MappingProxyType` |
| `test_a_missing_key_in_any_public_table_does_not_echo_the_key`（4 例） | 每一個公開表 × 四個 sentinel（`"SYNTHETIC_SENTINEL_7731"`、`(9, "SYNTHETIC_SENTINEL_7731")`、`7731`、`("SENTINEL", 7731)`）：拋出 `KeyError`／`LookupError`／`FixedTableKeyError`；`str(e)`、`repr(e)`、`repr(e.args)` 與每一個 `arg` 都不含 `SENTINEL` 或 `7731`；`__cause__`、`__context__` 都是 `None`；訊息含表名 |
| `test_the_reviewer_reproduction_no_longer_echoes` | reviewer 的兩個重現式 |
| `test_public_sequences_do_not_echo_a_missing_value` | 每一個公開 tuple 的 `index(sentinel)` 與 `[7731]` 都不回顯 |
| `test_present_keys_behave_as_before_in_every_public_table` | 每一個公開表：`t[k]`、`t.get(k)`、`t.get(k, d)` 回傳同一個物件，`k in t`；`keys`、`values`、`items`、迭代順序與 `len` 一致；sentinel 的 `get` 回傳 `None`／default，`in` 是 `False`；等於同內容的 `dict`；指派、刪除與新增屬性都是錯誤；`REASON_CODES` 與 `GUIDANCE` 的首尾鍵與原順序相同 |
| `test_fixed_table_takes_a_private_copy` | 建立後修改來源 `dict` 不影響表；`repr` 只寫表名 |

CON-1 測試檔：`99 passed`（原 90 個＋9 個）。

### 11.4 Mutation checks（暫時性；self-verification，不是 audit）

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate3.py` 執行：每一項只改一處、執行 `pytest tests/test_plan_con1.py`、以原始位元組還原；全部結束後 `sha256sum -c` 確認四個 `plan/*.py` 與 `tests/test_plan_con1.py` 都與 mutation 前相同（`OK`）。10 項全部 **KILLED**：

| # | Mutation（回到會回顯的行為或破壞查表） | 抓到的測試 |
| --- | --- | --- |
| N1 | `__getitem__` 改回原生 `self._data[key]` | `test_a_missing_key_in_any_public_table_does_not_echo_the_key`、`test_the_reviewer_reproduction_no_longer_echoes` |
| N2 | 訊息含 `{key!r}` | 同上 |
| N3 | 鍵放進 `args` | 同上 |
| N4 | `REASON_CODES` 改回 `MappingProxyType` | 同上，另有 `test_the_public_mappings_are_all_fixed_tables` |
| N5 | `TX_REASON` 改成一般 `dict` | `test_a_missing_key_…`、`test_the_public_mappings_are_all_fixed_tables`、`test_present_keys_…`、`test_the_tables_cannot_be_changed_at_run_time`、`test_tx_reason_templates_equal_spec_val_4_3` |
| N6 | 在 `except KeyError` 中重新拋出（`__context__` 保留原鍵） | `test_a_missing_key_…`、`test_the_reviewer_reproduction_no_longer_echoes` |
| N7 | 例外改為只是 `LookupError` | 同上，另有 `test_looking_up_a_code_outside_tb2_is_an_error` |
| N8 | `get` 忽略 default | `test_present_keys_behave_as_before_in_every_public_table` |
| N9 | `in` 一律 `False` | `test_present_keys_…` 與另外 4 個測試 |
| N10 | 迭代順序改變 | `test_present_keys_…`、`test_tb1_…`、`test_tb2_…`、`test_tx_chg_pieces`、`test_tx_q_trip_options_and_conflict_labels` |

另以修正後的程式重新執行第 7 節原有的 28 項 mutation（`mutate.py`、`mutate2.py`）：28 項仍全部 KILLED；還原後 `sha256sum -c` 全部 `OK`。

### 11.5 Verification

- Full pytest（subject `4038063`，工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨），`.venv/Scripts/python.exe -m pytest -q`：`5048 passed in 151.09s (0:02:31)`。沒有新增 xfail 或 skip。
- `git diff --stat 301cd50..4038063`：

  ```text
   src/moto_copilot/plan/__init__.py |   4 ++
   src/moto_copilot/plan/tables.py   |  62 ++++++++++++++++++---
   src/moto_copilot/plan/texts.py    |  16 +++---
   tests/test_plan_con1.py           | 113 ++++++++++++++++++++++++++++++++++++++
   4 files changed, 179 insertions(+), 16 deletions(-)
  ```

- FM-6：`git diff --name-only 301cd50..4038063 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 為空。只改了派工允許的四個檔；`git ls-files --eol` 都是 `i/lf w/lf`。
- E-3、E-4：新測試只用合成的 sentinel；沒有網路、沒有 LLM、沒有讀 `data/`。
- E-7：新增的程式與測試文字沒有禁用詞；`test_plan_wording_follows_e7` 仍通過。
- H-3／H-4：表的內容、順序、唯讀與表外即錯誤都不變（第 7 節的 AC 測試全部仍通過）；修正只改變缺鍵錯誤的訊息內容。

### 11.6 狀態

- Correction commit：`4038063`；本節在另外的 record-only commit。沒有 push。
- R1-28-01 的 closure 由 Reviewer 判定（R2）；本 worklog 不宣告 closure。
- 新的 concerns：無。第 8 節的 C-1～C-5 依 R1 record 第 6 節的處置，本次不動作。

## 12. Independent audit 與結案

本節依 dispatcher（Orchestrator）記錄的 audit evidence 轉錄（run record `run-20261120-oc1-run4.md` 的 events 5–7）；Executor 另以 `sha256sum` 與 `git log` 核對了兩份 record 的雜湊與 commit。本節之前的各節維持原文。

| 項目 | 內容 |
| --- | --- |
| R1 | Codex `gpt-6.1-sol`／`high`，thread `01a1f897-f1a7-76d3-b526-665e001020ab`，turn_context 相符。Record `docs/governance/records/audit/issue-28-c1-r1.md`（SHA-256 `0d1dd5070088b9f86fe2de53a75e314221e5081cdf0d27aee5a35e44910f4289`，commit `301cd50`）。Verdict：**BLOCKING**（R1-28-01）。C-1～C-5：在契約內，不需要 DA 裁決；C-3、C-4 只在之後的 Ticket 需要 `datetime` 輸入或不同的負數政策時，才成為 DA 的問題 |
| Correction | `4038063`（R1-28-01 的 targeted correction）；worklog 第 11 節在 `cbadc81` |
| R2 | Codex `gpt-6.1-sol`／`high`，thread `01a1f8ab-55cd-7071-822d-60a220c6334a`，turn_context 相符。Record `docs/governance/records/audit/issue-28-c1-r2.md`（SHA-256 `218858fb306e7daa7a14eb15c2f71507931ee0a43435b41d157df085a1797018`，commit `85dfb20`）。Verdict：**PASS**——R1-28-01 RESOLVED，沒有新的 finding |
| Executor binding | Dispatcher 核對本 Executor 的整個 session：(`claude-opus-5-5`, `high`)，135 則，集合只有 1 個元素。Executor 是 Claude、Reviewer 是 Codex，但本專案不宣告 diversity 關係（Bindings 第 5 節），不主張 model diversity |

**結案。**

- Issue #28（CON-1）完成：R1 的 blocking finding 經 targeted correction 後由 R2 判定 RESOLVED，沒有未解的 blocking finding。
- Tracked items：C-3、C-4 是有條件的 DA 問題（只在之後的 Ticket 需要時成立）；C-5 是 G-DOC 的維護注意事項，owner 是 Orchestrator。C-1、C-2 依 R1 處置，不需要動作。
- 沒有 push。
