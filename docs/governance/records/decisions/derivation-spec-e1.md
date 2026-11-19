# Derivation record — SPEC-E1：E1 Lite 的程式、分析計畫與凍結（G-E1）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-e1`（v1，2026-11-18） |
| Spec | **SPEC-E1 v1**＝第 2 節引用的既有段落（commit `354cf4f0f8ebee8b693235c2eee5e17717f56594` 的內容）＋第 4 節的 DA 決定（分析計畫 AP-1～AP-13、凍結清單 FM-1～FM-8、隔離的評估腳本 IS-1～IS-7、其他 DD-E1-*）＋第 6 節的 Ticket 定義＋第 8 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第三個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261118-oc1-run3.md`（第 5 節 frontier 第 1 列「G-E1 derivation」） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`DESIGN.md`、`docs/spec/`、`docs/cr/` 自 `873e37a` 起沒有變更（前一 run 的 phase acceptance 已核對；本 record 引用 `354cf4f` 的內容，與 `873e37a` 相同） |
| 跨 Spec 的決定 | `decision-20261117-oc1-first-run-derivation.md`（BD-1～BD-5、§4、§6 G-E1／G-E2／G-REG 列）；`decision-20261118-spec-r1-phase-acceptance.md` §10（SIA-R1-G11：G-E1 的 Spec 可以開始 derivation；以真實行程執行未 ready）；`decision-20261118-issue14-c141.md` §6（TI-C14-5）；`decision-20261117-high-risk-categories.md` |
| Lane | Formal（Spec＋Tickets＋Orchestrator）：七張 Ticket 與依賴（治理 §3.6-C），並建立 E1 與 E2 共用的設計基線（凍結清單格式、隔離的評估腳本；治理 §3.6-B） |
| Tickets | E1-1～E1-7（第 6 節）。GitHub Issues 尚未建立；依 OC-1 §4.1、D-3 建立，Issue 內文依第 6.0 節的規則取自本 record。Issue 建立前不得啟動 |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義；七張 Ticket 以合成資料可完成，**implementation-ready（Issue 建立後）**。12/5 凍結所需的真實資料步驟（第 5 節 G-4～G-11）全部 **BLOCKED**，required authority = acceptor（RB-7、OC-1 §4.2）；本 Spec 的 Tickets 不涵蓋，也不得以合成資料冒充。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 §2.1 第 1 項：Must 模組 `experiments/e1_lite/`、`tests/`。
- OC-1 §2.1 第 5 項：「實驗的程式與凍結：E1 Lite 與 E2 的程式、題庫、Oracle、凍結清單與分析計畫（`DESIGN.md` §6.2、§6.3、§9.3 的 12/5 凍結）。**正式執行不在本授權內**，見第 4.2 節。」本 Spec 只承接其中 E1 Lite 的程式、分析計畫，以及 E1 與 E2 共用的凍結清單格式與隔離評估腳本的 E1 部分。
- OC-1 §2.3：私有資料、保留行程在分析方法與模型設定凍結前不得讀取、測試只用合成資料（RB-7）；付費（本 Spec 不需要任何 API 支出）；時程（12/5 之後不加功能）。
- OC-1 §3.1：AB-11 的 E1 部分；AB-10、AB-13 的部分（第 7 節）。§3.2：AB 的 PASS／FAIL／BLOCKED 語義。
- OC-1 §4.1：DA derive「E1 Lite 等目前沒有票的工作」的 Spec 與 Tickets；建立 derived Issues（D-3）。
- OC-1 §4.2：**E1 Lite 的正式執行只在 acceptor 的指示下進行；保留行程的解封由 acceptor 決定**；RB-1～RB-7。
- OC-1 §5：完成期限 2026-12-20；`DESIGN.md` §9.3 的 12/5 凍結。

## 2. Spec 的內容（引用）

| 來源（commit `354cf4f`） | 引用的段落 |
| --- | --- |
| `DESIGN.md` §5 | 契約 1 全部（含「凍結之前不產生保留行程的列」）、契約 3 全部；「版控外的私有資料」表中「行程對照表」「私有版衍生路段表」「保留行程的指定清單」三列；「行程挑選原則」一句 |
| `DESIGN.md` §6.1 | 時間的定義、算式、餘裕係數的規則與留一趟的程序、分級門檻的規則、研究用與使用者的 Profile 分開、用語限制；「CR-01 檢查 C2 的發現」與「停等寬放的試算」兩段**只作為已知污染與先例的背景，其數字不是 E1 Lite 的結果** |
| `DESIGN.md` §6.2 | 全部（表格、參數的來源與凍結、H1、比較對象的限制、保留行程的選取規則與套用結果、和 E2 Oracle 的先後順序、已知的污染、配速的計算方法、資料範圍檢查、驗收標準 1–4） |
| `DESIGN.md` §9.1、§9.2、§9.3 | `experiments/e1_lite` 列；`experiments/e1_lite` 的依賴（`ingest`、`pace`）；12/5 列與 M4 列；保護實驗時間的規則 |
| `docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md` | §1.2（研究用配速表的完整性）、§1.5（E1 的兩種比較）、§1.6 的 SB2-T10 與 SB2-T12 的 E1 部分、SB2-T11、SB2-T13 |
| `docs/spec/SPEC-001-plan-schema.md` | 第 9 節 S34、S45 的 E1 部分；7.11 中 `ridden_share_pct` 的演算法參數（只引用參數：100 m、50 m、連續 3 點） |
| `docs/cr/CR-01-proposal-alignment.md` | §8「E1」段；§11 D4、D5；§13（保留行程的選取規則）；§18 P-5、P-6、P-7 |
| 既有程式（引用其行為，不重新定義） | `src/moto_copilot/pace/table.py` 的 `timed_rows`、`tercile_thresholds`、`classify`、`category_scheme`、`loo_folds`、`margin_from_residuals`、`build_pace_table`、`create_pace_table`（SPEC-B1 CL-B1-4、CL-B1-12～15 定義的行為）；`src/moto_copilot/ingest/` 的 `IngestParams`、`build_rows`、`to_public`、`read_gpx`、`__main__.py` 的 `load_manifest`／`select_pace_trips`／`check_pace_entries`（CL-B1-3、CL-B1-11）；`src/moto_copilot/routing/` 的 `get_route`、`SnapshotStore`、`FrozenEntry`、`decode_polyline6`（SPEC-R1） |
| 先例（只讀原始碼，沒有執行） | `experiments/cr01_checks/designate_holdout.py` 的保留清單雜湊算法；`data_common.py` 的 `MIN_SEGMENTS = 30`；`data_sb2_stop_allowance.py` 的 B0、B1 定義；`data_c2_loo.py` 的誤差定義與分組；`routing_c1_curvature.py` 的路段選取常數；`routing_landmarks.py` 的公開地標名稱 |

**不屬於本 Spec**（SIA 不得記為已涵蓋，另見第 8.2 節）：E2 的任何部分（題庫、標準答案、Oracle、Runner、三組設定、提示、Pilot、模擬預報、凍結清單中 E2 的段落、封存資料中 E2 的部分，G-E2）；停等寬放的回歸檢查（G-REG）；任何以真實資料執行的步驟（第 5 節的 BLOCKED 項目）；`DESIGN.md` §11 Results 與其他文件的更新（G-DOC）；`ridden_share_pct` 在產品端的實作（G-RTE）；Should 的多元迴歸與 LightGBM（OC-1 D-2）；凍結的 Demo 與 E2 Runner 如何把凍結清單轉成 `FrozenEntry`（G-E2、G-APP）。

## 3. Boundary determination

**在 OC-1 boundary 內。** 依據：

1. **範圍。** OC-1 §2.1 第 5 項明列「E1 Lite 的程式、凍結清單與分析計畫」；§4.1 明列 DA derive E1 Lite 的 Tickets；`experiments/e1_lite/` 是 §2.1 第 1 項的 Must 模組。本 Spec 沒有新增 Must、沒有引入 Should、沒有恢復 Scope Reduction（不比較 Google Maps、不做 P90 或分位數模型、不做迴歸或 LightGBM）。
2. **正式執行在 boundary 外，由 acceptor 保留。** OC-1 §2.1 第 5 項與 §4.2 把正式執行與保留行程的解封保留給 acceptor。本 Spec 的 Tickets 只建立程式、文件與合成資料的測試；所有讀取 `data/`、私人 GPX、保留行程，或產生真實凍結產物的步驟，都列為第 5 節的 BLOCKED work items，不是 Ticket。
3. **分析計畫的未定項目是 derived contract 的設計，屬 DA。** `DESIGN.md` §6.2 寫明這些項目「尚未寫定」，要在讀取保留行程之前寫定並記錄日期，但沒有把它們保留給 acceptor；OC-1 把分析計畫列為範圍內的交付物、授權 DA derive。第 4.1 節逐項說明每個決定的依據，都錨定在已接受的定義、已接受的演算法參數或技術檢查已用過的先例上；沒有一項改變 OC-1 的 intent、scope、constraints 或 acceptance semantics（治理 §5.3 第 2 類）。acceptor 的既有裁決（2026-11-15 的兩種比較、B0／B1、餘裕係數的規則、保留行程的選取規則、P-5、P-6）原樣引用，沒有改寫。
4. **與 Spec Blockers 的關係。** 本 Spec 不依賴 SB-3、SB-4、SB-5、SB-6、SB-10 的任何內容（不碰 Plan Schema、天氣、Planner、Validator）。所用的 `ingest`、`pace`、`routing` 行為都已由 SPEC-B1、SPEC-R1 phase-accepted。
5. **限制。** 測試只用合成資料，不連網；不讀 `data/`；公開輸出只有彙總數字（CR-01 D5；`DESIGN.md` §6.2「公開的是彙總數字」）。
6. **與 E2 的分界。** 凍結清單與隔離的評估腳本是 E1 與 E2 共用的機制（`DESIGN.md` §6.2、§6.3）。本 Spec 定義共用的容器與 E1 的部分，並為 E2 留下明確的擴充點（FM-7、IS-6）；E2 的內容由 G-E2 定義。這是分工，不是本 Spec 替 G-E2 作決定。

## 4. DA 決定與 clarifications（SPEC-E1 的一部分）

### 4.1 分析計畫（`DESIGN.md` §6.2「分析計畫」列）

**誰決定。** 下表逐項標示：「已寫定」是 acceptor 2026-11-15 的裁決或 `DESIGN.md` 已寫定的內容，本 Spec 原樣寫入計畫；「DA 決定」是本 record 依治理 §3.6-A、§5.3 第 2 類寫定的設計（既有來源只有一種合理解讀而尚未寫下，或以已接受的先例錨定）；「需要 acceptor」是本 record 不能決定的事項。沒有任何一項需要 acceptor 確認才生效；需要 acceptor 的只有第 4.1.2 節列的資料範圍與資料存取事項。

| ID | 項目 | 決定 | 性質與依據 |
| --- | --- | --- | --- |
| AP-1 | 資料範圍 | 配速行程＝行程對照表中依 CR-01 §13 指定為 `pace` 的 16 趟；保留行程＝4 趟；被排除的 1 趟不進任何計算。不設任何適用範圍的排除規則：整趟評估，平直路段在範圍內（`DESIGN.md` §6.2「CR-01 改為整趟評估之後，平直路段回到評估範圍」）。行程數與角色以凍結時的行程對照表為準，由 FM 的保留清單雜湊核對 | 已寫定（趟數、選取規則）＋DA 決定（不設排除規則）。資料範圍檢查與被排除行程的重新裁決見 4.1.2 |
| AP-2 | 評估單位與時間定義 | 整趟＝一個 GPX 檔裁切後的記錄範圍。移動時間＝`moving_time_s`；記錄範圍內的騎乘時間＝`moving_time_s`＋`short_stop_time_s`。不含長停留，不是門到門的總歷時；報告與簡報寫明這個定義 | 已寫定（§6.1、§6.2、SPEC-RESOLUTION-001 §1.5） |
| AP-3 | 可計時的路段與 `suspect` 的處理 | 可計時的路段＝`quality = ok`、`seg_category` 不是 `null`、`curvature_deg_per_km` 不是 `null`、`length_m` > 0、`moving_time_s` > 0 的列（配速行程即 `pace.timed_rows`；保留行程用同一條件，只是 `trip_role` 是 `holdout`）。`suspect` 與 `invalid` 的路段**同時從預測與實際中排除**，不補值、不按比例放大。每一層另報告被排除的路段數與被排除長度占裁切後長度比例的中位數（彙總）。沒有可計時路段的行程記為「未比較」 | DA 決定。依據：§6.2 指標列「只算可計時的路段」；契約 1 不變條件 3、4（`suspect` 有疑慮、不進配速表）；CL-B1-12；檢查 C2 與試算都只用 `ok` 路段。只有一種合理解讀：把 `suspect` 計入實際時間而預測不計，或反之，會使兩邊的範圍不同 |
| AP-4 | 驗證方式與模型設定 | 配速行程：留一趟交叉驗證。每一折以其餘行程**重算分級門檻**（CL-B1-4 第 2 項）並重新分類，以 `min_segments = 30`、`method = median_unweighted` 建立該折的配速與停等比例；被拿掉的那一趟依該折的門檻分類它的可計時路段。一折「計入」的條件與 `pace.loo_folds` 相同：被拿掉的那一趟有可計時路段，而且它的每個類別在該折都有配速。保留行程：用凍結的 `research-` 配速表——門檻由表頭的 `category_scheme`（`curv-tercile-<c1>-<c2>`）還原、配速與停等比例取自類別紀錄；任何一個用到的類別沒有配速時，該趟「未比較」 | 每一折重算門檻、不計入的折：已寫定（§6.1、§6.2）。`min_segments = 30`：DA 決定——檢查 C2、試算與 C1 都用 30（`data_common.py`），SPEC-RESOLUTION-001 §1.3 寫「正式的參數要由實作後的程式以同樣的程序重算」。`method`：契約 3 固定為 `median_unweighted`；E1 不做方法選擇（第 4.4 節 DD-E1-4） |
| AP-5 | 模型與 baseline | 以訓練集（留一趟的其餘行程，或保留行程時的 16 趟配速行程）的可計時路段計算。**M1 移動時間**＝Σ `length_m` ÷ `speed(c)`；**M1 騎乘時間**＝Σ `length_m` ÷ `speed(c)` ×（1＋`stop_ratio(c)`）。`speed` 用配速表中的值（`pace` 取到小數兩位的 `speed_kmh`）。**B0**＝Σ `length_m` ÷ v0，v0 是訓練集全部可計時路段移動速度（`length_m` ÷ `moving_time_s`）的不加權中位數，不分類、不設 `min_segments`。**B1**＝Σ `length_m` ÷ v1，v1＝訓練集 Σ `length_m` ÷ Σ（`moving_time_s`＋`short_stop_time_s`）。**對照列 R**＝Σ `length_m` ÷ v0 ×（1＋ρ），ρ＝訓練集 Σ `short_stop_time_s` ÷ Σ `moving_time_s`。移動時間的比較是 M1 對 B0；騎乘時間的比較是 M1 對 B1，另列 R | 已寫定（兩種比較、B0、B1、R：2026-11-15）。操作定義：DA 依試算腳本（`data_sb2_stop_allowance.py` 的 `one_speed`、`ride_speed`）寫定 |
| AP-6 | 指標 | 以趟為單位：誤差 e＝（預測 − 實際）÷ 實際。MAPE＝|e| 的平均 × 100；平均帶符號誤差＝e 的平均 × 100；MAE＝|預測 − 實際| 的平均（秒，報告時另換算為分鐘）；另列趟數與偏樂觀（預測 < 實際）的趟數。**所有模型在同一組行程上比較**：M1 計入的行程；其他行程記為「未比較」並列出原因與趟數。分組：全部、C1、C2＋C3（H1 用）、C2、C3；一趟屬於某組的條件是它在該組至少有一個可計時路段，該組的預測與實際只加總該組的路段；類別依該折（或研究用配速表）的門檻 | 指標名稱：已寫定（§6.2）。誤差與分組的定義：DA 決定，與檢查 C2 的定義相同（`data_c2_loo.py`）。同一組行程：DA 決定，依據 §6.2「各項分開報告，不混淆比較對象」 |
| AP-7 | 保守估計的描述性計數 | 騎乘時間：「實際 ≤ M1 預測 ×（1＋`margin_coeff`）」的趟數，`margin_coeff` 取凍結的研究用配速表表頭。配速行程的留一趟殘差就是 `margin_coeff` 的計算依據，所以這個計數**依建構方式最多兩趟不成立，不是獨立的檢查**，報告必須寫明；保留行程的計數只作描述。不稱為覆蓋率、P90 或任何百分位數 | 規則：已寫定（§6.1）。配速行程上的標示：DA 決定，依據 §6.1「描述性的設定值，沒有覆蓋率的保證」 |
| AP-8 | 熟悉與不熟悉的分界 | 每一趟的「重疊比例」：沿該趟裁切後的軌跡每 100 m 取一點，50 m 內有任何一趟**參考行程**的裁切後軌跡點算接近；連續接近少於 3 點的片段不算；比例＝接近的點數 ÷ 全部取樣點數，取整數百分比，不分方向。參考行程：配速行程的留一趟用其餘 15 趟（該折的訓練集）；保留行程用 16 趟配速行程。**重疊比例 ≥ 50% 為熟悉，否則為不熟悉。** 只公開各層的彙總數字，每趟的比例只留在版控外 | DA 決定。量法：`DESIGN.md` §6.2「依行程和其他歷史軌跡重疊的比例區分」、CR-01 §8「依騎過多少」，以 SPEC-001 7.11 已裁決的 `ridden_share_pct` 演算法參數計算（不在 E1 中重新設計一種量法）。門檻 50%：「大多數取樣點接近其他行程的軌跡」。不構成 E-DA/D1：這是事前寫定的描述性分層，後果只是一張描述表中各趟的歸屬，不影響任何 gate、H1 的判定或產品行為；任何在讀取保留行程之前寫定的門檻都是合法的事前設定，證據沒有指向其他值 |
| AP-9 | 小樣本 | 任一報告格（資料集 × 比較 × 分組 × 熟悉度）少於 3 趟時只列趟數，不列 MAE、MAPE、平均帶符號誤差，也不下結論 | 已寫定（§6.2） |
| AP-10 | H1 的判定 | 只用配速行程的留一趟、移動時間的比較、C2＋C3 組、同一組行程：趟數 ≥ 3 而且 M1 的 MAPE **嚴格小於** B0 的 MAPE 時記為「支持 H1」；趟數 ≥ 3 而不成立時記為「不支持 H1」；少於 3 趟時記為「趟數不足，不下結論」。報告寫明這是開發數字，不是事前預測（檢查 C2 已預覽；停等寬放與 `ingest` 的修正都以這 16 趟為依據），並揭露保留行程在 M1 Spike 中的污染。保留行程的結果只作描述，不用來判定 H1 | H1 與「保留行程不判定假設」：已寫定（§6.2）。「嚴格小於」與趟數下限：DA 決定（相等不算低於；趟數下限沿用 AP-9） |
| AP-11 | 路線引擎時間的路段選取規則 | 見第 4.2 節 RE-1～RE-9 | DA 決定，依據 P-6 與 C1 的事前寫定常數 |
| AP-12 | 報告的規則 | 公開的結果表只有彙總數字：沒有 `trip_id`、座標、日期時間、檔名或路徑、地標的經過順序。每一份結果帶凍結清單的 `manifest_id` 與 SHA-256、封存資料的 SHA-256（有時）、使用的路線快照 `snapshot_id`；寫明 AP-2 的整趟定義、AP-7 的標示、「保守估計不是 P90，也沒有覆蓋率的保證」、「路線引擎的時間不代表 Google Maps 或一般導航，也不是整趟的比較」、未比較的趟數與原因。未執行的部分寫 NOT RUN。以合成資料產生的輸出，每一份的標題都標明「SYNTHETIC — not an E1 Lite result」 | DA 決定，依據 root `CLAUDE.md` 的誠信與用語規則、CR-01 D4、D5、`DESIGN.md` §6.2 |
| AP-13 | 計畫的版本與不變 | 計畫以 `E1-AP-v1` 識別，寫定日期是它的檔案（E1-1）加入 commit 的日期，SHA-256 記入凍結清單。讀取任何保留行程之前若必須修改，只能發布新版本（`E1-AP-v2`…）並由 DA 以 decision record 寫明理由；凍結清單指向的版本才是正式計畫。**讀取保留行程之後不改** | 已寫定（「寫定並記錄日期，之後不改」，§6.2）＋DA 決定（版本化的方式） |

#### 4.1.1 已寫定、原樣寫入計畫的項目

兩種時間的定義；B0、B1 與對照列；餘裕係數的規則與它的留一趟程序（每一折重算分級門檻；算不出配速的折不計入）；E1 在配速行程上的留一趟用同一個程序；分層（C2＋C3 對 C1、熟悉對不熟悉）；「任一分層少於 3 趟時只列趟數」；H1 與其判定資料；保留行程只描述；不和 Google Maps 比較；路線引擎時間只在公開地標之間、時間定義相容的路段另列（P-6）；保留行程的選取規則與清單雜湊 `17c33336b06b2fb114b48ae726f1416b6d4c97076776698dddf76689c5c18c02`；已知的污染。

#### 4.1.2 本 record 不能決定、需要 acceptor 的事項

| # | 事項 | 為什麼不是 DA 的決定 | 對計畫的影響 |
| --- | --- | --- | --- |
| AQ-1 | 2026-11-14 的「正式 E1 Lite 之前的資料範圍檢查」（`DESIGN.md` §6.2，尚未執行）是否仍要執行 | 那是 acceptor 的直接指示；CR-01 改為整趟評估之後文件寫「平直路段回到評估範圍」，但沒有寫明該指示被取消。指示是否仍有效，只有 acceptor 能說。執行它要讀配速行程（RB-7） | 本計畫 AP-1 預設不設排除規則。acceptor 若要執行並據此排除資料，排除規則必須在讀取保留行程之前定案，計畫改為新版本（AP-13） |
| AQ-2 | 被排除的那 1 趟是否在凍結前重新裁決（CR-01 §13 第 1 條「等專題負責人重新裁決」；P-7 確認維持排除） | 資料範圍的裁決屬 acceptor | 沒有新的裁決時，維持排除。凍結之後重新歸類會改變凍結的訓練資料，屬第 5.3 節的 contract change |
| AQ-3 | 路線引擎欄位所用地標清單是否納入 C1 的候選地標（第 4.2 節 RE-1） | 候選清單在 `data/private/cr01/`（`routing_landmarks.py` 第 37–40 行的註解：與路段長度一起可能暗示騎過哪些路），讀取要 RB-7 的明確路徑授權；它「寫於讀取任何騎乘資料之前」的陳述本 record **NOT VERIFIED** | 未授權時只用版控內的 12 個公開地標；兩種情形都在讀取保留行程之前決定，並記在凍結清單 |

acceptor 若要改變第 4.1 節中 DA 決定的任何一項，必須在讀取保留行程之前；本 record 會依指示發布新版本。這一句只說明時點，不是請求確認：第 4.1 節自本 record 起即為 SPEC-E1 的內容。

### 4.2 路線引擎時間的路段選取規則（AP-11）

| ID | 規則 |
| --- | --- |
| RE-1 | **地標清單。** 只用公開地標。名稱清單：`experiments/cr01_checks/routing_landmarks.py`（commit `354cf4f`）`NEAR` 中的 12 個名稱（五條參考路線的起點與折返點，含兩個替換名稱）；acceptor 依 AQ-3 授權時，另加 `data/private/cr01/routing_c1_candidates.json` 的候選名稱。座標取自對該名稱的地名查詢結果（既有的私有快取需要 RB-7 的路徑授權；重新查詢需要 acceptor 的網路請求指示），每筆附出處。地標檔（名稱、緯度、經度、出處）的 SHA-256 與採用的清單範圍（`public12` 或 `public12+c1`）記入凍結清單（FM-4）；地標檔不進版控，除非 acceptor 依 RB-7(3) 另外授權 |
| RE-2 | **經過。** 一趟裁切後的軌跡進入地標 300 m 內，取該次的最近點；同一地標的兩次接近之間沿軌跡超過 2 km 時算兩次經過（C1 的常數） |
| RE-3 | **路段的選取。** 依經過的順序：從第一次經過 i 開始，取最小的 j > i，使沿軌跡的距離 ≥ 15 km，而且 i 到 j 之間（含兩端）沒有同一個地標出現兩次；(i, j) 是一段，下一段從 j 開始；從 i 找不到 j 時，改從下一次經過開始，直到最後一次經過。每一段是有方向的（A → B）。選取只在本機以軌跡計算，不送出任何軌跡點 |
| RE-4 | **路線引擎的時間。** 對每一個不同的有方向地標對（A → B），以 `routing.get_route` 的一般模式、`one_way`、只含兩個地標位置的請求取得路線（SPEC-R1 的採用規則全部適用）；引擎時間＝採用的路線快照中 `outbound` 那一筆的 `engine_time_s`。不採用（路線錯誤代碼）時該段「未比較」，記錄代碼。一次執行中不同的地標對超過 30 個時，在送出任何請求之前停止並回報，不截斷、不抽樣 |
| RE-5 | **路線與騎過的路相同。** 以 100 m 間距取樣：路線的取樣點有 ≥ 95% 在行程子軌跡 120 m 內，而且子軌跡的取樣點有 ≥ 95% 在路線 120 m 內；並且同方向（子軌跡上離路線起點最近的取樣點，早於離路線終點最近的取樣點）。不成立時該段「未比較：路線引擎走的路與行程不同」 |
| RE-6 | **子軌跡的時間。** 子軌跡＝裁切後軌跡從 i 的最近點到 j 的最近點（含兩端）。以 `ingest.build_rows` 處理子軌跡，參數用凍結的 `IngestParams`，只把 `trim_m` 改為 0（不再裁切；其他參數不變，所以停止步的判定相同）。得到的列全部可計時（AP-3）才比較，否則「未比較：子軌跡有不可計時的路段」。實際移動時間＝Σ `moving_time_s`；實際騎乘時間＝Σ（`moving_time_s`＋`short_stop_time_s`）。子軌跡邊界上的停等事件只計入邊界內的部分，這是已知的近似，報告寫明 |
| RE-7 | **個人配速的預測。** 子軌跡的列依適用的門檻分類（配速行程用該趟被拿掉的那一折；保留行程用研究用配速表），M1 移動時間與騎乘時間依 AP-5；任何類別沒有配速時「未比較」 |
| RE-8 | **時間定義。** 引擎時間與 M1 都分別對照實際移動時間與實際騎乘時間，兩種定義並列，不宣稱哪一個是引擎時間的對應定義。誤差 e 依 AP-6，以「段」為單位彙總（段數、涵蓋的趟數、MAPE、平均帶符號誤差），另列沒有任何一段的趟數（「未比較」）。這一欄不是整趟的比較 |
| RE-9 | **隱私。** 送往路線服務的只有兩個公開地標的位置與通用的請求內容（SPEC-R1 CL-R1-9）。某一趟經過哪些地標、各段的長度與時間只留在版控外；公開的是彙總數字 |

### 4.3 凍結清單（freeze manifest）的檔案格式與核對方式（承接 TI-C14-5）

| ID | 決定 |
| --- | --- |
| FM-1 | **一份檔案、E1 與 E2 共用。** UTF-8 的 JSON 物件，`format` 是 `moto-freeze-manifest/1`。正式的凍結清單放在版控內的 `experiments/freeze/<manifest_id>.json`，以 commit 作為凍結日的紀錄（AB-11）；`manifest_id` 是 `FM-<YYYYMMDD>-<NN>`。凍結清單只寫一次（以「不存在才建立」的方式寫入），之後不修改、不刪除 |
| FM-2 | **頂層欄位（`format` 1 的封閉集合）。** `format`、`manifest_id`、`created_at`（`+08:00`）、`data_origin`（`real` 或 `synthetic`）、`research_pace`、`derived_segments`、`holdout`、`analysis_plans`、`code`、`landmarks`、`route_snapshots`。缺任何一個或出現其他鍵：不合格 |
| FM-3 | **各段的內容。** `research_pace`：`pace_version`（必須符合 `^research-[0-9]{2,}$`；`user-` 不合格，SB2-T10）、`file`（檔名）、`sha256`、`category_scheme`、`margin_coeff`、`margin_basis`、`min_segments`、`method`、`ingest_version`、`n_trips`。`derived_segments`：`file`、`sha256`、`version`（固定 `public`）、`n_rows`、`ingest_version`。`holdout`：`count`、`list_sha256`、`rule`（`CR-01 §13 (frozen 2026-11-15)`）。`analysis_plans`：`{"e1": {"plan_id", "path", "sha256"}}`。`code`：`normalization`（固定 `crlf-to-lf`）、`files`（相對路徑 → SHA-256）。`landmarks`：`null`，或 `{"file", "sha256", "list_basis"}`（`public12`／`public12+c1`）。`route_snapshots`：清單，每項恰有 `route_id`、`request_key`、`snapshot_id`、`sha256` |
| FM-4 | **格式規則。** SHA-256 是 64 個小寫十六進位字元。`file` 是不含任何目錄、磁碟代號、`..` 或 `:` 的檔名；`path` 是 repo 根目錄下以 `/` 分隔的相對路徑。凍結清單**不含** `trip_id`、座標、日期時間（`created_at` 除外）、私有路徑。`research_pace` 中的數值（門檻、餘裕係數）是 `DESIGN.md` §9.3 要求凍結並可查的設定值，不是位置資訊 |
| FM-5 | **保留清單的雜湊。** `list_sha256`＝SHA-256（UTF-8 的「保留行程 `trip_id` 依字典順序以 `,` 相接」），與 `designate_holdout.py` 的算法相同，所以真實清單的值必須等於 `17c33336…8c02`。`count` 等於清單的趟數 |
| FM-6 | **程式指紋。** `code.files` 的範圍由凍結用的腳本依固定規則產生：`src/moto_copilot/ingest/` 與 `src/moto_copilot/pace/` 下全部 `.py`；`src/moto_copilot/contracts/` 的 `__init__.py`、`schemas.py`、`validate.py`、`freeze_manifest.py`；`experiments/e1_lite/` 下全部 `.py`。每個檔案的 SHA-256 以「把 CRLF 換成 LF 之後的位元組」計算（避免 checkout 的換行差異）。核對時，依同一規則列出的檔案集合必須**完全相同**，每個雜湊都相同 |
| FM-7 | **`route_snapshots` 與 `FrozenEntry` 的對應（TI-C14-5）。** 每項的 `request_key`、`snapshot_id`、`sha256` 與 SPEC-R1 R1-2 的 `FrozenEntry(request_key, snapshot_id, sha256)` **同名、同值**，不轉換；`route_id` 是 E2 題目指定快照用的代號，必須是 `RS-` 加上與 `snapshot_id` 相同的 10 碼十六進位。同一個 `snapshot_id` 或 `request_key` 只能出現一次。嚴格模式的語義不變（只用清單指定的快照、核對位元組的 SHA-256、任何不符就停止、不回退）。E1 不使用這一段（E1 的路線引擎時間在執行時取得，見 DD-E1-3），所以 E1 的凍結清單可以是空清單；由凍結清單建立 `FrozenEntry` 並交給 `routing` 的程式屬 G-E2／G-APP。E2 需要的其他段落（題庫、標準答案、資料快照、路線目錄、提示與設定）由 G-E2 以新的 `format` 版本加入；新版本的 Spec 必須寫明 E1 的核對程式如何處理它 |
| FM-8 | **核對（SB2-T12、S45）。** E1 的每個腳本（凍結用的腳本完成寫入後的自我核對、隔離的評估腳本、E1 的執行程式）在讀取任何資料之前：(1) 凍結清單的格式合格；(2) `research_pace` 與 `derived_segments` 的檔案存在，位元組的 SHA-256 相同；(3) 研究用配速表的表頭與 FM-3 的各值相同，`pace_version` 是 `research-`，契約 3 的驗證（含衍生路段表）沒有違反；(4) 衍生路段表的每一列都是 `pace`、只有一個 `ingest_version` 而且等於清單、行程集合等於配速表表頭的 `trip_ids`；(5) 計畫檔與程式指紋相同。**任何一項不符就停止**（明確的例外），不產生部分結果、不回退到其他檔案或版本 |

**取代與作廢。** 凍結清單寫入後若發現錯誤，只能在讀取任何保留行程之前，以新的 `manifest_id` 發布新的凍結清單，並由 DA 以 decision record 寫明理由與影響；舊檔不修改。讀取保留行程之後，封存資料綁定它所用的凍結清單（IS-5），不再取代。

### 4.4 隔離的評估腳本（只在凍結後讀保留行程）與其他決定

| ID | 決定 |
| --- | --- |
| IS-1 | **唯一的入口。** `experiments/e1_lite/holdout_eval.py` 是唯一會開啟保留行程 GPX 的程式。E1 的其他程式只讀公開版衍生路段表、研究用配速表、封存資料與配速行程的 GPX（配速行程只經 `ingest` 既有的 `load_manifest`、`select_pace_trips`、`check_pace_entries` 開啟），沒有接受保留行程 GPX 的參數 |
| IS-2 | **開啟任何 GPX 之前的檢查。** FM-8 全部通過；`IngestParams()` 的 `ingest_version` 等於凍結清單；行程對照表中 `trip_role = holdout` 的項目趟數與 FM-5 的雜湊都等於凍結清單；保留行程與研究用配速表的 `trip_ids` 沒有交集；研究用配速表的每一趟在行程對照表中都是 `pace`；封存檔不存在。任何一項不成立就拒絕，沒有任何 GPX 被開啟 |
| IS-3 | **開啟的範圍。** 只開啟保留行程（產生衍生列與幾何）與研究用配速表的 16 趟配速行程（只作 AP-8 的參考軌跡），都以行程對照表列出的確切名稱、一般檔案、不是連結、只有一個 hard link 為條件（與 CL-B1-11 對配速行程的檢查相同）；被排除的行程與其他項目不開啟 |
| IS-4 | **產生的內容。** 保留行程的衍生路段表（私有版，`trip_role = holdout`，以凍結的 `IngestParams()` 產生，通過契約 1 的驗證）；每趟的重疊比例與熟悉度（AP-8）；每趟依 RE-2、RE-3 選出的路段（地標名稱對、子軌跡的點、RE-6 的列）。不建立、不修改任何配速表；不匯入也不呼叫 `create_pace_table`、`build_pace_table`、`loo_folds`、`margin_from_residuals`；不寫入凍結檔所在的目錄 |
| IS-5 | **封存資料。** 一個 JSON 檔（`format`：`e1-holdout-archive/1`），寫到呼叫者提供的版控外目錄，只寫一次；已存在時在開啟任何 GPX 之前拒絕，所以保留行程的原始檔只讀一次。內容：`manifest_id`、凍結清單檔案的 SHA-256、`ingest_version`、保留行程的趟數與清單雜湊、`created_at`、`data_origin`、IS-4 的內容。腳本只印出趟數與封存檔的 SHA-256；不印 `trip_id`、座標、日期時間或檔名。之後的報告只讀封存檔，並核對它的 SHA-256 與它記錄的凍結清單雜湊 |
| IS-6 | **E2 的部分。** E2 真實行程題的 Oracle 答案與 E1 的最後報告共用同一次讀取（`DESIGN.md` §6.2、§6.3、§9.3）。本 Spec 只定義封存資料中 E1 的部分。**在 G-E2 以新版本定義 E2 的部分（或 acceptor 另作決定）之前，不得以真實資料執行本腳本**（第 5 節 G-13）；否則保留行程必須讀第二次，違反「之後不再讀原始檔」 |
| IS-7 | **觸發與授權。** 腳本本身不判斷授權；以真實資料執行它就是保留行程的解封，只在 acceptor 指示下進行（OC-1 §4.2；RB-7(2)）。測試只用合成的行程對照表、合成 GPX 與合成的凍結清單 |
| DD-E1-1 | **位置。** 凍結清單的格式與核對放在 `src/moto_copilot/contracts/freeze_manifest.py`：它是資料契約的一部分，只用標準函式庫與 `contracts` 本身，不匯入 `ingest`、`pace`、`routing` 或其他產品模組，因此 E2 的 Oracle 之後也能使用（`DESIGN.md` §9.2 禁止 Oracle 匯入的模組不包含 `contracts`）。E1 的其他程式放在 `experiments/e1_lite/`（`DESIGN.md` §9.1）。正式的凍結清單放在 `experiments/freeze/`，在真的產生時才建立 |
| DD-E1-2 | **依賴。** `experiments/e1_lite/` 依 `DESIGN.md` §9.2 匯入 `ingest`、`pace`（E1 評估的就是產品的配速表，所以 M1 直接使用 `pace` 的函式，不另寫一份）；另匯入 `routing` 的 `get_route`、`SnapshotStore`、`decode_polyline6`，只為 RE-4、RE-5。E1 沒有 Oracle，`DESIGN.md` §9.2 對 Oracle 的匯入限制不適用於 E1 |
| DD-E1-3 | **路線引擎的時間不放進凍結清單。** 要查哪些地標對，取決於保留行程經過哪些地標，只能在解封之後知道；引擎時間是外部的參照值，不是模型設定，事後取得不會調整模型。取得的快照不可變（SPEC-R1），E1 的結果列出所用的 `snapshot_id` 供追溯。凍結的是 RE-1～RE-9 的規則與地標檔 |
| DD-E1-4 | **配速的計算方法與 C-10-4。** E1 不做方法選擇：契約 3 固定 `method = median_unweighted`，DC-10 所說「方法與設定在正式的 E1 Lite 驗證之前固定」由本 record 的 AP-4 完成。`pace.compare_methods` 不屬於 E1，tracked item C-10-4（`decision-20261118-issue10-pace-contract.md` §10）對 E1 的部分以此處置；該函式維持現狀，E1 不使用它 |
| DD-E1-5 | **研究用配速表的建立。** 凍結用的腳本 `experiments/e1_lite/freeze.py` 讀 `ingest` 重建流程產生的私有版衍生路段表（只含配速行程），寫出公開版衍生路段表（`to_public`）、以 `pace.create_pace_table(kind="research", number=N, min_segments=30)` 建立 `research-NN`，再寫出凍結清單；三個檔案都以「不存在才建立」寫入，既有的版本或清單不覆寫（SB2-T13）。它不開啟任何 GPX。行程對照表只讀角色與代號，用來核對配速行程的集合並計算 FM-5 的雜湊 |
| DD-E1-6 | **`data_origin`。** 凍結清單、封存資料與每一份 E1 輸出都帶 `data_origin`。`synthetic` 的輸出依 AP-12 標明不是 E1 Lite 的結果；以合成資料產生的凍結清單不得放進 `experiments/freeze/` |

## 5. 12/5 Gate 的條件清單

12/5 列（`DESIGN.md` §9.3）中屬於 E1 的凍結項目、`DESIGN.md` §6.2 的「參數的來源與凍結」與 AB-11 的 E1 部分。「本 run」指 OC-1 第三個 Formal run，沒有 RB-7 授權。**BLOCKED 的項目不得以合成資料、技術檢查（C2、試算）或 Spike 的數字冒充**：合成資料產生的凍結清單只存在於測試的暫存目錄（DD-E1-6），不構成任何凍結條件；`DESIGN.md` §6.1 的試算值（例如 `margin_coeff` 0.20）不是研究用配速表的值。

| # | 條件 | 依據 | 本 run 能否以合成資料完成 | 狀態／缺什麼 | Required authority |
| --- | --- | --- | --- | --- | --- |
| G-1 | E1-1～E1-7 依 orch-default §7 結案；SPEC-E1 的 SIA closure 與 DA phase acceptance | OC-1 §6、AB-13 | **可以** | 本 run 的工作 | Orchestrator／Reviewer／DA |
| G-2 | 分析計畫 `E1-AP-v1` 寫定並以 commit 記錄日期（E1-1） | §6.2、§9.3 | **可以** | 本 run 的工作。AQ-1、AQ-2 若在凍結前改變資料範圍，計畫要改版（AP-13） | Executor（SA-1 的本機 commit） |
| G-3 | 凍結清單的格式與核對程式（E1-2）、凍結用的腳本（E1-3） | §6.1、§6.2、SB2-T12、SB2-T13 | **可以** | 本 run 的工作 | — |
| G-4 | 行程對照表的角色等於 CR-01 §13 的套用結果（16 `pace`／4 `holdout`／1 排除），保留行程代號的雜湊等於 `17c33336…8c02` | CR-01 §13；CL-B1-3 第 4 項 | 不可以 | **NOT VERIFIED／BLOCKED**：要讀 `data/private/` 的行程對照表；目前的對照表是否已依 CR-01 §13 更新，本 record 無法得知（`designate_holdout.py` 只寫出另一份指定檔） | **acceptor**（RB-7(1)，以明確路徑授權） |
| G-5 | AQ-1 資料範圍檢查是否仍要執行；要執行時以配速行程執行並在凍結前定案排除規則 | §6.2；acceptor 2026-11-14 的指示 | 不可以 | **待 acceptor 決定**；執行時 BLOCKED（RB-7） | **acceptor** |
| G-6 | AQ-2 被排除行程的裁決（沒有新裁決即維持排除） | CR-01 §13 第 1 條、P-7 | 不需要 | 預設維持排除，不擋凍結 | **acceptor**（只在要改變時） |
| G-7 | 停等寬放的回歸檢查（G-REG；SPEC-RESOLUTION-001 §1.6，實作後以配速行程執行一次），在建立研究用配速表之前 | §6.1「回歸檢查」 | 不可以 | **BLOCKED**（RB-7）。不屬 SPEC-E1；沒通過時以配速行程檢查實作，結果寫入限制，不得改用保留行程 | **acceptor**（RB-7） |
| G-8 | 以凍結的 `ingest_version` 重建配速行程的衍生路段表（只開啟 `pace`） | §5 契約 1；§6.2 | 不可以 | **BLOCKED**（RB-7） | **acceptor**（RB-7） |
| G-9 | 以凍結用的腳本建立 `research-NN`（`min_segments = 30`），寫出公開版衍生路段表 | §6.1、§6.2；DD-E1-5 | 不可以 | **BLOCKED**（依賴 G-8） | **acceptor**（RB-7） |
| G-10 | 路線引擎欄位的地標檔（RE-1）：名稱範圍（AQ-3）與座標的取得 | AP-11 | 不可以 | **BLOCKED**：既有的地名查詢快取在 `data/private/`（RB-7）；重新查詢要送出網路請求（acceptor 的指示）。acceptor 也可以決定不提供地標檔（`landmarks: null`），此時路線引擎欄位全部記為「未比較：地標座標沒有在凍結時提供」，照實報告 | **acceptor** |
| G-11 | 凍結清單產生（研究用配速表、公開版衍生路段表、計畫、程式指紋、保留清單雜湊、地標檔），放進 `experiments/freeze/` 並在 12/5 前 commit | AB-11；§9.3 | 不可以 | **BLOCKED**（依賴 G-4、G-8～G-10）。commit 的內容依 FM-4 不含位置資訊；acceptor 對 G-8／G-9 的授權須同時寫明凍結清單所列數值可以進版控（RB-7(3)）。研究用配速表檔與公開版衍生路段表本身是否進版控，另由 acceptor 決定（A-6），預設不進 | **acceptor**（RB-7）；commit 本身依 SA-1 |
| G-12 | 凍結 commit 對外可查 | AB-11「有 commit 可查」 | — | 本機 commit 即滿足 AB-11 的紀錄要求；push 屬 RB-1 | **acceptor**（RB-1，若要公開） |
| G-13 | 解封的前提：封存資料中 E2 的部分已由 G-E2 定義（IS-6） | §6.2、§6.3、§9.3 | 不可以（不屬本 Spec） | **未 ready**：G-E2 依賴 G-PLN（C3）與 G-SRC（SB-3、SB-4）。這不是 12/5 E1 凍結本身的條件，而是之後讀取保留行程的條件 | DA（G-E2 derivation）；或 **acceptor** 另作決定（例如同意兩次讀取，屬 contract change） |

凍結之後（M4，不是 12/5 的條件，全部保留給 acceptor）：正式的配速行程留一趟（E1 的 `pace-geometry`、`report --pace-only`）；保留行程的解封與 `holdout_eval.py` 的一次執行；路線引擎時間的取得（RE-4 的真實請求，SPEC-R1 NV-1）；最後的報告；`DESIGN.md` §11 的結果（G-DOC）。這些步驟都要求 RB-7 的授權或 OC-1 §4.2 的指示。

**12/5 之前 E1 還缺的條件**：G-1～G-3 可以在本 run 完成；G-4、G-7～G-11 都需要 acceptor 的 RB-7 授權；G-5 需要 acceptor 的決定；G-10 另需要地名查詢的資料來源決定。

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

**Issue 內文的組成。** Orchestrator 為每張 Ticket 建立 Issue 時，內文＝本 record 第 6.0 節全文＋該 Ticket 的第 6.x 節全文＋一行引用：「Spec：SPEC-E1 v1，`docs/governance/records/decisions/derivation-spec-e1.md`（commit <建立 Issue 時本檔所在的 commit>）第 4 節；所屬 Outcome Contract：OC-1」。Issue 的 AB 與 AC 取自該 Ticket 的表格。

**禁令。** 不讀取、不列出、不搜尋 `data/`（含 `data/private/`）、任何私人 GPX 或保留行程；不執行 `experiments/` 下任何既有腳本（`experiments/cr01_checks/` 的原始碼可以閱讀作參考）；不讀 `.env`；測試不發出網路請求；不以真實資料執行本 Ticket 的程式。以合成資料得到的任何數字都不是 E1 Lite 的結果，worklog 與程式說明不得這樣描述。

**共通的充分證據要求。**
- E-1：`.venv/Scripts/python.exe -m pytest -q` 的完整輸出記在 worklog，全數通過；不新增 xfail／skip。
- E-2：worklog 逐條列出每一項 AC 對應的測試名稱與結果（引用 SPEC-001 的 S 編號與 SB2-T 編號時照引）。
- E-3：測試資料全部是合成的，worklog 寫明產生方式；diff 中沒有真實的軌跡、住家附近的座標、真實行程代號的對應、真實的騎乘時間。公開地標的座標若出現，寫明出處。測試不得嘗試產生與真實保留清單雜湊相符的代號。
- E-4：測試沒有網路請求（以替身取代傳輸層，或封鎖連線，worklog 說明方式）。
- E-5：修改既有測試時，在 worklog 逐項列出理由；SPEC-B1、SPEC-R1 的既有測試（含 `tests/test_integration_b1.py`、`tests/test_integration_r1.py`）保持通過。
- E-6：對標示的高風險類別，Executor 依 `decision-20261117-high-risk-categories.md` 第 5 節作 self-verification 並記錄；independent audit 依同一節的最低核對範圍。
- E-7：用語：程式說明、輸出與 worklog 不把保守估計稱為 P90 或任何百分位數或覆蓋率；不宣稱個人配速比 Google Maps 或一般導航準；不把 50 m／100 m／50% 等啟發式門檻描述為已驗證；不把 C2、試算或 Spike 的數字寫成 E1 Lite 的結果。

規格沒有寫的事依治理 §2.4 route 至 Design Authority，不自行補上。

### 6.1 E1-1 分析計畫文件 `E1-AP-v1`

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `experiments/e1_lite/ANALYSIS_PLAN.md`：E1 Lite 的分析計畫，內容是 SPEC-E1 第 4.1 節 AP-1～AP-13、第 4.1.1 節、第 4.2 節 RE-1～RE-9 的轉寫，加上第 5 節「凍結之後」一段的執行順序。檔首寫明 `plan_id: E1-AP-v1`、寫定日期（加入 commit 的當天）、「讀取任何保留行程之後不改」、所依據的 Spec 與 Outcome Contract，並列出 AQ-1～AQ-3 的現況（待 acceptor） |
| AC | (1) AP-1～AP-13 與 RE-1～RE-9 每一項都出現，數值與條件和 SPEC-E1 相同（300 m、2 km、15 km、30 對、95%、120 m、100 m、50 m、連續 3 點、50%、`min_segments = 30`、`median_unweighted`、少於 3 趟只列趟數、H1 的判定與「嚴格小於」、AP-7 的「依建構方式」標示）。(2) 寫明整趟的定義不是門到門的總歷時；保守估計不是 P90；不和 Google Maps 比較；路線引擎的時間不是整趟比較；啟發式門檻沒有驗證過；已知的污染與「配速行程的數字不是事前預測」。(3) 不含任何 `trip_id`、座標（地標座標也不列）、日期時間（寫定日期除外）、私有檔名或路徑。(4) worklog 附一張對照表：計畫的每一段 ↔ SPEC-E1 的 ID |
| 排除 | 計畫內容的任何新增或修改（只轉寫；發現 SPEC-E1 的內容有矛盾時 route 至 DA）；E2 的分析計畫；修改 `DESIGN.md` |
| 依賴 | 無 |
| AB | AB-11 的部分（分析計畫寫定並記錄日期） |
| 高風險類別 | **H-3**（E1 Lite 的分析計畫，判定 3.3 第 2 項；文件中受約束的宣稱，判定 3.3 第 4 項） |

### 6.2 E1-2 凍結清單的格式與核對（`contracts/freeze_manifest.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `src/moto_copilot/contracts/freeze_manifest.py`（SPEC-E1 FM-1～FM-8、DD-E1-1）：(a) `format` 1 的結構檢查（回傳違反清單）；(b) 保留清單雜湊的函式（FM-5）；(c) 程式指紋的範圍與計算（FM-6）；(d) 凍結檔、計畫檔、程式指紋的核對函式，不符時拋出專用的例外（FM-8）；(e) 寫入一次的函式（已存在就報錯，不覆寫） |
| AC | (1) 合成的合格清單沒有違反；FM-2 的每一個頂層欄位缺少時、出現未知的頂層或段內鍵時、`format` 不是 `moto-freeze-manifest/1` 時，各有一個案例被拒絕。(2) `research_pace.pace_version` 是 `user-01` 或不符合 `^research-[0-9]{2,}$` 時被拒絕（S34、SB2-T10 的 E1 部分）。(3) `file` 含 `/`、`\`、`..`、`:` 或是絕對路徑時被拒絕；`path` 不是以 `/` 分隔的相對路徑時被拒絕；SHA-256 不是 64 個小寫十六進位字元時被拒絕。(4) 保留清單雜湊對合成代號 `["T003","T001"]` 等於 SHA-256(`"T001,T003"`)，與 `designate_holdout.py` 的算法相同（以閱讀該檔確認，不執行）。(5) `route_snapshots`：每項恰有四個鍵；`route_id` 的十六進位與 `snapshot_id` 不同、`snapshot_id` 或 `request_key` 重複時被拒絕；在 `tests/` 中以 `routing.store.FrozenEntry.from_mapping` 由一項（去掉 `route_id`）建立的物件 `is_well_formed()`，三個欄位的值相同（FM-7）。(6) 核對：研究用配速表或衍生路段表的任一位元組改變、檔案不存在、表頭任一個 FM-3 值不同、衍生列含非 `pace` 的列或兩個 `ingest_version`、行程集合與表頭 `trip_ids` 不同、計畫檔改變——每一種情形都拋出例外且沒有回傳任何部分結果（S45、SB2-T12）。(7) 程式指紋：同一內容以 LF 與 CRLF 存放得到相同的雜湊；範圍內多出一個檔案、少一個檔案或任一檔案改變時核對失敗。(8) 寫入一次：目標已存在時報錯，既有檔案的位元組不變。(9) 模組只匯入標準函式庫與 `moto_copilot.contracts` 自己的模組（以 AST 檢查的測試證明不匯入 `ingest`、`pace`、`routing` 或其他產品模組） |
| 排除 | 由凍結清單建立 `FrozenEntry` 並交給 `routing`（G-E2／G-APP）；E2 的段落；產生凍結清單的內容（E1-3）；`CONTRACT_VERSION` 不變 |
| 依賴 | 無 |
| AB | AB-11、AB-13 的部分 |
| 高風險類別 | **H-3**（凍結清單與 SHA-256 的核對，判定 3.3 第 1 項）、**H-2**（凍結清單是會進版控、由私有資料導出的紀錄；格式必須排除 `trip_id`、座標與私有路徑，判定 3.2 第 4 項；無法確定時記為涉及） |

### 6.3 E1-3 凍結用的腳本（`experiments/e1_lite/freeze.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 依 SPEC-E1 DD-E1-5、FM-1～FM-6：輸入私有版衍生路段表（`ingest` 重建流程的輸出）、行程對照表、輸出目錄（呼叫者提供、必須已存在）、`research-` 的編號、計畫檔路徑、地標檔（或明確的「沒有地標檔」）、`data_origin`、凍結清單的輸出路徑。在記憶體中完成全部計算與檢查之後，依序寫出公開版衍生路段表、`research-NN`（經 `pace.create_pace_table`）、凍結清單；最後以 E1-2 的核對函式自我核對。只印出趟數與各檔的 SHA-256 |
| AC | (1) 合成資料（由合成 GPX 經 `ingest.build_rows` 產生的配速行程列）產生的三個檔案通過 E1-2 的結構檢查與全部核對；凍結清單的 `research_pace` 各值等於配速表表頭；`min_segments` 是 30、`method` 是 `median_unweighted`，不能由參數改變。(2) 衍生路段表含任何非 `pace` 的列、行程集合與行程對照表的 `pace` 項目不同、行程對照表的保留行程與 `pace` 項目重疊時，在寫出任何檔案之前拒絕。(3) 同一個 `research-` 編號已存在時報錯，既有檔案的位元組不變（SB2-T13）；凍結清單或公開版衍生路段表已存在時同樣報錯。(4) FM-5 的 `list_sha256` 由行程對照表的 `holdout` 項目計算，`count` 正確；凍結清單不含任何 `trip_id`（以掃描輸出檔證明）。(5) 腳本不匯入、不呼叫 `read_gpx`、`read_gpx_geometry` 或任何開檔讀 GPX 的函式（AST 檢查）。(6) `data_origin = synthetic` 時凍結清單帶這個值；腳本拒絕把 `synthetic` 的凍結清單寫進 `experiments/freeze/`（DD-E1-6）。(7) 輸出到標準輸出的內容不含 `trip_id`、座標、日期時間或檔案路徑 |
| 排除 | 以真實資料執行（第 5 節 G-8～G-11，BLOCKED）；`ingest` 的重建流程本身（既有）；地標檔的產生（G-10）；把任何檔案放進 `experiments/freeze/` |
| 依賴 | E1-2；E1-1（計畫檔的路徑；測試可以使用合成的計畫檔） |
| AB | AB-11、AB-10、AB-13 的部分 |
| 高風險類別 | **H-2**（決定衍生輸出寫到哪裡，判定 3.2 第 1 項）、**H-3**（凍結清單、`research-` 版本不覆寫、保留行程不進配速表，判定 3.3 第 1、2 項） |

