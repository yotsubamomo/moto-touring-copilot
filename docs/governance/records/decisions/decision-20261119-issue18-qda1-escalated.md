# Decision record — #18 的 Q-DA-18-1（E-DA escalated）：FM-4「不含座標」的語義、保證方式與凍結清單各字串欄位的語法（CL-E1-7）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue18-qda1-escalated`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工）。**本次派工是 E-DA 的 escalated mapping**（Bindings 第 3.2 節：Fable 5.2／`xhigh`），trigger 是 `E-DA/D2`，由前一位 DA 在 `decision-20261119-issue18-qda.md` 第 1 節提出；fresh context，沒有繼承該 DA 的對話。實際的 (model, effort) 由派工者依 Bindings 第 3.6 節核對並記入 run record，本 record 不自述 binding。Escalation 不改變 authority（治理 §2.5 規則 3）：本 record 行使的仍是 Design Authority 的權限 |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`（run record 第 6 節事件 16 的後續）。範圍只有 **Q-DA-18-1**（FA ruling `ruling-20261119-issue18-c1.md` 第 3.2 節；＝Alternate 的 AQ-ALT-1）。Q-DA-18-2 已由 CL-E1-6 裁決，本 record 不重新裁決 |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）。本 record 的裁決是 clarification **CL-E1-7**（治理 §5.3 第 2 類），同日追加到該檔第 13 節；既有文字沒有改動 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `b3eed05dec71eebbd1cf9881f6e93bf9f14e212d`；#18 cycle 1 的受審 subject `e120877`（程式與測試 subject `626e0c0`）；`git diff --stat e120877 HEAD -- src tests` 為空；寫作前 `git status --short` 為空 |
| 依據的條文 | 治理 §1.2、§2.1、§2.4、§2.5、§3.4、§3.6、§4.5、§5.3；Bindings m3 第 2.6 節（RB-7）、第 3.2 節（E-DA）、第 5 節、第 7 節；OC-1 §2.1 第 5 項、§2.3、§3.1（AB-10、AB-11）、§4.2；`derivation-spec-e1.md` FM-1～FM-8、DD-E1-1、DD-E1-5、第 5 節 G-11、第 6.2、6.3 節、第 8.1 節 SE1-AC6、第 13 節；`decision-20261117-high-risk-categories.md` 第 3.2、5 節；`derivation-spec-b1.md` CL-B1-3 第 6 項、CL-B1-4 第 2、4、8 項；`DESIGN.md` §5（契約 1、契約 3）、§6.1（分級門檻的規則）、§6.2 |

## 0. 結論摘要（供 FA ruling 第 3.3 節機械判定）

| 項目 | 結論 |
| --- | --- |
| FM-4「不含座標」的要求 | 兩個層次（第 3.1 節）。**實質義務**：清單中沒有任何值是位置或由位置導出，不論寫法。**E1-2 的結構檢查**：不以內容辨識座標（做不到，第 2 節 F-7、F-8）；它保證每一個字串值都在所屬欄位的封閉語法內，使任何值都只能被讀成該欄位宣告的量 |
| 保證方式 | 三層：封閉的鍵集合（不變）＋**各欄位的語法白名單**（FG-1～FG-9，第 3.3 節，新）＋**來源**（E1-3 的取值來源、FM-8 的綁定、真實凍結的 G-11）。CL-E1-5 的形狀掃描保留為補充，有界，不宣稱完整 |
| **#18 是否需要修改** | **需要**。要求 R-18-9～R-18-13（第 5 節），與 CL-E1-6 的 R-18-5～R-18-8 同屬 cycle 2 的同一次 rework；修改的檔案都在 FA ruling 第 3.4 節的封閉清單內 |
| FA ruling 第 3.3 節的分支 | **(a)**（Q-DA-18-1 與 Q-DA-18-2 都要求 #18 修改；同一個 cycle 2） |
| cycle 2 rework 是否 implementation-ready | 是：R-18-5～R-18-13 都已寫定，沒有留給 Executor 的語義選擇 |
| 其他 Tickets | #19：R-19-9～R-19-11，並修訂 R-19-6 的一句（第 6 節）；#22、#23：R-22-6／R-23-6；#17、#20、#21 沒有影響 |
| accepted 語義；boundary；acceptor；escalation | 不改變 accepted 語義；在 OC-1 boundary 內；不需要 acceptor；沒有 escalation（第 8 節） |

## 1. 問題

FM-4 規定凍結清單「不含 `trip_id`、座標、日期時間（`created_at` 除外）、私有路徑」。CL-E1-5 把它對值的適用寫成「對生產者自由填寫的字串掃描形如……座標……的值」，並斷言合法值不會被誤拒。#18 的 cycle 1 之後：

- R2 主張 FM-4 沒有把座標限定為小數或度數符號，`lat=24,lon=121`、`24,121`、`24N 121E` 在 8 處字串欄位通過結構檢查、序列化與寫入前檢查，是違反（R1-18-01 殘餘，High／blocking／H-2）。R1 另有限制：不得把 FM-4 改成只禁止特定 regex 的較弱規則。
- Alternate 以證據指出：既有程式的正常輸出 `curv-tercile-<整數>-<整數>` 與整數座標在內容上無法區分；逐一補樣式不收斂；FM-4 與 CL-E1-5 都沒有寫定「形如座標」的範圍與保證方式。
- FA ruling 重現了兩邊的事實，把問題 route 至 DA，並要求 DA 寫明 #18 是否需要修改。

要裁決的是：FM-4 對凍結清單的字串欄位要求什麼、由什麼機制保證、每個欄位的規則，以及它與 CL-E1-5 的關係。

## 2. 讀過的證據、自行核對的事實與探測

Executor、Reviewer、Alternate、FA 與前一位 DA 的結論都當成待驗證主張；下列事實由本 DA 讀原始檔或以探測取得。

