# Derivation record — SPEC-KB v1.1：DD-KB-7 的 UNKNOWN 規則引用規則（TI-RB-KB7，單 Ticket fast path）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-kb-v1.1`（v1，2026-12-05） |
| Spec | **SPEC-KB v1.1**＝SPEC-KB v1（`derivation-spec-kb.md` §1～§18，含 CL-KB-1～CL-KB-9）＋本檔第 5 節（DD-KB-7 v1.1 取代 DD-KB-7 v1 的附加規則文字；B3、B4；回復保護）＋第 6 節的 Ticket TI-RB-KB7＋第 8 節的 Spec 層級驗收。v1 中本檔沒有明文修改的部分照舊有效 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（run record 事件 447 的「下一步」；branch `oc1-run7-e2`，HEAD `beb79be`，依派工者提供的 git status 快照，本 DA 沒有以 git 指令核對，見第 13 節） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）AB-9、AB-10、AB-13、§3.2、§9.1 C-1 |
| 上游 decision | `decision-20261205-ti-j-rb.md` 第 3 節（裁決）、第 4 節（(R-b1) 的設計、G-RB）；acceptor 的 **D-65**（`decision-20261127-acceptor-authorizations.md`，Q-RB-1 選 (A)，acceptor 親自回答，Run 7 事件 447） |
| 前版 | SPEC-KB v1（`derivation-spec-kb.md`）；v1 的 phase acceptance `decision-20261204-spec-kb-phase-acceptance.md`（subject `8d7a150`）不撤銷，在 B3 上照舊有效 |
| Lane | **Formal**，一張 Ticket，採**單 Ticket fast path**（Bindings 第 5 節；agy 的 R1 兼作 Spec Integration Audit） |
| **結論** | SPEC-KB v1.1 derived。只在 `src/moto_copilot/planner/llm/explain_kb.py` 的 `_KB_RULES` **最後加一條規則**（第 5.1 節的逐字文字），並以 `tests/test_planner_kb.py` 釘住新的提示文字；DD-KB-7 v1 的五條規則、`EXPLAIN_SYSTEM` 規則的逐字包含、DD-KB-6 (4) 的 fail closed、沒有知識庫時位元相同，全部不變；KB-v1 與 D-39 的凍結檔不改。B4＝TI-RB-KB7 的最終 audit subject；12/12 的 G-RB 不成立時以 revert commit 回到 B3。**AB-9 不因本 Spec 記為 PASS**（實際執行屬 W-LIVE-4，之後另行 derive）。在 OC-1 boundary 內（D-65 涵蓋）；不改變 accepted 語義；沒有 escalation；沒有 acceptor 問題 |

## 1. 依據的 Outcome Contract 條款與授權

- **OC-1 AB-9**：「至少一個合成的 Demo 情境中，Planner 使用知識庫的檢索結果，產生附來源的說明。……範圍限於關鍵字檢索」；證據要求「可追溯到被檢索的知識庫條目與它的出處，以及 Planner 輸出中引用該出處的位置」。
- **OC-1 §3.2、§9.1 C-1**：AB-9 另須實際執行的證據，需要 Planner 實際呼叫語言模型；以 scripted model 執行的結果不算實際執行。
- **AB-10**（NFR1：回答中的出處可追溯）、**AB-13**（pytest、SIA closure、DA phase acceptance）。
- **D-65**（acceptor 親自回答 Q-RB-1 (A)）：「DA derive SPEC-KB v1.1，只在 `src/moto_copilot/planner/llm/explain_kb.py` 加一條『說明 UNKNOWN 規則時，與該規則相關的摘要要使用並引用』的規則（保留『沒有使用就不放』與不合格引用的 fail closed；不改知識庫、不改 E2 的凍結檔），單一 Ticket、agy audit（兼 SIA）、phase acceptance」；同一答案授權之後的 W-LIVE-4 與條件式的回復（(B)）。
- **D-39**（功能截止 12/12；凍結檔）、**D-38**（OC-1 在 12/16 前完成）。
- **`decision-20261205-ti-j-rb.md` 的條件已滿足**：該 record 第 8 節的事實前提 P-1～P-3 由 W-LIVE-3 audit 的 closure 確認（`audit/20261205-live3-c1-r1.md`，`Verdict: PASS`，run record 事件 447）。

## 2. Spec 的內容（SPEC-KB v1.1 的差異）

### 2.1 修改的部分

| 項目 | v1 | v1.1 |
| --- | --- | --- |
| DD-KB-7 的附加規則 | 五條（`explain_kb.py` 第 38～44 行的 `_KB_RULES`） | 同樣五條，逐字、同順序，**最後加第六條**（第 5.1 節） |
| `EXPLAIN_KB_SYSTEM` | 角色、共通規則、EXPLAIN 規則清單（逐字取自 `prompts.EXPLAIN_SYSTEM`）＋五條 DD-KB-7 規則＋輸出 Schema 文字 | 同上，只在第五條「- text 中不寫 doc_id。」之後、空行與「輸出的 JSON Schema：」之前多一行 |
| `explain_kb.py` 的模組說明 | 第 1 行引用「SPEC-KB v1 DD-KB-6 (3), DD-KB-7」；第 21～22 行寫「W-LIVE-2, NOT RUN」（已過時的狀態句） | 第 1 行改為引用 SPEC-KB v1.1 的 DD-KB-7；過時的狀態句換成第 6 節指定的不含狀態的句子（H-3） |
| KB-2 AC(6) 的讀法 | 「`EXPLAIN_KB_SYSTEM` 包含……DD-KB-7 的附加規則」指 v1 的五條 | 指 v1.1 的六條；測試常數 `DD_KB_7_TEXT` 隨之更新，另加釘住新規則的測試（第 6 節） |
| CL-KB-4 | 「`EXPLAIN_KB_SYSTEM` 在 DD-KB-7 的文字之外不另加句子」 | 照舊成立，讀為 DD-KB-7 **v1.1** 的文字之外不另加句子 |

### 2.2 會改變的既有 AC 與測試

- **KB-2 AC(6)**（`derivation-spec-kb.md` §6.2）：讀法改為 v1.1 的六條（上表）。對應的測試是 `tests/test_planner_kb.py` 的 `test_ac6_the_dd_kb_7_rules_are_added_word_for_word`：**函式本體不改**，只改它比對的模組常數 `DD_KB_7_TEXT`（v1 五句加新的一句）與該常數的 docstring。這個測試依「。」切句、每句一行，新規則只有句尾一個「。」，所以照舊適用。
- **新增**的測試見第 6 節 TI-RB-KB7 的「必要的測試」。
- **不改變**的 AC 與測試：KB-2 AC(1)（沒有知識庫時位元相同；`EXPLAIN_SYSTEM_SHA256`、`PAYLOAD_SHA256_BEFORE`、`EXPLAIN_INPUT_SCHEMA_SHA256`）、AC(2)～(5)、AC(7)（匯入）、AC(8)；KB-1、KB-3 的全部 AC；SKB-AC1～SKB-AC5 對 v1 的判定（v1 phase acceptance）。以動態方式比對 `explain_kb.EXPLAIN_KB_SYSTEM` 的測試（`tests/test_kb_integration.py`、`tests/test_conf_integration.py`、`tests/test_app_product_entry.py`、`tests/test_product_cli.py`）不需要修改，必須照舊通過。

