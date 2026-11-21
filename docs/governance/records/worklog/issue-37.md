# Worklog — Issue #37（PLN-5，Planner 的 LLM 介面 `planner/llm/`，mock-only）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #37（SPEC-PLN v1 PLN-5）；OC-1 第四個 Formal run（`docs/governance/records/run/run-20261120-oc1-run4.md`） |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| Branch | `oc1-run4-pln` |
| BASE | `30ea774`（派工指定的起點）；之間 Orchestrator 的 record-only commit `dc4cc0d`（只改 run record） |
| Subject | 實作 `d2ee35b`，修正 `d6b34ff`（程式與測試的最終 subject）；本 worklog 在之後另一個 record-only commit |
| 狀態 | **DONE_WITH_CONCERNS**（第 12 節的 concerns 都不阻擋） |

## 1. Contract reference

- **Issue 內文**：`C:/Users/yotsu/AppData/Local/Temp/claude/4fa6cbf1f948238d/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/issue4-pln-5-body.md`，本 Executor 以 `sha256sum` 重算為 `e83608533e6bb8bc7a39c107ceaefc0dbe11f77d0170fa52230736af85b4f8a8`，與派工內容相同（Issue #37 建立時的原文）。內容是 §6.0 共通規則＋§6.5 PLN-5。沒有呼叫 GitHub（NV-37-ISSUE）。
- **Spec**：SPEC-PLN v1，`docs/governance/records/decisions/derivation-spec-pln.md`（Issue 引用 commit `284e33b`；之後追加的 §13 CL-PLN-1～18 一併適用）。本 Ticket 用到：DD-PLN-1～5、PD-IO、PD-INJ、LM-1～LM-11、§4.10（FM-6）、§6.0、§6.5；CL-PLN-1、3、4、7、8、9、10、11、12、17（以及 13、14、18 的相關部分）。
- **PD-5**：`decision-20261120-pd5-model.md`（模型 `claude-sonnet-5-5`；§2 API 支出未授權；§3 技術須知）。LM-1 照寫：恰好五個參數，不送 `thinking`。
- **Follow-ups（TI-CON-PLN-R29，派工內容列出，屬本 Ticket 的契約）**：
  - R-29-PLN5-1（`decision-20261120-issue29-qda.md` 第 84 行）；
  - R-33-PLN5-1（`decision-20261121-issue33-qda.md` 第 84 行）與 CL-PLN-8（同 record §7.4）、CL-PLN-9（同 record §8）、#33 worklog §13.3 C-12；
  - R-32-PLN5-1（`decision-20261121-issue32-qda.md` 第 75 行）、R-32-PLN5-2（同 record §10.6）、CL-PLN-4 第 4 點；
  - R-34-PLN5-1（`decision-20261121-issue34-r1-qda.md` §4.2）；R-34-PLN45-1、R-34-PLN-1（`decision-20261121-issue34-qda.md` §3.2）；CL-PLN-10、CL-PLN-11；
  - R-36-PLN5-1（`decision-20261121-issue36-qda.md` §3.2）、CL-PLN-17；
  - #36 worklog §15.4 的 C-4、C-5、C-9、C-12。
- **讀過**：`.claude/agents/gov-executor.md`（派工內容）；Bindings m3 §2.5、§2.6、§3.6、§3.7、§4、§5、§7；`decision-20261117-high-risk-categories.md` §3～§5；`worklog/issue-33.md` §13、`issue-34.md` §17、`issue-36.md` §15；`audit/issue-34-c1-r1.md`、`issue-36-c1-r1.md` 的 findings 標題與相關段落；`experiments/llm_smoke_test/smoke_test.py`（只讀原始碼的 `PRICES`、`Budget`、`AnthropicModel`、`_parse_plan`、`check_endpoint`；**沒有執行**）；既有 `src/moto_copilot/planner/*.py`（`guard.py`、`types.py`、`profile.py` 全文；`understand.py`、`replan.py` 的相關段落）；`plan/validate.py` 的三個判斷式與 strict 型別檢查；`tests/test_planner_pln2.py`～`pln4.py` 的輔助函式；`anthropic` 2.8.0 SDK 原始碼中 `messages.create` 的 `output_config` 參數與 `base_url` 屬性（只讀，沒有建立 client）。

## 2. Executing role and binding reference

- 角色：Executor（`executor`），以 `gov-executor` 派工的 fresh context。
- Binding（Bindings 第 3.6 節，**自我觀測**，由 dispatcher 核對）：agentId `a82b61a5cf5253ec0`；撰寫本節時 `subagents/agent-a82b61a5cf5253ec0.jsonl` 的 assistant 訊息為 {(`claude-opus-5-5`, `high`): 155}，集合只有一個元素。全程核對交 Orchestrator（NV-37-BIND）。
- Bounded assignments：**沒有**派 `gov-investigator` 或 `gov-bounded-worker`，也沒有派任何其他 subagent。
- 本 worklog 的 self-verification（含 mutation checks）不是 independent audit。

## 3. 範圍與排除

**範圍（新增檔，DD-PLN-1 的 PLN-5 部分）**：`src/moto_copilot/planner/llm/__init__.py`、`budget.py`、`privacy.py`、`prompts.py`、`steps.py`、`transport.py`；測試 `tests/test_planner_pln5.py`；本 worklog。

**沒有修改**：`planner/__init__.py`（CL-PLN-10）、`planner/guard.py`（R-33-PLN5-1）與其他既有 `planner/*.py`；`plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`pace/`、`ingest/`、`contracts/`、`experiments/`、`app/`；任何既有測試與 `tests/conftest.py`；`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`prototype/`、`pyproject.toml`、FM-6 的檔與分析計畫檔；run record（由 Orchestrator 寫）。

**排除（§6.5）**：真實 API 呼叫（W-PLN-LIVE，BLOCKED，acceptor）；工具呼叫（W-PLN-ACQ）；知識庫（W-PLN-KB）；提示的實際效果（NOT VERIFIED）。PLN-6 的組裝與入口（AS-\*、RN-\*）不在本 Ticket。

