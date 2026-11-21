# Audit record — Issue #41（SPEC-APP APP-3）結果的呈現，R1（cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-APP v1（`docs/governance/records/decisions/derivation-spec-app.md` §3、§4、§6.0、§6.3、§13 CL-APP-1～16）→ GitHub Issue #41（內文 SHA-256 `eee735b0a3ece343f0303103b2ac80567ac6bad715dbc40ae271da88d7880341`，由派工 pack 逐字提供，未呼叫 GitHub）；另含派工 pack 列出的 follow-ups：R-39-APP3-1、R-39-APP3-2、R-40-APP3-1～5、CL-APP-13、R-41-1～R-41-4（`decision-20261121-issue41-qda.md`）、R-PLN-APP-3、TI-PLN-UX-1 |
| 受審 subject | branch `oc1-run5-app`；BASE `635b077`；HEAD（detached）`3a0ce12a5de24f1c6466bb9d26b4e41bdebaec1f`。實作 commit `14858e8`、correction commit `10d12da`；worklog commits `aa83ce3`、`3a0ce12`；其間 Orchestrator／DA 的 record-only commits `666c031`、`9f4928a`、`e688d62`、`fbd3afb` |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**。**不是** Spec Integration Audit |
| 角色 | `primary_reviewer`（`gov-primary-reviewer`，Claude path；R-PR substitution：Codex 因 usage limit 在 2026-11-26 17:38 之前不可用，run record 事件 7 的錯誤原文） |
| 高風險類別 | H-4、H-3、H-2（`decision-20261117-high-risk-categories.md` §5 的最低核對，見第 4 節） |
| 審查日期 | 2026-11-21 |

## 1. Assurance

### (a) Context independence（Bindings 第 3.7 節 Agent tool 派工的四項 properties）

1. **Independent context**：本 review 是 fresh 的非 fork subagent，不繼承派工者或 Executor 的對話。派工內容是 bounded pack（契約鏈、subject 的識別與路徑、要執行的檢查、禁令）；我沒有以 Executor 的結論作為證據，worklog 只作為待核對的 claims 閱讀。
2. **Verifiable binding**：由派工者依 Bindings 第 3.6 節核對並記錄在 run record（本 dispatch 的事件在 subject `3a0ce12` 之後由派工者寫入；本 record 不自述 binding）。
3. **Autonomous access**：我在 dedicated worktree `C:/Users/yotsu/AppData/Local/Temp/cl41r1`（detached `3a0ce12`，開始時 `git status` 為空）自行讀取原始檔案、`git diff`／`git log`，並以 worktree 內的 `.venv` 自行執行全部測試與 probes（第 3 節）。
4. **Self-written record**：本檔由我以 Write 工具寫到主 checkout 的 Bindings 第 7 節 audit 路徑；沒有 stage、沒有 commit。

### (b) Model diversity

無 model diversity（Executor 與 Primary 同為 `claude-opus-5-5`）。Executor 的 binding 證據：run record 事件 22（派工 `gov-executor`，`claude-opus-5-5`／`high`）、事件 23（「Executor 全程 binding：(`claude-opus-5-5`, `high`) 156 則，**符合**」）；correction 的 binding 在 worklog 第 15.5 節是 Executor 的自我觀測（186 則），派工者的正式核對以 run record 之後的紀錄為準。本 review 的 model 是 `claude-opus-5-5`（Bindings O-5 的 R-PR substitution mapping）。不主張任何 diversity；diversity 不影響 independence 的判定。

## 2. 範圍

