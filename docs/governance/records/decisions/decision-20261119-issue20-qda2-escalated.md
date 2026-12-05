# Decision record — #20 的 Q-DA-20-2（E-DA escalated）：AP-7「依建構方式最多兩趟不成立」在 `loo_rule` 與 `default` 兩個分支的適用限制，以及 #20、#23 的說明責任（CL-E1-9、CL-E1-10）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue20-qda2-escalated`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工）。**本次派工是 E-DA 的 escalated mapping**（Bindings 第 3.2 節：Fable 5.2／`xhigh`），trigger 是 `E-DA/D2`，由前一位 DA 在 `decision-20261119-issue20-qda.md` 第 2.1 節提出；fresh context，沒有繼承該 DA 的對話。實際的 (model, effort) 由派工者依 Bindings 第 3.6 節核對並記入 run record，本 record 不自述 binding。Escalation 不改變 authority（治理 §2.5 規則 3）：本 record 行使的仍是 Design Authority 的權限 |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`（run record 第 6 節事件 23、24 的後續）。範圍只有 **Q-DA-20-2**（R1 record `audit/issue-20-c1-r1.md` 第 5 節的 routing signal；治理 §4.2）。Q-DA-20-1 已由 CL-E1-8 裁決，本 record 不重新裁決 |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）。本 record 的裁決是 clarifications **CL-E1-9**、**CL-E1-10**（治理 §5.3 第 2 類），同日追加到該檔第 13 節；既有文字沒有改動 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `706a598bf7bfcf7eeb5af23335a78a68b533a945`；#20 cycle 1 的受審 subject `36adce4`（實作 commit `9512c28`）；`git diff --stat 9512c28 HEAD -- src experiments tests` 為空；寫作前 `git status --short` 為空 |
| 依據的條文 | 治理 §1.2、§2.1、§2.4、§2.5、§3.4、§3.6、§4.2、§4.7、§5.3；Bindings m3 第 2.4、2.5（SA-1）、2.6（RB-7）、3.2（E-DA）、5、7 節；OC-1 §2.1 第 5 項、§2.3、§3.1（AB-4、AB-10、AB-11）、§4.1、§4.2、§8；`derivation-spec-e1.md` AP-1、AP-4、AP-7、AP-9、AP-10、AP-12、AP-13、DD-E1-2、DD-E1-5、FM-3、FM-8、IS-4、第 6.0、6.1、6.4、6.7 節、第 8.1 節 SE1-AC4／SE1-AC5、第 13 節；`derivation-spec-b1.md` CL-B1-4 第 6、7 項、CL-B1-5；`decision-20261117-high-risk-categories.md` 第 3.3、5 節（H-3）；`DESIGN.md` §5 契約 3（`margin_coeff`、`margin_basis`、不變條件 5、6）、§6.1（餘裕係數的規則、餘裕係數隨配速表一起重建、用語限制）、§6.2（指標、分析計畫、H1 之後的兩段） |

## 0. 結論摘要

| 項目 | 結論 |
| --- | --- |
| AP-7 這一句的前提 | 研究用配速表表頭的 `margin_basis` 是 `loo_rule`，而且被計數的留一趟就是該表自己的留一趟。AP-7 的原文沒有寫出第一個前提 |
| `loo_rule` 分支 | 「`margin_coeff` 由同一批留一趟殘差算出」成立；「不是獨立的檢查」成立。**「最多兩趟不成立」是 §6.1 規則的選取條件，不是對 AP-7 計數的保證**：殘差剛好落在係數上的行程可以使不成立的趟數超過 2（第 3.2 節） |
| `default` 分支 | 「由殘差算出」**不成立**；計數不是依建構方式得到的，**不成立的趟數沒有任何上限**。計數只作描述，也不得寫成獨立的檢查（第 3.3 節） |
| 修正後的 AP-7 陳述 | **CL-E1-9**（第 3.4 節）：標記與說明依表頭的 `margin_basis` 區分；AP-7 的既有文字不改 |
| **#20 是否需要修改** | **需要**。要求 R-20-4～R-20-9（第 4 節）；與 R1-20-01、R-20-1～R-20-3 同屬一次 targeted correction；可以修改的檔案是 `experiments/e1_lite/metrics.py`、`tests/test_e1_metrics.py`、`docs/governance/records/worklog/issue-20.md` |
| #20 的 targeted correction 是否 implementation-ready | 是：R1-20-01（R1 record）、R-20-1～R-20-3（`decision-20261119-issue20-qda.md`）、R-20-4～R-20-9（本 record）都已寫定，沒有留給 Executor 的語義選擇 |
| #23 | R-23-8～R-23-11（第 5 節） |
| `E1-AP-v1`（#17，已結案） | **不需要新版本**（**CL-E1-10**，第 6 節）。計畫檔與 `tests/test_e1_analysis_plan.py` 不修改，#17 不重開 |
| SPEC-E1 SIA | 第 7 節 |
| accepted 語義；boundary；acceptor；escalation | 不改變 accepted 語義；在 OC-1 boundary 內；不需要 acceptor；沒有進一步的 escalation（第 9 節） |

## 1. 問題

SPEC-E1 的 AP-7 寫：「配速行程的留一趟殘差就是 `margin_coeff` 的計算依據，所以這個計數**依建構方式最多兩趟不成立，不是獨立的檢查**，報告必須寫明」。這一句已轉寫進 `E1-AP-v1`，AP-12 要求報告寫明「AP-7 的標示」，第 6.4 節範圍 (d) 要求 E1-4 讓「配速行程的結果帶『依建構方式』的標記」。

#20 的 R1（Codex）以合成證據指出：`DESIGN.md` §6.1 在計入的折少於 8 時用預設的 0.20，「不是由資料得出的」；這時 AP-7 的兩個主張都不成立，而 #20 的說明文字仍然寫「由留一趟殘差導出」（R1-20-02，H-3）。前一位 DA 另外記下：即使在 `loo_rule` 分支，捨入也可能使 3 趟不成立。他判定這是對自己先前決定的證據爭議（`E-DA/D2`），沒有裁決。

要裁決的是：

1. AP-7 這一句在兩個分支各自的正確限制，以及修正後的陳述。
2. #20 的說明文字、計數輸出與介面的具體要求（R1-20-02 的 required fix）。
3. #23 的報告說明責任；`E1-AP-v1` 是否需要新版本；SIA 需要的證據。
4. 是否改變 accepted 語義、是否在 OC-1 boundary 內、是否需要 acceptor。

約束（R1 record 與派工內容）：不改變 `pace` 的餘裕算法；不新增任何保證。

