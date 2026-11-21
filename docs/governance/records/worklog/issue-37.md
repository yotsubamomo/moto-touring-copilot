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

## 15. Targeted correction：R1-37-01、R1-37-02 與 DA 的 R-37-1～R-37-6（cycle 1，R1 之後）

本節只追加，上文各節不改；與上文不同的地方以本節為準。

### 15.1 依據與 subject

| 項目 | 內容 |
| --- | --- |
| R1 | `docs/governance/records/audit/issue-37-c1-r1.md`（Codex，commit `be05168`，SHA-256 `03536215ad5247aba538c2b560f6f61a0b4309e785bb490f5514950750c4f5be`，本 Executor 重算）。Subject `9472512`。**Verdict：BLOCKING**：R1-37-01、R1-37-02（都是 Medium、blocking）；RS-37-01～03 交 DA |
| DA | `docs/governance/records/decisions/decision-20261121-issue37-qda.md` 與 `derivation-spec-pln.md` §13 的 CL-PLN-19～21（commit `e3b6a90`，record 的 SHA-256 `28197cb6927c1017430106b20cf95796f0aadf7424e92af3b88570b9d342622e`，本 Executor 重算）。要求 R-37-1～R-37-6 |
| Correction subject | 程式與測試 **`dd5f1fa`**；本節在之後另一個 record-only commit |
| Executor binding | 同一 Executor 續派：agentId `a82b61a5cf5253ec0`；撰寫本節時 {(`claude-opus-5-5`, `high`): 237}，集合只有一個元素（自我觀測，全程核對交 Orchestrator） |
| Bounded assignments | 沒有派任何 subagent |
| API | **沒有任何真實 API 呼叫**；沒有建立真的 `anthropic.Anthropic`；沒有讀 `.env`；沒有讀 `ANTHROPIC_BASE_URL` 以外的環境變數；沒有網路 |

### 15.2 R1-37-01：公開錯誤出口的例外鏈

**修正。** `planner/llm/__init__.py` 新增私有的 `_no_chain`（與 `planner/replan.py` 已審的做法相同）：包住的函式拋出的例外以同一個物件再拋出，`__cause__`、`__context__` 都清為 `None`。例外的種類不變（TypeError／ValueError 照舊，不轉成 `privacy_block`、成功或 Outcome）。它包住本 Ticket 新增的全部公開錯誤出口：

- `steps.py`：`understand_payload`、`replan_payload`、`explain_payload`、`parse_reply`、`LlmPlanner.__init__`、`.understand`、`.replan`、`.explain`；
- `transport.py`：`TransportFailure.__post_init__`、`AnthropicTransport.__init__`、`.send`；
- `budget.py`：`worst_case_usd`、`SpendAuthorization.__post_init__`、`SpendLedger.__init__`、`ledger_for`；
- `privacy.py`：`text_problem`。

`_no_chain` 是 `planner/llm/` 內唯一的一份，各子模組以 `from . import _no_chain` 匯入；`planner/replan.py` 沒有改動。

**Evidence。**
- `test_r1_37_01_public_errors_leave_with_no_chain_while_the_caller_handles_an_exception`（20 個出口，含 builder 遇到被刪除的欄位時的 AttributeError）：每一個都在呼叫端 `except RuntimeError(<含合成座標與路徑的 sentinel>)` 之中呼叫，斷言例外種類不變、`__cause__` 與 `__context__` 都是 `None`，`traceback.format_exception`、`repr`、`str`、`args` 都不含 sentinel。
- `test_r1_37_01_the_regression_check_sees_a_chain_when_there_is_one`：沒有包住的 raise 會被這個檢查抓到，證明檢查不是盲的。
- `test_r1_37_01_every_public_function_that_raises_is_wrapped_by_no_chain`：AST 檢查 `planner/llm` 中每一個含 `raise` 的公開函式或 dunder 都有 `_no_chain`（找到 16 個）。

**更正上文。**
- 第 5 節 D-7 寫「固定訊息的 `TypeError`，沒有例外鏈」。在 `9472512` 上，這只在呼叫端沒有正在處理例外時成立，R1 的反例推翻了全稱的寫法。自 `dd5f1fa` 起才在兩種情形下都成立，以本節的測試為證。
- 第 12 節 C-5 的處置改為：型別錯的請求維持 `TypeError`（程式錯誤）；無鏈的要求由 R1-37-01 修正（本節）；PLN-6 只傳既有型別仍是接線責任。

### 15.3 R1-37-02：建構 client 時的例外

**修正。** `transport.py` 的 `_client_or_none` 改為 `_client_or_failure`：
- factory 或 SDK 在建構時拋出任何 `Exception`：`api_error`。不保留訊息與鏈，不重試，不呼叫 `create`，ledger 不入帳（沒有送出）。
- factory 回傳 `None`，或 client 的 `base_url` 不是官方主機：`not_configured`（LM-3 的第二種情形）。
- `ANTHROPIC_BASE_URL` 指向其他主機：照舊在建立 client 之前就 `not_configured`（第一種情形）。

模組說明同步更新。

**Evidence。**
- `test_r1_37_02_a_factory_that_raises_is_api_error_and_keeps_nothing`（3 個步驟）：注入的 factory 拋出例外 → `api_error`；factory 呼叫 1 次；`usage()` 全為 0；`repr` 中沒有訊息。
- `test_r1_37_02_a_fake_sdk_whose_construction_raises_is_api_error`：經真正的預設 `_sdk_client`；假的 `anthropic.Anthropic` 收到三個固定參數後拋出 → `api_error`，沒有 usage 紀錄。
- `test_r1_37_02_without_an_importable_sdk_the_default_factory_is_api_error`。
- `test_r1_37_02_not_configured_is_still_given_for_the_two_lm3_cases`：LM-3 的兩種情形仍是 `not_configured`，其中環境變數的情形 factory 呼叫 0 次。

### 15.4 R-37-1～R-37-5

| ID | 修正 | 測試 |
| --- | --- | --- |
| R-37-1（CL-PLN-19） | `worst_case_usd`：輸入 token ＝ `system` 與送出的 JSON 文字的 UTF-8 位元組數＋`INPUT_RESERVE_TOKENS`（256），輸出 ＝ 4096。lone surrogate 以 `surrogatepass` 計 3 個位元組，計數不會失敗。`usage` 的費用大於事前的最壞估計時，照實入帳，並使該 ledger 停止：之後一律 `budget`；`UsageTotals.stopped` 回報此狀態。模組說明寫明：這是估計、不是帳單；位元組上界與 256 的保留量 NOT VERIFIED | `test_r37_1_the_worst_case_is_the_utf8_bytes_plus_256_and_4096_output_tokens`；`test_r37_4_i_a_chinese_input_is_counted_in_bytes`（100 個中文字 → 300 位元組＋256；transport 實際入帳的估計等於 prompt 與 JSON 文字的位元組數＋256）；`test_r37_4_iii_a_cost_above_its_estimate_stops_the_authorization`（下一次是 `budget`，factory 與 `create` 的呼叫次數都不增加）；`test_r37_4_iii_a_cost_equal_to_its_estimate_does_not_stop` |
| R-37-2（CL-PLN-20） | `budget.ledger_for(authorization)`：以物件識別（`id`）對應到唯一的 `SpendLedger`，並保存物件本身，所以在行程存活期間識別不會被其他物件重用。`SpendLedger` 只能由 `ledger_for` 建立（私有 key）。`AnthropicTransport` 使用 `ledger_for(authorization)`；`usage()` 回傳該授權的總累計 | `test_r37_4_ii_two_transports_of_one_authorization_share_the_total`（R1 的 probe 反轉：第二個 transport 在送出前就 `budget`，factory 呼叫 0 次；之後再建的第三個也是 `budget`）；`test_r37_4_ii_two_authorizations_have_independent_totals`（兩份欄位相同、但是不同物件的授權，各自累計）；`test_r37_2_a_ledger_is_only_given_by_ledger_for` |
| R-37-3（CL-PLN-21） | `steps._outgoing_text`：`json.dumps(payload, ensure_ascii=False, allow_nan=False)` 之後，對整份文字再呼叫 `privacy.text_problem`（兩種看法）；成立時 `privacy_block`。不取整、不修改數值 | `test_r37_3_a_number_with_5_or_more_decimals_is_privacy_block`（`12.345678`、`33.333333333333336`、`0.12345`、`99.99999`；scripted transport 與 `AnthropicTransport` 的呼叫次數都是 0）；`test_r37_3_ordinary_numbers_are_sent_unchanged`（`50`、`50.5`、`12.3456`、`0`、`100`、`0.0`，原值原型別送出）；`test_r37_3_the_serialized_text_check_is_text_problem_on_the_json_text`；`test_r37_3_known_side_effect_a_json_escape_after_white_space_is_refused`（C-13） |
| R-37-4 | (i)～(v) 見上列與 15.2、15.3 | — |
| R-37-5 | 只改 `src/moto_copilot/planner/llm/`、`tests/test_planner_pln5.py` 與本 worklog；沒有任何產品入口建立 `SpendAuthorization`（`test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization` 照舊通過）；沒有 API 呼叫；FM-6 不觸及（15.7） | — |
| R-37-6 | 本節；C-1、C-2、C-7 的處置見 15.8 | — |