## 4. Work performed

| 模組 | 內容 |
| --- | --- |
| `llm/budget.py` | `MODEL = "claude-sonnet-5-5"`、`MAX_TOKENS = 4096`、`PRICES`（2.00／10.00 US$ per MTok，取自 `smoke_test.py`）；`worst_case_usd(system, user_text)`（字元數＋4096 輸出，LM-4）；`SpendAuthorization(cap_usd, reference)`（有限且 > 0；reference 不得空白）；`SpendLedger`（`allows`、`add_usage` 含 cache 的 token、`add_unknown`、`totals`）；`UsageTotals` |
| `llm/transport.py` | `AnthropicTransport(authorization, client_factory=None)`：沒有 `SpendAuthorization` 就 `TypeError`；每次呼叫依序：LM-4 的最壞估計 → `ANTHROPIC_BASE_URL` 的 scheme／host／port（LM-3）→ client（預設工廠在函式內 `import anthropic`，以 `base_url="https://api.anthropic.com", max_retries=0, timeout=120.0` 建立，建立後核對 `client.base_url`）→ 一次 `messages.create`（LM-1 的五個參數）→ usage 入帳 → `model` 核對 → 停止原因（LM-5）→ `text` block 相接。`TransportFailure(reason)`；`usage()`（LM-7） |
| `llm/privacy.py` | `FORBIDDEN_KEYS`（LM-6 的 14 個鍵）；`text_problem(text)`：兩種看法（NFKC、NFKC 後 `guard._without_hidden`）上的 `plan.has_coordinate_pair`、`guard.has_high_precision_decimal`、`plan.has_gpx_name`、以空白切開每段的 `plan.starts_like_path`；`outgoing_problem(payload)`：遞迴檢查鍵（NFKC＋`casefold`）與每一個字串，只接受 JSON 的基本型別，深度上限 32，任何例外視為有問題 |
| `llm/prompts.py` | 三個 LM-9 input schema（LM-6 的白名單）與三個 output schema（每一層 `additionalProperties: false`，`required` 等於全部欄位；REPLAN 以 `if/then/else` 寫 RP-2 的 `to_duration_min`）；三個繁體中文 system 提示常數（角色、共通規則、各步驟規則、Schema 全文） |
| `llm/steps.py` | `understand_payload`、`replan_payload`、`explain_payload`（只輸出 LM-9 欄位，名稱與 `planner.types` 相同）；`parse_reply`（LM-2：第一個 `{` 到最後一個 `}`，拒絕重複鍵、`NaN`、`Infinity`、非有限數、lone surrogate，strict 型別的 Draft 2020-12 驗證）；`LlmPlanner(transport)`：每一步建構 → 白名單 schema → LM-6 → 一次 `send` → 解析 → 建成 PLN-2 型別；失敗一律是 `StepFailure(step, reason)` |
| `llm/__init__.py` | 只有說明與 `__all__ = []`；不匯入任何子模組 |

## 5. Decisions and assumptions（HOW，都在契約內；每一項都在 fail-closed 的方向）

| ID | 決定 | 依據／理由 |
| --- | --- | --- |
| D-1 | 檢查順序：LM-4 預算 → LM-3 端點 → 建立（或重用）client → 送出。預算或端點不合時工廠呼叫次數 0 | LM-3「建立 client 之前」、LM-4「每次呼叫前」；兩種順序都不送出 |
| D-2 | client 只建立一次並重用；端點（環境變數與 `client.base_url`）在**每一次**呼叫前重新核對 | 環境變數在建立之後被改成其他主機時也不送出（測試） |
| D-3 | `ANTHROPIC_BASE_URL` 為空字串視為沒有值；`https://api.anthropic.com:443` 與大小寫不同的寫法（`urlsplit` 會轉小寫）視為同一端點；路徑不檢查 | LM-3 只寫 scheme、host、port；client 一律以明確的 `base_url` 建立，環境變數的路徑不會被使用 |
| D-4 | 呼叫已發出而費用無法讀取（client 拋出例外、`usage` 缺少或不是非負整數）時，以該次的最壞估計入帳（`unknown_cost_calls` 計數） | RB-4 的用意是不超過上限；那次呼叫可能已計費。讀得到 `usage` 時一律以 `usage` 累計（AC(3)） |
| D-5 | `model` 不符先於停止原因判定（例如 `model` 不符而 `stop_reason = refusal` → `model_mismatch`） | LM-5「防止別的模型代答」：別的模型的任何回應都不使用 |
| D-6 | 最後的文字＝全部 `text` block 依序相接；thinking 等其他 block 略過；沒有 `text` 時是空字串 → `invalid_output` | LM-2「最後的文字」；與 `smoke_test.py` 相同 |
| D-7 | 請求的型別不對（不是 `UnderstandInput`／`ReplanInput`／`ExplainInput`）是程式錯誤：固定訊息的 `TypeError`，沒有例外鏈。型別對、但建構時失敗（欄位被改成非字串、被刪除、`NaN` 油量）、不符白名單或不過 LM-6：`privacy_block`，不送出 | 程式錯誤與「內容不能送出」分開；後者沒有可以送出的版本 |
| D-8 | transport 拋出例外、回傳 `str` 與 `TransportFailure` 以外的東西、或 `TransportFailure.reason` 被改成允許以外的值：`api_error` | LM-5、DD-PLN-5；例外不保存 |
| D-9 | LM-2 另外拒絕含 lone surrogate（例如 `\ud800` 跳脫）的字串 → `invalid_output` | 不是可以顯示的文字；屬「畸形的模型輸出」，fail closed（C-6） |
| D-10 | output schema 的整數以 strict 型別檢查（`5.0`、`true` 不是整數），與 `plan/validate.py` 的做法相同 | LM-2；`planner.types` 也拒絕，雙重防線（M-17） |
| D-11 | UNDERSTAND 的 `vocabulary[].entries` 以 `{ref_id, name}` 的物件清單送出；`start_anchor` 是 `{ref_id, name}` 或 `null` | LM-9 只列欄位名稱；物件比 tuple 清楚，鍵仍只有 PD-VOC 的兩個 |
| D-12 | 空的 `changes` 是合格的 REPLAN 輸出（schema 沒有 `minItems`） | #36 C-5：PLN-4 以 `not_materially_different` 結束 |
| D-13 | LM-6 的禁止鍵比對在 NFKC＋`casefold` 之後（`LAT`、全形 `ｌａｔ` 也擋）；鍵本身也做字串檢查 | 比逐字比對嚴格；白名單 schema 先擋下任何不在 LM-9 的鍵 |
| D-14 | 共通規則（角色、只用輸入的值、引文逐字、整數分鐘、不猜測、只輸出一個 JSON）放在三個提示中；「引文」與「休息長度」寫成條件句（需要時才適用） | LM-10 的清單是三個提示的必要元素；EXPLAIN 沒有引文，條件句不會要求模型寫輸入沒有的數字 |
| D-15 | UNDERSTAND 提示寫明 `has_target_gpx = true` 時 `origin`／`destination` 為 `null`、`via` 為空，路線原文放 `route_text`；`conflicts` 說明表單五個欄位的衝突 | UN-4、UN-3、LM-9 的 `conflicts.field`；主程式仍以 UN-1～UN-4 判定（提示的效果 NOT VERIFIED） |

