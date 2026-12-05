# Issue #18 — cycle 1 / Alternate Independent Review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，AB-11、AB-13）→ SPEC-E1 v1（`decisions/derivation-spec-e1.md` 第 4.3 節 FM-1～FM-8、第 6.0 節、第 6.2 節 E1-2、第 8.1 節 SE1-AC6、第 13 節）＋ CL-E1-1（`decision-20261118-issue17-c171.md` R-18-1～R-18-4）＋ CL-E1-4、CL-E1-5（`decision-20261118-issue18-c181.md`，SHA-256 `6e57d510…1ac7ab`）→ Issue #18。Issue 原文採派工指定的 scratchpad 檔，自行計算 SHA-256 為 `b018ec524785a498640c7933b7dd91f260fa2505e20c43c83e8c4d985d52ae5a`，與派工內容相同；沒有連線取回 Issue |
| Subject | branch `oc1-run3-e1-rte`，commit **`e1208772ff58c48d8337cc5a698d4030cd371729`**（R2 的 subject）；BASE **`292150c5e03d5b5cd1511e2324ee26884c37d39e`**；實作 commits `ef73b0e4c0bef98bec5c4cd4ab24cfd4c85e7a15`、`626e0c0b195ed4f1c528fa909fe2d7ca0ae010e4`。`git diff --stat 292150c e120877 -- src tests experiments app pyproject.toml DESIGN.md README.md` 只有 `src/moto_copilot/contracts/freeze_manifest.py`（787 行）與 `tests/test_freeze_manifest.py`（1276 行）；`626e0c0..e120877` 只動 `docs/governance/records/**`。主 checkout HEAD `a5d6363`，`e120877..a5d6363` 只有 R2 record 與 run record（record-only） |
| Audit kind | **Alternate Independent Review，cycle 1**（治理 §4.4；本 cycle 唯一一次）。不是 R1 的重跑，不是 Spec Integration Audit，不是 Final Adjudication |
| Role | `alternate_reviewer`（`gov-alternate-reviewer`） |
| 日期／高風險類別 | 2026-11-19（Asia/Taipei）；H-2、H-3（`decision-20261117-high-risk-categories.md` 第 5 節） |
| 輸入的 audit records | R1 `audit/issue-18-c1-r1.md`（SHA-256 `f51be955…aec2ed`，`Verdict: BLOCKING`）；R2 `audit/issue-18-c1-r2.md`（SHA-256 `17643b07…10e3bf`，`Verdict: BLOCKING`）。兩者的雜湊與 run record 第 6 節事件 11、13 記載的相同 |

## Assurance

| (a) Context independence（治理 §2.3 四項 properties） | (b) 實際 model 與 diversity |
| --- | --- |
| **Independent context**：fresh context 的 `gov-alternate-reviewer` 派工；沒有繼承 Executor、Primary Reviewer 或派工者的對話。讀過的 R1、R2 record、worklog（第 4、10 節）、run record（第 6 節）與 DA 的 decision records 都當成待驗證主張；下文每一項結論都來自自己讀的原始碼、diff、契約條文，以及自己執行的測試與記憶體內探測 | **Executor**：`claude-opus-5-5`／`high`（run record 第 6 節事件 9：agentId `a79072292b8a2a1ee`，74 則；事件 12：同一 agent，137 則；派工者的核對紀錄） |
| **Verifiable binding**：有效 mapping 是 Bindings 第 3.1 節 F-AR 的 Fable 5.2／`high`（O-5；E-AR 不採用）。當次 binding 由派工者依 Bindings 第 3.6 節以 subagent transcript 核對全部 assistant 訊息，並記入 run record 第 6 節接續事件 13 的事件。**寫本 record 時 run record 還沒有本次派工的事件；見 NV-A2。** 本 record 不以自述代替該核對 | **Primary Reviewer**：Codex `gpt-6.1-sol`／`high`／`workspace-write`（run record 第 6 節事件 11〔R1〕、事件 13〔R2〕；派工者的 rollout 核對紀錄。本 Reviewer 沒有讀 rollout） |
| **Autonomous access**：自行在 worktree `C:/Users/yotsu/AppData/Local/Temp/cx18r2`（detached `e120877`）與主 checkout 讀取契約、原始碼、測試、git 歷史，並執行完整 pytest 與探測；沒有受限於派工內容或 Executor 的摘要。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有執行 `experiments/` 的腳本，沒有網路請求，沒有派 subagent | **本 review**：runtime 自述的 model 是 `claude-fable-5-2`（effort 由派工者依 transcript 核對，NV-A2）。三者的 model 不同；Bindings 第 5 節沒有宣告任何 diversity 關係，本 record 只記載這個事實，**不主張 model diversity 帶來的 assurance** |
| **Self-written record**：本檔由本 Reviewer 以自己的 Write 建立，是本次唯一新增的檔案；沒有修改實作、測試、契約、gates 或其他 records，沒有 stage／commit | — |