## 2. 讀過的證據、自行核對的事實與探測

Executor、Reviewer 與前一位 DA 的結論都當成待驗證主張；下列事實由本 DA 讀原始檔或以探測取得。

**讀過。**
- Bindings m3 全文；`.claude/agents/gov-design-authority.md`；治理本文 §1.1～§1.5、§2.1、§2.4、§2.5、§3.3～§3.6、§4.2、§4.3、§4.7、§5.1～§5.3。
- `decision-20261119-issue20-qda.md` 全文；`audit/issue-20-c1-r1.md` 全文；worklog `issue-20.md` 全文；`derivation-spec-e1.md` 全文（含第 13 節）；`decision-20261119-issue18-qda1-escalated.md` 全文（格式）；OC-1 全文；`decision-20261117-high-risk-categories.md` 第 3.3～5 節；`derivation-spec-b1.md` 的 CL-B1-4、CL-B1-5；run record 第 5 節與第 6 節事件 1～24。
- `DESIGN.md` §5 契約 3 全部、§6.1 全部、§6.2 全部；`docs/spec/` 中餘裕係數的段落（SPEC-001 5.4／5.5 的兩列與 S32；SPEC-RESOLUTION-001 第 1.2、1.4 節與 SB2-T9；以搜尋定位後閱讀命中的行）。
- `src/moto_copilot/pace/table.py` 全文、`pace/__init__.py`；`contracts/validate.py` 中不變條件 6 的檢查與常數、`contracts/__init__.py`；`experiments/e1_lite/metrics.py` 全文；`experiments/e1_lite/ANALYSIS_PLAN.md` 全文；`tests/test_e1_metrics.py` 第 1～150、600～803 行；`tests/test_e1_analysis_plan.py` 中 AP-7 的兩行；`experiments/cr01_checks/data_sb2_stop_allowance.py` 的 `margin`（第 130～135 行，只讀原始碼，沒有執行）；`docs/conventions/git-commit-rules.md`。

搜尋都指定明確的路徑（`DESIGN.md`、`docs/spec`、`docs/governance/records`、`src`、`tests/test_e1_metrics.py`、`tests/test_e1_analysis_plan.py`），沒有從 repo root 搜尋。

**事實。**

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | `pace.margin_from_residuals`：殘差少於 8 個時回傳 `(0.20, "default")`，不看殘差的值。否則取第三大的殘差 r₃，`margin_coeff = max(0.05, ceil(max(r₃, 0) ÷ 0.05 − 1e-9) × 0.05)`，取到小數兩位，`margin_basis = loo_rule`。進位之前先減去 1e-9：以 0.05 為單位，相當於殘差的 5×10⁻¹¹ | `pace/table.py:34`～`:39`、`:178`～`:190`；CL-B1-4 第 7 項（「浮點誤差的處理與參考實作相同」）；參考實作 `data_sb2_stop_allowance.py:132` 有同一個 `- 1e-9` |
| F-2 | 配速表表頭的 `margin_coeff` 由 `loo_folds(rows, trip_ids, min_segments)` 中計入的折的 r 算出：與配速、停等比例同一批列、同一批行程、同一個 `min_segments` | `pace/table.py:211`～`:212`；`DESIGN.md` 第 595 行；契約 3 不變條件 5 |
| F-3 | `DESIGN.md` 的已接受語義：計入的折少於 8 時用預設的 0.20，「介面要說明這是預設值，不是由資料得出的」；「它是描述性的設定值，沒有覆蓋率的保證」；「資料算出來的值也可能剛好是 0.20，所以餘裕係數是不是預設值另以表頭的 `margin_basis` 標示」。`margin_basis` 是否正確與不變條件 5 都由產生者的測試檢查，不由契約驗證程式檢查 | `DESIGN.md` 第 473～474、493～494、593、595 行 |
| F-4 | §6.2 的指標：「騎乘時間誤差另報告『實際騎乘時間 ≤ 預測 × (1 + `margin_coeff`)』的趟數，只作描述」。§6.2 另寫：配速行程上的數字不是事前預測，「不把配速行程的留一趟結果稱為獨立驗證」 | `DESIGN.md` 第 601、658、665 行 |
| F-5 | #20 的受審 subject：`AP7_NOTE_PACE` 無條件寫「係數由同一批配速行程的留一趟殘差導出」；`conservative_count(comparison, *, margin_coeff)` 不取得 `margin_basis`，標記與說明只依資料集決定。計數式是 `actual_ride_s <= m1_ride_s * (1 + margin_coeff)`，只算 compared 的行程的「全部」組 | `metrics.py:68`～`:70`、`:358`～`:372` |
| F-6 | E1-4 的 compared 行程就是 `pace.loo_folds` 計入的折（不一致時拋出 `RuntimeError`），騎乘殘差與 `loo_folds` 的 r 用同一個算式 | `metrics.py:116`～`:117`、`:210`～`:211`；§6.4 AC(2)；探測 P-4（差為 0.0） |
| F-7 | 凍結清單記錄 `margin_coeff`、`margin_basis`、`min_segments`，FM-8 第 (3) 項核對它們與表頭相同；E1-6、E1-7 只使用 `verify_freeze` 回傳的表頭與列。研究用配速表由 E1-3 以 `create_pace_table(kind="research", …, min_segments=30)` 自同一批列建立 | FM-3、FM-8、CL-E1-4、DD-E1-5；`contracts/freeze_manifest.py:86`～`:87` |
| F-8 | `E1-AP-v1` 的 AP-7 一段與第 5 節第二項含這一句；`tests/test_e1_analysis_plan.py:182` 以「依建構方式最多兩趟不成立，不是獨立的檢查」核對 E1-1 AC(1)。計畫的第 0 節寫明它是 SPEC-E1 的轉寫，每一項的性質與依據見 SPEC-E1 同一 ID。目前沒有任何真實的凍結清單（W-E1-FREEZE 是 BLOCKED），沒有任何保留行程被讀取 | `ANALYSIS_PLAN.md` 第 12、60、143 行；run record 第 5 節 |
| F-9 | `margin_from_residuals` 由 `moto_copilot.pace` 匯出；門檻 8、「最多兩趟」與捨入保護是 `pace/table.py` 的模組常數，沒有匯出 | `pace/__init__.py`；`pace/table.py:35`～`:39` |
| F-10 | 產品介面在 `default` 時的固定說明已寫定：「保守估計用的是預設的餘裕係數 0.20：可以用來估計餘裕的行程不到 8 趟，這個值不是由你的騎乘資料得出的。」 | SPEC-001 5.5（第 658 行） |
| F-11 | 真實資料會落在哪一個分支：**NOT VERIFIED**（需要 RB-7 的授權，required authority = acceptor）。`DESIGN.md` §6.1 試算中的「計入的折數 ≥14」是模擬 `ingest` 修正的預覽，不是研究用配速表的值（SPEC-E1 第 5 節），不能用來推定分支。E1 Lite 的任何數字都是 **NOT RUN** | `DESIGN.md` 第 618 行；SPEC-E1 第 5 節 |