讀過（全部在 worktree 中）：`derivation-spec-app.md`（§3、§4.1～§4.10、§6.0、§6.1～§6.3、§13 CL-APP-1～16）、`decision-20261121-issue41-qda.md`（全文）、`decision-20261121-issue40-qda.md`（全文，含 §2.2 CL-APP-7 的表、§7）、`decision-20261121-spec-pln-phase-acceptance.md`（R-PLN-APP-3、TI-PLN-UX-1、OBS-ALT38-5）、`decision-20261117-high-risk-categories.md` §5、`decision-20261120-e1-freeze-preparation.md` §1.2（FM-6 的範圍）、`docs/spec/SPEC-001-plan-schema.md`（4.3 的 `result_kind` 表、4.10 `fail_counts`、§8）、`prototype/index.html`（待確認事項的寫法）、Streamlit 1.67.0 的 `streamlit/elements/table.py`（`st.table` 支援 Markdown、`hide_header`）、`src/moto_copilot/validator/status.py`、`planner/assemble.py`（`fail_counts` 與 infeasibility report）、`plan/validate.py`（`starts_like_path`）；受審的 `app/mtc_app/results.py`（全文）、`app/mtc_app/texts.py`（全文）、`app/mtc_app/page.py`（全文中與結果區相關的部分）、`tests/app_support.py`、`tests/test_app_results.py`（全文）、`tests/test_app_page.py` 的 diff、`tests/test_app_backend.py` 的 DM-1 路徑掃描；worklog `issue-41.md`（全文）與 run record（事件 7、22～24、第 8.1 節）。

## 3. 我執行的檢查與結果

| # | 指令／方法 | 結果 |
| --- | --- | --- |
| K-1 | `git rev-parse HEAD`；`git status --short` | `3a0ce12a5de24f1c6466bb9d26b4e41bdebaec1f`；空 |
| K-2 | `git diff --stat 635b077..3a0ce12`；`git diff --name-only 635b077..3a0ce12` | 10 個檔：`app/mtc_app/page.py`（+2／−6）、`results.py`（新）、`texts.py`（+141／−0）、`tests/app_support.py`（+27／−0）、`tests/test_app_page.py`（+2／−2）、`tests/test_app_results.py`（新）、worklog（新）；另 3 個 record（DA 的 `decision-20261121-issue41-qda.md`、`derivation-spec-app.md` +8／−0，Orchestrator 的 run record） |
| K-3 | `git diff --name-only 635b077..3a0ce12 -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py` | 空（E-5）。FM-6 的 16 個檔都在 `src/moto_copilot/{ingest,pace,contracts}/` 與 `experiments/e1_lite/`，因此不觸及 |
| K-4 | `git diff 635b077..3a0ce12 -- tests/test_app_page.py` | 恰好兩段：第 1045 行改為 `assert T.TX_APP_IDLE not in in_tab(at, 0, "Info") and T.TX_APP_IDLE not in in_tab(at, 1, "Info")`；第 1160 行改為 `assert badges(at)[:2] == [":blue-badge[資料快照]", ":violet-badge[模擬]"]`。與 CL-APP-14／`decision-20261121-issue41-qda.md` §2.1 第 1 點逐字相同 |
| K-5 | `git diff 635b077..3a0ce12 -- app/mtc_app/texts.py` 的 `-` 行 | 0 行（只增加，R-40-APP3-1、CL-APP-7 第 1 點）。`tests/app_support.py` 同樣只增加（模組說明一行與檔尾 `RESULTS`、`RESULT_SCRIPT`、`result_test`），沒有改動 guard |
| K-6 | `git diff 635b077..3a0ce12 -- app/mtc_app/page.py` | 只把 APP-2 的佔位函式 `render_plan_result`（只顯示 TX-APP-IDLE）換成 `from .results import render_plan_result`；`render_outcome` 的 ER-1 `try/except` 不變 |
| K-7 | `git log --format=%B 635b077..3a0ce12 \| grep -ic "claude\|co-authored\|generated with"` | 0 |
| K-8 | `git ls-files -- 'data/*' '.env' \| wc -l` | 0 |
| K-9 | `grep -rnE "pytest\.mark\.(xfail\|skip\|skipif)\|pytest\.(skip\|xfail)\(\|importorskip" tests/` | 沒有命中 |
| K-10 | `PYTEST_DEBUG_TEMPROOT=…/cl41r1/.venv/tmp .venv/Scripts/python.exe -m pytest -q -rxX -p no:cacheprovider`（worktree 內） | **`10480 passed in 307.83s`**，exit 0；輸出中沒有 xfail／xpass／skipped（E-1）。`tests/test_app_results.py` 收集 107 項，`tests/test_app_page.py` 112 項 |
| K-11 | E-9：`python -I -c`，`sys.path` 只加入 worktree 的 `src` 與 `app`，分別匯入 (i) `mtc_app.page`，(ii) `mtc_app, mtc_app.page, mtc_app.texts, mtc_app.backend, streamlit`，(iii) `mtc_app.results`，(iv) `mtc_demo, mtc_demo.backend, mtc_app.page` | (i)～(iii)：`mtc_app.results` 已載入；沒有 `anthropic`、`moto_copilot.planner.llm*`、`mtc_demo*`、`ui0_*`、`experiments*`。(iv)：沒有 `anthropic`、`ui0_*`、`experiments*`（`planner.llm`、`mtc_demo` 在示範側是允許的） |
| K-12 | `results.py` 的 AST 與原始碼閱讀 | 匯入只有 `re`、`datetime`、`streamlit`、`moto_copilot.plan`（含 `.tables`、`.texts`）與 `.texts`（DD-APP-3、CL-APP-1：沒有 `pace`）；沒有 `open`、`print`、`logging`、`os.environ`、`getenv`、`st.secrets`、`dotenv`、`st.exception`、`unsafe_allow_html`、`st.success`、`session_state`、`on_click`／`on_change`、`SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`；沒有 `try`／`except`（ER-1 在 `page.render_outcome`）；不讀 `rule5_log`、`untraceable_values`、`reason_code`、`status_origin`、`engine_time_s`、`free_text`、`evaluation.failure`、`changes` |
| K-13 | `results.py` 的字串常數以 `plan.starts_like_path` 掃描 | 沒有路徑樣式的常數；含反斜線的只有 `_MD_SPECIAL` 的 regex（不以路徑開頭）。跳脫字元 `chr(92)`（C-5）見第 5 節 |
| K-14 | 我自己的 probes（`.venv/tmp/probe_r1_41.py`、`probe_r1_41b.py`；AppTest headless，autouse 的 `guard` ← `apptest_socketpair` ← `no_network_no_llm`，與受審測試同一個 fixture；合成資料；沒有伺服器、沒有網路、沒有 LLM） | **27 passed**（`probe_r1_41.py`）；內容見下表 |