### 6.4 E1-4 比較與指標（`experiments/e1_lite/metrics.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 純函式（不讀寫檔案、不連網），依 SPEC-E1 AP-3～AP-7、AP-9、AP-10：(a) 配速行程的留一趟：每趟的計入與否（含原因）與各組（全部、C1、C2＋C3、C2、C3）的 M1 移動、M1 騎乘、B0、B1、R 的預測與實際；(b) 保留行程：以研究用配速表（門檻由 `category_scheme` 還原）與 16 趟配速行程的列（B0、B1、R 的訓練集）預測保留行程的列；(c) 彙總：同一組行程上的 MAE、MAPE、平均帶符號誤差、趟數、偏樂觀趟數、被排除路段的計數與比例中位數；依熟悉度標籤（呼叫者提供 `trip_id → familiar/unfamiliar`）再分層；少於 3 趟的格只有趟數；(d) AP-7 的計數（配速行程的結果帶「依建構方式」的標記）；(e) AP-10 的 H1 判定 |
| AC | (1) 每一折的 M1 配速、停等比例與 `category_scheme` 等於以同一折的行程與同一個 `min_segments` 呼叫 `pace.build_pace_table` 的結果（函式以 `min_segments` 為參數，正式設定是 30，由凍結清單提供）。(2) 計入的折與 `pace.loo_folds` 相同，而且每個計入折的 M1 騎乘時間殘差（實際 ÷ 預測 − 1，全部可計時路段）等於 `loo_folds` 的 `r`（容許 1e-9）。(3) B0、B1、R、MAE、MAPE、平均帶符號誤差在一組手算的合成案例上相等；B0 不受 `min_segments` 影響。(4) `suspect`、`invalid` 與 `curvature_deg_per_km` 為 `null` 的列同時不進預測與實際；只有這些列的行程記為未比較。(5) 保留行程：`category_scheme` 不是 `curv-tercile-<整數>-<整數>` 時報錯；用到沒有配速的類別時該趟未比較；保留行程的輸入含 `pace` 列、或訓練集含非 `pace` 列時報錯。(6) 某格 2 趟時輸出只有趟數、沒有誤差的鍵；3 趟時有。(7) H1：趟數 3 而 M1 的 MAPE 等於 B0 時是「不支持」；小於時是「支持」；2 趟時是「趟數不足」。(8) 模組不匯入 `read_gpx`、`routing` 或任何開檔的函式 |
| 排除 | 熟悉度與路線引擎欄位的幾何計算（E1-5）；任何 I/O 與報告的格式（E1-7）；多元迴歸與 LightGBM（Should） |
| 依賴 | 無（使用既有的 `pace`） |
| AB | AB-11、AB-13 的部分 |
| 高風險類別 | **H-3**（E1 Lite 的程式，判定 3.3 第 2 項；保守估計的用語，判定 3.3 第 4 項） |

