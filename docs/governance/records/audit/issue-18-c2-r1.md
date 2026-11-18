# Issue #18 — cycle 2 / R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`outcome-contract.md`，AB-11、AB-13、§4.2）→ SPEC-E1 v1（`decisions/derivation-spec-e1.md` §4、§5、§6.0、§6.2、§13）＋ CL-E1-1（`decision-20261118-issue17-c171.md` §2.2、§2.3 R-18-1～4）＋ CL-E1-4／5（`decision-20261118-issue18-c181.md`）＋ CL-E1-6（`decision-20261119-issue18-qda.md`，R-18-5～8）＋ CL-E1-7（`decision-20261119-issue18-qda1-escalated.md`，R-18-9～13）→ Issue #18。Issue 原文取自本次 pack，body SHA-256 `b018ec524785a498640c7933b7dd91f260fa2505e20c43c83e8c4d985d52ae5a` 與 run record §4 相同；沒有向 GitHub 取回 |
| Subject | 本 dedicated worktree，detached HEAD `534d2671a81af4cb6cb3dd1a81066c1c19cee2e2`；BASE `292150c5e03d5b5cd1511e2324ee26884c37d39e`；cycle 1 最終 subject `e1208772ff58c48d8337cc5a698d4030cd371729`；實作 commits `ef73b0e`、`626e0c0`、`ade2d940dae1c308bd89f2853461c477cc02a6f3` |
| Audit kind | **Ticket R1，cycle 2（full audit）；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 新 cycle 的授權 | `decisions/ruling-20261119-issue18-c1.md` §3.3 分支 (a)、§3.4；兩份 DA 裁決均已存在。`run/run-20261118-oc1-run3.md` §6 事件 17 記錄分支成立，事件 18 記錄 cycle 2 rework；實作有 grammar、parser 與測試的實質 delta，並非僅 record-only 變更 |
| 日期／類別 | 2026-11-19（Asia/Taipei）；H-2、H-3，最低範圍依 `decision-20261117-high-risk-categories.md` §5 |

本檔所用的 records 相對路徑均以 `docs/governance/records/` 為起點。審查涵蓋整張 E1-2 的 (a)～(e)、AC(1)～(9)、FM-1～FM-8、DD-E1-1、全部適用 clarifications 與 E-1～E-7，沒有把本次 R1 限為 cycle 2 delta。

## Assurance

| Context independence：治理 §2.3 四項 properties | Model evidence／diversity |
| --- | --- |
| **Independent context**：本次是 fresh Codex thread，沒有繼承 Executor 或 cycle 1 Reviewer 對話。既有 worklog、audit、DA／FA records 是待核對的證據與契約；本次判斷來自自行讀取磁碟檔案、diff、git history、執行測試與獨立探測。 | Executor：run record §6 事件 9、12、**18** 記錄同一 agent `a79072292b8a2a1ee`，實際觀測 `claude-opus-5-5`／`high`；事件 18 為 207 則、集合單一。這是派工者記錄的 binding 證據，沒有讀取 worktree 外 transcript。 |
| **Verifiable binding**：依 Bindings §3.3 的 qualified Codex worktree 機制；qualification 依 Bindings §8.2 #7。當次 session id、rollout、全部 turns 的 model／effort／sandbox、存取核對與 record hash，由 dispatcher 在 run record §6 的 **「#18 cycle 2 R1 派工／回收事件」** 記錄。**受審 snapshot 只到事件 18，尚無該次 audit dispatch 事件；不能把事件 18 的 Executor binding 或 cycle 1 事件 11／13 當成本次 binding。** 見 NV-2。 | Primary：**Codex**。精確 runtime model／effort 尚待 dispatcher 核對；不把預期 mapping `gpt-6.1-sol`／`high` 當成本 thread 的實測值。**no model diversity claim**。Bindings §5 亦沒有宣告 diversity 關係。 |
| **Autonomous access**：在本 worktree 自主取得原始契約、完整模組與測試、相關依賴原始碼、git history，並自行執行兩輪完整且取得終態的 pytest、AST 與記憶體探測。沒有存取 worktree 外路徑、私有資料、憑證或網路；沒有派 subagent。 | 本 pack 是入口；沒有以 Executor 選出的測試或摘要限制 coverage。 |
| **Self-written record**：由本 Reviewer 自行建立本檔；未修改、stage 或 commit 其他受審檔案。dispatcher 依 O-6 原樣回收、確認唯一新增檔案並核對 hash，不得改寫或篩選。 | 正式採用本次 audit 須完成 dispatcher 的當次 binding 與回收核對；這不是新增 audit round。 |