K-14 的 probes：

| Probe | 內容 | 結果 |
| --- | --- | --- |
| P1（11 項） | 經 `app/demo.py` 跑每一個規劃情境（`feasible-attached`、`conditional-rejected`、`round-trip-break-direction`、`replan-found`、`replan-infeasible`、`target-gpx`、`default-margin`、`coverage-zero`、`evaluation-failed`、`not-in-gazetteer`、`snapshot-missing`）：結果通過 `validate_plan_response`；沒有 TX-APP-INTERNAL；畫面每一行都沒有座標樣式；`reason_code` 不在任何元素（含 protobuf 文字）；`untraceable_values` 不在畫面；`route_error`／`evaluation_failed` 沒有 RS-2 的任何狀態文字、沒有狀態 badge、沒有「最晚的可行出發時間」、沒有 `Dataframe`。並列出頁首之後的 `st.badge` 與表格儲存格中的 badge 指令 | 全部通過。頁首之後的 `st.badge` 只有路線來源（gray）、「資料快照」（blue）與 RS-2 的標籤；`route_error` 的結果區沒有 badge；表格儲存格中的 badge 只有 RS-11 的「模擬」（見 RS-41-01） |
| P2（6 項） | 在六個情境的 `rule5_log[*].untraceable_values` 放入 `RVWPROBE-UNTR 0.1234, 0.5678`（近 0°N 0°E 的哨兵，CL-APP-12） | 標記不在任何元素（含 protobuf），畫面沒有座標樣式 |
| P3 | 在 `reason`、`manual_check_guidance`、`explanation.text`、`road_names`、`evidence.source`／`coverage`、`change_summary` 加上 markdown 注入字串 `:red-badge[INFEASIBLE 不可行] **x** [l](http://e.invalid) $y$ <b>z</b>` | badge 元素與未注入時完全相同；任何元素的原始 markdown 都沒有可解讀的 `:red-badge[INFEASIBLE`；去掉跳脫後畫面文字含原字串（照原文） |
| P3b | `attached` 的 `planner_text` 加上同一注入字串 | Trip Result 的第一個元素仍是 `:green-badge[FEASIBLE 可行]`；沒有任何 INFEASIBLE badge；Planner 文字不能改變狀態（H-4） |
| P4 | `rejected` 的結果把 `planner_text` 設成 `RVWPROBE rejected text` | 標記不在任何元素；沒有「Planner 的補充說明」 |
| P5（3 項） | 三個 `plan` 情境改成 `output_validation_error`（`explanation = null`，通過 `validate_plan_response`） | 沒有狀態文字、卡片標題、規則 1～5 的名稱、`Dataframe` |
| P6 | `margin_text` 的邊界：−117→「-2 分」、−1→「-1 分」、−59→「-1 分」、−60→「-1 分」、−120→「-2 分」、−121→「-3 分」、59→「0 分」、60→「1 分」 | 全部符合 CL-APP-16（負數無條件進位；DF-2 不變） |
| P7 | 把 `tests/test_app_page.py` 的副本（在 pytest 的 `tmp_path`）多改一行，monkeypatch `test_app_results.ROOT` 後呼叫 `test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` | 多改一行時拋出 `AssertionError`；原檔副本時通過（防護 (i) 確實偵測多出的修改行） |
| P8 | monkeypatch `results.render_explanation`，在說明之後多畫一個 `st.badge("額外", color="orange")`，呼叫 `test_r41_1_after_the_header_every_badge_is_one_rs2_rs3_or_rs5_requires("feasible-attached")` | 拋出 `AssertionError`（防護 (ii) 確實偵測多出的 badge） |
| P9 | 經 `app/demo.py`，使推薦候選的 `weather` 非空（含 `rain_pct: 80`） | 畫面只有 TX-APP-INTERNAL，「80」不在錯誤文字，結果的五個 session state 鍵都清除（C-4：fail closed） |
| P10（`probe_r1_41b.py`） | `feasible-attached` 的 `explanation.text` 與 `planner_text` | `text` 不以 `planner_text` 結尾（CL-APP-2：`text` 只是模板）；示範腳本的 Planner 文字（「計畫狀態：FEASIBLE。」）剛好也是模板的第一句，是腳本內容，不是介面的重複 |