### 6.5 E1-5 熟悉度與路線引擎路段的幾何（`experiments/e1_lite/geometry.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 純函式（輸入是記憶體中的軌跡點與路線點，不讀寫檔案、不連網），依 SPEC-E1 AP-8、RE-2、RE-3、RE-5～RE-8：(a) 一趟對一組參考軌跡的重疊比例與熟悉度；(b) 地標的經過；(c) 路段的選取；(d) 路線與子軌跡的相符判定；(e) 子軌跡的列（`ingest.build_rows`，凍結參數只把 `trim_m` 改為 0）與兩種實際時間；(f) 一段的 M1 預測與引擎時間的誤差（呼叫 E1-4 的預測函式） |
| AC | (1) 重疊比例：相同的軌跡 100%；相距 200 m 的平行軌跡 0%；只有連續 2 個取樣點接近的片段不計入、3 個計入；反方向的相同軌跡 100%；沒有參考軌跡時是 `null`；結果是整數百分比；50% 為熟悉、49% 為不熟悉。(2) 經過：進入 300 m 內取最近點；301 m 不算；同一地標兩次接近相隔 2.1 km 算兩次、1.9 km 算一次。(3) 選取：經過 A(0 km)、B(10 km)、C(16 km)、D(40 km) 得到 (A, C)、(C, D)；A(0)、B(5)、A(10)、C(30) 得到 (B, C)（從第一個 A 起的範圍內 A 重複，不成段）；結果確定、不受輸入地標清單順序影響。(4) 相符：同一條線兩個方向都 100% 且同方向時相符；反方向不相符；一端偏離 300 m 的路線不足 95% 時不相符；邊界 95% 成立。(5) 子軌跡的列：在合成軌跡上，子軌跡剛好對齊整趟時，Σ 移動時間與 Σ 短停留等於整趟 `build_rows` 的結果（`trim_m = 0` 的同一參數）；含 `suspect` 的子軌跡記為未比較。(6) 輸出的資料結構沒有任何座標欄位（只含名稱、數值與原因），以檢查輸出的鍵證明。(7) 模組不匯入 `read_gpx` 或任何開檔的函式，沒有網路 |
| 排除 | 取得路線引擎的時間（E1-7 的 `fetch-engine-times`）；開啟 GPX（E1-6、E1-7）；`ridden_share_pct` 在 `routes` 中的產品實作（G-RTE） |
| 依賴 | E1-4 |
| AB | AB-11、AB-10、AB-13 的部分 |
| 高風險類別 | **H-2**（處理由私有軌跡導出的幾何；輸出不得帶出座標，判定 3.2 第 4 項；無法確定時記為涉及）、**H-3**（E1 Lite 的程式；啟發式門檻與路線引擎比較的宣稱，判定 3.3 第 2、4 項） |