**讀過。** Bindings m3 全文；治理本文 §1.1～§1.5、§2.1、§2.4、§2.5、§3.3～§3.6、§4.4、§4.5、§5.1～§5.3；FA ruling 全文；`audit/issue-18-c1-r1.md`、`issue-18-c1-r2.md`、`issue-18-c1-alt.md` 全文；`decision-20261118-issue18-c181.md`、`decision-20261119-issue18-qda.md`、`decision-20261118-issue17-c171.md`、`decision-20261117-high-risk-categories.md` 全文；`derivation-spec-e1.md` 全文（含第 13 節）；`derivation-spec-b1.md` 第 50～74 行（CL-B1-1～CL-B1-5）；OC-1 全文；`DESIGN.md` §5（來源表、資料處理流程、共通規則、契約 3 表頭與類別紀錄、路線快照的凍結清單段落）、§6.1（餘裕係數、分級門檻、Profile 版本）、§6.2；worklog `issue-18.md` 全文；run record 全文；`src/moto_copilot/contracts/freeze_manifest.py` 全文（HEAD，與 `e120877` 相同）；`src/moto_copilot/pace/table.py` 第 90～301 行；`src/moto_copilot/ingest/segments.py` 第 1～60、160～209 行；`src/moto_copilot/contracts/schemas.py` 第 1～130 行；`tests/test_freeze_manifest.py` 第 1～180、290～424、520～579、955～1099 行，另以 `grep` 讀第 269～280、708～716、1113～1122 行。搜尋都指定明確的路徑（`DESIGN.md`、`src/`、`tests/test_freeze_manifest.py`、`tests/test_e1_analysis_plan.py`、`docs/governance/records/decisions/`），沒有從 repo root 搜尋。

**事實。**

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | 受審 subject 辨認座標的樣式只有十進位小數與度數符號。R2 的三個字串放進 `research_pace.ingest_version` 都被接受 | `freeze_manifest.py:95`、`:456`～`:457`；探測 P-3 |
| F-2 | `category_scheme` 由 `pace` 算出：兩個門檻是排序後的曲率在 n÷3、2n÷3 位置的值，各自 `round(v / 5) × 5`，再寫成 `curv-tercile-<c1>-<c2>`。所以兩個數都是非負、5 的倍數的整數，`c1 ≤ c2`。曲率的量法是「以 20 m 重新取樣後，相鄰弦的方向變化絕對值總和 ÷ 公里數」，每一次變化不超過 180 度、每公里至多 50 次，上限是 9000 度／km | `pace/table.py:100`～`:107`、`:117`～`:119`、`:209`～`:213`；`ingest/segments.py:41`、`:173`～`:198`；探測 P-1 |
| F-3 | `ingest_version` 是已追蹤程式中的常數：`IngestParams.ingest_version` 的預設值 `ingest-b1-1`。SPEC-B1 對它只規定「不同於舊值的字串」，沒有格式 | `ingest/segments.py:44`；CL-B1-3 第 6 項 |
| F-4 | 研究用配速表的檔名一律是 `<pace_version>.json`，由 `create_pace_table` 決定，呼叫者不能選 | `pace/table.py:259`、`:268`；CL-B1-4 第 8 項 |
| F-5 | E1 的分析計畫檔是 `experiments/e1_lite/ANALYSIS_PLAN.md`（#17 已結案） | `git ls-files experiments/e1_lite`；SPEC-E1 第 6.1 節 |
| F-6 | FM-6 範圍內目前有 11 個檔，檔名是 `__init__`、`__main__`、`geometry`、`gpx`、`segments`、`table`、`schemas`、`validate`、`freeze_manifest`；SPEC-E1 第 6.3～6.7 節指定之後加入 `freeze.py`、`metrics.py`、`geometry.py`、`holdout_eval.py`、`run_e1.py` | `git ls-files`；探測 P-1 |
| F-7 | 結構檢查對數值欄位只看型別與範圍，對雜湊欄位只看 64 個十六進位字元，都不做內容掃描。合成清單把 `margin_coeff` 設為 `45.6789`、`n_rows` 設為 `1234567890`、`n_trips` 設為 `24121`、某個 `sha256` 以 `0123456789` 開頭、`pace_version` 設為 `research-24121`、`plan_id` 設為 `E1-AP-v24121`（都是捏造的數字，各改一欄），違反清單都是空的，`manifest_text` 也照常序列化 | `freeze_manifest.py:288`、`:297`、`:310`、`:226`～`:227`；探測 P-4 |
| F-8 | 因此「清單中不出現任何可以被解讀為座標的字元序列」對 format 1 不是可以滿足的要求：FM-3 規定清單必須記錄數值與雜湊，任何數字都可能與某個緯經度的寫法相同。FM-4 末句已經預見這一點（「`research_pace` 中的數值……是設定值，不是位置資訊」） | F-2、F-7；FM-3、FM-4 |
| F-9 | 核對地標檔時不使用 `landmarks.file`：`verify_landmarks_file` 以呼叫者提供的路徑讀檔、只比對雜湊。這個名稱只是紀錄 | `freeze_manifest.py:746`～`:760` |
| F-10 | 寫出凍結清單的程式（E1-3，#19）還沒有實作；真實凍結（W-E1-FREEZE）是 BLOCKED。三份 audit record 與 FA ruling 都沒有主張真實資料已外洩，本 DA 也沒有看到這種跡象 | run record 第 5 節；`git ls-files experiments/e1_lite` |
| F-11 | 8 個開放的字串欄位各自只有一個已知的來源與外形：`category_scheme`（F-2）、兩個 `ingest_version`（F-3）、`research_pace.file`（F-4）、公開版衍生路段表的檔名（E1-3 寫出，尚未實作）、地標檔的檔名（F-9）、計畫路徑（F-5）、`code.files` 的鍵（F-6）。沒有任何一個欄位需要自由文字 | 上列各項 |

**探測。** 以 `.venv/Scripts/python.exe -B -X utf8 -`（stdin）在主 checkout 執行，Python 3.11.2；只用合成值；`socket.socket` 換成拒絕函式；沒有寫出任何檔案，沒有讀 `data/`。

| # | 探測 | 結果 |
| --- | --- | --- |
| P-1 | 第 3.3 節的語法對合法值：本 repo 的 FM-6 列舉（11 個鍵）、SPEC-E1 指定的 `experiments/e1_lite` 模組名、`IngestParams().ingest_version`、`curv-tercile-25-120`／`20-120`／`120-450`／`80-250`／`0-0`／`9995-9995`、以既有 `build_pace_table` 由合成列建立的表頭（`curv-tercile-95-300`、`ingest-b1-1`）、`research-01.json`／`derived-public-01.json`／`landmarks.json`、兩種計畫路徑 | 全部在語法內。另以 50000 組合成曲率（0～9000）呼叫 `tercile_thresholds` 再 `category_scheme`：超出 FG-5 的有 0 個 |
| P-2 | R2 的三個字串、Alternate 探測 C 的十種寫法（最後一種以 `twentyfour-north` 代表）與探測 B 的四個字串，共 17 個，各放進 8 個欄位（原字串；檔名另加 `.json`，路徑另加 `experiments/e1_lite/` 與 `.md`，程式路徑另加 `src/moto_copilot/pace/` 與 `.py`） | 17 × 8＝136 個位置，在語法內的有 **0** 個 |
| P-3 | 受審 subject 的現況：同一份合成清單改用 FG 的檔名後違反清單為空（保留的掃描不會誤拒語法內的值）；R2 的三個字串放進 `research_pace.ingest_version` | 違反清單為空；三個字串都被接受（F-1） |
| P-4 | 受審 subject 對數值與雜湊欄位（F-7 所列的值） | 違反清單都是空的 |