Probe 只寫在 worktree 的 `.venv/tmp/`（git-ignored）；檢查結束時 `git status --short` 仍為空（只有 ignored 的 `__pycache__`）。

## 4. 契約逐項核對

### 4.1 Issue #41 的 AC（SPEC-APP §6.3）

| AC | 核對（以程式與我執行的測試／probes 為準） | 結論 |
| --- | --- | --- |
| (1) RS-1 | `render_plan_result` 依 `result_kind` 分派（`results.py:612-636`）；未知的 `result_kind` 拋出 → ER-1。`route_error`、`evaluation_failed`、`output_validation_error` 的路徑不呼叫任何畫狀態、卡片、候選表或規則結果的函式（`render_route_error`、`render_failed`）。受審測試 `test_ac1_*`、`test_rs1_*` 通過；P1、P5 獨立確認 | 符合 |
| (2) RS-3、RS-5 | `render_route_block`（`:225-247`）：起訖、`st.metric("里程", fmt_km(distance_m))`、全部 `road_names`、路線來源 gray badge、RS-5 的「資料快照」與含日期的快照時間、`fmt_pct1(leg_length_diff_pct)`、兩種路權提醒；不讀 `engine_time_s`（K-12）。`snapshot_label_time`（`:191-209`）實作 RS-5 (a)(b)，(b) 有合成 dict 單元測試 `test_ac2_rs5_b_*` | 符合 |
| (3) RS-4 | `render_trip_plan`（`:308-341`）的順序與 RS-4 的列舉相同；CONDITIONAL 的待確認事項是 `st.warning` 置頂，項目是 G3 原型的「{RULE_NAME}：{guidance}」寫法（`prototype/index.html:642-643`），`manual_check_guidance` 逐字；四張卡片取推薦候選欄位的 `fmt_time`，時間餘裕依 CL-APP-16（數字部分是 `fmt_minutes`）；`result_meta == "default"` 才有 `TX_DEFAULT_MARGIN`；涵蓋比例三種句子各有測試 | 符合 |
| (4) RS-6（CL-APP-2、R-39-APP3-1） | `render_explanation`（`:287-305`）：先 `text`，`attached` 時再 `planner_text` 與 `st.caption("Planner 的補充說明")`；`rejected`／`not_generated` 只有 `text`、沒有提示；沒有一致性檢查（CL-APP-2 刪除）；`citations` 清單。P3b、P4、P10 | 符合 |
| (5) RS-7 | `render_infeasible`（`:565-597`）：Trip Result 的 INFEASIBLE、`summary`、TX-APP-INF-POINTER、採用的條件、來源證據；Validation 的原因摘要、`representative` 非 None 時 FAIL 統計（表格說明的 n＝最後一輪的候選數，與 SPEC-001 4.10「統計最後一輪的候選」及 `assemble.py:716-722` 一致）、代表候選的出發時間、INFEASIBLE、「這不是有效的建議」、TX-APP-REP-METHOD、替代方案與 TX-APP-ALT-NOTE、代表候選的逐條規則結果、全部候選、重新規劃紀錄；沒有 RS-18 | 符合 |
| (6) RS-8（TI-PLN-UX-1） | `render_route_error`（`:250-256`）：`message`、「可以怎麼做」、`actions`，照原文（跳脫後）；兩個分頁 TX-APP-NO-ROUTE；Trip Result 有採用的條件。七個代碼／情形各一的合成 dict（以 `planner.assemble.route_error` 組成並通過驗證）與兩個示範情境經頁面；空引號照 U-16 現行文字「「」」 | 符合 |
| (7) RS-11 | `source_type_cell`（`:428-436`）：示範入口每一列 `:violet-badge[模擬] {結果中的類型}`；`product` 依 `source_type`，`simulated = true` 一律「模擬」；未知 mode fail closed | 符合（OBS-1） |
| (8) RS-13（CL-APP-4、R-39-APP3-2） | `fuel_rows`（`:383-409`）：原順序；來回行程以折返點在清單中的位置分去程／回程，折返點不恰好一個時 fail closed；欄名、表格說明、「加油站（{checkpoint_id}）」、「抵達時段」、「{fmt_pct}%（{fmt_liters} 公升）」、「加油」／「不加油」、`NOT_APPLICABLE`「不適用」（`texts.py` 的 TX_APP_STATION 由 APP-2 依 CL-APP-4 寫定）。`round-trip-break-direction` 同一座示範加油站去程、回程各一列 | 符合 |
| (9) RS-14 | `render_weather`（`:420-425`）：空清單顯示 TX-APP-WEATHER-NONE；非空 fail closed（P9）。畫面沒有高降雨機率提醒或帶數字的降雨機率 | 符合 |
| (10) RS-19（R-PLN-APP-3） | K-12；`test_ac10_*`；P2 | 符合 |
| (11) NFR1 | `test_ac11_nfr1_*`（8 個情境）以結果欄位的格式化值集合比對每一個 `HH:MM`、`N%`、`N 公里`、卡片與候選表；我另讀程式確認所有數值都來自 `fmt_*`（`fmt_date`、`fmt_time`、`fmt_km`、`fmt_pct`、`fmt_pct1`、`fmt_liters`、`fmt_minutes`），計數（FAIL 統計、輪次、評估的候選數）直接取自欄位或最後一輪的長度；介面沒有計算任何判定 | 符合 |
| (12) E-4、E-7、E-8、E-9 | E-4：每個測試在 autouse `guard`（`apptest_socketpair` ← `no_network_no_llm`，CL-APP-8、R-40-APP3-3）下，`test_e4_*` 證明生效；E-7：`test_e7_*`（(S) 文字不複製、CL-APP-4／7／15／16 文字逐字對 record、G3 文字逐字對原型）；E-8：K-12、`test_e8_*`；E-9：K-11 | 符合 |