### 2.3 不變的部分

- DD-KB-7 v1 的五條規則逐字保留，含「說明中使用某筆摘要的內容時，把它的 doc_id 放進 cited_doc_ids；沒有使用就不放。」「只能使用與 plan_status 和規則結果一致的摘要，不得因摘要改寫或質疑主程式的狀態。」「不得寫出 kb_excerpts 以外的知識或出處。」「text 中不寫 doc_id。」。
- `EXPLAIN_SYSTEM` 的每一條「- 」規則逐字包含；`EXPLAIN_KB_INPUT_SCHEMA`、`EXPLAIN_KB_OUTPUT_SCHEMA`；DD-KB-6 (1)～(6)，特別是 (3) 沒有知識庫時送出的內容位元相同、(4) 不在 `kb_excerpts` 的代號使輸出不合格（fail closed）、(5) 出處只隨附加的說明出現；規則 5 的關卡（AS-4）。
- KB-v1、VOCAB-v1（位元組與 SHA-256 照 v1 phase acceptance 第 2 節）；`kb/`；`planner/kb_query.py` 的檢索詞；`search`；`steps.py`、`assemble.py`、`run.py`、`types.py`。
- D-39 的凍結檔：兩個 `prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`；另外 `planner/llm/privacy.py`、FM-6 的 16 個檔、`experiments/` 全部。
- DD-KB-8（UNDERSTAND、REPLAN 不使用知識庫）、DD-KB-9（用語）。

**不屬於本 Spec**（SIA 不得記為已涵蓋）：AB-9 的實際執行（W-LIVE-4）；真實模型在新規則下是否會引用（只能以真實 API 回答）；KB 內容的變更（(R-b2)，不採用）；由主程式確定性地附上出處（(R-d)，contract change，不採用）；文件的同步（TI-J-DOC）；AB-12 在 B4 上的重跑。

## 3. Lane determination

**Formal，單 Ticket fast path。** 理由：

- 修改的是 SPEC-KB 這份已 phase-accept 的 Formal Spec 的 DA 文字（DD-KB-7），產生新的 Spec 版本與新的程式基線 B4，W-LIVE-4、G-RB、TI-J-DOC 都依賴它（治理 §3.6-B；Bindings 第 4 節）。`decision-20261205-ti-j-rb.md` §4.2 與 D-65 都寫定「單一 Ticket、agy audit（兼 SIA）、phase acceptance」。
- 只有一個 execution unit（兩個檔），所以只有一張 Ticket。依 Bindings 第 5 節，**派工 R1 時就指定它兼作 Spec Integration Audit**，record 逐項記載治理 §4.7 的五個範圍並明寫「本 record 同時是 Spec Integration Audit」；不得事後重新標示。缺任一項時 Orchestrator 另派 SIA（orch-default §6）。
- **最後一份未結的 Spec**：SPEC-DOC v3 已 phase accept（`decision-20261205-spec-doc-v3-phase-acceptance.md`），SPEC-ACQ 沒有 derive（D-61）。SPEC-KB v1.1 開啟後，它是 OC-1 目前唯一未結的 derived Spec，所以它的 SIA 必須包含治理 §4.7 的全部 derived Specs 分配涵蓋核對（第 8.1 節 SKB11-AC6）。之後若 TI-J-DOC 另 derive 新的 Spec 版本，該 Spec 的 SIA 再做一次。

## 4. Boundary determination

1. **在 OC-1 boundary 內，D-65 直接涵蓋。** 修改是 DA 文字的提示（DD-KB-7，治理 §5.3 第 2 類），目的是 AB-9 已接受的「Planner 使用知識庫的檢索結果，產生附來源的說明」。不新增 Must、不恢復 Scope Reduction、不改 KB-v1、不改 D-39 的凍結檔。實作、Ticket、Executor、audit 與本機 commit 的授權由 OC-1 §4.1 涵蓋。
2. **新規則的文字在 D-65 的範圍內。** D-65 的規則是「說明 UNKNOWN 規則時，與該規則相關的摘要要使用並引用」，並保留「沒有使用就不放」與 fail closed。第 5.1 節的文字只把它寫成提示的形式：以輸入欄位名稱 `unknown_rules`、`kb_excerpts`、`cited_doc_ids`、`doc_id` 指稱；「相關」定義為「摘要說明的是該規則的資料或原因」；另外兩個限定「可以改寫，但不加入摘要以外的內容」與「沒有相關的摘要時不必使用」，都來自 `decision-20261205-ti-j-rb.md` §4.1，是收緊而不是放寬（前者與既有規則「不得寫出 kb_excerpts 以外的知識或出處」一致，後者避免模型為了引用而使用不相關的摘要）。
3. **本 Ticket 不需要新的支出、網路、憑證或私有資料授權。** 它不呼叫任何 API，也不讀 `data/`。W-LIVE-4 的支出（D-65 的子額度 US$2.00）與 RB-7 路徑屬 W-LIVE-4 的 derivation。
4. **能確立 boundary**，不需要 fail-closed 的 acceptor 決定。

## 5. DA 決定（SPEC-KB v1.1 的一部分）

### 5.1 DD-KB-7 v1.1 的新規則（逐字）

`_KB_RULES` 加在最後的第六個元素，是下面這一行（Python 字串的內容，含開頭的「- 」）：

```text
- 說明 unknown_rules 中的規則時，若 kb_excerpts 中有與該規則相關的摘要（摘要說明的是該規則的資料或原因），要在說明中使用相關摘要的內容（可以改寫，但不加入摘要以外的內容），並把用到的摘要的 doc_id 放進 cited_doc_ids；沒有相關的摘要時不必使用。
```

逐字的規格：

- 開頭是 ASCII 的「-」與一個 ASCII 空白，和既有五條相同。
- 識別字 `unknown_rules`、`kb_excerpts`、`doc_id`、`cited_doc_ids` 是 ASCII，前後各一個 ASCII 空白（緊接全形標點的一側除外，例如「cited_doc_ids；」），寫法與既有規則相同。
- 全形標點：「，」U+FF0C、「（」U+FF08、「）」U+FF09、「；」U+FF1B、「。」U+3002。整行只有句尾一個「。」，沒有 ASCII 數字、沒有「/」或「\」，沒有換行。
- 其餘是繁體中文字元。

**位置**：`_KB_RULES` 的第六項（最後一項）。因此 v1.1 的 `EXPLAIN_KB_SYSTEM` 等於 v1 的 `EXPLAIN_KB_SYSTEM` 在「- text 中不寫 doc_id。」之後插入「\n」加上這一行。選擇最後一項的理由：v1 的五條規則與它們之前的全部文字位元不變，回復與審查都可以用「移除這一行就等於 B3」機械核對；v1 規則的相對順序也不變。

**相容性**（DA 由程式推得，Ticket 的 self-verification 與 R1 核對）：

