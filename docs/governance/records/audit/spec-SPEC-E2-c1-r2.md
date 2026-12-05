# Spec Integration Audit Record — SPEC-E2（R2 scoped closure review，cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`：§3、§4（含 §4.4 G2-\*）、§5、§6.0–§6.9、§7、§8.1 SE2-AC1～SE2-AC7、§8.2、§9–§11、§14 CL-E2-1～CL-E2-26，含 CL-E2-25（`22daf32`）與 CL-E2-26（`2448c7e`）以及所列 DA decision records）→ GitHub Issues #47–#54、#58、#59 |
| Subject BASE | `fa30069`（SIA cycle 1 R1 受審 subject，見 `docs/governance/records/audit/spec-SPEC-E2-c1-r1.md`） |
| Subject HEAD | detached HEAD `d99a1379fd930f8091bf440e0b4b92e553411372`（worktree `agsiae2r2`）；實質 SPEC-E2 修正 commit 為 E2-10（#59）之 **`598aef7`**（新增 `experiments/e2/ANALYSIS_PLAN_v3.md` 與 `tests/test_e2_analysis_plan_v3.py`） |
| Audit 種類 | **Spec Integration Audit of SPEC-E2，R2（scoped closure review），cycle 1**（治理 §4.3–§4.4、§4.7；非第二次全面 SIA） |
| Role | `primary_reviewer`（agy，Bindings m8，run record 事件 30） |
| Dispatch 參考 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 **162** |
| 日期 | 2026-11-28 |

---

## 1. Assurance：Independence 與 Model Diversity（Bindings §3.3、§5）

### (a) Context independence 四項 properties

1. **Independent context**：本次為以 `--new-project` 啟動之全新 agy conversation，未繼承 Executor、R1 或任何先前審查的對話與推理。先完整重讀 SIA R1 record（`docs/governance/records/audit/spec-SPEC-E2-c1-r1.md`）與相關契約、worklog 及 E2-10 R1 record，所有結論均由本 Reviewer 直接由磁碟檔案、`git diff`、`git log`、`git show 22daf32:`、雜湊與 FM-6 檢查、目標 pytest 與獨立突變形成；未把 Executor 摘要當作證據，未派工 subagent。
2. **Verifiable binding**：依 Bindings m8（Run 7 record 事件 30），agy 為 preferred `primary_reviewer`；本次派工記於 `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 **162**。依 Bindings §3.3 (3) 與派工說明，本次派工的 session binding 證據由派工者於本 session 返回後核對並記入 run record；**本 Reviewer 標記為 NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：所有檔案讀取、git 歷史與 diff 查核、`manifest.py` 與 `freeze_manifest` 核對、獨立來源逐字比對、前景目標 pytest 與暫存複本突變測試均在本獨立 worktree（`agsiae2r2`）內自主完成（pytest `--basetemp` 與突變暫存檔僅置於本 session 的 agy scratch 目錄）；未讀取或搜尋 worktree 以外之 repo 路徑，未存取 `data/` 或 `.env`，無網路、API、LLM 或 GitHub 呼叫，未執行 `experiments/` 腳本。
4. **Self-written record**：本 record 由本 Reviewer 自行寫入 `docs/governance/records/audit/spec-SPEC-E2-c1-r2.md`，為本 worktree 內唯一新增檔案；未修改、stage 或 commit 任何追蹤檔案。

### (b) Model diversity

- **Executor（SPEC-E2：E2-1～E2-10）**：依 Run 7 record（`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 13–131、144、151、156），E2-1～E2-9 與本次修正之 E2-10（#59，agentId `a8bfe65081e255ced`，事件 156 派工者 binding 核對）均觀測為 `claude-opus-5-5`／`high`。
- **Primary Independent Reviewer（本次 SIA R2）**：agy（Gemini 4 Neon (Medium)）；本次派工之 binding 證據由派工者於返回後依 Bindings §3.3 (3) 核對並記入 Run 7 record 事件 162 之後（本 Reviewer 標記為 NOT VERIFIED）。
- **Model diversity 結論**：因本次派工之 binding 證據尚未由派工者完成核對，本 record 記為：**no model diversity claim**。

---

## 2. R2 審查範圍與執行之檢查

本次為 **SIA R2 scoped closure review**（治理 §4.3–§4.4、§4.7；CL-E2-25 (6)、CL-E2-26 (3)），不重審 R1 已接受且未被變更觸及的範圍，聚焦三項範圍：(1) SIA-E2-01 解決情形（含 CL-E2-25 與 CL-E2-26 (a)–(c)）；(2) 自 R1 subject `fa30069` 至 `d99a137` 的變更隔離；(3) 第一階段候選除 `E2-AP-v3` 外位元不變，以及 SE2-AC1（納入 E2-10 #59）與 SE2-AC7 結案狀態。