### 4.2 RS-1～RS-19、E-1～E-9、CL-APP、follow-ups

- **RS-12**（CL-APP-7、CL-APP-15、CL-APP-16）：`condition_rows` 十三列依 CL-APP-7 的順序；「休息安排」「{label}：{n} 分鐘（休息）」／「（加油停留）」；`_break_label` 實作 CL-APP-15 的四種可確定情形，其他是 TX-APP-CP-UNKNOWN（`replan-infeasible` 的系統休息經畫面驗證）；`free_text`、`conflicts[].free_text_value` 不顯示，`conflicts[].message` 以 `st.info` 在表上。符合。
- **RS-15～RS-18**：規則 1～4 各一個 bordered container（G3 `RULE_NAME`、RS-2 標籤、`reason`、UNKNOWN 的四項與 TX-APP-SELF-CHECK）；`reason_code` 不讀；RS-16 只有最後一輪、依出發時間、`st.dataframe(hide_index=True)` 不開啟選取；RS-17 第 0 輪「—」與 TX-APP-STOP；RS-18 只在 `plan`。符合。
- **E-1**：K-10。**E-2**：worklog 第 6 節與第 15.1 節逐項列出測試（我以 K-10 確認全部通過，不以 worklog 為證據）。**E-3**：測試資料全部由示範後端（DM-1）與其改寫的 dict 組成；新哨兵 `0.1234, 0.5678`（CL-APP-12；`test_r40_app3_5_*` 斷言 `has_coordinate_pair`）。**E-5**：K-2、K-3。**E-6**：worklog 第 9 節（self-verification，不記為 audit）。
- **CL-APP-13**：`results.py` 沒有 callback；`app/`（Skeleton 以外）唯一的 callback 仍是 `page._load_case`（`test_e8_cl_app13_*`）。
- **CL-APP-14／R-41-1**：K-4；防護 (i) `test_r41_1_the_page_test_differs_*`（P7 證明會抓到多改的一行）；(ii) `test_r41_1_after_the_header_every_badge_*`（11 個情境；P8 證明會抓到多出的 badge）；(iii) `test_r41_1_the_page_test_still_passes_in_full` 與 K-10 中 `tests/test_app_page.py` 全數通過。
- **R-41-2、R-41-3、R-41-4**：見 RS-12、P6；worklog 第 15 節引用 DA record。
- **R-40-APP3-4**：`results.py` 不碰 session state；測試只經 `S.OUTCOME`、`S.PENDING_CTX`、`S.RESULT_KEYS`、`S.question_key`。
- **TI-PLN-UX-1**：U-16 的空引號文字不變（AC(6)）。