探測共執行五次，上表的 P-1～P-3 取自第三次、P-4 取自第五次的完整輸出（都是 exit 0）：

- 第一次用的是 FG-6、FG-8 較寬的候選寫法（`ingest-` 之後容許較多位數；`.py` 的名稱容許任意個數字字元）。結果顯示 `N24E121`、`lat24lon121`、`x24y121` 作為 `.py` 的檔名仍在候選語法內，`ingest-n24-121` 也是；本 DA 據此把兩條規則收緊成第 3.3 節的寫法。
- 第二次改用第 3.3 節的寫法，但探測腳本所組的合成列把 `seg_category` 設成 `null`，`build_pace_table` 因此回報沒有可計時的路段而中止（探測腳本的錯誤，不是受審物的行為）。
- 第三次以 `category_of` 填入類別後重跑完成。
- 第四次探測數值與雜湊欄位（exit 0，結論與 P-4 相同）。它用的數字湊巧接近臺灣境內經緯度的寫法；雖然同樣是捏造的、不來自任何資料，本 DA 不把這種數字寫進紀錄，改用與既有測試同類、明顯虛構的數字（`45.6789`、`1234567890` 等）重跑第五次，F-7 與 P-4 記的是第五次。

## 3. 裁決（CL-E1-7）

### 3.1 FM-4「不含座標」的語義

FM-4 的這一句有兩個層次。兩者都是契約，由不同的機制承擔。

**(1) 實質義務。** 凍結清單中的任何值都不得是位置，也不得由位置導出。這不以寫法為限：小數、整數、帶標籤的緯經度、半球字母、投影座標、格網代碼、以文字拼出的數字都一樣。這是 RB-7(3)（由私有資料導出的位置資訊不得進 git）對凍結清單的適用，本 record 沒有放寬它。義務人是決定清單內容的程式與 work item：E1-3（#19）與真實凍結（W-E1-FREEZE）。在這個層次，R2 的讀法（座標不以小數或度數符號為限）成立。

**(2) E1-2 的結構檢查。** 結構檢查不判斷「一個值是不是座標」，因為這不能由內容決定（F-2、F-7、F-8；FA ruling 第 2.3 節 B 列；Alternate 探測 B）。它保證的是一件可以機械判定的事：

> **清單中的每一個字串值，都只能被讀成它所在欄位宣告的那個量。**

做法有兩項。第一，沒有任何欄位的語義是位置（FM-2、FM-3 的封閉鍵集合，不變）。第二，每一個字串欄位都有封閉的語法（第 3.3 節）；語法之外的值一律不合格，不需要、也不去判斷它像不像座標。`lat=24,lon=121` 被拒絕的理由不是「它是座標」，而是「它不是任何欄位的合格值」。

通過 (2) 是滿足 (1) 的必要條件，不是充分條件。語法之內的值是否如實，由來源承擔（第 3.2 節 L3）。

本裁決之後，format 1 **沒有自由字串欄位**：CL-E1-5 所稱「生產者自由填寫的字串」，每一個都有封閉的語法。

### 3.2 保證方式

| 層 | 內容 | 時點 | 承擔者 |
| --- | --- | --- | --- |
| L1 | 封閉的鍵集合與型別（FM-2、FM-3） | 寫入前與核對時 | E1-2（不變） |
| L2 | **欄位語法**：FG-1～FG-9（第 3.3 節）。白名單：寫明什麼合格，其餘都不合格 | 寫入前（`manifest_violations`、`manifest_text`、`write_manifest_once`）與核對時（FM-8 第 (1) 項） | E1-2（#18 需要修改，第 5 節） |
| L3 | **來源**：每個值只取自它宣告的來源（第 6 節 R-19-9）；FM-8 第 (2)～(5) 項把值綁到凍結檔的位元組、配速表表頭、計畫檔與程式；真實的凍結清單進版控之前另有 acceptor 對清單所列數值的授權（G-11，RB-7(3)） | 產生時、核對時、commit 之前 | E1-3（#19）；E1-2 的 FM-8（不變）；acceptor（不變） |
| 補充 | CL-E1-5 接受的形狀掃描，保留（第 3.4 節）。它是有界的清單，不宣稱完整 | 同 L2 | E1-2（不變） |

結構檢查防的是「不該出現的內容被放進清單」這一類錯誤：程式的缺陷、傳錯的參數、由私有名稱導出的檔名、手寫或被改過的清單。它不防、也不宣稱能防「故意把資料編碼成語法內的值」；那屬 (1) 的實質義務，由 L3 承擔。程式說明、worklog 與報告對這項檢查的描述不得超出這個範圍（H-3；第 5 節 R-18-12）。

### 3.3 各欄位的規則（FG-1～FG-9）

書寫方式：樣式都以 ASCII 字元類別書寫，對整個值比對（等同 Python 的 `re.fullmatch`）；值的前後不得有空白或換行，全形數字不合格。`<NN>` 指 `pace_version` 中 `research-` 之後的數字串（原樣，含前導零）。