### 15.5 改動的既有斷言（`tests/test_planner_pln5.py`，都是本 Ticket 自己的測試）

| 原測試（`9472512`） | 改動 | 依據 |
| --- | --- | --- |
| `test_ac2_lm3_a_factory_that_raises_is_not_configured_and_keeps_nothing` | 改名為 `test_r1_37_02_a_factory_that_raises_is_api_error_and_keeps_nothing`，並以 3 個步驟參數化；`not_configured` 改為 `api_error`；另斷言 factory 呼叫 1 次、`usage()` 全為 0 | R1-37-02、DA 2.4 |
| `test_ac2_lm3_without_an_importable_sdk_the_default_factory_is_not_configured` | 改名為 `test_r1_37_02_without_an_importable_sdk_the_default_factory_is_api_error`；`not_configured` 改為 `api_error`；另斷言 `usage().calls == 0` | R1-37-02 |
| `test_ac3_lm4_the_worst_case_is_the_characters_and_4096_output_tokens` | 改名為 `test_r37_1_the_worst_case_is_the_utf8_bytes_plus_256_and_4096_output_tokens`；期待值由 `50 / 1e6 * 2.00 + …`（字元數）改為 `(60 + 30 + 256) / 1e6 * 2.00 + …`（位元組數＋256）；另斷言 `INPUT_RESERVE_TOKENS == 256` | R-37-1、CL-PLN-19 |
| `LLM_ALLOWED_PROJECT`、`LLM_ALLOWED_OTHER`（E-9 的匯入白名單） | `budget.py`、`privacy.py`、`steps.py`、`transport.py` 加入 `moto_copilot.planner.llm._no_chain`；`__init__.py` 加入 `functools`。其他項目不變 | R1-37-01 的單一 helper |

其他既有斷言沒有改動。`test_ac3_lm4_the_total_grows_…`、`test_ac3_lm4_an_unreadable_usage_…`、`test_ac3_lm4_a_call_that_raised_…` 的期待值都由 `B.worst_case_usd` 計算，所以自動依新公式；它們的斷言文字沒有改。`UsageTotals` 新增欄位 `stopped`，預設 `False`，所以既有的 `B.UsageTotals(0, 0, 0, 0, 0.0)` 比較不變。

### 15.6 Mutation checks（暫時性；self-verification，不是 audit）

方法同第 10.1 節（scratchpad 的 `mutate_pln5_c1.py`、`mutate_m14.py`；結束時以 SHA-256 核對已還原，`restored: True`），測試是 `dd5f1fa` 的 `tests/test_planner_pln5.py`（423 個）。

- **原有的 43 項：** 39 項 KILLED，與第 10 節相同。M-17 KILLED（第 10 節補上的測試）。M-40 依新的程式路徑改寫成「建立後不核對端點」，KILLED。M-14 的原樣式現在出現兩次（factory 的 `except` 與 `create` 的 `except` 用同一段註解），沒有套用；改以 `create` 那一行為錨點的 M-14b 重做，KILLED。等價的 M-16、M-25、M-36 仍存活，理由同第 10.2 節。
- **新增 14 項，全部 KILLED：**

| ID | 變更 | 第一個失敗的測試 |
| --- | --- | --- |
| N-01 | `_no_chain` 不清 `__context__` | `test_r1_37_01_public_errors_…[AnthropicTransport()]` |
| N-02 | `explain_payload` 拿掉 `_no_chain` | `test_r1_37_01_public_errors_…[a deleted field in a builder]` |
| N-03 | 建構例外改回 `not_configured` | `test_r1_37_02_a_factory_that_raises_is_api_error_…` |
| N-04 | 最壞估計改回字元數 | `test_r37_1_…` |
| N-05 | 拿掉 256 的保留量 | `test_r37_1_…` |
| N-06 | 費用超過估計時不停止 | `test_r37_4_iii_a_cost_above_…` |
| N-07 | `allows` 不看停止狀態 | `test_r37_4_iii_a_cost_above_…` |
| N-08 | `ledger_for` 每次都建立新的 ledger | `test_r37_4_ii_two_transports_…` |
| N-09 | 拿掉序列化文字的檢查 | `test_r37_3_a_number_…[12.345678]` |
| N-10 | `SpendLedger` 不檢查私有 key | `test_r37_2_a_ledger_is_only_given_by_ledger_for` |
| N-11 | `_no_chain` 只做到 `from None`（`__suppress_context__ = True`，`__context__` 仍保留） | `test_r1_37_01_public_errors_…` |
| N-12 | `send` 拿掉 `_no_chain` | `test_r1_37_01_public_errors_…[AnthropicTransport.send]` |
| N-13 | `text_problem` 拿掉 `_no_chain` | `test_r1_37_01_public_errors_…[text_problem]` |
| N-14 | `INPUT_RESERVE_TOKENS = 0` | `test_r37_1_…` |

### 15.7 E-1、E-5

- `git diff --stat e3b6a90..dd5f1fa`：

  ```text
   src/moto_copilot/planner/llm/__init__.py  |  27 ++-
   src/moto_copilot/planner/llm/budget.py    | 128 +++++++++---
   src/moto_copilot/planner/llm/privacy.py   |  16 +-
   src/moto_copilot/planner/llm/steps.py     |  29 ++-
   src/moto_copilot/planner/llm/transport.py |  54 +++--
   tests/test_planner_pln5.py                | 316 ++++++++++++++++++++++++++++--
   6 files changed, 495 insertions(+), 75 deletions(-)
  ```