### 2.1 執行的指令與測試結果

所有 pytest 均以 PATH 上的 `.venv` `python` 於**前景**執行，並依工具使用說明加上 `-p no:cacheprovider --basetemp=<agy scratch 目錄>`，以避免 agy sandbox 對 `.venv/tmp` 觸發 `PermissionError`：

| 檢查 | 指令／範圍 | 結果 |
| --- | --- | --- |
| 目標 pytest（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pytest_q tests/test_e2_analysis_plan_v3.py tests/test_e2_analysis_plan_v2.py tests/test_e2_manifest.py` | **806 passed in 3.60s**（exit 0） |
| 目標 pytest（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pytest_rxx tests/test_e2_analysis_plan_v3.py tests/test_e2_analysis_plan_v2.py tests/test_e2_manifest.py` | **806 passed in 2.59s**（exit 0；無 skip／xfail／XPASS） |
| xfail／skip 靜態掃描 | `Select-String -Path tests/test_e2_analysis_plan_v3.py, tests/test_e2_analysis_plan_v2.py, tests/test_e2_manifest.py -Pattern "xfail\|skipif\|pytest\.skip\|pytest\.mark\.skip"` | **0 筆命中** |
| 完整 pytest 套件 | — | **NOT RUN by Reviewer**（依派工工具說明，完整套件在 agy shell 內會停住，見 Run 6 事件 35、Run 7 事件 23；完整套件證據由派工者於 Run 7 事件 162 `pt59` 另行提供：`13533 passed`） |
| Private-data gate | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | **0 筆**（空輸出） |
| Subject 與變更清單 | `git rev-parse HEAD`；`git diff --name-only fa30069..HEAD -- src app experiments tests`；`git diff --name-only fa30069..HEAD`；`git log --oneline fa30069..HEAD` | HEAD `d99a1379fd930f8091bf440e0b4b92e553411372`；程式碼／實驗／測試區僅 6 檔（見 §3.2），其餘皆為 `docs/governance/records/` 下之紀錄 |
| 受保護路徑零變更 | `git diff --name-only fa30069..HEAD -- 'experiments/e2/*.py' experiments/e1_lite/ experiments/freeze/ src/` | **0 檔**（空輸出） |
| 雜湊、FM-6 與 `manifest.py` 核對 | 自撰腳本 `<scratch>\verify_sia_r2.py` 以 `hashlib.sha256`、`moto_copilot.contracts.freeze_manifest`、`experiments/e2/manifest.py` 獨立計算 | 全部雜湊與 FM-6 完全一致，`declared_plan_id` 與 `plan_paths('E2-AP-v3')` 通過（詳見 §3.1、§3.3） |
| 獨立來源逐字比對 | 直接以 `git show 22daf32:docs/governance/records/decisions/derivation-spec-e2.md` 與 `decision-20261127-e2-aq-answers-qda.md` 比對 `ANALYSIS_PLAN_v3.md` 的 EA-3、CL-E2-21/23/24、G2-1 改讀列與 CL-E2-25 (4) | **全部逐字完全一致**（行號與緊接順序詳見 §3.1） |
| 獨立目標突變（agy scratch 暫存複本） | 以 `runpy.run_path` 載入 `tests/test_e2_analysis_plan_v3.py` 的 10 個 `check_*`，植入 7 項突變：`M1_drop_cl24_after_ea3`、`M2_blank_between_ea3_and_cl21`、`M3_bare_every_route_error_stop`、`M4_bare_every_catalog_mismatch_stop`、`M5_g2_1_back_to_e2_8`、`M6_second_plan_id`、`M7_extra_decision_date` | 基線追蹤檔 **0 違反**；**7／7 項突變全數被攔截** |

---

## 3. 三項 R2 範圍逐項驗證結論

### 3.1 範圍 (1)：`SIA-E2-01` 解決情形（CL-E2-25、CL-E2-26）