## 6. Artifacts

- `src/moto_copilot/planner/llm/__init__.py`、`budget.py`、`privacy.py`、`prompts.py`、`steps.py`、`transport.py`（`d2ee35b`）
- `tests/test_planner_pln5.py`（`d2ee35b`；`d6b34ff` 移除一個釘住 BASE commit 的測試，見第 10.3 節）
- 本 worklog
- 暫存（不在交付內）：scratchpad 的 `mutate_pln5.py`、pytest 輸出檔

## 7. E-2：AC 與 follow-ups 的測試（`tests/test_planner_pln5.py`，379 個測試全部 PASS；subject `d6b34ff`）

| AC／要求 | 測試（全部 PASS） |
| --- | --- |
| **AC(1) LM-1** | `test_ac1_lm1_messages_create_gets_exactly_the_five_arguments[understand/replan/explain]`：假 `client_factory` 攔截，`messages.create` 的鍵**恰好** `{model, max_tokens, system, messages, output_config}`，值為 `claude-sonnet-5-5`、`4096`、該步驟的提示、`[{"role": "user", "content": <輸入 JSON>}]`（內容等於建構函式的輸出）、`{"effort": "medium"}`；與 `thinking`、`tools`、`tool_choice`、`temperature`、`top_p`、`top_k`、`stop_sequences`、`fallbacks` 等不相交。`test_ac1_lm1_no_thinking_tools_or_sampling_key_is_written_in_the_llm_code`（AST：llm 模組沒有這些鍵或關鍵字參數，也沒有 `"disabled"`） |
| **AC(2) LM-3** | `test_ac2_lm3_another_endpoint_makes_no_client_and_is_not_configured`（12 種其他端點 × 3 步驟：`not_configured`，工廠呼叫 0、`create` 0）；`..._the_official_endpoint_makes_the_client_with_the_fixed_arguments`（未設、空字串、官方端點的 4 種寫法：工廠恰好收到 `base_url="https://api.anthropic.com", max_retries=0, timeout=120.0`）；`..._a_client_whose_base_url_is_not_the_official_host_is_not_used`（5 例）；`..._a_factory_that_raises_is_not_configured_and_keeps_nothing`；`..._the_client_is_made_once_and_the_endpoint_is_checked_before_every_call`；`..._the_default_factory_imports_the_sdk_only_when_a_client_is_made`（以記錄用的假 `anthropic` 模組證明預設工廠在函式內匯入並以固定參數呼叫）；`..._without_an_importable_sdk_the_default_factory_is_not_configured`；`test_ac2_lm3_ast_only_transport_reads_the_environment_and_only_anthropic_base_url`（AST：沒有 `open`、`dotenv`、`.env`、`ANTHROPIC_API_KEY`、`api_key`；唯一的環境讀取是 `os.environ.get('ANTHROPIC_BASE_URL')`）；`test_ac2_no_other_planner_module_reads_the_environment` |
| **AC(3) LM-4** | `test_ac3_lm4_a_transport_cannot_be_made_without_a_spend_authorization`（5 例 `TypeError`，沒有例外鏈）；`..._a_subclass_or_a_lookalike_of_the_authorization_is_refused`；`..._the_cap_must_be_a_finite_number_greater_than_0`（7 例）；`..._the_reference_must_not_be_blank`（4 例）；`..._the_worst_case_is_the_characters_and_4096_output_tokens`；`..._a_worst_case_over_the_cap_sends_nothing_and_is_budget`（3 步驟；工廠 0）；`..._the_total_grows_by_the_usage_with_cache_tokens_and_stops_the_next_call`（含 cache creation／read 的 usage 入帳，第二次因累計＋最壞超過上限而 `budget`；同一上限下小的 usage 使第二次通過）；`..._an_unreadable_usage_counts_as_the_worst_case`（7 例，D-4）；`..._a_call_that_raised_counts_as_the_worst_case_and_is_not_retried`；`test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization`（AST 走訪 `src/moto_copilot` 全部 `.py` 與 `app/`：沒有任何 `SpendAuthorization(...)` 呼叫）；`test_ac3_lm7_the_usage_is_only_given_to_the_caller` |
| **AC(4) LM-5** | `test_ac4_lm5_each_stop_reason_other_than_end_turn`（`refusal` → `refusal`、`max_tokens` → `truncated`、其他 7 種 → `unexpected_stop`，× 3 步驟；`create` 1 次，沒有重試或 fallback）；`..._a_response_of_another_model_is_model_mismatch`（6 例）；`..._model_mismatch_is_reported_even_with_a_refusal_stop`；`..._a_client_exception_is_api_error_and_its_message_is_not_kept`（5 種例外 × 3 步驟：`StepFailure` 只有 `step`、`reason`；`repr`／`str` 中沒有例外訊息；`sys.exc_info()` 已清空）；`..._a_response_that_cannot_be_read_is_api_error`；`..._thinking_blocks_are_skipped_and_text_blocks_are_joined`；`test_ac4_a_transport_failure_gives_its_reason`（7 × 3）；`..._a_transport_that_raises_or_returns_something_else_is_api_error`（6 例）；`..._a_transport_failure_changed_after_it_was_built_is_api_error` |
| **AC(5) LM-2** | `test_ac5_lm2_json_with_text_before_and_after_is_read`（3 步驟）；`..._the_outputs_are_the_planner_types_with_the_reply_values`；`test_ac5_lm2_a_bad_reply_is_invalid_output_and_is_not_retried`（46 例：重複鍵（含巢狀）、`NaN`、`Infinity`、`-Infinity`、`1e999`、`30.0`、`true`、範圍外、enum 外、多出欄位（頂層與巢狀，含 `lat`）、缺欄位、錯型別、`to_duration_min` 與 `kind` 不一致、空字串、600 字元以上、沒有 JSON、`} {`、極深的巢狀、lone surrogate；每例 transport 呼叫 1 次）；`..._an_invalid_reply_through_the_anthropic_transport_is_one_call`；`..._parse_reply_refuses_repeated_keys_nan_and_infinity_directly`；`..._the_output_schemas_are_closed_at_every_level`；`..._a_changed_public_schema_does_not_change_what_is_accepted`；`test_ac5_c5_an_empty_proposal_is_a_well_formed_replan_output` |
| **AC(6) LM-6、S22** | `test_ac6_lm6_s22_a_leaky_input_is_privacy_block_and_nothing_is_sent`（15 例：行程描述的座標對、5 位小數、`.gpx`、路徑、磁碟代號、零寬字元的座標；詞彙表的名稱、別名、道路入口名稱、出發錨點名稱；檢查點標籤（含零寬字元）、期限名稱；道路名稱、加油站名稱——scripted transport 的 `sent` 為空，`AnthropicTransport` 的工廠與 `create` 都是 0）；`..._text_problem_on_both_views`（20 例，含全形）；`test_r33_pln5_1_the_hidden_leaks_are_caught_only_by_the_second_view`（9 例：`\u200b`、`★`、組合重音、`\u200d`、表情符號，只有第二種看法命中）；`..._ordinary_text_passes`（17 例：`台 9 線`、`國道 3 號`、`11/28 出發`、`去/回`、`84.0`、`330`、`加油站（RS-…-CP03）` 等）；`..._every_forbidden_key_is_refused_anywhere`（14 鍵 × 巢狀、大寫、全形）；`..._the_forbidden_keys_are_lm6s_list`；`..._what_is_not_plain_json_is_refused`（7 例）；`..._only_a_dict_payload_is_checked_and_deep_nesting_is_refused`；`..._an_extra_or_forbidden_key_is_privacy_block_by_the_whitelist`（3 步驟）；`..._an_input_changed_after_it_was_built_is_checked_again`；`test_s22_everything_sent_passes_lm6_and_the_whitelist`（3 步驟）；`test_s22_the_system_prompts_pass_lm6` |
| **AC(7) LM-9** | `test_ac7_lm9_the_understand_input_has_only_the_listed_fields`（PLN-2 的合成詞彙與錨點）；`..._the_replan_input_from_pln4_has_only_the_listed_fields`（以 `plan_rounds` 在 PLN-3 的合成來回路線上產生的真正 `ReplanInput`，即 PlanResult 各輪的 RP-7 部件）；`..._the_explain_input_from_plan_result_parts_has_only_the_listed_fields`（由 `tests/test_plan_con2.py` 的合成 PlanResult 的推薦候選、路線摘要與期限組成）；鍵集合逐層比對；`test_ac7_the_builders_take_only_their_type_and_echo_nothing` |
| **AC(8) LM-10、E-7** | `test_ac8_lm10_each_prompt_has_the_listed_elements_and_the_full_schema`（3 步驟：共通 11 個元素＋各步驟元素；`輸出的 JSON Schema：` 之後的文字以 `json.loads` 解析後等於該步驟的 output schema）；`..._the_prompts_are_traditional_chinese_constants`；`test_ac8_e7_wording`（6 檔：禁用詞只出現在 EXPLAIN 的三條否定規則中；另掃英文用語）；`test_ac8_e7_the_scanner_sees_the_explain_rules` |
| **AC(9)** | `test_e9_ast_llm_modules_import_only_what_lm_allows_and_ac9_no_log_no_file`（6 檔：沒有 `open`、`print`、檔案寫入、`logging`、`pathlib`、`io` 等；`.environ` 只在 `transport.py`） |
| **AC(10) E-4** | autouse fixture `no_network_no_llm`（`socket.socket.connect`、`socket.create_connection` 拋出例外；`anthropic` 換成計數的假模組，結束時計數必須是 0）；`test_e4_the_network_guard_is_in_effect`；`test_e4_the_anthropic_client_counter_is_in_effect` |
| R-29-PLN5-1 | `test_r29_pln5_1_lm6_uses_the_plan_and_guard_functions_themselves`（`privacy` 中的四個名稱就是 `plan`／`guard` 的函式物件；每個樣本只被一個函式命中）；`test_r29_pln5_1_replacing_one_function_in_privacy_changes_the_result`（4 例）；`test_r29_r33_pln5_1_privacy_has_no_second_copy_of_the_checks`（沒有 `re`、沒有類別清單、沒有 `.gpx`／`/`／`\` 常數） |
| R-33-PLN5-1、CL-PLN-8 | `test_r33_pln5_1_the_hidden_leaks_are_caught_only_by_the_second_view`；`test_r29_r33_pln5_1_privacy_has_no_second_copy_of_the_checks`（`PV._without_hidden is guard._without_hidden`；它不在 `guard.__all__` 或 package 的 `__all__`）。`guard.py` 沒有修改：第 8 節 E-5 的 diff |
| CL-PLN-9 | `test_cl_pln_9_composed_accents_and_other_scripts_are_a_known_limit`（`ride.g\u0301px`、`C\u0301:\…`、西里爾字母的 `ride.gрх` **不被擋下**，記錄已知限制；模組說明寫明 CL-PLN-9） |
| R-32-PLN5-1、R-32-PLN5-2 | AC(8) 的 EXPLAIN 元素（數字原樣、HH:MM、ASCII、不加正負號與千分位、不寫輸入沒有的數字、`road_names`／`refuel_names` 原樣複製、不單獨寫識別碼、數字開頭或結尾的名稱前後的標點、只有數字與標點的道路名稱的位置、「、」分隔、不接單位或量詞、零寬字元與其他文字系統的數字）；`test_r32_pln5_2_the_explain_builder_keeps_the_cl_pln_4_lists_as_given`（`330`、`1`、`00`、`84.0`、`加油站（RS-0a1b2c3d4e-CP03）` 照順序送出，空清單照送）。提示的實際效果 **NOT VERIFIED**（W-PLN-LIVE） |
| R-34-PLN5-1 | AC(8) 的 UNDERSTAND 元素；`test_understand_a_turnaround_via_code_is_invalid_output_in_interpret`（以 `turnaround` 為途經點代號時，PLN-2 的 `interpret` 判為 `invalid_output`，CL-PLN-12） |
| R-34-PLN45-1 | `test_r34_pln45_1_the_llm_part_defines_no_second_copy_of_the_planner_types`；AC(1)、AC(5) 的輸出型別檢查 |
| R-36-PLN5-1、CL-PLN-17 | AC(8) 的 REPLAN 元素（`outbound` 包含折返點本身、`return` 從折返點之後開始、整數分鐘、`to_duration_min` 1～600）；`test_r36_pln5_1_the_replan_schema_keeps_to_duration_min_1_to_600`；AC(5) 的 `0`、`601`、`30.0`、`"30"` |
| #36 C-4 | `test_c4_c5_pln4_ends_as_its_ticket_says_with_the_llm_step`（`TransportFailure`、不合格的回覆、拋出例外的 transport → PLN-4 `no_valid_change`）；`test_c9_...`（合格的回覆以 PLN-2 型別到達 PLN-4） |
| #36 C-5 | `test_c4_c5_...[{"changes": []}]` → `not_materially_different`；`test_ac5_c5_an_empty_proposal_is_a_well_formed_replan_output` |
| #36 C-9 | `test_c9_pln4_replan_input_passes_the_real_lm6_and_reaches_the_transport`：`plan_rounds` 產生的兩份 `ReplanInput` 經 `LlmPlanner` 的真正 LM-6 與白名單後送出（`outgoing_problem` 為 False，送出的文字不含路段座標）；`add_refuel` 的回覆被 PLN-4 套用為第 1 輪的變更 |
| #36 C-12 | `Factory`（假的 `client_factory`）計數每一次 client 建立與參數；見 AC(2)、AC(3) |
| R-34-PLN-1、CL-PLN-10 | `test_r34_pln_1_the_names_are_in_the_submodules_all_and_not_in_the_package`；`planner/__init__.py` 與既有測試沒有修改（E-5）；PLN-1、PLN-2 的既有 E-9 測試照舊通過（E-1） |
| CL-PLN-11（E-9） | `test_e9_ast_llm_modules_import_only_what_lm_allows_and_ac9_no_log_no_file`（6 檔）；`test_e9_the_llm_import_checker_catches_what_it_must`；`test_e9_ast_anthropic_is_imported_only_inside_the_client_function`（唯一的 `import anthropic` 在 `transport._sdk_client` 內）；`test_e9_nothing_outside_planner_llm_imports_it`（`src/moto_copilot` 中 `llm/` 以外的全部 `.py` 與 `app/`）；`test_e9_python_isolated_import_of_each_llm_module_loads_no_sdk_and_no_http`（6 個模組各自 `python -I -c`，子行程自己把 `src` 放進 `sys.path`；`sys.modules` 沒有 `anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`、`urllib.request`、`http.client`、`socket`、`ssl`、`experiments`、`moto_copilot.routing`／`routes`／`pace`／`ingest`）；`test_e9_the_package_import_still_does_not_load_the_llm_part` |
| PLN-2 的接線（E-8） | `test_understand_output_is_read_by_pln2_interpret_and_the_clarification_passes_e8`（`LlmPlanner` 的 UNDERSTAND 輸出經 `interpret` 得到 ClarificationRequest，`plan.validate_plan_response` 為 `[]`） |
| DD-CON-2、CL-PLN-14 | `test_dd_con_2_reprs_and_errors_show_no_value`；`test_dd_con_2_an_invalid_reply_is_not_kept_anywhere` |
| LF | `test_lf_line_endings`（7 個新檔：索引 `i/lf`，blob 沒有 CR） |

## 8. E-1、E-3～E-9

- **E-1**：full pytest 在 subject `d6b34ff` 的工作目錄（除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）：`9850 passed in 154.87s`，沒有 xfail／skip。完整輸出在第 11 節。（`d2ee35b` 上是 `9851 passed`，即 BASE 的 R2 `9471 passed` 加上本 Ticket 的 380 個；`d6b34ff` 移除其中一個，剩 379 個。）
- **E-2**：第 7 節。
- **E-3**：測試資料都是合成的：PLN-2 的合成詞彙（`合成山莊`、`合成湖`、`合成寺`、`合成公路`）、PLN-3 的合成路線（以公式產生、約北緯 0 度、東經 0 度的海面）、`tests/test_plan_con2.py` 的合成 PlanResult、合成的代號（`RS-0a1b2c3d4e-CP0n`）與時間。用來測試 LM-6 的「座標」是固定的合成字串（`24.1234, 120.5678` 等，與 #29～#36 的測試相同），不是任何真實位置。diff 中沒有真實軌跡、住家附近的座標或私人位置。
- **E-4**：每一個測試都在 autouse fixture 下執行（網路的兩個入口拋出例外；`anthropic` 是計數的假模組）。測試結束時計數都是 0，即**測試期間沒有建立 `anthropic.Anthropic`**；兩個 E-4 測試證明守門生效。唯一模擬預設工廠的測試（`test_ac2_lm3_the_default_factory_imports_the_sdk_only_when_a_client_is_made`）換上的是只記錄參數的假模組，不是 SDK。其他測試都以假的 `client_factory` 或 scripted transport 進行。
- **E-5**：`git diff --stat 30ea774..d6b34ff`：

  ```text
   .../records/run/run-20261120-oc1-run4.md           |    3 +-
   src/moto_copilot/planner/llm/__init__.py           |   24 +
   src/moto_copilot/planner/llm/budget.py             |  171 +++
   src/moto_copilot/planner/llm/privacy.py            |  106 ++
   src/moto_copilot/planner/llm/prompts.py            |  273 ++++
   src/moto_copilot/planner/llm/steps.py              |  368 +++++
   src/moto_copilot/planner/llm/transport.py          |  227 +++
   tests/test_planner_pln5.py                         | 1443 ++++++++++++++++++++
   8 files changed, 2614 insertions(+), 1 deletion(-)
  ```

  run record 的那一列是 Orchestrator 的 record-only commit `dc4cc0d`，不是本 Executor 的修改。`git diff --name-only 30ea774..d6b34ff -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 為**空**（FM-6）。`git diff --name-only 30ea774..d6b34ff --` 對 `plan`、`validator`、`sources`、`routes`、`routing`、`experiments`、`app`、`DESIGN.md`、`README.md`、`docs/spec`、`docs/ui`、`prototype`、`pyproject.toml`、`tests/conftest.py`、`planner/__init__.py`、`planner/guard.py`、`planner/types.py`、`planner/replan.py`、`ANALYSIS_PLAN.md` 也是**空**。