- FM-6 的路徑（`contracts`、`ingest`、`pace`）與 `experiments` 的 `git diff --name-only e3b6a90..dd5f1fa` 為**空**。
- 下列路徑的 `git diff --name-only 30ea774..dd5f1fa` 也是**空**：`planner/__init__.py`、`guard.py`、`types.py`、`replan.py`、`understand.py`、`breaks.py`、`evaluate.py`、`profile.py`、`form.py`、`tests/test_planner_pln1.py`～`pln4.py`、`tests/conftest.py`、`plan/`、`app/`。
- `git ls-files -- '*.gpx' '*.fit' '.env' '*.key' 'data/*'` 計數為 0。`src/moto_copilot/planner/llm` 中沒有 `sk-ant`、`api_key`、`ANTHROPIC_API_KEY`。
- 完整 pytest：subject `dd5f1fa` 的工作目錄，除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外是乾淨的。結果 `9894 passed`，即 `d6b34ff` 的 `9850` 加上 44 個新測試；`tests/test_planner_pln5.py` 由 379 個增為 423 個。指令為 `.venv/Scripts/python.exe -m pytest -q`。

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
........................................................................ [ 18%]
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
........................................................................ [ 26%]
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
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 98%]
........................................................................ [ 99%]
..............................                                           [100%]
9894 passed in 151.69s (0:02:31)
```

### 15.8 Concerns 的處置（上文第 12 節；新增 C-13～C-16）

| ID | 處置 | Owner |
| --- | --- | --- |
| C-1 | **依 `decision-20261121-issue37-qda.md` 2.1（CL-PLN-19）解決**：已改為 UTF-8 位元組數＋256；費用超過估計時停止（R-37-1）。上界的假設與 256 的保留量 NOT VERIFIED（W-PLN-LIVE） | acceptor（W-PLN-LIVE 時以真實 token 數核對）；DA 知悉 |
| C-2 | **依同一 record 2.2（CL-PLN-20）解決**：一份授權物件在一個行程中只有一份累計，以它建立的全部 transport 共用（R-37-2）。跨行程的累計不由程式保證（Q-ACC-37-1） | acceptor（Q-ACC-37-1，在授權時決定）；W-PLN-LIVE 的入口（R-37-LIVE-1） |
| C-3 | 照舊（讀不到時以最壞估計入帳）；DA 2.1 第 2 點確認為現行做法 | — |
| C-5 | 見 15.2 的更正 | PLN-6 Executor（只傳既有型別） |
| C-7 | **依同一 record 2.3（CL-PLN-21）解決**：序列化之後的整份 JSON 文字也受 LM-6 檢查，數值欄位因此受檢；不取整（R-37-3） | G-APP（R-37-APP-1：出發油量的輸入元件只接受整數或一位小數） |
| C-4、C-6、C-8～C-12 | 不變（第 12 節；R1 第 8 節的判讀） | 同第 12 節 |
| C-13（新） | 兩份文字的讀法不同：DA record 2.3 在括號中只列 `has_coordinate_pair` 與 `has_high_precision_decimal`，而 R-37-3 寫「套用 `text_problem`」，2.3 本文也寫「與字串相同的檢查」。本 Executor 採較嚴格的 `text_problem`（含 `.gpx` 與路徑的檢查）。副作用：字串內「空白之後緊接 JSON 跳脫」會在序列化文字中形成以 `\` 開頭的片段，被路徑檢查擋下。例如行程描述 `去 "合成湖" 休息`，或空白之後換行。結果是 `privacy_block`（UNDERSTAND → `PlannerUnavailable`），只會多擋、不會漏送；以 `test_r37_3_known_side_effect_…` 記錄。若 DA 的原意只是那兩個數值判斷式，改法是只對序列化文字呼叫那兩個函式 | **DA**（確認 CL-PLN-21 要套用的判斷式）；G-APP 知悉 |
| C-14（新） | `json.dumps` 以指數寫出的極小或極大浮點數（例如 `1e-05`）不符合 `has_high_precision_decimal` 的小數寫法，所以不被擋下；它們不是座標的樣式 | DA 知悉；G-APP（R-37-APP-1 使出發油量不會出現這種值） |
| C-15（新） | lone surrogate 以 `surrogatepass` 計 3 個位元組。這是 UTF-8 長度規則的延伸；送出的文字通過 LM-6 之後仍可能含 lone surrogate，它是否會被 API 接受 NOT VERIFIED | DA 知悉；W-PLN-LIVE |
| C-16（新） | `ledger_for` 在行程存活期間保存每一份授權物件與其 ledger，以 `id` 對應、保留物件，所以識別不會被重用。這是 CL-PLN-20「行程內保存」的實作。測試會建立數百份；產品中，W-PLN-LIVE 的入口一次授權只建立一份（R-37-LIVE-1） | W-PLN-LIVE 的 Executor |

### 15.9 NOT VERIFIED／NOT RUN（補充第 13 節）

- NR-37-LIVE 不變：**沒有任何真實 API 呼叫**、沒有真的 SDK client、沒有網路、沒有支出。CL-PLN-19 的位元組上界、256 的保留量與費用估計對真實帳單的關係 NOT VERIFIED（acceptor，W-PLN-LIVE）。
- NV-37-BIND：本節的自我觀測（237 則）由 Orchestrator 核對。
- 第 15.6 節的 mutation 是 self-verification，不是 gate。
- 下一步：R2（H-1、H-2），由 Orchestrator 依 Bindings 第 3.7 節派工。沒有 push。

## 16. Targeted correction：DA 對 C-13 的裁決（R-37-7、R-37-8；cycle 1，R2 之前）

本節只追加，上文各節不改；與上文不同的地方以本節為準。

### 16.1 依據與 subject

| 項目 | 內容 |
| --- | --- |
| DA | `decision-20261121-issue37-qda.md` 第 8 節與 `derivation-spec-pln.md` §13 的 CL-PLN-22（commit `98c7e84`；record 的 SHA-256 為 `f2d17bb324cdcdd3a6d5bafa97f91679333ccc57d92dd2540af7a0ef9c3d4944`，本 Executor 重算）。C-13 依此裁決：序列化文字只做兩個數值判斷式；第 2.3 節、R-37-3、CL-PLN-21 的「與字串相同的檢查」是 DA 的措辭錯誤。C-14～C-16 維持 |
| Subject | 程式與測試 **`86fad88`**；本節在之後另一個 record-only commit |
| Executor binding | 同一 Executor：agentId `a82b61a5cf5253ec0`；撰寫本節時 {(`claude-opus-5-5`, `high`): 276}，集合只有一個元素（自我觀測，交 Orchestrator 核對） |
| API | **沒有任何真實 API 呼叫**；沒有真的 SDK client；沒有讀 `.env`；沒有網路 |

### 16.2 R-37-7：修正

- `privacy.py` 新增公開的 `serialized_problem(text)`。它在兩種看法上（NFKC，以及 NFKC 之後再經 `guard._without_hidden`）只呼叫 `plan.has_coordinate_pair` 與 `guard.has_high_precision_decimal`。
  - 不呼叫 `has_gpx_name`、`starts_like_path` 或 `text_problem`。
  - 錯誤出口有 `_no_chain`。
  - 已列入 `__all__`。
- `steps._outgoing_text` 的序列化檢查由 `text_problem(text)` 改為 `serialized_problem(text)`；`steps` 不再匯入 `text_problem`。
- 逐欄的 `outgoing_problem`（`.gpx`、路徑、座標、5 位小數、兩種看法、禁止的鍵）**不變**。
- 模組說明同步更新：`privacy.py`、`steps.py`，以及 `__init__.py` 的一行。

### 16.3 R-37-8：Evidence（`tests/test_planner_pln5.py`，439 個，全部 PASS）

| 要求 | 測試 |
| --- | --- |
| 含引號、換行、空白後接 JSON 跳脫的行程描述照常送出 | `test_r37_8_quotes_line_breaks_and_backslashes_in_the_trip_description_are_sent`（7 例），送出的 `free_text` 與原文相同：<br>• `去 "合成湖" 休息`<br>• `第一段\n第二段`<br>• `去合成湖 \n休息`<br>• `去合成湖 \x01休息`（序列化成空白之後的 `\u0001`）<br>• `去合成湖\t 休息`<br>• `去"合成湖"休息`<br>• `去合成湖\休息` |
| `start_fuel_pct = 12.345678` 仍是 `privacy_block` | `test_r37_8_a_fuel_value_with_6_decimals_is_still_privacy_block`：transport 呼叫 0 次。逐欄檢查本身不擋它（`outgoing_problem` 是 False），所以擋下的是序列化檢查。`test_r37_3_a_number_with_5_or_more_decimals_is_privacy_block`（4 例）照舊通過 |
| 字串欄位中的 `ride.gpx`、`/home/x`、座標對仍由逐欄檢查擋下 | `test_r37_8_gpx_paths_and_coordinates_in_a_string_are_still_refused_field_by_field`（6 例：`照 ride.gpx 走`、`去程 /home/x 休息`、座標對、`C:\rider\x`、空白後的單獨 `\`、`\\server\share`；`outgoing_problem` 為 True，transport 0）；既有的 `test_ac6_lm6_s22_a_leaky_input_is_privacy_block_and_nothing_is_sent`（15 例）照舊通過 |
| 序列化檢查只有兩個判斷式、兩種看法 | `test_r37_7_serialized_problem_is_only_the_two_number_predicates_on_both_views`：<br>• 數值與座標對命中；只有第二種看法才命中的兩例也命中；<br>• `ride.gpx`、JSON 跳脫的引號與換行、`C:\\x`、`12.3456`、`50.5` 都不命中；<br>• 把任一判斷式換成 False，它負責的樣本就不再命中 |
| 序列化檢查接在送出之前 | `test_r37_7_the_serialized_text_check_is_serialized_problem_on_the_json_text`：spy 收到的就是送出的那份 JSON 文字；`steps` 已沒有 `text_problem`；把它換成 True 時是 `privacy_block`，transport 呼叫 0 次 |
| R1-37-01 延續 | `PUBLIC_ERRORS` 加入 `serialized_problem`（21 個出口）；AST 測試確認它有 `_no_chain` |

### 16.4 改動的斷言（都是本 Ticket 自己的測試）

| 原測試（`dd5f1fa`） | 改動 |
| --- | --- |
| `test_r37_3_the_serialized_text_check_is_text_problem_on_the_json_text` | 改名為 `test_r37_7_the_serialized_text_check_is_serialized_problem_on_the_json_text`。spy 的對象由 `S.text_problem` 改為 `S.serialized_problem`。「spy 被使用」的斷言 `S.text_problem is not real` 改為 `not hasattr(S, "text_problem")` |
| `test_r37_3_known_side_effect_a_json_escape_after_white_space_is_refused` | 刪除，由 `test_r37_8_quotes_line_breaks_and_backslashes_in_the_trip_description_are_sent` 取代。同樣兩個輸入（`去 "合成湖" 休息`、`去合成湖 \n休息`）的期待由 `privacy_block` 反轉為照常送出；原本「無空白的引號照常送出」的案例保留在新測試中 |
| `PUBLIC_ERRORS` | 增加 `serialized_problem` 一列；既有各列不變 |

其他斷言沒有改動。

### 16.5 新發現：引號中的路徑（已知限制）

`去 "/home/x" 休息` 這類寫法：

- 逐欄檢查不擋。片段是 `"/home/x"`，以 `"` 開頭，不是路徑的開頭。GD-5 與 V-9 的判定相同。
- 在 `dd5f1fa` 上，它被擋下只是因為序列化文字上的路徑檢查碰巧命中（JSON 中的 `\"` 在空白之後）。CL-PLN-22 移除了那道檢查，所以現在會送出。
- 這屬於已知限制「與文字黏連或在括號中的路徑」（`decision-20261121-issue33-qda.md` 2.3、R-33-DOC-1）。以 `test_r37_8_a_path_in_quotes_is_the_known_limit_of_paths_stuck_to_other_text` 記錄：`text_problem`、`guard.check_free_text`、`outgoing_problem` 都不擋。
- 本 Executor 不自行擴大樣式。理由：要擴大，就必須同時修改 `plan` 的判斷式、V-9、GD 與 LM-6，那是另一份設計（同 record 2.3 末段）。見 C-17。