**探測（SYNTHETIC — not an E1 Lite result）。** 以 `.venv/Scripts/python.exe -B -X utf8 -`（stdin）在主 checkout 執行，Python 3.11.2，`PYTHONPATH=src`；只用捏造的殘差與合成的列；`socket.socket` 換成拒絕函式；沒有寫出任何檔案，沒有讀 `data/`。`metrics.py` 只以 `importlib` 載入模組、呼叫純函式，沒有執行任何腳本入口；載入之後 `builtins.open` 與 `Path.open` 換成一律失敗的函式。共三次，都是 exit 0。下表的數字只用來證明性質存在或不存在，沒有任何成效上的意義。

| # | 探測 | 結果 |
| --- | --- | --- |
| P-1 | `margin_from_residuals` 的兩個分支 | 5 個、7 個、0 個殘差都回傳 `(0.2, "default")`，殘差再大也一樣（5 個都是 9.0 時 5 個全部大於係數）。8 個殘差、r₃＝0.10：`(0.1, "loo_rule")`，2 個大於係數。r₃＝0.10＋4×10⁻¹¹：仍是 0.1，**3 個**大於係數。r₃＝0.10＋5.1×10⁻¹¹：係數變成 0.15。r₃ 是 0.15 的下一個浮點數：係數 0.15，3 個大於係數。兩個大的殘差加上 6 個 0.10＋4×10⁻¹¹：係數 0.1，**8 個全部**大於係數。r₃ 為負：係數 0.05（下限），2 個大於係數 |
| P-2 | 200,000 組合成殘差（每組 8～16 個；一半均勻分布，一半刻意放在 0.05 的倍數附近） | 大於係數的殘差在某些組超過 2 個（最多 7 個；這是刻意把殘差放在界線上的結果，出現的比例沒有意義）。大於「係數＋10⁻¹⁰」的殘差在每一組都不超過 2 個。r₃ − 係數的最大值是 4.9×10⁻¹¹ |
| P-3 | 兩種寫法在界線上是否相同：`r <= c`（r＝實際 ÷ 預測 − 1）與 `實際 <= 預測 × (1 + c)`，400,000 組刻意放在界線上下一個浮點單位的值 | 兩種寫法在一部分的值上結果不同。它們在數學上等價，在浮點的界線上不等價 |
| P-4 | 受審 subject 的 `loo_comparison`＋`conservative_count`，研究表由 `build_pace_table` 建立（合成列通過契約 1，表通過契約 3） | (a) 16 趟、`min_segments = 30`、5 折計入：表頭 `(0.2, default)`；5 趟中 0 趟成立；輸出 `by_construction = True`，說明仍寫「由留一趟殘差導出」（重現 R1 的 P6）。(b) 10 趟 × 40 段、`min_segments = 30`、10 折計入：表頭 `(0.15, loo_rule)`；2 趟不成立；以 E1-4 的殘差呼叫 `margin_from_residuals` 得到同一組 `(0.15, loo_rule)`。(c) 同一批資料只取 7 趟：表頭 `(0.2, default)`，7 趟都成立。三者 E1-4 的殘差與 `loo_folds` 的 r 的最大差都是 0.0 |
| P-5 | 手寫的 comparison（預測都是 100.0）＋由 `margin_from_residuals` 得到的係數，交給受審 subject 的 `conservative_count` | 實際＝150、140、110.000000004、100×5：係數 `(0.1, loo_rule)`，**3 趟不成立**。實際＝150、140、110、100×5：`r > 係數` 的有 3 個，但 E1-4 的計數式只有 2 趟不成立（P-3 的差異）。實際＝150、140、110.000000004×6：**8 趟全部不成立**。7 趟、殘差都大於 0.2：`(0.2, default)`，7 趟全部不成立。另：`margin_from_residuals([0.0] × n)` 在 n＝7 是 `default`、n＝8 是 `loo_rule`；`margin_from_residuals([0.5, 0.4, 0.18, 0, 0, 0, 0, 0])` 是 `(0.2, "loo_rule")`，資料算出的值可以剛好是 0.20 |

另執行 `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -rxXs`：`3200 passed`，exit 0（HEAD `706a598`，寫本 record 之前）。

## 3. 裁決（CL-E1-9）

### 3.1 AP-7 這一句的兩個主張與兩個前提

AP-7 的這一句有兩個主張：

- **來源**：配速行程的留一趟殘差是 `margin_coeff` 的計算依據。
- **後果**：所以這個計數依建構方式最多兩趟不成立，不是獨立的檢查。

兩者都依賴兩個前提：

- **前提 A**：凍結的研究用配速表表頭的 `margin_basis` 是 `loo_rule`。
- **前提 B**：被計數的留一趟就是該表自己的留一趟——同一批列、表頭的 `trip_ids`、表頭的 `min_segments`。

前提 B 在 E1 的正式流程中由 AP-1、AP-4、DD-E1-5 與 FM-8 成立（F-2、F-7）。前提 A 取決於凍結的表，AP-7 的原文沒有寫出來。`DESIGN.md` §6.1 與契約 3 明定 `default` 的係數「不是由資料得出的」（F-3），所以與已接受的 `DESIGN.md` 一致的讀法只有一種：這一句只在前提 A 成立時適用。CL-E1-9 把這個讀法寫下來。

### 3.2 `loo_rule` 分支

**來源成立。** `margin_coeff` 是依 §6.1 的規則，由同一批計入的折的殘差算出的（F-1、F-2、P-4 (b)）。

**「不是獨立的檢查」成立。** 係數是由這些殘差定出來的；再拿同一批殘差去數有幾趟落在係數內，數出來的結果由規則決定。

**「最多兩趟不成立」是規則的選取條件，不是對計數的保證。** §6.1 的規則是「取 0.05 的倍數中最小的一個，使得除了最多兩趟之外都成立」。已 phase-accepted 的操作定義（CL-B1-4 第 7 項；F-1）在進位時帶有捨入保護，AP-7 的計數式又與 `pace` 的殘差寫法不同，所以在界線上有三種情形會使不成立的趟數不是「最多兩趟」所描述的樣子：