- **E-6**：第 9 節。
- **E-7**：`test_ac8_e7_wording`（6 個 llm 檔）。提示中的禁用詞只在三條否定規則中（LM-10 要求的禁止句）。本 worklog 與模組說明都不把 scripted／mock 的結果寫成 LLM 的實際表現、AB-1／AB-9 的實際執行或 E2 的結果。
- **E-8**：本 Ticket 不產生 PlanResult；唯一產生的 ClarificationRequest（經 PLN-2 的 `interpret`）通過 `plan.validate_plan_response`。
- **E-9**：第 7 節 CL-PLN-11 列；`import moto_copilot.planner` 不載入 `anthropic` 與 `moto_copilot.planner.llm`；每一個 llm 模組的匯入都不載入 `anthropic`（環境中裝有 `anthropic` 2.8.0，子行程沒有載入它）。

## 9. E-6：H-1、H-2、H-3 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節的清單）

**H-1（判定 3.1 第 1～4 項）。**

| 項目 | 結果與證據 |
| --- | --- |
| diff 與新檔中沒有憑證值 | `grep -rnE "sk-ant\|api_key\|ANTHROPIC_API_KEY"` 在 `src/moto_copilot/planner/llm` 沒有結果；測試檔只在斷言中寫出變數名稱；AST 測試確認程式碼常數沒有 `.env`、`ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN` |
| 憑證的解析 | 由 SDK 自己進行；程式不讀、不印、不傳遞任何金鑰（預設工廠只傳 `base_url`、`max_retries`、`timeout`）；唯一讀取的環境變數是 `ANTHROPIC_BASE_URL`（AST） |
| 端點不能被環境變數或設定轉向 | client 一律以 `base_url="https://api.anthropic.com"` 建立；環境變數指向其他 scheme／host／port 時不建立 client（12 種寫法 × 3 步驟）；建立後核對 `client.base_url`，每次呼叫前重新核對 |
| log、例外、evidence 不輸出憑證或 header | 沒有 log、`print`、檔案寫入（AST）；client 的例外與回應的內容不保存在 `StepFailure`、transport 或任何 `repr`；`sys.exc_info()` 在步驟之後已清空 |
| 付費呼叫有上限、超出前停止 | 沒有 `SpendAuthorization` 不能建立 transport；`src` 與 `app/` 中沒有任何地方建立它（AST）；最壞估計超過上限時不送出；累計以 `usage`（含 cache）計算；費用讀不到時以最壞估計入帳（D-4）；`max_retries=0`、沒有重試迴圈、沒有 fallback；一個步驟最多一次 `create` |
| `git ls-files` 不含 `.env`、`*.key` | `git ls-files -- '*.gpx' '*.fit' '.env' '*.key' 'data/*'` 計數為 0 |

