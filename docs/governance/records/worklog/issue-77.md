# Worklog — Issue #77（KB-1）：知識庫與詞彙表檔的讀取（`kb/`）— G-KB

| 欄位 | 內容 |
| --- | --- |
| Work item | KB-1（GitHub Issue #77），SPEC-KB v1 的 Ticket（§6.1），cycle 1；KB-2、W-KB-CONTENT（L1）、W-KB-VOCAB（L2）依賴它 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-kb.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 325 是本次派工；同一 checkout 中有並行的 Design Authority（SPEC-ING），只 commit 它自己的紀錄。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**、**H-4**（SPEC-KB §6.1 的標示；第 0 節逐項判定） |
| 狀態 | cycle 1：實作 `ade7051` 完成；完整 pytest `16109 passed in 492.56s`（第 8.4 節）。**DONE_WITH_CONCERNS**（第 10 節；C-1、C-2 交 DA 知悉或判定） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `5887e5d`；工作期間 Orchestrator 在同一 checkout 加了 `fa6525f`（只動 run record），實作 commit 的 parent 是 `fa6525f`。commit 時 `git status --short` 只有本 Ticket 的五個檔與 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | 實作 commit **`ade7051`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-12-03（本機時間 `+08:00`） |
| 中斷 | 第一次執行在讀完 derivation 之後因網路錯誤（`ENOTFOUND`）停止，沒有任何寫入；Orchestrator 以同一 agent 續接（HEAD `5887e5d`、工作目錄乾淨），本 Executor 自頭依原派工內容完成 |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

開始時的判定；結案前以最終 diff 重新判定（第 8.6 節）。Formal：DA 已在 SPEC-KB §6.1 標示 H-3、H-4，依 §4 第 3 項不自行降級。項目編號是該 record 第 3 節的編號。

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 3.1 的對象都沒有出現：`kb` 不讀環境變數、`.env` 或任何設定，沒有 client、端點或付費呼叫（AST 測試 `test_ac5_no_file_environment_network_or_log_use_by_ast`）。本 work item 沒有 API 呼叫 |
| H-2 私有騎乘資料與位置 | **不涉及**（DA 未標示；理由如右） | 3.2 第 1 項：`kb` 不開檔，呼叫者傳入位元組；第 3 項：KB-1 不組成任何送往第三方或語言模型的內容（那是 KB-2，DA 對 KB-2 標示 H-2）；第 4 項：測試只有合成的代號、名稱與 `https://example.invalid/…`，唯一的座標樣值是被拒絕的鍵 `lat`／`lon` 的 `0.0`。詞彙表檔拒絕任何座標鍵（DD-KB-4）是本 Ticket 的 AC，已以測試證明（第 5 節 AC(4)）。若 R1 認為第 4 項涉及，依 §4 第 4 項提出 |
| H-3 實驗與宣稱的誠信 | **涉及**（DA 標示，判定 3.3） | 出處與宣稱：知識庫條目是出處的摘要（DD-KB-9）；Citation 的欄位（SPEC-001 4.10）；`excerpt` 不含數字，使知識庫不會成為規則 5 不可追溯數值的來源（DD-KB-2、DD-KB-6 (6)） |
| H-4 決策關卡的 fail-closed 語義 | **涉及**（DA 標示，判定 3.4） | 拒絕而不是猜測：任何不符就拒絕整份、不回傳部分結果；檢索只有完全相同的字串比對，沒有命中就是空的 tuple |

## 1. Contract reference

契約鏈：OC-1 → SPEC-KB v1 → Issue #77。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show fa6525f:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（最後的變更 `01f3ea4`） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-KB v1，`docs/governance/records/decisions/derivation-spec-kb.md`（`db9c793`；到實作 commit 沒有變更） | `bf13c94a4d39580060d1d30affeab96c4f6cbfdd9acc3912bdc50dba87d1d6b2` |
| 背景 | `docs/governance/records/decisions/derivation-oc1-remaining.md`（`db9c793`，只作背景） | `d467972ee651d0747410bbdae55c325b1a101896e792ee5886911e6671de0c51` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3～5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #77：SPEC-KB §6.0＋§6.1＋引用行 | Body UTF-8 SHA-256 `4b678043f63c62622f26cabed76038bca25d67d9576c59f76355ffbb9d604718`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止），以 SPEC-KB §6.0、§6.1 的原文工作 |

適用於 KB-1 的契約內容：SPEC-KB §5 的 **DD-KB-1**（模組與匯入）、**DD-KB-2**（知識庫檔的格式）、**DD-KB-3**（關鍵字檢索）、**DD-KB-4**（詞彙表檔的格式）、DD-KB-9（用語）；§6.0 共通規則；§6.1 的範圍 (1)～(3)、檔、AC (1)～(6)、H-3／H-4；§9 SKB-AC4（只有完全相同的字串比對）、SKB-AC5（沒有座標；私有資料閘門）；§12 的 tracked items（本 Ticket 不處理，TI-KB-ANCHOR 的座標屬 SPEC-CONF）。上游程式：`planner/profile.py` 的 `PlaceOption`、`PlaceVocabulary`（PD-VOC、CL-PLN-12、CL-PLN-13 (3)），唯讀。

