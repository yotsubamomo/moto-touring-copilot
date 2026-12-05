# Decision record — #18 的 Q-DA-18-1（E-DA/D2，不作裁決）與 Q-DA-18-2（CL-E1-6：非有限數值）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue18-qda`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；有效 mapping 依 Bindings 第 3.1 節為預設 mapping；binding 由派工者依第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`，依 FA ruling `docs/governance/records/decisions/ruling-20261119-issue18-c1.md` 第 3.2 節派 Q-DA-18-1（＝ Alternate 的 AQ-ALT-1）與 Q-DA-18-2（＝ OBS-ALT-1 的語義部分） |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）。Q-DA-18-2 的裁決是 clarification **CL-E1-6**（治理 §5.3 第 2 類），同日追加到 `derivation-spec-e1.md` 第 13 節；既有文字沒有改動 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `6af8ed10a16d9416aee3ca8d031e3562215acf96`；#18 cycle 1 的受審 subject `e120877`（程式與測試 subject `626e0c0`）；`git diff --stat e120877 HEAD -- src tests` 為空；寫作前 `git status --short` 為空 |
| 依據的條文 | 治理 §1.2、§2.4、§2.5（capability escalation）、§3.4、§3.6、§4.5、§5.3；Bindings m3 第 2.6 節（RB-7）、第 3.1 節（F-DA\*）、第 3.2 節（E-DA：(D1)、(D2)）、第 7 節；`derivation-spec-e1.md` FM-4、FM-8、第 6.2 節（E1-2，H-2、H-3）、第 8.1 節 SE1-AC6、第 13 節 CL-E1-1～CL-E1-5；`decision-20261118-issue18-c181.md`（CL-E1-4、CL-E1-5）；FA ruling 第 2～4 節 |

## 0. 結論摘要（供 FA ruling 第 3.3 節機械判定）

| 問題 | 本 record 的處置 | **#18 是否需要修改** |
| --- | --- | --- |
| **Q-DA-18-1**（FM-4「不含座標」對自由字串的範圍與保證方式） | **不作裁決。** E-DA/D2 成立（第 1 節）：需要以 escalated mapping（Bindings 第 3.2 節 E-DA：Fable 5.2／`xhigh`）重派這個問題 | **本 record 不判定**；由 escalated DA 的 decision record 寫明 |
| **Q-DA-18-2**（CL-E1-4 的「無限大」是否涵蓋溢位字面） | **裁決：涵蓋**（CL-E1-6，第 2 節） | **需要修改**（R-18-5～R-18-8，第 2.3 節） |

**分支指示：(a)。** FA ruling 第 3.3 節：「對 Q-DA-18-1 或 Q-DA-18-2 任一項，要求 #18 的實作修改」即為分支 (a)；Q-DA-18-2 已要求修改。

**但 cycle 2 的 rework 現在還不是 implementation-ready**（治理 §3.4：「Parent Spec 若仍將必要設計留待下游決定，不得……視為 implementation-ready」）：FA ruling 第 3.4 節的實質改變第 1 項、closure 證據第 1、2、4 項都依 Q-DA-18-1 的語義而定，而那個語義在本 record 中刻意沒有寫定。因此 **#18 的 cycle 2 rework 必須等 escalated DA 對 Q-DA-18-1 的 decision record 存在之後才派工**，Q-DA-18-2 的修改（R-18-5～R-18-8）與 Q-DA-18-1 的修改在同一次 rework、同一個 cycle 2 中完成。這也符合 FA ruling 第 3.1 節第 3 點的理由：只修 Q-DA-18-2 就開 cycle 2，會讓 R1-18-01 在沒有確定語義的情況下再審一次，浪費唯一可用的 rework cycle。

**Boundary 與 accepted 語義。** Q-DA-18-2：在 OC-1 boundary 內，不改變 accepted 語義（第 2.4 節）。Q-DA-18-1：本 record 不作 boundary determination（屬被 escalate 的問題本身）；它不是「無法確立 boundary」的 fail-closed，而是能力升級，所以 **不是分支 (c)**。若 escalated DA 也無法確立，屆時由該 record 依治理 §1.2 fail-closed 至 acceptor。

## 1. Q-DA-18-1：E-DA/D2，不作裁決

### 1.1 Trigger

**`E-DA/D2`**：本 DA 對同一問題的先前決定，已被經 route 的 Reviewer finding 以證據實質爭議，並由 FA ruling 確認該證據。

