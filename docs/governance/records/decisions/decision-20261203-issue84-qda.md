# Decision record — CONF-3（#84）的 DA concern：`PlanContext` 欄位順序的既有 SPEC-KB 測試；揭露 O-1～O-3

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-issue84-qda` |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator：CONF-3（Issue #84）的 C-1 與 O-1～O-3 |
| 契約 | OC-1 → SPEC-CONF v1（`derivation-spec-conf.md` DD-CONF-10、DD-CONF-11、§6.0、§6.3、§16、§17）→ Issue #84（CONF-3）；相關的上游：SPEC-KB v1（`derivation-spec-kb.md` DD-KB-6 (1)） |
| 讀過的證據 | worklog `docs/governance/records/worklog/issue-84.md`（`509a28c`；第 8 節 AC(1) 的列、第 191 行附近的失敗紀錄、第 10 節）；`tests/test_planner_kb.py` 第 243～247 行（`test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none`）；`derivation-spec-kb.md` DD-KB-6 (1)；以 Grep 確認 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在 `tests/test_e2_runner.py`。實作 `a69a786` 的程式沒有逐行閱讀；「1 failed, 17041 passed」是 Executor 的紀錄，本 record 沒有重新執行 |
| **結論** | **C-1：SPEC-CONF 的契約內部衝突（本 DA 的 derivation 遺漏），以 CL-CONF-6 補正；需要 CONF-3 的 targeted correction**，只限 `tests/test_planner_kb.py` 中那一個測試函式的欄位順序斷言（第 2 節）。**O-1**：§6.0 的檔名寫錯，以 CL-CONF-7 (1) 更正，不需要 correction。**O-2**：在契約內，附條件接受（CL-CONF-7 (2)）。**O-3**：在契約內，照現狀接受。不改變 accepted 語義；沒有 escalation |

## 1. C-1：問題與裁決

**問題。** DD-CONF-10 (2) 要求 `route_tools` 是 `PlanContext` 在 `knowledge` 之後的**最後一個**欄位；§6.3 AC(1) 要求既有的 PLN、KB、APP、E2 測試「不變而通過」，§6.3 的檔表只允許修改斷言 `EV-ROUTE` 字串的既有測試。SPEC-KB 的 `tests/test_planner_kb.py::test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 斷言 `fields[-1].name == "knowledge"`，並以 `[f.name for f in fields][:-1]` 等於 11 個欄位名稱的清單固定其餘的欄位。

**裁決：這是 SPEC-CONF 的契約內部衝突，原因是本 DA 寫 §6.3 時遺漏了這個測試。**

1. 這個測試固定的是「KB-2 當時的完整欄位清單」。**任何**新增的欄位，不論放在哪裡，都會使它失敗（`[:-1]` 的比對包含全部其他欄位）；所以不能以改變 `route_tools` 的位置解決，改它的斷言是唯一的做法。
2. DD-KB-6 (1) 的要求是「在最後加一個有預設值的欄位」，目的是既有的建立方式不變、`None` 時行為不變。`route_tools` 加在 `knowledge` 之後、也有預設值 None，所以 DD-KB-6 (1) 的目的照舊成立：`knowledge` 仍在 KB-2 之前的 11 個欄位之後、預設 None，既有的建立方式與 `knowledge = None` 的行為都不變（Executor 記錄 `route_tools = None` 時的位元比對通過，待 R1 驗證）。這是後續 Spec 依 DD-KB-6 同樣的方式再加一個欄位，不是 SPEC-KB 語義的改變。
3. Executor 沒有修改範圍外的檔、也沒有為了通過而移動欄位，而是回報 BLOCKED，做法正確。

## 2. CONF-3 的 targeted correction（R1 之前）

- **可以修改的檔與位置（只此一處）**：`tests/test_planner_kb.py` 中的 `test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 的函式本體（HEAD 第 244～247 行）。同檔的其他測試、其他 KB 測試檔一律不改。
- **修改後的斷言（預期結果）**：
  - `fields[-1].name == "route_tools"` 而且 `fields[-1].default is None`；
  - `fields[-2].name == "knowledge"` 而且 `fields[-2].default is None`；
  - `[f.name for f in fields][:-2]` 等於原本的 11 個名稱：`["profile", "vocabulary", "planner", "resolve_route", "pace", "dusk", "stations", "road_events", "rule3", "request_id", "now"]`（順序不變）。
  - 函式名稱**不改**（SPEC-KB 的 AC(1) evidence 以它為名）；函式內加一行註解，寫明 `knowledge` 在 KB-2 時是最後一欄、SPEC-CONF CL-CONF-6 在其後加 `route_tools`。
- **適用的 AC 文字**：§6.3 AC(1) 依 CL-CONF-6 讀作「`route_tools` 是 None：以既有的 PLN、KB、APP、E2 測試全部不變而通過證明路徑相同，**但** `tests/test_planner_kb.py::test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 的欄位順序斷言依 CL-CONF-6 修改（`route_tools` 最後、`knowledge` 倒數第二、其餘 11 欄不變）；`EV-ROUTE` 的字串依 DD-CONF-13 (3)」。§6.3 的檔表依 CL-CONF-6 增列這一個測試函式。
- **驗證**：修改後重跑完整 pytest（在位元等於 HEAD 的 checkout，PA-APP-C1），必須全部通過；worklog 以追加的方式列出修改前後的斷言、引用本 record 與 CL-CONF-6，並把 AC(1) 的狀態依實際結果更新（不得在重跑之前寫成 PASS）。突變：把 `route_tools` 移到 `knowledge` 之前，必須使這個測試失敗。
- **R1**：在 correction 之後派工；R1 核對只有這一個函式被改、斷言如上、其他 KB 測試不變。