- `unknown_rules` 是 EXPLAIN 輸入中唯一的規則欄位（`prompts.EXPLAIN_INPUT_SCHEMA`，每項是 `{rule_id, reason_code}`），所以新規則只談 UNKNOWN 的規則。
- 新規則不放寬任何既有規則：「只能使用與 plan_status 和規則結果一致的摘要」「不寫輸入沒有的數字」（`kb_excerpts` 是輸入的一部分，CL-KB-4）「text 中不寫 doc_id」與 600 字元的上限都照舊適用。
- 新規則不含 `tests/test_plan_con1.py` 的 `FORBIDDEN_WORDS`（P90、百分位、分位數、警特報、Google、驗證過、已驗證），也不含 `test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules` 檢查的簡體字；不含 LM-6（`text_problem`）會拒絕的樣式（座標、五位以上小數、`.gpx`、像路徑的片段）。
- KB-v1 摘要中的中文數詞不接規則 5 的六種單位（`decision-20261205-ti-j-rb.md` §4.1 的觀察）；照用時是否會被規則 5 拒絕，屬真實執行的結果，不是本 Ticket 的 AC。

**DD-KB-7 v1.1 的完整附加規則**（依序，每句一條「- 」規則）：v1 的五句（`derivation-spec-kb.md` §5 DD-KB-7 的引號內文字，逐字）＋上面的一句。

### 5.2 基線 B3 與 B4

| ID | 定義 |
| --- | --- |
| **B3** | commit `9fefbb7`：SPEC-DOC v3 DD-DOC3-1 的程式與紀錄基線，由 Orchestrator 記錄，SPEC-DOC v3 phase acceptance 與 `decision-20261205-ti-j-rb.md` 都以它為準。「**程式等於 B3**」指 `git diff --quiet 9fefbb7 <commit> -- src app tests pyproject.toml .streamlit` exit 0。W-LIVE-2、W-LIVE-3 的實際執行、AB-1、AB-5、AB-12（11 個指令）的既有證據都在等於 B3 的程式上。派工時的 HEAD `beb79be` 依事件 445～447 只多了紀錄（事件 445 記錄上述 `git diff --quiet` exit 0；之後只有 record-only paths），本 DA 沒有以 git 核對 |
| **B4** | **TI-RB-KB7 的最終 audit subject**：R1（兼 SIA）或必要時 R2 判為 closure 的那個 commit。條件：`git diff --name-only 9fefbb7 B4 -- src app tests pyproject.toml .streamlit` 恰好是 `src/moto_copilot/planner/llm/explain_kb.py` 與 `tests/test_planner_kb.py`。SPEC-KB v1.1 phase acceptance 確認 B4，Orchestrator 把完整 SHA 寫進 run record。「**程式等於 B4**」指 `git diff --quiet B4 <commit> -- src app tests pyproject.toml .streamlit` exit 0；之後只改 record-only paths（Bindings 第 7 節）的 commit 不改變 B4 的身分 |

W-LIVE-4 只能在「程式等於 B4」的 commit 上執行付費步驟（細節屬 W-LIVE-4 的 derivation）。

### 5.3 回復保護（G-RB；`decision-20261205-ti-j-rb.md` §4.3、D-65）

- **回復集合（revert set）**：TI-RB-KB7 修改程式或測試的每一個 commit（含 P8 的修正 commit）。這些 commit **只能**含 `explain_kb.py` 與 `tests/test_planner_kb.py`；worklog 與其他紀錄放在另外的 commit。Executor 在 worklog 列出回復集合的 SHA，Orchestrator 在結案時把最終的回復集合寫進 run record。
- **G-RB**：不晚於 2026-12-12 結束前，由 DA 以短的 decision record 判定，Orchestrator 執行。採用 B4 的條件全部成立：(1) SPEC-KB v1.1 的 SIA closure 與 phase acceptance 已完成；(2) W-LIVE-4 在 B4 上至少一次規劃滿足 `derivation-w-live-3.md` §6 的最低條件（Executor 的紀錄；audit 可以在 G-RB 之後 closure）；(3) W-LIVE-4 已在 B4 上取得 AB-1 與 AB-5 的實際執行紀錄；(4) B4 上全套 pytest 通過、私有檔計數 0。
- **任一不成立**：以新的 `git revert` commit（依回復集合由新到舊；不改寫歷史，SA-1；不是 RB-6）回復，使「程式等於 B3」再度成立。B3 上既有的 AB-1、AB-5、AB-12 證據照舊有效；AB-9 依 (B) 處理（D-65 已授權條件式的 (B)）。回復後交付的 SPEC-KB 是 v1；v1.1 記為已回復、沒有交付，它的 phase acceptance 保留為紀錄。
- **G-RB 之後**：W-LIVE-4 的 audit 若推翻第 (2) 或 (3) 項，同樣以 revert commit 回復（D-39 的 12/13～12/15 允許修錯），並修正已寫入的文件；AB-9 依 (B) 再判定。
- **事前的演練**：TI-RB-KB7 的 KB7-AC11 在暫時的 worktree 中演練回復，證明回復集合能乾淨地回到 B3（不產生 commit）。

## 6. Ticket TI-RB-KB7（Orchestrator 把本節從「Issue 內文開始」到「Issue 內文結束」原樣貼成 GitHub Issue）

**Title**：`TI-RB-KB7: add the UNKNOWN-rule citation rule to DD-KB-7 (SPEC-KB v1.1)`

<!-- Issue 內文開始 -->

**Spec**：SPEC-KB v1.1，`docs/governance/records/decisions/derivation-spec-kb-v1.1.md`（commit <建立 Issue 時本檔所在的 commit>）第 5、6 節，以及它沿用的 `derivation-spec-kb.md`（SPEC-KB v1）；所屬 Outcome Contract：OC-1；授權：acceptor D-65。Lane：Formal，單一 Ticket；R1 兼作 Spec Integration Audit。Worklog：`docs/governance/records/worklog/issue-<n>.md`。

#### 範圍

1. `src/moto_copilot/planner/llm/explain_kb.py`：
   - `_KB_RULES` 最後加一個元素，內容逐字是下面這一行（SPEC-KB v1.1 第 5.1 節；含開頭的「- 」）：

     ```text
     - 說明 unknown_rules 中的規則時，若 kb_excerpts 中有與該規則相關的摘要（摘要說明的是該規則的資料或原因），要在說明中使用相關摘要的內容（可以改寫，但不加入摘要以外的內容），並把用到的摘要的 doc_id 放進 cited_doc_ids；沒有相關的摘要時不必使用。
     ```

     既有的五個元素不改、不移動。
   - `_KB_RULES` 的 docstring 改為：`DD-KB-7's added rules (SPEC-KB v1.1), sentence by sentence, each as a 「- 」 rule; the last one is the rule added in v1.1.`
   - 模組說明只改兩處：(a) 第 1～2 行的「(SPEC-KB v1 DD-KB-6 (3), DD-KB-7; Algorithm 1 line 23)」改為「(SPEC-KB v1 DD-KB-6 (3); SPEC-KB v1.1 DD-KB-7; Algorithm 1 line 23)」；(b) 句子「Whether a real model follows this prompt was not tested with the real API (W-LIVE-2, NOT RUN); results with a scripted transport show what the program does with those replies only.」換成「Whether a real model follows this prompt is shown only by runs with the real API, which are recorded in the governance records and not in this module; results with a scripted transport show what the program does with those replies only.」。其他文字不改；換行依既有的段落寬度。