1. **捨入保護。** 第三大的殘差可以比係數大，差距不超過 5×10⁻¹¹（另加浮點誤差）。這時第三大的那一趟也不成立（P-1、P-5：3 趟）。
2. **並列。** 殘差與第三大的相同、或同樣落在係數上方這個範圍內的折，全部不成立（P-1、P-5：8 趟全部）。
3. **兩種寫法。** AP-7 數的是「實際 ≤ 預測 ×（1＋係數）」，`pace` 算的是 r＝實際 ÷ 預測 − 1。殘差剛好在係數上的行程，在兩種寫法下可能落在不同的一邊（P-3、P-5 第二例）。

反過來說，殘差明顯大於係數的折最多兩個（P-2）；會使趟數超過 2 的，只有殘差落在係數上、差距在捨入保護與浮點誤差之內的行程。這是對既有實作的描述，寫在這裡是為了說明限制的範圍，**不是本 record 新增的保證**：程式、報告與文件都不得把它（或任何帶數值的界線）寫成對 AP-7 計數的保證。

所以 `loo_rule` 分支的正確陳述是：計數是依建構方式得到的，不是獨立的檢查；規則的選取條件是「除了最多兩趟之外都成立」；殘差剛好落在係數上的行程可能算在任一邊，不成立的趟數因此沒有「最多兩趟」的保證。報告列實際的趟數。

### 3.3 `default` 分支

**來源不成立。** 計入的折少於 8，係數是預設的 0.20，不是由這些殘差或任何資料得出的（F-1、F-3）。

**「依建構方式」與「最多兩趟」都不成立。** 計數與係數之間沒有建構上的關係。被比較的行程少於 8 趟，其中不成立的可以是 0 趟到全部（P-1、P-4 (a)(c)、P-5）。

**計數仍然只作描述，也不得寫成獨立的檢查。** AP-7 原本給「不是獨立的檢查」的理由（係數由這些殘差導出）在這個分支不適用，但結論不能因此反過來：

- §6.2 已寫定配速行程上的數字是開發數字，不是事前預測，「不把配速行程的留一趟結果稱為獨立驗證」（F-4；AP-10 的同一段說明）。理由是停等寬放與 `ingest` 的修正都以這批行程為依據，與餘裕係數怎麼定無關，所以在這個分支同樣適用。
- §6.1 寫定餘裕係數是「描述性的設定值，沒有覆蓋率的保證」。

所以 `default` 分支的正確陳述是：係數是預設值，不是由資料得出的；計數不是依建構方式得到的，不成立的趟數沒有上限；只作描述，不是獨立的檢查，也不是對係數的任何佐證。

### 3.4 修正後的 AP-7 陳述（CL-E1-9）

AP-7 的既有文字不改。自本 record 起，AP-7 的那一句、AP-12 的「AP-7 的標示」與第 6.4 節範圍 (d) 的「配速行程的結果帶『依建構方式』的標記」依下表讀；與既有文字衝突時以本表為準。

| 資料集 × `margin_basis` | 「依建構方式」的標記 | 說明必須寫明 | 說明不得寫 |
| --- | --- | --- | --- |
| 配速行程 × `loo_rule` | **有** | (1) 係數取自研究用配速表，`margin_basis` 是 `loo_rule`：由同一批配速行程的留一趟殘差依規則算出。(2) 這個計數因此是規則的結果，不是獨立的檢查。(3) 規則的選取條件是除了最多兩趟之外都成立；殘差剛好落在係數上的行程可能算在任一邊，不成立的趟數沒有「最多兩趟」的保證。(4) 只作描述；不是百分位數，沒有覆蓋率的保證 | 把「最多兩趟」寫成這個計數的性質或保證；任何帶數值的容許誤差 |
| 配速行程 × `default` | **沒有** | (1) `margin_basis` 是 `default`：計入的折少於 8，係數是預設值，不是由這些殘差或任何資料算出的。(2) 這個計數不是依建構方式得到的，不成立的趟數沒有上限。(3) 只作描述，不是獨立的檢查（配速行程的數字是開發數字）。(4) 不是百分位數，沒有覆蓋率的保證 | 「由殘差導出」「依建構方式」的肯定句；任何趟數上限；把計數寫成對係數的檢查或佐證 |
| 保留行程（兩種 `margin_basis`） | **沒有** | 只作描述；不是百分位數，沒有覆蓋率的保證（AP-7 原文，不變）。輸出帶 `margin_basis` | 「依建構方式」的標示；覆蓋率、P90 或任何百分位數的稱呼（AP-7 原文，不變） |

其他規則：

1. **分支只依表頭的 `margin_basis` 判定**（FM-3 記錄、FM-8 第 (3) 項綁定）。不由 `margin_coeff` 的值推斷——資料算出的值可以剛好是 0.20（F-3、P-5）——也不由趟數或資料集推斷。趟數只用來核對一致（R-20-6）。
2. **計數式不變**：「實際 ≤ M1 騎乘預測 ×（1＋`margin_coeff`）」，只算 compared 的行程的「全部」組；AP-9 不變。每個資料集一個計數，不分熟悉度層（AP-7 原文與 E1-4 現有的介面都是這樣；本 record 沒有新增分層）。
3. **不成立超過 2 趟不是錯誤**，照實列出。
4. 「不稱為覆蓋率、P90 或任何百分位數」不變。
5. `pace` 的餘裕算法、門檻 8、捨入保護都不變；本 record 不要求修改 `src/moto_copilot/pace/` 的任何內容（含它的說明文字）。

### 3.5 沒有採用的做法

| 做法 | 不採用的理由 |
| --- | --- |
| 拿掉「依建構方式」的標示，兩個分支都只寫「描述性」 | `loo_rule` 時係數確實由同一批殘差算出；不揭露這一點，讀者可能把「大多數行程成立」讀成係數的佐證。AP-12 要求寫明標示，H-3 要求來源陳述與事實相符 |
| 在 `loo_rule` 分支維持「最多兩趟」為保證，並在程式中強制（超過 2 趟就報錯，或把界線上的行程算成成立） | 界線上的合法資料會被拒絕，或計數式被改掉。§6.2 寫定的計數式是「實際 ≤ 預測 ×（1＋`margin_coeff`）」；R1 明確排除「自行補一個最多兩趟保證」 |
| 讓 E1-4 改用容許誤差比較（r ≤ 係數＋ε），使「最多兩趟」成立 | 同上：改變已寫定的計數式，並引入一個沒有來源的 ε |
| 修改 `pace` 的捨入保護或門檻 8 | 屬 SPEC-B1（已 phase-accepted）與 §6.1 已核准的規則；本題的約束明文排除 |
| 由 `margin_coeff == 0.20` 推斷 `default` | 資料算出的值可以剛好是 0.20，這正是 `margin_basis` 存在的理由（F-3） |
| 由 E1-4 在執行時重算係數並與表頭比對，不符就報錯 | 那是契約 3 不變條件 5，由產生者的測試承擔（F-3）。§6.4 AC(2) 對殘差容許 10⁻⁹，比捨入保護（5×10⁻¹¹）寬，執行時的比對在界線上可能誤拒合法的輸入。改以測試證據呈現這個關係（R-20-8 (b)） |
| 發布 `E1-AP-v2` | 第 6 節 |