**派工的追加限制**：只建立或修改 `src/moto_copilot/kb/__init__.py`、`kb/store.py`、`kb/vocabulary.py`、`tests/test_kb_store.py`、`tests/test_kb_vocabulary.py` 與本 worklog；只用合成資料（`https://example.invalid/…`、以「示範」開頭的地名）；不連網、不呼叫 API 或 LLM、不寫 GitHub；不讀、不列出、不搜尋 `data/` 與 `.env`；不修改 E1／E2 凍結檔（D-39）；以 `git commit --only` 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；worklog 不寫含 OS 使用者名稱的本機絕對路徑。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `ac06caf37222cd953`（`agent-ac06caf37222cd953.meta.json`：`agentType` 是 `gov-executor`，description「Executor KB-1 (#77)」，`pickedEffortModel` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 102 則}，另有 1 則 `<synthetic>`（model 欄位，effort 無）——這一則是網路錯誤（`ENOTFOUND`）時 harness 產生的訊息，不是模型輸出。是否等於事件 325 的 mapping 由派工者核對。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§6.1 列出的檔）：

- `src/moto_copilot/kb/__init__.py`：只有模組說明與 `__all__ = []`，不匯入子模組（DD-KB-1）。
- `src/moto_copilot/kb/store.py`：`load_kb(raw: bytes) -> KnowledgeBase`、`KnowledgeBase`、`KbEntry`、`KbSource`、`KbExcerpt`、`KbError`、`search`；常數 `FORMAT`、`KB_FILE_KEYS`、`ENTRY_KEYS`、`SOURCE_KEYS`、`CITATION_KEYS`、`KB_MESSAGES`。只匯入標準函式庫。
- `src/moto_copilot/kb/vocabulary.py`：`load_vocabulary(raw: bytes) -> LoadedVocabulary`、`LoadedVocabulary`、`VocabularySource`、`VocabularyError`；常數 `FORMAT`、`VOCABULARY_FILE_KEYS`、`SOURCE_KEYS`、`OPTION_KEYS`、`VOCABULARY_MESSAGES`。只匯入標準函式庫與 `..planner.profile`（`PlaceOption`、`PlaceVocabulary`）。
- `tests/test_kb_store.py`、`tests/test_kb_vocabulary.py`（第 5 節）。

**沒有修改**：既有的任何檔。`git diff --stat fa6525f ade7051` 只有上述五個新檔（第 8.5 節）；`planner/`、`plan/`、`validator/`、`app/`、`contracts/`、`ingest/`、`pace/`、`experiments/`（含兩個 `prompts.py`、`budget.py`、`transport.py`、`experiments/e2/`、`experiments/freeze/`）、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`prototype/`、`pyproject.toml`、`CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue 都沒有改動。

**排除**（§6.1 之外）：`planner/kb_query.py`、`PlanContext.knowledge`、`explain_kb.py` 與 EXPLAIN 的接線（KB-2）；知識庫與詞彙表的內容檔 `kb/content/`（L1、L2）；詞彙表錨點的座標（SPEC-CONF CONF-2）；介面的出處顯示（SPEC-CONF）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首、第 3.6、7 節；`decision-20261117-high-risk-categories.md` 第 3.3～5 節；SPEC-KB 全文；worklog `issue-68.md`（格式）。原始碼（唯讀）：`planner/profile.py`、`planner/__init__.py`、`plan/__init__.py`、`plan/texts.py`（`TX_OPT_*`）、`plan/schema.py`（`CITATION`）、`routes/towns.py`（嚴格 JSON 的既有做法）、`tests/test_planner_pln2.py`（`python -I` 匯入閉包測試的既有做法）、`tests/conftest.py`；`experiments/e2/bank/E2-VOCAB-v1.json`（option 的鍵與值，唯讀）。
2. 量 `planner.profile` 的匯入閉包（`python -I`）：`moto_copilot` 中有 `planner`（`form`、`guard`）、`plan`、`contracts`；第三方有 `jsonschema` 一系；沒有 `logging`、`http`、`urllib.request`、`socket`、`ssl`、`anthropic`（`urllib.parse` 與 C 模組 `_socket` 在其中，不是 HTTP client）。因此 AC(5)「兩者都不含 LLM、HTTP、`logging`」與 DD-KB-1 允許的 `planner.profile` 閉包相容。
3. 實作三個模組與兩個測試檔（第 5～7 節）。第一次執行的失敗都是測試本身：`test_lf_line_endings` 在第二個測試檔建立之前找不到檔；`kb.store` 的閉包測試把 site 啟動時載入的 `_distutils_hack`（`.pth`）算進去，改為只計算匯入敘述本身新載入的模組。
4. Self-verification（第 8 節）：新測試、46 個突變（repo 之外的複本）、E2 詞彙的鍵相容核對、私有資料閘門、完整 pytest、`moto_copilot.contracts`。
5. 本機 commit（實作與測試）`ade7051`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。S＝`tests/test_kb_store.py`、V＝`tests/test_kb_vocabulary.py`。兩個檔共 268 個測試。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 合格的合成知識庫讀入，`version` 是位元組的 SHA-256 | S `test_ac1_a_valid_synthetic_kb_reads_and_its_version_is_the_sha256_of_the_bytes`（四筆條目依檔案順序、每個欄位、`locator` 為 `null`）；S `test_ac1_the_version_follows_the_bytes_not_the_content`（同內容不同位元組 → 不同 `version`）；S `test_ac1_the_bounds_that_are_allowed_read`（60 筆、12 個 tag、8 個道路名稱、60／120／200 字元、只有 tags 或只有道路名稱、四段 `doc_id`、`KB-v12`）；S `test_ac1_load_kb_takes_bytes_only` | PASS |
| (2) | DD-KB-2 的每一條規則各有拒絕的案例；拒絕時不回傳部分結果 | S `test_ac2_each_rule_rejects_the_whole_file_with_a_fixed_message[110]`：多出或缺少的鍵（頂層、條目、`source`，含座標鍵）、重複的鍵（頂層、條目、`source`）、重複的 `doc_id`、`doc_id` 含 ASCII 或全形數字（及小寫、單字母段、13 字母段、五段、尾端換行、全形字母）、`excerpt` 含 ASCII、全形、阿拉伯－印度、天城文數字、超長（`title` 61、`locator` 201、`excerpt` 121、`tags` 13、tag 65 字元、`road_names` 9、`entries` 61）、控制字元（換行、tab、DEL、C1、NUL）、`tags` 與 `road_names` 都空、`url` 不是 `https://`（`http://`、大寫、沒有 scheme、只有 scheme、前置空白）、日期格式（斜線、未補零、不存在的日期、含時間、全形、無分隔、數字型別）、非 UTF-8（無效位元組、UTF-16）、BOM、`NaN`／`Infinity`、非 JSON、`format`、`kb_version`；S `test_ac2_the_rejection_cases_cover_every_rule`（每條載入規則至少一例）；S `test_ac2_a_bad_last_entry_rejects_the_file_and_returns_nothing_in_part`；S `test_ac2_the_first_rule_broken_in_file_order_is_reported`；S `test_ac2_kb_error_is_a_value_error` | PASS |
| (3) | 檢索：完全相同才算命中（相似字串、子字串、大小寫不同都不命中） | S `test_ac3_a_hit_needs_an_exactly_equal_string`（大小寫、前綴、後綴、超字串、前後空白、換行、全形、子字串、加字的道路名稱各不命中）；S `test_ac3_no_unicode_normalisation`（NFC／NFD、NFKC 都不等同）；S `test_ac3_argument_types`（`terms` 只能是 `set`／`frozenset` 的 `str`，不接受 `str` 子類別） | PASS |
| (3) | 分數排序、同分依檔案順序 | S `test_ac3_order_is_by_score_then_by_file_order`、`test_ac3_a_later_entry_with_a_higher_score_comes_first`、`test_ac3_tags_and_road_names_both_count`、`test_ac3_a_string_in_both_tags_and_road_names_counts_twice`（D-6） | PASS |
| (3) | `limit` 的界限 | S `test_ac3_limit_bounds`（預設 3；1、2、3；0、4、-1、60 → `ValueError`；`True`、`2.0`、`"2"`、`None` → `TypeError`；只能以關鍵字傳入）；S `test_ac3_fewer_hits_than_the_limit` | PASS |
| (3) | 沒有命中回傳空的 tuple | S `test_ac3_no_hit_gives_an_empty_tuple`（空集合、沒有命中的關鍵字） | PASS |
| (3) | 確定性 | S `test_ac3_deterministic_in_the_process`（不同建立順序的 `set`／`frozenset`、重複呼叫）；S `test_ac3_deterministic_across_hash_seeds`（`PYTHONHASHSEED` 0、1、12345、random 四個子行程的輸出位元相同）；S `test_ac3_search_does_not_change_the_kb_or_the_terms` | PASS |
| (3) | `KbExcerpt` 與 Citation（DD-KB-3、SPEC-001 4.10） | S `test_ac3_the_result_carries_the_excerpt_and_the_spec_001_citation`（`citation` 的鍵與順序、值等於條目、`dict(...)` 通過 `plan.schema.CITATION`、唯讀、凍結）；S `test_a_kb_excerpt_made_by_hand_follows_the_same_rules`、`test_a_knowledge_base_made_by_hand_is_checked`、`test_a_kb_entry_needs_a_kb_source` | PASS |
| (4) | 詞彙表：合格的合成檔讀入成 `PlaceVocabulary` | V `test_ac4_a_valid_synthetic_vocabulary_reads_into_a_place_vocabulary`（等於直接建立的 `PlaceVocabulary`、`all_ref_ids`、`entry_name`、`sources`）；V `test_ac4_the_version_follows_the_bytes`；V `test_ac4_the_option_keys_are_the_e2_vocabulary_keys`；V `test_ac4_load_vocabulary_takes_bytes_only` | PASS |
| (4) | PD-VOC、CL-PLN-12、CL-PLN-13 (3) 的違反由 `PlaceVocabulary` 拒絕 | V `test_ac4_place_vocabulary_rejects_each_violation_and_the_file_is_refused[29]`（每一例先證明 `PlaceVocabulary`／`PlaceOption` 自己拒絕，再證明檔案以 `place_vocabulary` 被拒：重複的 `ref_id`、入口代號與 option 代號相同、跨道路重複的入口代號、保留代號 `turnaround` 作為 option 或入口代號、重複的地名、道路與地標同名、同一道路的入口同名、六個固定選項文字作為地名、入口名稱等於固定選項文字、`start_anchor`／未知的 `kind`、道路沒有入口、地標有入口、三項或非陣列的入口、空的名稱或別名、型別錯誤、控制字元、超過 64 字元）；V `test_ac4_the_loader_delegates_the_value_rules_to_place_vocabulary`（以記錄器取代 `PlaceVocabulary`：違反 CL-PLN-13 的 options 原樣到達，載入器沒有自己的值規則）；V `test_ac4_an_empty_option_list_is_what_place_vocabulary_accepts`（D-7） | PASS |
| (4) | 鍵集合封閉；任何座標鍵被拒絕 | V `test_ac4_each_rule_rejects_the_whole_file_with_a_fixed_message[87]`：頂層、option、`source` 的多出或缺少的鍵；頂層與 option 各 12 個座標鍵（`lat`、`lon`、`lng`、`latitude`、`longitude`、`coordinates`、`coord`、`geometry`、`location`、`point`、`x`、`y`）、`source` 的 `lat`／`lon`、頂層的 `anchors`、道路的 `lat`＋`lon`；V `test_ac4_a_coordinate_inside_an_entry_pair_is_refused_too`；V `test_ac4_the_rejection_cases_cover_every_file_rule` | PASS |
| (4) | `sources` 的界限 | V `test_ac4_sources_bounds_that_are_allowed`（1、10）；V `…[no source]`、`…[11 sources]`、`…[sources an object]`、`source` 的鍵、`name`、`url`、`retrieved` 各例；V `test_a_loaded_vocabulary_made_by_hand_is_checked` | PASS |
| (5) | `kb.store` 的匯入閉包只有標準函式庫；不含 LLM、HTTP、`logging`（AST 與 `python -I`） | S `test_ac5_store_imports_only_the_standard_library_by_ast`；S `test_ac5_python_isolated_store_closure_is_the_standard_library`（`moto_copilot` 只有 `moto_copilot`、`moto_copilot.kb`、`moto_copilot.kb.store`；匯入新載入的模組都在 `sys.stdlib_module_names`；禁止清單 `anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`、`http`、`urllib.request`、`socket`、`ssl`、`logging`、`moto_copilot.planner.llm`、`experiments` 都不在）；S `test_ac5_python_isolated_the_package_loads_no_submodule`；S `test_ac5_the_package_init_has_only_a_docstring_and_an_empty_all`；S `test_ac5_no_file_environment_network_or_log_use_by_ast[3]`（沒有 `open`、`print`、`environ`、`getenv`、`read_bytes`、`urlopen`、`getLogger` 等） | PASS |
| (5) | `kb.vocabulary` 只多 `moto_copilot.planner.profile` 的閉包；不含 LLM、HTTP、`logging` | V `test_ac5_vocabulary_imports_only_the_standard_library_and_planner_profile_by_ast`（`moto_copilot` 的匯入恰為 `..planner.profile`）；V `test_ac5_python_isolated_vocabulary_adds_only_itself_to_the_profile_closure`（同一子行程先匯入 `planner.profile`，再匯入 `kb.vocabulary` 新增的非標準函式庫模組恰為 `moto_copilot.kb`、`moto_copilot.kb.vocabulary`）；V `test_ac5_python_isolated_vocabulary_alone_is_within_the_profile_closure`（各自獨立的子行程比較）；兩者都檢查同一禁止清單另加 `moto_copilot.kb.store`；S `test_ac5_no_planner_module_imports_kb_vocabulary`（DD-KB-1：`planner/` 的每個模組都不匯入 `kb.vocabulary`，含相對匯入） | PASS |
| (6) | 錯誤訊息與 `repr` 不含輸入的值 | S `test_ac6_messages_are_fixed_and_carry_no_value`（每條規則的訊息是 `KB_MESSAGES` 的固定文字、沒有格式欄位；全部 110 個拒絕案例逐一核對訊息等於固定文字、不含標記字串、沒有連鎖例外：`__cause__` 與 `__context__` 都是 `None`）；S `test_ac6_values_in_rejected_entries_do_not_appear_in_the_message`；S `test_ac6_repr_shows_counts_only`（`KnowledgeBase(entries=4)`、`KbEntry(tags=2, road_names=1)`、`KbSource()`、`KbExcerpt(excerpt_chars=N)`）；V `test_ac6_messages_are_fixed_and_carry_no_value`、`test_ac6_repr_shows_counts_only`（`LoadedVocabulary(sources=1, options=3)`、`VocabularySource()`）；V 的每個拒絕案例同樣核對 | PASS |
| — | 換行 | S `test_lf_line_endings[5]`（索引 `i/lf`、blob 沒有 CR） | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `kb.store.load_kb(raw: bytes) -> KnowledgeBase` | 嚴格 JSON（UTF-8、沒有 BOM、沒有重複的鍵、沒有 `NaN`／`Infinity`）；DD-KB-2 的全部規則；任何不符 → `KbError`（整份拒絕）。`raw` 不是 `bytes` → `TypeError` |
| `KnowledgeBase(version, kb_version, entries)` | 凍結；`version` 是 64 位小寫十六進位（`load_kb` 填入位元組的 SHA-256）；`entries` 是 `KbEntry` 的 tuple（1～60、`doc_id` 不重複）。直接建立時同樣核對；`repr` 只有筆數 |
| `KbEntry(doc_id, title, locator, source, excerpt, tags, road_names)`、`KbSource(publisher, url, retrieved)` | 凍結；建立時核對 DD-KB-2 的條目規則；`tags`、`road_names` 轉為 tuple；`repr` 只有計數 |
| `kb.store.search(kb, terms, *, limit=3) -> tuple[KbExcerpt, ...]` | DD-KB-3：分數＝`tags` 中等於某個 term 的數目＋`road_names` 中等於某個 term 的數目；分數 0 不回傳；分數高到低、同分依檔案順序；最多 `limit`（1～3）筆 |
| `KbExcerpt(doc_id, excerpt, citation)` | 凍結；`citation` 是唯讀的 `MappingProxyType`，鍵依序為 `doc_id`、`title`、`locator`（SPEC-001 4.10；`dict(x.citation)` 得到一般 dict）；建立時核對（`doc_id` 樣式、`excerpt` 不含數字、`citation.doc_id` 等於 `doc_id`）；可 hash；`repr` 只有摘要字數 |
| `KbError(ValueError)` | `rule` 屬性是規則代號；訊息是 `KB_MESSAGES[rule]`，不含輸入的值，不連鎖例外 |
| `kb.vocabulary.load_vocabulary(raw: bytes) -> LoadedVocabulary` | 嚴格 JSON；頂層、`sources` 項、option 的鍵集合封閉；`format`、`vocabulary_version`（`VOCAB-v<N>`）、`sources` 1～10（`name` 非空、`url` 以 `https://` 開頭、`retrieved` 是 `YYYY-MM-DD`）；options 以 `PlaceOption`／`PlaceVocabulary` 建立，其 `TypeError`／`ValueError` 轉為 `VocabularyError("place_vocabulary")` |
| `LoadedVocabulary(version, vocabulary_version, sources, vocabulary)`、`VocabularySource(name, url, retrieved)` | 凍結；直接建立時同樣核對；`repr` 只有計數 |
| `VocabularyError(ValueError)` | 同 `KbError` 的形式（`VOCABULARY_MESSAGES`） |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **型別是格式的一部分**：DD-KB-2／DD-KB-4 沒有寫型別的欄位（`publisher`、`name`、`format`、`kb_version` 等）要求是 JSON 字串，`publisher`、`name` 非空；陣列欄位要求是 JSON 陣列；只有 `locator` 可以是 `null` | DD-KB-2「任何不符就拒絕整份」；H-4（拒絕而不是猜測）；欄位的意義是文字 |
| D-2 | `kb_version`、`vocabulary_version` 的 `<N>` 是不以 0 開頭的正整數（`KB-v1`、`KB-v12`；拒絕 `KB-v0`、`KB-v01`） | DD-KB-2／DD-KB-4 的 `KB-v<N>`、`VOCAB-v<N>` 的最窄讀法（一個版本只有一種寫法）。內容檔 L1、L2 是 `v1`，不受影響 |
| D-3 | `url` 除了以 `https://` 開頭，還要求之後至少有一個字元（只有 `https://` 被拒絕） | 出處網址必須指向某處（DESIGN §7「附出處」）；只影響一個無意義的字串 |
| D-4 | `retrieved` 除了 `YYYY-MM-DD`（ASCII 數字）的樣式，還必須是存在的日期（`2026-02-30` 被拒絕） | 「日期格式」；H-4 |
| D-5 | 控制字元＝Unicode 類別 `Cc`（U+0000–U+001F、U+007F–U+009F，與 `profile` 的 SC-1 相同範圍）。只對 DD-KB-2 明寫的 `title`、`excerpt` 檢查；`locator`、`publisher`、`road_names`、`url` 依原文只核對長度、非空與前綴 | 不在契約之外增加拒絕條件（C-2） |
| D-6 | **分數的計算**：`tags` 與 `road_names` 分別計數後相加；同一字串同時出現在一筆條目的 `tags` 與 `road_names` 時算 2（`test_ac3_a_string_in_both_tags_and_road_names_counts_twice`） | DD-KB-3「`tags` 與 `road_names` 中與 `terms` 完全相同的字串數」的字面讀法；`tags` 只能是 ASCII，`road_names` 是道路名稱，實際內容不會重疊（C-1） |
| D-7 | 空的 `options` 由 `PlaceVocabulary` 決定（它接受），載入器不另加下限 | DD-KB-4 沒有寫 options 的筆數；PD-VOC 的規則由 `PlaceVocabulary` 承擔；L2 的 5～8 條公路是內容的要求 |
| D-8 | `KbExcerpt.citation` 是 `MappingProxyType`（唯讀），不是 `dict`；KB-2 寫入 PlanResult 時以 `dict(...)` 取得一般 dict（測試以 `plan.schema.CITATION` 驗證 `dict(...)` 的結果） | DD-KB-3「凍結的 dataclass」：凍結的物件中不放可變的 dict；`jsonschema` 的 object 型別需要 dict，所以轉換由 KB-2 進行（C-3） |
| D-9 | 物件建立時就核對（`KbEntry`、`KbExcerpt`、`KnowledgeBase`、`LoadedVocabulary`），與 `planner.profile` 的做法相同；所以 KB-2 以手工建立的 `KbExcerpt` 也不能帶數字的摘要或不一致的 Citation | DD-KB-6 (6) 依賴「`excerpt` 不含數字」；`profile.py` 的既有慣例 |
| D-10 | `search` 的 `terms` 只接受 `set`／`frozenset`，元素只接受 `str`（不接受子類別）；`limit` 只接受 `int`（不接受 `bool`），以關鍵字傳入 | DD-KB-3「`terms` 是字串的集合」、`limit=3` 在 `*` 之後；DD-KB-5 的 `query_terms` 回傳 `frozenset[str]` |
| D-11 | 錯誤帶規則代號（`rule`）與固定訊息，不帶條目索引或值；同一份檔有多處不符時回報檔案順序中第一個 | §6.1「訊息固定、不含值」 |
| D-12 | 兩個模組各自實作嚴格 JSON 的讀取（約 20 行），不共用 | DD-KB-1：`kb.vocabulary` 只能匯入標準函式庫與 `planner.profile`，`kb/__init__.py` 不能放程式 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

沒有讀取、列出或搜尋 `data/`、`.env`、GPX、保留行程；沒有讀 GitHub Issue。搜尋都指定 `src/`、`tests/`、`docs/governance/` 等明確路徑。`experiments/e2/bank/E2-VOCAB-v1.json` 只以唯讀方式讀它的 options（第 8.3 節），沒有執行 `experiments/` 下的任何腳本。測試中所有代號、名稱、摘要、網址都是虛構的值（`KB-DEMO-…`、`LM-DEMO-…`、「示範…」、`https://example.invalid/…`）。

### 8.2 突變

腳本 `<scratchpad>/kb1/mutate.py`：把 `pyproject.toml`、`src/`、`tests/conftest.py`、`tests/fixtures/contract_v02/` 與兩個新測試檔複製到 repo 之外的 `<scratchpad>/kb1/work/`，在複本中逐一套用突變、執行兩個測試檔（`-x`）、再還原；主 checkout 沒有被修改。判定：測試以 `FAILED` 結束為 KILLED、全部通過為 SURVIVED、收集錯誤為 INVALID。基準（未突變）：**268 passed**。結果 `<scratchpad>/kb1/mut-results.json`。

| ID | 類別 | 突變 | 結果（第一個失敗的測試） |
| --- | --- | --- | --- |
| M01 | DD-KB-2 拒絕 | `excerpt` 不檢查數字 | KILLED（S `…[excerpt ascii digit]`） |
| M02 | DD-KB-2 拒絕 | 只檢查 ASCII 數字（全形通過） | KILLED（S `…[excerpt full-width digit]`） |
| M03 | DD-KB-2 拒絕 | `doc_id` 以 `match`（前綴）比對 | KILLED（S `…[doc_id ascii digit]`） |
| M04 | DD-KB-2 拒絕 | `doc_id` 允許數字 | KILLED（同上） |
| M05 | DD-KB-2 拒絕 | 不偵測重複的鍵 | KILLED（S `…[repeated top key]`） |
| M06 | DD-KB-2 拒絕 | 允許 `tags` 與 `road_names` 都空 | KILLED（S `…[no tag and no road name]`） |
| M07 | DD-KB-2 拒絕 | `url` 只要以 `http` 開頭 | KILLED（S `…[http url]`） |
| M08 | DD-KB-2 拒絕 | 條目的鍵集合允許多出的鍵 | KILLED（S `…[extra entry key]`） |
| M09 | DD-KB-2 拒絕 | 不核對日期 | KILLED（S `…[date not on the calendar]`） |
| M10 | DD-KB-2 拒絕 | 接受只有 `https://` | KILLED（S `…[scheme only]`） |
| M11 | DD-KB-2 拒絕 | 允許重複的 tag／道路名稱 | KILLED（S `…[repeated tag]`） |
| M12 | DD-KB-2 拒絕 | 允許重複的 `doc_id` | KILLED（S `…[repeated doc_id]`） |
| M13 | DD-KB-2 拒絕 | `excerpt` 不檢查控制字元 | KILLED（S `…[excerpt with a newline]`） |
| M14 | DD-KB-2 拒絕 | 控制字元只看 U+0000–U+001F | KILLED（S `…[title with DEL]`） |
| M15 | DD-KB-2 拒絕 | 略過不合格的條目（部分結果） | KILLED（S `…[entry not an object]`） |
| M16 | AC(1) | `version` 改為內容的 SHA-256 | KILLED（S `test_ac1_a_valid_synthetic_kb_reads_and_its_version_is_the_sha256_of_the_bytes`） |
| S01 | 完全比對 | tag 不分大小寫 | KILLED（S `test_ac3_a_hit_needs_an_exactly_equal_string`） |
| S02 | 完全比對 | 道路名稱以子字串比對 | KILLED（同上） |
| S03 | 完全比對 | 道路名稱先做 NFKC | KILLED（S `test_ac3_no_unicode_normalisation`） |
| S04 | 完全比對 | 去除前後空白後比對 | KILLED（S `test_ac3_a_hit_needs_an_exactly_equal_string`） |
| S05 | 計分 | 不計 `road_names` | KILLED（同上） |
| S06 | 計分 | 以集合聯集計分（重疊算 1） | KILLED（S `test_ac3_a_string_in_both_tags_and_road_names_counts_twice`） |
| O01 | 同分順序 | 同分依檔案的反序 | KILLED（S `test_ac3_order_is_by_score_then_by_file_order`） |
| O02 | 同分順序 | 同分依 `doc_id` 字母順序 | KILLED（同上） |
| O03 | 同分順序（確定性） | 同分依 `hash(doc_id)`（隨 hash seed 改變） | KILLED（同上） |
| O04 | 排序 | 不排序（只依檔案順序） | KILLED（同上） |
| O05 | 排序 | 分數低到高 | KILLED（同上） |
| O06 | `limit` | 不截斷 | KILLED（同上） |
| O07 | `limit` | 不核對 1～3 | KILLED（S `test_ac3_limit_bounds`） |
| O08 | `limit` | 接受 `bool` | KILLED（同上） |
| O09 | 型別 | `terms` 接受任何可迭代物件 | KILLED（S `test_ac3_argument_types`） |
| V01 | DD-KB-4 | option 的鍵集合允許多出的鍵（座標鍵） | KILLED（V `…[extra option key]`） |
| V02 | DD-KB-4 | 頂層的鍵集合允許多出的鍵 | KILLED（V `…[extra top key]`） |
| V03 | DD-KB-4 | `load_vocabulary` 不核對 `sources` 的筆數 | **SURVIVED**（等價突變：`LoadedVocabulary.__post_init__` 同樣核對 1～10，被拒絕的規則代號也相同；見 V09） |
| V09 | DD-KB-4 | 兩處的 `sources` 筆數核對都移除 | KILLED（V `…[no source]`） |
| V04 | DD-KB-4 | `source` 的鍵集合允許多出的鍵 | KILLED（V `…[extra source key]`） |
| V05 | DD-KB-4 | 略過 `PlaceOption` 拒絕的 option（部分結果） | KILLED（V `test_ac4_place_vocabulary_rejects_each_violation_and_the_file_is_refused[reserved code as option ref_id (CL-PLN-12)]`） |
| V06 | DD-KB-4 | `PlaceVocabulary` 拒絕時改用空的詞彙表 | KILLED（V `…[repeated option ref_id]`） |
| V07 | DD-KB-4 | `sources` 的 `url` 不核對 | KILLED（V `…[http source url]`） |
| V08 | DD-KB-4 | 不偵測重複的鍵 | KILLED（V `…[repeated top key]`） |
| R01 | AC(6) | `KnowledgeBase.repr` 列出 `doc_id` | KILLED（S `test_ac6_repr_shows_counts_only`） |
| R02 | AC(6) | 錯誤訊息附上最後檢查的文字 | KILLED（S `…[not utf-8]`） |
| R03 | AC(6) | UTF-8 的錯誤連鎖原例外 | KILLED（同上） |
| R04 | AC(6) | `LoadedVocabulary.repr` 列出網址 | KILLED（V `test_ac6_repr_shows_counts_only`） |
| I01 | DD-KB-1 | `store.py` 匯入 `logging` | KILLED（S `test_ac5_store_imports_only_the_standard_library_by_ast`） |
| I02 | DD-KB-1 | `vocabulary.py` 匯入 `kb.store` | KILLED（V `test_ac5_vocabulary_imports_only_the_standard_library_and_planner_profile_by_ast`） |

**46 個突變：45 KILLED、1 SURVIVED（V03，等價突變，由 V09 證明兩處同時移除會被抓到）、0 INVALID、0 未套用。** 派工要求的三類（DD-KB-2 的拒絕規則、完全比對、確定的同分順序）都在其中（M01～M15、S01～S06、O01～O03）。第一次執行中 M13 的比對字串沒有套用、V05 的寫法造成收集錯誤，兩者都改寫後重跑（上表是重跑的結果）。`mutate.py` SHA-256 `cf6f6e272f1de8af06b91225db8efcf9aabef049e2ea5b1b765c65fc7e254104`、`mut-results.json` `b1dba3ee59019b917863a6426d3063221b3a85a1349c5303177e9b124c6f6b60`、`mutate-log.txt` `e229a40b7a09c007e81182678edf2b576cf067f8edded790391750aa99abc84e`（不進 git）。

### 8.3 匯入閉包與 E2 詞彙的鍵

| 核對 | 結果 |
| --- | --- |
| `kb.store`（`python -I`，只計匯入敘述新載入的模組） | `moto_copilot` 只有 `moto_copilot`、`moto_copilot.kb`、`moto_copilot.kb.store`；其餘都是標準函式庫（`hashlib`、`json`、`re`、`unicodedata`、`dataclasses`、`datetime` 等）；禁止清單都不在（S `test_ac5_python_isolated_store_closure_is_the_standard_library`） |
| `kb.vocabulary`（`python -I`） | 在 `planner.profile` 已載入的子行程中，再匯入 `kb.vocabulary` 新增的非標準函式庫模組恰為 `moto_copilot.kb`、`moto_copilot.kb.vocabulary`；單獨匯入時也只比 `planner.profile` 的閉包多這兩個；不含 `kb.store`、`planner.llm`、`anthropic`、HTTP client、`logging`（V `test_ac5_python_isolated_*`） |
| AST | `store.py` 只有標準函式庫的絕對匯入；`vocabulary.py` 的專案匯入恰為一個 `..planner.profile`；`__init__.py` 只有說明與 `__all__ = []`；三個檔沒有 `open`、`print`、`environ`、`getenv`、`urlopen`、`getLogger` 等（S、V `test_ac5_*`） |
| `planner` 不匯入 `kb.vocabulary` | S `test_ac5_no_planner_module_imports_kb_vocabulary`（含相對匯入的解析）。現在 `planner` 不匯入 `kb` 的任何模組；KB-2 加入 `kb.store` 時此測試仍然適用 |
| E2 詞彙的鍵相容（一次性的核對，不進測試） | 以 `PYTHONPATH=src` 讀 `experiments/e2/bank/E2-VOCAB-v1.json` 的 9 個 options，每個的鍵集合都等於 `OPTION_KEYS`；以它們與一筆合成的 `sources` 組成 `moto-vocabulary/1` 文件，`load_vocabulary` 讀入為 `LoadedVocabulary(sources=1, options=9)`。輸出只有這兩行，沒有寫任何檔。測試本身只用合成資料（派工要求），所以這項核對不在測試中 |

### 8.4 pytest 與 `moto_copilot.contracts`

- 兩個新測試檔（主 checkout，commit 之前）：`.venv/Scripts/python.exe -m pytest -q tests/test_kb_store.py tests/test_kb_vocabulary.py`：**268 passed in 1.69s**。
- `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json`：`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 都是 OK，exit 0。
- 完整 pytest（主 checkout，開始時 HEAD `ade7051`，Git Bash，repo 根目錄）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，14:58:54～15:07:08（+08:00）。結果：**16109 passed in 492.56s (0:08:12)**，exit 0；`FAILED`／`ERROR` 的行數是 0。執行期間並行的 DA 加了 `b0e064c`、`9c2cb2a`，只動 `docs/governance/records/`（`git diff --quiet ade7051 9c2cb2a -- src tests experiments app` 成立），所以受測的程式與測試就是 `ade7051` 的內容。輸出檔 `<scratchpad>/kb1/full-pytest.txt`（SHA-256 `d2e8fbeb26a2de7219ba8befb0716616179d937d8417effa90b78525702234a8`，不進 git）。

### 8.5 範圍、凍結檔與私有資料閘門

- `git diff --stat fa6525f ade7051`：

  ```text
   src/moto_copilot/kb/__init__.py   |  13 +
   src/moto_copilot/kb/store.py      | 403 ++++++++++++++++++++++
   src/moto_copilot/kb/vocabulary.py | 244 +++++++++++++
   tests/test_kb_store.py            | 696 ++++++++++++++++++++++++++++++++++++++
   tests/test_kb_vocabulary.py       | 383 +++++++++++++++++++++
   5 files changed, 1739 insertions(+)
  ```

  `git diff --stat 5887e5d ade7051` 另外只有 Orchestrator 的 `fa6525f`（run record 3 行），不是本 Executor 的變更。
- `git diff --quiet 5887e5d ade7051 -- experiments src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/planner src/moto_copilot/plan src/moto_copilot/validator src/moto_copilot/app app DESIGN.md README.md prototype pyproject.toml docs/requirement docs/spec CLAUDE.md AGENTS.md .claude` 成立：兩個 `prompts.py`、`budget.py`、`transport.py`、`privacy.py`、`experiments/e2/`、`experiments/freeze/`、FM-6 的 16 個檔都沒有改動（D-39）；`git diff --name-only 5887e5d ade7051 -- tests` 只有兩個新測試檔，`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 所在的檔沒有改動，並在完整 pytest 中通過。
- 換行：`git ls-files --eol` 五個檔都是 `i/lf w/lf`。
- **私有資料閘門**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。

### 8.6 H-3、H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）與最終判定

**H-4（拒絕而不是猜測）**
- 每一條 DD-KB-2、DD-KB-4 的規則都有拒絕的測試，拒絕是整份的（S `test_ac2_a_bad_last_entry_rejects_the_file_and_returns_nothing_in_part`；突變 M15、V05、V06：略過不合格的部分或以空的詞彙表代替都被抓到）。沒有任何預設值或修補：缺鍵、多鍵、型別錯誤一律拒絕。
- 檢索沒有斷詞、正規化、大小寫或模糊比對（S01～S06）；沒有命中就是 `()`，不以其他條目補足（S `test_ac3_no_hit_gives_an_empty_tuple`）；排序與同分順序確定（O01～O05、不同 hash seed 的子行程）。
- 詞彙表的值規則只由 `PlaceVocabulary`／`PlaceOption` 判定，載入器沒有放寬或另立規則（V `test_ac4_the_loader_delegates_*`）。

**H-3（出處與宣稱）**
- `KbExcerpt.citation` 的鍵恰為 SPEC-001 4.10 的 `doc_id`、`title`、`locator`，值來自被檢索的條目，`dict(...)` 通過 `plan.schema.CITATION`；`citation.doc_id` 必須等於摘要的 `doc_id`（手工建立也一樣），所以一筆摘要不能掛上別的條目的出處。
- `excerpt` 與 `doc_id` 不含任何 `Nd` 數字（ASCII、全形與其他文字系統的數字都被拒絕），符合 DD-KB-2 的目的（規則 5 不會把代號或摘要當成數值）。
- 用語：模組說明寫明條目是公開出處的摘要、不是本專題驗證過的事實（DD-KB-9）；沒有任何文字稱 `ETA_safe` 為百分位數、把降雨機率門檻寫成官方警特報、或與 Google Maps 比較。測試中的合成摘要明寫「不是官方警特報」。本 worklog 沒有 AB-9 或任何實驗的 PASS 陳述：**AB-9 不因 KB-1 記為 PASS**（SPEC-KB 第 8 節）。

**最終判定**（以最終 diff）：H-1 不涉及；H-2 不涉及（第 0 節的理由不變：KB-1 沒有送出任何內容，測試沒有真實座標）；H-3、H-4 涉及（與開始時相同，沒有新的類別）。

### 8.7 私有資料、憑證與外部活動

沒有網路、API、LLM 或 GitHub 的呼叫；沒有建立 `anthropic` client 或 `SpendAuthorization`；沒有讀 `.env` 或環境變數中的金鑰；沒有執行 `experiments/` 下的腳本。突變與 pytest 的輸出只在 scratchpad（repo 之外）。

## 9. Audit status

本 work item 是 Formal 的 Ticket，涉及 H-3、H-4：**需要 independent audit（R1）**，由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的驗證是 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| ID | 內容 | Required authority |
| --- | --- | --- |
| C-1 | **DD-KB-3 的分數在重疊時的讀法**（D-6）：同一字串同時在一筆條目的 `tags` 與 `road_names` 時算 2（分別計數後相加）。另一種讀法是算 1（集合聯集）。`tags` 只能是 ASCII 的 `[A-Za-z0-9_]`，道路名稱是中文的公路名稱，L1 的內容實際上不會重疊，所以不影響 L1、KB-2 的結果；若 DA 要聯集的讀法，改動只在 `search` 的一行與一個測試 | **DA**（知悉；有不同意見時裁決） |
| C-2 | 控制字元只依原文檢查 `title`、`excerpt`（D-5）；`locator`、`road_names`、`publisher`、詞彙表的 `sources.name` 沒有控制字元的限制。這些值在 KB-2 會進入 PlanResult 的 Citation（`title`、`locator`）或檢索（`road_names`）。L1 的內容由人工撰寫並以 `load_kb` 讀回，風險低；是否要在 DD-KB-2 加上這一條由 DA 決定 | **DA** |
| C-3 | `KbExcerpt.citation` 是唯讀的 `MappingProxyType`（D-8）；KB-2 在 `rule5_gate` 填 `explanation.citations` 時要以 `dict(...)` 轉為一般 dict，否則 `jsonschema` 的 object 型別核對會失敗 | Orchestrator（寫進 KB-2 的派工）；KB-2 的 Executor |
| C-4 | D-1～D-4、D-10 的較窄讀法（型別、`<N>` 不以 0 開頭、`https://` 之後至少一個字元、存在的日期、`terms` 只接受 `set`／`frozenset`）。都是 fail-closed 方向，L1、L2 的內容依格式寫就不受影響 | R1 核對 |
| C-5 | 第一次執行因網路錯誤（`ENOTFOUND`）中斷，transcript 中有 1 則 `<synthetic>` 訊息（第 2 節）；其餘 102 則都是 (`claude-opus-5-5`, `high`)。派工者核對 binding 時請把這一則判讀為 harness 的錯誤訊息 | Orchestrator（binding 核對） |

Remaining work：R1（Orchestrator 派工）；C-1、C-2 交 DA；C-3 寫進 KB-2 的派工。

## 11. Artifacts、commit 與最終驗證

| 項目 | 值 |
| --- | --- |
| 實作 commit | `ade7051`（`ade7051f681f4108b6c8ddd5a060d64a7e42d370`，parent `fa6525f`）：`[Modify] – Add the knowledge base and vocabulary file readers (KB-1, #77)`；5 個檔，1739 行新增；沒有 Co-Authored-By 或工具標記 |
| 換行 | `git ls-files --eol`：五個檔都是 `i/lf w/lf` |
| 本 worklog | 之後的 record-only commit（`docs/governance/records/worklog/issue-77.md`） |
| 不 stage | `docs/review/ui-delta-review-20261120.zip` |
| 不進 git 的 evidence | `<scratchpad>/kb1/`：`mutate.py`、`mut-results.json`、`mutate-log.txt`、`full-pytest.txt`、`full-start.txt`（`<scratchpad>` 是本 session 的 scratchpad 目錄，在 repo 之外） |

### 11.1 實作 commit 中各檔的 SHA-256（`git show ade7051:<path> | sha256sum`）

- `src/moto_copilot/kb/__init__.py` `4db6dc3cc1dfaa96f70acf13039e62be5aa4275c0968cc3c95f80d6f1b6c1fe4`
- `src/moto_copilot/kb/store.py` `9d2a027118b6b2b259969dd691c411cf217b36c2ac98603475d5bf230f21c6e1`
- `src/moto_copilot/kb/vocabulary.py` `cfc477b6e67c33a9e9d2ff739807352939f1e9ff3539012104e258f541c0e295`
- `tests/test_kb_store.py` `79ba6082fc0b9b81d611c7921302be347f0cef5d7afc0af0f40e82fff965d8fb`
- `tests/test_kb_vocabulary.py` `054d993a3810fb8afdd8df763f4888b88c1c195959ac0e11f5726ec6f6c4dc9b`

## 12. 沒有做的事

- 沒有實作 KB-2（`kb_query.py`、`explain_kb.py`、`PlanContext.knowledge`）；沒有寫知識庫或詞彙表的內容檔（L1、L2）。
- 沒有修改任何既有的檔、兩個 `prompts.py`、E2 或 FM-6 的檔。
- 沒有 push、PR、合併；沒有讀或寫 GitHub Issue；沒有修改 run record。

## 13. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（R1 record `e74030c` 之後）；上文沒有改動。與檔首「狀態」列不一致時以本節為準。**狀態：DONE。**

### 13.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-77-c1-r1.md`（commit `e74030c`，SHA-256 `5a6527ae4ec1b159777f686fec4b35c7451643c7c1c80ff50a6e60351bc0ff98`）；`primary_reviewer`：agy（fresh、`--new-project`，worktree 的 detached HEAD `1eeb07d`，BASE `fa6525f`；run record 事件 327）。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 0、routing signals 0。AC (1)～(6) 逐項 PASS；H-3、H-4 的最低核對通過；Executor 的 H-2「不涉及」判定、C-4（D-1～D-4、D-10）與 D-7（空的 `options`）都判定在契約內。
- Reviewer 自行執行：五個 KB-1 檔的 SHA-256 與本 worklog 第 11.1 節一致；兩個測試檔兩次（`268 passed`，第二次加 `-rxX`，沒有 xfail／xpass／skip，也沒有這類標記）；`kb.store`、`kb.vocabulary` 的 `python -I` 匯入閉包；12 項獨立突變（12 項 KILLED）。
- Reviewer 記為 NOT VERIFIED 的項目（required authority 都是 Orchestrator）：派工與 Executor 的正式 binding；完整 pytest 與 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`（agy 的 sandbox 中不執行完整套件；本 worklog 第 8.4 節的 `16109 passed` 是 Executor 的證據）；git 的核對（sandbox 中 `git` 無法使用）。依 Orchestrator 的 P8 指示，git 的核對已由 Orchestrator 自行完成：`ade7051` 只變更五個 KB-1 檔；`fa6525f` 到 `1eeb07d` 之間，`docs/governance/records/` 以外只有這五個檔有變更；私有資料閘門是 0。本 Executor 在寫本節時以 `git diff --stat fa6525f 1eeb07d` 再看一次，結果相同（其餘 5 個檔都在 `docs/governance/records/` 下）；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0。
- **最終受審 subject：實作 commit `ade7051`**（`src/moto_copilot/kb/__init__.py`、`store.py`、`vocabulary.py`、`tests/test_kb_store.py`、`tests/test_kb_vocabulary.py`）。R1 之後沒有 correction，subject 不變；`git diff --name-only ade7051 HEAD -- src/moto_copilot/kb tests/test_kb_store.py tests/test_kb_vocabulary.py` 是空的。

### 13.2 DA 的裁決與 concerns 的最終狀態

DA 的 record：`docs/governance/records/decisions/decision-20261203-issue77-qda.md`（commit `1eeb07d`，SHA-256 `98fa329ab2bb5bba6e92c3d2ab8c63fb1b7ccc6e701b346a96afe86da88e7d0d`）；同一 commit 在 `derivation-spec-kb.md` 追加第 15 節（CL-KB-1、CL-KB-2；SPEC-KB 的版本不變）。

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-KB-1：在契約內，維持**。分數依兩個清單的元素各自計數，同一字串同時在 `tags` 與 `road_names` 算 2，兩個清單不先合併去重（D-6；對應測試 `test_ac3_a_string_in_both_tags_and_road_names_counts_twice`）。不需要 correction | `decision-20261203-issue77-qda.md` 第 1 節、CL-KB-1 |
| C-2 | **由 DA 寫定為 CL-KB-2：在契約內，維持**。控制字元的拒絕規則只適用於 `title`、`excerpt`；KB-1、KB-2 都不另加規則或過濾。內容層級的核對（每個字串值沒有 `Cc`、`tags` 與 `road_names` 不重疊）由 L1、L2 的 worklog 記錄。不需要 correction | 同上第 2 節、CL-KB-2 (1)～(3) |
| C-3 | **未裁決，照原安排**：KB-2 寫 Citation 時以 `dict(...)` 轉換 `KbExcerpt.citation`；DA record 第 4 節寫明由 Orchestrator 寫進 KB-2 的派工 | `decision-20261203-issue77-qda.md` 第 4 節（KB-2 列） |
| C-4 | **在契約內**（R1 判定，無 finding） | `issue-77-c1-r1.md` 第 4.3 節 |
| C-5 | **交給 binding 核對**：transcript 中 1 則 `<synthetic>` 是網路錯誤時 harness 產生的訊息；正式核對由 Orchestrator 記入 run record | `issue-77-c1-r1.md` 第 6 節（binding 為 NOT VERIFIED，屬派工者） |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 13.3 Tracked items（不在本 Ticket 執行）

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-77-1（C-3） | KB-2 在 `rule5_gate` 填 `explanation.citations` 時，以 `dict(excerpt.citation)` 取得一般 dict | Orchestrator（KB-2 的派工）；KB-2 的 Executor |
| TI-77-2（CL-KB-2 (2)、(3)） | L1 的 worklog 記錄 `kb-v1.json` 每個字串值沒有 `Cc` 字元、`tags` 與 `road_names` 沒有相同的字串；L2 的 worklog 記錄 `vocabulary-v1.json` 的 `sources[].name`、`sources[].url` 沒有 `Cc` 字元；不合格時改內容，不改載入器 | W-KB-CONTENT、W-KB-VOCAB 的 Executor；SPEC-KB 的 SIA |

### 13.4 Remaining work

- Executor 的工作已完成。本節沒有修改程式或測試，也沒有重新執行測試（P8 指示）。結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；push、PR、合併保留給 acceptor（RB-1）。
- 本節的 commit 只含本 worklog。同一 checkout 中的 ING-1 Executor 的檔（例如 `docs/governance/records/worklog/issue-79.md`）沒有讀寫或 stage。