### 6.6 E1-6 隔離的評估腳本與封存資料（`experiments/e1_lite/holdout_eval.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 依 SPEC-E1 IS-1～IS-7：輸入凍結清單、凍結檔目錄、GPX 目錄、行程對照表、地標檔（或沒有）、封存目錄（呼叫者提供、版控外）。在開啟任何 GPX 之前完成 IS-2 的全部檢查；之後只開啟 IS-3 的檔案；產生 IS-4 的內容並以 E1-5 計算熟悉度與路段；寫出 IS-5 的封存檔（只寫一次）。只印出趟數與封存檔的 SHA-256 |
| AC | (1) 以合成的行程對照表、合成 GPX 與 E1-3 產生的合成凍結清單執行成功，封存檔含 IS-5 的全部欄位，保留行程的列通過契約 1 私有版、公開版與成對的驗證，`trip_role` 都是 `holdout`。(2) 下列每一種情形都在開啟任何 GPX 之前拒絕（以替換 `read_gpx` 與檔案開啟的計數器證明開啟次數為 0）：凍結清單不合格或任一核對不符；`IngestParams()` 的 `ingest_version` 與凍結清單不同；保留行程的趟數或雜湊不符；保留行程與配速表的 `trip_ids` 有交集；配速表的一趟在行程對照表中不是 `pace`；封存檔已存在；保留行程或配速行程的項目不是確切列出的名稱、是連結或有多個 hard link。(3) 被排除的行程與其他角色的項目從不被開啟或 stat（計數器證明）。(4) 第二次執行在開啟任何 GPX 之前拒絕，第一次的封存檔位元組不變。(5) 模組不匯入也不呼叫 `create_pace_table`、`build_pace_table`、`loo_folds`、`margin_from_residuals`（AST 檢查）；執行後凍結檔目錄的內容與位元組不變。(6) 標準輸出不含 `trip_id`、座標、日期時間或檔名；封存檔只寫到封存目錄。(7) `data_origin` 由凍結清單帶入封存檔 |
| 排除 | 以真實資料執行（解封，acceptor；第 5 節 G-13）；封存資料中 E2 的部分（G-E2）；路線引擎時間的取得（E1-7）；任何報告 |
| 依賴 | E1-2、E1-5（以及既有的 `ingest`） |
| AB | AB-11、AB-10、AB-13 的部分 |
| 高風險類別 | **H-2**（開啟 GPX 並決定衍生輸出寫到哪裡，判定 3.2 第 1 項）、**H-3**（保留行程的隔離、唯一會開啟保留行程的程式路徑，判定 3.3 第 1、2 項） |