### 4.3 高風險類別（`decision-20261117-high-risk-categories.md` §5）

- **H-4**：缺漏與未知的值都走到明確的結果——卡片與表格的 `None` 是「—」不補值；未知的 `result_kind`、`plan_status`、`planner_text_status`、`station_status`、`stop_reason`、`best_status`、`source_type`、`data_mode`、規則筆數不對、找不到推薦或代表候選、來回行程沒有恰好一個折返點、非空的 `weather`、不是 `int` 的餘裕，一律拋出 → ER-1 只顯示 TX-APP-INTERNAL（受審的 fail-closed 測試與 P9）。計畫狀態只取自推薦候選的 `plan_status`、規則結果取自 `rule_results`／`explanation.rule5`，Planner 文字不被讀來決定任何東西（P3b）。規則 5 未通過（`output_validation_error`）時不顯示計畫狀態（P5）。被拒絕的 Planner 文字不出現（P4）。路線採用的檢查不屬本 Ticket（後端）。**通過。**
- **H-3**：保守估計只稱「保守抵達」，沒有 P90 或百分位；降雨只有 TX-APP-WEATHER-NONE，沒有官方警特報的說法；國道檢查用 (S) 的 `TX_RIGHT_OF_WAY_ROUTING` 原文；涵蓋比例用 (S) 原文；沒有 Google Maps 的宣稱；折返判斷沒有被寫成已驗證；示範入口每一列來源證據標「模擬」。CL-APP-4／7／15／16 的 (DA)(G3) 文字逐字（`test_e7_*` 對 record 與原型的逐字比對，K-10 通過）。worklog 的狀態陳述對應實際執行的測試，未執行的寫 NOT RUN／NOT VERIFIED。**通過。**
- **H-2**：`git ls-files` 沒有 `data/`、`.env`（K-8）；diff 與 fixture 的位置資料全部是示範後端的合成值；結果區不顯示座標、`engine_time_s`、`snapshot_id`、`route_id`、`target_gpx_ref`、`free_text`、`untraceable_values`（P1、P2、受審 `test_h2_*`、`test_ac2_*`、`test_ac10_*`）；ER-1 時含哨兵的例外訊息不出現在任何元素（`test_er1_*`）；`results.py` 的 `ValueError`／`TypeError` 都是固定訊息，`KeyError` 只可能帶結果中的列舉值（已通過 Schema 驗證的代碼），不帶使用者文字或座標，而且 ER-1 不保存、不顯示、不記錄例外；沒有寫檔、log 或送往第三方的內容。markdown 跳脫正確（P3），而且受審測試以 `plain()` 去掉跳脫後再比對哨兵，跳脫不會使「不出現」的檢查失效。需要私有資料才能核對的項目見第 7 節。**通過。**