## Findings 與 cycle 1 的重新核對

**沒有新的 blocking 或 non-blocking finding；沒有需要以 deferral 處置的 finding。** 以下是本次對舊 finding 的獨立判斷，沒有改寫 cycle 1 的 records。

| ID／原分類 | Cycle 2 判斷與證據 | Required fix／disposition |
| --- | --- | --- |
| R1-18-01，High／blocking，H-2 | **RESOLVED（依 CL-E1-7 的契約）**。`src/moto_copilot/contracts/freeze_manifest.py:483` 的 FG-2～FG-8 檢查由 `:623` 納入同一個結構入口；`:628`、`:874`、`:896`、`:924`、`:930` 保證拒絕於讀取或寫入前。17 個反例在 8 欄位及指定包裝共 221 案，`test_r18_11a_out_of_grammar_content_is_refused_everywhere` 全部通過；原本的 `test_r1_18_01_*`、`test_h2_*` 也通過。獨立矩陣另得 221／221 拒絕且訊息不回顯。 | 本 subject 無剩餘修正。語法內的 `curv-tercile-25-120`、`ingest-n2-41` 通過是 CL-E1-7 §3.4 明定的行為，不是殘餘 finding；實質來源義務仍由 #19、FM-8、G-11 承擔。 |
| R1-18-02，High／blocking，H-2 | **RESOLVED，未復發**。`:840` 的 fingerprint 核對訊息只含固定規則或個數，不列新增／缺少／改變的路徑；`test_r1_18_02_*` 與 `test_ac7_one_more_file_in_scope_fails` 通過。Grammar 訊息亦不帶原值或比較值（`test_r18_9_*`）。 | 無剩餘修正。契約 validator 的詳細 violations 可存於 `details`；公開 exception 字串不輸出那些值，與既有契約一致。 |
| R1-18-03，Medium／blocking，H-3 | **RESOLVED，未復發**。`:850` 先比較完整集合，`:855` 排序逐檔核對，首個不符即停止。`:877`～`:888` 逐階核對。`test_r1_18_03_*` 證明集合不符時 0 次內容讀取、首檔不符只讀 1 檔、pace／header／contract／plan 失敗後不讀後續檔案。 | 無剩餘修正。 |
| R1-18-04，Medium／blocking，H-3 | **RESOLVED，未復發**。`:273` 處理超大整數；`:658` 將過深 JSON 轉成受控 `ValueError`；`:744`～`:805` 在既有 validators 前檢查 scalar 外形並包裝可預期輸入錯誤。`test_r1_18_04_*` 通過。另以 520 個 malformed manifest leaf-value 探測確認回傳 list，沒有一般例外越過 API。 | 無剩餘修正；既有 contracts／版本未改。 |
| OBS-ALT-1（cycle 1 observation，非該 cycle finding） | **已處理**。`:649` 的 `_finite_float` 在解析時拒絕 overflow；`:672` 是單一公開 parser。R-18-7 的各位置與讀取計數器測試通過；移除 `parse_float` 的記憶體突變使 `1e999` regression test 失敗。 | CL-E1-6 的要求已滿足，沒有另立 finding 或留待 SIA 才處理。 |

## Scope、實際指令與結果

先讀 `CLAUDE.md`、Bindings m3、`.claude/agents/gov-primary-reviewer.md`，並核對治理本文 §2.3、§3.8、§4.1～§4.7、Implementation Profile §6～§7、orch-default §6～§7。原始證據包含 OC-1、SPEC-E1 的適用段落與 §13、CL-E1-1／4／5／6／7、FA ruling §3.4、三份 cycle 1 audits、高風險 record §5、TI-C14-5、`DESIGN.md` §5／§6.2、`FrozenEntry` 及 `designate_holdout.py` 的原始碼。後者只讀文字，從未 import 或執行。

讀檔使用 `Get-Content -Encoding utf8 <明確檔案>`／`Select-Object`、`rg -n <pattern> <明確路徑>`，以及 `python -c` 的 UTF-8 逐行輸出。沒有從 repo root 做內容搜尋。