### 6.7 E1-7 E1 的執行程式與端到端的合成整合（`experiments/e1_lite/run_e1.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 一個 CLI，四個子命令，依 SPEC-E1 AP-12、RE-4、FM-8、IS-1、DD-E1-2、DD-E1-3：(a) `pace-geometry`：核對凍結清單後，只經 `ingest` 的 `load_manifest`、`select_pace_trips`、`check_pace_entries` 開啟配速行程，計算每趟的熟悉度（參考行程＝其餘配速行程）與路段，寫出版控外的幾何檔（只寫一次）；(b) `engine-pairs`：由幾何檔與（有時）封存檔列出需要的有方向地標對；(c) `fetch-engine-times`：每一對以 `routing.get_route` 一般模式取得路線，存進呼叫者提供的快照目錄，輸出地標對 → `snapshot_id` 或路線錯誤代碼；(d) `report`：不開啟 GPX、不連網，核對凍結清單、幾何檔與封存檔（有時）的 SHA-256 後，以 E1-4、E1-5 產生公開結果表（JSON 與 Markdown，只有彙總）與版控外的逐趟明細（兩個呼叫者提供的不同目錄，都只寫一次）；`--pace-only` 時不需要封存檔 |
| AC | (1) **端到端的合成整合測試**：合成 GPX（配速 ≥ 9 趟、保留 3 趟、排除 1 趟）→ `ingest` 重建（只開啟 `pace`）→ E1-3 → E1-2 核對 → `pace-geometry` → E1-6 → `fetch-engine-times`（以替身傳輸層回應合成的路線）→ `report`；公開結果表含兩種比較、五個分組、熟悉度分層、AP-7、H1、路線引擎欄位、未比較的趟數與原因，`data_origin = synthetic` 而且標題標明「SYNTHETIC — not an E1 Lite result」。(2) 竄改凍結清單、研究用配速表、衍生路段表、計畫檔、程式指紋範圍內的任一檔案、幾何檔或封存檔的任一位元組時，`report` 在產生任何輸出之前停止；研究用配速表換成 `user-` 時拒絕（S34、S45）。(3) 同一組輸入執行兩次 `report`（輸出到不同目錄），公開結果表的位元組相同（一個指令可以重現，§6.2 驗收標準 3）。(4) 公開結果表不含 `trip_id`、座標、日期時間（凍結清單的 `created_at` 除外）、檔名或路徑、地標的經過順序；含 `manifest_id`、凍結清單與封存檔的 SHA-256、使用的 `snapshot_id` 清單，以及 AP-12 的各項說明文字。(5) `pace-geometry` 不開啟行程對照表中非 `pace` 的項目（計數器證明）；沒有接受保留行程 GPX 的參數。(6) `fetch-engine-times`：請求只含兩個地標的位置；不同的地標對超過 30 個時在送出任何請求之前停止；沒有端點或 URL 的參數，不讀環境變數（以測試證明設定環境變數不改變端點）；不重試；測試全程沒有網路。(7) 每個子命令的標準輸出只有計數與 SHA-256 |
| 排除 | 以真實資料或真實網路執行任何子命令（第 5 節，BLOCKED）；`DESIGN.md` §11 與 `README.md` 的更新（G-DOC）；E2 |
| 依賴 | E1-1、E1-2、E1-3、E1-4、E1-5、E1-6 |
| AB | AB-11、AB-10、AB-13 的部分 |
| 高風險類別 | **H-1**（呼叫路線服務；端點不得可被參數或環境變數轉向，判定 3.1 第 2 項）、**H-2**（開啟配速行程的 GPX、決定輸出位置、送往第三方的內容，判定 3.2 第 1、3、4 項）、**H-3**（結果與狀態的陳述、合成輸出的標示、保留行程的隔離，判定 3.3 第 1～4 項） |

建議的執行順序（並行度 1）：E1-1 → E1-2 → E1-4 → E1-3 → E1-5 → E1-6 → E1-7。依賴之外的先後只是建議。

## 7. 分配到的 Outcome Contract acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-11 | **E1 Lite 的部分**：E1 Lite 的程式（E1-3～E1-7）、分析計畫（E1-1）、凍結清單的格式與核對（E1-2，含 E1 與 E2 共用的容器與 FM-7 的快照段格式）、隔離的評估腳本的 E1 部分（E1-6）。**「凍結清單與其 commit」中以真實資料產生凍結清單的部分（第 5 節 G-11）也分配給本 Spec，但它是 BLOCKED 的 work item，不是 Ticket**；它完成之前，AB-11 的 E1 部分不得記為 PASS。E2 的題庫、Oracle、凍結清單的 E2 段落與「Oracle 不匯入產品模組」不在本分配（G-E2） |
| AB-10 | NFR1：E1 結果表中的每個數字可追溯到凍結清單、封存資料與快照代號；NFR2：E1 的公開輸出只有彙總，私有幾何與逐趟資料只留在版控外，送往路線服務的只有公開地標；NFR4：未比較的行程與路段如實列出原因，不補值；NFR5：合成輸出的標示 |
| AB-13 | 本 Spec 的 pytest 全數通過、Spec Integration Audit closure、Design Authority phase acceptance |

E1 Lite 的正式執行結果不是 AB-11 的完成條件（OC-1 AB-11、§4.2），本 Spec 不把它增列為 AC。AB-12 的 Results 由 G-DOC 承擔。

## 8. Spec 層級的驗收（Spec Integration Audit 的範圍）與 implementation readiness

### 8.1 Spec 層級的 AC

| 編號 | 條件 | 證據 |
| --- | --- | --- |
| SE1-AC1 | 七張 Ticket 都依 orch-default §7 結案 | audit records 與 worklogs |
| SE1-AC2 | 跨 Ticket 的整合：E1-7 AC(1) 的端到端合成測試在最終 subject 上通過，而且它實際經過 `ingest` → E1-3 → E1-2 → E1-6 → E1-7 的每一個環節（不是以手寫的中間檔取代） | 測試與 pytest 輸出 |
| SE1-AC3 | 隔離：除了 E1-6，`experiments/e1_lite/` 與 `contracts/freeze_manifest.py` 沒有任何程式路徑會開啟行程對照表中非 `pace` 的 GPX；E1-6 在凍結清單核對通過之前不開啟任何 GPX、只寫一次封存檔、不建立配速表 | 測試、AST 檢查、程式閱讀 |
| SE1-AC4 | 一致性：E1 的 M1 與 `pace` 的配速表、留一趟殘差一致（E1-4 AC(1)(2)）；E1-2 的保留清單雜湊與 `designate_holdout.py` 的算法一致；FM-7 的欄位與 `FrozenEntry` 一致 | 測試 |
| SE1-AC5 | 用語與誠信：E-7 在全部新增檔案中成立；合成輸出都有標示；計畫文件與 SPEC-E1 一致（E1-1 AC(1)） | diff 與測試 |
| SE1-AC6 | 隱私：公開結果表、凍結清單與標準輸出不含 `trip_id`、座標、日期時間、檔名或私有路徑；測試全程沒有網路 | 測試與 diff |

### 8.2 已知不在本 Spec 涵蓋內、SIA 不得記為已涵蓋

第 5 節 G-4～G-13 的每一項（真實行程對照表的角色、資料範圍檢查、回歸檢查、真實的重建、研究用配速表、地標檔、真實的凍結清單與其 commit、E2 的封存部分）；凍結之後的全部執行（正式的留一趟、解封、真實的路線請求、最後的報告）；E1 Lite 的任何數字；E2 的任何部分；TI-C14-5 中「把凍結清單交給 `routing` 的嚴格模式」的使用端；`ridden_share_pct` 的產品實作；`DESIGN.md`、`README.md` 的文件同步。以合成資料得到的端到端結果只證明程式的行為，不是 E1 Lite 的結果。

### 8.3 Implementation readiness

**Implementation-ready（GitHub Issue 建立後）。** 每張 Ticket 都有範圍、AC、排除、依賴、AB、高風險類別與證據要求，而且只需要合成資料。原本需要 Executor 猜測的設計——分析計畫的未定項目（熟悉的分界、`suspect` 的處理、路線引擎的路段選取、`min_segments`、同一組行程、H1 的邊界）、凍結清單的欄位與核對、保留清單雜湊的算法、程式指紋的範圍與換行處理、隔離腳本的檢查順序與開啟範圍、封存資料、合成輸出的標示、模組位置與依賴——已由第 4 節固定。本 Spec 沒有把必要的選擇留給下游（治理 §3.4）。

**不是 implementation-ready、不得放進 Ticket 的 work items**（required authority = acceptor）：

| ID | Work item | 缺什麼 |
| --- | --- | --- |
| W-E1-DATA | G-4 行程對照表角色的核對；G-8 配速行程的重建 | RB-7 的明確路徑授權 |
| W-E1-SCOPE | G-5 資料範圍檢查（AQ-1） | acceptor 的決定；執行時 RB-7 |
| W-E1-LM | G-10 地標檔（AQ-3） | RB-7 的路徑授權或地名查詢的網路請求指示；或 acceptor 決定 `landmarks: null` |
| W-E1-FREEZE | G-9、G-11 以真實資料建立研究用配速表與凍結清單並 commit | RB-7；凍結清單所列數值進版控的授權（RB-7(3)）。前提 W-E1-DATA、G-7（G-REG）建議先完成 |
| W-E1-RUN | 凍結之後的正式 E1 Lite（配速行程的留一趟、解封與 `holdout_eval.py` 的一次執行、路線引擎的真實請求、最後的報告） | OC-1 §4.2 的指示；RB-7(2) 的解封；G-13（G-E2 的封存部分）；SPEC-R1 NV-1 的第一次真實路線請求 |

