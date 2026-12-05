# Audit Record — Issue #77（KB-1）：知識庫與詞彙表檔的讀取（`kb/`）— Cycle 1 R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-KB v1（`docs/governance/records/decisions/derivation-spec-kb.md` §5 DD-KB-1～4、§6.0、§6.1、§9、§12，以及 `decision-20261203-issue77-qda.md` 追加之 §15 CL-KB-1、CL-KB-2）→ GitHub Issue #77（body UTF-8 SHA-256：`4b678043f63c62622f26cabed76038bca25d67d9576c59f76355ffbb9d604718`，與 run record §4 一致）；詞彙表規則依 `src/moto_copilot/planner/profile.py`（PD-VOC、CL-PLN-12、CL-PLN-13 (3)） |
| Subject | Worktree detached HEAD `1eeb07d`；BASE `fa6525f`；受審實作 commit `ade7051`（新增 `src/moto_copilot/kb/__init__.py`、`src/moto_copilot/kb/store.py`、`src/moto_copilot/kb/vocabulary.py`、`tests/test_kb_store.py`、`tests/test_kb_vocabulary.py`）；worklog commit `492c00e`（`docs/governance/records/worklog/issue-77.md`） |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（agy，Minimal Operational Governance v2.2；Bindings m8／m9 O-7） |
| Run record | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 327 為本次派工；事件 30 為 Bindings m8 生效） |
| 日期 | 2026-12-03 |

## 1. Assurance（Bindings 第 3.3、3.7、5 節）

### (a) Context independence 四項 properties