2. `tests/test_planner_kb.py`：只改 `# AC(6): the EXPLAIN_KB_SYSTEM text (DD-KB-7)` 這一區段（到 `def _file_sha256` 之前）：
   - 模組常數 `DD_KB_7_TEXT` 改為 v1 的五句後面接新規則去掉「- 」的那一句；它的 docstring 改為引用 SPEC-KB v1.1 第 5.1 節。
   - 新增「必要的測試」所列的常數與測試函式。
   - 該區段既有的測試函式本體不改。

#### 允許寫入的路徑（只有這三個）

- `src/moto_copilot/planner/llm/explain_kb.py`（只限上列的位置）
- `tests/test_planner_kb.py`（只限 AC(6) 區段）
- `docs/governance/records/worklog/issue-<n>.md`

#### 禁止修改的路徑（其他一律不改；需要改時停止並 route 至 Design Authority）

- `src/` 中上列以外的全部，特別是：`src/moto_copilot/planner/llm/prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`（D-39 凍結）、`planner/llm/privacy.py`、`planner/llm/steps.py`、`planner/assemble.py`、`planner/run.py`、`planner/types.py`、`planner/kb_query.py`、`src/moto_copilot/kb/`（含 `kb/content/kb-v1.json`、`vocabulary-v1.json`）、`validator/`、`plan/`；FM-6 的 16 個檔（`contracts/`、`ingest/`、`pace/` 與 `experiments/e1_lite/` 下的 `.py`）。
- `experiments/` 全部（含 `experiments/e2/prompts.py`）；`app/`。
- `tests/` 中 `tests/test_planner_kb.py` 以外的每一個檔；`tests/test_planner_kb.py` 中 AC(6) 區段以外的每一行。
- `pyproject.toml`、`.streamlit/`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 Ticket 的 worklog 除外）、`prototype/`、root `CLAUDE.md`、`AGENTS.md`、`.claude/`。

#### 禁令

- **私有資料**：不讀取、不列出、不搜尋 `data/`（含 `data/private/`）、任何 GPX 或保留行程。不得以 `ls`、`test`、`find`、`cat`、`stat` 或類似指令探測任何名為 `data` 或 `.env` 的路徑；需要核對追蹤狀態時只用 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 的計數。`cd`、`git worktree add` 或 `git clone` 失敗就立即停止。不讀 repo 外的資料夾（含 `../live2-data/`、`../cwa-probe-raw/`）。
- **憑證、LLM 與網路**：不讀 `.env` 或任何憑證，不讀、不設定、不印出 `ANTHROPIC_API_KEY` 或氣象署授權碼；**不呼叫任何 LLM API**，不建立 `SpendAuthorization`、`AnthropicTransport` 或任何 Anthropic client；不連網。本 Ticket 沒有任何支出。
- **執行**：不執行 `experiments/` 下的任何腳本；不啟動 Streamlit。
- **搜尋**：一律指定明確的路徑（`DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/`、`prototype/`），不從 repo root 搜尋。
- **用語**（違反任一條就是 audit 的 blocking finding）：`ETA_safe` 不稱為 P90 或任何百分位數；降雨機率 ≥70% 的提醒不稱為官方警特報；不宣稱個人配速比 Google Maps 準確；啟發式規則不描述為已驗證；Snapshot Mode 的結果不寫成即時資料。程式說明、測試說明與 worklog **不得**宣稱新規則會使模型引用、已改善引用或 AB-9 已完成；腳本化 transport 的結果只顯示程式怎麼處理那些回覆，不是語言模型的行為，也不是 AB-9 的實際執行或 E2 的結果。
- **紀錄**：worklog 不含私有資料、由配速導出的值（ETA、時刻、餘裕、配速、涵蓋度數字）、座標、行程代號、使用者名稱、本機絕對路徑或金鑰。

#### AC（每一項都能離線、不呼叫任何 API 核對）