## 判斷摘要

| Finding（R2 的狀態） | 本 review 的判斷 |
| --- | --- |
| **R1-18-01**（R2：NOT RESOLVED；High，blocking，H-2；owner Executor） | 殘餘的**事實有效**（自行重現）。**未解決**。但**分類有誤**：它不是 Executor 以 targeted rework 可以結束的 implementation defect，而是**契約語義不足（design／requirement issue）**——FM-4「不含座標」適用於自由字串時，什麼算「形如座標」、由掃描還是由欄位 grammar 承擔，SPEC-E1 與 CL-E1-5 都沒有寫定，而且 R2 要求的讀法與 CL-E1-5 已確認的合法值形狀互相衝突。**Required authority = Design Authority。** 在 DA 寫定之前，本 review 不能判定受審物符合或違反 FM-4，所以不作 closure |
| **R1-18-02**（R2：RESOLVED） | **確認已解決** |
| **R1-18-03**（R2：RESOLVED） | **確認已解決** |
| **R1-18-04**（R2：RESOLVED） | **確認已解決**（另有一項不屬於本 finding 的觀察 OBS-ALT-1） |

## R1-18-01 的殘餘

### 1. 事實：有效，未解決

`src/moto_copilot/contracts/freeze_manifest.py:95` 的 `_COORDINATE_TOKENS` 只有 `[0-9]+\.[0-9]+` 與度數符號，`:456`～`:457` 只以這兩項辨認座標；`manifest_text`（`:778`）與 `write_manifest_once`（`:784`）沿用同一份檢查。

自行探測（探測 A；合成的合格清單，每次只改一欄，以 mock 截住 `write_text_once`，沒有寫出任何檔案）：R2 的三個字串在 R2 所列的 8 處都通過 `manifest_violations`，而且 `write_manifest_once` 都走到寫入函式、JSON 中保留原字串。

```text
A 'lat=24,lon=121' accepted_fields= 8 writer_reached= 8 of 8
A '24,121' accepted_fields= 8 writer_reached= 8 of 8
A '24N 121E' accepted_fields= 8 writer_reached= 8 of 8
```

8 處是 `research_pace.category_scheme`、`research_pace.ingest_version`、`derived_segments.ingest_version`、三個 `file`（`research_pace`、`derived_segments`、`landmarks`）、`analysis_plans.e1.path`、`code.files` 的鍵。R2 對事實的陳述成立。

R1 原本的四個反例與小數、度數符號的形狀已被拒絕，訊息不重複值（探測 D）：

```text
D 'C:\\synthetic-private\\ride.json' accepted= False serialized= False value_echoed= False
D '24.1,121.1' accepted= False serialized= False value_echoed= False
D 'rideT101.json' accepted= False serialized= False value_echoed= False
D 'Data/private/plan.md' accepted= False serialized= False value_echoed= False
```

所以 `626e0c0` 是收緊，不是放寬；R1-18-01 中「特定寫法才擋」「非路徑欄位可放路徑」「`Data/`」「嵌在字串中的 `trip_id`」這幾部分已經修正，剩下的只有「沒有小數點也沒有度數符號的座標」。

### 2. 分類：不是 rework 可解的 implementation defect，而是契約語義問題

R2 的 required fix 是「完成……禁止內容排除，包含沒有小數或度數符號的明示座標」，同時沿用 R1 的限制「不得把 FM-4 改成只禁止特定 regex 的較弱規則」，owner 是 Executor。下列證據顯示這個要求沒有可由 Executor 在契約內完成的 closure 條件。