### 16.6 Mutation checks（暫時性；self-verification，不是 audit）

- 腳本是 scratchpad 的 `mutate_pln5_c2.py`；結束時以 SHA-256 核對，`restored: True`。測試是 `86fad88` 的 `tests/test_planner_pln5.py`（439 個）。
- 共 62 項：59 項 KILLED，3 項存活。
  - 前一次的 43＋14 項全部重做。M-14 以 M-14b 代替（理由見 15.6）。N-09 依新的程式改寫為 N-09b（拿掉序列化檢查），KILLED。
  - 存活的 3 項是等價的 M-16、M-25、M-36（理由同 10.2）。
- 新增 5 項，全部 KILLED：

| ID | 變更 | 第一個失敗的測試 |
| --- | --- | --- |
| P-01 | 序列化檢查改回完整的 `_view_problem`（含 `.gpx` 與路徑） | `test_r37_7_serialized_problem_is_only_the_two_number_predicates_on_both_views` |
| P-02 | 序列化檢查只有第一種看法 | 同上 |
| P-03 | 序列化檢查拿掉 `has_high_precision_decimal` | `test_r37_3_a_number_with_5_or_more_decimals_is_privacy_block[12.345678]` |
| P-04 | 序列化檢查拿掉 `has_coordinate_pair` | `test_r37_7_serialized_problem_…` |
| P-05 | `serialized_problem` 拿掉 `_no_chain` | `test_r1_37_01_public_errors_…[serialized_problem]` |

### 16.7 E-1、E-5

- `git diff --stat 98c7e84..86fad88`：

  ```text
   src/moto_copilot/planner/llm/__init__.py |  2 +-
   src/moto_copilot/planner/llm/privacy.py  | 35 ++++++++++----
   src/moto_copilot/planner/llm/steps.py    | 10 ++--
   tests/test_planner_pln5.py               | 81 +++++++++++++++++++++++++-------
   4 files changed, 97 insertions(+), 31 deletions(-)
  ```