### 4.4 Boundary 與 FM-6

變更只在 §6.3 範圍的檔案（`results.py`、`page.py` 的一處）、CL-APP-7 允許的 `texts.py` 增加、`tests/app_support.py` 的增加、新測試檔、CL-APP-14 授權的兩行與 worklog；`src/`、`experiments/`、`app/ui0_*.py`、APP-1／APP-2 的其他模組、其他既有測試、`DESIGN.md`、`README.md`、`prototype/`、`docs/ui/` 都沒有變更（K-2、K-3）。docs 中的另外三個檔是 DA 與 Orchestrator 的 record-only commits，不是 Executor 的變更。FM-6 不觸及（E1 freeze 不受影響）。

## 5. Executor concerns 的判定

| ID | 判定 |
| --- | --- |
| C-0、Q-2、Q-3、C-1 | 已由 DA 裁決（CL-APP-14～16）並實作；我核對了實作與防護（第 4.2 節、P6～P8）。在契約內 |
| C-2（RS-8 不顯示來源證據） | DA 確認（路線錯誤的結果 `evidence` 是空清單）。在契約內 |
| C-3（公路進入端寫成「{name}（{entry_ref_id}）」→ TI-APP-CONF-1） | DA 確認為 v1 的暫定做法；v1 沒有入口會產生公路目的地；有合成 dict 測試。在契約內，tracked 於 TI-APP-CONF-1 |
| C-4（非空 `weather` fail closed → W-CON-WX） | 在契約內；P9 確認經頁面時只顯示 TX-APP-INTERNAL、不顯示任何降雨數值 |
| C-5（markdown 跳脫、`chr(92)`） | 在契約內。跳脫是必要的：1.67.0 的 `st.table` 與文字元素都解讀 Markdown（K-14 P3 證明不跳脫時會被注入 badge 的風險已消除）。`chr(92)` 只避免一個單獨的反斜線常數被 APP-1 的 `starts_like_path` 掃描誤判為路徑開頭；那個掃描仍涵蓋 `results.py` 的每一個字串常數（`NEW_APP_FILES` 是 `mtc_app/*.py` 的 glob），任何真正的路徑字串都會被抓到，所以沒有弱化該檢查（K-13）。Executor 在 worklog C-5 明示了這一點，DA 已確認 |
| R-41-APP4-1 | 屬 APP-4，本 Ticket 不實作。正確 |
| D-11（輪次寫數字）、D-12、D-13 | DA 確認在契約內 |

## 6. Findings

**沒有 blocking finding。**

| ID | Severity | Blocking | 內容與證據 | 依據 | 處置／owner |
| --- | --- | --- | --- | --- | --- |
| F-1 | Low | non-blocking | `tests/test_app_results.py:552` 的 `assert not explanation["text"].endswith(explanation["planner_text"] + "X")` 幾乎恆真，沒有檢查任何東西。RS-6 的順序由同一測試第 553～557 行的斷言涵蓋，我的 P10 另證明 `text` 不以 `planner_text` 結尾；所以不影響 AC(4) 的證據 | E-2（測試應有意義） | 建議改為有意義的斷言或刪除；不需要 correction。Owner：之後修改此測試檔的 Ticket（APP-4 或 SIA 時知悉） |

## 7. Routing signals、observations 與 NOT VERIFIED

**Routing signal（required authority = Design Authority；不擋本 Ticket）**