1. **Independent context**：本審查於全新 agy conversation 以 `--new-project` 啟動，未繼承 Executor 或派工者對話；僅以 bounded pack 作為入口，自行讀取契約、原始碼與測試形成獨立判斷。
2. **Verifiable binding**：agy 自 Bindings m8（run record 事件 30）起為 preferred `primary_reviewer`（O-7）。本次派工與 Executor 之正式 binding 證據由派工者於 `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 327 核對並記錄（Bindings §3.3 (3)）；本審查者記為 **NOT VERIFIED**（待派工者核對）。
3. **Autonomous access**：本審查者於專用 git worktree 內自行讀取契約、原始碼與測試，執行目標 pytest、獨立 `python -I` 匯入閉包核對，並於 agy scratch 目錄複本執行獨立突變測試；未讀取 worktree 外之 repo 檔案，未接觸 `data/`、`.env` 或任何網路服務。
4. **Self-written record**：本檔 `docs/governance/records/audit/issue-77-c1-r1.md` 由本審查者自行寫入，為本 worktree 內唯一新增之檔案，未修改任何既有檔案。

### (b) Model diversity

- **Executor**：依 run record 事件 325 與 worklog §2 宣告為 `gov-executor`（`claude-opus-5-5`／`high`；正式 binding 核對由派工者於 run record 記錄）。
- **Primary Reviewer**：agy，Gemini 4 Neon (Medium)（session 層級 binding 證據由派工者於 run record 事件 327 記錄）。
- **結論**：雙方宣告分屬不同模型家族，惟正式 binding 核對皆尚未由本審查者驗證（屬派工者職責），依規則記為 **no model diversity claim**。

## 2. 審查範圍與執行之核對

### 2.1 檔案與雜湊核對（工作樹內）

確認 `src/moto_copilot/kb/` 僅含 `__init__.py`、`store.py`、`vocabulary.py`（無多餘模組），並以 PowerShell `Get-FileHash -Algorithm SHA256` 核對五個 KB-1 檔案之 SHA-256，與 worklog `docs/governance/records/worklog/issue-77.md` §11.1 完全一致：

- `src/moto_copilot/kb/__init__.py`：`4db6dc3cc1dfaa96f70acf13039e62be5aa4275c0968cc3c95f80d6f1b6c1fe4`
- `src/moto_copilot/kb/store.py`：`9d2a027118b6b2b259969dd691c411cf217b36c2ac98603475d5bf230f21c6e1`
- `src/moto_copilot/kb/vocabulary.py`：`cfc477b6e67c33a9e9d2ff739807352939f1e9ff3539012104e258f541c0e295`
- `tests/test_kb_store.py`：`79ba6082fc0b9b81d611c7921302be347f0cef5d7afc0af0f40e82fff965d8fb`
- `tests/test_kb_vocabulary.py`：`054d993a3810fb8afdd8df763f4888b88c1c195959ac0e11f5726ec6f6c4dc9b`

### 2.2 目標測試執行（前景、使用 agy scratch `--basetemp`）

因派工說明指出 agy sandbox 內完整套件會停住且 `.venv/tmp` 可能觸發 `PermissionError`，依指示僅於前景執行目標測試並帶入 `-p no:cacheprovider --basetemp=<agy scratch>`：

1. `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pytest1 tests/test_kb_store.py tests/test_kb_vocabulary.py`
   - 結果：**`268 passed in 2.90s`**，exit 0。
2. `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pytest2 tests/test_kb_store.py tests/test_kb_vocabulary.py`
   - 結果：**`268 passed in 2.01s`**，exit 0（無 xfail、無 xpass、無 skip）。
3. `Select-String -Path 'tests/test_kb_store.py','tests/test_kb_vocabulary.py' -Pattern 'xfail|skip'`
   - 結果：無輸出（確認無任何 `xfail` 或 `skip` 標記）。

### 2.3 獨立 `python -I` 匯入閉包核對

1. `kb.store`：以 `python -I` 載入 `moto_copilot.kb.store` 後，新載入之非標準函式庫模組僅為 `['moto_copilot', 'moto_copilot.kb', 'moto_copilot.kb.store']`；禁止清單（`anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`、`http`、`urllib.request`、`socket`、`ssl`、`logging`、`moto_copilot.planner`、`experiments`）命中 `[]`。
2. `kb.vocabulary`：於已載入 `moto_copilot.planner.profile` 之 `python -I` 子行程再載入 `moto_copilot.kb.vocabulary`，新增之非標準函式庫模組僅為 `['moto_copilot.kb', 'moto_copilot.kb.vocabulary']`；禁止清單（含 `moto_copilot.planner.llm`、`moto_copilot.kb.store`、`logging`、HTTP／LLM 套件）命中 `[]`。

### 2.4 獨立突變測試（於 agy scratch 暫存複本執行）

將 `src/`、`tests/conftest.py`、`tests/fixtures/contract_v02/`、`tests/test_kb_store.py`、`tests/test_kb_vocabulary.py`、`pyproject.toml` 複製至 `<scratch>\mut_work`，植入 12 項定向突變並逐一執行對應測試（`-x`），未改動 worktree：

| ID | 目標檔 | 突變內容 | 結果（第一個失敗測試） |
| --- | --- | --- | --- |
| M1 | `kb/store.py` | 允許重複 `doc_id` | KILLED（`test_ac2_each_rule_rejects_the_whole_file_with_a_fixed_message[repeated doc_id]`） |
| M2 | `kb/store.py` | 允許 `excerpt` 含數字 | KILLED（`test_ac2_each_rule_rejects_the_whole_file_with_a_fixed_message[excerpt ascii digit]`） |
| M3 | `kb/store.py` | `load_kb` 略過不合格條目（回傳部分結果） | KILLED（`test_ac2_each_rule_rejects_the_whole_file_with_a_fixed_message[entry not an object]`） |
| M4 | `kb/store.py` | `search` 對 `road_names` 改為子字串比對 | KILLED（`test_ac3_a_hit_needs_an_exactly_equal_string`） |
| M5 | `kb/store.py` | `search` 對 `tags` 改為不分大小寫比對 | KILLED（`test_ac3_a_hit_needs_an_exactly_equal_string`） |
| M6 | `kb/store.py` | `search` 同分改依檔案反序 | KILLED（`test_ac3_order_is_by_score_then_by_file_order`） |
| M7 | `kb/store.py` | `KbError("url")` 訊息夾帶輸入 `url` 值 | KILLED（`test_ac2_each_rule_rejects_the_whole_file_with_a_fixed_message[http url]`） |
| M8 | `kb/vocabulary.py` | `option` 鍵集合允許額外 `lat` 鍵 | KILLED（`test_ac4_each_rule_rejects_the_whole_file_with_a_fixed_message[option coordinate key lat]`） |
| M9 | `kb/store.py` | 匯入 `logging` | KILLED（`test_ac5_store_imports_only_the_standard_library_by_ast`） |
| M10 | `kb/vocabulary.py` | 匯入 `kb.store` | KILLED（`test_ac5_vocabulary_imports_only_the_standard_library_and_planner_profile_by_ast`） |
| M11 | `kb/store.py` | 允許僅有 `"https://"` 之 `url` | KILLED（`test_ac2_each_rule_rejects_the_whole_file_with_a_fixed_message[scheme only]`） |
| M12 | `kb/vocabulary.py` | 略過 `PlaceOption` 拒絕之 option（部分結果） | KILLED（`test_ac4_place_vocabulary_rejects_each_violation_and_the_file_is_refused[reserved code as option ref_id (CL-PLN-12)]`） |

**結果：12／12 KILLED**，暫存複本已於腳本結束時清除。

## 3. AC (1)～(6) 逐項核對

| AC | 契約要求 | 程式與測試證據 | 判定 |
| --- | --- | --- | --- |
| AC(1) | 合格合成知識庫讀入，`version` 為位元組 SHA-256 | `kb/store.py:354-372`（`hashlib.sha256(raw).hexdigest()`）；`KnowledgeBase`（`:235-263`）凍結；`test_kb_store.py:84-133` 驗證四筆條目、欄位、位元組相異即 `version` 相異、上下界（60 筆、12 tag、8 道路名稱、60／120／200 字元、`locator=None`、`KB-v12`）與僅接受 `bytes` | PASS |
| AC(2) | DD-KB-2 每一條規則各有拒絕案例，整份拒絕不回傳部分結果 | `kb/store.py:71-176,181-263,299-372` 涵蓋 UTF-8、嚴格 JSON（禁 BOM／`NaN`／`Infinity`）、重複鍵、封閉鍵集合、`format`、`kb_version`、`entries` 1～60、`doc_id` 樣式與唯一性、`title`（1～60、無 `Cc`）、`locator`（`null` 或 1～200）、`source`（`publisher`、`https://`、`YYYY-MM-DD` 存在日期）、`excerpt`（1～120、無 `Cc`、無 Unicode `Nd` 數字）、`tags`（0～12 不重複 ASCII）、`road_names`（0～8 不重複非空）、兩者不可同空；`test_kb_store.py:154-305` 含 110 個 parametrized 拒絕案例、`test_ac2_the_rejection_cases_cover_every_rule` 與 `test_ac2_a_bad_last_entry_rejects_the_file_and_returns_nothing_in_part`；突變 M1～M3、M11 皆 KILLED。依 CL-KB-2 (1)，`locator`、`publisher`、`url`、`road_names` 不檢查控制字元不屬 finding | PASS |
| AC(3) | 完全相同比對、分數排序與同分檔案順序、`limit` 界限、無命中回傳空 tuple、確定性、`KbExcerpt` 與 Citation | `kb/store.py:266-294,377-403`：`tag in terms` 與 `name in terms` 完全比對並相加（符合 CL-KB-1 重疊算 2）；`(-score, index)` 排序；`limit` 僅關鍵字 `int` 1～3；無命中回傳 `()`；`KbExcerpt.citation` 為唯讀 `MappingProxyType`，鍵為 SPEC-001 4.10 之 `doc_id`、`title`、`locator`；`test_kb_store.py:310-467` 涵蓋大小寫／子字串／空白／Unicode NFC-NFD-NFKC、排序、CL-KB-1、4 種 `PYTHONHASHSEED` 子行程確定性與 `plan.schema.CITATION` 驗證；突變 M4～M6 皆 KILLED | PASS |
| AC(4) | 詞彙表讀入 `PlaceVocabulary`；PD-VOC／CL-PLN-12／CL-PLN-13 (3) 由 `PlaceVocabulary` 拒絕；鍵集合封閉；`sources` 界限；任何座標鍵被拒絕 | `kb/vocabulary.py:50-55,102-244` 核對嚴格 JSON、重複鍵、封閉鍵集合（`VOCABULARY_FILE_KEYS`、`SOURCE_KEYS`、`OPTION_KEYS` 與 `experiments/e2/bank/E2-VOCAB-v1.json` 鍵一致）、`sources` 1～10，並將 `options` 交由 `PlaceOption`／`PlaceVocabulary`（`planner/profile.py:103-220`）核對；`test_kb_vocabulary.py:72-295` 涵蓋 29 類 `PlaceVocabulary` 違規、monkeypatch 委派驗證、87 個檔案拒絕案例（含 12 種座標鍵於頂層／option、`lat`/`lon` 於 source、`anchors` 於頂層、entry pair 夾帶座標）；突變 M8、M12 皆 KILLED | PASS |
| AC(5) | 匯入閉包：`kb.store` 僅標準函式庫；`kb.vocabulary` 僅多 `planner.profile` 閉包；兩者不含 LLM、HTTP、`logging`（AST 與 `python -I`）；`kb/__init__.py` 不匯入子模組 | `kb/__init__.py:1-13` 僅 docstring 與 `__all__ = []`；`kb/store.py:28-36` 僅標準函式庫；`kb/vocabulary.py:24-33` 僅標準函式庫與 `..planner.profile`；`test_kb_store.py:566-673`、`test_kb_vocabulary.py:324-383`、本審查者獨立 `python -I` 核對（§2.3）及突變 M9、M10 皆通過 | PASS |
| AC(6) | 錯誤訊息與 `repr` 不含輸入值 | `kb/store.py:78-111,198-199,231-232,262-263,293-294,320-334` 與 `kb/vocabulary.py:62-91,122-123,153-155,179-193,209-218`：所有錯誤訊息皆為固定常數、無格式佔位符、於 `except` 區塊外拋出使 `__cause__` 與 `__context__` 均為 `None`；所有 `repr` 僅顯示計數；`test_kb_store.py:70-80,525-561`、`test_kb_vocabulary.py:63-67,299-320` 與突變 M7 驗證通過 | PASS |

