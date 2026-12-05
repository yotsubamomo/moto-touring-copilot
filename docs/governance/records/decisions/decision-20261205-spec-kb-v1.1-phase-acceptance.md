# Decision record — SPEC-KB v1.1 的 Design Authority phase acceptance（單 Ticket fast path）與基線 B4 的確認

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261205-spec-kb-v1.1-phase-acceptance`（v1） |
| 日期 | 2026-12-05 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 451 的「下一步」；branch `oc1-run7-e2`，HEAD `33abeaa`，依派工者提供的快照） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；SPEC-KB v1.1 分配到的部分：AB-9、AB-2、AB-10、AB-13（`derivation-spec-kb-v1.1.md` §7） |
| Spec | **SPEC-KB v1.1**＝`derivation-spec-kb-v1.1.md`（commit `60e1e33`）§2、§5、§6、§7、§8，以及它沿用的 SPEC-KB v1（`derivation-spec-kb.md` §1～§18） |
| Ticket | #96（TI-RB-KB7），run record §8.1 的結案區塊 P1～P9（事件 451） |
| SIA | `docs/governance/records/audit/issue-96-c1-r1.md`：#96 的 cycle 1 R1，派工時指定兼作 SPEC-KB v1.1 的 Spec Integration Audit（事件 449）；agy `primary_reviewer`；`Verdict: PASS` |
| 受審狀態 | BASE `60e1e33`；B3 `9fefbb7`；程式的最終 audit subject `058b19e`；R1 record 寫的 subject 是 `2d142b0`（`058b19e` 加上只改 worklog 的兩個 commit） |
| **結論** | **ACCEPT with conditions：接受 SPEC-KB v1.1 的 phase acceptance**，附一項紀錄完整性的條件 C-1（第 1 節第 6 項；不涉及程式、測試或提示的內容）。**B4＝`058b19eebb58a0e421e9f1a0d14817353377b313`**（第 3 節）。B4 上的程式在 G-RB（≤ 2026-12-12）之前是**暫定的**；G-RB 不成立時依 `derivation-spec-kb-v1.1.md` §5.3 以 revert commit 回到 B3，本 record 保留為紀錄（第 6 節）。**AB-9 不因本 Spec 或本 record 記為 PASS**；不判定 OC-1 或任何 AB。不改變 accepted 語義；沒有 escalation；沒有需要回答的 acceptor 問題；不是 release authorization |

## 1. 裁決

1. **SIA 已 closure（治理 §4.7；Bindings 第 5 節的單 Ticket fast path）。** `audit/issue-96-c1-r1.md` 最後一行是 `Verdict: PASS`；blocking 0、non-blocking 0、routing signal 0。Record 開頭明寫「本 record 同時是 Spec Integration Audit」，§5 逐項記載治理 §4.7 的五個範圍（都 PASS），§6 是 SKB11-AC6 的全部 derived Specs 分配涵蓋表（0 缺口）。派工時就指定兼作 SIA（事件 449 的記載），不是事後重新標示。Record 的 SHA-256 `6cc035b95bffa21a44a445bbe9aa5d87ab69b9b10efb63881b40aac1c114ea09`（38,020 bytes，commit `0ff3580`）是**派工者證據**（事件 450）；本 DA 的 Bash 無法執行，沒有重算（第 10 節）。本 DA 全文讀過該 record。
2. **#96 依 orch-default §7 結案。** Run record §8.1 的 #96 區塊 P1～P8 都記為成立，P9 交本 SIA（已由上項確認）。P4 引用 R1 PASS；P5 findings 0；P6 Executor 的兩項說明（AC9／AC11 第一次因路徑長度停止、經 Orchestrator 核准以短路徑重做；`_KB_RULES` 的 docstring 保持一行）經 R1 判為不是 finding，本 DA 同意：前者符合 Ticket 的停止條件，後者照 Ticket 的逐字文字。P7 最終 audit subject（程式）`058b19e`，之後只有 record-only 的變更。P8 worklog 在 `b6f63e8` 更新（record-only）。
3. **pytest（release gate）**：派工者在全新 worktree、Python 3.11.2 全新 venv 執行 `fs96`（`058b19e`）：`17382 passed`，exit 0（647 秒）（事件 450）。BASE `60e1e33` 為 `17377 passed`（Executor，主 checkout），差額 5 等於 Ticket 新增的 5 個測試。`git diff --quiet 058b19e HEAD -- src app tests pyproject.toml .streamlit experiments` exit 0（派工者證據），所以 `fs96` 的結果適用於 HEAD 的程式。以上都是派工者證據，本 DA 沒有重算。
4. **私有資料與機密**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數 0（派工者證據）；R1 V-1 的隱私掃描在兩個修改的檔與 worklog 中，座標、使用者路徑、金鑰樣式都是 0。
5. **未決的 design ambiguity：沒有。** Executor 沒有提出 concern 給 DA；R1 沒有 routing signal。尚未關閉的 tracked items 都有 owner（第 7 節），沒有一項是 SKB11-AC 的未完成部分。
6. **條件 C-1（SIA 的 binding 與受審 subject 的紀錄完整性；owner：Orchestrator）。** Bindings 第 3.3 節 (1) 的三項 binding 證據在事件 450 都有記載：`init` model `gemini-4-neon-medium`；單一 conversation（id 已記）；log 的 model 只有 `gemini-4-neon-medium`、override 3 行、flash-lite（LLM Monitor）0 次；`promptLength` 等於審查包；web 工具 0；存取核對（34 個步驟，寫入只在 agy 的 scratch 與該 record；worktree 的 `git status` 只有該 record）。但與 `decision-20261205-spec-doc-v3-phase-acceptance.md` 的 C-1 相同性質，下列三項沒有寫出：
   - (a) agy 的 `--log-file` 紀錄路徑（Bindings 第 3.3 節 (3) 的「紀錄路徑」；事件 439 的前例寫了）；
   - (b) 主 checkout 中 commit 的 record 的 SHA-256 **等於** agy worktree 的原檔（Bindings 第 3.3 節 (4)(b)）；事件 450 只寫了 commit 後的雜湊；
   - (c) 受審 subject 的對齊：R1 record 寫「專用 git worktree detached HEAD `2d142b0`」，事件 450 寫 worktree「於 `f9cccc1`」。`f9cccc1` 在 `2d142b0` 之後、只新增 run record 的事件 449，兩者對 `058b19e` 的差異都是 record-only，程式的身分不受影響（dispatcher 證據 `git diff --quiet 058b19e HEAD -- …` exit 0 涵蓋兩者）。仍需寫明實際的 worktree HEAD，以及 `git diff --name-only 2d142b0 f9cccc1` 只有 `docs/governance/records/` 下的檔。

   處理：
   - Orchestrator 在記錄本 record 的同一個或下一個 run record 事件，從保留的 agy log 與 worktree 紀錄補記 (a)～(c)。三項都成立：C-1 滿足，本 acceptance 不需要重新作成。
   - 任一項不成立，或證據已無法取得：依 Bindings 第 3.3 節，該次 audit 不是合格產出，**本 acceptance 失效、B4 不成立**（fail closed）；Orchestrator 依 R-PR 重派 #96 的 R1（兼 SIA），再 route 至 DA。
   - **C-1 滿足之前**：W-LIVE-4 不得開始付費步驟；G-RB 第 (1) 項不算成立；W-OC1-JUDGE 不得把本 acceptance 當作證據。W-LIVE-4 的 derivation 可以先進行。
7. **不需要 escalation**；phase acceptance 本身不需要 acceptor。

## 2. SKB11-AC1～SKB11-AC7 的判定（`derivation-spec-kb-v1.1.md` §8.1）

| 編號 | 判定 | 理由 |
| --- | --- | --- |
| SKB11-AC1 | 成立 | #96 依 orch-default §7 結案（第 1 節第 2 項，事件 451）。R1 record 開頭明寫「本 record 同時是 Spec Integration Audit」，§5 逐項記載 §4.7 的五個範圍。R1 在 SKB11-AC1 記「待 Orchestrator 結案紀錄」，該紀錄已由事件 451 的 §8.1 區塊補上。Fast path 的條件（派工時指定、五個範圍、subject 是最終整合 subject）都成立；subject 的命名差異列入 C-1 (c)，不影響程式的身分 |
| SKB11-AC2 | 成立 | 本 DA 讀了 `explain_kb.py` 第 38～45 行：`_KB_RULES` 六項，前五項與 v1 逐字同序，第六項與 §5.1 的文字相同（本 DA 目視比對；逐碼位的比對由 R1 V-1 與 `test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word` 承擔）。`EXPLAIN_KB_SYSTEM` 以 `_EXPLAIN_RULES + "\n" + "\n".join(_KB_RULES)` 組成，所以 `EXPLAIN_SYSTEM` 的規則清單在前、六條規則依序在後；`test_ac6_every_rule_of_explain_system_is_in_explain_kb_system_word_for_word`（17 條）通過。R1 自己重算：移除新規則那一行後 SHA-256 等於 BASE 的 `EXPLAIN_KB_SYSTEM`（`649f29c9…0e33`），v1.1 的值 `454df82b…c012` 等於測試常數。SKB-AC2 的整合：`tests/test_kb_integration.py` 在 R1 T-1 與 `fs96` 通過 |
| SKB11-AC3 | 成立 | 派工者證據：`git diff --name-only 9fefbb7 058b19e -- src app tests pyproject.toml .streamlit` 只有 `explain_kb.py` 與 `tests/test_planner_kb.py`（因此 FM-6 在 `src/` 下的檔、`kb/`、兩個內容檔、`steps.py`、`assemble.py`、`run.py`、`types.py` 都沒有差異）；`git diff --quiet 60e1e33 058b19e -- experiments src/moto_copilot/planner/llm/prompts.py …/budget.py …/transport.py …/privacy.py src/moto_copilot/kb app pyproject.toml .streamlit` exit 0（含 `experiments/e2/prompts.py` 與 `experiments/e1_lite/`）。R1：`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`、`test_ac6_the_frozen_llm_files_are_unchanged` 通過；`kb-v1.json`、`vocabulary-v1.json` 的 SHA-256 等於 SPEC-KB v1 phase acceptance §2 的值；沒有知識庫時位元相同的 AC(1) 測試不改且通過 |
| SKB11-AC4 | 成立 | KB-2 AC(2)～AC(5)、AC(8) 與規則 5 的測試沒有修改：`tests/test_planner_kb.py` 的 diff 只有 AC(6) 區段的兩個 hunk（worklog KB7-AC8；R1 逐行核對第 588～720 行），本 DA 讀過該區段，既有測試函式的本體不變、沒有 `skip`／`xfail`。這些測試在 R1 T-1 與 `fs96` 通過；判定程式（`steps.py`、`assemble.py`）沒有差異（SKB11-AC3） |
| SKB11-AC5 | 成立 | `test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules`、`test_e7_wording_of_the_new_modules` 通過；R1 V-1 `text_problem(EXPLAIN_KB_SYSTEM)` 為 `False`；新增行的用語掃描 0 違規（worklog 的命中都已分類）；私有檔計數 0。本 DA 讀了 `explain_kb.py` 第 20～23 行：新的說明只寫「真實模型是否遵守這個提示只由真實 API 的執行顯示、記在治理紀錄；腳本化 transport 的結果只顯示程式怎麼處理那些回覆」，沒有宣稱任何真實執行的結果，也沒有把腳本化結果寫成模型行為或 AB-9 的證據；worklog 第 8 節末明寫本 Ticket 不使 AB-9 記為 PASS |
| SKB11-AC6 | 成立 | R1 §6 以 SDOC3-AC9 表為起點，SPEC-KB 列更新為 v1（PA）與 v1.1（本 SIA），AB-1～AB-13 每一部分都有 owner，0 缺口；放掉（R-1，D-61）與 NOT RUN 的部分都寫了揭露位置；W-LIVE-4 在 AB-1、AB-5、AB-9 列標為 PENDING，**沒有記為已有 evidence**；表的說明明寫不是 AB 或 OC-1 的判定。本 DA 逐列讀過，同意。補充：該表 AB-9 列的「AB-9 目前維持未完成（FAIL，由 W-OC1-JUDGE 判定）」是轉述既有的狀態（`decision-20261205-ti-j-rb.md`），不是 SIA 自己的 AB 判定；本 record 也不改變它 |
| SKB11-AC7 | 成立 | 回復集合只有 `058b19e`，只含兩個允許的檔（派工者證據；worklog 第 8 節）。KB7-AC11 的演練在暫時 worktree 從 `25e1af7` 與 `058b19e` 各做一次 `revert --no-commit 058b19e…`，exit 0，之後 `git diff --quiet 9fefbb7 -- src app tests pyproject.toml .streamlit` exit 0，沒有產生 commit，worktree 已移除（worklog §6.1、事件 449；R1 以派工者證據記為 NV-1） |

高風險類別 H-2、H-3、H-4：R1 §4 逐項核對，沒有 finding；H-1 不涉及。本 DA 同意，特別是 H-4：新規則只談 `unknown_rules`，「只能使用與 plan_status 和規則結果一致的摘要，不得因摘要改寫或質疑主程式的狀態。」在提示中先出現且逐字保留，DD-KB-6 (4) 的 fail closed 與規則 5 的關卡沒有修改。

## 3. 基線 B4 的確認

| 項目 | 內容 |
| --- | --- |
| **B4** | **`058b19eebb58a0e421e9f1a0d14817353377b313`** |
| 為何是這個 commit | `derivation-spec-kb-v1.1.md` §5.2 定義 B4＝TI-RB-KB7 的最終 audit subject。R1 受審的 commit（`2d142b0`；worktree 實際 HEAD 依事件 450 是 `f9cccc1`，見 C-1 (c)）與 `058b19e` 只差 record-only paths，依同一節「之後只改 record-only paths 的 commit 不改變 B4 的身分」，它們是同一個程式基線。本 DA 以引入程式的 commit `058b19e` 作為 B4 的代表 SHA，理由：它是回復集合本身、`fs96` 完整套件執行的 commit、run record P7 寫的最終 audit subject（程式），也與 B3 以程式基線的 commit 表示的方式一致。這是 §5.2 文字的適用，不是語義變更 |
| §5.2 的條件 | `git diff --name-only 9fefbb7 058b19e -- src app tests pyproject.toml .streamlit` 恰好是 `src/moto_copilot/planner/llm/explain_kb.py` 與 `tests/test_planner_kb.py`（派工者證據）：成立 |
| 與 B3 的關係 | B3＝`9fefbb7`。BASE `60e1e33` 的程式等於 B3（KB7-AC1 exit 0），B4 是 BASE 之後的一個 commit，所以 B4 的程式＝B3 的程式加上 `058b19e` 的兩個檔的變更（`explain_kb.py` 的 `_KB_RULES` 多一項、模組說明兩處、`_KB_RULES` 的 docstring；`tests/test_planner_kb.py` 的 AC(6) 區段）。在 B4 之上 revert `058b19e` 可以使「程式等於 B3」再度成立（KB7-AC11）。「程式等於」的關係只看 §5.2 的五個路徑（`src app tests pyproject.toml .streamlit`）；`experiments/` 不在 B3／B4 的定義內，`60e1e33..058b19e` 在 `experiments/` 沒有差異（派工者證據） |
| 「程式等於 B4」 | `git diff --quiet 058b19e <commit> -- src app tests pyproject.toml .streamlit` exit 0。`25e1af7`、`2d142b0`、`f9cccc1`、`0ff3580`、`b6f63e8`、`33abeaa` 都只改 worklog 或紀錄（派工者證據；`git diff --quiet 058b19e HEAD -- … experiments` exit 0），**不改變 B4 的身分**；之後只改 `docs/governance/records/**` 的 commit（Bindings 第 7 節）同樣不改變。任何修改上述五個路徑的 commit 都使該 commit 不再「程式等於 B4」 |
| 生效 | B4 的確認受 C-1 約束（第 1 節第 6 項）。Orchestrator 把完整 SHA 寫進 run record（§5.2） |

## 4. 接受的範圍

B4 中 SPEC-KB v1.1 的變更，具體是：

- `src/moto_copilot/planner/llm/explain_kb.py`：DD-KB-7 v1.1（`_KB_RULES` 第六項，逐字等於 §5.1）、`_KB_RULES` 的 docstring、模組說明的兩處修改；
- `tests/test_planner_kb.py` 的 AC(6) 區段：`DD_KB_7_TEXT` 的更新與 `DD_KB_7_V1_TEXT`、`DD_KB_7_V11_RULE`、`EXPLAIN_KB_SYSTEM_V1_SHA256`、`EXPLAIN_KB_SYSTEM_V11_SHA256` 四個常數，以及 5 個 `test_ac6_v11_*` 測試；
- SPEC-KB v1 phase acceptance（`decision-20261204-spec-kb-phase-acceptance.md`，subject `8d7a150`）接受的範圍照舊，在 B4 上只有 KB-2 AC(6) 的讀法改為 v1.1 的六條（`derivation-spec-kb-v1.1.md` §2.1、§2.2）。

**不包括**：第 5 節的 NOT COVERED；W-LIVE-4 的任何執行；文件（`DESIGN.md`、`README.md`）的同步；B4 之後任何修改五個路徑的 commit。

## 5. NOT COVERED（照原樣帶到之後，不得記為已涵蓋）

1. **AB-9 仍未完成。** OC-1 §3.2、§9.1 C-1 要求 AB-9 有實際執行的證據；W-LIVE-2、W-LIVE-3 的實際執行都在 B3 上、`citations` 都是空的。AB-9 要到 **W-LIVE-4** 在「程式等於 B4」的 commit 上取得實際執行的證據、通過其 audit，並經 **G-RB** 採用 B4 之後，才可能由 AB 的判定者（W-OC1-JUDGE 或 DA 的再判定）判定；G-RB 回復到 B3 時，AB-9 依 D-65 的 (B) 以未完成交付並揭露。本 record 不判定 AB-9。
2. **真實模型在 v1.1 提示下是否引用：沒有測試。** TI-RB-KB7 的測試只核對提示的位元組與程式對腳本化回覆的處理；新規則會不會使真實模型使用並引用相關摘要，只能以真實 API 的執行回答（W-LIVE-4）。本 record 不宣稱新規則會使模型引用或已改善引用。
3. **TI-KB11-DOC**：`DESIGN.md` §7 與 Change Log 補上 DD-KB-7 v1.1、程式基線由 B3 改為 B4 的現況標記（採用 B4 時），或揭露 v1.1 已回復、沒有交付（回復時）。目前文件的現況標記仍是 B3，屬 G-RB 之後的 TI-J-DOC。
4. **AB-12 在 B4 上的重跑**：`decision-20261205-spec-doc-v3-phase-acceptance.md` 第 4 節寫明 `src`、`tests` 有任何變更時 AB-12 需要再判定。B4 改了 `src` 與 `tests`，所以該 record 對 `4cacc83`／B3 的 AB-12 判定不能直接延用到 B4；採用 B4 時，HR-11 的 11 個指令要在 B4 的全新 checkout 與全新 `.venv` 重跑，再由 TI-J-DOC 之後的再判定處理。
5. SPEC-KB v1 phase acceptance 第 3 節的 NOT COVERED 1～6 照舊（條目內容的正確性、出處頁面的變化、UNDERSTAND／REPLAN 不使用知識庫、介面的出處顯示、知識庫深度 TI-KB-DEPTH 等）。
6. SIA record §7.2 的 NV-4（W-LIVE-4 的支出與 RB-7 路徑、GitHub Issues 的關閉與 push）屬 W-LIVE-4 或 acceptor（RB-1、RB-4、RB-7）。

## 6. G-RB 的條件（重述 `derivation-spec-kb-v1.1.md` §5.3；D-65）

- **時點與權責**：不晚於 2026-12-12 結束前，由 DA 以短的 decision record 判定，Orchestrator 執行。
- **採用 B4 的條件，全部成立**：
  1. SPEC-KB v1.1 的 SIA closure 與 phase acceptance 已完成——本 record 作成；**C-1 滿足之後**才算成立；
  2. W-LIVE-4 在 B4 上至少一次規劃滿足 `derivation-w-live-3.md` §6 的最低條件（Planner 的文字附加且 `citations` 非空，被引用的 `doc_id` 是該次送出的檢索結果之一，可追溯到 KB-v1 的條目與公開出處；以真實 API 執行）。該條件原文寫「程式等於 B3」，W-LIVE-4 的 derivation 必須改寫為「程式等於 B4」（Executor 的紀錄即可；W-LIVE-4 的 audit 可以在 G-RB 之後 closure）；
  3. W-LIVE-4 已在 B4 上取得 AB-1 與 AB-5 的實際執行紀錄；
  4. B4 上全套 pytest 通過（`fs96` 已在 `058b19e` 通過；G-RB 時 HEAD 仍須「程式等於 B4」）、私有檔計數 0。
- **任一不成立**：以新的 `git revert` commit（回復集合由新到舊，目前只有 `058b19e`；不改寫歷史，SA-1；不是 RB-6）回復，使「程式等於 B3」再度成立。B3 上既有的 AB-1、AB-5、AB-12 證據照舊有效；AB-9 依 D-65 的 (B) 處理。回復後交付的 SPEC-KB 是 v1；v1.1 記為已回復、沒有交付，本 record 保留為紀錄。
- **G-RB 之後**：W-LIVE-4 的 audit 若推翻第 2 或第 3 項，同樣以 revert commit 回復（D-39 的 12/13～12/15 允許修錯），並修正已寫入的文件；AB-9 依 (B) 再判定。
- **回復集合的維持**：之後任何修改 `explain_kb.py` 或 `tests/test_planner_kb.py` 的 commit 都使 HEAD 不再「程式等於 B4」，並要併入回復集合；在 G-RB 之前不得有這種 commit，除非 DA 另行裁決。

## 7. 下一步與帶到之後的 tracked items

| 順序 | 項目 | 內容 | Owner | 時點（日期是上限，條件成立即可開始） |
| --- | --- | --- | --- | --- |
| 0 | **C-1** | 補記 agy log 路徑、record 原檔與 commit 檔的雜湊相同、受審 worktree 的 HEAD 與 `2d142b0..f9cccc1` 為 record-only（第 1 節第 6 項）；把本 record、B4 的完整 SHA 記入 run record | Orchestrator | 立即；W-LIVE-4 付費步驟之前 |
| 1 | **W-LIVE-4 的 derivation** | D-65 授權：在「程式等於 B4」的 commit 上以真實 API 執行 (a) 最多 3 個合成情境、(b) 最多 2 次 Streamlit 規劃，同時重新取得 AB-9、AB-1、AB-5 的實際執行證據；子額度 US$2.00（程式上限為其 80%，計入方法同 `derivation-w-live-2.md` §8）；產品依 D-43 讀金鑰、依 D-57 的處理讀 `data/private/profile/`（Agent 不列出、不開啟）；氣象署請求以 D-55／D-59 的形式提出（D-19 適用）；提示改為 v1.1 後的 token 估計；G-RB 第 2 項的最低條件改寫為「程式等於 B4」。**必須裁決 W-LIVE-3 audit 的 R-1**（`audit/20261205-live3-c1-r1.md` 第 124 行）：契約對 W-LIVE-2／W-LIVE-3 的 evidence 與先前的預報、暮光終寫「不讀、不開啟」時，「不讀」是否包含 (i) 在行程內讀檔案位元組算雜湊（只輸出雜湊比對的布林值或檔數），以及 (ii) 在行程內列舉檔名但只輸出計數；並逐項寫明可以讀哪些檔、輸出只能是哪些（檔數、布林值、雜湊），以及哪些一律不讀。本 record 不裁決 R-1 | DA（另行派工） | 現在可以開始；≤ 12/8 |
| 2 | **W-LIVE-4 的執行與 audit** | AB-1、AB-5、AB-9 在 B4 上的重新取得；Claude path 或 agy audit 依該 derivation | `gov-executor`；Orchestrator；Reviewer | C-1 與 derivation 之後；≤ 12/10，audit ≤ 12/11 |
| 3 | **AB-12 在 B4 上的重跑** | HR-11 的 11 個指令在 B4 的全新 checkout 與全新 `.venv` 重跑（`decision-20261205-ti-j-rb.md` §4.2）；結果只在採用 B4 時使用 | 併入 TI-J-DOC，或由 DA 在 W-LIVE-4 的 derivation 另指定 | 可以與 W-LIVE-4 並行（不修改同一批檔） |
| 4 | **G-RB** | 第 6 節 | DA（判定）；Orchestrator（執行） | ≤ 12/12 |
| 5 | **TI-J-DOC 與 TI-KB11-DOC** | 依 G-RB 的結果：採用 B4 時補上 DD-KB-7 v1.1、現況標記改為 B4、W-LIVE-4 的結果（只寫真實執行所得）；回復時揭露 v1.1 已回復、沒有交付與 AB-9 依 (B) 未完成。之後 AB-12 再判定 | DA（derivation）；Executor；Reviewer | G-RB 之後；≤ 12/13 |
| 6 | AB 的再判定 | AB-9、AB-12；採用 B4 時另含 AB-1、AB-5、AB-13 | W-OC1-JUDGE（或 DA 的再判定） | 12/13～12/15 |
| — | Issue #96 的關閉、push、PR、合併 | — | acceptor（RB-1） | — |
| — | TI-KB-E2-VERIFY | E2 的重現以凍結 commit 為準；本 Spec 不改變這個揭露 | DA（文件照舊） | — |

**落後時**：依 `derivation-spec-kb-v1.1.md` §12。12/10 結束前 W-LIVE-4 仍無法在 B4 上取得結果時，Orchestrator route 至 DA，由 DA 決定是否提前作 G-RB（回復）；本 record 不預先作這個判定。

## 8. 與 OC-1 的關係（不判定）

- **AB-9**：SPEC-KB v1.1 分配到的部分（v1 的全部，加上 DD-KB-7 v1.1 的提示）有 evidence 並已接受。實際執行屬 W-LIVE-4；AB-9 **不記為 PASS**（第 5 節第 1 項）。
- **AB-2**：v1 的詞彙表部分，本版沒有修改。
- **AB-10**：出處可追溯、不合格的出處 fail closed 不輸出，在 v1.1 不變（SKB11-AC4）。
- **AB-13**：本 Spec 的貢獻是 `fs96` 的 `17382 passed`、私有檔計數 0、SIA closure（`issue-96-c1-r1.md`，PASS）與本 phase acceptance（受 C-1 約束）；SKB11-AC6 的全部 derived Specs 分配涵蓋核對 0 缺口。release 的 subject 是 acceptor 合併時的 commit，在那個 commit 上 pytest 與私有資料檢查仍要成立（Bindings 第 5 節）。
- **AB-12**：見第 5 節第 4 項。
- **OC-1**：不判定。

## 9. 是否改變 accepted 語義；給 acceptor 的問題；D-19；escalation

- **不改變 accepted 語義。** 本 record 只依已接受的 OC-1、D-65、`derivation-spec-kb-v1.1.md` 與 SIA 的證據判定。B4 以 `058b19e` 表示是 §5.2 文字的適用（第 3 節）。條件 C-1 是 Bindings 第 3.3 節既有規則的紀錄補記，不是新的要求。
- **Boundary**：在 OC-1 boundary 內（D-65 涵蓋）；不新增 Must，不恢復 Scope Reduction。
- **給 acceptor 的問題：沒有。** 本 acceptance 不需要 acceptor 回答任何問題才能作成。屬 acceptor 的動作照舊列出，不能依 D-19 代答：關閉 Issue #96、push、PR 與合併（RB-1）；Final Handover 的繳交（RB-2）。
- **D-19（`decision-20261127-acceptor-authorizations.md` §9）：不適用**，本 record 沒有帶建議選項的問題。之後 W-LIVE-4 的 derivation 若提出氣象署請求的問題（D-55／D-59 的形式），D-19 適用；W-LIVE-4 的支出與私有資料路徑已由 D-65 親自授權，不需要再問。
- **Escalation：沒有。** E-DA/D1 不成立：每一項 SKB11-AC 與 B4 的身分都能以現有證據裁決，沒有後果實質不同、證據無法裁決的設計選擇。E-DA/D2 不成立：本 DA 先前對 SPEC-KB v1.1 的決定（`derivation-spec-kb-v1.1.md`）沒有被 FA ruling 或 Reviewer finding 推翻或爭議（SIA 0 finding）。

## 10. 執行紀錄

- **Bash 無法執行**：嘗試一次，harness 回報「the set-up that it runs before each command takes up nearly all that the shell on Windows accepts」。因此本 DA 只用 Read、Grep、Write，沒有執行任何 git、雜湊、pytest 或其他程式；第 1～3 節標為派工者證據的項目（commit 清單、`git diff` 的結果、`fs96`、私有檔計數、record 的 SHA-256、agy 的 binding）沒有獨立重算。
- **讀過的檔**：root `CLAUDE.md`；`docs/governance/project-bindings.md`（第 1～7 節）；治理本文 §4.7 與 phase acceptance 的相關行（以 Grep 擷取）；`decisions/derivation-spec-kb-v1.1.md`（全文）；`decisions/decision-20261205-spec-doc-v3-phase-acceptance.md`（全文）；`decisions/decision-20261204-spec-kb-phase-acceptance.md`（全文）；`audit/issue-96-c1-r1.md`（全文）；`worklog/issue-96.md`（全文）；`run/run-20261127-oc1-run7.md`（事件 445～451、§8.1 的 #96 結案區塊、事件 439 的開頭）；`decisions/decision-20261127-acceptor-authorizations.md`（§9、D-62～D-65）；`decisions/derivation-w-live-3.md`（§6）；`audit/20261205-live3-c1-r1.md`（R-1 的行，以 Grep）；`src/moto_copilot/planner/llm/explain_kb.py`（全文）；`tests/test_planner_kb.py`（第 588～722 行）。每一次搜尋都指定 `docs/` 下的明確路徑。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有從 repo root 搜尋或列出；沒有讀 repo 外的任何路徑；沒有執行 `experiments/` 下的腳本、Streamlit、網路、API 或 LLM 請求；沒有支出；沒有修改本檔以外的任何檔；沒有 stage 或 commit；沒有派工任何 subagent。本檔不含由配速導出的數值、時刻、座標、行程代號、OS 使用者路徑或金鑰。

## 11. C-1 補記與判定（2026-12-05，同一 DA session 續派）

Orchestrator 以訊息提供 C-1 (a)～(c) 的證據（**派工者證據**；本 DA 的 Bash 仍無法執行，沒有重算任何雜湊或 git 結果；agy 的 log 在 repo 外，本 DA 沒有讀）。本節只追加，第 1～10 節不改。

| 項目 | 派工者證據 | 判定 |
| --- | --- | --- |
| (a) agy 的 `--log-file` 路徑 | 派工腳本（repo 外）傳入 `--log-file "%TEMP%\ag96r1-logs\run.log"`，stream 寫到同目錄的 `run.jsonl`；兩檔都保留：`run.log` 40,702 bytes，SHA-256 `42b79d650c33787536128516bdc20707680b3ab1773da60a0e8966a76996087f`；`run.jsonl` SHA-256 `599ede423e2609d37ad465b4bd4edd6e8be7dc692d403bf6c9cdbeb98d176e29`。`run.log` 有 `Print mode: starting (promptLength=31624, model="gemini-4-neon-medium", …)`，審查包 31,624 bytes | **成立**。紀錄路徑與保留檔的雜湊符合 Bindings 第 3.3 節 (3)；`promptLength` 與 pack 大小相同（同節 (1) 的 stdin 規則），與事件 450 的其他 binding 項目一致 |
| (b) commit 的 record 與 worktree 原檔相同 | worktree 在複製後立即移除，原檔的 SHA-256 **沒有**在移除前計算，現在也無法重算。現有證據：以 `cp` 位元組複製、不轉換，之後對複本算出 `6cc035b9…ea09`；`run.jsonl` 中 agy 對該路徑恰好一次 `write_file`（第 65 步，DONE），之後沒有編輯；第 67 步 agy 自己量測 worktree 檔為 38,020 bytes、無 BOM、CR 0、最後一行 `Verdict: PASS`；`0ff3580` 的 blob 有同樣的四項屬性，且到 HEAD 沒有變更 | **尚未成立（待補）**。理由見下 |
| (c) 受審 subject 的對齊 | 派工腳本印出 worktree 建在 `f9cccc1797366e43abf489745852da1080470f34`（派工當時主 checkout 的 HEAD，即事件 449 的 commit）；R1 record 寫 `2d142b0` 是因為審查包在事件 449 commit 之前寫成。`git diff --name-only 2d142b0 f9cccc1` 只有 `docs/governance/records/run/run-20261127-oc1-run7.md`；`git diff --name-only f9cccc1 0ff3580` 只有該 audit record 與 run record | **成立**。實際的受審 commit 是 `f9cccc1`；它與 `2d142b0`、`058b19e` 只差 record-only paths，程式的身分與 B4（第 3 節）不受影響。觀察（不是 finding）：worktree 在 `f9cccc1` 時含有事件 449 的 run record 文字（含 Executor 的結果摘要）。Worktree 含追蹤中的紀錄是 Bindings 第 3.3 節的既有設計（autonomous access），審查包本身不含 Executor 的結論；R1 的結論都由自己的檢查（T-1～T-3、V-1、M-1）支持，所以不影響 independence 的判定 |

### 11.1 (b) 的判定理由

- Bindings 第 3.3 節 (4)(b) 要求派工者「核對兩者 SHA-256 相同後原樣 commit」。這次沒有做雜湊比對。`cp` 是位元組複製，加上大小、BOM、CR 與最後一行都和 agy 自己寫入後的量測相同，是**強的間接證據**，但只證明屬性相同，不能逐位元組證明內容相同；而且 `cp` 這一步本身也是派工者的自述。
- 本 record 第 1 節第 6 項寫明「證據已無法取得」時 fail closed。目前還有一條沒有試過、能直接取得雜湊比對的途徑，所以現在**不判為無法取得**，也**不判為成立**。
- 本 DA 不以「屬性相同、揭露限制」代替雜湊比對，理由：這會在事後放寬本 record 自己寫定的條件，而且還有更直接的證據可以取得。

### 11.2 要補的事（Orchestrator），與兩種結果

1. **以 agy 自己的 transcript 直接比對**：從保留的 `run.jsonl` 取出第 65 步 `write_file` 呼叫寫入的完整內容（JSON 解碼後的字串，不經人工轉錄），以 UTF-8（無 BOM）編碼算 SHA-256，與 `6cc035b95bffa21a44a445bbe9aa5d87ab69b9b10efb63881b40aac1c114ea09` 比對；另外記錄解碼後的位元組數是否等於 38,020。若第 67 步的完整輸出（派工訊息中以「…」省略的部分）本來就含 agy 算出的雜湊，也可以用它比對。在 run record 記錄所用的方法、取出的步驟編號與結果，不把 record 的內容貼進 run record。
2. **相同**：(b) 成立，C-1 滿足；本 acceptance 不需要重新作成，B4＝`058b19eebb58a0e421e9f1a0d14817353377b313` 確認，G-RB 第 (1) 項成立，W-LIVE-4 可以開始付費步驟（仍需要它自己的 derivation）。Orchestrator 把結果記入 run record 即可，不需要再送 DA。
3. **不同，或 transcript 中沒有完整的寫入內容（例如被截斷或沒有記錄參數）、第 67 步也沒有雜湊**：依第 1 節第 6 項，(b) 不成立，**本 acceptance 失效、B4 不成立**；Orchestrator 依 R-PR 重派 #96 的 R1（兼 SIA，fresh agy；subject 以程式等於 `058b19e` 的 commit 為準），這次在 worktree 移除前核對原檔與複本的 SHA-256，再 route 至 DA 重新作 phase acceptance。重派的時間仍在 W-LIVE-4（≤ 12/10）之前可以完成；若不能，依 `derivation-spec-kb-v1.1.md` §12 的落後處理 route 至 DA。

### 11.3 目前的狀態

- **C-1：(a) 成立、(b) 尚未成立（待 11.2 第 1 項）、(c) 成立 → C-1 尚未滿足。**
- **本 acceptance 仍然成立（作成），但效果暫停**：依第 1 節第 6 項，C-1 滿足之前 B4 的確認、G-RB 第 (1) 項與 W-LIVE-4 的付費步驟都不生效；W-LIVE-4 的 derivation 照常可以進行。
- 不改變 accepted 語義；沒有 escalation（E-DA/D1、D2 都不成立：判準是本 record 已寫定的條件與 Bindings 第 3.3 節，證據足以決定下一步）；沒有 acceptor 問題。

Decision: SPEC-KB v1.1 phase acceptance — ACCEPT with conditions（引用已 closure 的 #96 R1 兼 SIA `audit/issue-96-c1-r1.md`，agy，`Verdict: PASS`，0 finding；SKB11-AC1～AC7 成立；#96 已依 §8.1 結案；`fs96` `17382 passed`；私有檔 0）；B4＝`058b19eebb58a0e421e9f1a0d14817353377b313`（相對 B3 `9fefbb7` 只差 `explain_kb.py` 與 `tests/test_planner_kb.py`，之後的 record-only commit 不改變其身分）；條件 C-1：Orchestrator 補記 agy log 路徑、record 原檔與 commit 檔雜湊相同、受審 worktree HEAD 與 `2d142b0..f9cccc1` 為 record-only，不成立即本 acceptance 失效、B4 不成立，C-1 滿足前 W-LIVE-4 不開始付費步驟；程式在 12/12 的 G-RB 前是暫定的；AB-9 仍未完成、真實模型的引用行為未測試、TI-KB11-DOC 與 AB-12 的 B4 重跑仍 NOT COVERED；下一步 W-LIVE-4 的 derivation（須裁決 R-1）、AB-1／AB-5／AB-9 在 B4 上重取、TI-J-DOC 與 TI-KB11-DOC；AB-9 與 OC-1 不判定；沒有 acceptor 問題、D-19 不適用；不改變 accepted 語義；沒有 escalation。