兩種以上合理設計的後果實質不同、而現有證據無法裁決的情形不存在：分支的事實由 `DESIGN.md` 與既有程式決定（F-1～F-3），每一種未採用的做法都與已接受的文字或派工的約束衝突。

## 4. #20 需要修改：要求

**#20 需要修改。** 受審 subject 的標記與說明只依資料集決定，沒有取得 `margin_basis`（F-5）；在 `default` 的研究表上輸出 `by_construction = True` 與「由留一趟殘差導出」（P-4 (a)）。

可以修改的檔案：`experiments/e1_lite/metrics.py`、`tests/test_e1_metrics.py`、`docs/governance/records/worklog/issue-20.md`。

不得修改：`src/moto_copilot/pace/`、`src/moto_copilot/contracts/`、`experiments/e1_lite/ANALYSIS_PLAN.md`、`tests/test_e1_analysis_plan.py`、其他既有測試、`DESIGN.md`、`docs/spec/`、其他 records。

下列要求與 R1-20-01（R1 record 第 4 節）、R-20-1～R-20-3（`decision-20261119-issue20-qda.md` 第 1.4 節）在同一次 targeted correction 中完成。

- **R-20-4（輸入）。**
  - AP-7 的計數函式（現名 `conservative_count`）同時取得 `margin_coeff` 與 `margin_basis`，兩者取自同一份研究用配速表的表頭。兩者都沒有預設值。
  - 不由 `margin_coeff` 的值、趟數或資料集推斷 `margin_basis`。
  - `margin_basis` 的值不是字串 `loo_rule` 或 `default` 時（`None`、空字串、其他字串、大小寫不同、非字串；以表頭傳入時也包括表頭沒有這個鍵）以 `ValueError` 拒絕。`margin_coeff` 既有的檢查（有限、不小於 0 的數）不放寬。
  - 傳入的方式屬 HOW：兩個 keyword-only 參數，或傳入表頭由函式自己取這兩個值。worklog 的公開介面一段寫明最後的簽名，供 #23 使用。
- **R-20-5（標記與輸出）。**
  - 兩種資料集的輸出都帶 `margin_basis`（照輸入的值；鍵名建議 `margin_basis`）。
  - `by_construction` 為真，若且唯若資料集是 `pace_loo` 而且 `margin_basis` 是 `loo_rule`。
  - 計數式、只算 compared 的行程、「全部」組、AP-9（少於 3 趟只有趟數）都不變。不加入任何以容許誤差調整的比較；不成立超過 2 趟不是錯誤。
- **R-20-6（一致性）。**
  - 資料集是 `pace_loo` 時，compared 的趟數與 `margin_basis` 必須符合契約 3 的規則：`loo_rule` 時不少於 8，`default` 時少於 8。不符合時以 `ValueError` 拒絕，沒有部分結果；不改標，也不改用另一種說明。
  - 依據：契約 3（「計入的折數少於 8 時是 `default`，否則是 `loo_rule`」）與 §6.4 AC(2)（compared 的行程就是計入的折）。對研究用配速表自己的留一趟，這項核對不會拒絕任何合法的輸入；它使標記與同一份輸出中的趟數不會互相矛盾。
  - 門檻與 `pace` 相同，E1-4 不另定不同的值。取得的方式屬 HOW：例如以 compared 行程的騎乘殘差呼叫 `pace.margin_from_residuals` 並比對回傳的 `margin_basis`，或使用同一個數值並以測試對照 `pace`（R-20-8 (d)）。E1-4 可以匯入 `pace.margin_from_residuals`（IS-4 的限制只針對 E1-6 的模組）。
  - 保留行程不適用這項核對：保留行程不是折。
  - 函式的說明寫明前提 B（第 3.1 節）：`pace_loo` 的 comparison 是該研究用配速表自己的留一趟。這一點純函式無法完全核對，由 E1-7 承擔（R-23-9）。
- **R-20-7（說明文字）。** 三段說明依第 3.4 節的表：每一項「必須寫明」都要有，每一項「不得寫」都不得出現。說明不重複係數的數值（數值在輸出的 `margin_coeff`），也不寫檔名、路徑或日期。下列文字符合要求，可以逐字採用；改寫時由 Executor 對照第 3.4 節，最後的文字列在 worklog。
  - 配速行程 × `loo_rule`：
    > The research pace table's margin_basis is loo_rule: its margin coefficient was computed by the margin rule from the leave-one-trip-out ride-time residuals of these same pace trips, so this count follows from how the coefficient was built (AP-7, CL-E1-9) and is not an independent check. The rule takes the smallest multiple of 0.05, at least 0.05, for which all but at most two of those trips are within; a trip whose residual sits on the coefficient, within the rule's rounding guard or floating-point error, can fall on either side, so the count is not guaranteed to leave at most two trips outside. Descriptive only; not a percentile, no coverage guarantee.
  - 配速行程 × `default`：
    > The research pace table's margin_basis is default: fewer than eight leave-one-trip-out folds were counted, so the margin coefficient is the preset default value and was not computed from these trips' residuals or from any data. This count does not follow from how the coefficient was built, and nothing bounds the number of trips outside (AP-7, CL-E1-9). It is not an independent check either: the pace trips' numbers are development numbers. Descriptive only; not a percentile, no coverage guarantee.
  - 保留行程：維持現有的 `AP7_NOTE_HOLDOUT`。