- 下列路徑的 `git diff --name-only 98c7e84..86fad88` 為**空**：FM-6（`contracts`、`ingest`、`pace`）、`experiments`、`planner/guard.py`、`planner/__init__.py`、`tests/test_planner_pln1.py`～`pln4.py`。
- 完整 pytest：subject `86fad88` 的工作目錄，除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外是乾淨的。結果 `9910 passed`，即 `dd5f1fa` 的 9894 加上 16 個（PLN-5 由 423 增為 439）。指令為 `.venv/Scripts/python.exe -m pytest -q`。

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
........................................................................ [  7%]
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
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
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
........................................................................ [ 98%]
........................................................................ [ 98%]
........................................................................ [ 99%]
..............................................                           [100%]
9910 passed in 151.83s (0:02:31)
```

### 16.8 Concerns

| ID | 處置 | Owner |
| --- | --- | --- |
| C-13 | **依 `decision-20261121-issue37-qda.md` 第 8 節（CL-PLN-22）解決**：序列化文字只做兩個數值判斷式；含引號或換行的描述照常送出（R-37-7、R-37-8） | — |
| C-14～C-16 | 依同一 record 第 8 節維持 | 同 15.8 |
| C-17（新） | 引號或其他標點緊接的路徑（`"/home/x"`）不被 GD-5、V-9 或 LM-6 擋下（16.5）；屬已知限制，介面與文件要如實寫出 | G-APP、G-DOC（R-33-DOC-1 加入引號的例子）；DA 知悉 |
| 其他 | 不變（第 12 節、15.8） | 同上文 |

### 16.9 NOT VERIFIED／NOT RUN

同 15.9：**沒有任何真實 API 呼叫**；提示效果、位元組上界與保留量、真實私有資料上的效果都 NOT VERIFIED／NOT RUN（acceptor）。下一步是 R2（範圍為 R1-37-01、R1-37-02、R-37-1～R-37-8），由 Orchestrator 派工。沒有 push。

## 17. Targeted correction：R2 的 R1-37-01（剩餘部分）與 R2-37-01（cycle 1，Alternate Review 之前）

本節只追加，上文各節不改；與上文不同的地方以本節為準。

### 17.1 依據與 subject

| 項目 | 內容 |
| --- | --- |
| R2 | `docs/governance/records/audit/issue-37-c1-r2.md`（Codex，commit `d03194e`；SHA-256 `a324110fe2b6cd3231b75a16ea3c354fd3597d197b66cf94c3c7469504e8ec38`，本 Executor 重算）。Subject `39f01cb`。**Verdict：BLOCKING**。<br>• R1-37-01 部分修正，仍 UNRESOLVED（§6.1）；<br>• 新 finding R2-37-01（§6.2）；<br>• R1-37-02 RESOLVED；<br>• C-17 判定在既有限制內，沿用 R-33-DOC-1 |
| Subject | 程式與測試 **`911622a`**；本節在之後另一個 record-only commit |
| 範圍的讀法 | 派工寫「不改 `__init__.py`（package 的）」。本 Executor 讀作 `src/moto_copilot/planner/__init__.py`，它**沒有修改**。`src/moto_copilot/planner/llm/__init__.py` 是本 Ticket 自己的檔，也是 `_no_chain` 所在，屬「只改 `src/moto_copilot/planner/llm/`」的範圍，所以修改了它。若讀法不同，交 Orchestrator 判定 |
| Executor binding | 同一 Executor：agentId `a82b61a5cf5253ec0`；撰寫本節時 {(`claude-opus-5-5`, `high`): 332}，集合只有一個元素（自我觀測，交 Orchestrator 核對） |
| API | **沒有任何真實 API 呼叫**；沒有真的 SDK client；沒有讀 `.env`；沒有網路 |

### 17.2 R1-37-01（剩餘部分）：修正

`planner/llm/__init__.py` 的錯誤邊界改為三個私有 helper：

- `_fixed(kind, message)`：本 package 自己的錯誤。固定訊息的 TypeError 或 ValueError，帶私有標記。
- `_no_chain(function)`：
  - 有標記的錯誤，以同一個物件再拋出；
  - 其他任何 `Exception` 一律換成同一種 builtin 類別的新錯誤，訊息固定，只寫函式名稱。類別依序取 TypeError、ValueError、AttributeError、LookupError、ArithmeticError，都不是時用 RuntimeError。被換掉的包括：參數綁定錯誤（Python 會把未知 keyword 的名稱寫進訊息）、呼叫者提供的物件拋出的錯誤、AttributeError（含 frozen field 的指派）；
  - 不論哪一種，都在離開前清掉 `__cause__` 與 `__context__`。做法是把它在自己的 `except` 中重新拋出一次。
- `_guarded(cls)`：對 class 的每一個公開或 dunder 函式套用 `_no_chain`，包含 `dataclasses` 生成的 `__init__`、`__setattr__`、`__delattr__`、`__eq__`、`__hash__`、`__getstate__`、`__setstate__`。

套用與修改的範圍：

- `SpendAuthorization`、`UsageTotals`、`SpendLedger`、`TransportFailure`、`AnthropicTransport`、`LlmPlanner` 都加上 `_guarded`；
- 沒有寫 `raise` 的公開函式 `privacy.outgoing_problem` 也加上 `_no_chain`；
- 所有 explicit `raise` 改為 `raise _fixed(<kind>, "<固定訊息>")`；
- `LlmPlanner.__init__` 讀 `transport.send` 時，accessor 若拋出例外，視為「不是可用的 transport」，拋出固定訊息的 TypeError，原例外不保留。

程式錯誤的語義不變：仍是 TypeError／ValueError／AttributeError，不會變成成功、Outcome 或 `privacy_block`。

**Evidence（`tests/test_planner_pln5.py`）。**

- `test_r1_37_01_public_errors_leave_with_no_chain_while_the_caller_handles_an_exception`：由 21 例增為 **34 例**。新增的是 R2 §6.1 的每一個反例：
  - `SpendAuthorization(1)`、`TransportFailure()`、`UsageTotals()`；
  - `ledger_for(auth).allows()`、`.reserve()`、`outgoing_problem()`；
  - 未知 keyword，名稱是 sentinel，加在 `SpendAuthorization`、`LlmPlanner`、`explain_payload`、`send` 上；
  - `send` accessor 拋出含 sentinel 的 RuntimeError；
  - 兩個 frozen field 的指派。

  每一例都在呼叫端處理含 sentinel 的例外時呼叫。斷言：例外種類不變；`__cause__`、`__context__` 為 None；formatted traceback、`repr`、`str`、`args` 都不含 caller、input、keyword 的任何 sentinel，也不含 `SECRET`、`120.5678`、`121.5654`。
- `test_r2_6_1_every_public_callable_is_behind_the_error_boundary`：**執行期**列舉每個模組 `__all__` 的函式，以及每個公開 class 的 `__dict__` 中每一個公開或 dunder 函式（生成的方法也在內），共 **52** 個，逐一確認是邊界。這補上 AST 測試的兩個盲點：生成的方法、沒有 `raise` 的函式。
- `test_r2_6_1_an_unknown_keyword_to_any_public_callable_is_a_fixed_type_error`（52 例）：同樣的 52 個 callable，各以 sentinel 名稱的未知 keyword 呼叫，都是固定訊息的 TypeError，沒有鏈，也沒有任何 sentinel。
- `test_r2_6_1_the_callable_list_is_complete_enough`：上面兩個測試所用的清單，個數確實是 52，沒有重複。
- `test_r2_6_1_every_raise_in_planner_llm_is_a_fixed_error_with_a_constant_message`：AST 確認每一個 `raise` 都是 `_fixed(<kind>, <常數字串>)`；只有邊界本身的兩個 re-raise 例外。
- `test_r2_6_1_the_boundary_keeps_its_own_errors_and_replaces_others`：自己的錯誤以同一個物件離開；外來的 KeyError 換成 LookupError，訊息不含 sentinel，只寫函式名稱。
- `test_r1_37_01_every_public_function_that_raises_is_wrapped_by_no_chain`（AST）照舊通過。

**更正上文的全稱主張。**

- 第 15.2 節寫「它包住本 Ticket 新增的全部公開錯誤出口」。在 `dd5f1fa` 與 `86fad88` 上，這只對有 explicit `raise` 的函式與 `__post_init__` 成立。生成的 constructor、沒有 `raise` 的函式、參數綁定錯誤、未知 keyword、自訂 accessor 都不在內（R2 §6.1 的反例）。
- 第 16.3 節「R1-37-01 延續」一列（21 個出口）也是同一個範圍。
- 自 `911622a` 起，「公開」的範圍改以 17.2 的執行期列舉（52 個 callable）界定。驗證只限 17.2 列出的反例與 52 個 callable 的未知 keyword 呼叫，**不宣稱**涵蓋所有可能的錯誤或所有呼叫方式。

### 17.3 R2-37-01：同一授權在途中的呼叫

**修正（守門處理，不限制 caller 並行，所以不需要 DA 裁定 operating scope）。**

- `SpendLedger` 改成兩段式，以一個 `threading.Lock` 保護：
  - `reserve(worst)`：在鎖內檢查「累計＋所有在途呼叫已預留的最壞估計＋本次」不超過上限，成立時預留本次的最壞估計；
  - 之後恰好執行一次下列之一：`release(worst)`（沒有送出）、`settle_usage(usage, worst)`（已送出，依 usage 結算；超過估計就停止）、`settle_unknown(worst)`（已送出、費用不明，以最壞估計結算）。
- `usage` 的讀取在鎖外進行，因為它可能執行外來的程式碼。
- `allows` 也把預留算進去，但它只讀、不預留。
- `ledger_for` 的登錄也加了鎖。兩個 thread 同時為新的授權取得 ledger 時，拿到的是同一份。
- `AnthropicTransport.send` 一開始就 `reserve`，失敗時回傳 `budget`。之後的端點、client、送出都在 `try/finally` 內：
  - 沒有送出時（環境端點、client 端點、建構失敗）`release`；
  - 送出之後依結果 `settle_usage` 或 `settle_unknown`；
  - `finally` 保證預留一定結束。
- `UsageTotals` 新增 `in_flight`（預設 0），表示仍在途中的預留數。

**Evidence（deterministic，以 `threading.Event` 控制，沒有計時的競賽）。**

- `test_r2_37_01_a_second_transport_is_refused_while_the_first_call_is_in_flight`：第一個 transport 的 `create` 停在 Event 上時，`in_flight == 1`、`calls == 0`；同一授權的第二個 transport 回傳 `budget`，它的 factory 與 `create` 都是 0 次。放行之後，第一筆完成，總額不超過上限。
- `test_r2_37_01_the_r2_probe_now_sends_one_call_only`：R2 §6.2 的 probe 反轉。兩個 thread、同一授權，每筆的實際費用都低於估計。結果只有 1 次 `create`；兩個結果是 `api_error`（等不到 barrier 的那一筆）與 `budget`，與先後順序無關。總額等於一個最壞估計，不超過上限。
- `test_r2_37_01_a_settled_call_frees_its_reservation_and_charges_the_actual_cost`：實際費用小時，結算後下一筆可以送出（`calls == 2`、`in_flight == 0`）。
- `test_r2_37_01_a_call_in_flight_that_raises_is_settled_as_the_worst_case`：在途中拋出例外時，以最壞估計結算；之後是 `budget`。
- `test_r2_37_01_a_call_that_sends_nothing_releases_its_reservation`（factory 拋出、client 端點、環境端點，3 例）：usage 全為 0，`in_flight` 為 0；之後完整的上限仍可使用。這保留了建構失敗零 usage 的行為（R1-37-02）。
- `test_r2_37_01_reserve_counts_every_worst_case_in_flight`：直接檢查 `reserve`、`release`、`settle_*`、`allows` 的計數；`NaN`、負數、無限大都被拒絕。
- `test_r2_37_01_two_threads_asking_for_a_new_ledger_get_the_same_one`（8 個 thread）。
- 既有行為照舊通過：
  - 未知費用記為 worst（`test_ac3_lm4_an_unreadable_usage_…`、`…_a_call_that_raised_…`）；
  - 超過估計後停止（`test_r37_4_iii_…`）；
  - 不同授權各自獨立、重建的 transport 共用（`test_r37_4_ii_…`）。

**限制。** 驗證只限上列的 deterministic 案例與 R2 的 probe。鎖本身的原子性沒有 deterministic 的測試，見 17.5 的 Q-13。多個行程之間的累計照舊不由程式保證（CL-PLN-20、Q-ACC-37-1）。

### 17.4 改動的既有斷言

| 原測試或常數（`86fad88`） | 改動 |
| --- | --- |
| `LLM_ALLOWED_PROJECT`、`LLM_ALLOWED_OTHER`（E-9 的匯入白名單） | 加入 `moto_copilot.planner.llm._fixed`：`budget`、`privacy`、`steps`、`transport`。加入 `moto_copilot.planner.llm._guarded`：`budget`、`steps`、`transport`。標準函式庫加入 `__init__.py` 的 `types`、`budget.py` 的 `threading`。其他項目不變，沒有放寬 SDK、HTTP 或隔離的規則 |
| `test_r1_37_01_public_errors_leave_with_no_chain_while_the_caller_handles_an_exception` | sentinel 的檢查由兩行（`PLN5-CALLER-SENTINEL`；`SECRET`、`120.5678`）改為走訪 `SENTINELS`。它是原兩行的超集，另加 input sentinel、keyword sentinel、`121.5654` |
| `PUBLIC_ERRORS` | 增加 13 列（17.2）；原 21 列不變 |

其他既有斷言沒有改動。`UsageTotals` 新增的 `in_flight` 有預設值 0，所以既有的 `B.UsageTotals(0, 0, 0, 0, 0.0)` 比較不變。`SpendLedger.add_usage`、`add_unknown` 改名為 `settle_usage`、`settle_unknown`，並加入預留的結算；既有測試沒有直接呼叫它們。

### 17.5 Mutation checks（暫時性；self-verification，不是 audit）

腳本是 scratchpad 的 `mutate_pln5_c2.py`、`mutate_pln5_c3.py`、`mutate_pln5_c3b.py`。每次結束時以 SHA-256 核對，`restored: True`。測試是 `911622a` 的 `tests/test_planner_pln5.py`（517 個）。

- **前一次的 62 項：** 47 項原樣套用、KILLED。15 項的樣式因重構不再出現，依新的程式重新錨定（M-08r、M-09r、M-10r、M-11r、M-14r、M-15r、M-35r、M-36r、M-41r、N-01r、N-06r、N-07r、N-08r、N-10r、N-11r），其中 14 項 KILLED。存活的是等價的 M-16、M-25、M-36r（理由同 10.2；M-36r 由 `ledger_for` 的 exact type 再擋一次）。
- **新增 13 項：** 12 項 KILLED。

| ID | 變更 | 結果（第一個失敗的測試） |
| --- | --- | --- |
| Q-01 | 邊界把外來錯誤原樣放出 | KILLED（`…[LlmPlanner unknown keyword]`） |
| Q-02 | `_guarded` 跳過 dunder（生成的 `__init__` 不在邊界內） | KILLED（`…[SpendAuthorization unknown keyword]`） |
| Q-03 | 替代錯誤沿用原訊息 | KILLED（`…[LlmPlanner unknown keyword]`） |
| Q-04 | `reserve` 不記預留 | KILLED（`test_r2_37_01_a_second_transport_…`） |
| Q-05 | `reserve` 的檢查不算預留 | KILLED（同上） |
| Q-06 | `send` 改回只用 `allows` | KILLED（同上） |
| Q-07 | 沒有送出時不 release | KILLED（`test_r1_37_02_a_factory_that_raises_…`） |
| Q-08 | `LlmPlanner.__init__` 不攔 accessor 的例外 | KILLED（`…[LlmPlanner accessor raises]`；邊界把它換成 RuntimeError，不是 TypeError） |
| Q-09 | `_give_back` 不減 `in_flight` | KILLED |
| Q-10 | `UsageTotals` 拿掉 `_guarded` | KILLED（`…[UsageTotals()]`） |
| Q-11b | 檢查與預留之間有 0.3 秒的空隙（非原子） | KILLED（`test_r2_37_01_the_r2_probe_now_sends_one_call_only`） |
| Q-12 | `outgoing_problem` 拿掉 `_no_chain` | KILLED（`…[outgoing_problem()]`） |
| Q-13 | `reserve` 拿掉鎖（`with self._lock` 改為 `if True`） | **SURVIVED**：沒有 deterministic 測試能在這麼短的檢查與預留之間插入另一個 thread。Q-11b 顯示空隙變大時測試會失敗。鎖的原子性以程式閱讀為證（C-19） |

另有一項 Q-11（以 `import time` 製造空隙）只被 AST 的匯入規則擋下，不是本項要測的行為，所以不計入，改以 Q-11b 重做。

### 17.6 E-1、E-5

- `git diff --stat d03194e..911622a`：

  ```text
   src/moto_copilot/planner/llm/__init__.py  |  80 +++++--
   src/moto_copilot/planner/llm/budget.py    | 199 ++++++++++++------
   src/moto_copilot/planner/llm/privacy.py   |  12 +-
   src/moto_copilot/planner/llm/steps.py     |  41 ++--
   src/moto_copilot/planner/llm/transport.py |  85 +++++---
   tests/test_planner_pln5.py                | 338 +++++++++++++++++++++++++++++-
   6 files changed, 617 insertions(+), 138 deletions(-)
  ```

- 下列路徑的 `git diff --name-only d03194e..911622a` 為**空**：FM-6（`contracts`、`ingest`、`pace`）、`experiments`、`planner/__init__.py`、`guard.py`、`types.py`、`replan.py`、`tests/test_planner_pln1.py`～`pln4.py`。
- 完整 pytest：subject `911622a` 的工作目錄，除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外是乾淨的。結果 `9988 passed`，即 `86fad88` 的 9910 加上 78 個（PLN-5 由 439 增為 517）。指令為 `.venv/Scripts/python.exe -m pytest -q`。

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
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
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
........................................................................ [ 49%]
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
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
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
........................................................................ [ 98%]
........................................................................ [ 98%]
........................................................................ [ 99%]
....................................................                     [100%]
9988 passed in 152.18s (0:02:32)
```