- **計畫與 CL-E2-2～CL-E2-26 一致**：
  - `experiments/e2/ANALYSIS_PLAN_v3.md`（298 行；raw 與規則 T SHA-256 皆為 `c5d7e396c0537452ca313470d7947870a402ad2f4918cb0771b0c94cfe28e608`）以 `22daf32` 為來源轉寫 CL-E2-2～CL-E2-25，並經 `tests/test_e2_analysis_plan_v3.py`（280 passed）與本 Reviewer 獨立核對確認無缺漏或差異。
  - **CL-E2-26 (1)**（日期例外）：`2026-11-27` 僅出現於四處必要逐字段落（`CL-E2-15 (1)` `:57`、`CL-E2-18` `:164`、`RT-D1` `:183`、G2-5～G2-14 改讀列 `:282`），突變 `M7_extra_decision_date` 確認其他位置出現會失敗。
  - **CL-E2-26 (2)**（`CL-E2-25 (1)` 重述）：`ANALYSIS_PLAN_v3.md:10` 於檔首「與 `E2-AP-v2` 的關係」完整重述 `CL-E2-25 (1)`（新版本、不修改 v2、新檔路徑、v1 與 v2 保留位元不變），避免第二個 `plan_id:` 違反 EM-4。
- **第 62 行矛盾依 CL-E2-26 (3) (a)–(c) 消除**：
  - **EA-3 段落**：`experiments/e2/ANALYSIS_PLAN_v3.md:65`（EA-3 原文）之後緊接 `:66` `CL-E2-21`、`:67` `CL-E2-23`、`:68` `CL-E2-24`：
    - (a) 原句之後的緊鄰項目即為其改讀（`CL-E2-21`、`CL-E2-23`、`CL-E2-24`）；
    - (b) 三段皆為 `22daf32` `derivation-spec-e2.md` 之完整逐字原文（獨立比對 `exact_match=True`）；
    - (c) 原句與改讀之間無任何空行或其他文字（`:65` → `:66` → `:67` → `:68` 連續四行；突變 `M1`、`M2` 確認刪除任一段或插入空行皆立即失敗）。此外第 0 節 `:30` 亦明載 EA-3 改讀規則。
  - **無全稱停止句**：全文無任何一句宣稱「所有路線錯誤」或「所有 `catalog_version` 不符」皆停止；`check_stop_wording` 與 `check_route_stop_clauses` 確認全文關於路線／目錄版本的停止子句僅限封閉清單的 5 句且無全稱量詞，突變 `M3`、`M4` 確認新增任何此類句子會被攔截。
- **G2-1 改讀為 E2-1～E2-10（含 E2-9、E2-10）**：
  - `experiments/e2/ANALYSIS_PLAN_v3.md:280` 保留改讀表 G2-1 原列（表止於 `:286`），緊接表後指向句（`:288`）與表後第一段轉寫 `CL-E2-25 (4)`（`:290`：「第一階段的前提是 E2-1～**E2-10** 結案（含 CL-E2-24 的 E2-9 與本條的 E2-10）」），與 `22daf32` 原文逐字一致，符合 CL-E2-26 (3) (a)–(c)；第 0 節 `:31` 亦明載改讀。突變 `M5` 確認改回 `E2-8` 會被攔截。
- **第一階段候選計畫為 `E2-AP-v3` 且 `manifest.py` 接受**：
  - `plan_id:` 全文恰出現 1 次（`:3` `- \`plan_id: E2-AP-v3\``；突變 `M6` 確認多出一次會失敗）；
  - `experiments/e2/manifest.py`：`declared_plan_id(v3_bytes)` 回傳 `'E2-AP-v3'`，`plan_paths('E2-AP-v3')` 回傳 `('experiments/e2/ANALYSIS_PLAN.md', 'experiments/e2/ANALYSIS_PLAN_v3.md')`；
  - 第一階段與第二階段指向皆已更新為 `E2-AP-v3`（`:10, 31, 192, 234`）。

### 3.2 範圍 (2)：變更隔離（`fa30069..d99a137`）

`git diff --name-only fa30069..HEAD -- src app experiments tests` 僅列出下列 **6 個檔案**，逐檔以 `git log --oneline fa30069..HEAD -- <path>` 與 `git show --name-only` 驗證歸屬：