殘餘：LM-4 的字元數估計對中文是否真的是 token 數的上限沒有以真實 API 驗證（C-1）；累計以 transport 為單位（C-2）。

**H-2（判定 3.2 第 3 項）。** 送給語言模型的內容在送出之前一律經過：LM-9 的建構函式（只輸出列出的欄位）→ input schema 白名單（每一層 `additionalProperties: false`）→ `privacy.outgoing_problem`（禁止的鍵、兩種看法上的四個判斷式、只接受 JSON 基本型別）。任一不合格就是 `privacy_block`，transport 與工廠的呼叫次數是 0（15 個洩漏案例 × 兩種 transport）。PLN-4 的真正 `ReplanInput` 經過同一道檢查後送出，送出的文字不含路段座標（C-9）。重用的函式是 `plan` 與 `guard` 的同一個函式物件，沒有第二份（R-29-PLN5-1、R-33-PLN5-1）。已知限制：CL-PLN-9（ASCII 以外寫法的檔名與路徑）、樣式比對擋不住以地名或敘述透露的位置、數值欄位不做字串檢查（C-7）——都寫在 `privacy.py` 的模組說明。真實私有資料上的效果 NOT VERIFIED（RB-7，acceptor）。

**H-3（判定 3.3 第 3、4 項）。** 模組說明、提示、測試說明與本 worklog 都寫明：scripted／mock 的結果只表示程式對那些回覆的處理，不是 LLM 的實際表現、不是 AB-1／AB-9 的實際執行、不是 E2 的結果；提示的實際效果沒有以真實 API 驗證（W-PLN-LIVE，NOT RUN）。EXPLAIN 提示要求不把保守估計稱為百分位數、不把降雨提醒寫成官方警特報、不與 Google Maps 或一般導航比較準確度；`test_ac8_e7_wording` 確認禁用詞只出現在這三條否定句中。