| ID | 欄位 | 合格的值 | 依據（欄位宣告的量與它的來源） |
| --- | --- | --- | --- |
| FG-1 | `research_pace.pace_version` | `research-[0-9]{2,}`（FM-3，不變） | 契約 3 |
| FG-2 | `research_pace.file` | 符合 `research-[0-9]{2,}\.json`，而且等於 `pace_version` 加 `.json` | 研究用配速表依 DD-E1-5 由 `create_pace_table` 建立，檔名一律是 `<pace_version>.json`（F-4） |
| FG-3 | `derived_segments.file` | 符合 `derived-public-[0-9]{2,}\.json`，而且其中的數字串等於 `<NN>` | 公開版衍生路段表與 `research-NN.json` 寫在同一個目錄，一個研究版本一個檔，都不覆寫（R-19-6；E1-3 AC(3)）。檔名由研究版本決定，不由生產者或呼叫者選擇 |
| FG-4 | `landmarks.file`（`landmarks` 不是 `null` 時） | 恰為 `landmarks.json` | 這個名稱只是紀錄（F-9），沒有需要變化的內容 |
| FG-5 | `research_pace.category_scheme` | `curv-tercile-<a>-<b>`。`<a>`、`<b>` 各是 `0` 或 `[1-9][0-9]{0,3}`（十進位，沒有正負號與前導零，至多 4 位）；兩者都是 5 的倍數；`<a>` ≤ `<b>` | CL-B1-4 第 2、4 項與 `DESIGN.md` §6.1：兩個門檻各四捨五入到 5 度／km，寫成整數；第一個不大於第二個；曲率量法的上限是 9000 度／km（F-2） |
| FG-6 | `research_pace.ingest_version`、`derived_segments.ingest_version` | `ingest-[a-z][1-9]-[1-9][0-9]?`（例：`ingest-b1-1`） | 已追蹤程式中的版本標籤（F-3），不需要其他內容。位數的限制使兩位加三位的數字對（例如 `ingest-n24-121`）不在語法內 |
| FG-7 | `analysis_plans.e1.path` | `experiments/e1_lite/ANALYSIS_PLAN.md`；或 `experiments/e1_lite/ANALYSIS_PLAN_v<N>.md`，其中 `<N>` 與 `plan_id`（`E1-AP-v<N>`）的 `<N>` 相同 | 計畫檔的位置由 E1-1 固定（F-5）；AP-13 的新版本可以沿用同一路徑，或另存為帶版本號的檔 |
| FG-8 | `code.files` 的每一個鍵 | FM-6 列舉的四個 `contracts` 檔之一（確切字串）；或 `<前綴>/(<名稱>/)*<名稱>.py`：`<前綴>` 是 `src/moto_copilot/ingest`、`src/moto_copilot/pace`、`experiments/e1_lite` 之一；`<名稱>` 是 `[a-z_]+([0-9][a-z_]*)?`（小寫字母與底線，至多一個數字字元，而且不在開頭） | FM-6 的範圍規則；範圍內現有的與 SPEC-E1 指定的模組名稱都符合（F-6；`run_e1`、`__init__` 都在語法內）。模組名稱不需要多個數字字元；這個限制使 `lat24lon121` 這類寫法不能以檔名出現 |
| FG-9 | 其餘字串欄位 | 不變。固定值：`format`、`holdout.rule`、`code.normalization`、`derived_segments.version`。列舉：`data_origin`、`margin_basis`、`method`、`landmarks.list_basis`。嚴格格式：`manifest_id`、`created_at`、`plan_id`、每一個 SHA-256、`request_key`、`snapshot_id`、`route_id` | FM-1～FM-3、FM-7、AP-13 |

補充：

1. **FG-2、FG-3 的比較。** `pace_version` 缺少或本身不合格（FG-1）時，兩個 `file` 仍須符合各自的樣式；與 `pace_version` 的比較無從進行，`pace_version` 的違反依現行檢查另行回報。
2. **FG-7。** `plan_id` 缺少或不合格時只接受第一種路徑。
3. **數值與雜湊欄位不變。** `margin_coeff`、`min_segments`、`n_trips`、`n_rows`、`count` 依現行的型別與範圍檢查（worklog D-18-5），雜湊依 FM-4 的 64 個小寫十六進位字元；不做內容掃描，本 record 不要求 #18 為它們新增檢查。理由：數值欄位的值只能被讀成鍵所宣告的量（FM-4 末句）；任何範圍限制都仍然容許與某個座標寫法相同的數字，所以範圍限制不能增加排除的效果；它們是否如實由 FM-8 第 (2)～(4) 項綁定。
4. **誤拒時的處置。** 語法就是合格值的完整定義。之後若有合法的值落在語法之外（例如 `ingest` 換了一個不符合 FG-6 的版本字串，或 FM-6 範圍內新增了不符合 FG-8 的檔名），處置是改用語法內的名稱或值，或 route 至 DA；不得由 Executor 自行放寬（沿用 CL-E1-5 的附帶規則）。worklog 的 C-18-4（含小數點的版本字串）依此處置：`ingest-0.3` 不在 FG-6 內。

### 3.4 語法內的值；保留的掃描與「形如座標」

**語法內的值不是結構檢查的違反。** 下列值在語法內，數字上可能與某個緯經度的寫法相同；它們通過結構檢查是本裁決的預期行為，不構成 FM-4 在結構檢查層次的違反。FA ruling 第 3.4 節「進展限制」一段所說「DA record 寫定為不在 FM-4 範圍內的形狀」，在本 record 指的就是這一份清單：

- `curv-tercile-25-120` 這類由兩個 5 的倍數組成的分級版本（FM-4 末句；FA ruling 第 3.4 節結果 2 要求不得誤拒）；
- `ingest-n2-41` 這類符合 FG-6 的版本標籤；
- `research-24121` 與隨之而定的兩個檔名、`E1-AP-v24121`（FM-3、AP-13 的既有格式，本 record 不改）；
- FM-6 範圍內以小寫英文字組成的模組檔名（FG-8）；
- 數值欄位與雜湊欄位中的任何數字（第 3.3 節補充 3）。

這些值若實際上是由位置導出的，違反的是第 3.1 節 (1) 的實質義務，責任在產生它的程式或 work item，由 L3 的證據判定；結構檢查沒有、也不宣稱有能力發現。

**保留的掃描。** CL-E1-5 接受的掃描（`e120877` 的 `_private_content_violations`：`trip_id` 形、日期、時刻、十進位小數或度數符號、`.gpx`／`.fit`、非路徑欄位中的路徑字元、第一層為 `data` 的路徑、以點或空白結尾的路徑片段）原樣保留，套用在原本的欄位上，不得放寬或刪除。有了欄位語法，它對 8 個開放欄位大多是重複的防線；它仍然有獨立作用的地方是 FG-1 沒有限制位數的 `pace_version`（例如 `research-20261205` 由日期樣式擋下）。本 record 不要求為它增加樣式。

**「形如座標」。** CL-E1-5 的這個詞，就掃描而言，範圍固定為上述兩個形狀（十進位小數、度數符號）。它描述的是掃描會擋下什麼，**不是 FM-4 對「座標」的定義**；FM-4 所禁止的座標依第 3.1 節 (1)，不以這兩個形狀為限。R2 的三個字串與 Alternate 探測 B、C 的寫法是否被拒，依欄位語法判定（P-2：全部被拒），不依掃描。

### 3.5 FM-4 的其他禁止內容（`trip_id`、日期時間、私有路徑）

採同一種保證方式，不另立規則。在 8 個開放欄位，`trip_id` 形（`T` 加三位數字）、日期時間與私有路徑都在語法之外：FG-5、FG-6 沒有容納它們的位置；FG-2～FG-4、FG-7 的值由其他欄位或固定字串決定；FG-8 的名稱不含大寫字母、至多一個數字字元，前綴固定在三個程式目錄。保留的掃描另外涵蓋 `pace_version` 中的日期形。實質義務同第 3.1 節 (1)，來源同 L3。

### 3.6 SE1-AC6 對凍結清單的證據標準