- **R-20-8（測試）。** 全部使用合成資料；任何數字都不是 E1 Lite 的結果。
  - **(a) `default`，實際建表。** 正式設定（16 趟、`min_segments = 30`）下計入的折少於 8 的合成資料（R1 的 P6 或同類），研究表由 `build_pace_table` 建立，表頭是 `default`。以表頭的兩個值呼叫：`margin_basis` 是 `default`；`by_construction` 是 `False`；說明是 `default` 的那一段；`n_trips` 等於 compared 的趟數；`n_within` 等於另行計算的值。其中至少一例不成立的趟數超過 2，呼叫照常完成。
  - **(b) `loo_rule`，實際建表。** 計入的折不少於 8 的合成資料，表頭是 `loo_rule`。輸出的 `by_construction` 是 `True`，說明是 `loo_rule` 的那一段，`n_within` 等於另行計算的值。另以 compared 行程的騎乘殘差（實際 ÷ M1 騎乘預測 − 1，「全部」組）呼叫 `pace.margin_from_residuals`，結果等於表頭的 `(margin_coeff, margin_basis)`。這一條是「同一批殘差」的證據。
  - **(c) `loo_rule` 的界線。** 八趟、預測都是 100.0、實際是 150.0、140.0、110.000000004 與五個 100.0 的手寫 comparison；係數與 `margin_basis` 取自以這些殘差呼叫 `pace.margin_from_residuals` 的結果（先斷言是 `(0.1, "loo_rule")`）。輸出有 3 趟不成立，`by_construction` 是 `True`，沒有例外（P-5）。
  - **(d) 一致性。** `pace_loo`：`loo_rule` 而 compared 7 趟時拒絕，8 趟時接受；`default` 而 compared 8 趟時拒絕，7 趟與 0 趟時接受。另以 `pace.margin_from_residuals` 在 7 個與 8 個殘差時的 `margin_basis` 對照門檻。保留行程：3 趟配 `loo_rule`、9 趟配 `default` 都接受。
  - **(e) 不合格的 `margin_basis`。** `None`、空字串、`LOO_RULE`、其他字串、非字串，各被 `ValueError` 拒絕；不提供 `margin_basis` 時呼叫失敗（沒有預設值）。
  - **(f) 不由數值推斷。** 係數同為 0.2：compared 不少於 8 趟配 `loo_rule` 時有標記；少於 8 趟配 `default` 時沒有。
  - **(g) 保留行程。** 兩種 `margin_basis` 下 `by_construction` 都是 `False`，說明是保留行程的那一段，輸出帶 `margin_basis`。
  - **(h) 用語。** 既有的 `test_ap7_and_h1_wording_follow_the_term_rules` 涵蓋全部的 AP-7 說明。另斷言：`default` 的說明與 `loo_rule` 的說明不同；`default` 的說明寫明預設值而且沒有「由殘差算出」的肯定句；兩段配速行程的說明都沒有把「最多兩趟」寫成保證。
  - **(i) 既有測試。** cycle 1 的 AP-7 測試（含 `test_summary_has_no_trip_id`、`test_ac8_functions_run_without_opening_any_file` 中的呼叫）改用新的介面與一致的輸入；原斷言的對象與嚴格程度不變（「≤」的邊界、只算 compared 的行程、少於 3 趟只有趟數、不合格的 `margin_coeff`）。每一處修改在 worklog 列出理由。
  - **(j) 突變**（self-verification，方式與 worklog E-6 相同）。至少：配速行程一律有標記；不看 `margin_basis`、一律用 `loo_rule` 的說明；兩段說明對調；拿掉 R-20-6 的核對；門檻改成 7 或 9；由係數等於 0.2 推斷 `default`；接受未知的 `margin_basis`。
- **R-20-9（說明與紀錄）。**
  - 模組說明第 20～21 行（「on the pace trips it follows from how the margin coefficient was built」）與 `conservative_count` 的 docstring 改為依 `margin_basis` 區分，並寫明前提 B。
  - Worklog 以新增的一節更正 D-20-7（既有文字保留）：標記與說明依 `margin_basis`；引用 CL-E1-9 與本 record；列出最後的說明文字與簽名。
  - E-2 的 AP-7 一列加入 R-20-8 的測試；E-6 的 H-3 self-verification 寫明兩個分支的來源陳述各對應哪一個測試。
  - 這些文字同樣不得把「最多兩趟」寫成保證，也不得把合成資料上的趟數寫成 E1 Lite 的結果。

R2 依 CL-E1-9 判定 R1-20-02：`default` 的研究表得到「由殘差導出」的說明或「依建構方式」的標記，是違反；`loo_rule` 分支不成立的趟數超過 2 而函式照實回傳，不是。判定本身屬 Reviewer，本 record 不預判。

## 5. #23（E1-7 `report`）的說明責任

這些是 E1-7 AC(1)、AC(4)（「AP-12 的各項說明文字」）在 CL-E1-9 下的內容與證據要求，不新增 AC。

- **R-23-8（AP-7 的標示）。**
  - 公開結果表（JSON 與 Markdown）中，AP-7 的每一個計數（配速行程、保留行程各一個，不分熟悉度層；`--pace-only` 時只有配速行程的）都帶：`margin_coeff`、`margin_basis`（取自 `verify_freeze` 回傳的表頭）、趟數與成立的趟數（少於 3 趟時只有趟數）、E1-4 輸出的標記與說明。
  - 標示以 E1-4 的輸出為準，`report` 不另寫一套不同的主張。轉成其他語言或版面時，第 3.4 節每一項「必須寫明」與「不得寫」都要成立。
  - `margin_basis` 是 `default` 時，結果表在係數旁以一句話寫明：這是預設值，計入的折少於 8，不是由資料得出的（§6.1；產品介面的固定說明見 F-10）。這一句同時適用於配速行程與保留行程的計數。
  - 「依建構方式」的標記只出現在「配速行程 × `loo_rule`」。任何分支都不把「最多兩趟」寫成對計數的保證。不成立超過 2 趟時照實列出，不是錯誤。
- **R-23-9（同一批資料）。**
  - 配速行程的 AP-7 計數必須是研究用配速表自己的留一趟：列用 `verify_freeze` 回傳的衍生列，行程用表頭的 `trip_ids`，`min_segments` 用表頭的值（就是凍結清單的值；§6.4 AC(1)），`margin_coeff` 與 `margin_basis` 用同一個表頭。
  - 沒有任何 CLI 參數、環境變數或常數可以改變這四項。
  - E1-4 因 R-20-6 的不一致拋出錯誤時，`report` 在產生任何輸出之前停止，不攔截後改標或略過（與 R-23-7 相同的處理）。
- **R-23-10（計畫的對照說明）。**
  - 結果表在 AP-7 的說明中以一句話寫明：AP-7 的標示依 SPEC-E1 的 CL-E1-9；計畫 `E1-AP-v1` 的「依建構方式最多兩趟不成立」以 `margin_basis = loo_rule` 為前提，而且不是對趟數的保證。
  - 以 ID 引用（`E1-AP-v1`、`CL-E1-9`），不寫檔案路徑與日期（AP-12；E1-7 AC(4)）。兩個分支都寫。