## 10. Mutation checks（暫時性；self-verification，不是 audit）

### 10.1 方法

scratchpad 的 `mutate_pln5.py` 對 `src/moto_copilot/planner/llm/` 的檔一次套用一個字串替換，執行 `pytest -q -x -p no:cacheprovider tests/test_planner_pln5.py`，exit code 非 0 為 KILLED，之後還原。結束時以 SHA-256 核對 6 個檔都已還原（`restored: True`）。腳本不在交付內。

### 10.2 結果（43 項：39 KILLED、1 項補測試後 KILLED、3 項等價）

| ID | 變更 | 結果（第一個失敗的測試） |
| --- | --- | --- |
| M-01 | 請求加入 `thinking: {type: disabled}` | KILLED（`test_ac1_..._five_arguments`） |
| M-02 | effort 改為 `high` | KILLED（同上） |
| M-03 | `max_retries = 2` | KILLED（`..._fixed_arguments`） |
| M-04 | `timeout = 600.0` | KILLED（同上） |
| M-05 | 不檢查 `ANTHROPIC_BASE_URL` | KILLED（`..._another_endpoint_...`） |
| M-06 | 不檢查 port | KILLED（`:8443`） |
| M-07 | 不核對 `client.base_url` | KILLED |
| M-08 | 不做預算檢查 | KILLED（`..._is_budget`） |
| M-09 | 預算只比累計、不加最壞估計 | KILLED |
| M-10 | usage 不含 cache 的 token | KILLED |
| M-11 | 例外時不以最壞估計入帳 | KILLED |
| M-12 | 不核對 `model` | KILLED |
| M-13 | `refusal` 不對到 `refusal` | KILLED |
| M-14 | 例外後重試一次 | KILLED（`create` 2 次） |
| M-15 | 不拒絕重複鍵 | KILLED |
| M-16 | 拿掉 `parse_constant` | **SURVIVED（等價）**：output schema 沒有 `number`，`NaN` 一定被 strict integer 或 `additionalProperties` 擋下 |
| M-17 | 拿掉 strict integer（`5.0` 被 schema 接受） | 第一次 SURVIVED（`planner.types` 也拒絕 `5.0`）；**加入** `parse_reply` 直接斷言 `5.0`、`true` 不合格的測試後 KILLED（重跑確認） |
| M-18 | 不做 LM-6 | KILLED |
| M-19 | 不做白名單 schema | KILLED |
| M-20 | 只有第一種看法 | KILLED |
| M-21 | 不呼叫 `has_high_precision_decimal` | KILLED |
| M-22 | `starts_like_path` 只看整段 | KILLED |
| M-23 | 禁止鍵逐字比對 | KILLED |
| M-24 | 拿掉深度上限 | KILLED |
| M-25 | 接受 `str` 的子類別 | **SURVIVED（等價）**：`text_problem` 自己的 `type(text) is str` 檢查拋出，`outgoing_problem` 視為有問題 |
| M-26 | transport 的例外不被攔下 | KILLED |
| M-27 | 不重新核對 `TransportFailure.reason` | KILLED |
| M-28 | 提示拿掉 `leg` 的說明 | KILLED |
| M-29 | 提示拿掉「名稱後面不接單位或量詞」 | KILLED |
| M-30 | EXPLAIN 提示不附 Schema 全文 | KILLED |
| M-31 | 在模組頂層 `import anthropic` | KILLED（AST） |
| M-32 | 另讀 `ANTHROPIC_API_KEY` | KILLED（AST） |
| M-33 | 不拒絕 lone surrogate | KILLED |
| M-34 | 取第一個 `}` | KILLED |
| M-35 | `cap_usd = 0` 可以建立 | KILLED |
| M-36 | 授權以 `isinstance` 判定 | **SURVIVED（等價）**：`SpendLedger` 以 `type(...) is SpendAuthorization` 再檢查一次，子類別仍是 `TypeError` |
| M-37 | UNDERSTAND 提示的 `turnaround` 句改寫 | KILLED |
| M-38 | EXPLAIN 提示中保守估計的否定規則改成不含否定的肯定句 | KILLED |
| M-39 | UNDERSTAND 輸入多一個 `lat` 鍵 | KILLED |
| M-40 | 建立 client 後不核對端點 | KILLED |
| M-41 | 讀不到的 usage 不入帳 | KILLED |
| M-42 | `road_names` 排序去重 | KILLED |
| M-43 | 不檢查鍵 | KILLED |