SE1-AC6（「凍結清單……不含 `trip_id`、座標、日期時間、檔名或私有路徑」）對凍結清單的部分，以下列證據判定：

1. **E1-2**：R-18-11 的測試——每個欄位的語法（合格與不合格的邊界）、語法外的內容在結構檢查、序列化、寫入與核對四處都被拒絕、訊息不重複值。
2. **E1-3**：R-19-9～R-19-11 的測試——清單中每個字串值等於它宣告的來源；來源不合格時沒有寫出任何檔案；E1-3 AC(4) 對 `trip_id` 的輸出掃描照舊。
3. **端到端**（E1-7 AC(1)）：流程中使用的合成凍結清單由 E1-3 產生並通過 E1-2 的核對（SE1-AC2 已要求）。

**不是判準**：「在清單中找不到任何可以被解讀為座標的數字」。依 F-8 這不能成立，SIA 不得以它判定 PASS 或 FAIL。SE1-AC6 對公開結果表與標準輸出的部分不受本 record 影響。

### 3.7 沒有採用的做法

| 做法 | 不採用的理由 |
| --- | --- |
| 擴充掃描的樣式，逐一擋下更多座標寫法（R2 的 required fix 的字面） | 不收斂（Alternate 探測 C；補上任何一組樣式都還有下一種寫法）；以內容擋下「兩個整數」會誤拒 `category_scheme` 的正常輸出（FA ruling 第 2.3 節 B 列）；R1 已排除「以列舉的樣式作為定義」 |
| 把現行的有界掃描定為契約，#18 不為本題修改 | 8 個欄位沒有一個需要自由文字（F-11），卻讓寫入前的檢查接受 `lat=24,lon=121` 這類自我標示的位置文字。E1-2 的 H-2 標示要求的是「**格式**必須排除」；一個接受任意文字的欄位談不上以格式排除。`DESIGN.md` 第 193 行對行程描述採有界檢查，是因為那個欄位本質上是使用者的自由文字；這裡沒有這個前提 |
| 只靠來源（E1-3 的取值），E1-2 不檢查值 | E1-2 也用在核對時（FM-8 第 (1) 項），對象包括手寫或被改過的清單；`write_manifest_once` 的呼叫者也不限於 E1-3 |
| 要求清單中沒有任何可解讀為座標的內容 | 不能成立（F-8） |

兩種以上合理設計的後果實質不同、而現有證據無法裁決的情形（E-DA/D1）不存在：F-11 顯示每個開放欄位只有一個來源與外形，語法白名單的成本只是若干條格式規則，而它在 H-2 上嚴格優於只做掃描。

## 4. 與 CL-E1-5 及其他既有 clarifications 的關係

既有文字都不改動；下表寫明自本 record 起哪些部分維持、哪些由 CL-E1-7 取代。衝突時以 CL-E1-7 為準。

| 既有內容 | 處置 |
| --- | --- |
| CL-E1-5 的 D-18-2（契約 1 的驗證）、D-18-3（`n_rows` 的核對） | **維持**，本 record 沒有觸及 |
| CL-E1-5 的 D-18-4：兩層實作（封閉的鍵集合＋對值的掃描）被接受；違反訊息不重複值；掃描不得由 Executor 放寬或刪除；誤拒時改名或 route 至 DA | **維持**，並延伸到欄位語法（第 3.3 節補充 4） |
| D-18-4「為什麼是既有條文的適用」欄：把掃描寫成「同一條規則對值的適用」，亦即把掃描當成 FM-4 對值的保證 | **取代**：FM-4 對值的保證是欄位語法（L2）加來源（L3）；掃描是補充的有界防線（第 3.2、3.4 節） |
| D-18-4「合法輸入會不會被誤拒」欄對各欄位的評估（含 `category_scheme` 只核對不會形成日期） | **取代**：各欄位的合格值依 FG-1～FG-9；`category_scheme` 的整數對依 FG-5 明文合格 |
| 同欄末句「剩下會受影響的只有生產者自己選的檔名（R-19-6）」，以及 R-19-6 的「檔名本身屬 HOW」 | **取代**：三個檔名依 FG-2～FG-4 決定，不由生產者選擇。R-19-6 的其餘內容（兩個檔寫在同一個輸出目錄；名稱必須通過 E1-2 的結構檢查）維持 |
| CL-E1-5 的「形如……座標」 | **限定**：就掃描而言是十進位小數與度數符號兩個形狀；不是 FM-4 對座標的定義（第 3.4 節） |
| `derivation-spec-e1.md` 第 13 節 2026-11-19 段末句（「CL-E1-5 中『形如座標』的範圍與保證方式視為未定」） | 由 CL-E1-7 寫定 |
| CL-E1-1、CL-E1-4、CL-E1-6（含 R-18-1～R-18-8） | **維持**，本 record 沒有觸及 |
| worklog C-18-4 | 依第 3.3 節補充 4 處置 |

## 5. #18 需要修改：要求

**#18 需要修改。** 受審 subject `e120877` 對 FG-2～FG-8 的欄位只檢查「非空字串」或一般的檔名／路徑外形，再加上掃描（`freeze_manifest.py:281`～`:287`、`:304`、`:312`、`:338`、`:353`、`:366`）；語法之外的值會通過（F-1）。

可以修改的檔案依 FA ruling 第 3.4 節的封閉清單：`src/moto_copilot/contracts/freeze_manifest.py`、`tests/test_freeze_manifest.py`、`docs/governance/records/worklog/issue-18.md`。本 record 不需要、也不允許修改其他檔案（`contracts/__init__.py`、`schemas.py`、`validate.py`、`CONTRACT_VERSION`、`pace`、`ingest` 都不改）。下列要求與 CL-E1-6 的 R-18-5～R-18-8 在同一次 cycle 2 rework 中完成。

- **R-18-9（欄位語法）。** 結構檢查對 FG-2～FG-8 的每一個欄位依第 3.3 節判定（含補充 1、2），不合格即回報違反。
  - 違反訊息指名欄位與規則，不重複該值，也不重複用來比較的其他欄位的值。
  - 這是同一個結構檢查的一部分：`manifest_text` 與 `write_manifest_once` 因此拒絕且不建立檔案；`verify_freeze`、`read_manifest`、`verify_manifest_file_sha256`、`verify_landmarks_file` 以既有的 `invalid_manifest` 停止，在那之前不讀取研究用配速表、衍生路段表、計畫檔、程式或地標檔。
  - FG-1 與 FG-9 的現行檢查不變；第 3.3 節補充 3 的數值與雜湊欄位不變。
  - 模組仍只匯入標準函式庫與 `contracts` 自己的模組（DD-E1-1）：語法以樣式與比較實作，不匯入 `pace` 或 `ingest`。