| 指令／方法 | 實際結果 |
| --- | --- |
| `git status --short`（開始及寫 record 前）；`git rev-parse HEAD`；`git rev-parse 292150c` | 工作目錄原先乾淨；HEAD／BASE 與檔首相同。 |
| `git log --oneline 292150c..534d267`；`git log --format=oneline --name-only 292150c..534d267` | 16 個 commits；只有 `ef73b0e`、`626e0c0`、`ade2d94` 修改程式／測試，其餘只在 `docs/governance/records/**`。 |
| `git diff 292150c..534d267`；`git diff --stat 292150c..534d267`；`git diff e120877..534d267 -- src/moto_copilot/contracts/freeze_manifest.py tests/test_freeze_manifest.py` | 全部 delta 12 檔，4661 insertions、1 deletion；非 record 路徑僅指定的兩檔。完整閱讀最終模組 933 行、測試 1719 行，並核對 cycle 2 的舊測試 hunks。完整 diff bytes 另以 Python 取得；SHA-256 `9a3c522df672895a939ed837386f2df40574eb4399d9caa456f6af25b10a4ed3`。 |
| `git diff --exit-code 292150c..534d267 -- src/moto_copilot/contracts/__init__.py src/moto_copilot/contracts/schemas.py src/moto_copilot/contracts/validate.py tests/test_contracts.py tests/test_integration_b1.py tests/test_integration_r1.py` | exit 0，無差異。`test_contract_version_is_unchanged` 證明 `CONTRACT_VERSION == "0.3"`。全部其他既有產品檔案與測試亦不在 history 的變更清單。 |
| `python -`：輸出 `sys.executable`、版本、現有 `PYTEST_DEBUG_TEMPROOT` | PATH Python 位於本 worktree；Python 3.11.2；測試 temp 位於本 worktree。沒有直接以環境目錄路徑啟動 Python，沒有覆寫 temp 環境變數。 |
| **`python -m pytest -q`** | **exit 0；`3113 passed in 84.73s (0:01:24)`**。 |
| **`python -m pytest -q -rxX`** | **exit 0；`3113 passed in 92.66s (0:01:32)`**；無 xfail、xpass 或 skip 摘要。 |
| `python -`：對 `git ls-files -- tests` 的全部 Python 檔 AST 掃描 Name／Attribute `skip`、`skipif`、`xfail` 及 pytest imports | `skip_xfail_ast=[]`，沒有 skip／xfail markers。 |
| `python -`：只在記憶體比對 `git ls-files` 的 release-gate 禁止樣式 | 禁止路徑數 0；另檢查 `.key`、課程 PDF／PNG 亦為 0。只處理 git metadata，沒有走訪或讀取禁止路徑。 |
| `python -`：`git show e120877:tests/test_freeze_manifest.py` 與最終檔案的 AST／逐段 diff 比對 | 沒有刪除舊 test function；改變的既有函式恰為 §下述 R-18-13 的六項，另有兩個 fixture 常數調整。沒有弱化原斷言。 |
| `python -`：獨立合成 manifest 矩陣與 malformed leaf-value 探測 | 221／221 語法外案例有該欄位 FG 違反，訊息不含原值；40 個 leaf × 13 種值＝520 案均回傳違反清單，未逃逸一般例外。沒有讀取反例所述路徑或寫檔。 |
| `python -`：由磁碟原始碼 `compile`／`exec` 成獨立的記憶體 module，呼叫相應已提交的 boundary test assertions | FG-2 比較、FG-3 比較、FG-4、FG-5 倍數、FG-5 順序、FG-6 位數、FG-7 版本、FG-8 名稱、parser overflow 共 9 個突變全被斷言／`pytest.raises` 抓到；另移除整組 grammar 時，矩陣要求的 FG 違反斷言失敗。**未替換磁碟原始碼**；前後磁碟 SHA-256 相同。 |
| `git diff --check 292150c..534d267` | exit 0，沒有 whitespace error。 |
| `git show 534d267:<path>` 的 SHA-256 | 模組 `914ede1f0ccb98cdc3b3b8c76f6e41822687cc6dc32b062f9f5a75ee41ea6014`；測試 `7cde4c8ab407d7969e2a40e36d972d7c4d71da687eec48755681a13aee819925`，與 worklog §11.8 相同。 |