### 10.3 `d6b34ff` 的修正

`d2ee35b` 中的 `test_r33_pln5_1_guard_py_is_not_changed_by_this_ticket` 以 `git diff --quiet 30ea774` 斷言 `guard.py` 與 `planner/__init__.py` 沒有變更。它釘住本 Ticket 的 BASE：之後任何經授權修改 `guard.py` 的 Ticket 都會使它失敗，而那張 Ticket 又不得修改既有測試。所以移除它；「本 Ticket 沒有修改」的證據改由 E-5 的 diff 承載（第 8 節）。沒有其他變更；移除後 full pytest `9850 passed`。

## 11. E-1：full pytest（subject `d6b34ff`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

指令：`.venv/Scripts/python.exe -m pytest -q`（repo 根目錄，Git Bash）。

```text
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
..........................................................               [100%]
9850 passed in 154.87s (0:02:34)
```

## 12. Concerns（都不阻擋）

| ID | 內容 | Owner |
| --- | --- | --- |
| C-1 | LM-4 的最壞估計把「字元數」當成輸入 token 的上限。中文提示與行程描述的 token 數可能多於字元數，所以實際費用可能超過估計，累計可能在最後一次呼叫時略為超過上限。照 LM-4 實作；以真實 token 數核對屬 W-PLN-LIVE | **DA**（LM-4 是否改用較保守的估計，例如 UTF-8 位元組數）；在任何真實呼叫之前 |
| C-2 | 累計以 `AnthropicTransport` 為單位；以同一個 `SpendAuthorization` 建立兩個 transport 時，各自有自己的累計。LM-4 沒有寫累計的範圍 | **DA**（LM-4 的累計範圍）；PLN-6／G-APP 在 W-PLN-LIVE 時一個授權只建立一個 transport |
| C-3 | D-4：費用讀不到時以最壞估計入帳（比 usage 多算，不會少算） | DA 知悉；SPEC-PLN 的 SIA 核對 |
| C-4 | D-3：`ANTHROPIC_BASE_URL` 空字串視為沒有值；`:443` 與大小寫不同的寫法視為同一端點；路徑不檢查；`urlsplit` 對前後空白的處理隨 Python 版本不同（本環境 3.11.2），但 client 一律以明確的 `base_url` 建立 | DA 知悉；SIA |
| C-5 | D-7：型別錯的請求是 `TypeError`（程式錯誤，不是 `StepFailure`）；PLN-6 只傳 PLN-2 的型別 | PLN-6 的 Executor |
| C-6 | D-9：LM-2 另外拒絕 lone surrogate；LM-2 的原文沒有列出 | DA 知悉；SIA |
| C-7 | LM-6 依原文只檢查「字串」：數值（例如 `start_fuel_pct` 的小數位數）不做文字檢查；鍵另外做了字串檢查（D-13） | **DA**（是否需要數值的規則）；SIA |
| C-8 | 提示的內容選擇（D-14、D-15）與實際效果沒有以真實 API 驗證；之後修改提示要在 worklog 記錄，凍結屬 G-E2 | **acceptor**（W-PLN-LIVE 的支出）；DA（G-E2、TI-PLN-E2-1） |
| C-9 | `UnderstandInput.free_text` 必須是 `str`；只有目標 GPX、沒有行程描述時是否呼叫 UNDERSTAND、送出什麼，由 PLN-6 決定 | PLN-6 的 Executor |
| C-10 | thinking 維持模型預設（adaptive）而 effort 是 `medium`：真實回應中 thinking block 被略過、`text` block 相接；SDK 對 `output_config` 的實際行為只讀過原始碼，沒有實際呼叫 | **acceptor**（W-PLN-LIVE）；之後的 Executor |
| C-11 | Mutation 的等價變異 M-16、M-25、M-36（第 10.2 節）：各自由另一層檢查承擔，沒有補測試 | SIA 知悉 |
| C-12 | `LlmPlanner` 對 PLN-6 的接線（AS-4 的 EXPLAIN 輸入由 CL-PLN-4 組成、RN-3 的呼叫次數、PLN-6 AC(5) 對每一份 transport 輸入的 LM-6）沒有在本 Ticket 驗證 | PLN-6 的 Executor；SPEC-PLN 的 SIA |