### 17.7 Concerns

| ID | 處置 | Owner |
| --- | --- | --- |
| C-17 | R2 §7：在既有限制內，沿用 R-33-DOC-1；程式不改 | G-APP、G-DOC（Orchestrator 轉達） |
| C-18（新） | 範圍讀法（17.1）：修改了 `planner/llm/__init__.py`，沒有修改 `planner/__init__.py` | Orchestrator（確認讀法） |
| C-19（新） | 鎖的原子性沒有 deterministic 的測試（Q-13 存活）；以程式閱讀與 Q-11b 為證。執行緒並行的保證只限同一個行程 | Alternate Reviewer／SIA 知悉 |
| C-20（新） | 邊界替換外來錯誤時，換成同一種 builtin 類別。自訂的例外子類別（例如 `FrozenInstanceError`）因此變成它的 builtin 父類別（`AttributeError`）；呼叫者若以子類別攔截，會攔不到。本 Ticket 的測試與既有呼叫者沒有這樣做 | PLN-6 Executor 知悉 |
| 其他 | 不變（第 12、15.8、16.8 節） | 同上文 |

### 17.8 NOT VERIFIED／NOT RUN

同 15.9：**沒有任何真實 API 呼叫**；提示效果、位元組上界與保留量、真實私有資料上的效果都 NOT VERIFIED／NOT RUN（acceptor）。下一步是唯一一次的 Alternate Review，由 Orchestrator 派工。沒有 push。

## 18. 結案

本節是 dispatcher（Orchestrator）P8 續派的 record-only 追加，只追加，上文各節不改；與上文不同的地方以本節為準。審查與裁決的內容轉錄自各 record 的原文。record 的 SHA-256 由本 Executor 以 `sha256sum` 重算，commit 以 `git log` 核對，都與派工內容相同。程式與測試沒有修改。