執行記錄的限制：最初另啟動的一輪 `python -m pytest -q` 只保留部分進度，未保留終態，**不計入通過證據**；上表是之後完整取得 exit code 與 summary 的指定兩輪。最初 PowerShell 未指定 UTF-8 造成顯示錯碼、一次 Python 輸出因 cp950 中止，均以 UTF-8 重讀。第一次記憶體突變 helper 在四個突變後因替換片段不唯一而中止，修正 helper 後完整重跑得到上表結果；不是受審程式缺陷。所有 helper 都經 stdin 執行，沒有建立 helper 檔案。

## AC、clarifications 與 evidence coverage

以下測試名稱均位於 `tests/test_freeze_manifest.py`；其通過結果由本次完整 pytest 自行取得。

| Issue #18／SPEC-E1 §6.2 | 證據與本次判斷 |
| --- | --- |
| AC(1)，FM-1～FM-3 | `test_ac1_*`、`test_fm1_fm2_identity_fields_are_checked`、`test_fm3_*`：合成合格值、11 個頂層欄位逐一缺少、段內缺鍵／未知鍵、錯誤 format／型別均涵蓋。`:302` 不回顯未知鍵。PASS。 |
| AC(2)，S34／SB2-T10 | `test_ac2_*`：`user-01`、錯誤 research grammar 被拒；把 user 表的位元組放在合格 research 檔名下仍得 `not_research`。PASS。 |
| AC(3)，FM-4 | `test_ac3_*`：三種 `file` 的目錄、反斜線、`..`、colon、絕對路徑；slash-relative `path`；八類 SHA／request_key 欄位的長度與小寫 hex。一般路徑 helper 與更嚴格 FG 分開，後者未被繞過。PASS。 |
| AC(4)，FM-5 | `test_ac4_*`；自行讀 `experiments/cr01_checks/designate_holdout.py:41`、`:44`，與模組 `:234` 相同：排序、以逗號相接、UTF-8、SHA-256。指定 `T003,T001` 對照通過；沒有嘗試還原真實清單。PASS。 |
| AC(5)，FM-7／TI-C14-5 | `test_ac5_*`：恰四鍵、RS／SN 同一 10 hex、snapshot_id／request_key 唯一；去掉 route_id 後由 `FrozenEntry.from_mapping` 建立，`is_well_formed()` 且三欄同值。`src/moto_copilot/routing/store.py:96`～`:113` 原始介面一致；routing 沒有由此模組匯入。PASS。 |
| AC(6)，FM-8／S45／SB2-T12 | `test_ac6_*` 與 `test_synthetic_freeze_verifies_and_returns_the_frozen_tables`：兩表變更／缺失、八個 HEADER_FIELDS、user 表、契約 1／3、非 pace 列、兩種 ingest_version、trip 集合、n_rows、計畫檔均檢查；以 `assert_raises_without_result` 證明不回傳部分結果。CL-E1-4 的兩表閉合集合與 CL-E1-5 的契約 1／n_rows 檢查保留。PASS。 |
| AC(7)，FM-6 | `test_ac7_*` 與 `test_r1_18_03_*`：三個目錄遞迴 `.py` 加確切四個 contracts 檔、LF／CRLF 相同、增／減／改均失敗、scope 外無影響；先比集合再逐檔讀取。PASS。 |
| AC(8)，FM-1／R-18-4 | `test_ac8_*`、`test_r18_4_*`：`open("xb")` 不覆寫、原 bytes 保持；不合格先拒絕、不建目錄、UTF-8／LF only。PASS。 |
| AC(9)，DD-E1-1／排除範圍 | `test_ac9_module_imports_only_the_standard_library_and_contracts` 的 AST 與 `test_ac9_module_has_no_network_or_gpx_reading`；直接閱讀 imports `:51`～`:63`。只用標準庫與 `.schemas`／`.validate`。沒有實作 #19 生產者、E2 段落或 routing 使用端；`CONTRACT_VERSION` 與舊 contracts 不變。PASS。 |