## 9. 需要 acceptor 或其他 authority 的事項

| # | 事項 | Authority | 理由 |
| --- | --- | --- | --- |
| A-1 | 建立 E1-1～E1-7 的 GitHub Issues | OC-1 §4.1、D-3 已授權 Agents | 建立前檢查重複；內文依第 6.0 節 |
| A-2 | AQ-1：2026-11-14 的資料範圍檢查是否仍要執行 | acceptor | 該指示是否仍有效只有 acceptor 能說；執行時 RB-7 |
| A-3 | AQ-2：被排除行程是否在凍結前重新裁決（不裁決即維持排除） | acceptor | 資料範圍的裁決 |
| A-4 | AQ-3 與 G-10：地標清單是否納入私有的 C1 候選地標；地標座標的來源 | acceptor | RB-7(1)；地名查詢是網路請求 |
| A-5 | G-4、G-7、G-8、G-9、G-11 的 RB-7 授權（以明確路徑列出可讀的檔案），並寫明凍結清單所列數值可以進版控 | acceptor | RB-7(1)、(3) |
| A-6 | 研究用配速表檔與公開版衍生路段表是否進版控（預設不進；`DESIGN.md` §6.2 的「可以由公開資料重現」需要它們） | acceptor | RB-7(3)；高風險類別 record 第 3.2 節末段 |
| A-7 | 凍結之後的正式 E1 Lite、保留行程的解封、第一次真實路線請求 | acceptor | OC-1 §4.2；RB-7(2)；SPEC-R1 NV-1 |
| A-8 | 若 G-E2 無法在解封前定義封存資料的 E2 部分：是否同意保留行程讀第二次 | acceptor | 改變 `DESIGN.md` §6.2「之後不再讀原始檔」的已接受語義，屬 contract change（治理 §5.3） |
| A-9 | 第 4.1 節的分析計畫（DA 決定的部分） | acceptor（只供知悉；不需要回覆即生效） | 若要改變，須在讀取保留行程之前 |

**acceptor 指示中「Oracle」的說明。** E1 Lite 沒有 Oracle：它的參照值是衍生路段表中記錄的實際時間（契約 1 的 `moving_time_s`、`short_stop_time_s`），以及路線引擎欄位中子軌跡的實際時間。Oracle（獨立判定計畫是否違反事實的程式，與其「不匯入產品模組」的限制）屬 E2（`DESIGN.md` §6.3；AB-11），由 G-E2 derive。本 Spec 與 E2 共用的只有：凍結清單的容器（FM-1～FM-7）、研究用配速表、隔離的評估腳本與封存資料（IS-6 為 E2 保留擴充點）。run record 第 1 節第 2 項所說「確認 E1 Lite 的……Oracle」，在本 record 的處置是：確認 E1 沒有 Oracle，E2 的 Oracle 不在 SPEC-E1。

## 10. 是否改變 accepted 語義；escalation

**是否改變 accepted 語義：否。**
- 本 Spec 只寫定 `DESIGN.md` §6.2 明列「尚未寫定」的分析計畫項目，以及凍結清單與隔離腳本的實作設計；每一項都錨定在已接受的定義、acceptor 2026-11-15 的裁決、SPEC-001 7.11 已裁決的演算法參數，或技術檢查已用過的常數（第 4 節的依據欄）。沒有改變 OC-1 的 intent、scope、constraints 或 acceptance semantics（治理 §5.3 第 2 類）。
- 沒有新增 Must、沒有引入 Should、沒有恢復已接受的 Scope Reduction（不與 Google Maps 比較、不做 P90、不做迴歸或 LightGBM、不恢復 279 趟資料），沒有修改 OC-1 的 acceptance boundary。
- 沒有把正式執行增列為 AC；所有需要私有資料、網路或解封的步驟都列為 BLOCKED，由 acceptor 決定。
- 沒有豁免任何 audit；每張 Ticket 的高風險標示依高風險類別 record 第 4 節第 3 項作出。
- A-8 是可能的 contract change，本 record 沒有作，只寫明它需要 acceptor。

**Boundary：在 OC-1 boundary 內**（第 3 節）。

**Escalation：沒有。** E-DA/D1 不成立：第 4 節的每個決定都可由既有來源裁決；最接近的 AP-8 門檻已在其依據欄說明為什麼後果不實質不同（描述性分層，不影響 gate、H1 或產品行為）。E-DA/D2 不成立：本 DA 先前沒有就 G-E1 作過決定被推翻或爭議。

## 11. 受影響的 work items 與 evidence

- **新 Tickets E1-1～E1-7**：Issues 待建立（A-1）。
- **SPEC-B1、SPEC-R1**：不修改其程式；E1 只呼叫其既有函式。之後修改 `ingest`、`pace`、`contracts` 的 Ticket 會改變 FM-6 的程式指紋：凍結之前沒有影響；凍結之後任何修改都會使 E1 的核對停止，須 route 至 DA（並視情形至 acceptor）。
- **TI-C14-5**：凍結清單的檔案格式與 `FrozenEntry` 的對應由 FM-7 定義；剩下的使用端（E2 Runner、凍結的 Demo 由清單建立 `FrozenEntry`）仍是 tracked item，owner DA，承接者 G-E2／G-APP。
- **C-10-4**：E1 的部分由 DD-E1-4 處置。
- **G-E2**：之後的 derivation 必須以 FM-1～FM-7 為凍結清單的容器、以 IS-6 為封存資料的擴充點，並在解封前定義 E2 的部分；E2 的 Oracle 可以使用 `contracts/freeze_manifest.py`。
- **G-REG**：仍是獨立的 BLOCKED 項目；本 record 把它列為建立研究用配速表之前建議完成的條件（G-7），不分配給 SPEC-E1。
- **G-DOC**：`DESIGN.md` §6.2「其餘項目尚未寫定」、§9.1 模組表（`contracts/freeze_manifest.py`、`experiments/freeze/`）、§10 的 E1 指令，在 SPEC-E1 phase acceptance 之後同步（建議 RV-E1-1～RV-E1-3；不是本 Spec 的 AC）。
- **OC-1 的分配核對**：本 Spec 加入後，AB-11 的 E1 部分有了分配；AB-11 的 E2 部分（G-E2）仍未分配。之後同一 OC-1 最後一份未結 Spec 的 SIA 依 `decision-20261118-spec-r1-phase-acceptance.md` §10.1 第 3 點重新作全部分配的核對。

## 12. 執行紀錄

讀過：Bindings m3 全文；治理 §1.2、§2.1、§2.4、§2.5、§3.1–§3.6、§5.3；run record `run-20261118-oc1-run3.md`；OC-1 全文；first-run derivation 全文；`derivation-spec-b1.md`、`derivation-spec-r1.md` 全文；SPEC-B1、SPEC-R1 phase acceptance 全文；`decision-20261118-issue14-c141.md` 全文；高風險類別 record 全文；`DESIGN.md` §5、§6.1–§6.3、§9.1–§9.6、§10；SPEC-RESOLUTION-001 §1.2–§1.6；SPEC-001 中 S34、S45 與 E1 相關的段落；CR-01 評估報告的章節標題與 §8、§11、§13、§18 的相關列；`src/moto_copilot/pace/table.py` 全文、`ingest/__main__.py` 全文、`ingest/segments.py` 的 `IngestParams` 與 `build_rows`、`routing/` 的函式清單與 `snapshot.py` 的欄位、`routes/catalog.py` 的 `MatchParams`、`contracts/__init__.py`；`experiments/` 的已追蹤檔案清單，以及 `designate_holdout.py`、`routing_c1_curvature.py`（檔首與前 110 行）、`routing_landmarks.py`（前 64 行）、`data_c2_loo.py`（檔首）、`data_common.py` 與 `data_sb2_stop_allowance.py` 中的相關行（只讀原始碼）；`pyproject.toml`；`.gitignore`。