- **先前的決定。** `decision-20261118-issue18-c181.md` 第 3 節（CL-E1-5）D-18-4 列：本 DA 把「對生產者自由填寫的字串掃描形如……座標……的值」寫成 FM-4 的適用（「是同一條規則對值的適用」），並在「合法輸入會不會被誤拒」欄斷言既有真實值都不會被誤拒——其中對 `category_scheme`（`curv-tercile-<整數>-<整數>`）只核對了「兩組數字，不會形成 `YYYY-MM-DD`」。
- **以證據實質爭議。**
  - R2（`audit/issue-18-c1-r2.md`，R1-18-01 殘餘）以 FM-4 與 CL-E1-5 為依據，主張自由字串必須排除「沒有小數或度數符號的明示座標」（`lat=24,lon=121`、`24,121`、`24N 121E`），並保留 R1 的「不得把 FM-4 改成只禁止特定 regex 的較弱規則」。
  - Alternate（`audit/issue-18-c1-alt.md` 第 2 節 (1)～(3)、第 4 節 AQ-ALT-1）以探測 B 證明：`pace.category_scheme(24, 121)` 的正常輸出 `curv-tercile-24-121` 與整數座標在內容上無法區分。所以 R2 的讀法與 CL-E1-5「不會誤拒」的前提不能同時成立。Alternate 並明確指出：CL-E1-5「不會誤拒」一欄沒有處理整數座標；CL-E1-5 也沒有寫定「形如座標」的範圍與保證方式。探測 C 另列出 10 種通過的寫法。
  - FA ruling 第 2.3 節 B 列獨立重現（`curv-tercile-25-120` 是 `build_pace_table` 可以實際產生的形狀），並在第 2.3 節結論 2 寫明「Alternate 第 2 節 (1) 成立」。第 3.2 節末段把是否提出 E-DA 交給本 DA。
- **為什麼是「同一問題」。** Q-DA-18-1 問的是「形如座標」包含什麼、由什麼機制保證；這正是 CL-E1-5 D-18-4 所用的詞與所作的判斷（掃描就是 FM-4 對值的適用，而且不會誤拒合法值）。被爭議的不是附帶事項，而是該判斷的前提。

依 Bindings 第 3.2 節與本 definition 的 capability escalation 規則：D2 成立時，DA 寫明 trigger、問題與理由，**對該問題不作裁決**，回報需要 escalation。本 record 依此處理，不以「我認為可以裁決」略過 trigger。

### 1.2 需要 escalated DA 裁決的問題（原樣轉交，並補上本 DA 已核對的事實）

問題本身依 FA ruling 第 3.2 節 Q-DA-18-1 第 1～6 項與 Alternate 第 4 節第 1～4 項，不改寫。本 DA 另外核對了下列事實，供 escalated DA 使用（這些是事實，不是設計建議）：

1. **受影響的自由字串欄位。** `e120877` 的 `_FREE_FIELDS` 與 `_free_strings` 涵蓋：`data_origin`、`research_pace` 的 `pace_version`、`file`、`category_scheme`、`margin_basis`、`method`、`ingest_version`；`derived_segments` 的 `file`、`version`、`ingest_version`；`landmarks` 的 `file`、`list_basis`；`analysis_plans.e1` 的 `plan_id`、`path`；`code.files` 的鍵。這些欄位中，`data_origin`、`margin_basis`、`method`、`derived_segments.version`、`landmarks.list_basis` 已經是列舉或固定值；`pace_version`（`^research-[0-9]{2,}$`）與 `plan_id`（`E1-AP-v<N>`）已有格式。真正開放的只有 `category_scheme`、兩個 `ingest_version`、三個 `file`、計畫路徑與 `code.files` 的鍵。
2. **既有值的來源。** `ingest_version` 由 `IngestParams` 寫死，預設是 `ingest-b1-1`。`category_scheme` 由 `pace.table.category_scheme(c1_max, c2_max)` 產生；在 `build_pace_table` 中，兩個整數是 `tercile_thresholds` 四捨五入到 5 的倍數的結果（FA ruling 第 2.2 節）。
3. **其他核對已經提供的保證。** FM-8 第 (3) 項要求清單的 `category_scheme` 等於配速表表頭；`verify_code_fingerprint` 要求 `code.files` 的鍵集合等於依 FM-6 規則在 repo 中列出的集合；`_check_plan` 讀取計畫路徑上實際存在的檔案；三個 `file` 依 FM-4 是不含目錄的檔名。這些是**核對時**的保證；`manifest_violations`、`manifest_text`、`write_manifest_once` 是**寫入前**的結構檢查，兩者的時點不同。
4. **生產者。** 寫出凍結清單的是 E1-3（#19），還沒有實作；R-19-6 已要求它選的檔名通過 E1-2 的檢查。真實凍結（W-E1-FREEZE）是 BLOCKED（acceptor，RB-7）。
5. **上位約束。** 本 repo 對位置資訊的上位規則，是 root `CLAUDE.md` 與 Bindings RB-7：私有資料與由它導出的位置資訊不得進 git。FM-4 是 SPEC-E1（DA）把這條規則適用在凍結清單上的 derived 條文。escalated DA 的答案若會減弱 RB-7 所要求的保證，就可能涉及 accepted 語義（治理 §5.3）；這需要該 DA 自行確立，本 record 不預判。