| Clarification／要求 | 證據與本次判斷 |
| --- | --- |
| CL-E1-1；R-18-1 | 公開 `rule_t_sha256`／`rule_b_sha256` 與 file variants；`:205` 是 CRLF 不重疊替換一次；`test_r18_1_*`、`test_r18_3c_*` 證明 lone CR、BOM、final LF 皆保留。PASS。 |
| R-18-2 | 計畫／manifest 自身固定 T，兩表／地標固定 B，沒有 rule 參數。`test_r18_2_*` 驗證 manifest 自身與 landmarks；地標 null 僅接受 None。PASS。 |
| R-18-3 | `test_r18_3a_*`、`3b_*`、`3c_*`、`3d_*`：計畫／manifest LF↔CRLF 通過，計畫非換行 byte／lone CR 改動拒絕，兩表只改換行也拒絕。PASS。 |
| R-18-4 | `test_r18_4_written_bytes_are_utf8_with_lf_only` 等證明寫出 bytes 無 CR、含非 ASCII UTF-8、兩種 hash 一致；含 CR 的輸入不寫。PASS。 |
| CL-E1-4／5 | 研究表恰兩鍵、公開衍生表恰一鍵；duplicates、錯誤容器、契約 1／3 與 n_rows fail closed。原 shape scan 的 patterns 與判斷邏輯未放寬；CL-E1-7 只改其保證層次與陳述。PASS。 |
| CL-E1-6；R-18-5 | 公開 parser 的 `parse_constant` 與 `parse_float` 同時拒絕非有限數值；表讀取轉 `unreadable`，manifest 讀取轉 `FreezeManifestFormatError`，無字面回顯。`test_r18_7a_*` 含 `1e999`、`-1e999`、`1E400`、`1.8e308`；解析當下停止。PASS。 |
| R-18-6 | `parse_strict_json` 是公開介面，`read_manifest`、`verify_manifest_file_sha256`、`_parse_object` 共用；`test_r18_6_the_module_parses_every_file_with_the_public_parser` 的 AST 證明 loads 只在此處。duplicate keys、非 UTF-8／BOM、過深 nesting 亦拒絕。PASS。 |
| R-18-7 | (a) 正負 overflow 在 derived 數值、header、category、兩個 manifest file reader 都以指定介面拒絕；(b) counter 證明之後無計畫／程式讀取；(c) `1e308`、`1e-999`、有限整數正常接受；(d) self-verification 記於 worklog §11.7，另由本次移除 `parse_float` 的記憶體突變重現 regression assertion 失敗。PASS。 |
| R-18-8 | 模組 `:27`～`:29`、`:649`～`:666` 與 worklog §11.4／§11.6 明確納入 overflow，E-2 有 R-18-5～7 對照。PASS。 |
| CL-E1-7；R-18-9 | FG-2～FG-8 如下逐項核對，`check_manifest` 是序列化、寫入與全部讀取入口共同關卡。未知／缺少 key 及 FG-1／9 保持；訊息指名欄位、規則，FG-8 只計數。`test_r18_9_*` 覆蓋其餘 reader 不續讀及比較值不回顯。PASS。 |
| R-18-10 | 公開兩個檔名函式、`LANDMARKS_FILE`、`PLAN_PATH`、`plan_paths`，結構檢查使用同一組定義。`test_r18_10_*` 含 research-007 前導零與非法版本。PASS。 |
| R-18-11 | (a) 17×8，含指定包裝共 221 案，四個入口與 0 reads；(b) 每條邊界見下表；(c) actual FM-6 paths、IngestParams 預設、合成 build_pace_table 表頭、canonical names 與 2000 組固定 seed 曲率均通過；(d) 指定 in-grammar 值通過；(e) cycle 1 scan tests 保留；(f) worklog §11.7 有逐條突變表，本次另獨立取得十項記憶體突變證據。PASS；原 scratchpad 的完整歷史執行另列 NV-3。 |
| R-18-12 | 模組 `:9`～`:23`、`:103`～`:108`、`:566`～`:572` 如實描述三層與 bounded scan；沒有以結構合格宣稱無任何位置。worklog `:512` §11.6 保留歷史原文並逐句更正 §10.3／§10.7，§11.7 H-2 記明 L1／L2／L3 的範圍。PASS。 |
| R-18-13 | AST／diff：六個既有 test functions 的變更是 research 檔名同步、user bytes 搬到 canonical 檔名、manifest ingest 反例改為 grammar 內不同值、real_shapes 的 derived 檔名、以 unlink 取代 missing.json、malformed ingest 參數及無回顯斷言跟隨常數。另兩個常數改為 in-grammar；原本 `not_research`、`derived_rows_mismatch`、`file_missing`、無路徑／值回顯的斷言強度不變。worklog `:495` §11.5 逐項列理由。PASS。 |