| ID | 條件 |
| --- | --- |
| KB7-AC1 | **前提**：派工時的 BASE 程式等於 B3：`git diff --quiet 9fefbb7 <BASE> -- src app tests pyproject.toml .streamlit` exit 0；worklog 記錄 BASE 的完整 SHA 與 exit code。不成立時停止，route 至 DA |
| KB7-AC2 | **新規則逐字**：`_KB_RULES` 恰好 6 項；前 5 項與 BASE 上的 5 項逐字相同、順序相同；第 6 項等於範圍 1 的那一行（逐碼位相同；只有句尾一個「。」，沒有 ASCII 數字，沒有「/」「\」） |
| KB7-AC3 | **提示的位元**：`EXPLAIN_KB_SYSTEM` 中新規則出現恰好一次，位於「- text 中不寫 doc_id。」那一行之後、「\n\n輸出的 JSON Schema：\n」之前；把「\n」加新規則那一行從 `EXPLAIN_KB_SYSTEM` 移除後，UTF-8 位元組的 SHA-256 等於 BASE 上 `EXPLAIN_KB_SYSTEM` 的 SHA-256（Executor 在 BASE 計算，記入 worklog 與測試常數）；v1.1 的 `EXPLAIN_KB_SYSTEM` 的 SHA-256 也以測試常數釘住 |
| KB7-AC4 | **沒有知識庫時位元相同**（DD-KB-6 (3)）：`tests/test_planner_kb.py` 的 AC(1) 測試（`EXPLAIN_SYSTEM_SHA256`、`PAYLOAD_SHA256_BEFORE`、`EXPLAIN_INPUT_SCHEMA_SHA256` 與其餘 `test_ac1_*`）不修改且通過；新規則不出現在 `prompts.EXPLAIN_SYSTEM` |
| KB7-AC5 | **fail closed 與出處不變**（DD-KB-6 (4)、(5)；AS-4）：`tests/test_planner_kb.py` 中 KB-2 AC(2)～AC(5)、AC(8) 的測試不修改且通過（不在 `kb_excerpts` 的代號 → `not_generated`、`citations` 空；規則 5 拒絕 → `rejected`、`citations` 空；`citations` 只隨 `attached`）；`steps.py`、`assemble.py`、`run.py`、`types.py` 在 `<BASE>..<subject>` 沒有差異 |
| KB7-AC6 | **程式的變更範圍**：`explain_kb.py` 修改前後以 `ast.dump` 比對（去掉模組、類別、函式與 `_KB_RULES` 的 docstring 節點後），唯一的差異是 `_KB_RULES` 的 tuple 多一個字串元素；模組說明只改範圍 1 的兩處（以 `git diff -U0` 的 hunk 證明）；匯入不變（`test_ac7_explain_kb_imports_only_the_llm_package_and_prompts_by_ast` 與 `python -I` 的匯入測試通過）。比對的指令與結果記在 worklog |
| KB7-AC7 | **檔案範圍與凍結**：`git diff --name-status <BASE>..<subject>` 只有允許的三個路徑；回復集合（修改程式或測試的 commit）只含 `explain_kb.py` 與 `tests/test_planner_kb.py`，worklog 在另外的 commit；`git diff --quiet <BASE> <subject> -- experiments src/moto_copilot/planner/llm/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py src/moto_copilot/planner/llm/privacy.py src/moto_copilot/kb` exit 0；`test_ac6_the_frozen_llm_files_are_unchanged` 與 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 不修改且通過 |
| KB7-AC8 | **測試的變更範圍**：`tests/test_planner_kb.py` 的 diff 只在 AC(6) 區段：`DD_KB_7_TEXT` 與其 docstring 的修改，以及新增的常數與測試；沒有刪除或弱化任何既有斷言，沒有新增 `skip`、`xfail` 或條件式略過；既有測試函式的本體不變 |
| KB7-AC9 | **突變**（在 repository 外的副本，只執行 `tests/test_planner_kb.py`；每個都必須使至少一個測試失敗）：M1 刪除 `_KB_RULES` 的第 6 項；M2 第 6 項的「不必使用」改為「必須使用」；M3 第 2 項刪除「；沒有使用就不放」；M4 把第 6 項移到 `_KB_RULES` 的第一項。worklog 記錄每個突變的改動與失敗的測試名稱。副本在結束時刪除 |
| KB7-AC10 | **用語與 LM-6**：`test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules` 與 `test_e7_wording_of_the_new_modules` 不修改且通過；`explain_kb.py` 不再含「NOT RUN」或「W-LIVE-2」；新增與修改的文字（程式、測試、worklog）沒有禁令「用語」所列的宣稱，以 `git diff -U0` 的新增行掃描「P90」「百分位」「警特報」「Google」「驗證」「保證」「guarantee」「validated」「PASS」「AB-9」，每一筆命中都要分類 |
| KB7-AC11 | **回復演練**（G-RB）：在 repo 外暫時的 worktree（`git worktree add --detach <暫存路徑> <subject>`）中，以 `git -C <暫存路徑> revert --no-commit <回復集合，由新到舊>` 回復，之後 `git -C <暫存路徑> diff --quiet 9fefbb7 -- src app tests pyproject.toml .streamlit` exit 0；不產生 commit；結束後 `git worktree remove --force <暫存路徑>`。worklog 記錄指令、回復集合的 SHA 與 exit code。主 checkout 不受影響 |
| KB7-AC12 | **測試與 release gate**：下列 targeted 指令全部通過；完整的 `.venv/Scripts/python.exe -m pytest -q` 在 subject 上全數通過，通過數等於 BASE 上的通過數（Executor 在 BASE 實測並記錄）加新增的測試數，0 failed、沒有新的 skip 或 xfail，摘要行記在 worklog；私有檔計數（`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l`）是 0；兩個修改的檔是 UTF-8、無 BOM、LF（`test_lf_line_endings` 通過）。worklog 列出 AC → 測試名稱或證據 |

#### 必要的測試（加在 `tests/test_planner_kb.py` 的 AC(6) 區段）

名稱可以調整，但每一項都要有，worklog 對應到 KB7-AC：

1. 常數 `DD_KB_7_V1_TEXT`（v1 的五句，逐字）、`DD_KB_7_V11_RULE`（新規則去掉「- 」的一句，逐字），`DD_KB_7_TEXT == DD_KB_7_V1_TEXT + DD_KB_7_V11_RULE`。
2. `test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`：`_kb_lines()[-1] == "- " + DD_KB_7_V11_RULE`；`XK.EXPLAIN_KB_SYSTEM.count(DD_KB_7_V11_RULE) == 1`；它緊接在「- text 中不寫 doc_id。」之後，後面是「\n\n輸出的 JSON Schema：\n」（KB7-AC2、AC3）。
3. `test_ac6_v11_the_v1_rules_are_unchanged_and_first`：`_kb_lines()[:5]` 等於 `DD_KB_7_V1_TEXT` 依「。」切出的五行，`len(_kb_lines()) == 6`（KB7-AC2）。
4. `test_ac6_v11_only_one_line_is_added_to_the_v1_prompt`：`h(XK.EXPLAIN_KB_SYSTEM.replace("\n- " + DD_KB_7_V11_RULE, "", 1))` 等於常數 `EXPLAIN_KB_SYSTEM_V1_SHA256`（BASE 上 `EXPLAIN_KB_SYSTEM` 的值）（KB7-AC3）。
5. `test_ac6_v11_the_prompt_bytes_are_pinned`：`h(XK.EXPLAIN_KB_SYSTEM)` 等於常數 `EXPLAIN_KB_SYSTEM_V11_SHA256`（KB7-AC3）。
6. `test_ac6_v11_the_rule_names_only_fields_that_exist`：`unknown_rules`、`kb_excerpts` 是 `XK.EXPLAIN_KB_INPUT_SCHEMA["properties"]` 的鍵；`doc_id` 是 `kb_excerpts` 項目的必要鍵；`cited_doc_ids` 是 `XK.EXPLAIN_KB_OUTPUT_SCHEMA["properties"]` 的鍵；`DD_KB_7_V11_RULE not in PR.EXPLAIN_SYSTEM`（KB7-AC2、AC4）。

`h` 是該檔既有的 `hashlib.sha256(text.encode("utf-8")).hexdigest()`。

#### Targeted 測試指令（repo 根目錄、Git Bash）

```bash
.venv/Scripts/python.exe -m pytest -q tests/test_planner_kb.py
```

```bash
.venv/Scripts/python.exe -m pytest -q tests/test_kb_integration.py tests/test_conf_integration.py tests/test_product_cli.py tests/test_app_product_entry.py tests/test_planner_pln5.py tests/test_plan_con1.py "tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes"
```

完整套件（KB7-AC12；必要）：

```bash
.venv/Scripts/python.exe -m pytest -q
```

#### 依賴

- D-65（已回答，事件 447）。W-LIVE-3 audit closure（已成立，事件 447；本 Ticket 本身不依賴它）。
- 沒有其他 Ticket 依賴。並行：同一時間不得有其他 work item 修改 `explain_kb.py` 或 `tests/test_planner_kb.py`（Bindings 第 6 節，並行度 2）。
- 派 agy 之前：TI-AGY-VERSION（比對 `agy --version` 與 `binding-verification.md` 最後通過的版本，不同時先 re-probe；D-62）。
- 後續：R1（兼 SIA）closure → SPEC-KB v1.1 phase acceptance（B4）→ W-LIVE-4 的 derivation 與付費步驟 → G-RB（≤ 12/12）。

#### 高風險類別（`decision-20261117-high-risk-categories.md`）