| 項目 | 內容 |
| --- | --- |
| R1 | `primary_reviewer`：Codex。Record `docs/governance/records/audit/issue-37-c1-r1.md`（commit `be05168`，SHA-256 `03536215ad5247aba538c2b560f6f61a0b4309e785bb490f5514950750c4f5be`）。Subject `9472512`。**Verdict：BLOCKING**：R1-37-01、R1-37-02（Medium，blocking）；RS-37-01～03 交 DA |
| DA（RS-37-01～03、R1-37-02） | `docs/governance/records/decisions/decision-20261121-issue37-qda.md` 第 1～7 節與 `derivation-spec-pln.md` §13 的 CL-PLN-19～21（commit `e3b6a90`）。裁決：LM-4 的估計是保守上界（UTF-8 位元組數＋256，超過估計後停止）；上限的範圍是一份授權物件在一個行程中的總支出；序列化文字也受 LM-6 檢查；建構時的例外是 `api_error`。要求 R-37-1～R-37-6 |
| Correction 1 | `dd5f1fa`（程式與測試）、`c8741cb`（worklog 第 15 節） |
| DA（C-13） | 同一 record 第 8 節與 CL-PLN-22（commit `98c7e84`）。序列化文字只做兩個數值判斷式；「與字串相同的檢查」是 DA 的措辭錯誤。C-14～C-16 維持。要求 R-37-7、R-37-8 |
| Correction 2 | `86fad88`（程式與測試）、`39f01cb`（worklog 第 16 節） |
| R2 | `primary_reviewer`：Codex（fresh）。Record `docs/governance/records/audit/issue-37-c1-r2.md`（commit `d03194e`，SHA-256 `a324110fe2b6cd3231b75a16ea3c354fd3597d197b66cf94c3c7469504e8ec38`）。Subject `39f01cb`。**Verdict：BLOCKING**：<br>• R1-37-01 部分修正，仍 UNRESOLVED（§6.1）；<br>• 新 finding R2-37-01（§6.2）；<br>• R1-37-02 RESOLVED；<br>• C-17 在既有限制內 |
| Correction 3 | `911622a`（程式與測試）、`46eca36`（worklog 第 17 節） |
| Alternate Review | 唯一一次（治理 §4.4）。`alternate_reviewer`：Fable 5.2／`high`。Record `docs/governance/records/audit/issue-37-c1-alt.md`（commit `dd4cd77`，SHA-256 `601d60c5943a8eff5f9fc3191538e1b99011ee648f8cb18aaf04ef1e130ce478`）。Subject `46eca36`。**`VERDICT: CLOSURE`**：<br>• R1-37-01 RESOLVED（52 個公開 callable 都在錯誤邊界內）；<br>• R2-37-01 RESOLVED；<br>• 沒有回歸，範圍符合；<br>• C-17～C-20 在契約內；<br>• non-blocking 的 OBS-ALT-1～5 |
| Executor binding | Orchestrator 核對本 Executor（agentId `a82b61a5cf5253ec0`）的全程：(`claude-opus-5-5`, `high`) 335 則，集合只有 1 個元素，**符合**（run record 事件 93）。第 2、15.1、16.1、17.1 節的計數是撰寫當時的自我觀測。本專案不宣告 diversity 關係（Bindings 第 5 節），所以不主張 model diversity |
| C-18 | Orchestrator 確認本 Executor 的範圍讀法正確（只修改了 `planner/llm/__init__.py`，沒有修改 `planner/__init__.py`）；Alternate 第 4.5 節同判 |

**本 Ticket 沒有任何真實 API 呼叫**：測試期間沒有建立真的 `anthropic.Anthropic`，沒有網路請求，沒有讀 `.env` 或任何憑證，沒有讀 `ANTHROPIC_BASE_URL` 以外的環境變數，沒有任何支出。所有 usage 與費用都是合成的，只證明程式對合成回應的處理。

### 18.1 Findings 的結案

| Finding | 修正（commit） | 判定 |
| --- | --- | --- |
| R1-37-01（Medium）：公開錯誤出口保留 caller 的例外鏈 | 第一次（`dd5f1fa`）：`_no_chain` 包住有 explicit raise 的出口。第二次（`911622a`）：`_fixed`／`_no_chain`／`_guarded` 的錯誤邊界，涵蓋生成的 constructor、沒有 raise 的函式、參數綁定錯誤、未知 keyword、自訂 accessor（第 15.2、17.2 節） | R2：部分修正，UNRESOLVED（§6.1）→ Alternate：**RESOLVED**（§4.1） |
| R1-37-02（Medium）：建構 client 的例外回報為 `not_configured` | `dd5f1fa`：改為 `api_error`，零 usage，不重試（第 15.3 節） | R2：**RESOLVED** |
| R2-37-01（Medium）：同一授權的在途呼叫可一起通過額度檢查 | `911622a`：送出前在鎖內預留 worst，`try/finally` 保證 release 或 settle 恰好一次（第 17.3 節） | Alternate：**RESOLVED**（§4.2） |

### 18.2 Concerns 的 disposition

| 項目 | Disposition（依據） | Owner |
| --- | --- | --- |
| C-1（字元數不是 token 的上界） | DA 2.1、CL-PLN-19：改為 UTF-8 位元組數＋256，超過估計後停止；已實作（R-37-1）。上界的假設與 256 的保留量 NOT VERIFIED | acceptor（W-PLN-LIVE 以真實 token 數核對） |
| C-2（累計的範圍） | DA 2.2、CL-PLN-20：一份授權物件在一個行程中只有一份累計；已實作（R-37-2）。在途呼叫依 R2-37-01 納入 | acceptor（Q-ACC-37-1）；W-PLN-LIVE 的入口（R-37-LIVE-1） |
| C-3（讀不到的費用記為 worst） | DA 2.1 第 2 點：維持現行 | — |
| C-4（端點的讀法） | R1 第 8 節：在 LM-3 的範圍內，保留 | SIA 知悉 |
| C-5（型別錯的請求是 TypeError） | R1：契約內；無鏈的要求由 R1-37-01 修正（第 15.2、17.2 節） | PLN-6 Executor（只傳既有型別） |
| C-6（拒絕 lone surrogate） | R1：fail closed，保留 | SIA 知悉 |
| C-7（數值欄位） | DA 2.3 與第 8 節（CL-PLN-21、CL-PLN-22）：序列化文字以兩個數值判斷式檢查；已實作 | G-APP（R-37-APP-1） |
| C-8（提示的效果與凍結） | R1：真實效果明列排除 | acceptor（W-PLN-LIVE）；DA（G-E2、TI-PLN-E2-1） |
| C-9（沒有行程描述時的 UNDERSTAND） | R1：屬 PLN-6 | PLN-6 Executor |
| C-10（thinking block 與 SDK 的實際行為） | R1：真實 SDK／API NOT RUN | acceptor（W-PLN-LIVE）；之後的 Executor |
| C-11（等價的 mutation） | R1：知悉 | SIA 知悉 |
| C-12（PLN-6 的接線） | R1：待 PLN-6 與 SIA | PLN-6 Executor；SIA |
| C-13（序列化文字的檢查範圍） | DA 第 8 節（CL-PLN-22）：解決（第 16 節） | — |
| C-14（指數寫法） | DA 第 8 節：樣式的邊界，維持 | DA 知悉；G-APP（R-37-APP-1） |
| C-15（lone surrogate 的位元組數） | DA 第 8 節：方向保守，維持 | W-PLN-LIVE 知悉 |
| C-16（`ledger_for` 保留授權物件） | DA 第 8 節：CL-PLN-20 的直接結果，維持 | W-PLN-LIVE Executor |
| C-17（引號中的路徑） | R2 第 7 節、Alternate 第 4.5 節：在既有限制內，沿用 R-33-DOC-1；程式不改 | G-APP、G-DOC（Orchestrator 轉達） |
| C-18（範圍讀法） | Orchestrator 確認正確；Alternate 第 4.5 節：在契約內 | — |
| C-19（鎖的原子性沒有 deterministic 測試） | Alternate 第 4.5 節：契約內，non-blocking；行為有結構性證據 | SIA reviewer 知悉（Orchestrator 轉達） |
| C-20（外來例外換成 builtin 的父類別） | Alternate 第 4.5 節：契約內的 HOW | PLN-6 Executor：不要以 `FrozenInstanceError`、`KeyError` 等子類別攔截 `planner.llm` 的錯誤 |
| OBS-ALT-1（不是 `Exception` 的 BaseException 不經邊界） | Alternate 第 5 節：已知邊界；擴大涵蓋屬契約語義的擴大 | Orchestrator 轉達 SIA reviewer 與 PLN-6 Executor 知悉；擴大時 required authority = DA |
| OBS-ALT-2（物件層級的操作，例如不存在的屬性） | Alternate 第 5 節：不是新增 callable 的出口；邊界的範圍說明 | Orchestrator 轉達 SIA reviewer 知悉；擴大時 DA；最上層的例外格式屬 G-APP |
| OBS-ALT-3（`capture_locals=True` 的 traceback） | Alternate 第 5 節：知悉 | G-APP Executor（記錄或顯示 traceback 時不開啟 locals 的擷取） |
| OBS-ALT-4（`create` 拋出 BaseException 時只 release） | Alternate 第 5 節：Low，不是回歸 | W-PLN-LIVE Executor（接線時留意，R-37-LIVE-1）；改為以 worst 入帳由 DA 在 W-PLN-LIVE 的 derivation 決定 |
| OBS-ALT-5（極大的 token 數使預留留在在途） | Alternate 第 5 節：Low，方向保守 | Orchestrator 轉達 SIA reviewer 知悉；留給之後獲授權修改 `budget.py` 的工作 |