| Grammar | 磁碟實作與 boundary tests |
| --- | --- |
| FG-2 | `:120`、`:492`，ASCII fullmatch research-至少兩位數字.json，且與 pace_version 原樣相同。`test_r18_11b_fg2_*` 含錯版本、user、大小寫、一位數、缺少／非法 pace_version 時仍核對 pattern。PASS。 |
| FG-3 | `:121`、`:498`，derived-public-至少兩位數字.json，與 research 數字串逐字相同，不作 int 轉換。`test_r18_11b_fg3_*`／`fg2_fg3_*` 含 001／0123、research-123 及不可比較時的 pattern。PASS。 |
| FG-4 | `:122`、`:505`，恰 landmarks.json；`test_r18_11b_fg4_landmarks_file` 含 home、大寫、尾空白反例。PASS。 |
| FG-5 | `:123`～`:125`、`:467`，0 或無前導零的至多四位數，5 的倍數，a≤b。`test_r18_11b_fg5_*` 涵蓋 0／5／9995、位數、順序、倍數、前導零、段數、正負號、小數、全形數字、空白與換行。PASS。 |
| FG-6 | `:126`、`:510`，`ingest-[a-z][1-9]-[1-9][0-9]?`；兩個欄位的 `test_r18_11b_fg6_*` 均涵蓋合法 1／99、兩段位數、0／01、大小寫、空白與換行。PASS。 |
| FG-7 | `:127`～`:156`、`:516`；固定路徑或與合格 plan_id 同版本的後綴。`test_r18_11b_fg7_plan_path` 亦證明缺少／不合格 plan_id 時僅固定路徑可通過 FG-7（plan_id 自身仍由既有規則拒絕）。PASS。 |
| FG-8 | `:129`～`:131`、`:477`、`:520`；四個確切 contracts 檔，或三個目錄下每個 component 符合指定名稱的 .py。`test_r18_11b_fg8_code_files_key` 涵蓋 scope、大小寫、副檔名、雙數字、首位數字、子目錄與 run_e1／__init__。PASS。 |

## E-1～E-7、H-2／H-3

| Evidence | 獨立核對 |
| --- | --- |
| E-1 | 本次兩輪完整 pytest 通過。worklog §11.7 保留其最終 implementation subject 的完整 `-q` 與 `-q -rxX` 輸出，均 3113 passed；本次 AST 確認無 skip／xfail。 |
| E-2 | worklog §6 原 AC(1)～(9)、S34／S45／SB2-T10／SB2-T12、R-18-1～4 對照保留；§11.4 加入 R-18-5～13、FA closure evidence 與 DA 引用。已逐項對照測試實際內容及本次結果。 |
| E-3 | `tests/test_freeze_manifest.py:1` 的來源說明、`seg`／`synthetic_rows`／`Freeze` 與固定 seed 18：trip ids、長度、秒數、曲率、日期、路徑、雜湊及 grammar 反例均由測試捏造。沒有真實軌跡、家附近座標、私人行程對照或真實騎乘時間；沒有使用公開地標座標。反例中的位置寫法是契約指定的 synthetic 字串，不是資料讀取。 |
| E-4 | `no_network` autouse fixture 在整個新增測試模組將 `socket.socket` 換成拒絕函式；模組 source／AST 不含網路功能。兩輪測試均在此 guard 下通過。本次所有工具操作均為本機。 |
| E-5 | §11.5 的八列既有測試／常數變更與 diff 對應；沒有刪除測試。既有 B1／R1 integration tests 未改且於完整 suite 通過。cycle 1 改掉「要求 path 回顯」的舊斷言，是原 R1-18-02 明定的修正，§10.4 有記錄；本 cycle 未再弱化。 |
| E-6 | §11.7 的 H-2／H-3 self-verification 與突變表存在；本次另核對下面的最低範圍。沒有把 Executor self-verification 稱為 independent audit。 |
| E-7 | 模組、測試與最終 worklog 陳述沒有把保守估計叫 P90／百分位數／覆蓋率，沒有優於 Google Maps 的主張，沒有把 heuristic 說成驗證過；合成測試沒有冒充 E1 Lite／E2。歷史過寬掃描陳述已有 §11.6 明確更正。 |