- **H-2**（判定 3.2 第 3 項：修改送給語言模型的 prompt）：新增的是固定的公開文字，不含私有資料；LM-6 的檢查照舊適用。
- **H-3**（判定 3.3 第 3 項：移除程式說明中「NOT RUN」的狀態句；第 4 項的用語）：新的說明不得宣稱任何真實執行的結果。
- **H-4**（第 3.4 節範圍「Planner 不能改寫計畫狀態的保證」、判定第 2 項「Planner 輸出與 Validator 結果的合併方式」的周邊）：判定的程式不改，但新規則改變 Planner 被要求寫的內容，必須確認「只能使用與 plan_status 和規則結果一致的摘要」、規則 5 的關卡與 DD-KB-6 (4) 的 fail closed 都照舊。依該 record 第 4 節第 2 項，無法確定時記為涉及。
- **H-1 不涉及**：不碰憑證、端點、付費呼叫的 model id、`max_tokens`、重試、budget guard 或價格表（判定 3.1 第 1～7 項都不符）。提示略長會使每次 EXPLAIN 的輸入 token 略增，屬 W-LIVE-4 的估計，不是本 Ticket 的變更。

Executor 依該 record 第 5 節對 H-2、H-3、H-4 作 self-verification，記在 worklog。

#### R1（兼 Spec Integration Audit）

- **Reviewer**：`primary_reviewer` agy（O-7，`gemini-4-neon-medium`），fresh context，專用 worktree；agy 當次不可用或版本未通過 probe 時依 Bindings 第 3.1、3.3 節進入 Claude path，替代記入 run record。Record：`docs/governance/records/audit/issue-<n>-c1-r1.md`。**派工時就指定本 R1 兼作 SPEC-KB v1.1 的 Spec Integration Audit**；record 逐項記載治理 §4.7 的五個範圍，並明寫「本 record 同時是 Spec Integration Audit」。
- **重點**：
  1. 範圍：`<BASE>..<subject>` 只有允許的三個路徑；`explain_kb.py` 的 AST 差異只有 `_KB_RULES` 多一項；模組說明只改兩處；測試只改 AC(6) 區段（KB7-AC6～AC8）。
  2. 新規則與 SPEC-KB v1.1 第 5.1 節逐字相同、只出現一次、在最後；v1 五條規則與 `EXPLAIN_SYSTEM` 的規則逐字保留（KB7-AC2、AC3），並自己重算「移除該行等於 BASE 的 `EXPLAIN_KB_SYSTEM`」。
  3. 沒有知識庫時位元相同、兩個 `prompts.py` 與其他凍結檔不變、`experiments/` 沒有差異（KB7-AC4、AC7）。
  4. H-4：DD-KB-6 (4)、(5) 與規則 5 的測試沒有被修改或弱化並通過；判斷新規則的文字是否可能誘導 Planner 改寫或質疑狀態，或與「只能使用與 plan_status 和規則結果一致的摘要」「不寫輸入沒有的數字」「text 中不寫 doc_id」衝突。
  5. H-2：新文字通過 LM-6；沒有私有內容。H-3：說明與 worklog 的用語、沒有把腳本化結果寫成模型行為或 AB-9 的證據。
  6. 突變 M1～M4（KB7-AC9）的紀錄；可以自己再加突變。
  7. 回復演練（KB7-AC11）的紀錄與回復集合只含兩個檔。
  8. agy 只執行 targeted 測試；完整套件的正式證據是 Executor 與 Orchestrator 在全新 worktree、全新 venv 的執行（KB7-AC12），R1 核對其紀錄。
  9. **SIA 的範圍**（治理 §4.7）：(i) 跨 Ticket 的 invariants——KB-1～KB-3 與本 Ticket 的接縫（檢索、`kb_excerpts`、`cited_doc_ids` 的核對、出處只隨附加的說明）；(ii) Spec 層級 AC——SPEC-KB v1.1 第 8.1 節 SKB11-AC1～AC7 與第 7 節的分配；(iii) 整合行為——`tests/test_kb_integration.py`、`tests/test_conf_integration.py`、`tests/test_app_product_entry.py`、`tests/test_product_cli.py` 在 v1.1 的提示下通過；(iv) 最終 subject 的 verification 與 audit coverage；(v) traceability 與 boundary（D-65、本 derivation）。**另外**：SPEC-KB v1.1 是 OC-1 目前唯一未結的 Spec，所以要做全部 derived Specs 的分配涵蓋核對（SKB11-AC6）。
  10. 不得把 AB-9 判為 PASS，也不得評論真實模型是否會引用（NOT IN SCOPE）。

#### 回復保護（G-RB；SPEC-KB v1.1 第 5.3 節）

本 Ticket 的程式在 2026-12-12 的 G-RB 之前是**暫定的**。G-RB 的條件任一不成立，或 G-RB 之後 W-LIVE-4 的 audit 推翻結果時，Orchestrator 以新的 `git revert` commit 回復本 Ticket 的回復集合，使 `git diff --quiet 9fefbb7 HEAD -- src app tests pyproject.toml .streamlit` 再度成立；不改寫歷史。因此：回復集合只能含兩個允許的檔（KB7-AC7），並事先演練（KB7-AC11）。本 Ticket 的 Executor 不執行回復。

規格沒有寫的事依治理 §2.4 route 至 Design Authority，不自行補上。

<!-- Issue 內文結束 -->

## 7. 分配到的 acceptance boundary 部分

SPEC-KB v1.1 的分配與 v1（`derivation-spec-kb.md` §8）相同，只是 AB-9 與 AB-10 的程式部分以 v1.1 的提示為準：

| AB | 分配給 SPEC-KB v1.1 的部分 |
| --- | --- |
| AB-9 | v1 的全部（KB-1 的格式、讀取、關鍵字檢索與出處；KB-2 的程式；KB-3 的合成整合證據；L1 的內容）＋**DD-KB-7 v1.1 的提示**（TI-RB-KB7）。**不含**實際執行（W-LIVE-4）；**AB-9 不因本 Spec 記為 PASS** |
| AB-2 | v1 的部分（詞彙表檔的格式、讀取與內容），本版沒有修改 |
| AB-10 | NFR1：說明中的出處可追溯到條目與出處網址；不合格的出處不輸出（v1.1 不變，由 KB7-AC5 確認） |
| AB-13 | 本 Spec 的 pytest、SIA（fast path）closure、DA phase acceptance；SPEC-KB v1.1 開啟後是 OC-1 唯一未結的 Spec，所以 SIA 另做全部 derived Specs 的分配涵蓋核對（SKB11-AC6） |

## 8. Spec 層級的驗收與 implementation readiness

### 8.1 Spec 層級的 AC（SIA 的核對）