### 1.3 本 record 對 Q-DA-18-1 沒有做的事

本 record 沒有寫定「形如座標」的範圍、保證方式、各欄位的 grammar、SE1-AC6 的證據標準，也沒有寫明 #18 是否要為它修改。CL-E1-5 照原文有效；它的「形如座標」範圍以 escalated DA 的 record 為準（`derivation-spec-e1.md` 第 13 節本次追加的一段寫明這一點）。本 record 也沒有寫定 R1-18-01 是否成立，那仍依 FA ruling 第 3.3 節處理。

## 2. Q-DA-18-2：CL-E1-6——「無限大」涵蓋解析後為非有限值的任何數字

### 2.1 問題與事實

CL-E1-4（`decision-20261118-issue18-c181.md` 第 2.2 節）寫公開版衍生路段表「不允許重複鍵、`NaN` 或無限大（E1-2 的嚴格 JSON）」。`e120877` 的 `_strict_json` 只以 `parse_constant` 拒絕 `NaN`、`Infinity`、`-Infinity` 三個字面。Python 的 `json` 對 `1e999` 這類溢位的數字字面回傳 `inf`，不經過 `parse_constant`。所以這種值會通過 `verify_freeze`（Alternate OBS-ALT-1；FA ruling 第 2.3 節 C1）。

本 DA 以 stdin 探測（只用合成字面，Python 3.11.2）確認：

| 字面 | `json.loads` 的結果 | 是否經過 `parse_float` |
| --- | --- | --- |
| `1e999`、`1E400`、`0.1e310`、`1.8e308` | `inf` | 是 |
| `-1e999` | `-inf` | 是 |
| `1e308` | `1e+308`（有限） | 是 |
| `1e-999` | `0.0`（有限） | 是 |
| 30 位整數 | `int`（有限） | 否（經 `parse_int`） |

`json.dumps(float("inf"), allow_nan=False)` 拋出 `ValueError`：E1 以 `allow_nan=False` 寫出的檔案不會含這種值（R-19-4）。這種值只可能出現在手寫或被竄改、而清單又記錄了其雜湊的檔案中。

### 2.2 裁決（CL-E1-6）

- **語義。** CL-E1-4 與 E1-2 的嚴格 JSON 所說的「`NaN` 或無限大」，指的是**解析後的值不是有限數的任何 JSON 數字**，與寫法無關。包括：`NaN`、`Infinity`、`-Infinity` 字面，以及超出 IEEE 754 binary64 範圍、解析成 ±`inf` 的數字字面（例如 `1e999`、`-1e999`、`1.8e308`）。下溢成 `0.0` 或次正規數的字面、`1e308` 這類有限值，不在此限。超過 float 範圍的整數已由 R1-18-04 的修正處理（`_is_safe_scalar`），本裁決不改變它。
- **依據。** 只有一種合理解讀。CL-E1-4 的目的是讓 E1 計算用到的每一個數都是有限數；拒絕 `Infinity` 字面卻接受解析結果完全相同的 `1e999`，會使這條規則依拼寫而定，沒有任何設計上的理由。同一模組對凍結清單本身已依「解析後是否有限」判定（`_is_finite_number`，FA ruling 第 2.3 節 C4），R-19-4 也以 `allow_nan=False` 禁止寫出非有限值；讀取端用同一個判準才一致。兩種讀法對任何 gate 或 accepted 語義沒有不同的合理後果，不構成 E-DA/D1。D2 也不成立：本 DA 先前沒有就這一點作過決定（CL-E1-4 沒有討論溢位字面），沒有任何 record 推翻或爭議 CL-E1-4；Alternate 與 FA 都只請求解釋。
- **適用範圍。** E1-2 解析的每一份 JSON：凍結清單檔（`read_manifest`、`verify_manifest_file_sha256`）、研究用配速表（表頭與類別）、公開版衍生路段表。另依第 2.3 節，E1 其他程式解析、並據以計算或核對的 JSON 輸入也適用。

### 2.3 #18 需要修改：要求