**(1) 整數座標與 CL-E1-5 已確認的合法值在內容上無法區分。** 研究用配速表表頭的 `category_scheme` 由 `src/moto_copilot/pace/table.py:117`～`:119` 產生，形狀是 `curv-tercile-<整數>-<整數>`，兩個整數是由資料算出的曲率三分位門檻（`table.py:209`、`:213`）；FM-8 第 (3) 項要求清單的 `research_pace.category_scheme` 等於表頭的值；CL-E1-5 的表（`decision-20261118-issue18-c181.md` 第 3 節 D-18-4 列）把這個形狀列為不得誤拒的真實值。自行探測（探測 B）：

```text
B producer category_scheme(24,121)= curv-tercile-24-121
B 'curv-tercile-24-121' accepted= True writer_reached= True
B 'curv-tercile-500000-5000000' accepted= True writer_reached= True
B 'curv-tercile-100000000-200000000' accepted= True writer_reached= True
B 'ingest-b1-24121' accepted= True writer_reached= True
```

`curv-tercile-24-121` 是既有程式對一組門檻的正常輸出，與 R2 的 `24,121` 只差分隔符。任何「兩個可能是緯經度的整數」的內容規則，都會讓某些合法的凍結無法通過 FM-8，與 CL-E1-5「合法輸入不會被誤拒」的前提衝突；不擋這個形狀，則同一個欄位就能放進整數座標。第二、三行是純整數的高精度寫法（以公尺為單位的投影座標、乘以 10⁷ 的整數度；數值是捏造的整數，不是任何真實位置）：它們在語法上就是合法的 `category_scheme`。也就是說，「以內容辨識並排除一切整數座標」與「接受 `curv-tercile-<整數>-<整數>`」不能同時成立；要取捨哪一邊，是契約語義，不是 HOW。

**(2) 「明示座標」沒有契約上的邊界，逐一補樣式不會收斂。** 自行探測（探測 C；全部是捏造或教科書範例的字串）：`N24E121`、`lat24lon121`、`24n121e`、`x24y121`、`24 121`、`24_121`、`24;121`、geohash 形（`geo-u4pruyd`）、Open Location Code 形（`8FVC2222+22`）、以文字拼出的數字，放進 `research_pace.ingest_version` 全部 `accepted= True writer_reached= True`。Executor 即使補上 R2 的三個形狀，上列仍然通過；下一位 Reviewer 可以依同一個理由再舉一個。R1 的限制又排除了「以一組列舉的樣式作為定義」這條路。同一個 root cause 已在 R1、R2 各出現一次。治理 §4.5 的進展條件針對的就是這種形態（該條文本身適用於新 cycle 的 R2 之後；這裡只是指出再做一次 rework 不會改變結果，不是主張該條文已被觸發）。

**(3) 契約條文沒有寫定這一點。** FM-4 只說凍結清單「不含 `trip_id`、座標、日期時間、私有路徑」。CL-E1-5 把它對值的適用寫成「掃描**形如**……座標……的值」，並明寫「本裁決不評價這三項的實作與測試是否正確、充分」。DA 當時讀的是 `ef73b0e` 的樣式（小數點後至少 4 位），「合法輸入會不會被誤拒」一欄只核對了兩組整數不會形成日期，沒有處理整數座標。因此：「形如座標」包含哪些形狀、掃描是完整性保證還是有界的防線、其餘的保證由誰承擔（欄位的合法 grammar、生產者 E1-3 的取值來源〔R-19-6〕、或其他機制），都沒有 accepted 的答案。Executor 讀成「小數或度數符號」（worklog 第 10.3 節），R2 讀成「任何寫法的座標」；兩者都是對未寫定語義的補充。

**(4) R1 與 R2 的 record 自己也把關鍵的補救指向 DA。** R1：「若需要收緊版本字串等欄位的合法 grammar，route DA 固定語義，不由 Reviewer 制定新 grammar」。R2：「若需要改定合法 grammar，route Design Authority，不由 Executor 或 Reviewer 自行變更契約」。依 (1)，不改定 grammar（或不界定掃描的範圍）就沒有辦法滿足 required fix；所以這個條件句的前件已經成立。

**(5) 專案在相近的問題上已有「內容檢查是有界的」這種設計立場，但沒有寫到 FM-4。** `DESIGN.md` §4.1 對行程描述送出前的檢查寫明「這個檢查只能擋下常見的寫法，產品不宣稱行程描述一定不含私人地址」（SPEC-001 7.12）。這說明兩種讀法在本專案都是可能的設計選擇；本 review 不據此替 FM-4 選擇，選擇權在 DA。