| 編號 | 條件 |
| --- | --- |
| SKB11-AC1 | TI-RB-KB7 依 orch-default §7 結案；它的 R1（或 R2）closure 明寫「本 record 同時是 Spec Integration Audit」，並逐項記載治理 §4.7 的五個範圍 |
| SKB11-AC2 | `EXPLAIN_KB_SYSTEM` 含 DD-KB-7 v1.1 的六條規則（逐字、依序，第 5.1 節）與 `EXPLAIN_SYSTEM` 的每一條規則；SKB-AC2 的整合在 v1.1 的提示下照舊成立（`tests/test_kb_integration.py` 在 subject 上通過） |
| SKB11-AC3 | 凍結與沒有知識庫時位元相同：兩個 `prompts.py`、`budget.py`、`transport.py`、`privacy.py`、`experiments/`、FM-6、`kb/` 不變；`git diff --name-only 9fefbb7 <subject> -- src app tests pyproject.toml .streamlit` 只有兩個檔 |
| SKB11-AC4 | DD-KB-6 (4)、(5) 與規則 5 的關卡不變：對應的測試沒有被修改且通過 |
| SKB11-AC5 | 隱私與用語：新文字通過 LM-6、沒有禁用詞；私有檔計數 0；沒有把腳本化結果寫成模型行為或 AB-9 的證據 |
| SKB11-AC6 | **全部 derived Specs 的分配涵蓋核對**（治理 §4.7；AB-13）：以 SPEC-DOC v3 SIA 的 SDOC3-AC9 表（`audit/spec-SPEC-DOC-v3-c1-r1.md`）為起點，把 SPEC-KB 那一列更新為 SPEC-KB v1 與 v1.1（分配不變，第 7 節），核對每一項 AB 的每一個部分仍有 owner、沒有部分落在所有分配之外、BLOCKED 或放掉的部分都有揭露的位置。W-LIVE-4（Lightweight，之後 derive）列為 AB-9、AB-1、AB-5 實際執行的待定 owner，不得記為已有 evidence。**這不是 AB 的判定**；發現缺口是 blocking finding |
| SKB11-AC7 | 回復保護可以執行：回復集合只含兩個檔，KB7-AC11 的演練 exit 0 |

**已知不涵蓋、SIA 不得記為已涵蓋**：AB-9 的實際執行；真實模型在 v1.1 提示下是否引用；v1 phase acceptance 第 3 節的 NOT COVERED 1～6（照舊）；文件的同步；AB-12 在 B4 上的重跑。

### 8.2 Implementation readiness

- **現在就可以派工**：所需依據都已 commit（本檔 commit 之後），不需要支出、網路、憑證或私有資料。Issue 由 Orchestrator 依 D-3 建立（中文內容以 UTF-8 送出並讀回核對）。
- Executor：`gov-executor`（Formal，Bindings 第 3.1 節）。

## 9. Tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| TI-RB-KB7 | 第 6 節 | `gov-executor`；agy（R1 兼 SIA）；Orchestrator | 12/5～12/7 |
| SPEC-KB v1.1 PA | 引用已 closure 的 R1（兼 SIA）；確認 B4 | DA | ≤ 12/8 |
| TI-AGY-VERSION | 派 agy 前比對版本（D-62） | Orchestrator | R1 派工前 |
| **R-1（W-LIVE-3 audit 的 routing signal）** | `audit/20261205-live3-c1-r1.md` 第 124 行：W-LIVE-3 契約對 W-LIVE-2 evidence 與先前的預報、暮光終寫「不讀、不開啟」，同時要求照用的 `check_ready.py`、`check_ready_b.py` 在行程內讀這些檔的位元組算雜湊，`hash_check-live3.py` 也為計數在行程內列舉 `evidence/` 的檔名。**本 record 不裁決**。要求：**W-LIVE-4 的 derivation 必須明寫**允許的範圍——「不讀」是否包含在行程內讀位元組算雜湊、在行程內列舉檔名但只印計數；可以讀哪些檔、輸出只能是哪些（檔數、布林值、雜湊），以及哪些一律不讀 | DA（W-LIVE-4 derivation） | W-LIVE-4 derivation |
| W-LIVE-4 | D-65 授權；B4 上同時重新取得 AB-9、AB-1、AB-5；子額度 US$2.00；氣象署請求（D-19 適用）；R-1；提示改為 v1.1 後的 token 估計。**本 record 不 derive** | DA（之後另行 derive）；`gov-executor`；Orchestrator；Claude path audit | SPEC-KB v1.1 PA 之後，12/8～12/10 |
| G-RB | 第 5.3 節；採用 B4 或以 revert commit 回到 B3 | DA（判定）；Orchestrator（執行） | ≤ 12/12 |
| TI-KB11-DOC | 採用 B4 時：`DESIGN.md` §7（目前第 998 行附近）與 Change Log 補上 DD-KB-7 v1.1；程式基線由 B3 改為 B4 的現況標記；回復時：揭露 v1.1 已回復、沒有交付 | DA（TI-J-DOC 的 derivation） | G-RB 之後，≤ 12/13 |
| AB-12 的 B4 重跑 | 採用 B4 時，11 個指令在 B4 的全新 checkout 與全新 `.venv` 重跑（`decision-20261205-ti-j-rb.md` §4.2） | 併入 TI-J-DOC 或由 DA 另指定 | B4 之後，可以與 W-LIVE-4 並行 |
| TI-KB-E2-VERIFY | E2 的重現以凍結 commit 為準（D-39）；HEAD 的 EF-6 指紋早已與凍結清單不同，本 Ticket 不改變這個揭露 | DA（文件照舊） | — |

## 10. 給 acceptor 的問題

**沒有。** D-65 涵蓋本 Spec 與 Ticket 的全部範圍：新規則（第 4 節第 2 項說明文字在 D-65 之內）、單一 Ticket、agy audit 兼 SIA、phase acceptance、條件式的回復與 (B)。本 Ticket 沒有支出、網路、憑證或私有資料的需要，不涉及 RB-1～RB-7。因此也沒有需要依 D-19（`decision-20261127-acceptor-authorizations.md` §9）由主 session 代答的問題。

之後才提出（不是現在）：W-LIVE-4 的氣象署請求（D-55／D-59 的形式，D-19 適用），由 W-LIVE-4 的 derivation 提出。Push、PR、合併、Issues 的關閉屬 RB-1。

## 11. 是否改變 accepted 語義；escalation；高風險類別

- **不改變 accepted 語義。** DD-KB-7 是 DA 文字（治理 §5.3 第 2 類）；SPEC-KB 由 v1 改為 v1.1 是 DA 在已接受的 OC-1 內的 derive，acceptor 以 D-65 指定了它的內容與形式。AB-9 的文字、Citation 的欄位（SPEC-001 4.10）、規則 5 的關卡、fail closed 都不變。
- **E-DA/D1：不成立。** 本 record 的設計問題——新規則的文字、位置、要改的測試、B4 與回復集合的定義——都能由 D-65 的文字、`decision-20261205-ti-j-rb.md` §4、現有程式與測試（`explain_kb.py`、`prompts.py`、`tests/test_planner_kb.py` 的 AC(6) 與 AC(1)）裁決。文字的不同寫法對真實模型的效果是只能以付費的真實執行回答的經驗問題，換成更高的推理能力也不能從現有證據得出，已由 G-RB 與回復保護處理。
- **E-DA/D2：不成立。** 本 DA 在 `decision-20261205-ti-j-rb.md` 的裁決沒有被 FA ruling 或 Reviewer finding 推翻或爭議：W-LIVE-3 的 audit closure 確認了它的事實前提 P-1～P-3；該 audit 的 R-1 指向的是 W-LIVE-3 契約對「不讀」的用語，不是 TI-J-RB 的裁決。
- **高風險類別**：TI-RB-KB7 涉及 **H-2、H-3、H-4**，不涉及 H-1（理由見第 6 節）。Formal 的 R1（兼 SIA）依該 record 第 5 節逐項核對；blocking finding 的 deferral 需要 DA 確認，Final Adjudicator 不得單獨 defer。