## 4. 高風險類別與 Executor Concerns 判定

### 4.1 H-3（出處與宣稱）與 H-4（拒絕而不是猜測）最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-3**：每筆知識庫條目均具 `source`（`publisher`、`https://` 網址、存在之日曆日期）且 `KbExcerpt.citation` 強制 `citation["doc_id"] == doc_id` 與 SPEC-001 4.10 三鍵；`doc_id` 與 `excerpt` 拒絕所有 Unicode `Nd` 數字，避免成為規則 5 不可追溯數值來源；詞彙表強制 1～10 筆 `sources`。`kb/store.py:20` 明載條目為公開出處摘要而非本專題驗證事實（DD-KB-9），無違禁宣稱，亦無虛報 AB-9 或實驗 PASS。**核對通過。**
- **H-4**：任何違反格式、型別、邊界或詞彙規則之輸入皆以固定訊息整份拒絕、無部分結果、無預設值填補；檢索僅採完全比對且無命中回傳 `()`；`KbError`／`VocabularyError` 皆不連鎖原例外。**核對通過。**

### 4.2 Executor H-2「不涉及」判定

核對 `decision-20261117-high-risk-categories.md` §3.2 全部六項條件與 SPEC-KB §6.1：`kb/` 不開檔（僅收 `bytes`）、不組成送往第三方或 LLM 之內容（屬 KB-2）、不修改 `.gitignore` 或隱私裁切邏輯；兩個測試檔僅使用合成值（`KB-DEMO-…`、`LM-DEMO-…`、`RD-DEMO-…`、「示範…」、`https://example.invalid/…`，僅於被拒絕之座標鍵測試使用 `0.0`）。DA 於 SPEC-KB §6.1 亦僅標示 H-3、H-4。**判定：Executor 之 H-2「不涉及」結論正確，無 finding。**