執行：`git rev-parse HEAD`（`354cf4f0f8ebee8b693235c2eee5e17717f56594`）、`git status --short`（乾淨）；`.venv/Scripts/python.exe -m pytest -q`：**2244 passed**。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env` 或任何憑證，沒有執行 `experiments/` 下任何腳本，沒有讀保留行程；沒有呼叫 GitHub，沒有網路請求；沒有修改程式、測試、`DESIGN.md`、`docs/spec/` 或既有 records；沒有派工任何 subagent；沒有 commit。

Decision: SPEC-E1 v1 derived — 在 OC-1 boundary 內；不改變 accepted 語義；E1-1～E1-7 implementation-ready（Issue 建立後）；12/5 凍結的真實資料步驟 BLOCKED（acceptor，RB-7、OC-1 §4.2）；沒有 escalation。

## 13. Clarifications（2026-11-18）

以下是 SPEC-E1 v1 的 clarifications（治理 §5.3 第 2 類，不改變 accepted 語義），由 Design Authority 依 #17（E1-1）Executor 的 concerns C-17-1～C-17-3 寫定。完整的裁決、依據與各 Ticket 的具體要求（R-18-\*、R-19-\*、R-22-\*、R-23-\*）在 `docs/governance/records/decisions/decision-20261118-issue17-c171.md`；本節只摘要。上文的既有文字沒有改動，與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-1 | FM-3、FM-6、FM-8、IS-5、AP-12；E1-2、E1-3、E1-6、E1-7 | **SHA-256 的換行正規化。** 判準是檔案會不會經過 git。已追蹤或會進版控的檔案——`code.files`（FM-6，不變）、`analysis_plans.e1.sha256` 的計畫檔、凍結清單檔案自己的雜湊（IS-5、E1-7、AP-12）——依規則 T（`crlf-to-lf`：把每一個 `CR LF` 換成 `LF` 一次，其他位元組不變）。依契約不進版控的檔案——`research_pace`、`derived_segments`（FM-8 第 (2) 項，不變）、`landmarks`、封存檔、幾何檔——與路線快照（SPEC-R1）依原始位元組。所有核對點使用 E1-2 的同一組函式，規則不是參數，凍結清單的鍵集合不變。E1 新寫的檔案以 UTF-8、只用 LF 寫出。對規則 T 的檔案，「任一位元組改變」指改變正規化後內容的位元組。讀地標檔的腳本在使用前核對它的雜湊。`E1-AP-v1`（commit `17809df`）的規則 T 值是 `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf` |
| CL-E1-2 | 第 4.2 節 RE-1 | 「記入凍結清單（FM-4）」讀作「記入凍結清單的 `landmarks` 段（FM-3；欄位的格式規則依 FM-4）」 |
| CL-E1-3 | 第 4.1.2 節 AQ-2 | 「屬第 5.3 節的 contract change」讀作「屬治理 §5.3 的 contract change（第 1 類，須經 acceptor）」；本 record 沒有第 5.3 節 |

E1-1 的計畫檔 `E1-AP-v1` 不需要因本節修改（decision record `decision-20261118-issue17-c171` 第 3、4 節）。

**Clarifications（2026-11-18，續）。** 由 Design Authority 依 #18（E1-2）Executor 的 concerns C-18-1、C-18-2 寫定；完整的裁決、依據與各 Ticket 的具體要求（R-19-4～R-19-7、R-22-4、R-23-4）在 `docs/governance/records/decisions/decision-20261118-issue18-c181.md`。治理 §5.3 第 2 類，不改變 accepted 語義。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-4 | FM-3、FM-8、DD-E1-5；E1-2、E1-3、E1-6、E1-7 | **凍結檔的檔案外形。** 公開版衍生路段表是 UTF-8 的 JSON 物件，恰有一個鍵 `derived_segments`，值是契約 1 公開版的列組成的陣列（與 `ingest` 寫出的私有版、`contracts` 的資料集同一外形）；研究用配速表維持 `pace.create_pace_table` 的外形（恰有 `pace_header`、`pace_categories`）。兩者寫在同一個輸出目錄。E1-6、E1-7 只使用 `verify_freeze` 回傳的表頭、類別與列，不另外解析這兩個檔案 |
| CL-E1-5 | FM-4、FM-8 第 (3)、(4) 項；E1-2 | FM-8 第 (3) 項包含對衍生路段表的契約 1（公開版）驗證；FM-8 第 (4) 項包含 `derived_segments.n_rows` 等於檔案列數；FM-4 包含對生產者自由填寫的字串掃描形如 `trip_id`、日期、時刻、座標、`.gpx` 檔名與 `data/` 下路徑的值。三項都是既有條文的適用，不得由 Executor 自行放寬或刪除 |

**Clarifications（2026-11-19）。** 由 Design Authority 依 FA ruling `ruling-20261119-issue18-c1.md` 第 3.2 節的 Q-DA-18-1、Q-DA-18-2 寫定；完整內容在 `docs/governance/records/decisions/decision-20261119-issue18-qda.md`。治理 §5.3 第 2 類，不改變 accepted 語義。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-6 | CL-E1-4、FM-8；E1-2、E1-3、E1-6、E1-7 | **非有限數值。** CL-E1-4 與 E1-2 的嚴格 JSON 所說的「`NaN` 或無限大」，指解析後不是有限數的任何 JSON 數字，與寫法無關：包括 `NaN`、`Infinity`、`-Infinity` 字面，以及溢位成 ±`inf` 的數字字面（例如 `1e999`）。適用於 E1-2 解析的凍結清單檔、研究用配速表與公開版衍生路段表，以及 E1 其他程式解析、並據以核對或計算的 JSON 輸入；這些解析都使用 E1-2 提供的同一個公開嚴格解析函式 |

Q-DA-18-1（FM-4「不含座標」對自由字串的範圍與保證方式）由本 DA 依 E-DA/D2 提請以 escalated mapping 裁決，本節沒有寫定；在 escalated DA 的 decision record 存在之前，CL-E1-5 中「形如座標」的範圍與保證方式視為未定。

**Clarifications（2026-11-19，續）。** 由 Design Authority（E-DA 的 escalated mapping，trigger `E-DA/D2`）依 Q-DA-18-1 寫定；完整的裁決、依據、各欄位的規則與各 Ticket 的具體要求（R-18-9～R-18-13、R-19-9～R-19-11、R-22-6、R-23-6）在 `docs/governance/records/decisions/decision-20261119-issue18-qda1-escalated.md`。治理 §5.3 第 2 類，不改變 accepted 語義。上一段末句所說的「視為未定」自本段起由 CL-E1-7 寫定。CL-E1-5 的 D-18-2、D-18-3 與「掃描不得由 Executor 放寬或刪除」維持；它把掃描當成 FM-4 對值的保證、它對各欄位「不會誤拒」的評估，以及 R-19-6 的「檔名本身屬 HOW」，由 CL-E1-7 取代（該 record 第 4 節）。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-7 | FM-3、FM-4、FM-8 第 (1) 項、SE1-AC6、CL-E1-5；E1-2、E1-3、E1-6、E1-7 | **FM-4「不含座標」的語義與各字串欄位的語法。** (1) 實質義務：清單中沒有任何值是位置或由位置導出，不論寫法（RB-7(3) 的適用）。(2) E1-2 的結構檢查不以內容辨識座標；它以封閉的鍵集合與各字串欄位的封閉語法，保證每個值只能被讀成該欄位宣告的量，語法之外的值一律不合格。語法之內的值是否如實由來源承擔（E1-3 的取值來源、FM-8 的綁定、G-11 的 acceptor 授權）。(3) 語法（對整個值比對）：`research_pace.file` 等於 `pace_version` 加 `.json`；`derived_segments.file` 是 `derived-public-<NN>.json`，`<NN>` 等於 `pace_version` 的數字串；`landmarks.file` 恰為 `landmarks.json`；`category_scheme` 是 `curv-tercile-<a>-<b>`，兩數各至多 4 位、沒有前導零、都是 5 的倍數、`<a>` ≤ `<b>`；兩個 `ingest_version` 是 `ingest-[a-z][1-9]-[1-9][0-9]?`；`analysis_plans.e1.path` 是 `experiments/e1_lite/ANALYSIS_PLAN.md`，或版本號與 `plan_id` 相同的 `experiments/e1_lite/ANALYSIS_PLAN_v<N>.md`；`code.files` 的鍵是 FM-6 的四個 `contracts` 檔之一，或三個程式目錄下以 `[a-z_]+([0-9][a-z_]*)?` 為名稱的 `.py` 路徑；其餘字串欄位的固定值、列舉與嚴格格式不變；數值與雜湊欄位不變。(4) CL-E1-5 的形狀掃描原樣保留為有界的補充；「形如座標」只描述掃描擋下的兩個形狀（十進位小數、度數符號），不是 FM-4 對座標的定義。(5) SE1-AC6 對凍結清單的證據是語法的測試與來源的測試，不以「找不到可解讀為座標的數字」為判準 |

**Clarifications（2026-11-19，續二）。** 由 Design Authority 依 #20（E1-4）R1 record `audit/issue-20-c1-r1.md` 的 routing signal Q-DA-20-1 寫定；完整的裁決、依據與各 Ticket 的具體要求（R-20-1～R-20-3、R-21-1、R-23-7）在 `docs/governance/records/decisions/decision-20261119-issue20-qda.md`。治理 §5.3 第 2 類，不改變 accepted 語義。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-8 | AP-3、§6.4 AC(4)；E1-4、E1-5、E1-7 | **可計時路段的取列與 E1 的輸入 domain。** (1) E1 的可計時路段就是 `pace.timed_rows` 取到而沒有報錯的列（保留行程以同一條件、`trip_role` 是 `holdout`）。AP-3 的條件分兩類：資格條件（`quality = ok`、`seg_category` 不是 `null`、角色；契約 1 不變條件 4）不符的列是被排除的路段，同時不進預測與實際；資格列的值條件（`curvature_deg_per_km` 不是 `null`、`length_m` > 0、`moving_time_s` > 0 與 `timed_rows` 的其他數值檢查）不符是錯誤（CL-B1-12 第 3.3 節）。(2) E1 接受的輸入 domain：符合契約 1、而且每一個資格列都滿足值條件的列；`ingest` 的輸出（曲率為 `null` 恰好類別為 `null`）一定在 domain 內。(3) `quality = ok`、`seg_category` 有值、曲率為 `null` 的列在 domain 外：E1-4 以明確的錯誤拒絕，沒有部分結果；不略過、不預先過濾、不改記為未比較，也不以上游已拒絕為由不檢查；不要求修改契約 1 的 validator。(4) AC(4) 的「曲率為 `null` 的列同時不進預測與實際」指不符資格條件的曲率為 `null` 的列。(5) AC(4) 的證據：domain 內的排除與未比較在兩種資料集上各有測試；domain 外的形狀在兩種資料集上各至少一例，整份輸入通過契約 1（公開版）`validate_derived_segments` 而呼叫以 `ValueError` 失敗 |

Q-DA-20-2（AP-7「依建構方式最多兩趟不成立」對 `margin_basis = default` 的適用，以及 #20、#23 的說明責任）由本 DA 依 E-DA/D2 提請以 escalated mapping 裁決，本節沒有寫定；在 escalated DA 的 decision record 存在之前，AP-7 照原文，它對 default 分支的適用視為未定。

**Clarifications（2026-11-19，續三）。** 由 Design Authority（E-DA 的 escalated mapping，trigger `E-DA/D2`）依 Q-DA-20-2 寫定；完整的裁決、依據與各 Ticket 的具體要求（R-20-4～R-20-9、R-23-8～R-23-11）在 `docs/governance/records/decisions/decision-20261119-issue20-qda2-escalated.md`。治理 §5.3 第 2 類，不改變 accepted 語義。上一段末句所說的「視為未定」自本段起由 CL-E1-9 寫定。AP-7、AP-12 與第 6.4 節範圍 (d) 的既有文字不改；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-9 | AP-7、AP-12、第 6.4 節範圍 (d)；E1-4、E1-7 | **AP-7「依建構方式最多兩趟不成立」的前提與兩個分支的標示。** (1) 這一句以凍結的研究用配速表表頭 `margin_basis = loo_rule` 為前提，而且被計數的留一趟是該表自己的留一趟（同一批列、表頭的 `trip_ids` 與 `min_segments`）。(2) `loo_rule`：`margin_coeff` 由同一批留一趟殘差依 §6.1 的規則算出，計數是規則的結果，不是獨立的檢查；「最多兩趟不成立」是規則的選取條件，不是對計數的保證——`pace` 的進位有捨入保護（CL-B1-4 第 7 項），AP-7 的計數式又與殘差的寫法不同，殘差剛好落在係數上的行程可能算在任一邊，不成立的趟數可以超過 2。(3) `default`：係數是預設值，不是由這些殘差或任何資料得出的（§6.1、契約 3）；計數不是依建構方式得到的，不成立的趟數沒有上限；只作描述，也不得寫成獨立的檢查或對係數的佐證（§6.2）。(4) 「依建構方式」的標記只在「配速行程 × `loo_rule`」為真；配速行程 × `default` 與保留行程都沒有；輸出一律帶 `margin_basis`。分支只依表頭的 `margin_basis` 判定，不由係數的值、趟數或資料集推斷；配速行程上 compared 的趟數與 `margin_basis` 不一致（`loo_rule` 而少於 8，或 `default` 而不少於 8）是錯誤。(5) 計數式（實際 ≤ M1 騎乘預測 ×（1＋`margin_coeff`））、AP-9、「不稱為覆蓋率、P90 或任何百分位數」與 `pace` 的餘裕算法都不變；不成立超過 2 趟不是錯誤；程式、報告與文件不得把「最多兩趟」或任何帶數值的界線寫成對計數的保證。(6) AP-12 的「AP-7 的標示」依 (2)～(4) 分支寫；`default` 時報告另寫明係數是預設值、不是由資料得出的 |
| CL-E1-10 | AP-13、第 6.1 節；E1-1、E1-7 | **`E1-AP-v1` 不因 CL-E1-9 改版。** 計畫是 SPEC-E1 的轉寫，AP-7 的文字沒有改，計畫中的同一句（AP-7 一段與第 5 節）依 CL-E1-9 讀；計畫檔、它的測試與 CL-E1-1 記錄的雜湊都不變。標示屬於哪一個分支由凍結的研究用配速表的 `margin_basis` 機械決定，在讀取任何保留行程之前即已確定。報告以 ID 寫明 AP-7 的標示依 CL-E1-9。之後因任何理由發布計畫的新版本時，這一句依 CL-E1-9 改寫（TI-E1-AP7）；讀取任何保留行程之後，AP-7 的標示不得再以 clarification 改動 |

**Clarifications（2026-11-19，續四）。** 由 Design Authority 依 #19（E1-3）Executor 的 concern C-19-1（Q-DA-19-1）與 C-19-2、C-19-3 寫定；完整的裁決、依據與 #19 的具體要求（R-19-12～R-19-16）在 `docs/governance/records/decisions/decision-20261119-issue19-qda.md`。治理 §5.3 第 2 類，不改變 accepted 語義。上文的既有文字沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-11 | FM-1、FM-4、R-19-9；E1-3 | **`manifest_id` 的來源與一致性。** (1) 由呼叫者明確提供，不由程式推得（不取自輸出檔名）。(2) 凍結清單輸出檔的檔名恰為 `<manifest_id>.json`（逐字元、區分大小寫），適用於所有輸出位置與兩種 `data_origin`。(3) `<YYYYMMDD>` 等於同一份清單 `created_at` 在 `+08:00` 的日期（FM-4：`created_at` 是唯一允許的日期時間）。(4) 任一項不成立時，在寫出任何檔案之前拒絕，訊息不重複值 |
| CL-E1-12 | AP-13、FG-7、FM-8 第 (5) 項、R-19-9；E1-1、E1-3 | **`analysis_plans.e1.plan_id` 的來源與一致性。** (1) 來源是被雜湊的計畫檔自己的宣告；呼叫者仍明確提供 `plan_id`，兩者必須相等。(2) 宣告的判定：與雜湊同一次讀取的位元組，依規則 T 正規化後以嚴格 UTF-8 解碼；ASCII 子字串 `plan_id:` 在全文恰好出現一次，之後緊接一個空白與 `E1-AP-v<N>`（`<N>` 為 `[1-9][0-9]*`），`<N>` 之後是文字結尾或不是 ASCII 字母、數字、`_`、`-` 的字元；宣告的值與呼叫者的 `plan_id` 逐字元相等。(3) 不成立時在寫出任何檔案之前拒絕。(4) FG-7 不變；E1-2 不修改：FM-8 第 (5) 項的雜湊把凍結時核對過的宣告綁在清單上。(5) `E1-AP-v1` 符合本規則，不改版；AP-13 的新版本必須同樣恰有一個宣告 |
| CL-E1-13 | DD-E1-6、第 5 節、§6.3 AC(6)；E1-3 | **DD-E1-6 的適用範圍。** `data_origin = synthetic` 時，同一次凍結寫出的凍結清單、研究用配速表與公開版衍生路段表，任一的位置在 `experiments/freeze/` 之內（含子目錄）都在寫出任何檔案之前拒絕。這是 DD-E1-6 的讀法，不是新增的要求；對 `data_origin = real` 的兩張表放在哪裡不作規定（A-6，acceptor） |

**Clarifications（2026-11-19，續五）。** 由 Design Authority 依 #19（E1-3）Executor 的 concern C-19-6 寫定；完整的裁決與 #19 的要求（R-19-17～R-19-19）在 `docs/governance/records/decisions/decision-20261119-issue19-c196.md`。治理 §5.3 第 2 類，不改變 accepted 語義。上文的既有文字（含 CL-E1-12）沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-14 | CL-E1-12 第 2 項；E1-3 | **位於其他字中的 `plan_id:` 不是宣告。** 出現次數的計法不變：每一個 `plan_id:` 子字串都計入，包括位於其他字中的，兩次以上拒絕。唯一的出現只有在文字開頭，或前一個字元不是 ASCII 字母、數字、`_`、`-` 時才算宣告；否則視為沒有宣告，在寫出任何檔案之前拒絕（例：`old_plan_id: E1-AP-v1`、`x-plan_id: …` 不是宣告；`` `plan_id: E1-AP-v1` ``、行首的 `plan_id: …` 是）。`E1-AP-v1` 符合，不改版；AP-13 的新版本同樣適用 |

**Clarifications（2026-11-19，續六）。** 由 Design Authority 依 #21（E1-5）Executor 的 Q-DA-21-1 與 concerns C-21-3、C-21-4 寫定；完整的裁決、依據與各 Ticket 的具體要求（R-21-2～R-21-4、R-22-7、R-23-12～R-23-14）在 `docs/governance/records/decisions/decision-20261119-issue21-qda.md`。治理 §5.3 第 2 類，不改變 accepted 語義。上文的既有文字沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-15 | AP-8、第 6.5 節 AC(1)；E1-5、E1-6、E1-7 | **重疊比例的取整。** (1) 「取整數百分比」是捨去小數：重疊比例＝`100 × 接近的點數 // 全部取樣點數`，以整數運算計算；只有全部取樣點都接近時才是 100。(2) 熟悉＝重疊比例 ≥ 50，等價於「接近的點數 × 2 ≥ 全部取樣點數」。(3) 只適用 SPEC-E1 的 AP-8；不定義、不約束 `ridden_share_pct`，它的取整由 G-RTE 的 derivation 連同 SPEC-001 5.5 的句子與 S42 一起裁決（TI-E1-RTE-1）。(4) AP-8 的文字不改；`E1-AP-v1` 不改版，計畫中的同一句依本列讀，計畫檔與 CL-E1-1 的雜湊不變；計畫之後若發布新版本，AP-8 一段寫明取整方式（TI-E1-AP8）。(5) 50% 與取整都是事前寫定的描述性分界，不描述為已驗證 |
| CL-E1-16 | AP-8、第 6.5 節 AC(1)、第 6.4 節範圍 (c)、IS-2～IS-4、第 6.7 節；E1-4、E1-5、E1-6、E1-7 | **熟悉度為 `null`。** (1) AP-8 的參考行程集合（配速行程：其餘配速行程；保留行程：研究用配速表的配速行程）在正式流程中不是空的，熟悉度不會是 `null`；E1-5 在參考集合為空時回傳 `null`（AC(1)）維持不變，E1-4 拒絕 `null` 或缺漏的標籤也維持不變。(2) E1-7 遇到 `null` 或缺漏的熟悉度時，在寫出任何輸出之前停止（`pace-geometry` 在寫出幾何檔之前；`report` 在產生任何輸出之前）；不另設「無法分類」的層，不略過該趟，不攔截後改記。(3) E1-6 在開啟任何 GPX 之前，若研究用配速表的 `trip_ids` 為空即拒絕 |
| CL-E1-17 | AP-9、RE-8；E1-7 | **路線引擎欄位的小格。** (1) AP-9 對路線引擎欄位的每一格同樣適用，「趟」是該格中至少有一段被比較的不同行程數（RE-8 的「涵蓋的趟數」），不是段數。少於 3 趟時只列段數、涵蓋的趟數與未比較的計數，不列 MAPE、平均帶符號誤差，也不下結論；3 趟以上時兩者以段為單位計算。(2) 同一格中引擎時間與 M1 在同一組被比較的段上計算；任一原因（RE-4～RE-7）未比較的段同時不進兩者。(3) 格依 RE-8 原文：資料集 × 時間定義，引擎時間與 M1 並列；RE-8 沒有列分組、熟悉度的分層或 MAE，E1-7 不自行增加，需要時 route 至 DA |