- **R-23-11（測試）。**
  - 兩個分支各至少一個 `report` 的測試。兩者的研究用配速表都由 E1-3 產生，不以改寫表頭的方式製造分支。`default` 的那一個可以用較小的合成資料與 `--pace-only`。
  - 斷言：結果表中的 `margin_basis` 等於凍結清單的值；`loo_rule` 有標記與第 3.4 節的說明；`default` 沒有標記、有預設值的那一句、沒有「由殘差算出」的肯定句；兩者都有 R-23-10 的那一句，都沒有把「最多兩趟」寫成保證，都通過 E-7 的用語檢查。
  - AC(1) 的端到端測試落在哪一個分支由合成資料決定，worklog 寫明。合成輸出照 AP-12 標明「SYNTHETIC — not an E1 Lite result」。

## 6. `E1-AP-v1`（#17）：不需要新版本（CL-E1-10）

**裁決：不發布 `E1-AP-v2`。** `experiments/e1_lite/ANALYSIS_PLAN.md` 與 `tests/test_e1_analysis_plan.py` 不修改，#17 不重開，CL-E1-1 記錄的規則 T 雜湊不變。計畫中 AP-7 一段與第 5 節第二項的同一句，依 CL-E1-9 讀。

依據：

1. **AP-13 規定的是「必須修改」時怎麼改，不是每一個 clarification 都要轉寫。** 計畫是 SPEC-E1 的轉寫，第 0 節寫明每一項的性質與依據見 SPEC-E1 同一 ID（F-8）。AP-7 的文字沒有改，計畫的轉寫仍然與它逐字相同（E1-1 AC(1)）；CL-E1-9 解釋的是兩者共同的那一句。CL-E1-2、CL-E1-3、CL-E1-8 都是同樣的處理。
2. **計畫所固定的分析沒有改變。** 計數式、資料、係數的來源都不變。改變的只有配速行程上那個計數的標示，而標示屬於哪一個分支，由凍結的研究用配速表的 `margin_basis` 機械決定（FM-3），在讀取任何保留行程之前就已確定。事後沒有任何可以選擇的餘地；保留行程的計數原本就只作描述，不受影響。
3. **事前寫定的要求已經滿足。** CL-E1-9 由 DA 以 decision record 寫明理由（AP-13 對修改所要求的同一種紀錄），在凍結之前、任何保留行程被讀取之前 commit（F-8）。報告以 ID 引用它（R-23-10），讀者不會把計畫的原句當成報告的主張。
4. **改版的代價與它換到的東西不相稱。** 新版本要重開 E1-1 的證據（計畫檔、對照表、以這一句核對 AC(1) 的測試）並多一次 H-3 的 audit，卻不改變任何計算。OC-1 §8 保留的指示是盡量避免增加審查循環。

附帶規則：

- **之後因任何理由發布新版本時**（例如 AQ-1、AQ-2 改變資料範圍），新版本的 AP-7 與第 5 節同句必須依第 3.4 節改寫。Tracked item **TI-E1-AP7**，owner Design Authority。
- **讀取任何保留行程之後，AP-7 的標示不得再以 clarification 改動**（AP-13 的「讀取保留行程之後不改」同樣適用於它的讀法）。
- acceptor 若希望計畫檔本身不留這一句，可以在讀取保留行程之前指示發布新版本；這一項只供知悉，不需要回覆即生效（與 SPEC-E1 第 9 節 A-9 相同的性質）。

## 7. SPEC-E1 SIA 需要的證據；其他 work items

**SIA。** Pack 加入本 record 與 R1 record 第 3 節的 P4／P6。

| Spec AC | 依 CL-E1-9、CL-E1-10 需要的證據 |
| --- | --- |
| SE1-AC4（一致性） | R-20-8 (b)：`loo_rule` 的合成研究表上，表頭的 `(margin_coeff, margin_basis)` 等於以 E1-4 的殘差呼叫 `pace.margin_from_residuals` 的結果。R-23-9：`report` 的留一趟用表頭的 `trip_ids` 與 `min_segments` |
| SE1-AC5（用語與誠信） | (1) E1-4 的三段說明符合第 3.4 節（R-20-7、R-20-8 (a)(b)(g)(h)）。(2) `report` 在兩個分支的輸出符合 R-23-8、R-23-10（R-23-11）。(3) 新增檔案的程式說明、輸出文字與 worklog 中，沒有任何一句把 `default` 的係數寫成由殘差導出，也沒有任何一句把「最多兩趟」寫成對計數的保證。(4) 計畫檔與 SPEC-E1 的 AP-7 逐字相同仍是 E1-1 AC(1) 的判準；計畫檔保留原句本身不是 finding（CL-E1-10） |

SIA 不得記為已驗證的事項：「AP-7 的計數依建構方式最多兩趟不成立」；真實資料落在哪一個分支（NOT VERIFIED，RB-7）；合成資料上的任何趟數。

**其他 work items。**

| 對象 | 影響 |
| --- | --- |
| #17（E1-1，已結案） | 不修改，不重開（第 6 節） |
| #19（E1-3） | 沒有新要求。凍結清單的 `margin_basis` 取自 `create_pace_table` 回傳的表頭（R-19-9 已要求） |
| #21（E1-5）、#22（E1-6） | 沒有影響（不呼叫 AP-7 的計數） |
| W-E1-FREEZE、W-E1-RUN（BLOCKED，acceptor） | 真實的研究用配速表建立時，`margin_basis` 隨凍結清單確定；報告的標示依它機械決定，不需要另外的決定 |
| G-DOC | `DESIGN.md` §11、§12 寫入 E1 Lite 的結果或限制時，AP-7 的標示依 CL-E1-9。建議項，不是 SPEC-E1 的 AC |
| G-E2 | 沒有影響。Oracle 把 `margin_coeff` 當輸入使用，與 AP-7 的計數無關 |
| `src/moto_copilot/pace/` | 不修改。`margin_from_residuals` 的說明把規則寫成「除了最多兩折之外 r ≤ `margin_coeff`」，那是規則的選取條件；捨入保護寫在同一個檔案的常數註解。觀察項，不屬本題 |

## 8. 對 R1 record 第 5 節 Q-DA-20-2 各項的對照