依治理 §4.2，契約語義不足時 Reviewer 必須提出具體 ambiguity 並 route 至 Design Authority，不得自行補寫 requirement；契約不足是 routing signal。依治理 §4.3 末段與 §4.5，爭議實質涉及設計語義時先交 Design Authority。

### 3. 對 R2 的 severity、blocking 與 owner 的判斷

- **Owner／remedy：有誤。** 「owner = Executor、targeted rework」不成立，理由如第 2 節。Executor 若照 required fix 自行擴充樣式，等於由 Executor 決定「座標」在自由字串中的定義，或自行收緊欄位 grammar；兩者都超出 Executor 的權限（治理 §2.4）。CL-E1-5 另規定合法值被誤拒時的處置是改名或 route 至 DA；`category_scheme` 是算出來的值，不能改名，只剩 route 至 DA。
- **Severity／blocking：本 review 不確認，也不推翻。** R2 的 High／blocking 建立在「FM-4 要求以內容排除一切寫法的座標」這個讀法上。這個讀法是否就是契約，依第 2 節屬 DA。在該讀法下這是高風險類別 H-2 的契約違反；在「掃描是有界的形狀清單」的讀法下，現行實作可能已符合，或只差 DA 指定的若干形狀。本 review 沒有依據替 DA 選擇其中之一，因此**不把這項 finding 判為已解決或無效，也不作 audit closure**。
- **實質風險的範圍（事實，供後續 authority 使用）**：(a) 本 finding 與 R1、R2 都沒有主張真實私有資料已外洩；本 review 也沒有發現這種跡象，所有反例都是合成字串。(b) 受審 subject 中還沒有任何產生凍結清單的程式（`git ls-files experiments/e1_lite` 只有 `ANALYSIS_PLAN.md`；E1-3 是 #19），真實的凍結清單是 BLOCKED（W-E1-FREEZE，acceptor）。(c) R2 的三個例子是整數度，解析度約 100 km 等級；但依第 2 節 (1)，不帶小數點的寫法不限於整數度，所以不能只以這三個例子的精度評估整類風險。

### 4. 需要 Design Authority 寫定的具體 ambiguity（AQ-ALT-1）

**Required authority = Design Authority。** 本 review 只列出問題與已核對的限制條件，不提出設計。

1. FM-4「凍結清單不含座標」適用於生產者自由填寫的字串（CL-E1-5）時，E1-2 的結構檢查必須保證到什麼程度：是「排除一份寫定的形狀清單」（若是，清單為何，是否包含帶標籤的緯經度、半球字母、整數對等），還是「以每個欄位的合法 grammar 排除其餘內容」（若是，`research_pace.category_scheme`、兩個 `ingest_version`、三個 `file`、`analysis_plans.e1.path`、`code.files` 的鍵各自的 grammar 為何），或兩者並用。
2. 上一項的答案如何與下列已 accepted 的事實並存：`category_scheme` 的合法形狀是兩個由資料算出的整數（`curv-tercile-<整數>-<整數>`，CL-E1-5 列為不得誤拒）；FM-4 末句把 `research_pace` 的數值定為「設定值，不是位置資訊」；C-18-4（worklog 第 10.8 節：現行掃描已拒絕 `ingest-0.3` 這類含小數的版本字串）。
3. 同一個問題對 FM-4 的其他禁止內容（`trip_id`、日期時間、私有路徑）是否採同一種保證方式。現行實作對它們同樣是形狀掃描；本 review 沒有重新審查這幾項，只指出語義問題是共通的。
4. SE1-AC6（「凍結清單……不含 `trip_id`、座標、日期時間、檔名或私有路徑」）在 SIA 中以什麼證據判定，應與第 1 項一致。

DA 寫定之後，現行實作是否符合、是否需要修改，依該 ruling 判定；那不是本 review 的結論。

### 5. 附帶：worklog 的陳述超出證據

Worklog 第 10.3 節寫「掃描的樣式放寬到『形狀』而不是特定寫法」，第 10.7 節末的 H-2 摘要寫「以形狀而不是特定寫法判定」。自行核對的結果是：座標只以「小數」與「度數符號」兩個形狀判定（第 1 節）。這兩句陳述應限縮為實際檢查的形狀；`freeze_manifest.py:448`～`:449` 的 docstring 寫「no … coordinate … in any free string」同樣比實作寬。是否修改、如何修改，隨 AQ-ALT-1 的 ruling 一併處理（owner：Executor；不另成 finding）。違反訊息本身（`:457`）如實寫了「a decimal number or a degree sign」。