## 12. 時程（今天 2026-12-05；D-39 功能截止 12/12；D-38 硬期限 12/16）

| 時點 | 項目 |
| --- | --- |
| 12/5 | 本 derivation；Orchestrator commit 本檔、建立 Issue、派 `gov-executor` |
| 12/5～12/6 | TI-RB-KB7 的實作、self-verification、突變、回復演練、完整 pytest；Orchestrator 在全新 worktree、全新 venv 跑完整套件 |
| 12/6 | TI-AGY-VERSION；agy R1（兼 SIA） |
| 12/7 | 需要時 targeted correction 與 R2；Orchestrator 的結案核對（P1～P9） |
| ≤ 12/8 | DA 的 SPEC-KB v1.1 phase acceptance → B4 寫入 run record |
| 12/8 | W-LIVE-4 的 derivation（另行派工；含 R-1、氣象署請求 D-19） |
| 12/8～12/10 | W-LIVE-4 Phase A'／B'（程式等於 B4）；Claude path audit；AB-12 的 B4 重跑可以並行 |
| 12/11 | 緩衝；W-LIVE-4 audit |
| ≤ 12/12 | G-RB：採用 B4，或以 revert commit 回到 B3 並以 (B) 交付 |
| 12/13～12/15 | TI-J-DOC（含 TI-KB11-DOC）、AB-9／AB-12 的再判定、release gate |
| 12/16 | Final Handover（acceptor；RB-1、RB-2） |

**落後時的處理**：

- R1 是 BLOCKING：以 targeted correction（P8）與 R2 處理；修正 commit 併入回復集合，同樣只能含兩個檔。
- SPEC-KB v1.1 的 phase acceptance 在 12/9 結束前沒有完成：W-LIVE-4 壓縮到 12/10～12/11，Orchestrator 記入 run record。
- 12/10 結束前仍沒有完成：W-LIVE-4 實際上無法在 12/12 前滿足 G-RB 的第 (2)、(3) 項；Orchestrator route 至 DA，由 DA 決定是否提前作 G-RB（回復）。本 record 不預先作這個判定。
- SIA 不能豁免（治理 §4.7）；沒有 SIA closure 就沒有 phase acceptance，也就沒有 B4，G-RB 的第 (1) 項不成立。

**受影響的 work items**：TI-J-RB（已由 D-65 結束，轉為本 Spec 與 W-LIVE-4）；SPEC-KB（新增 v1.1）；W-LIVE-4（依賴本 Spec 的 PA）；G-RB；TI-J-DOC（時點與內容依 G-RB）；W-OC1-JUDGE（AB-9、AB-12，採用 B4 時另含 AB-1、AB-5、AB-13 的再判定）。

**Evidence**：本檔；Issue；`worklog/issue-<n>.md`；`audit/issue-<n>-c1-r1.md`（兼 SIA）；SPEC-KB v1.1 phase acceptance record；run record（BASE、回復集合、B4、完整套件的結果、agy 的 binding）。

## 13. 執行紀錄

- **沒有使用 Bash**：本 DA 只用 Read、Grep、Glob、Write；沒有執行 git、pytest、雜湊或任何程式。HEAD、`git diff`、pytest 的結果與 W-LIVE-3 的事實都是派工者或紀錄中的主張，沒有獨立重算。第 5.1 節的「不含禁用詞、簡體字、LM-6 樣式」是本 DA 讀程式與測試後對文字的判斷，由 Ticket 的測試實際核對。
- **讀過**：root `CLAUDE.md`；`docs/governance/project-bindings.md`（第 1～3.6 節、第 4～7 節）；治理本文 §4.7 的單 Ticket fast path 段落（以 Grep 讀取；並含 orch-default、impl-default 的對應段落）；`decision-20261205-ti-j-rb.md` 全文；`decision-20261127-acceptor-authorizations.md`（D-51～D-65）；run record `run-20261127-oc1-run7.md` 事件 445～447；`audit/20261205-live3-c1-r1.md`（R-1、routing 相關行，以 Grep）；`derivation-spec-doc-v3.md` 全文；`derivation-spec-kb.md` 全文；`decision-20261204-spec-kb-phase-acceptance.md` 全文；`decision-20261205-spec-doc-v3-phase-acceptance.md`（第 1～30 行與 AB-13 列）；`decision-20261117-high-risk-categories.md` 全文；`derivation-spec-ui0.md` 與 `decision-20261118-spec-ui0-phase-acceptance.md`（fast path 相關行，以 Grep）；`outcome-contract.md`（AB-9、C-1，以 Grep）；`DESIGN.md`（DD-KB-7 相關行，以 Grep）；`src/moto_copilot/planner/llm/explain_kb.py` 全文；`planner/llm/prompts.py`（第 120～274 行）；`planner/llm/privacy.py`（第 1～97 行）；`planner/` 中 `unknown_rules` 的出現（以 Grep）；`tests/test_planner_kb.py`（第 40～70、194～260、580～760 行）；`tests/test_plan_con1.py`（`FORBIDDEN_WORDS`、`_wording_violations`）；`tests/` 中 `EXPLAIN_KB_SYSTEM`、`_KB_RULES`、`explain_kb`、`test_lf_line_endings`、凍結位元組測試的出現（以 Grep）。另外以 Grep 在 `experiments/` 路徑下搜尋字串 `explain_kb`（沒有命中，沒有開啟任何檔）。每一次搜尋都指定 `DESIGN.md`、`docs/`、`src/`、`tests/` 或 `experiments/` 下的路徑。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有從 repo root 搜尋或列出；沒有讀 repo 外的任何路徑；沒有執行 `experiments/` 下的腳本、Streamlit、網路、API 或 LLM 請求；沒有支出；沒有修改本檔以外的任何檔；沒有 stage 或 commit；沒有建立 Issue；沒有派工任何 subagent。本檔不含由配速導出的數值、時刻、座標、行程代號或 OS 使用者路徑。

Decision: SPEC-KB v1.1 derived（Formal，單 Ticket fast path；在 OC-1 boundary 內，D-65 涵蓋；不改變 accepted 語義；沒有 escalation；沒有 acceptor 問題）— TI-RB-KB7 只在 `explain_kb.py` 的 `_KB_RULES` 最後加一條逐字的 UNKNOWN 規則引用規則並以 `tests/test_planner_kb.py` 的 AC(6) 區段釘住提示文字（v1 五條規則、沒有知識庫時位元相同、DD-KB-6 (4) fail closed、KB-v1 與凍結檔都不變），涉及 H-2、H-3、H-4，agy R1 兼 SIA（含全部 derived Specs 的分配涵蓋核對）；B3＝`9fefbb7`，B4＝TI-RB-KB7 的最終 audit subject，12/12 的 G-RB 不成立時以 revert commit 回到 B3；W-LIVE-3 audit 的 R-1 列為 W-LIVE-4 derivation 的必要事項，本 record 不裁決；AB-9 不因本 Spec 記為 PASS。