- **R-18-10（標準名稱的公開介面）。** 以公開的函式或常數提供：由 `pace_version` 得到 FG-2、FG-3 的檔名；FG-4 的檔名；由 `plan_id` 得到 FG-7 允許的路徑。名稱屬 HOW。結構檢查自己使用同一組定義；E1-3 以它們取得名稱，不自行拼字串（理由同 CL-E1-1「所有核對點使用 E1-2 的同一組函式」）。
- **R-18-11（測試）。** 測試用的字串全部是捏造的，不指向任何真實位置（E-3）。
  - **(a) 語法外的內容在每個欄位都被拒絕。** 字串：R2 的 `lat=24,lon=121`、`24,121`、`24N 121E`；Alternate 探測 C 的 `N24E121`、`lat24lon121`、`24n121e`、`x24y121`、`24 121`、`24_121`、`24;121`、`geo-u4pruyd`、`8FVC2222+22`，以及一個以文字拼出數字的例子（`twentyfour-north`）；探測 B 的 `curv-tercile-24-121`、`curv-tercile-500000-5000000`、`curv-tercile-100000000-200000000`、`ingest-b1-24121`。位置：`research_pace.category_scheme`、兩個 `ingest_version`、三個 `file`（`landmarks` 設為非 `null`）、`analysis_plans.e1.path`、`code.files` 的鍵，共 8 處。放入方式：原字串；檔名另試加 `.json`；路徑另試 `experiments/e1_lite/<字串>.md`；程式路徑另試 `src/moto_copilot/pace/<字串>.py`。每一個案例證明：違反清單指名該欄位；訊息不含原字串；`manifest_text` 與 `write_manifest_once` 拒絕且沒有建立檔案；`verify_freeze` 以 `invalid_manifest` 停止，讀檔次數為 0。
  - **(b) 每條規則的邊界。** 至少包括：
    - FG-2：`pace_version` 是 `research-01` 時，`research-02.json`、`user-01.json`、`research-01.JSON` 不合格。
    - FG-3：同上時，`derived_public.json`、`derived-public-02.json`、`derived-public-1.json`、`derived-public-001.json` 不合格；`pace_version` 是 `research-123` 時 `derived-public-123.json` 合格。
    - FG-4：`landmarks-home.json`、`Landmarks.json` 不合格。
    - FG-5：合格的有 `curv-tercile-0-0`、`curv-tercile-5-5`、`curv-tercile-25-120`、`curv-tercile-20-120`、`curv-tercile-120-450`、`curv-tercile-9995-9995`；不合格的有不是 5 的倍數（`24-121`）、順序相反（`120-25`）、5 位數（`10000-10000`）、前導零（`025-120`）、多一段或少一段、`curv-spike0-80-250`、大寫開頭、結尾換行、內含空白、全形數字、正負號、小數。
    - FG-6：合格的有 `ingest-b1-1`、`ingest-b1-99`、`ingest-b2-10`；不合格的有 `ingest-test`、`ingest-b1`、`ingest-b1-0`、`ingest-b0-1`、`ingest-b1-01`、`ingest-b1-100`、`ingest-b12-345`、`ingest-n24-121`、`ingest-B1-1`、`ingest-0.3`、結尾空白或換行。
    - FG-7：`plan_id` 是 `E1-AP-v2` 時 `experiments/e1_lite/ANALYSIS_PLAN.md` 與 `…/ANALYSIS_PLAN_v2.md` 合格；`plan_id` 是 `E1-AP-v1` 時 `…/ANALYSIS_PLAN_v2.md` 不合格；`experiments/e1_lite/plan.md`、`experiments/e1_lite/sub/ANALYSIS_PLAN.md`、`docs/ANALYSIS_PLAN.md`、`…/ANALYSIS_PLAN_v02.md`、`…/analysis_plan.md` 不合格。
    - FG-8：FM-6 範圍之外的路徑（`src/moto_copilot/routing/engine.py`、`src/moto_copilot/contracts/other.py`、`data/private/x.py`）、不是 `.py`（`notes.txt`、`x.PY`）、名稱不合格（`a-b.py`、`.hidden.py`、`X.py`、`a12.py`、`n2e1.py`、`1a.py`、`t101.py`）都不合格；`run_e1.py`、`__init__.py`、子目錄中的 `sub/deep.py` 合格。
  - **(c) 合法的值不被誤拒**（FA ruling 第 3.4 節結果 2）。`code_fingerprint(REPO_ROOT)` 的全部鍵；`IngestParams().ingest_version`；以既有的 `create_pace_table`／`build_pace_table` 由合成列建立的表頭的 `category_scheme` 與 `ingest_version`；R-18-10 的函式回傳的名稱；另以多組合成曲率呼叫 `tercile_thresholds` 再 `category_scheme`，結果都符合 FG-5（測試可以匯入 `pace`；模組不可以）。完整的合成凍結照常通過 `verify_freeze`。
  - **(d) 語法內的值。** 第 3.4 節列出的例子中至少 `curv-tercile-25-120` 與 `ingest-n2-41` 各有一個案例證明被接受；worklog 寫明依據是本 record 第 3.4 節（FA ruling 第 3.4 節 closure 證據第 1 項後段）。
  - **(e) 保留的掃描。** cycle 1 的 `test_r1_18_01_*`、`test_h2_*` 保留並通過；它們的斷言不得弱化（其中合成值的調整依 R-18-13）。
  - **(f) 突變**（self-verification，方式與 worklog 第 10.7 節相同）。至少：拿掉 FG-2～FG-8 的檢查、恢復成 cycle 1 的行為（只有掃描）時，(a) 的測試失敗（FA ruling 第 3.4 節 closure 證據第 4 項）；FG-2～FG-8 每一條各至少一個突變（例如不比較 `<NN>`、不檢查 5 的倍數、不檢查 `<a>` ≤ `<b>`、不限位數、接受 FM-6 範圍外的前綴、接受兩個數字字元的名稱）被 (b) 的測試抓到。