## R1-18-02、R1-18-03、R1-18-04：RESOLVED 的確認

**R1-18-02（code mismatch 例外回顯路徑）——已解決。** `freeze_manifest.py:694`～`:716` 的三種訊息只有固定句與計數，`details` 為空。自行以本 worktree 真實的 FM-6 範圍（11 個檔案）探測，hash-read 以記錄器取代：

```text
02/03 added  : code_mismatch | reads= 0 | msg= ... the FM-6 file set differs from the manifest: 1 file(s) not recorded, 0 recorded file(s) missing | leak= False details= []
02/03 missing: code_mismatch | reads= 0 | msg= ... 0 file(s) not recorded, 1 recorded file(s) missing | leak= False details= []
02/03 changed-first: code_mismatch | reads= 1 of 11 | msg= ... a file of the FM-6 scope differs from the manifest (rule T) | leak= False details= []
02 list-error: code_mismatch | ... the FM-6 code scope cannot be listed
```

新增與消失的路徑含合成的 `T101`、日期片段，訊息都沒有帶出。另逐一讀過模組內每一個 `FreezeVerificationError`／`FreezeManifestFormatError` 的訊息組成（`_key_violations`、`_check_header`、`_read_bytes`、`_frozen_file`、`_parse_object` 等）：只插入固定的欄位名、允許的鍵名、索引與計數，沒有插入輸入值。契約 validator 的訊息只放在 `details`，class docstring 註明不得印到公開輸出；這一點與 R2 的說明一致，使用端（E1-3、E1-6、E1-7）是否遵守屬各該 Ticket 與 SIA。

**R1-18-03（先讀完才比較）——已解決。** 上列輸出：集合不符（多、少）讀 0 個檔；首檔不符只讀 1 個；另測末檔不符讀 11 個、全部相符讀 11 個且不拋出。`verify_freeze`（`:719`～`:743`）依序為配速表（讀、雜湊、解析、外形、表頭）→ 衍生路段表 → 契約與列 → 計畫 → 程式；自行以記憶體內的兩張表探測，配速表不合格的 90 個案例中 88 個只讀配速表就停止；另外 2 個是把 `trip_ids` 改成外形合格但內容不符的陣列（`[]`、`["T101"]`），會再讀衍生路段表後以專用例外停止，這是契約 3 的驗證需要衍生列的正常順序，不是缺陷。衍生路段表不合格的 78 個案例都沒有讀計畫或程式。

**R1-18-04（不合格的 JSON 值越過專用例外）——已解決。** 自行探測：衍生路段表每個欄位 × 6 種不合格值（`[]`、`{}`、`["T101"]`、`10**400`、巢狀陣列、巢狀物件）共 78 案，配速表表頭與類別每個欄位 × 同 6 種共 90 案，全部以 `FreezeVerificationError` 停止，訊息不含 `T101`：

```text
04 derived fields x bad values: 78 non_dedicated= 0 msg_leaks_T101= 0 read_beyond_two_tables= 0
04 pace fields x bad values: 90 non_dedicated= 0
```

另測 18 種檔案層與清單層的不合格輸入（衍生表不是陣列、列不是物件、重複鍵、`NaN`、非 UTF-8、巢狀 50000 層、配速表表頭是陣列、配速表頂層是陣列；清單的 `margin_coeff`＝`10**400`、`n_rows`＝`10**400`、`code.files`／`research_pace` 是陣列、`file`／`method` 是物件、`margin_basis`／`data_origin` 是陣列、`route_snapshots` 含陣列、`landmarks.list_basis` 是物件）：全部是 `FreezeManifestFormatError(invalid_manifest)` 或 `FreezeVerificationError(unreadable／derived_rows_mismatch)`，清單不合格時讀取次數為 0。R1 的兩個原始反例（`trip_id: ["T101"]` → 專用例外；`margin_coeff = 10**400` → 違反清單）都在其中。