### 4.3 Executor C-4（較嚴格之 fail-closed 讀法：D-1～D-4、D-10）

逐項核對是否與契約衝突：
1. **D-1**（文字欄位須為 JSON 字串、`publisher`／`name` 非空、陣列欄位須為 JSON 陣列）：符合 DD-KB-2／DD-KB-4 與 H-4，無衝突。
2. **D-2**（`KB-v<N>`／`VOCAB-v<N>` 之 `<N>` 不以 0 開頭，`[1-9][0-9]*`）：正整數版本號之標準寫法，不影響 `KB-v1`／`VOCAB-v1`，屬合理 fail-closed，無衝突。
3. **D-3**（`https://` 之後至少 1 字元）：空 host 之 `"https://"` 非可用出處（H-3、`DESIGN.md` §7），屬合理 fail-closed，無衝突。
4. **D-4**（`retrieved` 須為存在之日曆日期，拒絕如 `2026-02-30`）：符合日期格式與 H-4，無衝突。
5. **D-10**（`search` 之 `terms` 僅接受 `set`／`frozenset` 且元素為精確 `str`）：符合 DD-KB-3「`terms` 是字串的集合」與 DD-KB-5 `query_terms -> frozenset[str]`，避免誤傳字串遭逐字迭代，屬合理 fail-closed，無衝突。