| 檔案 | 所屬 Commit | 歸屬 work item 與驗證 |
| --- | --- | --- |
| `experiments/e2/ANALYSIS_PLAN_v3.md` | `598aef7` | **SPEC-E2 / E2-10（#59）**：本次 SIA-E2-01 修正，已通過 R1（`issue-59-c1-r1.md`，PASS） |
| `tests/test_e2_analysis_plan_v3.py` | `598aef7` | **SPEC-E2 / E2-10（#59）**：對應測試，已通過 R1（`issue-59-c1-r1.md`，PASS） |
| `experiments/cwa_probe/probe.py` | `e3be46e` | **SPEC-SRC / SRC-2（#56 cycle 2）**：已審於 `issue-56-c2-r2.md`（PASS）；commit `e3be46e` 未觸及任何 SPEC-E2 檔案 |
| `tests/test_cwa_probe.py` | `e3be46e` | **SPEC-SRC / SRC-2（#56 cycle 2）**：同上，未觸及任何 SPEC-E2 檔案 |
| `experiments/cwa_probe/results/probe-20261128.json` | `48029f7` | **SPEC-SRC / W-SRC-PROBE**：第一次探測摘要；commit `48029f7` 僅含此檔與 `20261128-src-probe.md`，未觸及任何 SPEC-E2 檔案 |
| `experiments/cwa_probe/results/probe-20261128-2.json` | `78e14b3` | **SPEC-SRC / W-SRC-PROBE**：第二次探測摘要；commit `78e14b3` 僅含此檔與 `20261128-src-probe.md`，未觸及任何 SPEC-E2 檔案 |

`git diff --name-only fa30069..HEAD` 其餘 12 個檔案全數位於 `docs/governance/records/`（audit、decisions、run、worklog 紀錄）。變更隔離完全成立。

### 3.3 範圍 (3)：第一階段候選不變與 SE2-AC 結案狀態

- **兩份 `prompts.py` 位元不變**（raw ＝規則 T SHA-256）：
  - `experiments/e2/prompts.py`：`d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`（與 R1 一致）
  - `src/moto_copilot/planner/llm/prompts.py`：`de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`（與 R1 一致）
- **既有計畫、程式與 E1 凍結位元不變**：
  - `experiments/e2/ANALYSIS_PLAN.md`（v1）：`aa5f6d20152c38cb6090368359561dc6067ff90b7a1e309fee138a8109040f7a`
  - `experiments/e2/ANALYSIS_PLAN_v2.md`（v2）：`14dd77ae8721bf71f8a367fdfefaa6c8c46352531f0467bc24103a46e922f302`
  - `experiments/e2/*.py` 與 `src/` 自 `fa30069` 起 0 變更（EF-6 不變）。
  - `FM-20261120-01.json`（`5fe7160c…829c`）：`manifest_violations` 為 `[]`；`code_fingerprint` 16／16 檔與 FM-6 完全相同；`E1-AP-v1`（`1465dbee…79cf`）與清單相符。
- **Spec-level AC 更新**：
  - **SE2-AC1**（E2-1～E2-10 依 orch-default §7 結案）：**Covered**（新增 E2-10 #59：`docs/governance/records/audit/issue-59-c1-r1.md` `Verdict: PASS`，Run 7 record §8.1 事件 162 記載 P1–P9 成立）。
  - **SE2-AC7**（用語與誠信；分析計畫與 SPEC-E2 一致）：**Covered**（`SIA-E2-01` 已以 `E2-AP-v3` 解決）。
  - **SE2-AC2～SE2-AC6** 及 SPEC-E2 §8.2 NOT COVERED 清單維持 R1 結論不變（變更未觸及）。

---

## 4. Findings 處置與新發現

- **`SIA-E2-01`（R1 High／BLOCKING）**：**CLOSED**。已由 DA 裁決（CL-E2-25、CL-E2-26）及 E2-10（#59，commit `598aef7`）產出之 `experiments/e2/ANALYSIS_PLAN_v3.md`（`E2-AP-v3`）與 `tests/test_e2_analysis_plan_v3.py` 完整解決，且未引入回歸或越界變更。
- **新增 findings**：**無 blocking finding；無 non-blocking finding。**

---

## 5. NOT VERIFIED／NOT RUN 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 SIA R2 派工（事件 162）之 agy session binding 證據 | 依 Bindings §3.3 (3) 由派工者於本 session 返回後核對外部 log 與 stream-json 並記入 Run 7 record | Orchestrator（派工者） |
| 完整 repo `python -m pytest -q` 套件於 `d99a137` 之執行結果 | 依派工工具說明，完整套件在 agy sandbox 內會停住（Run 6 事件 35、Run 7 事件 23）；本 Reviewer 僅於前景執行目標 3 個測試檔（806 passed）。派工者於 Run 7 事件 162（`pt59`）已另提供完整套件 `13533 passed` | Orchestrator（派工者） |
| 私有騎乘資料、保留行程、真實路線、真實預報、真實 API／Pilot 行為與第二階段真實凍結（SPEC-E2 §8.2） | 本 worktree 無 `data/` 與 `.env`，且禁止讀取私有資料與連網；屬 §8.2 與 §4.4 BLOCKED 項目，本 SIA 不記為已涵蓋 | acceptor（及後續 DA derivation） |

Verdict: PASS