- **R-18-12（陳述）。** 模組說明、註解與 docstring 不得宣稱結構檢查能保證清單不含座標或不含任何位置內容；改為如實描述三件事：封閉的鍵集合、各欄位的語法、有界的形狀掃描（列出它擋的形狀）。具體要更正的包括 `freeze_manifest.py:85`～`:90` 的註解與 `:447`～`:449` 的 docstring（「no … coordinate … in any free string」）。worklog 以新增的一節更正第 10.3 節「掃描的樣式放寬到『形狀』而不是特定寫法」與第 10.7 節末「以形狀而不是特定寫法判定」兩句（既有文字保留，做法同第 10.5 節），並在 E-6 的 H-2 self-verification 寫明第 3.2 節末段的範圍。這同時處理 FA ruling 第 3.7 節。
- **R-18-13（既有測試的調整與 E-2、E-5）。** 語法會使一些既有測試的合成值不再合格。調整只限於把這些值換成語法內的值，或改用仍能到達原斷言的做法；原斷言的對象與嚴格程度不變，每一處在 worklog 的 E-5 逐項列出理由。已知會受影響的（不是完整清單）：
  - `INGEST_VERSION = "ingest-test"`，以及把清單的 `ingest_version` 改成 `ingest-other` 的案例（配速表表頭與衍生列中的值不是清單的欄位，不受語法限制）；
  - `DERIVED_FILE = "derived_public.json"` 與 `test_r1_18_01_real_shapes_still_pass` 中的同名值；
  - `test_ac2_research_nn_is_accepted`（改 `pace_version` 時兩個 `file` 要同步）；
  - `test_ac2_a_user_pace_table_behind_a_research_manifest_is_refused`（`file` 不能再指向 `user-01.json`；改把 `user-` 表的位元組放在 FG-2 的檔名下，仍驗證 `not_research`，S34）；
  - `test_r1_18_02_no_verification_message_names_a_path`（`missing.json` 不再是合格檔名；改為讓 FG-3 的檔案不存在，仍驗證 `file_missing` 與訊息不含路徑）。
  - `is_valid_file_name`、`is_valid_relative_path` 這兩個一般函式的行為與它們的測試可以維持。
  - E-2 的對照表加入 R-18-9～R-18-13 的測試並引用本 record。

Cycle 2 的 R1 依本 record 第 3 節的語義判定 R1-18-01（FA ruling 第 3.4、3.6 節）：語法之外的字串被接受，是違反；第 3.4 節所列語法之內的值被接受，不是。判定本身屬 Reviewer，本 record 不預判。

## 6. 對 #19、#22、#23 與其他工作的影響

**#19（E1-3，尚未開始）**

- **R-19-9（取值來源）。** 凍結清單中的字串值只取自下列來源。E1-3 不把呼叫者提供的目錄、檔名、行程對照表的內容或地標檔的內容放進任何欄位。任何一項不成立時，在寫出任何檔案之前拒絕（與 E1-3 AC(2) 同一時點），訊息不重複不合格的值。
  - `research_pace` 的 `pace_version`、`category_scheme`、`margin_basis`、`method`、`ingest_version` 與數值：`create_pace_table` 回傳的表頭（E1-3 AC(1) 已要求相等）。
  - `research_pace.file`、`derived_segments.file`：R-18-10 的函式回傳的名稱；公開版衍生路段表就以該名稱寫出。
  - `derived_segments.ingest_version`：寫出的列的唯一 `ingest_version`。它必須等於 `IngestParams().ingest_version`；不同即拒絕。理由：清單的 `ingest_version` 因此一定是已追蹤程式中的常數；IS-2 之後也要求同一個相等，提早在凍結時發現。
  - `analysis_plans.e1.path`：FG-7 的路徑。呼叫者提供的計畫檔相對於 repo 根目錄不是該路徑時拒絕。
  - `code.files`：`code_fingerprint(repo_root)` 的結果。
  - `landmarks.file`：`landmarks.json`。呼叫者提供的地標檔的檔名不是它時拒絕；地標檔只以位元組計算雜湊（規則 B），不解析內容。
- **R-19-10（R-19-6 的修訂）。** R-19-6 的「檔名本身屬 HOW」不再適用：檔名依 FG-2～FG-4。R-19-6 的其餘內容維持。E1-3 自己新增的 `.py` 檔名符合 FG-8（`freeze.py` 符合）。
- **R-19-11（測試）。** (a) 合成凍結產生的清單中，R-19-9 所列的每個值等於它的來源。(b) 地標檔的檔名不是 `landmarks.json`、計畫檔不在 FG-7 的路徑、輸入列的 `ingest_version` 與 `IngestParams()` 不同時，各有一個案例證明沒有寫出任何檔案，而且輸出與例外訊息不含該檔名或該值。(c) E1-3 AC(4) 的輸出掃描照舊。

**#22（E1-6）、#23（E1-7）**

- **R-22-6／R-23-6。** 凍結清單只經 E1-2 的函式讀取與核對（`read_manifest`、`verify_manifest_file_sha256`、`verify_freeze`、`verify_landmarks_file`），CL-E1-7 因此自動適用；不另外實作、也不繞過結構檢查。這兩個 Ticket 新增的 `.py` 檔名符合 FG-8（SPEC-E1 指定的 `holdout_eval.py`、`run_e1.py` 符合）。測試用的合成凍結清單由 E1-3 產生（SE1-AC2 已要求）。封存檔、幾何檔與公開結果表的格式不因本 record 改變。

**其他**

| 對象 | 影響 |
| --- | --- |
| #17、#20、#21 | 沒有影響（計畫檔已在 FG-7 的路徑；#20、#21 不讀寫清單） |
| SPEC-E1 SIA | SE1-AC6 對凍結清單的證據標準依第 3.6 節；pack 加入本 record |
| W-E1-FREEZE（G-10、G-11，BLOCKED，acceptor） | 真實的地標檔在凍結時須命名為 `landmarks.json`。G-11 的 acceptor 授權（清單所列數值可以進版控，RB-7(3)）不變，仍是真實清單進版控之前的條件；本 record 不授權任何檔案進版控 |
| 之後修改 `IngestParams.ingest_version`（例如 G-REG 之後），或在 FM-6 的三個目錄新增 `.py` | 新的值或檔名須在 FG-6、FG-8 內，否則凍結清單不合格；依第 3.3 節補充 4 處置。不需要修改 `ingest` 或 `pace` 的現有程式（現值都符合） |
| G-E2（凍結清單的新 `format` 版本） | 新版本加入的每一個字串欄位都必須附封閉的語法與來源；不得有自由字串欄位。由 G-E2 的 derivation 承接 |

## 7. 對 FA ruling 第 3.2 節 Q-DA-18-1 各項的對照

| FA 的問題 | 本 record 的回答 |
| --- | --- |
| 1. 結構檢查必須保證到什麼程度；形狀清單、欄位語法、兩者並用，或交給其他機制 | 第 3.1、3.2 節：以欄位語法（白名單）為主，掃描保留為補充；語法內的值是否如實交給來源（E1-3、FM-8、G-11）。各欄位的語法在第 3.3 節 |
| 2. 如何與已 accepted 的事實並存（`category_scheme` 的整數對、FM-4 末句、「合法輸入不會被誤拒」、C-18-4） | FG-5 明文接受由兩個 5 的倍數組成的整數對（第 3.3、3.4 節）；FM-4 末句是它的依據；「不誤拒」改以語法為判準（P-1）；C-18-4 依第 3.3 節補充 4 |
| 3. FM-4 的其他禁止內容是否採同一種保證方式 | 是（第 3.5 節） |
| 4. SE1-AC6 的證據標準 | 第 3.6 節 |
| 5. #18 是否需要修改 | **需要**：R-18-9～R-18-13（第 5 節） |
| 6. 是否改變 accepted 語義、是否在 OC-1 boundary 內 | 不改變；在 boundary 內（第 8 節） |