- **RS-41-01**：CL-APP-14 第 (ii) 點與 R-41-APP4-1 寫「頁首之後的 badge 只有 RS-2、RS-3、RS-5 規定的標籤」。RS-11 要求的來源類型標籤（示範入口的 `:violet-badge[模擬] …`）以 badge 指令寫在 `st.table` 的儲存格中，也在頁首之後。**問題**：這句話中的「badge」是否只指 `st.badge` 元素（AppTest 的 Markdown 節點，與 APP-2 的 `badges(at)` 相同的範圍），而不含 RS-11 表格儲存格中的 badge 指令？受審的測試與我的 P1 都依前一種讀法（唯一能與 RS-11 同時成立的讀法）；APP-4 依 R-41-APP4-1 核對時需要同一個讀法。

**Observations（non-blocking）**

- **OBS-1**（owner：DA 知悉；APP-4 的瀏覽器檢查）：示範入口中結果本來就標 `simulated` 的列，RS-11 的「模擬 + 結果中的類型」寫法顯示為「模擬」badge 加文字「模擬」。逐字符合 RS-11 與 CL-APP-7 的表格說明（worklog D-3 已揭露）；是否調整屬 SPEC-APP 的修訂。
- **OBS-2**（owner：下一個獲准修改 `app/mtc_app/page.py` 的 work item）：`page.py` 模組說明第 14～15 行仍寫「`render_plan_result` below … in APP-2 it shows TX-APP-IDLE」。§6.3 只允許改結果區那一處，所以 Executor 沒有改它是正確的；說明文字與現況不一致，不影響行為。
- **OBS-3**（owner：APP-4 Executor）：`md()` 把換行換成空格；v1 的後端固定文字沒有換行（`plan/texts.py`、`tables.py`、`planner/assemble.py` 沒有 `\n` 字面值），只有 `attached` 的 Planner 文字可能含換行。在契約內（照原文顯示的範圍），APP-4 端到端時知悉即可。

**NOT VERIFIED**

| 項目 | 原因 | Required authority／owner |
| --- | --- | --- |
| 瀏覽器中的實際繪製：反斜線跳脫在前端的效果（含 Streamlit 的 emoji 短碼 `:name:` 與 `:material/…:` 是否在跳脫後仍被轉換）、`st.table` 儲存格中 badge 的顏色、版面 | AppTest 不繪製前端，只能核對 markdown 原文；本 review 不得啟動伺服器或瀏覽器 | APP-4 Executor（瀏覽器檢查）；沒有瀏覽器時由 Orchestrator route |
| 真實 GPX、真實 Profile、住家附近位置在結果區的表現（NV-APP-REAL） | 需要私有資料；本 review 沒有授權，也沒有讀取 `data/` | acceptor（RB-7 的逐路徑授權） |
| `24.1234, 120.5678` 是否接近私人位置（Q-ACC-APP-2） | 本 Ticket 沒有使用它（新哨兵是 `0.1234, 0.5678`）；需要私有資料才能核對 | acceptor（push 前） |
| 真實 Planner／LLM API、真實資料來源、規則 3 產品實作、AB-1／AB-9 | 不屬本 Ticket；BLOCKED（W-PLN-LIVE 等） | acceptor（RB-3、RB-4）；之後 DA |
| 本 R1 dispatch 的 binding | 由派工者核對並記錄（Bindings 第 3.6 節），本 record 不自述 | 派工者（Orchestrator） |

## 8. 執行紀錄

所有 shell 指令都以 `cd /c/Users/yotsu/AppData/Local/Temp/cl41r1 || exit 1` 開始；只用 worktree 內的 `.venv/Scripts/python.exe`，`PYTEST_DEBUG_TEMPROOT` 設為 worktree 的 `.venv/tmp`；probes 只放在 `.venv/tmp/`。沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令（只用 `git ls-files -- 'data/*' '.env' | wc -l`）；搜尋都指定 worktree 內的明確路徑。沒有執行 `experiments/` 下的任何腳本（全套 pytest 中既有測試匯入 `experiments/e1_lite` 的模組，那是 E-1 要求的測試，不是執行腳本）。沒有網路、GitHub、Codex、API 或 LLM 呼叫；沒有建立 `anthropic.Anthropic`、`AnthropicTransport`、`SpendAuthorization` 或 `ValhallaClient`；只用 Streamlit AppTest，沒有啟動伺服器或瀏覽器。沒有修改、stage 或 commit 任何追蹤中的檔案；唯一寫在 worktree 之外的檔是本 record。

Verdict: PASS