## 13. NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NR-37-LIVE | 真實 Anthropic API 呼叫：三個步驟的實際回應、提示的效果、拒答率、費用、Sonnet 5.5 對 LM-1 參數的實際行為 | **acceptor**（W-PLN-LIVE；RB-4、RB-3）。**BLOCKED／NOT RUN**。本 Ticket **沒有任何真實 API 呼叫**，沒有建立真的 `anthropic.Anthropic`，沒有網路請求，沒有讀 `.env` 或任何憑證，沒有讀 `ANTHROPIC_API_KEY` |
| NR-37-E2 | AB-1、AB-9 的實際執行；E1 Lite、E2 | **acceptor**。NOT RUN；沒有執行 `experiments/` 下任何腳本 |
| NV-37-PRIVATE | LM-6 在私有騎乘資料、住家位置與真實使用分布上的效果 | **acceptor**（RB-7）。NOT VERIFIED；沒有讀取、列出或搜尋 `data/` |
| NV-37-ALL | 「所有輸入」的全稱保證 | 不宣稱；只限於第 7、10 節實際測過的案例 |
| NV-37-BIND | 本 Executor 全程的 binding | **Orchestrator**（第 2 節的自我觀測：155 則 (`claude-opus-5-5`, `high`)） |
| NV-37-ISSUE | GitHub Issue #37 的遠端現況 | **Orchestrator**；沒有連網，以 pack 原文的 SHA-256 比對 |
| NV-37-MUT | 第 10 節的 mutation 由 reviewer 重做 | —（self-verification evidence，不是 gate） |

## 14. 交付與 remaining work

- 程式與測試：`d2ee35b`、`d6b34ff`（branch `oc1-run4-pln`）；本 worklog 在之後的 record-only commit。沒有 push、沒有 PR、沒有合併。
- Commit 前確認暫存清單不含 `.env`、GPX、`data/`、`docs/review/ui-delta-review-20261120.zip` 與 run record。
- Remaining：independent audit（R1）由 Orchestrator 依 Bindings 第 3.7 節派工；第 12 節的 concerns 由各 owner 處理；W-PLN-LIVE 需要 acceptor 的支出授權。