## 3. O-1～O-3

- **O-1（§6.0 的檔名）**：§6.0 寫 `tests/test_e2_groups.py` 的 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`；以 Grep 確認這個測試在 `tests/test_e2_runner.py`。這是本 DA 從 SPEC-ING §6.0 沿用而沒有核對的錯誤檔名；測試名稱是正確的，要求的內容（兩個 `prompts.py` 是凍結的位元組）不變。以 CL-CONF-7 (1) 更正為 `tests/test_e2_runner.py`，適用於全部 CONF Tickets（包括已建立的 Issue 中的 §6.0 文字）。**不需要 correction**；各 Ticket 的 worklog 以實際的檔名記錄即可。
- **O-2（`EV-AREA` 的 `source` 是固定字串）**：DD-CONF-11 (5) 刻意指定與 E2 相同的字串，可追溯性由 `version`（鄉鎮檔的 SHA-256）承擔。**在契約內，附條件接受**（CL-CONF-7 (2)）：這個字串只在設定的鄉鎮檔是內政部國土測繪中心 1140318 版的鄉鎮市區界線時正確；W-LIVE-2 必須使用該版本（TI-CONF-LIVE2-FILES 增列），改用其他版本的鄉鎮檔需要另一個 work item 先更新這個字串（H-3 的資料來源宣稱）。CONF-3 不需要修改。
- **O-3（兩縣市的路線得到 `R3_AREA_UNMAPPED`）**：DD-CONF-11 (5) 寫的是「由既有的提供者給 UNKNOWN……D-31 跨縣市時同樣是 UNKNOWN」，§6.3 AC(4) 要求的是「兩縣市的合成路線 → UNKNOWN（D-31）」，沒有要求專用代碼。`R3_AREA_UNMAPPED` 的固定文字「規則 3 的範圍內有路段對不到鄉鎮，或鄉鎮在預報中找不到對應的地點。」如實描述另一縣市的鄉鎮不在單一縣市的預報中的情形，結果是 UNKNOWN 而不是 PASS。**在契約內，照現狀接受**；不新增代碼（新增代碼會修改 `plan/` 的表與 SPEC-WX 的已審查產物）。

## 4. 是否改變 accepted 語義；escalation

**不改變。** CL-CONF-6 只修正 SPEC-CONF 自己的 AC 與檔表之間的衝突；DD-KB-6 (1) 的目的（有預設值、加在既有欄位之後、`None` 時行為不變）照舊成立，SPEC-KB 的 phase acceptance 不重開，它的 AC(1) evidence 以同名、依 CL-CONF-6 更新斷言的測試延續。CL-CONF-7 是更正與釐清（治理 §5.3 第 2 類）。**Escalation：沒有。** E-DA/D1 不成立：欄位的任何位置都會使原斷言失敗，只有修改斷言一種做法，證據足以裁決；E-DA/D2 不成立：本 DA 的先前決定沒有被 FA ruling 或 Reviewer finding 推翻，這是本 DA 自己的遺漏。

## 5. 給 Orchestrator 與 CONF-3 Executor 的指示

- **Orchestrator**：commit 本 record 與 `derivation-spec-conf.md` §18；以本 record 第 2 節派 CONF-3 的 targeted correction（檔：`tests/test_planner_kb.py` 的那一個函式、`docs/governance/records/worklog/issue-84.md` 的追加）；correction 結束、完整 pytest 通過之後派 R1；在 run record 記錄 CL-CONF-6、CL-CONF-7；之後建立的 CONF Issue（CONF-5、CONF-6、CONF-7）的 §6.0 文字使用 CL-CONF-7 (1) 的檔名。
- **CONF-3 Executor**：只改第 2 節列出的斷言與註解；不改 `planner/` 的實作、不改其他測試；重跑完整 pytest；worklog 追加修改前後的斷言、突變結果、完整 pytest 的實際輸出，與 O-1～O-3 的處置引用本 record。

## 6. 執行紀錄

只用 Read、Grep（都指定明確的路徑：`docs/governance/records/worklog/issue-84.md`、`tests/test_planner_kb.py`、`tests/`、`docs/governance/records/decisions/derivation-spec-kb.md`）讀取上列證據；沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；沒有執行測試或任何指令；沒有網路或 API 請求；沒有修改實作、測試、worklog 或其他人的檔（`app/mtc_app/` 中 CONF-4 未 commit 的修改沒有讀取或觸碰）；沒有派工 subagent。本 record 與 `derivation-spec-conf.md` §18 由 Orchestrator 核對後 commit。

Decision: #84 C-1 是 SPEC-CONF 的契約內部衝突（DD-CONF-10 (2) 的最後一欄與 §6.3 AC(1)「既有測試不變」，遺漏了固定完整欄位清單的 SPEC-KB 測試）——以 CL-CONF-6 補正，CONF-3 在 R1 之前以 targeted correction 只修改 `tests/test_planner_kb.py::test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 的斷言（`route_tools` 最後且預設 None、`knowledge` 倒數第二且預設 None、其餘 11 欄不變，函式名稱不改），再重跑完整 pytest；O-1 以 CL-CONF-7 (1) 把 §6.0 的檔名更正為 `tests/test_e2_runner.py`；O-2 附條件接受（W-LIVE-2 必須用 1140318 版的鄉鎮檔，CL-CONF-7 (2)）；O-3 照現狀接受；不改變 accepted 語義，SPEC-KB 的 phase acceptance 不重開；沒有 escalation。