### 18.3 NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-37-R1-BIND、NV-R2-37-BIND、NV-ALT-BIND | 各次 reviewer dispatch 的 binding；Executor 的全程 binding | **Orchestrator**。Executor 的全程已核對（事件 93，335 則，符合）；各 reviewer 的 dispatch 核對記在 run record |
| NV-37-R1-PRIVATE、NV-R2-37-PRIVATE、NV-ALT-PRIVATE（以及本 worklog 的 NV-37-PRIVATE） | 真實 GPX、住家位置與私有騎乘資料上的隱私效果 | **acceptor**（RB-7）。維持 NOT VERIFIED；沒有讀取、列出或搜尋 `data/` |
| NR-37-R1-LIVE、NR-R2-37-LIVE、NR-ALT-LIVE（以及 NR-37-LIVE） | 真實 SDK 的建構與 API、三個步驟的模型行為、拒答率、提示效果、位元組上界與 256 保留量、實際費用與帳單 | **acceptor**（W-PLN-LIVE；RB-3、RB-4）。維持 **BLOCKED／NOT RUN**；本 Ticket 沒有任何真實 API 呼叫 |
| NR-37-R1-EXP、NR-R2-37-EXP（以及 NR-37-E2） | E1 Lite、E2、AB-1／AB-9 的實際執行 | **acceptor**。NOT RUN；沒有執行 `experiments/` 下任何腳本 |
| NV-37-R1-INTEGRATION、NV-R2-37-INTEGRATION、NV-ALT-SCOPE | PLN-6、G-APP、G-DOC、G-SRC、G-KB、W-PLN-RREQ 的接線；SPEC-PLN 的 Spec 層級與 OC-1 的整合 | 相應的 Executor、**SIA reviewer**、DA。維持 NOT VERIFIED |
| NV-ALT-APP | `app/` 內沒有 `SpendAuthorization` 的直接搜尋（Alternate 沒有在該路徑搜尋） | **SIA reviewer**。本 Ticket 的 `test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization` 有掃描 `app/*.py`，但那是 Executor 的測試 |
| NV-ALT-CONC | 多行程之間的累計（CL-PLN-20 明文不由程式保證）；沒有 GIL 的 Python build；Streamlit 實際執行緒模型下的行為 | W-PLN-LIVE、G-APP 的 Executor；**acceptor**（Q-ACC-37-1） |
| NV-ALT-FM6 | FM-6 的 16 個檔只以 diff 的路徑清單確認沒有觸及，沒有重算凍結的 hash（R2 已做） | —（範圍內已足夠） |
| NV-37-R1-MUT、NV-R2-37-MUTATION、NV-ALT-MUT（以及 NV-37-MUT） | 第 10、15.6、16.6、17.5 節的 mutation 沒有由 reviewer 重做 | —（self-verification evidence，不是 gate） |
| NV-37-R1-REMOTE、NV-R2-37-REMOTE、NV-ALT-REMOTE（以及 NV-37-ISSUE） | GitHub Issue #37 的遠端現況 | **Orchestrator**；沒有連網，以 pack 原文的 SHA-256 比對 |
| NV-37-R1-UNIVERSAL（以及 NV-37-ALL） | 所有字串、端點、例外、並行情形的全稱保證 | 不宣稱；只限各節實際測過的範圍 |

### 18.4 交給之後 Ticket 的 tracked items

以 decision record 與 audit record 的原文為準。

| ID | 對象 | 要求（摘要） |
| --- | --- | --- |
| R-37-PLN6-1 | PLN-6 | 不建立 `SpendAuthorization`；`ctx.planner` 由呼叫者注入，整合測試只用 `ScriptedTransport`；`privacy_block` 依 LM-8 成為 `PlannerUnavailable`（UNDERSTAND）、`no_valid_change`（REPLAN）或 `not_generated`（EXPLAIN）（DA 第 3.2 節） |
| R-37-APP-1 | G-APP | 出發油量的輸入元件只接受整數或一位小數（0～100），使 CL-PLN-21／22 不會誤擋（DA 第 3.2 節） |
| R-37-LIVE-1 | W-PLN-LIVE（acceptor 授權之後） | 建立 `SpendAuthorization` 的入口在一個行程中只建立一份對應於一次授權的物件，不複製也不序列化它（Alternate 第 5 節的參考）；每次執行的估計支出記在 worklog 或 run record；跨次執行的累計由該 work item 的紀錄負責（DA 第 3.2 節） |
| Q-ACC-37-1 | **acceptor**（Orchestrator 在之後授權支出時原樣轉達） | 上限以估計的費用在同一次程式執行中累計，不讀帳單，重新啟動後不記得先前的支出。授權時要決定：(a) 是否接受以估計值執行上限、是否在授權金額內預留差額；(b) 授權涵蓋一次執行還是多次，以及多次時跨次累計的做法（DA 第 4 節） |
| C-17（R-33-DOC-1） | G-APP、G-DOC | 輸入保護的限制說明加上引號中的路徑的例子（`去 "/home/x" 休息`）；不得寫成能擋下所有檔名與路徑 |
| C-20 | PLN-6 | 不要以 `FrozenInstanceError`、`KeyError` 等子類別攔截 `planner.llm` 的錯誤；以 builtin 父類別或 `StepFailure` 處理 |
| OBS-ALT-1～5 | SIA reviewer、PLN-6、G-APP、W-PLN-LIVE（見 18.2） | 依 Alternate 第 5 節的 disposition；擴大涵蓋（OBS-ALT-1、2）或改變入帳方式（OBS-ALT-4、5）都需要 DA 或之後獲授權的工作 |

### 18.5 結案

- Issue #37（PLN-5）的 cycle 1 走過以下步驟：
  1. R1 BLOCKING（R1-37-01、R1-37-02）；
  2. DA 裁決 RS-37-01～03（CL-PLN-19～21）；
  3. Correction 1（`dd5f1fa`、`c8741cb`）；
  4. DA 裁決 C-13（CL-PLN-22）；
  5. Correction 2（`86fad88`、`39f01cb`）；
  6. R2 BLOCKING（R1-37-01 剩餘部分、R2-37-01）；
  7. Correction 3（`911622a`、`46eca36`）；
  8. 唯一一次 Alternate Review：**CLOSURE**。
- 沒有未解的 blocking finding。
- 已 route 的 design questions 都有 decision：`decision-20261121-issue37-qda.md` 第 1～8 節（`e3b6a90`、`98c7e84`）。
- 第 18.4 節的 tracked items 是之後 Ticket 的要求，不是 #37 的完成條件。
- Ticket closure 由 Orchestrator 依 orch-default §7 判定。
- **最終 audit subject：`46eca36`**。程式與測試的最後一次修改是 `911622a`。之後只有 record-only 的變更：run record `ce52b7f`、Alternate record `dd4cd77`，以及本節。本節寫入前的 HEAD 是 `dd4cd77`；本節在另一個 record-only commit。
- **沒有任何真實 API 呼叫。** 沒有 push。