可以修改的檔案依 FA ruling 第 3.4 節的封閉清單：`src/moto_copilot/contracts/freeze_manifest.py`、`tests/test_freeze_manifest.py`、`docs/governance/records/worklog/issue-18.md`。本裁決不需要修改其他檔案（`contracts/__init__.py`、`schemas.py`、`validate.py`、`CONTRACT_VERSION` 不改）。

- **R-18-5（規則）。** E1-2 的嚴格 JSON 解析必須拒絕解析後不是有限數的任何數字（CL-E1-6），時點是解析當下，在後續任何核對或讀取之前。回報走既有的專用介面，不得以一般例外越過（保留 R1-18-04 的修正）：
  - 凍結清單檔：`FreezeManifestFormatError`，與現行 `NaN` 字面的處理相同。
  - 研究用配速表與公開版衍生路段表：`FreezeVerificationError`，`reason` 為 `unreadable`，在現有的封閉集合內。
  - 訊息不重複值。
  - 做法屬 HOW（例如以 `parse_float` 檢查 `math.isfinite`，或解析後走訪）。
- **R-18-6（公開的嚴格解析函式）。** 把同一個嚴格 JSON 解析（重複鍵、非有限數值、過深的巢狀都是錯誤）以一個公開函式提供，名稱屬 HOW。E1-2 內部使用同一個函式，供 #19、#22、#23 重用（第 2.4 節）。理由同 CL-E1-1「所有核對點使用 E1-2 的同一組函式」：避免各 Ticket 各寫一份而判準不同。
- **R-18-7（測試）。**
  - (a) `1e999` 與 `-1e999` 各自放在下列位置，每一處都以專用例外拒絕，訊息不含該字面：公開版衍生路段表一列的數值欄位（例如 `length_m`）；研究用配速表表頭的一個數值欄位（例如 `margin_coeff`）與一筆類別紀錄的一個數值欄位；凍結清單檔中的一個數值欄位（經 `read_manifest` 與 `verify_manifest_file_sha256`）。
  - (b) 對 `verify_freeze` 的案例，以讀檔計數器證明拒絕之後沒有讀取計畫檔與程式指紋範圍內的檔案（FA ruling 第 3.4 節 closure 證據第 3 項）。
  - (c) 經 R-18-6 的公開函式：`1e308` 與 `1e-999` 不因本規則被拒；`NaN`、`Infinity` 字面與重複鍵照舊被拒。
  - (d) 突變：把解析恢復成只以 `parse_constant` 拒絕（cycle 1 的行為）時，(a) 的測試失敗；還原方式與 worklog 第 10.7 節相同。
- **R-18-8（陳述）。** 模組說明與 worklog 中關於嚴格 JSON 的陳述改為與 CL-E1-6 一致（例如 `_strict_json` 的 docstring 寫「NaN, infinities」時，要包含溢位字面）。E-2 的對照表引用本 record 的 R-18-5～R-18-7。

這些要求與 Q-DA-18-1 的修改在同一次 cycle 2 rework 中完成（第 0 節）；cycle 2 的 R1 依本 record 判定 OBS-ALT-1 是否已處理（FA ruling 第 3.6 節）。

### 2.4 對 #19、#22、#23 的影響

- **#19（E1-3）。** **R-19-8**：R-19-5 讀入私有版衍生路段表時的「`NaN`」依 CL-E1-6 讀作「任何非有限數值」。讀入必須使用 R-18-6 的公開嚴格解析函式。在 R-19-7 加一個案例：輸入含 `1e999` 時，沒有寫出任何檔案。寫出端已由 R-19-4（`allow_nan=False`）保證，不另加要求。
- **#22（E1-6）、#23（E1-7）。** **R-22-5／R-23-5**：
  - 凍結檔的內容只取自 `verify_freeze`（R-22-4／R-23-4），因此自動適用 CL-E1-6。
  - 其他由這兩個程式解析、並據以核對或計算的 JSON 輸入（封存檔、幾何檔，以及地標檔若以 JSON 解析），都必須使用 R-18-6 的公開嚴格解析函式。
  - 每個 Ticket 至少以一個案例證明：含 `1e999` 的輸入在產生任何輸出之前被拒（E1-6 在開啟任何 GPX 之前）。
  - 這兩個 Ticket 自己寫出的 JSON 依 CL-E1-1 只用 LF，並以 `allow_nan=False` 序列化。
- **#17、#20、#21**：沒有影響（#20、#21 是純函式，不解析檔案）。
- **SPEC-E1 SIA**：SE1-AC2、SE1-AC6 的 pack 加入本 record；FA ruling 第 3.6 節的備援，由本 record 第 2.3 節涵蓋。