**判定：C-4 五項皆在契約內（within contract），無 finding。**

### 4.4 空 `options` 案例（worklog D-7）

DD-KB-4 明定 `sources` 為 1～10 筆，對 `options` 未另設下限，而明定以 `planner.profile.PlaceVocabulary` 建立並核對規則；`PlaceVocabulary(())` 接受空 tuple（`planner/profile.py:165-205`），5～8 條公路屬 L2（`W-KB-VOCAB`，SPEC-KB §7）之內容要求。**判定：D-7 在契約內（within contract），無 finding。**

## 5. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。
- **Routing signals**：無（C-1、C-2 已由 DA `decision-20261203-issue77-qda.md` 寫定為 CL-KB-1、CL-KB-2）。

## 6. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 R1 派工與 Executor 之正式 binding 證據 | Bindings §3.3 (3)、§3.6 規定由派工者於審查結束後核對並記入 run record（事件 327） | Orchestrator（派工者） |
| 完整 pytest 套件與 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | 依派工工具說明，agy sandbox 內執行完整套件會停住，本次不執行完整套件，改由派工者於 run record 另行提供完整套件證據 | Orchestrator（派工者） |
| Git 歷史與索引核對（`git log`、`git diff fa6525f..ade7051`、`git diff fa6525f..1eeb07d` 確認僅五檔變更且 FM-6／兩個 `prompts.py`／`budget.py`／`transport.py`／`experiments/` 未改、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 私有資料閘門，以及 `test_lf_line_endings` 內之 `git ls-files --eol`／`git show` 分支） | 本 worktree 之 `.git` 指向主 checkout 下之 `.git/worktrees/ag77r1`（位於 worktree 之外），於 agy sandbox 內執行 `git` 均回傳 `fatal: not a git repository`（退出碼 1）；本審查者依硬性禁令不讀取 worktree 以外路徑亦不繞過 sandbox。工作樹內五個 KB-1 檔案之 SHA-256 已核對與 worklog §11.1 一致，且工作樹位元組已由 `test_lf_line_endings` 確認無 CR | Orchestrator（派工者，於具 git 存取權限之環境核對） |

Verdict: PASS