**H-2 最低核對。** Release-gate metadata 掃描為 0 命中；diff、fixture、records 的本 Ticket 證據可追溯至上述合成來源。產物無第三方傳輸介面、無 GPX reader。隱私裁切／錨點代換在本 Ticket 沒有變更，也不屬本模組的責任；相關既有 tests 於全 suite 通過，本次不把這點擴張成真實資料驗證。結構檢查依 CL-E1-7 L1／L2 加 bounded supplement 判定；L3 的真實來源不由 regex 證明。違反與公開 exception 訊息使用固定欄位／規則／計數，未見輸入回顯。沒有證據顯示本 subject 發生真實私有資料外洩。

**H-3 最低核對。** Fail closed、no partial result、無 fallback、write-once 皆有實際測試；本模組沒有凍結前開啟保留 GPX 的路徑。worklog 保留各階段的實際 subject 與測試數，§11.6 更正過寬宣稱，與最終模組一致。12/5 Gate 不因本 Ticket 通過而整體滿足：G-4、G-7～G-11 及正式執行仍需要 acceptor；G-5／G-6 依原 DA／acceptor 處置，G-13 的 E2 前提仍未由本 Ticket 解決。AB-11／AB-13 只有此 Ticket 的分配部分受到本次審查，不宣告整體 PASS、phase acceptance 或 release。

既有 concern C-18-5 的處置維持：未來版本／檔名不合 FG-6／FG-8 時依 CL-E1-7 §3.3 補充 4 改名或 route DA；owner 為 Design Authority 與後續 #19／#22／#23 Executor。這是既有契約的 follow-up，沒有新增 non-blocking finding 或延長 cycle。

## NOT VERIFIED 與所需 authority

| ID | 項目、理由與範圍 | Required authority／下一步 |
| --- | --- | --- |
| NV-1 | 真實研究用配速表、衍生路段表、保留清單雜湊相符性、真實值的 provenance、真實凍結清單與其 commit：**NOT VERIFIED／BLOCKED**。沒有 RB-7 路徑授權；未讀私有資料，未嘗試取得。正式 E1 Lite／E2 **NOT RUN**。 | **acceptor**（RB-7、OC-1 §4.2；依 SPEC-E1 §5 的真實資料 Gate 授權）。不阻擋合成範圍的 #18 audit。 |
| NV-2 | 本次 Codex 全部 turns 的精確 model／effort／sandbox、session id 與存取核對：**NOT VERIFIED by this reviewer**。受審 run record §6 只到事件 18，尚沒有本次 cycle 2 R1 dispatch／回收 binding row；先前 cycle 的核對不能替代。 | **dispatcher／Orchestrator**，依 Bindings §3.3(3) 補登當次事件、核對唯一新增檔案與 hash 後才正式採用本 record。Reviewer 不得為此讀 worktree 外 rollout，也沒有自證已通過 binding。 |
| NV-3 | Executor 歷史 44＋23＋23 個突變的原始 scratchpad scripts／logs、舊模組重跑的 51／351 failures：**NOT VERIFIED**。它們不在本 subject，未存取其他 checkout 或 scratchpad。worklog 有具體 self-verification 方法與結果，但本次不把那些數字當成自己重跑。 | **Executor** 提供原始 evidence；**Orchestrator** 保留引用。本次 closure 另有兩輪完整 pytest、獨立反例與十項記憶體突變證據，不以歷史 scratchpad 證明通過。 |
| NV-4 | #19 的取值來源、#22／#23 的 parser 重用、E2／routing 使用端、跨全部 SPEC-E1 Tickets 的整合及其他平台 Python 行為：本次 **NOT VERIFIED**，超出 Ticket #18 與本地 Python 3.11.2 的 audit scope。 | 各後續 Ticket Executor／Reviewer；SPEC-E1 的 SIA／DA phase acceptance。沒有用本 Ticket PASS 代替它們。 |

只有指定的本檔由 Reviewer 新增；沒有修改實作、測試、worklog、契約或 gate，沒有 stage／commit／push，沒有任何網路服務呼叫。判斷：本 subject 在 #18 的授權與合成驗收範圍內沒有 blocking finding；正式 audit 採用仍依 NV-2 的 dispatcher 核對。

Verdict: PASS