### 2.5 是否改變 accepted 語義；boundary

**否。** CL-E1-6 只解釋 CL-E1-4（DA 的 derived 設計）中「無限大」一詞，使它與同一模組對清單數值的判準、與 R-19-4 一致；它沒有新增 Must，也沒有改變 OC-1 的 intent、scope、constraints 或 acceptance semantics。屬治理 §5.3 第 2 類，不需要 acceptor。**在 OC-1 boundary 內**（OC-1 §2.1 第 5 項的凍結清單與 E1 程式；不涉及私有資料、網路或付費）。

## 3. 受影響的 work items 與給 Orchestrator 的事項

| 項目 | 內容 | Owner |
| --- | --- | --- |
| Q-DA-18-1 的 escalation | 以 E-DA 的 escalated mapping（Bindings 第 3.2 節：`gov-design-authority`＋`model: fable`、`effort: xhigh`；Fable 5.2）派 fresh DA，只處理 Q-DA-18-1。Pack：FA ruling、R1／R2／Alternate records、`decision-20261118-issue18-c181.md`、`derivation-spec-e1.md`（含第 13 節）、本 record（第 1 節的事實）、受審 subject `e120877`。Escalated mapping 當次不可用時，依 Bindings 第 3.1 節 F-DA\* 的替代規則 | Orchestrator |
| FA ruling 第 3.3 節的分支 | (a)（第 0 節）。cycle 2 的 rework 在 escalated DA 的 record 存在之後才派工；Q-DA-18-1 與 Q-DA-18-2 的修改一起完成 | Orchestrator |
| #18 | R-18-5～R-18-8，加上 escalated DA 對 Q-DA-18-1 的要求 | #18 Executor（cycle 2） |
| #19 | R-19-8 | #19 Executor |
| #22、#23 | R-22-5、R-23-5 | 各 Ticket 的 Executor |
| SIA | 第 2.4 節末項 | Orchestrator |

既有 evidence：#18 cycle 1 的 pytest、突變與 R1-18-02～04 的 RESOLVED 不受影響。cycle 2 必須保留並通過它們（FA ruling 第 3.4 節結果 4）。

## 4. 檔案與執行紀錄

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261119-issue18-qda.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在第 13 節末追加「Clarifications（2026-11-19）」：CL-E1-6 的摘要，以及「CL-E1-5 中『形如座標』的範圍待 escalated DA 寫定」一句；既有文字沒有改動 |

兩個檔案的 SHA-256 記在 Orchestrator 的 run record。

讀過：FA ruling 全文；`audit/issue-18-c1-r2.md` 第 20～84 行（closure 判定與 R1-18-01 殘餘）；`audit/issue-18-c1-alt.md` 第 21～103 行（判斷摘要、R1-18-01 殘餘第 1～5 節）與第 139～154 行（OBS-ALT-1）；`src/moto_copilot/contracts/freeze_manifest.py`（HEAD，與 `e120877` 相同）第 95 行、第 400～470 行、第 515～615 行；`derivation-spec-e1.md`（含第 13 節）；`decision-20261118-issue18-c181.md`；Bindings m3 第 3.1、3.2 節的 E-DA 與 F-DA\* 列；PKG 的 governance map 中 E-DA 的 (D1)／(D2) 定義。

執行：`git rev-parse HEAD`（`6af8ed1`）、`git status --short`（空）、`git log --oneline -8`、`git diff --stat e120877 HEAD -- src tests`（空）；stdin 探測（第 2.1 節，只用合成字面，沒有寫入任何檔案）；寫完之後 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，結果見回報。沒有讀取、列出或搜尋 `data/`，沒有執行 `experiments/` 下任何腳本，沒有讀 `.env`，沒有網路請求，沒有使用 `git status --ignored`，沒有讀寫 scratchpad 的檔案；沒有修改實作、測試、worklog、`DESIGN.md` 或 `docs/spec/`；沒有派工任何 subagent；沒有 commit。

Decision: Q-DA-18-1——E-DA/D2，不作裁決，需要以 escalated mapping 重派；#18 是否為它修改由 escalated DA 寫明。Q-DA-18-2——CL-E1-6：「無限大」涵蓋解析後非有限的任何數字（含 `1e999` 這類溢位字面），適用於 E1-2 解析的全部 JSON；**#18 需要修改**（R-18-5～R-18-8）；#19（R-19-8）、#22／#23（R-22-5／R-23-5）。分支 (a)，但 cycle 2 的 rework 要在 escalated DA 的 record 存在之後才派工。Q-DA-18-2 在 OC-1 boundary 內，不改變 accepted 語義，不需要 acceptor。