| R1 的問題 | 本 record 的回答 |
| --- | --- |
| AP-7 的敘述對 `default` 的適用限制 | 第 3.1、3.3 節：這一句以 `margin_basis = loo_rule` 為前提；`default` 時來源、「依建構方式」與「最多兩趟」都不適用 |
| （前一位 DA 另記）`loo_rule` 分支的捨入 | 第 3.2 節：「最多兩趟」是規則的選取條件，不是對計數的保證 |
| #20 的說明責任（R1-20-02 的 required fix） | 第 4 節：R-20-4～R-20-9。**#20 需要修改** |
| #23 的說明責任 | 第 5 節：R-23-8～R-23-11 |
| 不改餘裕算法、不放寬 H-3、不補保證 | 第 3.4 節其他規則 5；第 3.5 節；第 9 節 |

## 9. 是否改變 accepted 語義；boundary；acceptor；escalation

- **是否改變 accepted 語義：否。**
  - AP-7 的「配速行程上的標示」是 Design Authority 在 OC-1 內的 derived 設計（AP-7 的性質欄）。CL-E1-9 把它限定在與 `DESIGN.md` §6.1、契約 3 一致的範圍內，並寫定兩個分支的標示；CL-E1-10 決定計畫不改版。
  - `DESIGN.md` 的規則（餘裕係數的規則、預設值、`margin_basis`、「只作描述」的計數、用語限制）原樣適用，沒有一項被改寫。
  - 沒有新增 Must，沒有改變 OC-1 的 intent、scope、constraints 或 acceptance semantics，沒有修改 AB-4、AB-10、AB-11 或任何 acceptance boundary。治理 §5.3 第 2 類。
- **沒有新增保證，也沒有放寬限制。** 相對於 AP-7 的原文，CL-E1-9 是收窄：拿掉一個在 `default` 分支不成立、在 `loo_rule` 分支只在界線之外成立的主張。「不稱為覆蓋率、P90 或任何百分位數」「不是獨立的檢查」都維持。`pace` 的餘裕算法沒有改變。
- **Boundary：在 OC-1 boundary 內。** 依據：OC-1 §2.1 第 5 項（E1 Lite 的程式與分析計畫）；§4.1（DA derive 與 boundary determination）；影響的只有已 derive 的 E1-4、E1-7。不涉及私有資料、網路、付費或任何 reserved boundary。
- **需要 acceptor 的事項：沒有。** 真實資料落在哪一個分支是 NOT VERIFIED（F-11），但裁決涵蓋兩個分支，不需要這項事實。第 6 節末項只供 acceptor 知悉。
- **Escalation：沒有進一步的 escalation。** 本次已是 E-DA 的 escalated mapping；每個 identifier 只有一個 escalation target，不串接（治理 §2.5 規則 5）。E-DA/D1 不成立（第 3.5 節末段）。本 DA 先前沒有就這個問題作過決定。
- **Lane。** 不變（Formal，SPEC-E1）。#20 的修正是契約內的 targeted correction，不是新的 cycle。

## 10. 受影響的 work items 與給 Orchestrator 的事項

| 項目 | 內容 | Owner |
| --- | --- | --- |
| #20 的 targeted correction | R1-20-01（R1 record）、R-20-1～R-20-3（`decision-20261119-issue20-qda.md`）、R-20-4～R-20-9（本 record）一次派工。派工內容引用 R1 record、兩份 decision record 與 `derivation-spec-e1.md` 第 13 節 | Orchestrator；#20 Executor |
| #20 R2 | Pack 加入本 record；R1-20-02 依 CL-E1-9 判定 | Primary Reviewer |
| #23 | R-23-8～R-23-11（與既有的 R-23-1～R-23-7 並列） | #23 Executor |
| SIA | 第 7 節 | Orchestrator（pack）；SIA Reviewer |
| TI-E1-AP7 | 第 6 節：之後的計畫新版本納入 CL-E1-9 | Design Authority |
| #17、#19、#21、#22 | 沒有新要求 | — |

既有 evidence：R1 對 AC(2)、(3)、(5)～(8) 的 PASS 判定、AP-7 計數與「≤」邊界的 PASS 判定、P1～P7 都不受本 record 影響。R1-20-01 與 CL-E1-8 的要求不受影響。

## 11. 檔案與執行紀錄

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261119-issue20-qda2-escalated.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在第 13 節末追加「Clarifications（2026-11-19，續三）」：CL-E1-9、CL-E1-10 的摘要與指向本 record；既有文字沒有改動 |

兩個檔案的 SHA-256 由本 DA 在回報中提供，記在 Orchestrator 的 run record（本 record 不能包含自己的雜湊）。

執行：`git rev-parse HEAD`（`706a598`）、`git status --short`（空）、`git log`、`git diff --stat 9512c28 HEAD -- src experiments tests`（空）、`git ls-files --eol`（兩個 record 檔；確認 `derivation-spec-e1.md` 的工作檔是 CRLF）；三次 stdin 探測（第 2 節）；一次全套 pytest（`3200 passed`）；以搜尋在明確的路徑中定位行號；以一個 stdin 腳本把第 13 節的追加段落依該檔既有的換行以位元組接在檔尾，接上之前與之後核對既有位元組不變。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）、私人 GPX 或保留行程；沒有執行 `experiments/` 下任何腳本（`metrics.py` 只在記憶體中載入並呼叫純函式；`data_sb2_stop_allowance.py` 只讀原始碼）；沒有讀 `.env` 或任何憑證；沒有使用 `git status --ignored`；沒有呼叫 GitHub，沒有網路請求；沒有修改實作、測試、worklog、audit／run record、`DESIGN.md`、`docs/spec/` 或 `docs/requirement/`；沒有派工任何 subagent。本機 commit 只含上表兩個檔案（SA-1），commit SHA 由派工者記入 run record。

Decision: Q-DA-20-2——CL-E1-9、CL-E1-10。AP-7 的「依建構方式最多兩趟不成立」以研究用配速表的 `margin_basis = loo_rule` 為前提：`loo_rule` 時係數由同一批留一趟殘差算出，計數不是獨立的檢查，「最多兩趟」是 §6.1 規則的選取條件而不是對計數的保證（殘差落在係數上的行程可以使不成立的趟數超過 2）；`default` 時係數是預設值、不是由資料得出，計數不是依建構方式得到的、沒有趟數上限，只作描述，也不得寫成獨立的檢查。標記與說明只依表頭的 `margin_basis` 區分；計數式與 `pace` 的餘裕算法不變，不新增任何保證。**#20 需要修改**（R-20-4～R-20-9，與 R1-20-01、R-20-1～R-20-3 同一次 targeted correction）；#23（R-23-8～R-23-11）；`E1-AP-v1` 不需要新版本，#17 不重開；SIA 的證據依第 7 節。不改變 accepted 語義；在 OC-1 boundary 內；不需要 acceptor；沒有進一步的 escalation。