## 8. 是否改變 accepted 語義；boundary；acceptor；escalation

- **是否改變 accepted 語義：否。** FM-4、FM-3 與 CL-E1-5 都是 Design Authority 在 OC-1 內的 derived 設計。CL-E1-7 寫定 FM-4 對值的保證方式，並收窄 format 1 各字串欄位的合格值；它沒有新增 Must，沒有改變 OC-1 的 intent、scope、constraints 或 acceptance semantics，也沒有修改 AB-10、AB-11 或任何 acceptance boundary。治理 §5.3 第 2 類。
- **沒有放寬 OC-1 的限制。** OC-1 §2.3 與 RB-7(3)（由私有資料導出的位置資訊不得進 git）原樣適用，第 3.1 節 (1) 把它寫成不以寫法為限的實質義務。本 record 寫明結構檢查不能辨識語法內的值是否由位置導出，這是對檢查能力的如實陳述，不是容許這種值：真實清單進版控仍須 G-11 的 acceptor 授權。相對於 cycle 1 的實作與 CL-E1-5，機械檢查是收緊（由拒絕清單改為允許清單）。
- **Boundary：在 OC-1 boundary 內。** 依據：OC-1 §2.1 第 5 項（凍結清單與 E1 的程式）；§4.1（DA derive 與 boundary determination）；影響的只有已 derive 的 E1-2、E1-3、E1-6、E1-7；不涉及私有資料、網路、付費或任何 reserved boundary。
- **需要 acceptor 的事項：沒有新增。** W-E1-FREEZE 與 G-11 本來就屬 acceptor，本 record 只記下地標檔的命名條件。
- **Escalation：沒有。** 本次已是 E-DA 的 escalated mapping；每個 identifier 只有一個 escalation target，不串接（治理 §2.5 規則 5）。E-DA/D1 不成立（第 3.7 節末段）。本 DA 先前沒有就這個問題作過決定。
- **Lane。** 不變（Formal，SPEC-E1）。本 record 沒有以 contract change 另行開始 cycle；cycle 2 的起點是 FA ruling 第 3.4 節的授權（分支 (a)）。

## 9. 受影響的 work items 與給 Orchestrator 的事項

| 項目 | 內容 | Owner |
| --- | --- | --- |
| FA ruling 第 3.3 節的分支 | (a)。Q-DA-18-1 與 Q-DA-18-2 都有 decision record（orch-default §7 P6 的前提）；cycle 2 的 rework 可以派工 | Orchestrator |
| #18 cycle 2 rework | R-18-5～R-18-8（`decision-20261119-issue18-qda.md`）加 R-18-9～R-18-13（本 record）。派工內容引用 FA ruling、兩份 decision record 與 `derivation-spec-e1.md` 第 13 節 | #18 Executor |
| #18 cycle 2 R1 | Pack 加入本 record；R1-18-01 依第 3 節的語義判定 | Primary Reviewer |
| #19 | R-19-9～R-19-11（與既有的 R-19-1～R-19-8 並列） | #19 Executor |
| #22、#23 | R-22-6、R-23-6 | 各 Ticket 的 Executor |
| SIA | 第 3.6 節 | Orchestrator（pack）；SIA Reviewer |
| G-E2 | 第 6 節末列 | DA（G-E2 derivation） |

既有 evidence：#18 cycle 1 的 pytest、突變與 R1-18-02～04 的 RESOLVED 不受影響；cycle 2 保留並通過它們（FA ruling 第 3.4 節結果 4），測試中合成值的調整依 R-18-13。CL-E1-6 的要求不受影響。

## 10. 檔案與執行紀錄

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261119-issue18-qda1-escalated.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在第 13 節末追加「Clarifications（2026-11-19，續）」：CL-E1-7 的摘要與指向本 record；既有文字沒有改動 |

兩個檔案的 SHA-256 由本 DA 在回報中提供，記在 Orchestrator 的 run record（本 record 不能包含自己的雜湊）。

執行：`git rev-parse HEAD`（`b3eed05`）、`git status --short`（空）、`git diff --stat e120877 HEAD -- src tests`（空）、`git ls-files`（明確路徑：`src/moto_copilot/contracts`、`src/moto_copilot/ingest`、`src/moto_copilot/pace`、`experiments/e1_lite`、`tests/test_freeze_manifest.py`）、`git ls-files --eol`（兩個 record 檔）與 `tail -c 300 … | od -c`（確認 `derivation-spec-e1.md` 的工作檔是 CRLF）；五次 stdin 探測（第 2 節；第二次因探測腳本的錯誤中止）；以 `grep` 在明確的檔案路徑中定位行號；以一個 stdin 腳本把第 13 節的追加段落依該檔既有的 CRLF 以位元組接在檔尾（接上之前與之後核對既有位元組不變；`git diff --numstat` 為 6 行新增、0 行刪除）；寫完之後 `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -rxXs`，結果見回報。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）、私人 GPX 或保留行程；沒有執行 `experiments/` 下任何腳本；沒有讀 `.env` 或任何憑證；沒有使用 `git status --ignored`；沒有呼叫 GitHub，沒有網路請求；沒有讀寫 session scratchpad 的檔案；沒有修改實作、測試、worklog、`DESIGN.md` 或 `docs/spec/`；沒有派工任何 subagent；沒有 commit。

Decision: Q-DA-18-1——CL-E1-7。FM-4「不含座標」是不以寫法為限的實質義務；E1-2 的結構檢查不以內容辨識座標，而以各字串欄位的封閉語法（FG-1～FG-9）保證每個值只能被讀成該欄位宣告的量，語法內的值是否如實由來源（E1-3、FM-8、G-11）承擔；CL-E1-5 的掃描保留為有界的補充，「形如座標」不是 FM-4 對座標的定義。**#18 需要修改**（R-18-9～R-18-13，與 R-18-5～R-18-8 同屬 cycle 2 的一次 rework）；#19（R-19-9～R-19-11）、#22／#23（R-22-6／R-23-6）。分支 (a)。不改變 accepted 語義；在 OC-1 boundary 內；不需要 acceptor；沒有 escalation。