**Clarifications（2026-11-19，續七）。** 由 Design Authority 依 #22（E1-6）Executor 的 Q-DA-22-1（C-22-1）與 concerns C-22-2～C-22-5 寫定；完整的裁決、依據、acceptor-reserved 事項（AR-22-1～AR-22-5）與各 Ticket 的具體要求（R-22-8～R-22-13、R-23-15～R-23-17、G-10）在 `docs/governance/records/decisions/decision-20261119-issue22-qda.md`。治理 §5.3 第 2 類，不改變 accepted 語義。上文的既有文字沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-18 | RE-1、FM-3 `landmarks`、DD-E1-3、IS-2、R-22-2、R-22-5、第 5 節 G-10；E1-6、E1-7 | **地標檔的外形與嚴格解析。** (1) `landmarks.json`（FG-4），UTF-8、沒有 BOM 的嚴格 JSON，雜湊依規則 B（CL-E1-1）；換行沒有語意，G-10 應以 LF 寫出。(2) 一個 JSON 物件，恰有一個鍵 `landmarks`，值是非空陣列；每項是恰有 `name`、`lat`、`lon`、`source` 四個鍵的物件；任何一層缺鍵或多出鍵都不合格。(3) `name` 是非空字串，同一檔中不重複（逐字元、區分大小寫）；`lat`、`lon` 是 JSON 數字（不是布林、字串或 `null`），有限，`-90 ≤ lat ≤ 90`、`-180 ≤ lon ≤ 180`（含端點）；`source` 是非空字串，寫座標的出處，E1-6、E1-7 不解讀、不寫進任何輸出；沒有座標的名稱不列入。(4) 空陣列不合格；「沒有地標」以凍結清單的 `landmarks: null` 表示（G-10）。(5) 以 E1-2 的 `parse_strict_json` 解析，CL-E1-6 全部適用（重複的鍵、非有限數、非 UTF-8、BOM）；解析的位元組就是通過 `verify_landmarks_file` 的位元組。(6) 陣列順序沒有意義，結果不得依它而不同。(7) 不合格時，E1-6 在開啟任何 GPX 之前拒絕；E1-7 在開啟任何 GPX、送出任何請求或寫出任何輸出之前停止；不略過、不改記、不回退。(8) E1-2、E1-3 不變（R-19-9：E1-3 只雜湊、不解析）；凍結後才發現不合格時，只能在讀取任何保留行程之前依「取代與作廢」重新凍結。(9) `E1-AP-v1` 不改版，計畫中 RE-1 的一句依本列讀，計畫檔與 CL-E1-1 的雜湊不變 |
| CL-E1-19 | IS-2、IS-5、IS-7、「取代與作廢」、第 9 節 A-8；E1-6、E1-7 | **開封紀錄與開啟 GPX 之後的失敗。** (1) E1-6 在 IS-2、IS-3 的檢查全部通過、配速行程都已讀取之後，在第一次嘗試開啟任何保留行程 GPX 之前，於封存目錄以「不存在才建立」（UTF-8、只用 LF）寫出 `e1-holdout-opened.json`：鍵集合恰為 `format`（`e1-holdout-opened/1`）、`manifest_id`、`manifest_sha256`（規則 T）、`holdout`（`count`、`list_sha256`）、`created_at`（`+08:00`）、`data_origin`；不含 `trip_id`、座標、檔名、路徑或行程時間；寫入失敗時拒絕，不開啟任何保留行程。(2) IS-2 的「封存檔不存在」讀作封存目錄中 `e1-holdout-archive.json` 與 `e1-holdout-opened.json` 都不存在；任一存在即在開啟任何 GPX 之前拒絕，既有位元組不變。(3) 失敗分三種階段，例外與標準錯誤都明確區分、不含任何值：開啟任何 GPX 之前；只開啟了配速行程（沒有保留行程被開啟，仍未解封；含開封紀錄寫入失敗）；開啟了保留行程（自第一次嘗試開啟保留行程 GPX 起）。(4) 不寫出部分的封存檔，不自動重試；腳本從不刪除、移動或改寫兩個檔。(5) E1-7 `report` 只接受 `format = e1-holdout-archive/1` 的封存檔，不讀、不修改開封紀錄。(6) 本列不判斷授權（IS-7 不變），也不替 acceptor 作決定：任何真實執行與再次執行、開啟保留行程之後的第二次讀取（contract change，A-8 同類）、讀取保留行程之後修改 FM-6 範圍的程式或發布新的凍結清單、刪除或移動兩個檔或改用另一個封存目錄、沒有封存檔時報告如何處理，全部保留給 acceptor |
| CL-E1-20 | IS-4、第 6.6 節 AC(5)；E1-6 | **「不匯入也不呼叫」的範圍。** (1) 「不匯入」的對象是 `holdout_eval.py` 本身：它不匯入 `create_pace_table`、`build_pace_table`、`loo_folds`、`margin_from_residuals`，也不直接匯入 `moto_copilot.pace` 或 E1-4 的 `metrics`（AST 檢查）；經 SPEC-E1 寫定的依賴（E1-6 → E1-5 → E1-4 → `pace`）間接載入不違反 IS-4。(2) 「不呼叫」適用於整次執行，包括經任何其他模組的間接呼叫；證據是執行期測試，把所有已載入模組中綁定到這四個函式物件的名稱都換成會失敗的替身 |
| CL-E1-21 | IS-3、IS-5、第 6.6 節範圍；E1-6、E1-7 | **版控外與參考 GPX。** (1) IS-5 的「版控外」是呼叫者對封存目錄的保證；E1-6 不以 git 或 `.gitignore` 判定，也不為此新增呼叫 git 的程式；真實執行時由解封的指示指定封存目錄，執行者在該 work item 的紀錄中確認它在版控外（W-E1-RUN，acceptor）。(2) E1-6 不要求、也不加入「以參考 GPX 重建的列與凍結的列核對」；參考軌跡由 IS-3 的開啟條件與研究用配速表的 `trip_ids` 承擔。E1-7 `pace-geometry` 的同類情形不在本列，需要時 route 至 DA |

**Clarifications（2026-11-19，續八）。** 由 Design Authority 依 #22 R1 的 finding R1-22-01（`audit/issue-22-c1-r1.md`）與 #22 Executor 的 Q-DA-22-2 寫定；完整的裁決、依據與 #22 的具體要求（R-22-14～R-22-18）在 `docs/governance/records/decisions/decision-20261119-issue22-qda2.md`。治理 §5.3 第 2 類，不改變 accepted 語義。上文的既有文字（含 CL-E1-19）沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-22 | CL-E1-19 第 1、2、4 項、IS-2、IS-5、R-22-1；E1-6、E1-7 | **開封紀錄與封存檔的發布。** (1) CL-E1-19 第 4 項的「兩個檔」只指兩個最終名稱 `e1-holdout-opened.json`、`e1-holdout-archive.json`：它們一旦存在，就不刪除、移動、改名、截斷或改寫；任何時候最終名稱下都不出現不完整的位元組。(2) 兩個檔都先以 create-only（`"xb"`）寫到同一封存目錄的 `<最終名稱>.partial`；write、flush、`os.fsync`、close 全部成功後，以 `os.link` 發布到尚不存在的最終名稱（目標存在或不支援即失敗；不用 `os.rename`、`os.replace`、`shutil.move` 或複製），再移除該暫存名稱；發布後從最終名稱讀回，以 E1-2 的規則 B 函式核對雜湊，印出的就是這個值。以 `os.link` 建立尚不存在的最終名稱是建立，不是移動；腳本只移除自己在本次執行中建立的暫存名稱。(3) 開封紀錄的任何發布失敗（含 link 成功而暫存名稱無法移除）都屬「只開啟了配速行程」，不開啟保留行程；它兼作 hard link 能力的事前檢查。封存檔的發布失敗屬「開啟了保留行程」，開封紀錄不動；最終名稱不是本次執行建立的就移除暫存名稱；CLI 如實寫明是否沒有寫出封存檔、暫存檔是否可能殘留、最終名稱是否已存在而不是本次寫出的、或已寫出但核對不符。封存檔發布成功、只有暫存名稱無法移除時，執行成功，標準輸出不變，標準錯誤另寫一行固定警告。不自動重試。(4) IS-2：兩個最終名稱與兩個 `.partial` 名稱任一存在，就在開啟任何 GPX 之前拒絕，既有位元組不變；腳本不清除殘留，殘留的處置屬 AR-22-1、AR-22-4（acceptor）。(5) R-22-1 不經 E1-2 writer 時：文字為 `sort_keys`、`allow_nan=False`、以 LF 結尾、不含 CR 的 UTF-8；每個最終名稱每次執行最多建立一次；雜湊只用 E1-2 的函式；E1-2 不修改。`decision-20261119-issue22-qda.md` 第 2.3 節第 1 項括號中的「E1-2 `write_text_once`」由本列取代。(6) E1-7：R-23-17 不變，不讀、不修改 `.partial` 名稱 |

**Clarifications（2026-11-19，續九）。** 由 Design Authority 依 Alternate 的 routing signal O-ALT-22-01（`audit/issue-22-c1-alt.md`）與 FA ruling `ruling-20261119-issue22-c1.md` 第 3.3 節的 Q-DA-22-3 寫定；完整的裁決、依據、E1-6 的盤點與各 Ticket 的具體要求（R-22-19～R-22-21、R-23-18、G-10）在 `docs/governance/records/decisions/decision-20261119-issue22-qda3.md`。治理 §5.3 第 2 類，不改變 accepted 語義。上文的既有文字（含 CL-E1-18、CL-E1-19、CL-E1-22）沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-23 | CL-E1-18 第 1、3、5、7、8 項、IS-2、IS-5、CL-E1-22 第 5 項、第 5 節 G-10；E1-6、E1-7 | **地標檔的字串與開啟前可判定的寫出失敗。** (1) 地標檔中每項的 `name` 與 `source` 都必須只由 Unicode scalar value 組成，也就是不含 U+D800～U+DFFF 的任何碼位（例如以 JSON escape 寫成的未配對代理字元）；等價於可以嚴格地以 UTF-8 編碼。配成對的代理 escape 解析成一個 scalar value，是合格的。除此之外不另訂字元集合。(2) 不成立時地標檔依 CL-E1-18 不合格：E1-6 在開啟任何 GPX 之前拒絕，不論該地標是否會被任何路段用到；E1-7 依 R-23-15 在開啟任何 GPX、送出任何請求或寫出任何輸出之前停止；CL-E1-18 第 8 項適用（E1-3 不變）；G-10 不得寫出這種字串。(3) 一般原則：凡是由開啟前已知的輸入決定、之後會寫進開封紀錄或封存檔的值，E1-6 都必須在開啟任何保留行程 GPX 之前確定它可以依 CL-E1-22 第 5 項寫出（可以 UTF-8 編碼、有限數、可序列化），否則在開啟前拒絕。由保留行程 GPX 或開啟後的計算決定的值不在此原則內，其失敗依 CL-E1-19 第 3 項、CL-E1-22 第 3 項如實回報。依 E1-6 的盤點，現行開啟前檢查沒有涵蓋的只有地標的 `name`（與同一規則下的 `source`）。(4) 本列不改變 CL-E1-19 第 3 項與 CL-E1-22 第 3 項；發布點對序列化與編碼失敗的階段回報仍是必要的（R2-22-01 的契約前提仍成立） |

**Clarifications（2026-11-19，續十）。** 由 Design Authority 依 #23（E1-7）R1 `audit/issue-23-c1-r1.md` 的 routing signal Q-DA-23-1（Executor 的 C-23-4）寫定；完整的裁決、依據與 #23 的具體要求（R-23-19～R-23-21）在 `docs/governance/records/decisions/decision-20261119-issue23-qda.md`。治理 §5.3 第 2 類，不改變 accepted 語義。上文的既有文字（含 CL-E1-21）沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E1-24 | IS-1、FM-8、DD-E1-2、DD-E1-5、第 6.7 節範圍 (a)、第 7 節 AB-10 NFR1、CL-E1-21 第 2 項；E1-7 | **`pace-geometry` 以重建的列綁定凍結的衍生列。** (1) 對研究用配速表 `trip_ids` 的每一趟，以該趟 GPX 的同一次 `read_gpx` 的點呼叫 `build_rows(points, trip_id, trip_role="pace", route_id=<行程對照表的值>, params=IngestParams())`（與 `ingest` 重建流程相同），以 `to_public` 轉成公開版，與 `verify_freeze` 回傳的該趟凍結列依凍結檔的順序逐列、逐欄比較，必須完全相等；不設數值容許誤差，不得只比列數、部分欄位或加總。(2) 每趟 GPX 在一次 `pace-geometry` 中只開啟一次；熟悉度、路段與 RE-6 子軌跡列只由通過比對的同一次讀取產生。(3) 任何一趟不相等時，在開啟配速行程 GPX 之後、寫出幾何檔或任何輸出之前拒絕；不自動重試、不放行、不略過；狀態陳述如實寫明在開啟配速行程之後拒絕、沒有寫出輸出，可以寫趟數，不寫 `trip_id`、檔名、路徑或值。之後的查明與再執行屬 W-E1-RUN（acceptor）；重新凍結只能在讀取任何保留行程之前依「取代與作廢」。(4) 幾何檔不需要新增 provenance 欄位：它已記錄凍結清單的雜湊，FM-6 涵蓋 `run_e1.py`。(5) 比對不是對 GPX 真實性或熟悉度效度的驗證，不得如此描述。(6) CL-E1-21 第 2 項（E1-6 不做此比對）不變：E1-6 的參考軌跡只決定保留行程的熟悉度標籤，E1-7 的幾何則與凍結列的留一趟並列成為結果表中的數字 |