三項的修正沒有改動既有 `contracts`：`git diff --exit-code 292150c e120877 -- src/moto_copilot/contracts/__init__.py src/moto_copilot/contracts/schemas.py src/moto_copilot/contracts/validate.py tests/test_contracts.py tests/test_integration_b1.py tests/test_integration_r1.py` exit 0。

## 回歸

| 檢查 | 結果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider -rxXs`（worktree `cx18r2`，`PYTEST_DEBUG_TEMPROOT`＝worktree 內 `.venv/tmp`，`PYTHONDONTWRITEBYTECODE=1`） | **exit 0；`2722 passed in 59.50s`**；沒有 xfail、xpass、skip 的摘要列 |
| 合法值形狀沒有被誤拒（探測 E） | `ingest-b1-1`、`curv-tercile-120-450`、`curv-tercile-80-250`、`research-01.json`、`derived_public.json`、`landmarks.json`、`experiments/e1_lite/ANALYSIS_PLAN.md`、本 worktree 真實的 11 個 FM-6 路徑：`manifest_violations == []`。另以記憶體內的合成兩表（`ingest-b1-1`、既有 `build_pace_table` 的表頭）執行完整的 `verify_freeze`：回傳 9 個合成列 |
| Subject 的識別 | `git rev-parse HEAD`＝`e120877…`；`git show e120877:<path> \| sha256sum`：模組 `c9039027…056e75`、測試 `bcad276f…b042c1`，與 worklog 第 10.6 節相同。Worktree 的工作檔因 `core.autocrlf=true` 是 CRLF（位元組雜湊不同），`git diff --quiet` 無差異；測試執行的是同一內容 |
| 探測前後的 worktree | `git status --short` 只有 R2 留下的 `?? docs/governance/records/audit/issue-18-c1-r2.md`；本 review 沒有在 worktree 建立任何檔案 |

## 觀察（不屬於 R2 後剩餘的 finding，不影響上列判斷）

**OBS-ALT-1 — JSON 的溢位數值字面（例如 `1e999`）被解析成無限大並通過 `verify_freeze`。** 核對 R1-18-04 時看到：`_strict_json`（`:524`～`:531`）以 `parse_constant` 拒絕 `NaN`／`Infinity` 這幾個字面，但 Python 的 `json` 會把 `1e999` 解析成 `inf`，不經過 `parse_constant`；`_is_safe_scalar`（`:598`～`:611`）接受任何 float。自行探測（合成兩表，雜湊正確）：

```text
e120877 derived length_m = 1e999 -> RETURNED | first row value=inf
e120877 derived moving_time_s = 1e999 -> RETURNED | first row value=inf
e120877 derived curvature_deg_per_km = 1e999 -> RETURNED | first row value=inf
ef73b0e derived length_m = 1e999 -> RETURNED | first row value=inf
```

- 這在 `ef73b0e` 就存在，不是 `626e0c0` 的修正引入或暴露的；也不屬於 R1-18-04 的主張（R1-18-04 是「不合格的值以一般例外越過專用介面」，這裡是值被接受）。清單本身的數值不受影響：自行探測，`margin_coeff` 解析成無限大時 `_is_finite_number`（`:215`～`:223`）回傳 False，`_research_pace_violations` 回報「is not a finite number」。
- 相關條文：CL-E1-4 寫公開版衍生路段表「不允許重複鍵、`NaN` 或無限大（E1-2 的嚴格 JSON）」。
- 實際影響有限：`json.dumps(allow_nan=False)` 不會寫出這種字面（R-19-4），只有手寫的表且清單記錄了它的雜湊時才會發生。
- 本 review 不重跑 R1、不開新的 round，因此**不把它列為本 cycle 的 finding，也不給 severity**。處置由 Orchestrator 依治理 §2.4 route：需要判定它是否違反 CL-E1-4 的是 Reviewer（SPEC-E1 的 SIA 或之後的 audit），需要解釋 CL-E1-4「無限大」是否涵蓋溢位字面的是 Design Authority。

## NOT VERIFIED 與 required authority

- **NV-A1 — 真實騎乘資料、真實保留清單、正式凍結：NOT VERIFIED；required authority = acceptor。** 本 run 沒有 RB-7 的路徑授權；沒有讀取任何私有資料。真實的研究用配速表、衍生路段表、`category_scheme` 與 `ingest_version` 的實際值、G-4、G-7～G-11 都沒有核對。正式 E1 Lite／E2 **NOT RUN**。本 record 的全部探測都是合成資料，不是 E1 Lite 的結果。
- **NV-A2 — 本次派工的 runtime binding：NOT VERIFIED by Reviewer；required authority = 派工者（Orchestrator）。** 依 Bindings 第 3.6 節以 subagent transcript 核對全部 assistant 訊息的 (model, effort) 是否只有 (`claude-fable-5-2`, `high`)，並記入 run record。這是採用本 record 的條件，不是 finding。
- **NV-A3 — R1、R2 的 Codex binding 與存取紀錄：沒有自行核對**；引用 run record 第 6 節事件 11、13 的派工者紀錄。
- **NV-A4 — Executor 的突變執行（44＋23 種）與「以 `ef73b0e` 重跑得 51 failures」：NOT VERIFIED；evidence owner = Executor。** 腳本與輸出不在受審 subject 內。本 review 的結論不依賴它們。
- **沒有重新審查的範圍**：AC(1)～AC(9) 的逐條核對、R-18-1～R-18-4、E-1～E-7 的完整核對屬 R1／R2，本 review 依治理 §4.4 不重跑；只執行了完整 pytest 作為回歸，並核對了與剩餘 findings 直接相關的程式路徑。

## 執行的指令

- 讀取：Bindings m3 全文；治理本文 §2.3～§2.5、§4.2～§4.6；`derivation-spec-e1.md` 第 4.3、4.4、8、9、10、13 節；`decision-20261118-issue18-c181.md` 全文；`decision-20261117-high-risk-categories.md` 第 3～8 節；`decision-20261118-issue17-c171.md` 的 R-18-\*、R-19-\* 列；R1、R2 record 全文；worklog 第 4 節、第 10.1～10.6 節、第 10.7 節的開頭與末段（H-2／H-3 摘要）、第 10.8 節；run record 第 5～8 節；Issue #18 原文；`freeze_manifest.py` 全文（`e120877`）；`tests/test_freeze_manifest.py` 第 1～120 行與第 960～1276 行；`contracts/schemas.py`、`pace/table.py`、`ingest/segments.py` 的相關行；`DESIGN.md` 中「凍結清單」的相關行；`outcome-contract.md` 的 AB-11、AB-13。
- `git rev-parse`、`git status --short`、`git log --oneline`、`git diff --stat`／`--name-only`／`--exit-code`／`--quiet`、`git ls-files experiments/e1_lite`、`git show e120877:<path> | sha256sum`、`git show ef73b0e:src/moto_copilot/contracts/freeze_manifest.py`（只在記憶體內載入作 OBS-ALT-1 的前後比較）、`git config core.autocrlf`、`sha256sum <明確檔案>`、`grep -n <pattern> <明確檔案>`、`sed -n`／`awk`（讀取指定行）。
- 一次完整 pytest（見「回歸」）。
- 四次 `.venv/Scripts/python.exe - <<'EOF' … EOF`（stdin 腳本；只用標準函式庫、受審模組與既有的 `pace`／`ingest` 函式；合成資料；以 `unittest.mock.patch` 取代讀寫函式；沒有建立任何檔案；前三次另把 `socket.socket` 換成會拋錯的 guard）：探測 A～E、R1-18-02～04 的探測、OBS-ALT-1 的前後比較、`margin_coeff` 為無限大的單項確認。另有一次因 shell 的 `&&` 串接提前中止而沒有執行到 Python 的嘗試，已單獨重跑。
- 沒有執行 `experiments/` 的腳本、沒有使用 `git status --ignored`、沒有任何 git 寫入操作、沒有網路請求。

## 結論

R1-18-02、R1-18-03、R1-18-04 已解決。R1-18-01 的殘餘事實成立而且未解決；它實質上是契約語義問題（AQ-ALT-1），**required authority = Design Authority**，不是 Executor 的 targeted rework。本 review 不重新設計、不作 Final Adjudication；依治理 §4.4，Alternate Review 之後仍有未解問題，後續依治理 §4.3 末段、§4.4、§4.5 處理（H-2 的 blocking finding 不得由 Final Adjudicator 單獨 defer）。本 record 只涵蓋 Issue #18 的 cycle 1，不代表 SPEC-E1 的 SIA closure、phase acceptance 或 AB-11／AB-13 的完成。

VERDICT: UNRESOLVED (R1-18-01)
